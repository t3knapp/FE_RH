/* What rivals choose. Before each of them acts, everyone who hasn't yet is weighed again, and the one with the
   best plan goes. The sums come from the game's practice battle, so they are the forecast's own. */

#include "fight.h"
#include "crowdpleaser.h"
#include "charms.h"
#include "classes.h"
#include "trouble.h"
#include "floor.h"
#include "moving.h"
#include "bmidoten.h"
#include "bmitem.h"
#include "bmmap.h"
#include "bmphase.h"
#include "cp_common.h"

/* What a plan is worth, in hundredths of a health point. From best() and options() in devtools/fightsim. */
#define ATTACKING 2000     /* over walking */
#define FELLING 1500
#define FELLING_LORD 3000  /* on top: it wins the bout */
#define BEING_FELLED 1200
#define UNBALANCING 100    /* even with nobody left to use it */
#define IN_THE_OPEN 60     /* for each of ours who could reach them there */
#define HURT_PERCENT 60    /* their own health counts less than ours */
#define BESIDE_US 200      /* for someone who only shoots from afar, to stop next to one of ours */

#define FAIR_CHANCE 50     /* in percent, to bring down the noble. Only for that do they die on the floor */

#define WADING 2 /* tiles that they walk further rather than end in the water */

/* A set-up is worth going first for when it helps someone by this much. */
#define WORTH_WAITING 100

#define SOONEST_SPARE 0
#define SOONEST_SETUP 1
#define SOONEST_FINISH 2

struct Plan
{
    int worth;
    u8 soon; /* SOONEST_, the higher goes first */
    u8 x, y;
    u8 target; /* 0: only walk */
    u8 slot;
    u8 busy; /* with something other than the fight */
};

#define OURS 16 /* the most there can be, as in fight.h */

static bool8 OnTheSand(struct Unit * unit)
{
    return UNIT_IS_VALID(unit) && !(unit->state & (US_HIDDEN | US_DEAD | US_NOT_DEPLOYED | US_RESCUED | US_BIT16));
}

static void ShowReach(struct Unit * rival)
{
    AiUpdateNoMoveFlag(rival);

    if ((gAiState.flags & AI_FLAG_STAY) || Trouble_IsStuck(rival))
    {
        BmMapFill(gBmMapMovement, -1);
        gBmMapMovement[rival->yPos][rival->xPos] = 0;
    }
    else
        GenerateUnitMovementMap(rival);
}

s8 Rival_CanStopAt(struct Unit * rival, int x, int y)
{
    int there = gBmMapUnit[y][x];

    return gBmMapMovement[y][x] <= MAP_MOVEMENT_MAX && (there == 0 || there == (u8)rival->index);
}

/* The least danger there is among the tiles they can end their move on. With gBmMapMovement as ShowReach left it. */
static int SafestDanger(struct Unit * rival)
{
    int x, y, danger, safest = DANGER_GONE;

    for (y = 0; y < gBmMapSize.y; y++)
    {
        for (x = 0; x < gBmMapSize.x; x++)
        {
            if (!Rival_CanStopAt(rival, x, y))
                continue;

            danger = Floor_Danger(x, y);

            if (danger < safest)
                safest = danger;
        }
    }

    return safest;
}

/* Where they may walk. Tiles that the floor changes next are the last resort, and one that falls away isn't even that,
   unless they can't get off it: then it makes no difference. */
static int WorstDanger(struct Unit * rival)
{
    return SafestDanger(rival) == DANGER_GONE ? DANGER_GONE : DANGER_HURTS;
}

/* The chance in percent that any of these strikes fells them. A critical does times the damage. */
static int ChanceToFell(int hit, int crit, int times, int damage, int strikes, int health)
{
    int one = damage >= health ? hit : damage * times >= health ? hit * crit / 100 : 0;

    if (strikes < 2)
        return one;

    if (damage < health && damage * strikes >= health)
        return hit * hit / 100;

    return 100 - (100 - one) * (100 - one) / 100;
}

/* With gBmMapMovement as ShowReach left it. */
static void AskErrand(struct Unit * rival, struct Errand * errand)
{
    errand->unit = rival;
    errand->found = FALSE;
    errand->first = FALSE;
    errand->busy = FALSE;

    if (Trouble_By(rival, TROUBLE_LURED) == NULL) /* they have only one thing in mind */
        Tell_errand(errand);

    /* Only an attack is worth getting hurt for, or what they want above all: that is how the Collector is lured */
    if (errand->found
        && Floor_Danger(errand->x, errand->y) > (errand->first ? WorstDanger(rival) : SafestDanger(rival)))
        errand->found = errand->first = errand->busy = FALSE;
}

