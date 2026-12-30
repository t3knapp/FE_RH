/* The charms that change a blow, a strike or what someone may do. charm_moves.c has those that move people, and
   trading places. docs/arena/CHARMS.md, and PACKS.md for the six that packs hold.

   Only our side carries any. */

#include "charms.h"
#include "consumables.h"
#include "crowd.h"
#include "gear.h"
#include "loot.h"
#include "trouble.h"
#include "bmbattle.h"
#include "bmitem.h"
#include "bmtarget.h"
#include "bmmap.h"

/* What is remembered of each of ours during a bout */
enum
{
    MIRROR_BROKE = 1, /* the first hit has come */
    HAND_SPENT = 2,
    HAS_ROSE = 4,     /* they go again this turn, with the Rose */
    HAS_HOPPED = 8,   /* this turn */
};

RUN_DATA static u8 sNotes[MOST_FIGHTERS] = { 0 };

static u8 * NotesOf(struct Unit * unit)
{
    int place = (unit->index & 0x3F) - 1;

    return &sNotes[place < MOST_FIGHTERS ? place : MOST_FIGHTERS - 1];
}

static s8 IsOurs(struct Unit * unit)
{
    return UNIT_FACTION(unit) == FACTION_BLUE && (unit->index & 0x3F) != 0;
}

s8 Charm_Has(struct Unit * unit, int item)
{
    int i;

    if (!IsOurs(unit))
        return FALSE;

    for (i = 0; i < UNIT_ITEM_COUNT; i++)
        if (ITEM_INDEX(unit->items[i]) == item)
            return TRUE;

    return FALSE;
}

s8 Charm_Reaches(struct Unit * helper, int x, int y)
{
    int dx = ABS(helper->xPos - x);
    int dy = ABS(helper->yPos - y);

    return dx + dy == 1 || (dx == 1 && dy == 1 && Charm_Has(helper, ITEM_TALL_PLUME));
}

int Charm_RaisedHealth(struct Unit * by, struct Unit * unit, int health)
{
    return Charm_Has(by, ITEM_GRAVE_CANDLE) ? GetUnitMaxHp(unit) : health;
}

s8 Charm_DrinksFire(struct Unit * unit)
{
    return Charm_Has(unit, ITEM_EMBER_RING);
}

void Charms_BoutBegins(void)
{
    CpuFill16(0, sNotes, sizeof(sNotes));
}

void Charms_SideBegins(u8 * side)
{
    int i;

    for (i = 0; i < MOST_FIGHTERS; i++)
        sNotes[i] &= ~(HAS_ROSE | HAS_HOPPED);
}

/* ---------------------------------------------------------------- the numbers of a blow */

/* Captains that the team has spared this run, before the chain was found too */
static int Links(struct Unit * unit)
{
    if (!Charm_Has(unit, ITEM_BROKEN_CHAIN))
        return 0;

    return gSparedCount < CHAIN_MOST ? gSparedCount : CHAIN_MOST;
}

void Charms_ChangeBlow(struct Blow * blow)
{
    struct Unit * from = &blow->from->unit;
    int weapon = blow->from->weapon;

    blow->damage += Links(from);

    if (!(blow->from->weaponAttributes & IA_MAGIC)) /* defense is no help against magic */
        blow->damage -= Links(&blow->to->unit);

    if (Charm_Has(from, ITEM_BEGGARS_BOWL) && weapon != 0 && !(GetItemAttributes(weapon) & IA_UNBREAKABLE)
        && GetItemUses(weapon) <= BOWL_USES)
        blow->damage += BOWL_DAMAGE;

    if (IsOurs(from) && (*NotesOf(from) & HAS_ROSE) && Charm_Has(from, ITEM_THROWN_ROSE) && blow->from == &gBattleActor)
    {
        blow->damage += ROSE_DAMAGE;
        blow->alwaysHits = TRUE;
    }
}

