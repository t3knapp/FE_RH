/* How Chants are had: one of three at the start of a run, two for sale in the bigger shop. And the page to read them. */

#include "chants_own.h"
#include "builds.h"
#include "gear.h"
#include "page.h"
#include "rest.h"
#include "road.h"
#include "unlocks.h"
#include "fontgrp.h"

static CONST_DATA u16 sWords[CHANTS][3] = {
    { 0, 0, 0 },
    { MSG_CHANT_SHIELDS_UP, MSG_CHANT_SHIELDS_UP_1, MSG_CHANT_SHIELDS_UP_2 },
    { MSG_CHANT_BOO, MSG_CHANT_BOO_1, MSG_CHANT_BOO_2 },
    { MSG_CHANT_SWITCH, MSG_CHANT_SWITCH_1, MSG_CHANT_SWITCH_2 },
    { MSG_CHANT_ARM_ME, MSG_CHANT_ARM_ME_1, MSG_CHANT_ARM_ME_2 },
    { MSG_CHANT_STAGEHANDS, MSG_CHANT_STAGEHANDS_1, MSG_CHANT_STAGEHANDS_2 },
    { MSG_CHANT_SHOWSTOPPER, MSG_CHANT_SHOWSTOPPER_1, MSG_CHANT_SHOWSTOPPER_2 },
    { MSG_CHANT_LOYAL_CROWD, MSG_CHANT_LOYAL_CROWD_1, MSG_CHANT_LOYAL_CROWD_2 },
    { MSG_CHANT_HEADLINER, MSG_CHANT_HEADLINER_1, MSG_CHANT_HEADLINER_2 },
    { MSG_CHANT_TRAP_GALLERY, MSG_CHANT_TRAP_GALLERY_1, MSG_CHANT_TRAP_GALLERY_2 },
    { MSG_CHANT_UNDERDOGS, MSG_CHANT_UNDERDOGS_1, MSG_CHANT_UNDERDOGS_2 },
    { MSG_CHANT_SCARS, MSG_CHANT_SCARS_1, MSG_CHANT_SCARS_2 },
    { MSG_CHANT_SEASON_TICKETS, MSG_CHANT_SEASON_TICKETS_1, MSG_CHANT_SEASON_TICKETS_2 },
};

int Chant_Name(int chant)
{
    return sWords[chant][0];
}

void SayChant(int chant)
{
    Say(sWords[chant][0]);
}

void SayChantAbout(int chant)
{
    Say(sWords[chant][1]);
    SayLine(1);
    Say(sWords[chant][2]);
}

static int PriceOf(int chant)
{
    static CONST_DATA u8 prices[] = { 0, CHANT_COMMON, CHANT_UNCOMMON, CHANT_RARE, CHANT_LEGENDARY };

    return prices[Chant_Tier(chant)];
}

/* ---------------------------------------------------------------- those that are owned */

static void Owned_Row(int row)
{
    SayChant(Chant_Owned(row));
}

static void Owned_About(int row)
{
    SayChantAbout(Chant_Owned(row));
}

static int Owned_Pick(ProcPtr proc, int row)
{
    return PAGE_REFUSES;
}

static CONST_DATA struct Page sPageOwned = {
    .title = MSG_CHANTS_TITLE,
    .count = Chant_Count,
    .row = Owned_Row,
    .about = Owned_About,
    .pick = Owned_Pick,
    .back = Page_CloseAlways,
};

void Chants_Read(ProcPtr proc)
{
    Page_Open(&sPageOwned, proc);
}

/* ---------------------------------------------------------------- the first one */

#define FIRST_OFFERS 3

SCRATCH_DATA static u8 sFirstOffers[FIRST_OFFERS] = { 0 };

static int First_Count(void)
{
    int count = 0;

    while (count < FIRST_OFFERS && sFirstOffers[count] != CHANT_NONE)
        count++;

    return count;
}

static void First_Row(int row)
{
    SayChant(sFirstOffers[row]);
}

static void First_About(int row)
{
    SayChantAbout(sFirstOffers[row]);
}

static void First_Learn(int row)
{
    Chant_Learn(sFirstOffers[row], 0);
    Run_Save(); /* in the first run no step of the day ends here */
}

static int First_Pick(ProcPtr proc, int row)
{
    Page_AskAgain(proc, First_About, First_Learn, row);
    return PAGE_STAYS;
}

static bool First_IsOver(void)
{
    return Chant_Count() != 0;
}

static CONST_DATA struct Page sPageFirst = {
    .title = MSG_CHANT_FIRST_TITLE,
    .count = First_Count,
    .row = First_Row,
    .about = First_About,
    .pick = First_Pick,
    .isOver = First_IsOver,
    .lessons = AT_CHANT,
};

/* Before anyone has swung a sword the first run has enough to pick, so there it comes after fight 1. */
bool Start_ChantIsDue(void)
{
    return Unlock_IsFirstRun() && gRun.won != 0 && Chant_Count() == 0;
}

