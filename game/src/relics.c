/* The rules of the famous weapons. docs/arena/RELICS.md. Garm needs none: its numbers are in tables/weapons.toml. */

#include "relics.h"
#include "crowdpleaser.h"
#include "charms.h"
#include "classes.h"
#include "pasts.h"
#include "weapons.h"
#include "trouble.h"
#include "unlocks.h"
#include "crowd.h"
#include "rules.h"
#include "eventinfo.h"
#include "loot.h"
#include "run.h"
#include "bm.h"
#include "bmitem.h"
#include "bmmap.h"
#include "bmmind.h"
#include "bmudisp.h"
#include "mu.h"
#include "playerphase.h"
#include "uiselecttarget.h"
#include "bb.h"
#include "uimenu.h"
#include "bmmenu.h"
#include "bmtarget.h"

#define ALL_IN_DAMAGE 3 /* for each roar */
#define CHAIN_REACH 3
#define WIND_REACH 3
#define SOLID_TURNS 1

/* --------------------------------------------------------------------------------------- who has which */

s8 Relic_Is(int item)
{
    switch (ITEM_INDEX(item))
    {
    case ITEM_AXE_GARM:
    case ITEM_LANCE_SIEGMUND:
    case ITEM_SWORD_AUDHULMA:
    case ITEM_BOW_NIDHOGG:
    case ITEM_ANIMA_EXCALIBUR:
    case ITEM_SWORD_SIEGLINDE:
    case ITEM_LANCE_VIDOFNIR:
    case ITEM_LIGHT_IVALDI:
    case ITEM_DARK_GLEIPNIR:
    case ITEM_STAFF_LATONA:
        return TRUE;
    }

    return FALSE;
}

s8 Relic_Has(struct Unit * unit, int item)
{
    int i;

    for (i = 0; i < UNIT_ITEM_COUNT; i++)
        if (ITEM_INDEX(unit->items[i]) == item)
            return TRUE;

    return FALSE;
}

s8 Relic_CountsTwice(struct Unit * unit)
{
    return Relic_Has(unit, ITEM_LANCE_VIDOFNIR);
}

void Vidofnir_Counts(struct PastCounts * counts)
{
    if (Relic_CountsTwice(counts->unit))
        counts->people = 2;
}

s8 Relic_Shares(struct Unit * giver)
{
    return Relic_Has(giver, ITEM_SWORD_SIEGLINDE);
}

static s8 IsOnTheSand(struct Unit * unit)
{
    return UNIT_IS_VALID(unit) && unit->curHP != 0
        && !(unit->state & (US_DEAD | US_NOT_DEPLOYED | US_RESCUED));
}

s8 Relic_AlwaysHitsBack(struct BattleUnit * bu)
{
    int i, side = bu->unit.index & 0xC0;

    if (ITEM_INDEX(bu->weaponBefore) != ITEM_LANCE_SIEGMUND)
        return FALSE;

    for (i = side + 1; i <= side + MOST_FIGHTERS; i++)
    {
        struct Unit * mate = GetUnit(i);

        if (i != (u8) bu->unit.index && IsOnTheSand(mate)
            && ABS(mate->xPos - bu->unit.xPos) <= 1 && ABS(mate->yPos - bu->unit.yPos) <= 1)
            return FALSE;
    }

    return TRUE;
}

/* Someone the crowd let down. The noble's end is the run's, and whoever falls can't use the staff on themselves. */
s8 Relic_Saves(struct Unit * unit)
{
    int i, circuit = CIRCUIT_OF(gRun.won + 1);

    if (unit == Team_Get(0) || gArms.savedIn == circuit)
        return FALSE;

    for (i = 0; i < gRun.size; i++)
        if (Team_Get(i) != unit && IsOnTheSand(Team_Get(i)) && Relic_Has(Team_Get(i), ITEM_STAFF_LATONA))
        {
            gArms.savedIn = circuit;
            return TRUE;
        }

    return FALSE;
}

/* The same for a team that lives and falls together. now: use it up */
s8 Relic_SavesTeam(s8 now)
{
    int i, circuit = CIRCUIT_OF(gRun.won + 1);

    if (gArms.savedIn == circuit)
        return FALSE;

    for (i = 0; i < gRun.size; i++)
        if (IsOnTheSand(Team_Get(i)) && Relic_Has(Team_Get(i), ITEM_STAFF_LATONA))
        {
            if (now)
                gArms.savedIn = circuit;
            return TRUE;
        }

    return FALSE;
}

/* ------------------------------------------------------------------------------------------ what a hit does */

/* The nearest other of theirs, not further than the chain is long */
static struct Unit * NearestMate(struct Unit * unit)
{
    struct Unit * found = NULL;
    int i, side = UNIT_FACTION(unit), nearest = CHAIN_REACH + 1;

