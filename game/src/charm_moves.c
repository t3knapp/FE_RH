/* What moves people without walking: trading places, with the Long Tether from further off, and the Rabbit's Foot. And
   the Spare Hand, which lets someone go on after an item or a staff. */

#include "consumables.h"
#include "trouble.h"
#include "floor.h"
#include "bm.h"
#include "bmidoten.h"
#include "bmmap.h"
#include "uimenu.h"
#include "bmmenu.h"
#include "bmmind.h"
#include "bmudisp.h"
#include "eventinfo.h"
#include "bb.h"
#include "mu.h"
#include "playerphase.h"
#include "soundwrapper.h"
#include "uiselecttarget.h"
#include "constants/songs.h"

#define MENU_AGAIN 2 /* the label in gProcScr_PlayerPhase that opens the menu where someone stands */

extern void SubtitleMapSelect_End(ProcPtr proc);
s8 CanUnitCrossTerrain(struct Unit * unit, int terrain);
bool Old_TryMakeCantoUnit(ProcPtr proc);

static s8 IsOnTheSand(struct Unit * unit)
{
    return UNIT_IS_VALID(unit) && unit->curHP != 0 && !(unit->state & (US_DEAD | US_NOT_DEPLOYED | US_RESCUED));
}

/* ---------------------------------------------------------------- trading places */

s8 Swap_CanTrade(struct Unit * unit, struct Unit * other)
{
    return unit != other && IsOnTheSand(unit) && IsOnTheSand(other) && UNIT_FACTION(unit) == UNIT_FACTION(other)
        && !Trouble_IsStuck(unit) && !Trouble_IsStuck(other)
        && CanUnitCrossTerrain(unit, gBmMapTerrain[other->yPos][other->xPos])
        && CanUnitCrossTerrain(other, gBmMapTerrain[unit->yPos][unit->xPos]);
}

void Swap_Trade(struct Unit * unit, struct Unit * other)
{
    int x = unit->xPos;
    int y = unit->yPos;

    unit->xPos = other->xPos;
    unit->yPos = other->yPos;
    other->xPos = x;
    other->yPos = y;
    UnitFinalizeMovement(unit); /* whoever is carried comes along */
    UnitFinalizeMovement(other);

    Fighter_Of(unit)->offBalance = FALSE;
    Fighter_Of(other)->offBalance = FALSE;

    RefreshEntityBmMaps();
    RenderBmMap();
    RefreshUnitSprites();
    PlaySoundEffect(SONG_5A);
}

/* The Tether is instead of walking, so only from where they began. Then they can still attack. */
static s8 IsTethered(void)
{
    return Charm_Has(gActiveUnit, ITEM_LONG_TETHER) && gActiveUnit->xPos == gActiveUnitMoveOrigin.x
        && gActiveUnit->yPos == gActiveUnitMoveOrigin.y && !(*Charm_NotesOf(gActiveUnit) & (HAS_SWAPPED | HAND_BUSY));
}

static void ListPartners(void)
{
    int i, reach = IsTethered() ? TETHER_REACH : 1;

    InitTargets(gActiveUnit->xPos, gActiveUnit->yPos);

    for (i = FACTION_BLUE + 1; i < FACTION_GREEN; i++)
    {
        struct Unit * other = GetUnit(i);

        if (IsOnTheSand(other) && RECT_DISTANCE(other->xPos, other->yPos, gActiveUnit->xPos, gActiveUnit->yPos) <= reach
            && Swap_CanTrade(gActiveUnit, other))
            AddTarget(other->xPos, other->yPos, i, 0);
    }
}

static u8 Swap_IsAvailable(const struct MenuItemDef * def, int number)
{
    if ((gActiveUnit->state & US_HAS_MOVED) || (*Charm_NotesOf(gActiveUnit) & HAS_SWAPPED))
        return MENU_NOTSHOWN;

    ListPartners();
    return GetSelectTargetCount() != 0 ? MENU_ENABLED : MENU_NOTSHOWN;
}

