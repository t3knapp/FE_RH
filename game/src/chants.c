/* The Chants that work by themselves. chants_moves.c has the four that the player calls for, chants_page.c how they are
   had. The rules are in docs/arena/CHANTS.md. */

#include "crowdpleaser.h"
#include "chants.h"
#include "chants_own.h"
#include "builds.h"
#include "gear.h"
#include "trouble.h"
#include "quirks.h"
#include "bm.h"
#include "bmmind.h"
#include "ctc.h"
#include "hardware.h"

RUN_DATA struct Chants gChants = { 0 };

static CONST_DATA u8 sTiers[CHANTS] = {
    [CHANT_SHIELDS_UP] = TIER_LEGENDARY,
    [CHANT_BOO] = TIER_COMMON,
    [CHANT_SWITCH] = TIER_COMMON,
    [CHANT_ARM_ME] = TIER_UNCOMMON,
    [CHANT_STAGEHANDS] = TIER_COMMON,
    [CHANT_SHOWSTOPPER] = TIER_COMMON,
    [CHANT_LOYAL_CROWD] = TIER_RARE,
    [CHANT_HEADLINER] = TIER_COMMON,
    [CHANT_TRAP_GALLERY] = TIER_UNCOMMON,
    [CHANT_UNDERDOGS] = TIER_RARE,
    [CHANT_SCARS] = TIER_UNCOMMON,
    [CHANT_SEASON_TICKETS] = TIER_UNCOMMON,
};

int Chant_Tier(int chant)
{
    return sTiers[chant];
}

/* Three are about the fallen, a fighter's own health or the coins for roar, and two make an encore cheaper than it can
   be there. */
bool Chant_Fits(int chant)
{
    if (!Bar_IsHouse())
        return TRUE;

    return chant != CHANT_LOYAL_CROWD && chant != CHANT_SCARS && chant != CHANT_SEASON_TICKETS && chant != CHANT_HEADLINER
        && chant != CHANT_STAGEHANDS;
}

int Chant_Owned(int slot)
{
    return gChants.owned[slot];
}

bool Chant_Has(int chant)
{
    int i;

    for (i = 0; i < CHANT_SLOTS; i++)
        if (gChants.owned[i] == chant)
            return TRUE;

    return FALSE;
}

int Chant_Count(void)
{
    int i, count = 0;

    for (i = 0; i < CHANT_SLOTS; i++)
        count += gChants.owned[i] != CHANT_NONE;

    return count;
}

void Chant_Learn(int chant, int slot)
{
    if (Chant_Count() < CHANT_SLOTS)
        slot = Chant_Count();

    gChants.owned[slot] = chant;
}

/* ---------------------------------------------------------------- as a bout goes on */

void Chants_BoutBegins(void)
{
    gChants.usedNow = 0;
    gChants.armed = FALSE;
    gChants.booed = 0;
    gChants.encored = 0;
    gChants.scars = 0;
}

static void PayBack(void)
{
    if (gChants.encored != 0)
        Crowd_CheerOnTop(gChants.payBack); /* their own roar comes back, whatever attack is on */

    gChants.encored = 0;
}

void Chants_SideBegins(const u8 * side)
{
    PayBack(); /* they never went */

    if (*side != FACTION_BLUE)
        return;

    gChants.usedNow = 0;
    gChants.booed = 0;
}

void Chants_ChangeBlow(struct Blow * blow)
{
    if (gChants.booed != 0 && (u8) blow->from->unit.index == gChants.booed)
        blow->halved = TRUE;

    if (blow->paidCrit && Chant_Has(CHANT_SHOWSTOPPER))
        blow->times = SHOWSTOPPER_TIMES;
}

/* ---------------------------------------------------------------- what an encore costs */

/* Discounts don't add up: whoever is cheap already gets nothing back. */
int Chants_EncoreCosts(struct Unit * unit)
{
    int costs = ROAR_ENCORE_COSTS;

    if (Bar_IsOn())
        return BAR_PRICE;

    if (Chant_Has(CHANT_HEADLINER))
        costs = unit->pCharacterData->number == PID_LORD ? ENCORE_CHEAP : ENCORE_DEAR;

    if (Quirk_Is(unit, PID_LARK) && costs > LARK_COSTS)
        costs = LARK_COSTS;

    if (Chant_Has(CHANT_STAGEHANDS) && costs > ENCORE_CHEAP)
    {
        gChants.encored = unit->index;
        gChants.payBack = costs - ENCORE_CHEAP;
    }

    return costs;
}

/* Stagehands: it was only a walk, or a trick. */
void Chants_Acted(ProcPtr proc)
{
    if (gChants.encored == 0 || gActiveUnit->index != gChants.encored)
        return;

    /* They can still attack, and come here again */
    if (Trick_IsFree(gActiveUnit))
        return;

    switch (gActionData.unitActionType)
    {
    case UNIT_ACTION_COMBAT:
    case UNIT_ACTION_STAFF:
    case UNIT_ACTION_USE_ITEM:
        gChants.encored = 0;
        break;

    default:
        News_Say(NULL, MSG_CHANT_STAGEHANDS, MSG_CHANT_GAVE_BACK);
        PayBack();
        break;
    }
}

/* ---------------------------------------------------------------- new ways to earn */

/* Those that work by themselves say when they do */
static void PaysOneMore(int chant)
{
    if (Crowd_Cheer(1) > 0)
        News_Say(NULL, Chant_Name(chant), MSG_CHANT_PAID);
}

static bool FirstThisTurn(int what)
{
    bool first = !(gChants.usedNow & what);

    gChants.usedNow |= what;
    return first;
}

void Chants_SeeTrapPaid(void)
{
    if (FirstThisTurn(USED_TRAP) && Chant_Has(CHANT_TRAP_GALLERY))
        PaysOneMore(CHANT_TRAP_GALLERY);
}

/* Whoever just fell still counts: it is about how the fight stood. */
void Chants_SeeDownPaid(struct Unit * by)
{
    if (FirstThisTurn(USED_DOWN) && Chant_Has(CHANT_UNDERDOGS)
        && Build_CountUp(FACTION_RED) + 1 > Build_CountUp(FACTION_BLUE))
        PaysOneMore(CHANT_UNDERDOGS);
}

void Chants_SeeStrike(struct Strike * strike)
{
    int place = Build_Place(strike->from);

    if (place < 0 || !strike->first || strike->fromHealth * 2 >= strike->from->maxHP || (gChants.scars >> place & 1)
        || !Chant_Has(CHANT_SCARS))
        return;

    gChants.scars |= 1 << place;
    PaysOneMore(CHANT_SCARS);
}

/* ---------------------------------------------------------------- the mark of who is booed */

#define HAND_TILE 6 /* the crowd's hand, crowd_meter.c */

static CONST_DATA u16 sThumbDown[] = { 1, OAM0_SHAPE_16x16, OAM1_SIZE_16x16, 0 };

void Chants_PutMarks(void)
{
    struct Unit * unit = gChants.booed != 0 ? GetUnit(gChants.booed) : NULL;
    int x, y;

    if (unit == NULL || !Build_IsUp(unit) || (unit->state & US_HIDDEN))
        return;

    x = unit->xPos * 16 - gBmSt.camera.x;
    y = unit->yPos * 16 - gBmSt.camera.y;

    if (x < -16 || x > DISPLAY_WIDTH || y < -16 || y > DISPLAY_HEIGHT)
        return;

    CallARM_PushToSecondaryOAM(OAM1_X(0x200 + x), OAM0_Y(0x100 + y - 14), sThumbDown, OAM2_CHR(HAND_TILE) | OAM2_LAYER(2));
}