/* What attacking them from here is worth, or 0 if it isn't worth doing. harm is what the floor will do to them for it. The
   practice battle's numbers stay behind for whoever wants them. */
static int Weigh(struct Unit * rival, struct Unit * target, int x, int y, int slot, int harm)
{
    struct BattleHit * strike;
    int damage, hit, crit, dealt, fell, worth;
    bool isNoble = target->pCharacterData->number == PID_LORD || Bar_Covers(target); /* anyone's end is the run's */
    int strikes = 0, answers = 0;
    int health = target->curHP; /* what felling them takes */

    BattleGenerateSimulation(rival, target, x, y, slot);

    if (gBattleActor.weapon == 0)
        return 0;

    for (strike = gBattleHitArray; strike < gBattleHitIterator; strike++)
    {
        if (strike->info & BATTLE_HIT_INFO_RETALIATION)
            answers++;
        else
            strikes++;
    }

    damage = gBattleActor.battleAttack - gBattleTarget.battleDefense;
    hit = gBattleActor.battleEffectiveHitRate;
    crit = gBattleActor.battleEffectiveCritRate;

    if (damage < 0)
        damage = 0;

    if (Bar_Covers(target)) /* a hit costs them points of the roar, which are worth more than health */
    {
        damage *= BAR_WORTH;
        health *= BAR_WORTH;
    }

    fell = ChanceToFell(hit, crit, 2, damage, strikes, health);
    dealt = strikes * hit * damage * (100 + crit) / 100;

    if (dealt > health * 100)
        dealt = health * 100;

    worth = ATTACKING + dealt + fell * FELLING / 100;

    if (isNoble)
        worth += fell * FELLING_LORD / 100;

    /* The practice battle stops when someone falls, but the blow that fells them can still miss. */
    if (answers == 0 && health <= damage && gBattleTarget.weapon != 0)
        answers = 1;

    if (answers != 0)
    {
        damage = gBattleTarget.battleAttack - gBattleActor.battleDefense;

        if (damage > 0)
        {
            int times = Rules_CritTimes(&gBattleTarget, &gBattleActor);

            hit = gBattleTarget.battleEffectiveHitRate * (100 - fell) / 100;
            crit = gBattleTarget.battleEffectiveCritRate;
            worth -= hit * damage * answers * (100 + crit * (times - 1)) / 100 * HURT_PERCENT / 100;
            worth -= ChanceToFell(hit, crit, times, damage, 1, rival->curHP - harm) * BEING_FELLED / 100;
        }
    }

    if (harm != 0)
    {
        if (harm >= rival->curHP)
            return isNoble && fell >= FAIR_CHANCE ? worth : 0;

        worth -= harm * HURT_PERCENT;

        if (worth <= ATTACKING)
            return 0;
    }

    return worth;
}

/* How many of ours could come and hit someone who stands here. */
static int Danger(int x, int y)
{
    int i, count = 0;

    for (i = FACTION_BLUE + 1; i <= FACTION_BLUE + OURS; i++)
    {
        struct Unit * unit = GetUnit(i);
        int range;

        if (!OnTheSand(unit))
            continue;

        range = GetItemMaxRange(GetUnitEquippedWeapon(unit));

        if (range != 0 && RECT_DISTANCE(unit->xPos, unit->yPos, x, y) <= UNIT_MOV(unit) + range)
            count++;
    }

    return count;
}

/* Whether nothing they carry reaches the next tile. A mage's does. */
static bool8 OnlyShoots(struct Unit * unit)
{
    int item = unit->items[0];

    return item == 0 ? unit->ranks[ITYPE_BOW] != 0 : GetItemMinRange(item) > 1;
}

static bool8 IsBesideUs(int x, int y)
{
    int i;

    for (i = FACTION_BLUE + 1; i <= FACTION_BLUE + OURS; i++)
        if (OnTheSand(GetUnit(i)) && RECT_DISTANCE(GetUnit(i)->xPos, GetUnit(i)->yPos, x, y) == 1)
            return TRUE;

    return FALSE;
}