static u8 Swap_Picked(ProcPtr proc, struct SelectTarget * target)
{
    s8 isFree = IsTethered();

    EndAllMus();
    gActiveUnit->state &= ~US_HIDDEN;
    Swap_Trade(gActiveUnit, GetUnit(target->uid));
    gActionData.xMove = gActiveUnit->xPos;
    gActionData.yMove = gActiveUnit->yPos;

    if (isFree)
    {
        *Charm_NotesOf(gActiveUnit) |= HAS_SWAPPED;
        gActionData.unitActionType = UNIT_ACTION_TRADED_SUPPLY; /* the menu comes back, as after a trap */
        HideUnitSprite(gActiveUnit);
        StartMu(gActiveUnit);
        SetAutoMuDefaultFacing();
    }
    else
        gActionData.unitActionType = UNIT_ACTION_WAIT;

    return TARGETSELECTION_ACTION_ENDFAST | TARGETSELECTION_ACTION_END | TARGETSELECTION_ACTION_CLEARBGS;
}

static void Swap_Ask(ProcPtr proc)
{
    StartSubtitleHelp(proc, GetStringFromIndex(MSG_SWAP_WHO));
}

static CONST_DATA struct SelectInfo sSwapPick = {
    .onInit = Swap_Ask,
    .onEnd = SubtitleMapSelect_End,
    .onSelect = Swap_Picked,
    .onCancel = GenericSelection_BackToUM,
};

static u8 Swap_Chosen(struct MenuProc * menu, struct MenuItemProc * item)
{
    ListPartners();
    BmMapFill(gBmMapMovement, -1);
    NewTargetSelection(&sSwapPick);

    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6A | MENU_ACT_CLEAR;
}

CONST_DATA struct MenuItemDef gSwapCommand = {
    .name = " Swap",
    .helpMsgId = MSG_SWAP_HELP,
    .isAvailable = Swap_IsAvailable,
    .onSelected = Swap_Chosen,
};

/* ---------------------------------------------------------------- the Rabbit's Foot */

SCRATCH_DATA static u8 sHopper = 0;    /* who hops once the exchange is over */
SCRATCH_DATA static u8 sHopFromX = 0;  /* and from whom */
SCRATCH_DATA static u8 sHopFromY = 0;

static CONST_DATA s8 sBeside[4][2] = { { -1, 0 }, { 1, 0 }, { 0, 1 }, { 0, -1 } }; /* in the order of MOVE_CMD_ */

/* Only when a rival comes at them. In a turn of their own they stand where they chose to. */
void Hop_SeesStrike(struct Strike * strike)
{
    if (!strike->landed || strike->hittingBack || !Charm_Has(strike->to, ITEM_RABBITS_FOOT)
        || (*Charm_NotesOf(strike->to) & HAS_HOPPED)
        || RECT_DISTANCE(strike->from->xPos, strike->from->yPos, strike->to->xPos, strike->to->yPos) != 1)
        return;

    sHopper = strike->to->index;
    sHopFromX = strike->from->xPos;
    sHopFromY = strike->from->yPos;
}

static int RivalsBeside(int x, int y)
{
    int i, count = 0;

    for (i = 0; i < 4; i++)
    {
        int atX = x + sBeside[i][0];
        int atY = y + sBeside[i][1];

        if (atX >= 0 && atY >= 0 && atX < gBmMapSize.x && atY < gBmMapSize.y && gBmMapUnit[atY][atX] > FACTION_RED)
            count++;
    }

    return count;
}

/* Which way: where the fewest rivals are, and straight away from this one if it's all the same. -1 for nowhere.
   Whoever walked here to strike isn't on the map of units yet. Flyers cross pillars, but can't land there. */
static int WhereTo(struct Unit * unit)
{
    int i, best = -1, least = 0;

    for (i = 0; i < 4; i++)
    {
        int x = unit->xPos + sBeside[i][0];
        int y = unit->yPos + sBeside[i][1];
        int bad;

        if (x < 0 || y < 0 || x >= gBmMapSize.x || y >= gBmMapSize.y || gBmMapUnit[y][x] != 0 || IS_MARKED(x, y)
            || (x == sHopFromX && y == sHopFromY) || !Floor_IsOpen(x, y))
            continue;

        bad = RivalsBeside(x, y) * 2 + (x + sHopFromX != 2 * unit->xPos || y + sHopFromY != 2 * unit->yPos);

        if (best < 0 || bad < least)
        {
            best = i;
            least = bad;
        }
    }

    return best;
}

struct HopProc
{
    PROC_HEADER;
    struct Unit * unit;
    struct MuProc * mu;
    int way;
};