/* Told after everyone else who might halve it: a hit is halved only once. */
void Charms_ShareBlow(struct Blow * blow)
{
    struct Unit * to = &blow->to->unit;
    int i, lost, half;

    if (blow->halved || blow->damage <= 0 || !IsOurs(to))
        return;

    /* What they have lost in this exchange so far, somebody else has too */
    lost = GetUnit(to->index)->curHP - to->curHP;
    half = blow->damage / 2;

    for (i = FACTION_BLUE + 1; i <= FACTION_BLUE + MOST_FIGHTERS; i++)
    {
        struct Unit * friend = GetUnit(i);

        if (i == to->index || !UNIT_IS_VALID(friend) || (friend->state & (US_HIDDEN | US_DEAD | US_NOT_DEPLOYED)))
            continue;

        if (!Charm_Has(friend, ITEM_YOKE) || RECT_DISTANCE(friend->xPos, friend->yPos, to->xPos, to->yPos) != 1)
            continue;

        if (friend->curHP <= lost + half)
            continue;

        blow->halved = TRUE;
        blow->sharer = i;
        return;
    }
}

void Charms_Answer(struct Answer * answer)
{
    if (Charm_Has(&answer->unit->unit, ITEM_RED_RIBBON))
        answer->no = TRUE;
}

/* ---------------------------------------------------------------- after a strike */

void Charms_SeeStrike(struct Strike * strike)
{
    struct Unit * sharer = strike->sharer != 0 ? GetUnit(strike->sharer) : NULL;

    if (!strike->landed)
        return;

    /* A paid critical earns nothing by itself, so nothing on top either */
    if (strike->crit && !strike->paidCrit && !strike->hittingBack && Charm_Has(strike->from, ITEM_RED_RIBBON))
        Crowd_Cheer(1);

    /* A critical was twice as much as anyone could tell beforehand. It never takes their last point */
    if (sharer != NULL && strike->shared != 0 && sharer->curHP > 1)
        Harm_Later(sharer, strike->from, strike->shared < sharer->curHP ? strike->shared : sharer->curHP - 1, HARM_SPLASH);

    if (strike->damage != 0 && Charm_Has(strike->to, ITEM_CRACKED_MIRROR) && !(*NotesOf(strike->to) & MIRROR_BROKE))
    {
        *NotesOf(strike->to) |= MIRROR_BROKE;

        if (strike->from->curHP != 0)
            Harm_Later(strike->from, strike->to, strike->damage, HARM_SPLASH);
    }
}

void Charms_SeeEncore(struct Unit * unit)
{
    *NotesOf(unit) |= HAS_ROSE;
}

/* ---------------------------------------------------------------- what is only had once */

s8 Charm_CanHop(struct Unit * unit)
{
    return !(*NotesOf(unit) & HAS_HOPPED);
}

void Charm_Hops(struct Unit * unit)
{
    *NotesOf(unit) |= HAS_HOPPED;
}

s8 Charm_HasSpareHand(struct Unit * unit)
{
    return Charm_Has(unit, ITEM_SPARE_HAND) && !(*NotesOf(unit) & HAND_SPENT);
}

void Charm_UseSpareHand(struct Unit * unit)
{
    *NotesOf(unit) |= HAND_SPENT;
}

/* ---------------------------------------------------------------- the Tall Plume */

static s8 IsHurtFriend(struct Unit * unit, struct Unit * other)
{
    return other != NULL && !(other->state & US_RESCUED) && AreUnitsAllied(unit->index, other->index)
        && GetUnitCurrentHp(other) < GetUnitMaxHp(other);
}

/* Whom a staff for the next tile can heal */
void Charms_ListAdjacentHeal(struct Unit * unit)
{
    int x, y;

    BmMapFill(gBmMapRange, 0);
    InitTargets(unit->xPos, unit->yPos);

    for (y = unit->yPos - 1; y <= unit->yPos + 1; y++)
        for (x = unit->xPos - 1; x <= unit->xPos + 1; x++)
        {
            if (x < 0 || y < 0 || x >= gBmMapSize.x || y >= gBmMapSize.y || !Charm_Reaches(unit, x, y))
                continue;

            if (gBmMapUnit[y][x] != 0 && IsHurtFriend(unit, GetUnit(gBmMapUnit[y][x])))
                AddTarget(x, y, gBmMapUnit[y][x], 0);
        }
}
