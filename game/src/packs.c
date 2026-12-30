/* The gear packs: rolling what is in them, and the pages to look at them and take one. docs/arena/PACKS.md. Which weapon
   belongs to which pack stands in gWares, in gear.c. */

#include "packs.h"
#include "beasts.h"
#include "gear.h"
#include "houses.h"
#include "page.h"
#include "rest.h"
#include "run.h"
#include "unlocks.h"
#include "weapons.h"
#include "bmitem.h"
#include "fontgrp.h"

#define OFFERS ARRAY_COUNT(gRest.offers)
#define MOST_THINGS ARRAY_COUNT(gRest.offers[0])
#define THIRD_IN 4 /* one pack in so many holds three things */
#define JUNK_USES 4
#define TRIES 30

/* Percent, by circuit */
static CONST_DATA u8 sRelicOdds[] = { 5, 15, 30 };

struct Theme
{
    u16 name, about;
};

static CONST_DATA struct Theme sThemes[PACK_KINDS] = {
    [PACK_FINE_STEEL] = { MSG_PACK_FINE_STEEL, MSG_PACK_FINE_STEEL_HELP },
    [PACK_BLOOD_SHOW] = { MSG_PACK_BLOOD_SHOW, MSG_PACK_BLOOD_SHOW_HELP },
    [PACK_ARMOR_BUSTER] = { MSG_PACK_ARMOR_BUSTER, MSG_PACK_ARMOR_BUSTER_HELP },
    [PACK_LONG_ARM] = { MSG_PACK_LONG_ARM, MSG_PACK_LONG_ARM_HELP },
    [PACK_FIELD_MEDIC] = { MSG_PACK_FIELD_MEDIC, MSG_PACK_FIELD_MEDIC_HELP },
    [PACK_SHOW_OFFS] = { MSG_PACK_SHOW_OFFS, MSG_PACK_SHOW_OFFS_HELP },
    [PACK_NO_ESCAPE] = { MSG_PACK_NO_ESCAPE, MSG_PACK_NO_ESCAPE_HELP },
    [PACK_TROUBLEMAKERS] = { MSG_PACK_TROUBLEMAKERS, MSG_PACK_TROUBLEMAKERS_HELP },
    [PACK_TURNCOATS] = { MSG_PACK_TURNCOATS, MSG_PACK_TURNCOATS_HELP },
    [PACK_STAND_FAST] = { MSG_PACK_STAND_FAST, MSG_PACK_STAND_FAST_HELP },
    [PACK_JUNK_HEAP] = { MSG_PACK_JUNK_HEAP, MSG_PACK_JUNK_HEAP_HELP },
    [PACK_DEATH_WISH] = { MSG_PACK_DEATH_WISH, MSG_PACK_DEATH_WISH_HELP },
    [PACK_GRAVE_GOODS] = { MSG_PACK_GRAVE_GOODS, MSG_PACK_GRAVE_GOODS_HELP },
    [PACK_RELIC] = { MSG_PACK_RELIC, MSG_PACK_RELIC_HELP },
    [PACK_MIXED] = { MSG_PACK_MIXED, MSG_PACK_MIXED_HELP },
};

bool Pack_IsOpen(int pack)
{
    return Unlock_IsOpen(LOCK_PACK, pack);
}

u32 Pack_AllOpen(void)
{
    u32 open = ~0u;
    int i;

    for (i = 0; i < gLockCount; i++)
        if (gLocks[i].kind == LOCK_PACK && !Unlock_HasRow(i))
            open &= ~(1u << gLocks[i].what);

    return open;
}

void Pack_SayName(int pack)
{
    Say(sThemes[pack].name);
}

/* ---------------------------------------------------------------- rolling */

static bool IsIn(int item, const u16 * things, int count)
{
    while (count-- > 0)
        if (ITEM_INDEX(things[count]) == item)
            return TRUE;

    return FALSE;
}

/* The heap has weapons and tomes of any open pack, but no staves. Its charm is rolled for itself. */
static bool IsJunk(const struct Ware * ware)
{
    return ware->tier <= TIER_LEGENDARY && (GetItemAttributes(ware->item) & IA_WEAPON) && Pack_IsOpen(ware->pack);
}

/* Anyone's to use. But for a pack of beasts the noble gets the first thing, and the others can be food. */
static bool IsWanted(const struct Ware * ware, int count)
{
    if (gRun.house != HOUSE_BEASTMASTER)
        return ware->item != ITEM_DRAGONSTONE && Gear_TeamCanUse(ware->item);

    return Gear_CanUse(Team_Get(0), ware->item)
        || ((count != 0 || ware->tier == TIER_RELIC) && Beast_CanEat(ware->item));
}