static bool8 InRange(struct Unit * target, int x, int y, int item)
{
    int distance = RECT_DISTANCE(target->xPos, target->yPos, x, y);

    return distance >= GetItemMinRange(item) && distance <= GetItemMaxRange(item)
        && !Smoke_Stops(item, x, y, target->xPos, target->yPos);
}

/* What one of ours being off balance is worth to a rival who is still to act. */
struct Gain
{
    s16 more;
    u8 onlyX, onlyY; /* the one tile they could do it from. With several, no one can take them all: NO_TILE */
};

#define NO_TILE 0xFF

/* By rival, then by target. The game's own room for whatever is worked out at once. */
#define GAINS ((struct Gain(*)[OURS])gGenericBuffer)

/* The most that someone else gains if this rival sets the target up from here. */
static int GainForOthers(struct Unit * rival, int id, int x, int y)
{
    int i, most = 0;

    for (i = 0; i < OURS; i++)
    {
        struct Gain * gain = &GAINS[i][id - 1];

        if (i == (rival->index & 0x3F) - 1 || (gain->onlyX == x && gain->onlyY == y))
            continue;

        if (gain->more > most)
            most = gain->more;
    }

    return most;
}

/* Puts the best attack on this target in best, if it beats what is there. Tiles more dangerous than danger don't
   count, and what a set-up does for the others only when withOthers is TRUE. With only, no other tile counts at
   all. */
static void WeighTarget(struct Unit * rival, int id, struct Plan * best, int danger, bool8 withOthers,
    const struct Errand * only)
{
    struct Unit * target = GetUnit(id);
    struct Unit * lured = Trouble_By(rival, TROUBLE_LURED);
    int slot, x, y;

    if (!OnTheSand(target) || (lured != NULL && lured != target))
        return;

    for (slot = 0; slot < UNIT_ITEM_COUNT && rival->items[slot] != 0; slot++)
    {
        int item = rival->items[slot];

        if (!CanUnitUseWeapon(rival, item))
            continue;

        for (y = 0; y < gBmMapSize.y; y++)
        {
            for (x = 0; x < gBmMapSize.x; x++)
            {
                int worth, harm = 0, soon = SOONEST_SPARE;

                if (!InRange(target, x, y, item) || !Rival_CanStopAt(rival, x, y) || Floor_Danger(x, y) > danger)
                    continue;

                if (only != NULL && (x != only->x || y != only->y))
                    continue;

                /* What they can't get away from, or go to anyway, is no reason against an attack */
                if (only == NULL && Floor_Danger(x, y) > SafestDanger(rival))
                    harm = Floor_HarmAt(rival, x, y);

                worth = Weigh(rival, target, x, y, slot, harm);

                if (worth == 0)
                    continue;

                if (Fighter_Of(target)->offBalance)
                    soon = SOONEST_FINISH;
                else if (Blow_Unbalances(&gBattleActor, &gBattleTarget))
                {
                    int gain = !withOthers ? 0 : GainForOthers(rival, id, x, y);

                    worth += gBattleActor.battleEffectiveHitRate * (UNBALANCING + gain) / 100;

                    if (gain >= WORTH_WAITING)
                        soon = SOONEST_SETUP;
                }

                worth -= Danger(x, y) * (IN_THE_OPEN + (Floor_WillSoak(x, y) ? SOAKED_DAMAGE * HURT_PERCENT : 0))
                    + gBmMapMovement[y][x];

                if (OnlyShoots(rival) && IsBesideUs(x, y))
                    worth -= BESIDE_US;

                if (best->target == 0 || worth > best->worth)
                {
                    best->worth = worth;
                    best->soon = soon;
                    best->x = x;
                    best->y = y;
                    best->target = id;
                    best->slot = slot;
                }
            }
        }
    }
}

static void BestAttack(struct Unit * rival, struct Plan * best)
{
    struct Errand errand;
    int id, danger;

    AskErrand(rival, &errand);
    best->target = 0;
    best->worth = 0;
    best->soon = SOONEST_SPARE;

    if (errand.busy)
        return;

    /* Where the floor does something next is the last resort, and then it has to be worth it */
    for (danger = DANGER_NONE; danger <= DANGER_GONE && best->target == 0; danger++)
    {
        for (id = FACTION_BLUE + 1; id <= FACTION_BLUE + OURS; id++)
            WeighTarget(rival, id, best, danger, TRUE, errand.first ? &errand : NULL);
    }
}

