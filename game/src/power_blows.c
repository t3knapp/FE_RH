/* What class powers do to the numbers of a blow. docs/arena/classes/classes.md has the rules. */

#include "powers.h"
#include "charms.h"
#include "crowd.h"
#include "trouble.h"
#include "bmitem.h"
#include "bmmap.h"
#include "bmmind.h"
#include "relics.h"

s8 Old_IsItemEffectiveAgainst(u16 item, struct Unit * unit);

#define BLADE_CRIT 10
#define CRUSHER_DAMAGE 3
#define SHIELD_TAKES 2
#define SPEAR_DAMAGE 3
#define ARCHER_CRIT 10
#define SWORDMASTER_CRIT 15
#define SWORDMASTER_TIMES 3
#define HERO_ROAR 5 /* a legend hits harder for each point above */
#define BERSERKER_HEALTH 4
#define BERSERKER_ROAR 8
#define WARRIOR_DAMAGE 3
#define GENERAL_TAKES 3
#define GENERAL_OWN 2
#define ARROWS_HURT 5
#define SNIPER_CRIT 10
#define RANGER_DAMAGE 4
#define VALKYRIE_DAMAGE 3

RUN_DATA struct Powers gPowers = { 0 };

bool Is_OnSand(struct Unit * unit)
{
    return unit != NULL && UNIT_IS_VALID(unit) && unit->curHP != 0
        && !(unit->state & (US_DEAD | US_NOT_DEPLOYED | US_RESCUED));
}

/* Someone in this blow stands where the battle says, and may not have walked there yet. */
static bool IsAt(struct Blow * blow, struct Unit * unit, int x, int y)
{
    if (unit->index == blow->from->unit.index)
        unit = &blow->from->unit;
    else if (unit->index == blow->to->unit.index)
        unit = &blow->to->unit;

    return unit->xPos == x && unit->yPos == y;
}

static int CountBeside(struct Blow * blow, int side, int x, int y)
{
    int i, count = 0;

    for (i = side + 1; i < side + 0x40; i++)
    {
        struct Unit * unit = GetUnit(i);

        if (Is_OnSand(unit)
            && (IsAt(blow, unit, x - 1, y) || IsAt(blow, unit, x + 1, y) || IsAt(blow, unit, x, y - 1)
                || IsAt(blow, unit, x, y + 1)))
            count++;
    }

    return count;
}

/* The best that a teammate beside this one of ours has: 0, SHIELD_TAKES or GENERAL_TAKES, and 0xFF if nothing hurts */
static int Cover(struct Unit * unit)
{
    int i, best = 0;

    for (i = FACTION_BLUE + 1; i <= TEAM_MOST; i++)
    {
        struct Unit * mate = GetUnit(i);

        if (!Is_OnSand(mate) || mate->index == unit->index || !Charm_Reaches(mate, unit->xPos, unit->yPos))
            continue;

        if (Power_IsLegend(mate, JOB_GENERAL))
            return 0xFF;

        if (Power_Has(mate, JOB_GENERAL))
            best = GENERAL_TAKES;
        else if (best == 0 && Power_Has(mate, JOB_SHIELD))
            best = SHIELD_TAKES;
    }

    return best;
}

static bool HasValkyrie(struct Unit * unit)
{
    int i;

    for (i = FACTION_BLUE + 1; i <= TEAM_MOST; i++)
    {
        struct Unit * mate = GetUnit(i);

        if (Is_OnSand(mate) && mate->index != unit->index
            && (Power_IsLegend(mate, JOB_VALKYRIE)
                || (Charm_Reaches(mate, unit->xPos, unit->yPos) && Power_Has(mate, JOB_VALKYRIE))))
            return TRUE;
    }

    return FALSE;
}

static bool HasTeammateAcross(struct Blow * blow)
{
    struct Unit * from = &blow->from->unit;
    struct Unit * to = &blow->to->unit;
    int x = 2 * to->xPos - from->xPos;
    int y = 2 * to->yPos - from->yPos;
    int i;

    if (RECT_DISTANCE(from->xPos, from->yPos, to->xPos, to->yPos) != 1)
        return FALSE;

    for (i = FACTION_BLUE + 1; i < FACTION_GREEN; i++)
    {
        struct Unit * mate = GetUnit(i);

        if (Is_OnSand(mate) && mate->index != from->index && IsAt(blow, mate, x, y))
            return TRUE;
    }

    return FALSE;
}

static void Ours(struct Blow * blow)
{
    struct Unit * from = &blow->from->unit;
    struct Unit * to = &blow->to->unit;
    bool attacks = blow->from == &gBattleActor;

    if (HasValkyrie(from))
        blow->damage += VALKYRIE_DAMAGE;

    if (!Is_OurPerson(from))
        return;

    if (Power_Has(from, JOB_BLADE))
        blow->crit += BLADE_CRIT;

    if (attacks && blow->already == 0 && !(STRUCK(to) & WAS_HIT) && Power_Has(from, JOB_CRUSHER))
        blow->damage += CRUSHER_DAMAGE;

    if (Power_Has(from, JOB_SPEAR) && HasTeammateAcross(blow))
        blow->damage += SPEAR_DAMAGE;

    if (to->curHP < to->maxHP && Power_Has(from, JOB_ARCHER))
        blow->crit += ARCHER_CRIT;

    if (Power_Has(from, JOB_SWORDMASTER))
    {
        blow->crit += SWORDMASTER_CRIT;

        if (blow->times < SWORDMASTER_TIMES && !Power_IsSmall(from, JOB_SWORDMASTER))
            blow->times = SWORDMASTER_TIMES;
    }

    if (gCrowd.roar > HERO_ROAR && Power_IsLegend(from, JOB_HERO))
        blow->damage += gCrowd.roar - HERO_ROAR;

    if (from->curHP < from->maxHP && Power_Has(from, JOB_BERSERKER))
        blow->damage += (from->maxHP - from->curHP) / BERSERKER_HEALTH;

    if (Power_Has(from, JOB_WARRIOR))
        blow->damage += WARRIOR_DAMAGE * CountBeside(blow, FACTION_RED, from->xPos, from->yPos);

    if (attacks && from->index == gActiveUnitId && Power_Has(from, JOB_GREAT_KNIGHT))
        blow->damage += gActionData.moveCount;

    if (attacks && (blow->to->weapon == 0 || Fighter_Of(to)->hasHitBack) && Power_Has(from, JOB_SNIPER))
        blow->crit += SNIPER_CRIT;

    if ((Trouble_IsStuck(to) || Trouble_Has(to, TROUBLE_LURED) || (STRUCK(to) & ~(BIT_OF(from) | WAS_HIT)))
        && Power_Has(from, JOB_RANGER))
        blow->damage += RANGER_DAMAGE;
}

