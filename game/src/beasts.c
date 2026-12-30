/* What beasts are, and what they eat and become. beasts.h explains. */

#include "beasts.h"
#include "unlocks.h"
#include "classes.h"
#include "gear.h"
#include "packs.h"
#include "rest.h"
#include "trouble.h"
#include "weapons.h"
#include "bmitem.h"

#define FEW_USES 4 /* what comes off the junk heap has no more. It is one tier better than it was rolled, and feeds as if not */

struct Kind
{
    u8 small, big; /* JOB_ */
    u8 claws;
    u8 power; /* JOB_ of the class whose power is its trick, or 0 */
};

static CONST_DATA struct Kind sKinds[BEAST_KINDS] = {
    [BEAST_HOUND] = { JOB_HOUND, JOB_GREAT_HOUND, ITEM_FANGS, 0 },
    [BEAST_SPIDER] = { JOB_SPIDER, JOB_GREAT_SPIDER, ITEM_STINGER, 0 },
    [BEAST_DEAD_ONE] = { JOB_DEAD_ONE, JOB_GREAT_DEAD, ITEM_ROTTEN_CLAWS, 0 },
    [BEAST_BONES] = { JOB_BONES, JOB_GREAT_BONES, ITEM_BONE_BLADE, 0 },
    [BEAST_EYE] = { JOB_EYE, JOB_GREAT_EYE, ITEM_EVIL_GLARE, 0 },
    [BEAST_WINGED] = { JOB_WINGED, JOB_GREAT_WINGED, ITEM_TALONS, JOB_WYVERN_LORD },
    [BEAST_HORNED] = { JOB_HORNED, JOB_GREAT_HORNED, ITEM_HORNS, JOB_GREAT_KNIGHT },
};

/* ---------------------------------------------------------------- what it is */

int Beast_KindOf(struct Unit * unit)
{
    int i;

    if (unit->pClassData == NULL)
        return BEAST_NONE;

    for (i = BEAST_NONE + 1; i < BEAST_KINDS; i++)
        if (unit->pClassData->number == sKinds[i].small || unit->pClassData->number == sKinds[i].big)
            return i;

    return BEAST_NONE;
}

bool Is_Beast(struct Unit * unit)
{
    return Beast_KindOf(unit) != BEAST_NONE;
}

bool Is_OurBeast(struct Unit * unit)
{
    return Is_OurPerson(unit) && Is_Beast(unit);
}

int Beast_Job(int kind, bool isBig)
{
    return isBig ? sKinds[kind].big : sKinds[kind].small;
}

bool Beast_IsOpen(int kind)
{
    return Unlock_IsOpen(LOCK_BEAST, kind);
}

int Beast_Trick(struct Unit * unit)
{
    return sKinds[Beast_KindOf(unit)].small;
}

bool Beast_HasPower(struct Unit * unit, int job)
{
    int kind = Beast_KindOf(unit);

    if (job == 0 || kind == BEAST_NONE)
        return FALSE;

    return job == sKinds[kind].small || job == sKinds[kind].power
        || (job == JOB_SWORDMASTER && Beast_HasForm(unit, FORM_FRENZIED))
        || (job == JOB_DRUID && Beast_HasForm(unit, FORM_LEECH));
}

/* A legendary Leech heals the pack, and no Druid does that. So it isn't here. */
bool Beast_IsLegendPower(struct Unit * unit, int job)
{
    return (job == JOB_SWORDMASTER && Beast_IsLegendForm(unit, FORM_FRENZIED))
        || (job == JOB_WARRIOR && Beast_IsLegendForm(unit, FORM_BRUTE));
}

/* ---------------------------------------------------------------- claws */

bool Is_Claw(int item)
{
    int i;

    for (i = BEAST_NONE + 1; i < BEAST_KINDS; i++)
        if (ITEM_INDEX(item) == sKinds[i].claws)
            return TRUE;

    return FALSE;
}

int Claws_Of(int job)
{
    int i;

    for (i = BEAST_NONE + 1; i < BEAST_KINDS; i++)
        if (sKinds[i].small == job || sKinds[i].big == job)
            return sKinds[i].claws;

    return 0;
}

