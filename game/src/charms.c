/* The charms that change a blow, a strike or what someone may do. charm_moves.c has those that move people, and
   trading places. docs/arena/CHARMS.md, and PACKS.md for the six that packs hold.

   Only our side carries any. */

#include "charms.h"
#include "crowdpleaser.h"
#include "classes.h"
#include "consumables.h"
#include "crowd.h"
#include "gear.h"
#include "houses.h"
#include "loot.h"
#include "rest.h"
#include "run.h"
#include "trouble.h"
#include "bmbattle.h"
#include "bmitem.h"
#include "bmtarget.h"
#include "bmphase.h"
#include "uiselecttarget.h"
#include "bmmap.h"

void TryAddUnitToBarrierTargetList(struct Unit * unit);

RUN_DATA static u8 sNotes[MOST_FIGHTERS] = { 0 };

u8 * Charm_NotesOf(struct Unit * unit)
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
        sNotes[i] &= MIRROR_BROKE | HAND_SPENT;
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

    if (IsOurs(from) && (*Charm_NotesOf(from) & HAS_ROSE) && Charm_Has(from, ITEM_THROWN_ROSE) && blow->from == &gBattleActor)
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

    if (blow->halved || blow->damage <= 0 || !IsOurs(to) || Bar_IsOn())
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

    if (strike->damage != 0 && Charm_Has(strike->to, ITEM_CRACKED_MIRROR) && !(*Charm_NotesOf(strike->to) & MIRROR_BROKE))
    {
        *Charm_NotesOf(strike->to) |= MIRROR_BROKE;

        if (strike->from->curHP != 0)
            Harm_Later(strike->from, strike->to, Bar_Covers(strike->to) ? strike->full : strike->damage, HARM_SPLASH);
    }
}

/* A turn of their own, all over again */
void Charms_SeeEncore(struct Unit * unit)
{
    *Charm_NotesOf(unit) &= ~(HAS_SWAPPED | HAND_BUSY);
    *Charm_NotesOf(unit) |= HAS_ROSE;
}

/* ---------------------------------------------------------------- what is only had once */

s8 Charm_HasSpareHand(struct Unit * unit)
{
    return Charm_Has(unit, ITEM_SPARE_HAND) && !(*Charm_NotesOf(unit) & HAND_SPENT);
}

void Charm_UseSpareHand(struct Unit * unit)
{
    *Charm_NotesOf(unit) |= HAND_SPENT | HAND_BUSY;
}

/* A trick costs their action like a staff does */
void Charms_FreeTrick(struct TrickCost * cost)
{
    if (cost->free || !Charm_HasSpareHand(cost->from))
        return;

    Charm_UseSpareHand(cost->from);
    cost->free = TRUE;
}

/* ---------------------------------------------------------------- who would want one */

/* Whose power or trick does something for those beside them, and who gets somebody back up. Between two bouts nobody
   stands anywhere, so only their own count and not what Sieglinde shares. */
static bool HelpsBeside(struct Unit * unit)
{
    return unit->ranks[ITYPE_STAFF] != 0 || Power_Own(unit, JOB_SHIELD) || Power_Own(unit, JOB_SURGEON)
        || Power_Own(unit, JOB_GENERAL) || Power_Own(unit, JOB_VALKYRIE);
}

static bool Raises(struct Unit * unit)
{
    return Power_Own(unit, JOB_NECROMANCER) || Power_IsLegend(unit, JOB_BISHOP);
}

bool Charm_Fits(int item)
{
    int i;

    switch (ITEM_INDEX(item))
    {
    case ITEM_YOKE: /* no use for a team that shares everything already */
        return Team_Size() > 1 && !Bar_IsHouse();

    case ITEM_LONG_TETHER:
        return Team_Size() > 1;

    case ITEM_TALL_PLUME:
        if (gRun.house == HOUSE_BEASTMASTER) /* they feed those beside them */
            return Team_Size() > 1;

        for (i = 0; i < Team_Size(); i++)
            if (HelpsBeside(Team_Get(i)))
                return Team_Size() > 1;
        return FALSE;

    case ITEM_GRAVE_CANDLE:
        for (i = 0; i < Team_Size(); i++)
            if (Raises(Team_Get(i)))
                return TRUE;
        return FALSE;
    }

    return TRUE;
}

/* ---------------------------------------------------------------- the Tall Plume */

void Charm_ForEachBeside(struct Unit * helper, void (* func)(struct Unit * unit))
{
    int x, y;

    BmMapFill(gBmMapRange, 0);
    InitTargets(helper->xPos, helper->yPos);

    for (y = helper->yPos - 1; y <= helper->yPos + 1; y++)
        for (x = helper->xPos - 1; x <= helper->xPos + 1; x++)
            if (x >= 0 && y >= 0 && x < gBmMapSize.x && y < gBmMapSize.y && gBmMapUnit[y][x] != 0
                && Charm_Reaches(helper, x, y))
                func(GetUnit(gBmMapUnit[y][x]));
}

static void AddHurt(struct Unit * unit)
{
    if (!(unit->state & US_RESCUED) && AreUnitsAllied(gSubjectUnit->index, unit->index)
        && Can_BeMended(unit))
        AddTarget(unit->xPos, unit->yPos, unit->index, 0);
}

/* Whom a staff for the next tile can heal */
void Charms_ListAdjacentHeal(struct Unit * unit)
{
    gSubjectUnit = unit;
    Charm_ForEachBeside(unit, AddHurt);
}

/* And whom the Barrier staff can help */
void Charms_ListBarrier(struct Unit * unit)
{
    gSubjectUnit = unit;
    Charm_ForEachBeside(unit, TryAddUnitToBarrierTargetList);
}
