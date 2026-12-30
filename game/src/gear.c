/* Who may carry what, what it costs, and what can be rolled. gear_hands.c has the screens that hand it over. */

#include "gear.h"
#include "consumables.h"
#include "rest.h"
#include "run.h"
#include "bmitem.h"

/* ---------------------------------------------------------------- carrying */

int Gear_KindOf(int item)
{
    if (GetItemType(item) != ITYPE_ITEM)
        return GEAR_WEAPON;

    /* A charm is never used up */
    return GetItemAttributes(item) & IA_UNBREAKABLE ? GEAR_CHARM : GEAR_ITEM;
}

int Gear_RoomOf(struct Unit * unit, int kind)
{
    if (kind != GEAR_WEAPON)
        return 1;

    return Charm_Has(unit, ITEM_BIG_BELT) ? 3 : 2;
}

int Gear_Held(struct Unit * unit, int kind)
{
    int i, held = 0;

    for (i = 0; i < UNIT_ITEM_COUNT; i++)
        if (unit->items[i] != 0 && Gear_KindOf(unit->items[i]) == kind)
            held++;

    return held;
}

/* The game's own check also asks what happened in the last fight, such as a weapon knocked loose. */
bool Gear_CanUse(struct Unit * unit, int item)
{
    int type = GetItemType(item);

    if (Gear_KindOf(item) != GEAR_WEAPON)
        return TRUE;

    return type <= ITYPE_DARK && unit->ranks[type] != 0 && unit->ranks[type] >= GetItemRequiredExp(item);
}

bool Gear_TeamCanUse(int item)
{
    int i;

    if (Gear_KindOf(item) == GEAR_CHARM)
        return Charm_Fits(item);

    for (i = 0; i < Team_Size(); i++)
        if (Gear_CanUse(Team_Get(i), item))
            return TRUE;

    return FALSE;
}

/* Trading on the sand can leave someone with more than they may carry. The rack takes it, as far as it has room. */
void Gear_Tidy(void)
{
    int i, j, kind;

    for (i = 0; i < Team_Size(); i++)
        for (j = UNIT_ITEM_COUNT - 1; j >= 0; j--)
        {
            int item = Team_Get(i)->items[j];

            if (item == 0)
                continue;

            kind = Gear_KindOf(item);

            if (Gear_Held(Team_Get(i), kind) > Gear_RoomOf(Team_Get(i), kind) && Rack_Add(item))
                UnitRemoveItem(Team_Get(i), j);
        }
}

int Gear_TakeSurplus(void)
{
    int i, j, item;

    for (i = 0; i < Team_Size(); i++)
        for (j = UNIT_ITEM_COUNT - 1; j >= 0; j--)
        {
            item = Team_Get(i)->items[j];

            if (item != 0 && Gear_Held(Team_Get(i), Gear_KindOf(item)) > Gear_RoomOf(Team_Get(i), Gear_KindOf(item)))
            {
                UnitRemoveItem(Team_Get(i), j);
                return item;
            }
        }

    return 0;
}

/* The team keeps this, whoever had it. If the rack is full, the player is asked about it on the day's first page. With
   nowhere for that either, somebody holds on to it. */
void Gear_Keep(int item)
{
    int i;

    if (Rack_Add(item))
        return;

    Rest_Look(); /* or this rest's first page would forget it */

    for (i = 0; i < ARRAY_COUNT(gRest.pending); i++)
        if (gRest.pending[i] == 0)
        {
            gRest.pending[i] = item;
            return;
        }

    for (i = 0; i < Team_Size(); i++)
        if (UnitAddItem(Team_Get(i), item))
            return;
}

/* ---------------------------------------------------------------- tiers and prices */

struct Ware
{
    u8 item;
    u8 tier;
};

#define BASICS 8 /* the first ones, which every shop sells */

