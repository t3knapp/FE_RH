/* The exchange of blows: who strikes, for how much, and what it leaves behind. LOW_BLOWS.md has the rules.

   The game works a whole exchange out before it shows any of it. So the strikes are written down as they are
   worked out, and the other pieces hear of them once the screen has caught up. A practice battle, for the
   forecast and for the rivals' choices, goes through the same code and leaves nothing behind. */

#include "fight.h"
#include "bm.h"
#include "bmitem.h"
#include "bmmap.h"
#include "bmmind.h"
#include "bmphase.h"
#include "bmsave.h"
#include "bmtrick.h"

#define TWICE 4 /* this much faster strikes twice */

SCRATCH_DATA static struct Strike sStrikes[BATTLE_HIT_MAX] = { 0 };
SCRATCH_DATA static u8 sStrikeCount = 0;
SCRATCH_DATA static u8 sUnbalanced[2] = { 0 }; /* actor, target: off balance once the exchange is over */

void Old_BattleApplyGameStateUpdates(void);

#define IS_PRACTICE (gBattleStats.config & BATTLE_CONFIG_SIMULATE)
#define IS_SOMEONE(bu) ((bu)->unit.index != 0) /* a wall that can be broken has no number */

static s8 IsEnemyAt(struct BattleUnit * from, struct BattleUnit * to, int x, int y)
{
    int id;

    if (x == from->unit.xPos && y == from->unit.yPos)
        return TRUE;

    if (x < 0 || y < 0 || x >= gBmMapSize.x || y >= gBmMapSize.y)
        return FALSE;

    id = gBmMapUnit[y][x];

    /* whoever strikes is where the battle unit says, and may not have walked there yet */
    return id != 0 && id != (u8) from->unit.index && !AreUnitsAllied(id, to->unit.index);
}

s8 Blow_Unbalances(struct BattleUnit * from, struct BattleUnit * to)
{
    struct Fighter * fighter;
    int x = to->unit.xPos;
    int y = to->unit.yPos;

    if (!IS_SOMEONE(to))
        return FALSE;

    fighter = Fighter_Of(&to->unit);

    if (fighter->braced || fighter->offBalance)
        return FALSE;

    if (from->wTriangleHitBonus > 0)
        return TRUE;

    return (IsEnemyAt(from, to, x - 1, y) && IsEnemyAt(from, to, x + 1, y))
        || (IsEnemyAt(from, to, x, y - 1) && IsEnemyAt(from, to, x, y + 1));
}

/* The numbers of one side's next strike, as things are now. */
static void Weigh(struct Blow * blow, struct BattleUnit * from, struct BattleUnit * to)
{
    blow->from = from;
    blow->to = to;
    blow->hit = from->battleEffectiveHitRate;
    blow->damage = from->battleAttack - to->battleDefense;
    blow->crit = from->battleEffectiveCritRate;
    blow->alwaysHits = FALSE;
    blow->paidCrit = FALSE;
    blow->halved = FALSE;

    if (IS_SOMEONE(to))
        Tell_blow(blow);

    if (blow->alwaysHits)
        blow->hit = 100;

    if (blow->damage < 0)
        blow->damage = 0;
}

