/* What a beast's trick and its forms do in a fight. docs/arena/HOUSES.md. Some are a class's power as well: classes.c asks
   Beast_HasPower for those. */

#include "beasts.h"
#include "moving.h"
#include "builds.h"
#include "charms.h"
#include "powers.h"
#include "trouble.h"
#include "bmitem.h"
#include "bmphase.h"

#define HOUND_DAMAGE 3
#define SPIDER_STEPS 2
#define GETS_UP_WITH 4 /* a quarter of their health */
#define BRUTE_DAMAGE 3
#define SPIT_COSTS 2
#define TRIANGLE_HIT 15 /* as the original's */

/* A bit for each of ours */
struct Used
{
    u8 bitten; /* a Nasty one has left its trouble. Since our turn began */
    u8 gotUp;  /* a Dead one. In this bout */
};

RUN_DATA static struct Used sUsed = { 0 };

#define BIT_FOR(unit) (1 << ((unit)->index - 1))

void Beasts_BoutBegins(void)
{
    sUsed.bitten = sUsed.gotUp = 0;
}

void Beasts_SideBegins(u8 * side)
{
    if (*side == FACTION_BLUE)
        sUsed.bitten = 0;
}

/* ---------------------------------------------------------------- numbers */

/* What of their armor or resistance counts. blow->damage has all of it taken off already. */
static int Counts(struct Blow * blow)
{
    struct Unit * from = &blow->from->unit;
    int counts = blow->to->battleDefense;

    if (Beast_HasForm(from, FORM_RUNED))
        counts = blow->to->terrainResistance + blow->to->unit.res;

    if (Beast_IsLegendForm(from, FORM_SHELLCRACKER))
        return 0;
    if (Beast_HasForm(from, FORM_SHELLCRACKER))
        return counts - counts / 2;

    return counts;
}

static void Bites(struct Blow * blow)
{
    struct Unit * from = &blow->from->unit;
    struct Unit * to = &blow->to->unit;
    int claws = blow->from->weaponBefore;

    if (Beast_KindOf(from) == BEAST_HOUND && (STRUCK(to) & ~(BIT_OF(from) | WAS_HIT)))
        blow->damage += HOUND_DAMAGE;

    if (Beast_HasForm(from, FORM_BRUTE))
        blow->damage += BRUTE_DAMAGE;

    blow->damage += blow->to->battleDefense - Counts(blow);

    if (Beast_HasForm(from, FORM_SPITTER)
        && RECT_DISTANCE(from->xPos, from->yPos, to->xPos, to->yPos) > (GetItemData(ITEM_INDEX(claws))->encodedRange & 0xF))
        blow->damage -= SPIT_COSTS;
}

void Beasts_ChangeBlow(struct Blow * blow)
{
    if (Is_OurBeast(&blow->from->unit))
        Bites(blow);

    if ((blow->from->weaponAttributes & IA_MAGIC) && Beast_IsLegendForm(&blow->to->unit, FORM_RUNED))
        blow->halved = TRUE;
}

/* There is nothing in Bones to hit. Behind everyone who adds a chance */
void Beasts_StopCrit(struct Blow * blow)
{
    if (Beast_KindOf(&blow->to->unit) != BEAST_BONES || !Is_OurPerson(&blow->to->unit))
        return;

    blow->crit = 0;
    blow->paidCrit = FALSE;
}

/* ---------------------------------------------------------------- the triangle */

static bool IsBlade(struct BattleUnit * bu)
{
    return bu->weaponBefore != 0 && bu->weaponType <= ITYPE_AXE;
}

static bool Turns(struct BattleUnit * from, struct BattleUnit * to)
{
    return IsBlade(to) && Beast_HasForm(&from->unit, FORM_TURNCOAT);
}

/* The original's: 1 if the first has the better of the second, -1 the other way around */
static int Triangle(int type, int other)
{
    static CONST_DATA u8 beats[] = {
        [ITYPE_SWORD] = ITYPE_AXE,
        [ITYPE_LANCE] = ITYPE_SWORD,
        [ITYPE_AXE] = ITYPE_LANCE,
        [ITYPE_BOW] = 0xFF,
        [ITYPE_STAFF] = 0xFF,
        [ITYPE_ANIMA] = ITYPE_LIGHT,
        [ITYPE_LIGHT] = ITYPE_DARK,
        [ITYPE_DARK] = ITYPE_ANIMA,
    };

    if (type >= ARRAY_COUNT(beats) || other >= ARRAY_COUNT(beats))
        return 0;

    return beats[type] == other ? 1 : beats[other] == type ? -1 : 0;
}