int Beast_Claws(struct Unit * unit)
{
    return Is_Beast(unit) ? unit->items[0] : 0;
}

void Beast_Arm(struct Unit * unit, int tier)
{
    int i;

    unit->items[0] = sKinds[Beast_KindOf(unit)].claws | tier << 8;

    for (i = 1; i < UNIT_ITEM_COUNT; i++)
        unit->items[i] = 0;
}

/* The original's only looks in the table. */
int Claws_Might(int item)
{
    static CONST_DATA u8 might[] = { 7, 7, 10, 13, 14, 16 }; /* by TIER_ */

    if (Is_Claw(item))
        return might[item >> 8 < ARRAY_COUNT(might) ? item >> 8 : 0];

    return GetItemData(ITEM_INDEX(item))->might;
}

/* ---------------------------------------------------------------- food */

static int PackOf(int item)
{
    int i;

    for (i = 0; gWares[i].item != 0; i++)
        if (gWares[i].item == ITEM_INDEX(item))
            return gWares[i].pack;

    return PACK_NONE;
}

int Food_Of(int item)
{
    static CONST_DATA u8 packs[PACK_KINDS] = {
        [PACK_BLOOD_SHOW] = FORM_FRENZIED,
        [PACK_ARMOR_BUSTER] = FORM_SHELLCRACKER,
        [PACK_LONG_ARM] = FORM_SPITTER,
        [PACK_NO_ESCAPE] = FORM_PINNER,
        [PACK_TROUBLEMAKERS] = FORM_NASTY,
        [PACK_TURNCOATS] = FORM_TURNCOAT,
    };
    int pack;

    if (item == 0 || Gear_KindOf(item) != GEAR_WEAPON || Is_Claw(item))
        return FORM_NONE;

    if (GetItemType(item) == ITYPE_STAFF || GetItemWeaponEffect(item) == WPN_EFFECT_HPDRAIN)
        return FORM_LEECH;

    pack = PackOf(item);

    if (packs[pack] != FORM_NONE)
        return packs[pack];

    switch (GetItemType(item))
    {
    case ITYPE_BOW:
        return FORM_SPITTER;

    case ITYPE_ANIMA:
    case ITYPE_LIGHT:
    case ITYPE_DARK:
        return FORM_RUNED;
    }

    return FORM_BRUTE;
}

bool Beast_CanEat(int item)
{
    return Food_Of(item) != FORM_NONE || ITEM_INDEX(item) == ITEM_DRAGONSTONE;
}

int Food_Tier(int item)
{
    int tier = Gear_TierOf(item);

    if (!(GetItemAttributes(item) & IA_UNBREAKABLE) && GetItemMaxUses(item) > FEW_USES && GetItemUses(item) <= FEW_USES)
        tier--;

    return tier < TIER_COMMON ? TIER_COMMON : tier;
}

/* ---------------------------------------------------------------- what is written down of it */

#define LOW(byte) ((byte) & 15)
#define HIGH(byte) ((byte) >> 4)

int Beast_Ate(const struct Mate * mate, int which)
{
    return which == 0 ? LOW(mate->practice[0]) : which == 1 ? HIGH(mate->practice[0]) : LOW(mate->practice[1]);
}

int Beast_Form(const struct Mate * mate, int which)
{
    return which == 0 ? HIGH(mate->practice[1]) : LOW(mate->practice[2]);
}

void Beast_SetForm(struct Mate * mate, int which, int form)
{
    if (which == 0)
        mate->practice[1] = LOW(mate->practice[1]) | form << 4;
    else
        mate->practice[2] = (mate->practice[2] & 0xF0) | form;
}

#define WHICH_LEGEND(mate) ((mate)->practice[2] >> 4 & 3) /* 0 for none, 1 or 2 */
#define ATE_THE_STONE 0x40

int Beast_Legend(const struct Mate * mate)
{
    return WHICH_LEGEND(mate) != 0 ? Beast_Form(mate, WHICH_LEGEND(mate) - 1) : FORM_NONE;
}

void Beast_SetLegend(struct Mate * mate, int form)
{
    mate->practice[2] = (mate->practice[2] & ~0x30) | (form == Beast_Form(mate, 0) ? 1 : 2) << 4;
}