static void Hop_Start(struct HopProc * proc)
{
    static CONST_DATA u8 moves[] = { MOVE_CMD_MOVE_LEFT, MOVE_CMD_MOVE_RIGHT, MOVE_CMD_MOVE_DOWN, MOVE_CMD_MOVE_UP };
    u8 script[MOVE_CMD_MAX_COUNT];

    CpuFill16(0, script, sizeof(script));
    script[0] = moves[proc->way];
    script[1] = MOVE_CMD_HALT;

    HideUnitSprite(proc->unit);
    proc->mu = StartMu(proc->unit);
    PlaySoundEffect(SONG_5A);

    if (proc->mu != NULL)
        SetMuMoveScript(proc->mu, (s8 *)script);
}

static void Hop_Wait(struct HopProc * proc)
{
    if (proc->mu == NULL || !IsMuActive(proc->mu))
        Proc_Break(proc);
}

static void Hop_Land(struct HopProc * proc)
{
    struct Unit * unit = proc->unit;

    if (proc->mu != NULL)
        EndMu(proc->mu);

    unit->xPos += sBeside[proc->way][0];
    unit->yPos += sBeside[proc->way][1];
    UnitFinalizeMovement(unit);
    Fighter_Of(unit)->offBalance = FALSE;

    ShowUnitSprite(unit);
    RefreshEntityBmMaps();
    RenderBmMap();
    RefreshUnitSprites();
}

static CONST_DATA struct ProcCmd sHopSteps[] = {
    PROC_YIELD, /* a routine runs right as it is started, before anyone told it who hops */
    PROC_CALL(Hop_Start),
    PROC_SLEEP(1),
    PROC_REPEAT(Hop_Wait),
    PROC_CALL(Hop_Land),
    PROC_SLEEP(1),
    PROC_END,
};

void Hop_Goes(ProcPtr parent)
{
    struct Unit * unit = sHopper != 0 ? GetUnit(sHopper) : NULL;
    struct HopProc * proc;
    int way;

    sHopper = 0;

    if (unit == NULL || !IsOnTheSand(unit) || (unit->state & US_HIDDEN) || Trouble_IsStuck(unit))
        return;

    RefreshEntityBmMaps(); /* whoever just fell is gone */
    way = WhereTo(unit);

    if (way < 0)
        return;

    *Charm_NotesOf(unit) |= HAS_HOPPED;
    proc = Proc_StartBlocking(sHopSteps, parent);
    proc->unit = unit;
    proc->way = way;
}

/* ---------------------------------------------------------------- the Spare Hand */

/* A staff, an item or a free trick is done, and they go on from the menu, where they stand. */
void Hand_GoesOn(struct GoesOn * ask)
{
    struct Unit * unit = ask->unit;
    int action = gActionData.unitActionType;
    s8 wasFree = Trick_WasFree(unit);

    if (ask->goesOn || ask->isOver || !IsOnTheSand(unit))
        return;

    if (!wasFree)
    {
        if ((action != UNIT_ACTION_STAFF && action != UNIT_ACTION_USE_ITEM) || !Charm_HasSpareHand(unit))
            return;

        Charm_UseSpareHand(unit);
    }

    unit->state &= ~(US_UNSELECTABLE | US_HAS_MOVED);
    gBmSt.taken_action |= BM_TAKEN_ACTION_SUPPLY; /* going back means to wait now */
    gActionData.unitActionType = 0;

    BmMapFill(gBmMapRange, 0);
    EndAllMus();
    StartMu(unit);
    SetAutoMuDefaultFacing();
    Proc_Goto(ask->proc, MENU_AGAIN);
    ask->goesOn = TRUE;
}

/* The game asks this once an action is over, for riders who may ride on. TRUE if they go on. */
bool Someone_GoesOn(ProcPtr proc)
{
    struct GoesOn ask;

    ask.proc = proc;
    ask.unit = gActiveUnit;
    ask.goesOn = ask.isOver = FALSE;

    if (!ShouldCallEndEvent())
        Tell_goes_on(&ask);

    if (!ask.goesOn && !ask.isOver)
        ask.goesOn = Old_TryMakeCantoUnit(proc);

    if (ask.goesOn)
        RefreshUnitSprites(); /* whoever they helped was hidden while it showed */

    return ask.goesOn;
}