/* Whether they can attack the target from here, without standing where the floor hurts next. */
static bool8 CanAttackFrom(struct Unit * rival, struct Unit * target, int x, int y)
{
    int slot;

    if (!Rival_CanStopAt(rival, x, y) || Floor_Danger(x, y) != DANGER_NONE)
        return FALSE;

    for (slot = 0; slot < UNIT_ITEM_COUNT && rival->items[slot] != 0; slot++)
    {
        if (CanUnitUseWeapon(rival, rival->items[slot]) && InRange(target, x, y, rival->items[slot]))
            return TRUE;
    }

    return FALSE;
}

/* How much more this one would do to each of ours if they were off balance. */
static void FillGains(struct Unit * rival)
{
    int id, x, y;

    for (id = FACTION_BLUE + 1; id <= FACTION_BLUE + OURS; id++)
    {
        struct Unit * target = GetUnit(id);
        struct Gain * gain = &GAINS[(rival->index & 0x3F) - 1][id - 1];
        struct Fighter * fighter = Fighter_Of(target);
        struct Plan now, then;
        int tiles = 0;

        if (!OnTheSand(target) || fighter->offBalance)
            continue;

        now.target = then.target = 0;
        WeighTarget(rival, id, &now, DANGER_NONE, FALSE, NULL);

        if (now.target == 0)
            continue;

        fighter->offBalance = TRUE;
        WeighTarget(rival, id, &then, DANGER_NONE, FALSE, NULL);
        fighter->offBalance = FALSE;

        gain->more = then.worth - now.worth;
        gain->onlyX = gain->onlyY = NO_TILE;

        for (y = 0; y < gBmMapSize.y; y++)
        {
            for (x = 0; x < gBmMapSize.x; x++)
            {
                if (CanAttackFrom(rival, target, x, y))
                {
                    gain->onlyX = tiles == 0 ? x : NO_TILE;
                    gain->onlyY = tiles == 0 ? y : NO_TILE;
                    tiles++;
                }
            }
        }
    }
}

/* From 0, how far it still is from here. What nobody can walk to counts as the crow flies. */
static int WalkFrom(int x, int y, struct Unit * goal)
{
    int steps = gBmMapRange[y][x];

    return steps <= MAP_MOVEMENT_EXTENDED ? steps : 200 + RECT_DISTANCE(x, y, goal->xPos, goal->yPos);
}

SCRATCH_DATA static u8 sFar[OURS] = { 0 };

/* How far each of ours can walk and then hit, with whatever they carry. 0: not at all */
static void MeasureOurReach(void)
{
    int i, j;

    for (i = 0; i < OURS; i++)
    {
        struct Unit * unit = GetUnit(FACTION_BLUE + 1 + i);
        int range = 0;

        sFar[i] = 0;

        if (!OnTheSand(unit))
            continue;

        Reach_Of(unit); /* some reach further with the same weapon */

        for (j = 0; j < UNIT_ITEM_COUNT && unit->items[j] != 0; j++)
            if (CanUnitUseWeapon(unit, unit->items[j]) && GetItemMaxRange(unit->items[j]) > range)
                range = GetItemMaxRange(unit->items[j]);

        Reach_Of(NULL);

        if (range != 0)
            sFar[i] = UNIT_MOV(unit) + range;
    }
}

static bool InOurReach(int x, int y)
{
    int i;

    for (i = 0; i < OURS; i++)
        if (sFar[i] != 0)
        {
            struct Unit * unit = GetUnit(FACTION_BLUE + 1 + i);

            if (RECT_DISTANCE(unit->xPos, unit->yPos, x, y) <= sFar[i])
                return TRUE;
        }

    return FALSE;
}

/* Whether there is a safe tile to stop at that none of ours can attack. With gBmMapMovement as ShowReach left it. */
static bool AnywhereOutside(struct Unit * rival)
{
    int x, y;

    for (y = 0; y < gBmMapSize.y; y++)
        for (x = 0; x < gBmMapSize.x; x++)
            if (Rival_CanStopAt(rival, x, y) && Floor_Danger(x, y) == DANGER_NONE && !InOurReach(x, y))
                return TRUE;

    return FALSE;
}