static bool Belongs(const struct Ware * ware, int pack, int tier, const u16 * things, int count)
{
    if (ware->tier != tier || (pack == PACK_JUNK_HEAP ? !IsJunk(ware) : ware->pack != pack))
        return FALSE;

    if (tier == TIER_RELIC && !Unlock_IsOpen(LOCK_ITEM, ware->item))
        return FALSE;

    return !IsIn(ware->item, things, count) && IsWanted(ware, count);
}

/* One of this tier that isn't among the things yet, or 0 */
static int OneOf(int pack, int tier, const u16 * things, int count)
{
    const struct Ware * ware;
    int fitting = 0;

    for (ware = gWares; ware->item != 0; ware++)
        if (Belongs(ware, pack, tier, things, count))
            fitting++;

    if (fitting == 0)
        return 0;

    fitting = Rest_Roll(fitting);

    for (ware = gWares; ware->item != 0; ware++)
        if (Belongs(ware, pack, tier, things, count) && fitting-- == 0)
            break;

    return MakeNewItem(ware->item);
}

static int WithUses(int item, int uses)
{
    return GetItemUses(item) > uses ? ITEM_INDEX(item) | uses << 8 : item;
}

/* One tier better than the roll, and nearly broken. Nothing is better than legendary: relics never break. */
static int RollJunk(int tier, const u16 * things, int count)
{
    int item = 0;

    if (tier == TIER_RARE && !IsIn(ITEM_BEGGARS_BOWL, things, count) && Gear_TeamCanUse(ITEM_BEGGARS_BOWL)
        && Rest_Roll(2) == 0)
        return MakeNewItem(ITEM_BEGGARS_BOWL);

    if (tier < TIER_LEGENDARY)
        tier++;

    for (; tier > TIER_COMMON && item == 0; tier--)
        item = OneOf(PACK_JUNK_HEAP, tier, things, count);

    return WithUses(item, JUNK_USES);
}

/* The nearest tier from the roll down. If the pack has nothing that low, one from the next tier up, half worn out. */
static int RollThing(int pack, int fight, const u16 * things, int count)
{
    int item = 0, tier = Gear_RollTier(fight), at;

    if (pack == PACK_JUNK_HEAP)
        return RollJunk(tier, things, count);

    for (at = tier; at >= TIER_COMMON && item == 0; at--)
        item = OneOf(pack, at, things, count);

    if (item == 0 && tier < TIER_LEGENDARY)
    {
        item = OneOf(pack, tier + 1, things, count);

        if (item != 0 && !(GetItemAttributes(item) & IA_UNBREAKABLE))
            item = WithUses(item, (GetItemMaxUses(item) + 1) / 2);
    }

    return item;
}

static bool IsLaidOut(int pack)
{
    int i;

    for (i = 0; i < OFFERS; i++)
        if (gRest.packs[i] == pack)
            return TRUE;

    return FALSE;
}

/* Two things, sometimes three. FALSE if the pack hasn't got two for this team */
static bool Fill(u16 * things, int pack, int fight)
{
    int i, most = Rest_Roll(THIRD_IN) == 0 ? 3 : 2;

    for (i = 0; i < MOST_THINGS; i++)
        things[i] = 0;

    for (i = 0; i < most; i++)
    {
        things[i] = RollThing(pack, fight, things, i);

        if (things[i] == 0)
            break;
    }

    return i >= 2;
}

static void FillMixed(u16 * things, int fight)
{
    things[0] = Gear_RollWeapon(Gear_RollTier(fight), NULL, NULL, 0);
    things[1] = Gear_RollWeapon(Gear_RollTier(fight), NULL, things, 1);
    things[2] = 0;

    if (ITEM_INDEX(things[1]) == ITEM_INDEX(things[0])) /* the only one that this team can use */
        things[1] = 0;
}

static bool TeamHas(int item)
{
    int i, j;

    for (i = 0; i < Team_Size(); i++)
        for (j = 0; j < UNIT_ITEM_COUNT; j++)
            if (ITEM_INDEX(Team_Get(i)->items[j]) == item)
                return TRUE;

    return IsIn(item, gRun.rack, RACK_SIZE);
}

/* One that someone can use and nobody has, or 0 */
static int RollRelic(void)
{
    u16 had[16];
    const struct Ware * ware;
    int count = 0;

    for (ware = gWares; ware->item != 0; ware++)
        if (ware->tier == TIER_RELIC && TeamHas(ware->item) && count < ARRAY_COUNT(had))
            had[count++] = ware->item;

    return OneOf(PACK_RELIC, TIER_RELIC, had, count);
}

