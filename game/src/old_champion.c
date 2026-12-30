/* The Old Champion: the best fighter of the last winning team is back, with the class, powers and gear they had then.
   bosses.h. hall.c keeps who that is. One from the hall who leads a team on the road has their powers from here too. */

#include "bosses.h"
#include "beasts.h"
#include "powers.h"
#include "road.h"
#include "teams.h"
#include "trouble.h"
#include "bm.h"
#include "bmitem.h"
#include "bmmap.h"

SCRATCH_DATA struct Champion gChampion = { 0 };

/* The Old Champion has more health to lose, so what they have lost counts for less */
#define CHAMPION_LOST(unit) (Is_Champion(unit) ? BERSERKER_HEALTH * CHAMPION_HEALTH : BERSERKER_HEALTH)

/* ---------------------------------------------------------------- their powers */

static bool Is_Champion(struct Unit * unit)
{
    return UNIT_FACTION(unit) == FACTION_RED && unit->pCharacterData->number == PID_OLD_CHAMPION;
}

bool Champion_HasPower(struct Unit * unit, int job)
{
    const struct Hero * hero;

    if (unit->pClassData->number == job)
        return TRUE;

    if (gBout.fight != FIGHT_OF_RUN) /* the tables of a fixed fight only give them a class */
        return FALSE;

    if (Is_Champion(unit))
        return gChampion.first == job || gChampion.second == job || gChampion.legend == job;

    hero = Team_HeroOf(unit);
    return hero != NULL && (hero->as.first == job || (unit->level >= SECOND_LEVEL && hero->as.second == job)
        || (unit->level >= LEGEND_LEVEL && hero->as.legend == job));
}

static struct Unit * At(int x, int y)
{
    return x >= 0 && y >= 0 && x < gBmMapSize.x && y < gBmMapSize.y ? GetUnit(gBmMapUnit[y][x]) : NULL;
}

static bool IsMateAt(struct Unit * unit, int x, int y)
{
    struct Unit * mate = At(x, y);

    return Is_OnSand(mate) && UNIT_FACTION(mate) == FACTION_RED && mate->index != unit->index;
}

static int OursBeside(int x, int y)
{
    static CONST_DATA s8 sBeside[4][2] = { { 0, -1 }, { 1, 0 }, { 0, 1 }, { -1, 0 } };
    int i, count = 0;

    for (i = 0; i < 4; i++)
    {
        struct Unit * unit = At(x + sBeside[i][0], y + sBeside[i][1]);

        count += Is_OnSand(unit) && UNIT_FACTION(unit) == FACTION_BLUE;
    }

    return count;
}

/* The Old Champion, and whoever leads a team from the hall */
static bool HasPowers(struct Unit * unit)
{
    return Is_Champion(unit) || Team_HeroOf(unit) != NULL;
}

/* What a class does to the numbers of a blow, as power_blows.c has it for ours */
static void Strikes(struct Blow * blow)
{
    struct Unit * from = &blow->from->unit;
    struct Unit * to = &blow->to->unit;
    bool attacks = blow->from == &gBattleActor;

    if (Champion_HasPower(from, JOB_BLADE))
        blow->crit += BLADE_CRIT;

    if (attacks && blow->already == 0 && Champion_HasPower(from, JOB_CRUSHER))
        blow->damage += CRUSHER_DAMAGE;

    if (RECT_DISTANCE(from->xPos, from->yPos, to->xPos, to->yPos) == 1 && Champion_HasPower(from, JOB_SPEAR)
        && IsMateAt(from, 2 * to->xPos - from->xPos, 2 * to->yPos - from->yPos))
        blow->damage += SPEAR_DAMAGE;

    if (to->curHP < to->maxHP && Champion_HasPower(from, JOB_ARCHER))
        blow->crit += ARCHER_CRIT;

    if (Champion_HasPower(from, JOB_SWORDMASTER))
    {
        blow->crit += SWORDMASTER_CRIT;

        if (blow->times < SWORDMASTER_TIMES)
            blow->times = SWORDMASTER_TIMES;
    }

    if (Champion_HasPower(from, JOB_BERSERKER))
        blow->damage += (from->maxHP - from->curHP) / CHAMPION_LOST(from);

    if (Champion_HasPower(from, JOB_WARRIOR))
        blow->damage += WARRIOR_DAMAGE * OursBeside(from->xPos, from->yPos);

    if (attacks && (blow->to->weapon == 0 || Fighter_Of(to)->hasHitBack) && Champion_HasPower(from, JOB_SNIPER))
        blow->crit += SNIPER_CRIT;

    if ((Trouble_IsStuck(to) || Trouble_Has(to, TROUBLE_LURED)) && Champion_HasPower(from, JOB_RANGER))
        blow->damage += RANGER_DAMAGE;
}

void Champion_ChangesBlow(struct Blow * blow)
{
    if (HasPowers(&blow->from->unit))
        Strikes(blow);

    if (HasPowers(&blow->to->unit) && Champion_HasPower(&blow->to->unit, JOB_GENERAL))
        blow->damage -= GENERAL_OWN;
}

/* ---------------------------------------------------------------- in a run */

void Champion_Musters(struct Muster * muster)
{
    struct Spawn * boss = &muster->rivals[0];
    int i;

    if (muster->stop.boss != BOSS_OLD_CHAMPION)
        return;

    boss->person = PID_OLD_CHAMPION;
    boss->job = gChampion.job;
    boss->level = gChampion.level;

    for (i = 0; i < 4; i++)
        boss->items[i] = gChampion.items[i];

    for (i = 0; i < 6; i++)
        boss->stats[i] = gChampion.stats[i];

    if (Claws_Of(gChampion.job) != 0)
        boss->items[0] = Claws_Of(gChampion.job);

    i = gChampion.stats[0] * CHAMPION_HEALTH;
    boss->stats[0] = i > RIVAL_HEALTH_MOST ? RIVAL_HEALTH_MOST : i;
    boss->stats[1] += CHAMPION_ATTACK;
}