/* Toward the nearest of ours, but not where the floor hurts if there is any other tile. */
static void Walk(struct Unit * rival, struct Plan * plan)
{
    struct Errand errand;
    struct Unit * goal = NULL;
    struct Unit * lured = Trouble_By(rival, TROUBLE_LURED);
    int id, x, y;
    int nearest = 0, best = 0;
    int danger, worst;
    bool outside;

    plan->x = rival->xPos;
    plan->y = rival->yPos;
    plan->busy = FALSE;

    GenerateExtendedMovementMapOnRange(rival->xPos, rival->yPos, GetUnitMovementCost(rival));

    for (id = FACTION_BLUE + 1; id <= FACTION_BLUE + OURS; id++)
    {
        struct Unit * unit = GetUnit(id);

        if (OnTheSand(unit) && (lured == NULL || lured == unit))
        {
            int steps = WalkFrom(unit->xPos, unit->yPos, rival);

            if (goal == NULL || steps < nearest)
            {
                goal = unit;
                nearest = steps;
            }
        }
    }

    if (goal == NULL)
        return;

    GenerateExtendedMovementMapOnRange(goal->xPos, goal->yPos, GetUnitMovementCost(rival));
    ShowReach(rival);
    AskErrand(rival, &errand);

    if (errand.found)
    {
        plan->x = errand.x;
        plan->y = errand.y;
        plan->busy = errand.busy;
        return;
    }

    worst = WorstDanger(rival);

    /* On the first turn they keep out of our reach if they can. Or they'd walk in one by one, and whoever only waited
       for them would always win. */
    outside = gPlaySt.chapterTurnNumber == 1 && lured == NULL;

    if (outside)
    {
        MeasureOurReach();
        outside = AnywhereOutside(rival);
    }

    for (danger = DANGER_NONE; danger <= worst && best == 0; danger++)
    {
        for (y = 0; y < gBmMapSize.y; y++)
        {
            for (x = 0; x < gBmMapSize.x; x++)
            {
                int cost;

                if (!Rival_CanStopAt(rival, x, y) || Floor_Danger(x, y) > danger || (outside && InOurReach(x, y)))
                    continue;

                cost = (WalkFrom(x, y, goal) + (Floor_WillSoak(x, y) ? WADING : 0)) * 256 + gBmMapMovement[y][x] + 1;

                if (OnlyShoots(rival) && IsBesideUs(x, y)) /* rather a few steps back */
                    cost += 4 * 256;

                if (best == 0 || cost < best)
                {
                    best = cost;
                    plan->x = x;
                    plan->y = y;
                }
            }
        }
    }
}

static bool8 HasStaff(struct Unit * unit)
{
    int slot;

    for (slot = 0; slot < UNIT_ITEM_COUNT; slot++)
    {
        if (CanUnitUseStaff(unit, unit->items[slot]))
            return TRUE;
    }

    return FALSE;
}

/* Whoever goes next, moved to the front of the game's own list. */
static void PickNext(struct Plan * best)
{
    struct Plan plan;
    u8 * place;
    u8 * next = gAiState.unitIt;

    best->target = 0;
    CpuFill16(0, GAINS, OURS * sizeof(GAINS[0]));

    for (place = gAiState.unitIt; *place != 0; place++)
    {
        if (OnTheSand(GetUnit(*place)))
        {
            ShowReach(GetUnit(*place));
            FillGains(GetUnit(*place));
        }
    }

    for (place = gAiState.unitIt; *place != 0; place++)
    {
        struct Unit * rival = GetUnit(*place);

        if (!OnTheSand(rival))
            continue;

        ShowReach(rival);
        BestAttack(rival, &plan);

        if (plan.target == 0)
            continue;

        if (best->target == 0 || plan.soon > best->soon || (plan.soon == best->soon && plan.worth > best->worth))
        {
            *best = plan;
            next = place;
        }
    }

    gActiveUnitId = *next;
    *next = *gAiState.unitIt;
    *gAiState.unitIt = gActiveUnitId;
    gActiveUnit = GetUnit(gActiveUnitId);
}

/* Whether a critical from a rival who can reach them now could bring them down, by what the rivals' own forecast says. For
   the old gambler, gambler.c */