    for (i = side + 1; i <= side + MOST_FIGHTERS; i++)
    {
        struct Unit * mate = GetUnit(i);
        int far;

        if (mate == unit || !IsOnTheSand(mate))
            continue;

        far = RECT_DISTANCE(mate->xPos, mate->yPos, unit->xPos, unit->yPos);

        if (far < nearest)
        {
            nearest = far;
            found = mate;
        }
    }

    return found;
}

/* Half of what one of the two takes hurts the other. What reaches them so goes no further. */
static void PullChain(struct Strike * strike)
{
    int i;

    for (i = 0; i < 2; i++)
        if (gArms.chained[0] != 0 && gArms.chained[i] == (u8) strike->to->index)
        {
            struct Unit * other = GetUnit(gArms.chained[!i]);

            if (IsOnTheSand(other) && strike->damage != 0)
                Harm_Later(other, strike->from, (strike->damage + 1) / 2, HARM_SPLASH);

            return;
        }
}

/* A team that lives off the roar keeps the last of it */
static int AllOfIt(void)
{
    return Bar_IsOn() ? gCrowd.roar - 1 : gCrowd.roar;
}

void Relics_SeeStrike(struct Strike * strike)
{
    struct Fighter * fighter = Fighter_Of(strike->to);

    /* Only the first strike has all the roar in it. If that misses, the second is a plain one and costs nothing. */
    int isAllIn = gArms.allIn && strike->item == ITEM_LIGHT_IVALDI && !strike->hittingBack;

    if (isAllIn)
        gArms.allIn = FALSE;

    if (!strike->landed)
        return;

    PullChain(strike);

    switch (strike->item)
    {
    case ITEM_SWORD_AUDHULMA:
        if (!strike->crit || strike->paidCrit || strike->felled || gArms.froze)
            break;

        gArms.froze = TRUE;

        /* A captain only can't move */
        if (Trouble_Give(strike->to, TROUBLE_FROZEN, strike->from) && !Captain_Is(strike->to))
            fighter->solid = SOLID_TURNS + (gPlaySt.faction == UNIT_FACTION(strike->to));
        break;

    case ITEM_BOW_NIDHOGG:
        if (!fighter->bitten && !strike->felled)
            Weapon_KnockLoose(strike->to);
        fighter->bitten = TRUE;
        break;

    case ITEM_DARK_GLEIPNIR:
        if (!strike->felled && NearestMate(strike->to) != NULL)
        {
            gArms.chained[0] = strike->to->index;
            gArms.chained[1] = NearestMate(strike->to)->index;
        }
        break;

    case ITEM_LIGHT_IVALDI:
        if (isAllIn)
        {
            gArms.gaveAll = TRUE;
            Crowd_Cheer(-AllOfIt());
            Trials_SeePaid(); /* not Crowd_Pay: what a payment brings to others is not for this */
        }
        break;
    }
}

/* ------------------------------------------------------------------------------------------ Ivaldi: all in */

/* Only the first strike of the exchange has it */
void Relics_ChangeBlow(struct Blow * blow)
{
    if (gArms.allIn && blow->from == &gBattleActor && gSecondStrike.count == 0
        && ITEM_INDEX(blow->from->weaponBefore) == ITEM_LIGHT_IVALDI)
        blow->damage += ALL_IN_DAMAGE * AllOfIt();
}

static bool IvaldiReaches(void)
{
    int i;

    for (i = 0; i < UNIT_ITEM_COUNT; i++)
        if (ITEM_INDEX(gActiveUnit->items[i]) == ITEM_LIGHT_IVALDI
            && CanUnitUseWeaponNow(gActiveUnit, gActiveUnit->items[i]))
        {
            MakeTargetListForWeapon(gActiveUnit, gActiveUnit->items[i]);
            return GetSelectTargetCount() != 0;
        }

    return FALSE;
}

static u8 AllIn_IsAvailable(const struct MenuItemDef * def, int number)
{
    if ((gActiveUnit->state & US_HAS_MOVED) || gArms.gaveAll || !IvaldiReaches())
        return MENU_NOTSHOWN;

    return AllOfIt() != 0 ? MENU_ENABLED : MENU_DISABLED;
}

static u8 AllIn_Chosen(struct MenuProc * menu, struct MenuItemProc * item)
{
    if (item->availability == MENU_DISABLED)
    {
        MenuFrozenHelpBox(menu, MSG_ALL_IN_POOR);
        return MENU_ACT_SND6B;
    }

    gArms.allIn = TRUE;
    return UnitActionMenu_Attack(menu, item);
}

CONST_DATA struct MenuItemDef gAllInCommand = {
    .name = " All roar",
    .helpMsgId = MSG_ALL_IN_HELP,
    .isAvailable = AllIn_IsAvailable,
    .onSelected = AllIn_Chosen,
};

/* ------------------------------------------------------------------------------------ Excalibur: the wind */

