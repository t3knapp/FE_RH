/* Rolls consumables and charms, and shows them as a reward. docs/arena/CONSUMABLES.md, REWARDS.md

   Which of them turn up at all is for piece 5a, which holds back what isn't unlocked. */

#include "consumables.h"
#include "gear.h"
#include "page.h"
#include "rest.h"
#include "run.h"
#include "bmitem.h"
#include "fontgrp.h"

#define OFFERS ARRAY_COUNT(gRest.offers)

struct Ware
{
    u8 item;
    u8 tier;
};

static CONST_DATA struct Ware sWares[] = {
    { ITEM_ANTITOXIN, TIER_COMMON }, /* Smelling Salts */
    { ITEM_CALTROPS, TIER_COMMON },
    { ITEM_WHETSTONE, TIER_COMMON },
    { ITEM_PUREWATER, TIER_COMMON },

    { ITEM_RAW_STEAK, TIER_UNCOMMON },
    { ITEM_FIREBOMB, TIER_UNCOMMON },
    { ITEM_FIREWATER, TIER_UNCOMMON },
    { ITEM_BOUQUET, TIER_UNCOMMON },
    { ITEM_SMOKE_BOMB, TIER_UNCOMMON },

    { ITEM_ELIXIR, TIER_RARE },
    { ITEM_POWDER_KEG, TIER_RARE },
    { ITEM_HOPLON_SHIELD, TIER_RARE },
};

static CONST_DATA u8 sCharms[] = {
    ITEM_RED_RIBBON, ITEM_EMBER_RING, ITEM_LONG_TETHER, ITEM_BEGGARS_BOWL, ITEM_CRACKED_MIRROR, ITEM_GRAVE_CANDLE,
    ITEM_SPARE_HAND, ITEM_BIG_BELT, ITEM_RABBITS_FOOT, ITEM_THROWN_ROSE, ITEM_YOKE, ITEM_TALL_PLUME,
    ITEM_UNFINISHED_BOOK, ITEM_BROKEN_CHAIN,
};

int Kit_TierOf(int item)
{
    int i;

    for (i = 0; i < ARRAY_COUNT(sWares); i++)
        if (sWares[i].item == ITEM_INDEX(item))
            return sWares[i].tier;

    if (ITEM_INDEX(item) == ITEM_VULNERARY)
        return TIER_COMMON;

    return Gear_KindOf(item) == GEAR_CHARM ? TIER_RARE : TIER_NONE;
}

static bool IsTaken(int item, const u16 * taken, int count)
{
    while (count-- > 0)
        if (ITEM_INDEX(taken[count]) == item)
            return TRUE;

    return FALSE;
}

static int RollOfTier(int tier, const u16 * taken, int count)
{
    int i, fitting = 0;

    for (i = 0; i < ARRAY_COUNT(sWares); i++)
        if (sWares[i].tier == tier && !IsTaken(sWares[i].item, taken, count))
            fitting++;

    if (fitting == 0)
        return 0;

    fitting = Rest_Roll(fitting);

    for (i = 0; i < ARRAY_COUNT(sWares); i++)
        if (sWares[i].tier == tier && !IsTaken(sWares[i].item, taken, count) && fitting-- == 0)
            break;

    return MakeNewItem(sWares[i].item);
}

int Kit_Roll(int tier, const u16 * taken, int count)
{
    int item = 0;

    /* None are legendary. That roll gives a rare one */
    for (tier = tier > TIER_RARE ? TIER_RARE : tier; tier >= TIER_COMMON && item == 0; tier--)
        item = RollOfTier(tier, taken, count);

    return item;
}

int Kit_RollCharm(const u16 * taken, int count)
{
    int i, fitting = 0;

    for (i = 0; i < ARRAY_COUNT(sCharms); i++)
        if (Charm_Fits(sCharms[i]) && !IsTaken(sCharms[i], taken, count))
            fitting++;

    if (fitting == 0)
        return 0;

    fitting = Rest_Roll(fitting);

    for (i = 0; i < ARRAY_COUNT(sCharms); i++)
        if (Charm_Fits(sCharms[i]) && !IsTaken(sCharms[i], taken, count) && fitting-- == 0)
            break;

    return MakeNewItem(sCharms[i]);
}

/* ---------------------------------------------------------------- the reward */

static int Kit_Count(void)
{
    return OFFERS;
}

/* In a kit, the Vulnerary is the first of the two. A charm is alone. */
static void Kit_Row(int row)
{
    if (gRest.offers[row][1] != 0)
    {
        SayItem(gRest.offers[row][0]);
        Say(MSG_REWARD_AND);
        SayItem(gRest.offers[row][1]);
    }
    else
        SayItem(gRest.offers[row][0]);
}

static void Kit_About(int row)
{
    Gear_SayRule(gRest.offers[row][1] != 0 ? gRest.offers[row][1] : gRest.offers[row][0]);
}

static int Kit_Pick(ProcPtr proc, int row)
{
    gRest.pending[0] = gRest.offers[row][0];
    gRest.pending[1] = gRest.offers[row][1];
    gRest.done |= DONE_REWARD;
    Run_Save();

    Gear_GivePending(proc);
    return PAGE_CLOSES;
}

static int Kit_Back(ProcPtr proc)
{
    return PAGE_REFUSES;
}

static CONST_DATA struct Page sPageKits = {
    .title = MSG_REWARD_TITLE,
    .count = Kit_Count,
    .row = Kit_Row,
    .about = Kit_About,
    .pick = Kit_Pick,
    .back = Kit_Back,
};

void Kit_Open(int prize, int fight, ProcPtr parent)
{
    if (gRest.offers[0][0] == 0)
    {
        u16 taken[OFFERS];
        int i;

        Rest_Dice(ROLL_REWARD, 0);

        for (i = 0; i < OFFERS; i++)
        {
            if (prize == PRIZE_CHARM)
                gRest.offers[i][0] = taken[i] = Kit_RollCharm(taken, i);
            else
            {
                gRest.offers[i][0] = MakeNewItem(ITEM_VULNERARY);
                gRest.offers[i][1] = taken[i] = Kit_Roll(Gear_RollTier(fight), taken, i);
            }
        }

        Run_Save();
    }

    Page_Open(&sPageKits, parent);
}