bool Rivals_CouldEnd(struct Unit * target)
{
    int i, slot, x, y;

    for (i = FACTION_RED + 1; i <= FACTION_RED + OURS; i++)
    {
        struct Unit * rival = GetUnit(i);

        if (!OnTheSand(rival))
            continue;

        ShowReach(rival);

        for (slot = 0; slot < UNIT_ITEM_COUNT && rival->items[slot] != 0; slot++)
        {
            if (!CanUnitUseWeapon(rival, rival->items[slot]))
                continue;

            for (y = 0; y < gBmMapSize.y; y++)
            {
                for (x = 0; x < gBmMapSize.x; x++)
                {
                    if (!InRange(target, x, y, rival->items[slot]) || !Rival_CanStopAt(rival, x, y))
                        continue;

                    BattleGenerateSimulation(rival, target, x, y, slot);

                    if (gBattleActor.weapon != 0 && gBattleActor.battleEffectiveCritRate > 0 && gBattleActor.battleEffectiveHitRate > 0
                        && (gBattleActor.battleAttack - gBattleTarget.battleDefense) * 2 >= target->curHP)
                        return TRUE;

                    y = gBmMapSize.y; /* it is the same from their other tiles, but for the ground */
                    break;
                }
            }
        }
    }

    return FALSE;
}

void Old_AiDecideMain(void);

/* For someone who goes on: nobody else's plan counts */
static void LookAround(struct Plan * best)
{
    ShowReach(gActiveUnit);
    CpuFill16(0, GAINS, OURS * sizeof(GAINS[0]));
    BestAttack(gActiveUnit, best);
}

/* What the game decided by itself. It knows nothing about floors, so only an attack or a staff may end where it hurts. */
static bool MindsTheFloor(void)
{
    bool acts = gAiDecision.actionPerformed;
    int danger = Floor_Danger(
        acts ? gAiDecision.xMove : gActiveUnit->xPos, acts ? gAiDecision.yMove : gActiveUnit->yPos);

    return danger <= (acts && gAiDecision.actionId != AI_ACTION_NONE ? WorstDanger(gActiveUnit) : SafestDanger(gActiveUnit));
}

static bool TakesWhatIsThere(void)
{
    struct Begins begins;

    begins.unit = gActiveUnit;
    begins.takes = FALSE;
    Tell_rival_begins(&begins);
    return begins.takes && !Fighter_Of(gActiveUnit)->solid;
}

void Rivals_Decide(void)
{
    struct Plan plan;

    if (gPlaySt.faction != FACTION_RED)
    {
        Old_AiDecideMain();
        return;
    }

    if (gAiState.flags & AI_FLAG_BERSERKED) /* against anyone, their own too */
    {
        Old_AiDecideMain();
        ShowReach(gActiveUnit);

        if (MindsTheFloor())
            return;

        LookAround(&plan);
    }
    else if (gActiveUnit->state & US_HAS_MOVED_AI) /* a trap stopped them, and they go on */
        LookAround(&plan);
    else
        PickNext(&plan);

    if (TakesWhatIsThere())
    {
        AiSetDecision(gActiveUnit->xPos, gActiveUnit->yPos, AI_TAKES, gActiveUnitId, 0, 0, 0);
        return;
    }

    if (plan.target != 0)
    {
        AiSetDecision(plan.x, plan.y, AI_ACTION_COMBAT, plan.target, plan.slot, 0, 0);
        return;
    }

    if (HasStaff(gActiveUnit) && Trouble_By(gActiveUnit, TROUBLE_LURED) == NULL) /* the game knows what to do with those */
    {
        AiUpdateNoMoveFlag(gActiveUnit);
        Old_AiDecideMain();
        ShowReach(gActiveUnit);

        /* With nobody to heal it would send them ahead alone, and on the first turn they hold back like the others */
        if (MindsTheFloor()
            && (gPlaySt.chapterTurnNumber != 1 || (gAiDecision.actionPerformed && gAiDecision.actionId != AI_ACTION_NONE)))
            return;
    }

    for (;;)
    {
        struct Stays stays;

        Walk(gActiveUnit, &plan);

        if (plan.x != gActiveUnit->xPos || plan.y != gActiveUnit->yPos)
            break;

        stays.unit = gActiveUnit;
        stays.moved = FALSE;
        Tell_rival_stays(&stays);

        if (!stays.moved)
            break;

        LookAround(&plan);

        if (plan.target != 0)
        {
            AiSetDecision(plan.x, plan.y, AI_ACTION_COMBAT, plan.target, plan.slot, 0, 0);
            return;
        }
    }

    Fighter_Of(gActiveUnit)->braced = !Fighter_Of(gActiveUnit)->solid && !plan.busy;
    AiSetDecision(plan.x, plan.y, AI_ACTION_NONE, 0, 0, 0, 0);
}
