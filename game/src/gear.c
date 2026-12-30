/* Who may carry what, what it costs, and what can be rolled. gear_hands.c has the screens that hand it over. */

#include "gear.h"
#include "beasts.h"
#include "consumables.h"
#include "packs.h"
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

bool Gear_HasHandsFor(struct Unit * unit, int item)
{
    if (Gear_Held(unit, Gear_KindOf(item)) >= Gear_RoomOf(unit, Gear_KindOf(item)))
        return FALSE;

    return GetUnitItemCount(unit) < UNIT_ITEM_COUNT;
}

/* The game's own check also asks what happened in the last fight, such as a weapon knocked loose. */
bool Gear_CanUse(struct Unit * unit, int item)
{
    int type = GetItemType(item);

    if (Is_Beast(unit))
        return Is_Claw(item);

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

#define BASICS 8 /* the first ones, which every shop sells */

/* Everything the packs hold: the tables of docs/arena/PACKS.md. */
CONST_DATA struct Ware gWares[] = {
    { ITEM_SWORD_STEEL, TIER_COMMON, PACK_FINE_STEEL },
    { ITEM_LANCE_STEEL, TIER_COMMON, PACK_FINE_STEEL },
    { ITEM_AXE_STEEL, TIER_COMMON, PACK_FINE_STEEL },
    { ITEM_BOW_STEEL, TIER_COMMON, PACK_FINE_STEEL },
    { ITEM_ANIMA_FIRE, TIER_COMMON, PACK_FINE_STEEL },
    { ITEM_LIGHT_LIGHTNING, TIER_COMMON, PACK_FINE_STEEL },
    { ITEM_DARK_FLUX, TIER_COMMON, PACK_FINE_STEEL },
    { ITEM_STAFF_HEAL, TIER_COMMON, PACK_FIELD_MEDIC },

    { ITEM_FINE_SWORD, TIER_UNCOMMON, PACK_FINE_STEEL },
    { ITEM_FINE_LANCE, TIER_UNCOMMON, PACK_FINE_STEEL },
    { ITEM_FINE_AXE, TIER_UNCOMMON, PACK_FINE_STEEL },
    { ITEM_FINE_BOW, TIER_UNCOMMON, PACK_FINE_STEEL },
    { ITEM_ANIMA_ELFIRE, TIER_UNCOMMON, PACK_FINE_STEEL },
    { ITEM_SWORD_SILVER, TIER_RARE, PACK_FINE_STEEL },
    { ITEM_LANCE_SILVER, TIER_RARE, PACK_FINE_STEEL },
    { ITEM_AXE_SILVER, TIER_RARE, PACK_FINE_STEEL },
    { ITEM_BOW_SILVER, TIER_RARE, PACK_FINE_STEEL },
    { ITEM_ANIMA_FIMBULVETR, TIER_RARE, PACK_FINE_STEEL },
    { ITEM_DARK_FENRIR, TIER_RARE, PACK_FINE_STEEL },
    { ITEM_SWORD_BRAVE, TIER_LEGENDARY, PACK_FINE_STEEL },
    { ITEM_LANCE_BRAVE, TIER_LEGENDARY, PACK_FINE_STEEL },
    { ITEM_AXE_BRAVE, TIER_LEGENDARY, PACK_FINE_STEEL },
    { ITEM_BOW_BRAVE, TIER_LEGENDARY, PACK_FINE_STEEL },

    { ITEM_SWORD_SLIM, TIER_COMMON, PACK_BLOOD_SHOW },
    { ITEM_LANCE_SLIM, TIER_COMMON, PACK_BLOOD_SHOW },
    { ITEM_ANIMA_THUNDER, TIER_COMMON, PACK_BLOOD_SHOW },
    { ITEM_SWORD_SHAMSIR, TIER_UNCOMMON, PACK_BLOOD_SHOW },
    { ITEM_BOW_SHORTBOW, TIER_UNCOMMON, PACK_BLOOD_SHOW },
    { ITEM_AXE_BATTLEAXE, TIER_UNCOMMON, PACK_BLOOD_SHOW },
    { ITEM_LIGHT_SHINE, TIER_UNCOMMON, PACK_BLOOD_SHOW },
    { ITEM_SWORD_KILLER, TIER_RARE, PACK_BLOOD_SHOW },
    { ITEM_LANCE_KILLER, TIER_RARE, PACK_BLOOD_SHOW },
    { ITEM_AXE_KILLER, TIER_RARE, PACK_BLOOD_SHOW },
    { ITEM_BOW_KILLER, TIER_RARE, PACK_BLOOD_SHOW },
    { ITEM_LIGHT_DIVINE, TIER_RARE, PACK_BLOOD_SHOW },
    { ITEM_LIGHT_AURA, TIER_LEGENDARY, PACK_BLOOD_SHOW },

    { ITEM_SWORD_ARMORSLAYER, TIER_COMMON, PACK_ARMOR_BUSTER },
    { ITEM_LANCE_HEAVYSPEAR, TIER_COMMON, PACK_ARMOR_BUSTER },
    { ITEM_AXE_HAMMER, TIER_COMMON, PACK_ARMOR_BUSTER },
    { ITEM_RUST, TIER_UNCOMMON, PACK_ARMOR_BUSTER },
    { ITEM_SWORD_RAPIER, TIER_RARE, PACK_ARMOR_BUSTER },

    { ITEM_LANCE_JAVELIN, TIER_COMMON, PACK_LONG_ARM },
    { ITEM_AXE_HANDAXE, TIER_COMMON, PACK_LONG_ARM },
    { ITEM_LANCE_SHORTSPEAR, TIER_UNCOMMON, PACK_LONG_ARM },
    { ITEM_BOW_LONGBOW, TIER_UNCOMMON, PACK_LONG_ARM },
    { ITEM_SWORD_LIGHTBRAND, TIER_UNCOMMON, PACK_LONG_ARM },
    { ITEM_LANCE_SPEAR, TIER_RARE, PACK_LONG_ARM },
    { ITEM_AXE_TOMAHAWK, TIER_RARE, PACK_LONG_ARM },
    { ITEM_ANIMA_BOLTING, TIER_RARE, PACK_LONG_ARM },
    { ITEM_LIGHT_PURGE, TIER_RARE, PACK_LONG_ARM },
    { ITEM_SWORD_WINDSWORD, TIER_LEGENDARY, PACK_LONG_ARM },

    { ITEM_STAFF_MEND, TIER_UNCOMMON, PACK_FIELD_MEDIC },
    { ITEM_STAFF_RESTORE, TIER_UNCOMMON, PACK_FIELD_MEDIC },
    { ITEM_STAFF_PHYSIC, TIER_RARE, PACK_FIELD_MEDIC },
    { ITEM_STAFF_FORTIFY, TIER_LEGENDARY, PACK_FIELD_MEDIC },

    { ITEM_PEACOCK_SWORD, TIER_UNCOMMON, PACK_SHOW_OFFS },
    { ITEM_PARADE_LANCE, TIER_UNCOMMON, PACK_SHOW_OFFS },
    { ITEM_GILDED_AXE, TIER_UNCOMMON, PACK_SHOW_OFFS },
    { ITEM_RIBBON_BOW, TIER_UNCOMMON, PACK_SHOW_OFFS },
    { ITEM_FIREWORKS, TIER_UNCOMMON, PACK_SHOW_OFFS },
    { ITEM_RED_RIBBON, TIER_RARE, PACK_SHOW_OFFS },

    { ITEM_SWORD_ZANBATO, TIER_COMMON, PACK_NO_ESCAPE },
    { ITEM_LANCE_HORSESLAYER, TIER_COMMON, PACK_NO_ESCAPE },
    { ITEM_AXE_HALBERD, TIER_COMMON, PACK_NO_ESCAPE },
    { ITEM_WEIGHTED_NET, TIER_UNCOMMON, PACK_NO_ESCAPE },
    { ITEM_STAFF_SLEEP, TIER_RARE, PACK_NO_ESCAPE },

    { ITEM_TORCH_AXE, TIER_UNCOMMON, PACK_TROUBLEMAKERS },
    { ITEM_FIRE_ARROWS, TIER_UNCOMMON, PACK_TROUBLEMAKERS },
    { ITEM_MATADOR, TIER_UNCOMMON, PACK_TROUBLEMAKERS },
    { ITEM_SALT_LANCE, TIER_UNCOMMON, PACK_TROUBLEMAKERS },
    { ITEM_FLASH, TIER_UNCOMMON, PACK_TROUBLEMAKERS },
    { ITEM_FROSTBITE, TIER_UNCOMMON, PACK_TROUBLEMAKERS },
    { ITEM_EMBER_RING, TIER_RARE, PACK_TROUBLEMAKERS },

    { ITEM_SWORD_LANCEREAVER, TIER_UNCOMMON, PACK_TURNCOATS },
    { ITEM_LANCE_AXEREAVER, TIER_UNCOMMON, PACK_TURNCOATS },
    { ITEM_AXE_SWORDREAVER, TIER_UNCOMMON, PACK_TURNCOATS },
    { ITEM_DARK_LUNA, TIER_UNCOMMON, PACK_TURNCOATS },
    { ITEM_AXE_SWORDSLAYER, TIER_RARE, PACK_TURNCOATS },

    { ITEM_GUARD_SWORD, TIER_UNCOMMON, PACK_STAND_FAST },
    { ITEM_GUARD_LANCE, TIER_UNCOMMON, PACK_STAND_FAST },
    { ITEM_GUARD_AXE, TIER_UNCOMMON, PACK_STAND_FAST },
    { ITEM_STAFF_BARRIER, TIER_UNCOMMON, PACK_STAND_FAST },
    { ITEM_LONG_TETHER, TIER_RARE, PACK_STAND_FAST },

    { ITEM_BEGGARS_BOWL, TIER_RARE, PACK_JUNK_HEAP },

    { ITEM_DEVIL_SWORD, TIER_UNCOMMON, PACK_DEATH_WISH },
    { ITEM_DEVIL_LANCE, TIER_UNCOMMON, PACK_DEATH_WISH },
    { ITEM_DARK_NOSFERATU, TIER_UNCOMMON, PACK_DEATH_WISH },
    { ITEM_AXE_DEVIL, TIER_RARE, PACK_DEATH_WISH },
    { ITEM_DARK_ECLIPSE, TIER_RARE, PACK_DEATH_WISH },
    { ITEM_SWORD_RUNESWORD, TIER_RARE, PACK_DEATH_WISH },
    { ITEM_CRACKED_MIRROR, TIER_RARE, PACK_DEATH_WISH },

    { ITEM_HEADSTONE, TIER_UNCOMMON, PACK_GRAVE_GOODS },
    { ITEM_DIRGE, TIER_UNCOMMON, PACK_GRAVE_GOODS },
    { ITEM_GRAVE_CANDLE, TIER_RARE, PACK_GRAVE_GOODS },

    { ITEM_AXE_GARM, TIER_RELIC, PACK_RELIC },
    { ITEM_LANCE_SIEGMUND, TIER_RELIC, PACK_RELIC },
    { ITEM_SWORD_AUDHULMA, TIER_RELIC, PACK_RELIC },
    { ITEM_BOW_NIDHOGG, TIER_RELIC, PACK_RELIC },
    { ITEM_ANIMA_EXCALIBUR, TIER_RELIC, PACK_RELIC },
    { ITEM_SWORD_SIEGLINDE, TIER_RELIC, PACK_RELIC },
    { ITEM_LANCE_VIDOFNIR, TIER_RELIC, PACK_RELIC },
    { ITEM_LIGHT_IVALDI, TIER_RELIC, PACK_RELIC },
    { ITEM_DARK_GLEIPNIR, TIER_RELIC, PACK_RELIC },
    { ITEM_STAFF_LATONA, TIER_RELIC, PACK_RELIC },
    { ITEM_DRAGONSTONE, TIER_RELIC, PACK_RELIC }, /* for the Beastmaster only */
    { 0 },
};

int Gear_TierOf(int item)
{
    int i;

    for (i = 0; gWares[i].item != 0; i++)
        if (gWares[i].item == ITEM_INDEX(item))
            return gWares[i].tier;

    return Kit_TierOf(item);
}

static CONST_DATA u8 sPrices[] = { 0, PRICE_COMMON, PRICE_UNCOMMON, PRICE_RARE, PRICE_LEGENDARY, 0 };

int Gear_Price(int item)
{
    int price = sPrices[Gear_TierOf(item)];

    return Gear_KindOf(item) == GEAR_WEAPON ? price : (price + 1) / 2;
}

bool Gear_IsForSale(int item)
{
    int tier = Gear_TierOf(item);

    return item != 0 && !Is_Claw(item) && Gear_KindOf(item) == GEAR_WEAPON && tier > TIER_NONE && tier < TIER_RELIC;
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

struct Unit * Gear_WornBy(int row)
{
    u16 * worn = Gear_Worn(row);
    int i;

    for (i = 0; i < Team_Size(); i++)
        if (worn >= Team_Get(i)->items && worn < Team_Get(i)->items + UNIT_ITEM_COUNT)
            return Team_Get(i);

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
    u32 packs; /* those that are open, a bit each */
};

static bool Fits(int i, int tier, const struct Wish * wish)
{
    int item = gWares[i].item;

    if (gWares[i].tier != tier || IsTaken(item, wish->taken, wish->count) || (wish->noBasics && i < BASICS))
        return FALSE;

    if (Gear_KindOf(item) != GEAR_WEAPON || !(wish->packs >> gWares[i].pack & 1))
        return FALSE;

    if (wish->unit != NULL)
        return Gear_CanUse(wish->unit, item) && GetItemMight(item) != 0;

    return Gear_TeamCanUse(item);
}

static int RollOfTier(int tier, const struct Wish * wish)
{
    int i, fitting = 0;

    for (i = 0; gWares[i].item != 0; i++)
        if (Fits(i, tier, wish))
            fitting++;

    if (fitting == 0)
        return 0;

    fitting = Rest_Roll(fitting);

    for (i = 0; gWares[i].item != 0; i++)
        if (Fits(i, tier, wish) && fitting-- == 0)
            break;

    return MakeNewItem(gWares[i].item);
}

/* The nearest from here down. Something twice is better than something above its tier, so if everything is
   taken, only what came last still counts as taken, and then not even that. */
static int RollDownFrom(int tier, struct Wish * wish)
{
    const u16 * taken = wish->taken;
    int count = wish->count;
    int item = 0, at;

    wish->packs = Pack_AllOpen();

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

int Gear_RollOther(int tier, const u16 * taken, int count)
{
    struct Wish wish;
    int item = Gear_RollWeapon(tier, NULL, taken, count);

    wish.unit = NULL;
    wish.taken = taken;
    wish.count = count;
    wish.noBasics = FALSE;
    wish.packs = Pack_AllOpen();

    if (IsTaken(ITEM_INDEX(item), taken, count))
        for (item = 0; item == 0 && tier < TIER_LEGENDARY;)
            item = RollOfTier(++tier, &wish);

    return item;
}

/* Never one of those that are taken: 0 if there is nothing else */
int Gear_RollStock(int tier, const u16 * taken, int count)
{
    struct Wish wish;
    int item;

    wish.unit = NULL;
    wish.taken = taken;
    wish.count = count;
    wish.noBasics = TRUE;
    item = Roll(tier, &wish);
    return IsTaken(ITEM_INDEX(item), taken, count) ? 0 : item;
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