/* Never one of the best: those are to be found, not begun with. */
void Start_Chant(ProcPtr proc)
{
    struct Dice dice;
    u8 left[CHANTS];
    int i, count = 0;

    for (i = CHANT_NONE + 1; i < CHANTS; i++)
        if (Chant_Tier(i) <= TIER_UNCOMMON && Unlock_IsOpen(LOCK_CHANT, i) && Chant_Fits(i))
            left[count++] = i;

    Dice_Start(&dice, ROLL_CHANT, 0);

    for (i = 0; i < FIRST_OFFERS; i++)
    {
        int which;

        sFirstOffers[i] = CHANT_NONE;

        if (count == 0) /* rather two to pick from than one of them twice */
            continue;

        which = Dice_Roll(&dice, count);
        sFirstOffers[i] = left[which];
        left[which] = left[--count];
    }

    Page_Open(&sPageFirst, proc);
}

/* ---------------------------------------------------------------- for sale */

static bool CanTurnUp(int chant, int tier)
{
    return Chant_Tier(chant) == tier && Unlock_IsOpen(LOCK_CHANT, chant) && Chant_Fits(chant) && !Chant_Has(chant)
        && chant != gChants.offers[0] && chant != gChants.offers[1];
}

/* One of that tier, or CHANT_NONE */
static int RollOne(int tier)
{
    int i, count = 0;

    for (i = CHANT_NONE + 1; i < CHANTS; i++)
        count += CanTurnUp(i, tier);

    if (count == 0)
        return CHANT_NONE;

    count = Rest_Roll(count);

    for (i = CHANT_NONE + 1; !CanTurnUp(i, tier) || count-- != 0; i++)
        ;

    return i;
}

static void LayOut(void)
{
    int i, tier;

    if (gChants.offersFor == gRest.after + 1)
        return;

    gChants.offersFor = gRest.after + 1;
    gChants.offers[0] = gChants.offers[1] = CHANT_NONE;
    Rest_Dice(ROLL_CHANT, 0);

    for (i = 0; i < CHANTS_FOR_SALE; i++)
    {
        /* the tier that was rolled, or the nearest below, or else the lowest there is */
        for (tier = Gear_RollTier(gRest.after); tier > TIER_NONE && gChants.offers[i] == CHANT_NONE; tier--)
            gChants.offers[i] = RollOne(tier);
        for (tier = TIER_COMMON; tier <= TIER_LEGENDARY && gChants.offers[i] == CHANT_NONE; tier++)
            gChants.offers[i] = RollOne(tier);
    }

    Run_Save();
}

static int Sale_Count(void)
{
    return (gChants.offers[0] != CHANT_NONE) + (gChants.offers[1] != CHANT_NONE);
}

/* the place of a row in offers */
static int Sale_Slot(int row)
{
    return gChants.offers[0] == CHANT_NONE ? 1 : row;
}

bool Chants_ForSale(void)
{
    LayOut();
    return Sale_Count() != 0;
}

static void Sale_Row(int row)
{
    int chant = gChants.offers[Sale_Slot(row)];

    SayColor(PriceOf(chant) <= gRun.coins ? TEXT_COLOR_SYSTEM_WHITE : TEXT_COLOR_SYSTEM_GRAY);
    SayChant(chant);
    SayPrice(PriceOf(chant));
}

static void Sale_About(int row)
{
    SayChantAbout(gChants.offers[Sale_Slot(row)]);
}

/* The first line is what the team has. */
static void Sale_Beside(int row)
{
    int i;

    Say(MSG_CHANT_YOURS);

    for (i = 0; i < Chant_Count(); i++)
    {
        SayLine(1 + i);
        SayChant(Chant_Owned(i));
    }
}

SCRATCH_DATA static u8 sBuying = 0; /* its place in offers */

static void Bought(int slot)
{
    int chant = gChants.offers[sBuying];

    gRun.coins -= PriceOf(chant);
    gChants.offers[sBuying] = CHANT_NONE;
    Chant_Learn(chant, slot);
    Run_Save();
}

static int Replace_Pick(ProcPtr proc, int row)
{
    Bought(row);
    return PAGE_CLOSES;
}

static CONST_DATA struct Page sPageReplace = {
    .title = MSG_CHANT_REPLACE_TITLE,
    .count = Chant_Count,
    .row = Owned_Row,
    .about = Owned_About,
    .pick = Replace_Pick,
    .back = Page_CloseAlways,
};

static int Sale_Pick(ProcPtr proc, int row)
{
    if (PriceOf(gChants.offers[Sale_Slot(row)]) > gRun.coins)
        return PAGE_REFUSES;

    sBuying = Sale_Slot(row);

    if (Chant_Count() == CHANT_SLOTS)
        Page_Open(&sPageReplace, proc);
    else
        Bought(0);

    return PAGE_STAYS;
}

static bool Sale_IsOver(void)
{
    return Sale_Count() == 0;
}

static CONST_DATA struct Page sPageSale = {
    .title = MSG_CHANTS_TITLE,
    .side = TRUE,
    .count = Sale_Count,
    .row = Sale_Row,
    .about = Sale_About,
    .beside = Sale_Beside,
    .pick = Sale_Pick,
    .back = Page_CloseAlways,
    .isOver = Sale_IsOver,
};

void Chants_Shop(ProcPtr proc)
{
    LayOut();
    Page_Open(&sPageSale, proc);
}