static void Strike(struct BattleUnit * from, struct BattleUnit * to)
{
    struct Blow blow;
    struct Strike * strike;
    int hpBefore = to->unit.curHP;
    s8 landed, crit = FALSE, unbalances;

    Weigh(&blow, from, to);
    unbalances = Blow_Unbalances(from, to);

    if (from == &gBattleTarget)
        gBattleHitIterator->info |= BATTLE_HIT_INFO_RETALIATION;

    gBattleStats.damage = 0;
    landed = blow.alwaysHits || BattleRoll2RN(blow.hit, TRUE);

    if (landed)
    {
        crit = blow.crit >= 100 || BattleRoll1RN(blow.crit, FALSE);
        gBattleStats.damage = crit ? blow.damage * 3 : blow.damage;

        if (gBattleStats.damage > BATTLE_MAX_DAMAGE)
            gBattleStats.damage = BATTLE_MAX_DAMAGE;

        if (gBattleStats.damage != 0)
            from->nonZeroDamage = TRUE;

        if (crit)
            gBattleHitIterator->attributes |= BATTLE_HIT_ATTR_CRIT;
    }
    else
    {
        gBattleHitIterator->attributes |= BATTLE_HIT_ATTR_MISS;
    }

    BattleGenerateHitEffects(from, to);

    if (landed && IS_SOMEONE(to))
    {
        struct Fighter * fighter = Fighter_Of(&to->unit);

        fighter->offBalance = FALSE;
        fighter->braced = FALSE;

        if (!IS_PRACTICE && unbalances)
            sUnbalanced[to == &gBattleTarget] = TRUE;
    }

    if (!IS_PRACTICE && IS_SOMEONE(to))
    {
        strike = &sStrikes[sStrikeCount++];
        strike->from = GetUnit(from->unit.index);
        strike->to = GetUnit(to->unit.index);
        strike->damage = hpBefore - to->unit.curHP;
        strike->landed = landed;
        strike->crit = crit;
        strike->paidCrit = blow.paidCrit;
        strike->hittingBack = from == &gBattleTarget;
        strike->felled = to->unit.curHP == 0;
    }

    if (from->unit.curHP == 0 || to->unit.curHP == 0)
    {
        gBattleHitIterator->info |= BATTLE_HIT_INFO_FINISHES;

        if (gBattleTarget.unit.curHP == 0)
            gBattleHitIterator->info |= BATTLE_HIT_INFO_KILLS_TARGET;
    }

    gBattleHitIterator++;
}

/* One or two strikes, by the weapon. FALSE once someone is down. */
static s8 Attack(struct BattleUnit * from, struct BattleUnit * to, int kind)
{
    int count = 1;

    /* hitting back is one strike, whatever the weapon */
    if (from == &gBattleActor && (from->weaponAttributes & IA_BRAVE))
        count = 2;

    while (count-- > 0 && from->weapon != 0)
    {
        gBattleHitIterator->attributes |= kind;

        if (from == &gBattleActor && (from->weaponAttributes & IA_BRAVE))
            gBattleHitIterator->attributes |= BATTLE_HIT_ATTR_BRAVE;

        Strike(from, to);

        if (from->unit.curHP == 0 || to->unit.curHP == 0)
            return FALSE;
    }

    return TRUE;
}

/* The game asks this for the forecast as well. Only whoever attacks strikes twice. */
s8 Rules_StrikesTwice(struct BattleUnit ** from, struct BattleUnit ** to)
{
    *from = &gBattleActor;
    *to = &gBattleTarget;

    if (!IS_SOMEONE(&gBattleTarget))
        return FALSE;

    if (GetItemWeaponEffect(gBattleActor.weaponBefore) == WPN_EFFECT_HPHALVE)
        return FALSE;

    return gBattleActor.battleSpeed - gBattleTarget.battleSpeed >= TWICE;
}

/* Put the numbers of the next strike where the forecast and the battle screen look for them. */
static void Show(struct BattleUnit * from, struct BattleUnit * to)
{
    struct Blow blow;

    Weigh(&blow, from, to);
    from->battleAttack = to->battleDefense + blow.damage;
    from->battleEffectiveHitRate = blow.hit;
    from->battleEffectiveCritRate = blow.crit;
}

static void AllStrikes(void)
{
    struct BattleUnit * from;
    struct BattleUnit * to;

    ClearBattleHits();
    gBattleHitIterator->info |= BATTLE_HIT_INFO_BEGIN;

    if (Attack(&gBattleActor, &gBattleTarget, 0))
    {
        if (gBattleTarget.weapon != 0 && IS_SOMEONE(&gBattleTarget))
            Fighter_Of(&gBattleTarget.unit)->hasHitBack = TRUE;

        if (Attack(&gBattleTarget, &gBattleActor, BATTLE_HIT_ATTR_RETALIATE) && Rules_StrikesTwice(&from, &to))
            Attack(from, to, BATTLE_HIT_ATTR_FOLLOWUP);
    }

    gBattleHitIterator->info |= BATTLE_HIT_INFO_END;
}