/* All of it happens between a spell and the next thing the player does, and nothing is saved in between: switched off,
   the spell is cast again, with the same dice. */
SCRATCH_DATA static struct Wind
{
    u8 blows;   /* the spell was cast */
    u8 carries; /* who was picked, by unit number */
    u8 moving;  /* who is on the way */
    u8 isFresh; /* and still has their own turn after that */
} sWind = { 0 };

extern struct ProcCmd CONST_DATA gProcScr_TargetSelection[];

void Wind_SeesStrike(struct Strike * strike)
{
    if (strike->item == ITEM_ANIMA_EXCALIBUR && !strike->hittingBack && UNIT_FACTION(strike->from) == FACTION_BLUE)
        sWind.blows = TRUE;
}

static void Wind_List(void)
{
    int i;

    InitTargets(gActiveUnit->xPos, gActiveUnit->yPos);

    for (i = FACTION_BLUE + 1; i <= FACTION_BLUE + MOST_FIGHTERS; i++)
    {
        struct Unit * mate = GetUnit(i);

        if (mate != gActiveUnit && IsOnTheSand(mate) && !(mate->state & US_HIDDEN) && !Trouble_IsStuck(mate)
            && RECT_DISTANCE(mate->xPos, mate->yPos, gActiveUnit->xPos, gActiveUnit->yPos) <= WIND_REACH)
            AddTarget(mate->xPos, mate->yPos, mate->index, 0);
    }
}

static u8 Wind_Picked(ProcPtr proc, struct SelectTarget * target)
{
    sWind.carries = target->uid;
    return TARGETSELECTION_ACTION_END | TARGETSELECTION_ACTION_SE_6A | TARGETSELECTION_ACTION_CLEARBGS;
}

static u8 Wind_LetGo(ProcPtr proc, struct SelectTarget * target)
{
    return TARGETSELECTION_ACTION_END | TARGETSELECTION_ACTION_SE_6B | TARGETSELECTION_ACTION_CLEARBGS;
}

static void Wind_Ask(ProcPtr proc)
{
    StartSubtitleHelp(proc, GetStringFromIndex(MSG_WIND_WHO));
}

static u8 Wind_LookAt(ProcPtr proc, struct SelectTarget * target)
{
    return 0;
}

extern void SubtitleMapSelect_End(ProcPtr proc);

static CONST_DATA struct SelectInfo sWindPick = {
    .onInit = Wind_Ask,
    .onEnd = SubtitleMapSelect_End,
    .onSwitchIn = Wind_LookAt,
    .onSelect = Wind_Picked,
    .onCancel = Wind_LetGo,
};

static void Wind_Starts(ProcPtr proc)
{
    NewTargetSelection_Specialized(&sWindPick, NULL);
}

static CONST_DATA struct ProcCmd sProc_Wind[] = {
    PROC_SLEEP(1),
    PROC_CALL(Wind_Starts),
    PROC_SLEEP(1),
    PROC_WHILE_EXISTS(gProcScr_TargetSelection),
    PROC_END,
};

/* The spell is over, and the screen has shown what followed. */
void Wind_Blows(ProcPtr proc)
{
    s8 blows = sWind.blows;

    sWind.blows = FALSE;

    if (!blows || !IsOnTheSand(gActiveUnit) || ShouldCallEndEvent())
        return;

    Wind_List();

    if (GetSelectTargetCount() != 0)
        Proc_StartBlocking(sProc_Wind, proc);
}

/* May someone go on after what they did? If so, gActiveUnit does. It is the way that riders have, so whoever the wind
   carries can walk and nothing else. */
void Wind_Carries(struct GoesOn * ask)
{
    struct Unit * unit;

    if (sWind.moving != 0 && sWind.moving == gActiveUnitId)
    {
        sWind.moving = 0;

        if (sWind.isFresh)
            gActiveUnit->state &= ~(US_UNSELECTABLE | US_HAS_MOVED);

        ask->isOver = TRUE;
        return;
    }

    if (sWind.carries == 0 || ask->goesOn)
        return;

    unit = GetUnit(sWind.carries);
    sWind.moving = sWind.carries;
    sWind.carries = 0;
    sWind.isFresh = !(unit->state & US_UNSELECTABLE);

    EndAllMus();
    BmMapFill(gBmMapRange, 0);
    UnitBeginCantoAction(unit);
    unit->state |= US_HAS_MOVED;
    unit->state &= ~US_UNSELECTABLE;
    gActionData.subjectIndex = unit->index;
    gActionData.moveCount = 0;
    SetCursorMapPosition(unit->xPos, unit->yPos);
    StartMu(unit);
    SetAutoMuDefaultFacing();
    Proc_Goto(ask->proc, 1);
    ask->goesOn = TRUE;
}

void Relics_BoutBegins(void)
{
    CpuFill16(0, &sWind, sizeof(sWind));
}