/* What the original game has of docs/arena/PACKS.md, and works as it is. Piece 3c brings the rest. */
static CONST_DATA struct Ware sWares[] = {
    { ITEM_SWORD_STEEL, TIER_COMMON },
    { ITEM_LANCE_STEEL, TIER_COMMON },
    { ITEM_AXE_STEEL, TIER_COMMON },
    { ITEM_BOW_STEEL, TIER_COMMON },
    { ITEM_ANIMA_FIRE, TIER_COMMON },
    { ITEM_LIGHT_LIGHTNING, TIER_COMMON },
    { ITEM_DARK_FLUX, TIER_COMMON },
    { ITEM_STAFF_HEAL, TIER_COMMON },
    { ITEM_SWORD_SLIM, TIER_COMMON },
    { ITEM_LANCE_SLIM, TIER_COMMON },
    { ITEM_ANIMA_THUNDER, TIER_COMMON },
    { ITEM_SWORD_ARMORSLAYER, TIER_COMMON },
    { ITEM_LANCE_HEAVYSPEAR, TIER_COMMON },
    { ITEM_AXE_HAMMER, TIER_COMMON },
    { ITEM_LANCE_JAVELIN, TIER_COMMON },
    { ITEM_AXE_HANDAXE, TIER_COMMON },

    { ITEM_ANIMA_ELFIRE, TIER_UNCOMMON },
    { ITEM_BOW_SHORTBOW, TIER_UNCOMMON },
    { ITEM_BOW_LONGBOW, TIER_UNCOMMON },
    { ITEM_LIGHT_SHINE, TIER_UNCOMMON },
    { ITEM_LANCE_SHORTSPEAR, TIER_UNCOMMON },
    { ITEM_STAFF_MEND, TIER_UNCOMMON },
    { ITEM_SWORD_LANCEREAVER, TIER_UNCOMMON },
    { ITEM_LANCE_AXEREAVER, TIER_UNCOMMON },
    { ITEM_AXE_SWORDREAVER, TIER_UNCOMMON },
    { ITEM_DARK_NOSFERATU, TIER_UNCOMMON },

    { ITEM_SWORD_SILVER, TIER_RARE },
    { ITEM_LANCE_SILVER, TIER_RARE },
    { ITEM_AXE_SILVER, TIER_RARE },
    { ITEM_BOW_SILVER, TIER_RARE },
    { ITEM_ANIMA_FIMBULVETR, TIER_RARE },
    { ITEM_DARK_FENRIR, TIER_RARE },
    { ITEM_LIGHT_DIVINE, TIER_RARE },
    { ITEM_SWORD_KILLER, TIER_RARE },
    { ITEM_LANCE_KILLER, TIER_RARE },
    { ITEM_AXE_KILLER, TIER_RARE },
    { ITEM_BOW_KILLER, TIER_RARE },
    { ITEM_LANCE_SPEAR, TIER_RARE },
    { ITEM_AXE_TOMAHAWK, TIER_RARE },
    { ITEM_STAFF_PHYSIC, TIER_RARE },

    { ITEM_SWORD_BRAVE, TIER_LEGENDARY },
    { ITEM_LANCE_BRAVE, TIER_LEGENDARY },
    { ITEM_AXE_BRAVE, TIER_LEGENDARY },
    { ITEM_BOW_BRAVE, TIER_LEGENDARY },
    { ITEM_LIGHT_AURA, TIER_LEGENDARY },
    { ITEM_STAFF_FORTIFY, TIER_LEGENDARY },
};

int Gear_TierOf(int item)
{
    int i;

    for (i = 0; i < ARRAY_COUNT(sWares); i++)
        if (sWares[i].item == ITEM_INDEX(item))
            return sWares[i].tier;

    return Kit_TierOf(item);
}

static CONST_DATA u8 sPrices[] = { 0, PRICE_COMMON, PRICE_UNCOMMON, PRICE_RARE, PRICE_LEGENDARY };

int Gear_Price(int item)
{
    int price = sPrices[Gear_TierOf(item)];

    return Gear_KindOf(item) == GEAR_WEAPON ? price : (price + 1) / 2;
}

int Gear_MendPrice(int item)
{
    if (Gear_KindOf(item) != GEAR_WEAPON || (GetItemAttributes(item) & IA_UNBREAKABLE)
        || GetItemUses(item) >= GetItemMaxUses(item))
        return 0;

    return (Gear_Price(item) + 1) / 2;
}

/* The row-th worn weapon of the team or on the rack, or NULL */
u16 * Gear_Worn(int row)
{
    int i, j;

    for (i = 0; i < Team_Size(); i++)
        for (j = 0; j < UNIT_ITEM_COUNT; j++)
            if (Team_Get(i)->items[j] != 0 && Gear_MendPrice(Team_Get(i)->items[j]) != 0 && row-- == 0)
                return &Team_Get(i)->items[j];

    for (i = 0; i < RACK_SIZE; i++)
        if (gRun.rack[i] != 0 && Gear_MendPrice(gRun.rack[i]) != 0 && row-- == 0)
            return &gRun.rack[i];

    return NULL;
}

int Gear_WornCount(void)
{
    int count = 0;

    while (Gear_Worn(count) != NULL)
        count++;

    return count;
}

/* ---------------------------------------------------------------- rolling */

/* Of a hundred, for what follows fights 1 to 8. The rest is common. docs/arena/REWARDS.md */
static CONST_DATA u8 sOdds[8][3] = {
    /* uncommon, rare, legendary */
    { 30, 0, 0 },
    { 42, 3, 0 },
    { 52, 8, 0 },
    { 57, 15, 0 },
    { 57, 23, 2 },
    { 54, 32, 4 },
    { 48, 40, 7 },
    { 42, 48, 10 },
};

int Gear_RollTier(int fight)
{
    const u8 * odds = sOdds[(fight < 1 ? 1 : fight > 8 ? 8 : fight) - 1];
    int roll = Rest_Roll(100);

    if (roll < odds[2])
        return TIER_LEGENDARY;
    if (roll < odds[2] + odds[1])
        return TIER_RARE;
    if (roll < odds[2] + odds[1] + odds[0])
        return TIER_UNCOMMON;

    return TIER_COMMON;
}