static void Theirs(struct Blow * blow)
{
    struct Unit * to = &blow->to->unit;
    int cover = Cover(to);

    if (cover != 0xFF)
        blow->damage -= cover;

    if (!Is_OurPerson(to))
        return;

    if (Power_Has(to, JOB_GENERAL))
        blow->damage -= GENERAL_OWN;

    if (blow->from->weaponType == ITYPE_BOW && Power_Has(to, JOB_WYVERN_LORD))
        blow->damage += ARROWS_HURT;

    if (gCrowd.roar >= BERSERKER_ROAR && Power_IsLegend(to, JOB_BERSERKER))
        blow->endures = ENDURES_ALWAYS;
}

SCRATCH_DATA static u8 sStays = 0;

void Powers_Stays(struct Unit * unit)
{
    sStays = unit != NULL ? unit->index : 0;
}

void Powers_ChangeBlow(struct Blow * blow)
{
    if (sStays != 0 && sStays == (u8) blow->from->unit.index)
    {
        blow->from->unit.xPos = GetUnit(sStays)->xPos;
        blow->from->unit.yPos = GetUnit(sStays)->yPos;
    }

    if (UNIT_FACTION(&blow->from->unit) == FACTION_BLUE)
        Ours(blow);
    else if (UNIT_FACTION(&blow->to->unit) == FACTION_BLUE)
        Theirs(blow);
}

/* Behind everyone who adds something */
void Powers_StopBlow(struct Blow * blow)
{
    struct Unit * to = &blow->to->unit;

    if (UNIT_FACTION(to) != FACTION_BLUE)
        return;

    if (Cover(to) == 0xFF || (blow->from->weaponType == ITYPE_BOW && Power_IsLegend(to, JOB_WYVERN_LORD)))
        blow->damage = 0;
}

/* The same for harm that is no blow: traps, stones and troubles */
void Powers_StopHarm(struct Harm * harm)
{
    struct Unit * unit = harm->unit;

    if (UNIT_FACTION(unit) != FACTION_BLUE)
        return;

    if (Cover(unit) == 0xFF)
        harm->damage = 0;
    else if (harm->damage >= unit->curHP && gCrowd.roar >= BERSERKER_ROAR && Power_IsLegend(unit, JOB_BERSERKER))
        harm->damage = unit->curHP - 1;
}

bool Power_IsNeverHitBack(struct Unit * unit)
{
    return Power_IsLegend(unit, JOB_WYVERN_LORD);
}

/* A Wyvern Lord has the arrows' 5 in place of what the original does to whoever flies. */
s8 Powers_IsWeakTo(u16 item, struct Unit * unit)
{
    if (GetItemType(item) == ITYPE_BOW && Power_Has(unit, JOB_WYVERN_LORD))
        return FALSE;

    return Old_IsItemEffectiveAgainst(item, unit);
}

/* Sieglinde: whoever stands around her holder has their newest power too. RELICS.md */
void Powers_AskSieglinde(struct PowerAsk * ask)
{
    int i;

    for (i = FACTION_BLUE + 1; i <= TEAM_MOST && !ask->has; i++)
    {
        struct Unit * giver = GetUnit(i);
        int dx, dy;

        if (!Is_OnSand(giver) || giver->index == ask->unit->index)
            continue;

        dx = giver->xPos - ask->unit->xPos;
        dy = giver->yPos - ask->unit->yPos;

        if (ABS(dx) <= 1 && ABS(dy) <= 1 && Relic_Shares(giver) && Power_Newest(giver) == ask->job)
        {
            ask->has = TRUE;
            ask->giver = giver;
        }
    }
}

void Powers_BoutBegins(void)
{
    CpuFill16(0, &gPowers, sizeof(gPowers));
}

void Powers_SideBegins(u8 * side)
{
    int i;

    gPowers.rodeFrom = 0;

    if (*side != FACTION_BLUE)
        return;

    for (i = 0; i < MOST_FIGHTERS; i++)
        gPowers.struck[i] = 0;

    for (i = 0; i < TEAM_MOST; i++)
    {
        struct Unit * unit = GetUnit(FACTION_BLUE + 1 + i);

        gPowers.feats[i].stormed = gPowers.feats[i].held = FALSE;

        if (!UNIT_IS_VALID(unit) || !Power_IsSmall(unit, JOB_ASSASSIN)) /* that one is for the whole fight */
            gPowers.feats[i].again = FALSE;
    }
}