void Packs_Roll(int fight, int isElite)
{
    int i, j, pack, relic = 0;
    int circuit = CIRCUIT_OF(gRest.after) - 1; /* not of the fight that it rolls as */

    Rest_Dice(ROLL_REWARD, 0);

    for (i = 0; i < OFFERS; i++)
        gRest.packs[i] = PACK_NONE;

    for (i = 0; i < OFFERS; i++)
    {
        for (j = 0; j < TRIES; j++)
        {
            pack = 1 + Rest_Roll(PACK_THEMES - 1);

            if (Pack_IsOpen(pack) && !IsLaidOut(pack) && Fill(gRest.offers[i], pack, fight))
                break;
        }

        if (j == TRIES)
        {
            pack = PACK_MIXED;
            FillMixed(gRest.offers[i], fight);
        }

        gRest.packs[i] = pack;
    }

    if (isElite && Rest_Roll(100) < sRelicOdds[circuit < ARRAY_COUNT(sRelicOdds) ? circuit : ARRAY_COUNT(sRelicOdds) - 1])
        relic = RollRelic();

    if (relic != 0)
    {
        gRest.packs[OFFERS - 1] = PACK_RELIC;
        gRest.offers[OFFERS - 1][0] = relic;
        gRest.offers[OFFERS - 1][1] = 0;
        gRest.offers[OFFERS - 1][2] = 0;
    }
}

/* ---------------------------------------------------------------- what is in one */

SCRATCH_DATA static u8 sLooksAt = 0;

#define TAKE_IT 0 /* the first row. The things come after it */

static int Things_Count(void)
{
    int count = 0;

    while (count < MOST_THINGS && gRest.offers[sLooksAt][count] != 0)
        count++;

    return count;
}

static int Inside_Count(void)
{
    return Things_Count() + 1;
}

static void Inside_Title(void)
{
    Say(sThemes[gRest.packs[sLooksAt]].name);
}

static void Inside_Row(int row)
{
    int item;

    if (row == TAKE_IT)
    {
        Say(MSG_PACK_TAKE);
        return;
    }

    item = gRest.offers[sLooksAt][row - 1];
    Gear_SayInItsColor(item);

    if (Gear_KindOf(item) != GEAR_CHARM && GetItemUses(item) < GetItemMaxUses(item))
    {
        SayAt(76);
        SayNumber(GetItemUses(item));
        Say(MSG_GEAR_OF);
        SayNumber(GetItemMaxUses(item));
    }
}

static void Inside_About(int row)
{
    if (row == TAKE_IT)
        Say(sThemes[gRest.packs[sLooksAt]].about);
    else
        Gear_Describe(gRest.offers[sLooksAt][row - 1]);
}

/* Who can use it */
static void Inside_Beside(int row)
{
    if (row != TAKE_IT)
        Gear_SayUsers(gRest.offers[sLooksAt][row - 1]);
}

static int Inside_Pick(ProcPtr proc, int row)
{
    int i;

    if (row != TAKE_IT)
        return PAGE_REFUSES;

    for (i = 0; i < MOST_THINGS; i++)
        gRest.pending[i] = gRest.offers[sLooksAt][i];

    gRest.done |= DONE_REWARD;
    Run_Save();

    Gear_GivePending(proc);
    return PAGE_CLOSES;
}

static CONST_DATA struct Page sPageInside = {
    .sayTitle = Inside_Title,
    .side = TRUE,
    .count = Inside_Count,
    .row = Inside_Row,
    .about = Inside_About,
    .beside = Inside_Beside,
    .pick = Inside_Pick,
    .back = Page_CloseAlways,
};

/* ---------------------------------------------------------------- the three of them */

static int Packs_Count(void)
{
    return OFFERS;
}

static void Packs_Row(int row)
{
    if (gRest.packs[row] == PACK_RELIC)
        SayColor(COLOR_RELIC);

    Say(sThemes[gRest.packs[row]].name);
}

static void Packs_About(int row)
{
    int i;

    Say(sThemes[gRest.packs[row]].about);
    SayLine(1);

    for (i = 0; i < MOST_THINGS && gRest.offers[row][i] != 0; i++)
    {
        if (i != 0)
            Say(MSG_REWARD_AND);
        Gear_SayInItsColor(gRest.offers[row][i]);
    }
}

static int Packs_Pick(ProcPtr proc, int row)
{
    sLooksAt = row;
    Page_Open(&sPageInside, proc);
    return PAGE_STAYS;
}

static int Packs_Back(ProcPtr proc)
{
    return PAGE_REFUSES;
}

static bool Packs_IsOver(void)
{
    return (gRest.done & DONE_REWARD) != 0;
}

static CONST_DATA struct Page sPagePacks = {
    .title = MSG_PACK_TITLE,
    .count = Packs_Count,
    .row = Packs_Row,
    .about = Packs_About,
    .pick = Packs_Pick,
    .back = Packs_Back,
    .isOver = Packs_IsOver,
};

void Packs_Open(int fight, int isElite, ProcPtr parent)
{
    if (gRest.packs[0] == PACK_NONE)
    {
        Packs_Roll(fight, isElite);
        Run_Save();
    }

    Page_Open(&sPagePacks, parent);
}