void Rules_Exchange(struct Unit * actor, struct Unit * target)
{
    struct Fighter actorBefore, targetBefore;
    struct Fighter * actorNow = Fighter_Of(actor);
    struct Fighter * targetNow = target != NULL ? Fighter_Of(target) : NULL;

    ComputeBattleUnitStats(&gBattleActor, &gBattleTarget);
    ComputeBattleUnitStats(&gBattleTarget, &gBattleActor);
    ComputeBattleUnitEffectiveStats(&gBattleActor, &gBattleTarget);
    ComputeBattleUnitEffectiveStats(&gBattleTarget, &gBattleActor);

    if (target == NULL)
        ComputeBattleObstacleStats();

    if (!IS_PRACTICE)
    {
        sStrikeCount = 0;
        sUnbalanced[0] = sUnbalanced[1] = FALSE;

        if (gActionData.scriptedBattleHits)
        {
            BattleUnwindScripted();
            return;
        }
    }

    actorBefore = *actorNow;
    if (targetNow != NULL)
        targetBefore = *targetNow;

    /* whoever attacks has moved, or could have */
    actorNow->offBalance = FALSE;
    actorNow->braced = FALSE;

    Show(&gBattleActor, &gBattleTarget);
    Show(&gBattleTarget, &gBattleActor);
    AllStrikes();

    if (IS_PRACTICE)
    {
        *actorNow = actorBefore;
        if (targetNow != NULL)
            *targetNow = targetBefore;
    }
}

/* The screen has shown the exchange, and the units have their new health. */
void Rules_AfterExchange(void)
{
    int i, count = sStrikeCount;

    Old_BattleApplyGameStateUpdates();

    if (sUnbalanced[0] && gBattleActor.unit.curHP != 0)
        Fighter_Of(&gBattleActor.unit)->offBalance = TRUE;

    if (sUnbalanced[1] && gBattleTarget.unit.curHP != 0)
        Fighter_Of(&gBattleTarget.unit)->offBalance = TRUE;

    sStrikeCount = 0;
    sUnbalanced[0] = sUnbalanced[1] = FALSE;

    for (i = 0; i < count; i++)
        Tell_strike(&sStrikes[i]);
}

void Fighter_Falls(struct Unit * unit, struct Unit * by, int how)
{
    struct Fall fall;

    fall.unit = unit;
    fall.by = by;
    fall.how = how;
    fall.spared = FALSE;
    Tell_fall(&fall);

    if (fall.spared)
    {
        unit->curHP = 1; /* with none, the game takes them for dead */
        unit->state |= US_HIDDEN | US_NOT_DEPLOYED;
    }
    else
    {
        UnitKill(unit);
    }
}

void Rules_FellInBattle(struct Unit * unit, struct Unit * by)
{
    if (unit != NULL && unit->curHP == 0)
        Fighter_Falls(unit, by, HARM_STRIKE);
}

/* Ours, the rivals', and then a side that nobody is on, which the game needs to get back to ours. */
void Rules_NextSide(void)
{
    int i;
    u8 side;

    switch (gPlaySt.faction)
    {
    case FACTION_BLUE:
        side = FACTION_RED;
        break;

    case FACTION_RED:
        side = FACTION_GREEN;
        break;

    default:
        side = FACTION_BLUE;

        if (gPlaySt.chapterTurnNumber < 999)
            gPlaySt.chapterTurnNumber++;

        break;
    }

    gPlaySt.faction = side;

    if (side == FACTION_GREEN)
        return;

    for (i = 1; i < 0xC0; i++)
    {
        struct Unit * unit = GetUnit(i);

        if (!UNIT_IS_VALID(unit))
            continue;

        Fighter_Of(unit)->hasHitBack = FALSE;

        if (UNIT_FACTION(unit) == side)
            Fighter_Of(unit)->braced = FALSE;
    }

    Tell_side_begin(&side);
}

static s8 TellRivalsDone(ProcPtr proc)
{
    Tell_rivals_done(proc);
    return FALSE; /* wait for whatever a listener started */
}

static CONST_DATA struct ProcCmd sBetweenRounds[] = {
    PROC_CALL_2(TellRivalsDone),
    PROC_START_CHILD_BLOCKING(gProcScr_UpdateTraps),
    PROC_CALL(DecayTraps),
    PROC_END,
};

/* The game asks after each side. The empty side comes last. */
int Rules_SideDone(ProcPtr proc)
{
    if (gPlaySt.faction != FACTION_GREEN)
        return TRUE;

    Proc_StartBlocking(sBetweenRounds, proc);
    return FALSE;
}