static int Borrowed(const struct Mate * mate)
{
    return LOW(mate->spare);
}

static void Borrow(struct Mate * mate, int form)
{
    mate->spare = (mate->spare & 0xF0) | form;
}

/* TROUBLE_, or -1 */
static int TroubleIn(const struct Mate * mate)
{
    return HIGH(mate->spare) - 1;
}

bool Beast_HasForm(struct Unit * unit, int form)
{
    struct Mate * mate;

    if (!Is_OurBeast(unit))
        return FALSE;

    mate = Team_Mate(unit);
    return Beast_Form(mate, 0) == form || Beast_Form(mate, 1) == form || Borrowed(mate) == form;
}

bool Beast_IsLegendForm(struct Unit * unit, int form)
{
    return Is_OurBeast(unit) && Beast_Legend(Team_Mate(unit)) == form;
}

/* A Nasty one's bite, once a turn. Only the last trouble that it ate */
void Beast_Leaves(struct Unit * unit, struct Strike * strike)
{
    int trouble = TroubleIn(Team_Mate(unit));

    if (trouble >= 0)
        Trouble_Give(strike->to, trouble, unit);
}

/* ---------------------------------------------------------------- eating */

/* The newest first, and each only once */
static void Remember(struct Mate * mate, int food)
{
    int belly[BELLY + 1];
    int i, count = 1;

    belly[0] = food;
    belly[1] = belly[2] = FORM_NONE;

    for (i = 0; i < BELLY; i++)
        if (Beast_Ate(mate, i) != food && Beast_Ate(mate, i) != FORM_NONE)
            belly[count++] = Beast_Ate(mate, i);

    mate->practice[0] = belly[0] | belly[1] << 4;
    mate->practice[1] = (mate->practice[1] & 0xF0) | belly[2];
}

void Beast_Digests(struct Unit * unit, struct Mate * mate, int item)
{
    int food = Food_Of(item);
    int tier = Food_Tier(item);
    struct Meal meal;

    if (tier > unit->items[0] >> 8)
        unit->items[0] = ITEM_INDEX(unit->items[0]) | tier << 8;

    if (food == FORM_NONE)
    {
        mate->practice[2] |= ATE_THE_STONE;
        return;
    }

    Remember(mate, food);

    meal.unit = unit;
    meal.food = food;
    Tell_ate(&meal);

    if (Weapon_Trouble(item) >= 0)
        mate->spare = LOW(mate->spare) | (Weapon_Trouble(item) + 1) << 4;

    if ((mate->practice[2] & ATE_THE_STONE) && (gRun.step == STEP_FIGHT || gRun.step == STEP_NONE))
        Borrow(mate, food);
}

void Beast_Eats(struct Unit * unit, int item)
{
    Beast_Digests(unit, Team_Mate(unit), item);
    unit->curHP += A_Third(unit->maxHP);

    if (unit->curHP > unit->maxHP)
        unit->curHP = unit->maxHP;
}

void Beast_Fatten(struct Mate * mate)
{
    int i;

    for (i = 0; i < BELLY; i++)
        Remember(mate, FORM_BRUTE + Rest_Roll(FORM_END - FORM_BRUTE)); /* the same again adds nothing */

    mate->spare = (1 + Rest_Roll(TROUBLES)) << 4;
}

/* What the Dragonstone lends goes with the bout. */
void Beasts_BoutEnds(void)
{
    int i;

    for (i = FACTION_BLUE + 1; i <= TEAM_MOST; i++)
        if (Is_OurBeast(GetUnit(i)))
            Borrow(Team_Mate(GetUnit(i)), FORM_NONE);
}

int Beast_Offers(const struct Mate * mate, u8 * offers)
{
    int i, count = 0;

    for (i = 0; i < BELLY; i++)
        if (Beast_Ate(mate, i) != FORM_NONE && Beast_Ate(mate, i) != Beast_Form(mate, 0))
            offers[count++] = Beast_Ate(mate, i);

    if (count == 0)
        offers[count++] = FORM_BRUTE;

    return count;
}