void Beasts_Triangle(struct BattleUnit * attacker, struct BattleUnit * defender)
{
    int better = Triangle(attacker->weaponType, defender->weaponType);

    /* Reavers turn it around, and twice as strong. Two of them turn it back */
    if ((attacker->weaponAttributes ^ defender->weaponAttributes) & IA_REVERTTRIANGLE)
        better *= -2;

    if (Turns(attacker, defender))
        better = ABS(better) > 1 ? 2 : 1;
    else if (Turns(defender, attacker))
        better = ABS(better) > 1 ? -2 : -1;

    if (better == 0) /* what they are may still stand there from before */
        return;

    attacker->wTriangleHitBonus = better * TRIANGLE_HIT;
    attacker->wTriangleDmgBonus = better;
    defender->wTriangleHitBonus = -better * TRIANGLE_HIT;
    defender->wTriangleDmgBonus = -better;
}

bool Beast_IsNotHitBack(struct BattleUnit * from, struct BattleUnit * to)
{
    return IsBlade(to) && Beast_IsLegendForm(&from->unit, FORM_TURNCOAT);
}

/* ---------------------------------------------------------------- what a bite leaves */

/* Everyone else of the pack is healed as much as the Leech itself */
static void FeedThePack(struct Unit * by, int amount)
{
    int i;

    for (i = FACTION_BLUE + 1; i <= TEAM_MOST && amount > 0; i++)
    {
        struct Unit * unit = GetUnit(i);

        if (Is_OnSand(unit) && unit->index != by->index && Is_OurBeast(unit))
            Power_Heals(by, unit, amount);
    }
}

void Beasts_SeeStrike(struct Strike * strike)
{
    struct Unit * from = strike->from;

    if (!strike->landed || !Is_OurBeast(from) || UNIT_FACTION(strike->to) != FACTION_RED)
        return;

    if (Beast_IsLegendForm(from, FORM_LEECH))
        FeedThePack(from, strike->damage / 2);

    if (strike->to->curHP == 0)
        return;

    if (Beast_HasForm(from, FORM_PINNER))
    {
        struct Fighter * fighter = Fighter_Of(strike->to);

        /* hit in a turn of their own, that one doesn't count */
        fighter->slowed = 1 + (gPlaySt.faction == FACTION_RED);
        fighter->pinned = Beast_IsLegendForm(from, FORM_PINNER) ? PINNED_FAST : PINNED;
    }

    if (Beast_HasForm(from, FORM_NASTY)
        && (!(sUsed.bitten & BIT_FOR(from)) || Beast_IsLegendForm(from, FORM_NASTY)))
    {
        sUsed.bitten |= BIT_FOR(from);
        Beast_Leaves(from, strike);
    }
}

/* ---------------------------------------------------------------- steps and reach */

void Beasts_ShortenSteps(struct Steps * steps)
{
    int i;

    if (UNIT_FACTION(steps->unit) != FACTION_RED)
        return;

    for (i = FACTION_BLUE + 1; i <= TEAM_MOST; i++)
    {
        struct Unit * unit = GetUnit(i);

        if (Is_OurBeast(unit) && Beast_KindOf(unit) == BEAST_SPIDER && Is_OnSand(unit)
            && Charm_Reaches(unit, steps->unit->xPos, steps->unit->yPos))
        {
            steps->movement = steps->movement > SPIDER_STEPS ? steps->movement - SPIDER_STEPS : 0;
            return;
        }
    }
}

int Beast_Further(struct Unit * unit, int item)
{
    if (!Is_Claw(item) || !Beast_HasForm(unit, FORM_SPITTER))
        return 0;

    return Beast_IsLegendForm(unit, FORM_SPITTER) ? 2 : 1;
}

bool Beast_Floats(struct Unit * unit)
{
    return Is_OurPerson(unit) && Beast_KindOf(unit) == BEAST_EYE;
}

/* ---------------------------------------------------------------- the Dead one */

bool Beast_GetsUp(struct Unit * unit)
{
    if (!Is_OurPerson(unit) || Beast_KindOf(unit) != BEAST_DEAD_ONE || (sUsed.gotUp & BIT_FOR(unit)))
        return FALSE;

    if (Floor_IsGone(unit->xPos, unit->yPos))
        return FALSE;

    sUsed.gotUp |= BIT_FOR(unit);
    unit->curHP = (unit->maxHP + GETS_UP_WITH - 1) / GETS_UP_WITH;

    /* Battle pictures take whoever was struck down off the sand. Whoever is acting comes back by themselves */
    if (unit != gActiveUnit)
        unit->state &= ~US_HIDDEN;

    News_Say(unit, MSG_GETS_UP, 0);
    return TRUE;
}