static bool IsTaken(int item, const u16 * taken, int count)
{
    while (count-- > 0)
        if (ITEM_INDEX(taken[count]) == item)
            return TRUE;

    return FALSE;
}

/* What a roll may bring */
struct Wish
{
    struct Unit * unit; /* who has to be able to fight with it, or NULL for anyone who can use it */
    const u16 * taken;  /* none of these */
    int count;
    bool noBasics;
};

static bool Fits(int i, int tier, const struct Wish * wish)
{
    int item = sWares[i].item;

    if (sWares[i].tier != tier || IsTaken(item, wish->taken, wish->count) || (wish->noBasics && i < BASICS))
        return FALSE;

    if (wish->unit != NULL)
        return Gear_CanUse(wish->unit, item) && (GetItemAttributes(item) & IA_WEAPON);

    return Gear_TeamCanUse(item);
}

static int RollOfTier(int tier, const struct Wish * wish)
{
    int i, fitting = 0;

    for (i = 0; i < ARRAY_COUNT(sWares); i++)
        if (Fits(i, tier, wish))
            fitting++;

    if (fitting == 0)
        return 0;

    fitting = Rest_Roll(fitting);

    for (i = 0; i < ARRAY_COUNT(sWares); i++)
        if (Fits(i, tier, wish) && fitting-- == 0)
            break;

    return MakeNewItem(sWares[i].item);
}

/* The nearest from here down. Something twice is better than something above its tier, so if everything is
   taken, only what came last still counts as taken, and then not even that. */
static int RollDownFrom(int tier, struct Wish * wish)
{
    const u16 * taken = wish->taken;
    int count = wish->count;
    int item = 0, at;

    for (;;)
    {
        for (at = tier; at >= TIER_COMMON && item == 0; at--)
            item = RollOfTier(at, wish);

        if (item != 0 || wish->count == 0)
            break;

        wish->taken += wish->count - 1;
        wish->count = wish->count > 1 ? 1 : 0;
    }

    wish->taken = taken;
    wish->count = count;
    return item;
}

static int Roll(int tier, struct Wish * wish)
{
    int item = 0;

    /* Upward only if this team can use nothing at all that low */
    for (; tier <= TIER_LEGENDARY && item == 0; tier++)
        item = RollDownFrom(tier, wish);

    return item;
}

int Gear_RollWeapon(int tier, struct Unit * unit, const u16 * taken, int count)
{
    struct Wish wish;

    wish.unit = unit;
    wish.taken = taken;
    wish.count = count;
    wish.noBasics = FALSE;
    return Roll(tier, &wish);
}

int Gear_RollStock(int tier, const u16 * taken, int count)
{
    struct Wish wish;

    wish.unit = NULL;
    wish.taken = taken;
    wish.count = count;
    wish.noBasics = TRUE;
    return Roll(tier, &wish);
}

/* ---------------------------------------------------------------- nobody goes in bare handed */

static CONST_DATA u8 sTraining[] = {
    [ITYPE_SWORD] = ITEM_TRAINING_SWORD,
    [ITYPE_LANCE] = ITEM_TRAINING_LANCE,
    [ITYPE_AXE] = ITEM_TRAINING_AXE,
    [ITYPE_BOW] = ITEM_TRAINING_BOW,
    [ITYPE_STAFF] = 0,
    [ITYPE_ANIMA] = ITEM_TRAINING_ANIMA,
    [ITYPE_LIGHT] = ITEM_TRAINING_LIGHT,
    [ITYPE_DARK] = ITEM_TRAINING_DARK,
};

/* A staff doesn't count. It can't fight back. */
static bool IsBareHanded(struct Unit * unit)
{
    int i;

    for (i = 0; i < UNIT_ITEM_COUNT; i++)
        if (unit->items[i] != 0 && (GetItemAttributes(unit->items[i]) & IA_WEAPON) && Gear_CanUse(unit, unit->items[i]))
            return FALSE;

    return TRUE;
}

struct Unit * Gear_BareHanded(void)
{
    int i;

    for (i = 0; i < Team_Size(); i++)
        if (IsBareHanded(Team_Get(i)))
            return Team_Get(i);

    return NULL;
}

void Gear_ArmTheBareHanded(void)
{
    struct Unit * unit;

    while ((unit = Gear_BareHanded()) != NULL)
    {
        int type;

        for (type = ITYPE_SWORD; type < ITYPE_DARK; type++)
            if (unit->ranks[type] != 0 && sTraining[type] != 0)
                break;

        /* Two staves would leave no room for it */
        if (Gear_Held(unit, GEAR_WEAPON) >= Gear_RoomOf(unit, GEAR_WEAPON))
        {
            int i;

            for (i = 0; Gear_KindOf(unit->items[i]) != GEAR_WEAPON; i++)
                ;
            Rack_Add(unit->items[i]);
            UnitRemoveItem(unit, i);
        }

        UnitAddItem(unit, MakeNewItem(sTraining[type]));
    }
}
