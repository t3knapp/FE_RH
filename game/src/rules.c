/* The exchange of blows: who strikes, for how much, and what it leaves behind. LOW_BLOWS.md has the rules.

   The game works a whole exchange out before it shows any of it. So the strikes are written down as they are
   worked out, and the other pieces hear of them once the screen has caught up. A practice battle, for the
   forecast and for the rivals' choices, goes through the same code and leaves nothing behind.

   The game's own functions around this are explained where the decomp has them, in bmbattle.c. */

#include "rules.h"
#include "beasts.h"
#include "classes.h"
#include "crowdpleaser.h"
#include "crowd.h"
#include "pasts.h"
#include "quirks.h"
#include "relics.h"
#include "trouble.h"
#include "bm.h"
#include "bmitem.h"
#include "bmmap.h"
#include "bmmind.h"
#include "bmphase.h"
#include "bmsave.h"
#include "bmtrick.h"
#include "uimenu.h"

#define TWICE 4             /* this much faster strikes twice */
#define EASY_CRIT 30        /* more chance of a critical against someone off balance */
#define DISARMED_ATTACK 4   /* what a loose weapon costs */

SCRATCH_DATA static struct Strike sStrikes[BATTLE_HIT_MAX] = { 0 };
SCRATCH_DATA static u8 sStrikeCount = 0;
SCRATCH_DATA static bool8 sHasEnded = FALSE; /* the battle screen has been through Exchange_Ends, and is still up */
SCRATCH_DATA static struct Base { s16 hit, damage, crit; } sBase[2] = { 0 }; /* actor, target: before anyone has a say */
SCRATCH_DATA struct SecondStrike gSecondStrike = { 0 };
SCRATCH_DATA static u8 sLanded[2] = { 0 };  /* actor, target: how many of their strikes landed in this exchange */
SCRATCH_DATA static u8 sEndured[2] = { 0 }; /* actor, target: a bit for each Blow.endures that kept them up */
SCRATCH_DATA static u8 sUnbalanced[2] = { 0 }; /* actor, target: off balance once the exchange is over */

void Old_BattleApplyGameStateUpdates(void);
u32 Old_ApplyUnitAction(ProcPtr proc);
void Old_CpPerform_PerformAction(ProcPtr proc);

#define IS_PRACTICE (gBattleStats.config & BATTLE_CONFIG_SIMULATE)
#define IS_SOMEONE(bu) (((bu)->unit.index & 0x3F) != 0) /* a wall that can be broken has no number */
#define SIDE(bu) ((bu) == &gBattleTarget)

s8 Rules_HasEndured(struct BattleUnit * who, int how)
{
    return sEndured[SIDE(who)] >> how & 1;
}

/* One side's sums, for a fight and for the weapon lists alike. There, the other side is nobody. */
void Rules_Sums(struct BattleUnit * bu, struct BattleUnit * other)
{
    ComputeBattleUnitDefense(bu, other);

    bu->wTriangleDmgBonus = 0; /* the triangle is about aim and balance */
    ComputeBattleUnitAttack(bu, other);

    if (IS_SOMEONE(bu) && Fighter_Of(&bu->unit)->disarmed)
    {
        bu->battleAttack -= DISARMED_ATTACK;

        if (bu->battleAttack < 0)
            bu->battleAttack = 0;
    }

    bu->battleSpeed = bu->unit.spd;
    bu->battleHitRate = bu->unit.skl * 2 + GetItemHit(bu->weapon) + bu->wTriangleHitBonus;
    bu->battleAvoidRate = bu->battleSpeed * 2;
    bu->battleCritRate = bu->unit.skl + GetItemCrit(bu->weapon);
    bu->battleDodgeRate = 0;
    bu->battleSilencerRate = 0;
}

/* The original's rules, and two of ours: nobody shoots or casts with their weapon on the sand, and whoever is frozen
   solid does nothing in a turn of their own. */
s8 Rules_CanUse(struct Unit * unit, int item)
{
    static CONST_DATA u32 locks[][2] = {
        { IA_LOCK_1, CA_LOCK_1 }, { IA_LOCK_2, CA_LOCK_2 }, { IA_LOCK_4, CA_LOCK_4 },
        { IA_LOCK_5, CA_LOCK_5 }, { IA_LOCK_6, CA_LOCK_6 }, { IA_LOCK_7, CA_LOCK_7 },
    };
    int i, traits = GetItemAttributes(item);

    if (item == 0 || !(traits & IA_WEAPON))
        return FALSE;

    if ((unit->index & 0x3F) != 0)
    {
        if (Fighter_Of(unit)->disarmed && (GetItemType(item) == ITYPE_BOW || (traits & IA_MAGIC)))
            return FALSE;

        if (Fighter_Of(unit)->solid && UNIT_FACTION(unit) == gPlaySt.faction)
            return FALSE;
    }

    for (i = 0; i < ARRAY_COUNT(locks); i++)
        if ((traits & locks[i][0]) && !(UNIT_CATTRIBUTES(unit) & locks[i][1]))
            return FALSE;

    if (traits & IA_LOCK_3) /* a monster's own weapon asks for no rank */
        return (UNIT_CATTRIBUTES(unit) & CA_LOCK_3) != 0;

    if ((traits & IA_UNUSABLE) && !IsItemUnsealedForUnit(unit, item))
        return FALSE;

    if (unit->statusIndex == UNIT_STATUS_SILENCED && (traits & IA_MAGIC))
        return FALSE;

    return Past_UsesAnyWeapon(unit) || unit->ranks[GetItemType(item)] >= GetItemRequiredExp(item);
}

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

    if (fighter->braced || fighter->offBalance || Quirk_Is(&to->unit, PID_ORSA))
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
    blow->hit = sBase[SIDE(from)].hit;
    blow->damage = sBase[SIDE(from)].damage;
    blow->crit = sBase[SIDE(from)].crit;
    blow->alwaysHits = FALSE;
    blow->paidCrit = FALSE;
    blow->halved = FALSE;
    blow->sharer = 0;
    blow->times = 2;
    blow->endures = FALSE;
    blow->already = sLanded[SIDE(from)];

    if (IS_SOMEONE(to))
    {
        struct Fighter * fighter = Fighter_Of(&to->unit);

        blow->alwaysHits = fighter->offBalance || Trouble_IsStuck(&to->unit);
        blow->halved = fighter->braced;

        if (fighter->offBalance)
            blow->crit += EASY_CRIT;

        Tell_blow(blow);
    }

    if (blow->alwaysHits || blow->hit > 100)
        blow->hit = 100;

    if (blow->hit < 0)
        blow->hit = 0;

    if (!blow->paidCrit && blow->crit > Crit_Most(&from->unit))
        blow->crit = Crit_Most(&from->unit);

    if (blow->crit < 0)
        blow->crit = 0;

    if (blow->damage < 0)
        blow->damage = 0;
}

int Rules_CritTimes(struct BattleUnit * from, struct BattleUnit * to)
{
    struct Blow blow;

    Weigh(&blow, from, to);
    return blow.times;
}

static int DamageOf(struct Blow * blow, s8 crit)
{
    int damage = crit ? blow->damage * blow->times : blow->damage;

    return blow->halved ? (damage + 1) / 2 : damage;
}

static void Strike(struct BattleUnit * from, struct BattleUnit * to)
{
    struct Blow blow;
    struct Strike * strike;
    int hpBefore = to->unit.curHP, item = ITEM_INDEX(from->weapon); /* it may break */
    int full = 0, shared = 0;
    int element = ELEMENT_NONE;
    int endured = FALSE;
    s8 landed, crit = FALSE, unbalances;

    Weigh(&blow, from, to);
    unbalances = Blow_Unbalances(from, to);

    if (from == &gBattleTarget)
        gBattleHitIterator->info |= BATTLE_HIT_INFO_RETALIATION;
    else if (++gSecondStrike.count == 2)
    {
        gSecondStrike.damage = DamageOf(&blow, FALSE);
        gSecondStrike.hit = blow.hit;
        gSecondStrike.crit = blow.crit;
    }

    gBattleStats.damage = 0;
    landed = blow.alwaysHits || BattleRoll2RN(blow.hit, TRUE);

    if (landed)
    {
        crit = blow.crit >= 100 || BattleRoll1RN(blow.crit, FALSE);
        gBattleStats.damage = DamageOf(&blow, crit);

        if (gBattleStats.damage > BATTLE_MAX_DAMAGE)
            gBattleStats.damage = BATTLE_MAX_DAMAGE;

        full = gBattleStats.damage;

        if (blow.sharer != 0)
            shared = (crit ? blow.damage * blow.times : blow.damage) - full;

        if (Bar_Covers(&to->unit))
            gBattleStats.damage = Bar_Takes(&to->unit, full, crit);

        if (blow.endures && gBattleStats.damage >= hpBefore && (blow.endures == ENDURES_ALWAYS || !Rules_HasEndured(to, blow.endures)))
        {
            sEndured[SIDE(to)] |= 1 << blow.endures;
            endured = blow.endures;
            gBattleStats.damage = Bar_Covers(&to->unit) ? 0 : hpBefore - 1;
        }

        sLanded[SIDE(from)]++;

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
    from->wexpMultiplier = 0; /* practice comes from our own rules */

    if (landed && IS_SOMEONE(to))
    {
        struct Fighter * fighter = Fighter_Of(&to->unit);

        struct Fighter * striker = Fighter_Of(&from->unit);

        fighter->offBalance = FALSE;
        fighter->braced = FALSE;

        if (!IS_PRACTICE && unbalances)
            sUnbalanced[SIDE(to)] = TRUE;

        if (striker->elementHits != 0)
        {
            element = striker->element;
            striker->elementHits--;
        }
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
        strike->item = item;
        strike->element = element;
        strike->endured = endured;
        strike->full = full;
        strike->fromHealth = from->unit.curHP;
        strike->toHealth = hpBefore;
        strike->sharer = landed ? blow.sharer : 0;
        strike->shared = shared;
        strike->first = from == &gBattleActor && gSecondStrike.count == 1;
        strike->already = blow.already;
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

    return gBattleActor.battleSpeed - gBattleTarget.battleSpeed
        >= (Quirk_Is(&gBattleActor.unit, PID_VEY) ? VEY_FASTER : TWICE);
}

/* How often a rival strikes when it is their turn. The forecast is about ours, and there they strike once (B80) */
int Rules_TheirStrikes(void)
{
    int item = GetUnitEquippedWeapon(&gBattleTarget.unit);
    int strikes = item != 0 && (GetItemAttributes(item) & IA_BRAVE) ? 2 : 1;

    if (item == 0 || GetItemWeaponEffect(item) == WPN_EFFECT_HPHALVE)
        return strikes;

    return gBattleTarget.battleSpeed - gBattleActor.battleSpeed >= TWICE ? 2 * strikes : strikes;
}

static void Remember(struct BattleUnit * from, struct BattleUnit * to)
{
    struct Base * base = &sBase[SIDE(from)];

    base->hit = from->battleEffectiveHitRate;
    base->damage = from->battleAttack - to->battleDefense;
    base->crit = from->battleEffectiveCritRate;
}

/* Put the numbers of the next strike where the forecast and the battle screen look for them. */
static void Show(struct BattleUnit * from, struct BattleUnit * to)
{
    struct Blow blow;

    Weigh(&blow, from, to);
    from->battleAttack = to->battleDefense
        + (Bar_Covers(&to->unit) ? Bar_Shows(&to->unit, DamageOf(&blow, FALSE), FALSE) : DamageOf(&blow, FALSE));
    from->battleEffectiveHitRate = blow.hit;
    from->battleEffectiveCritRate = blow.crit;
}

static void AllStrikes(void)
{
    struct BattleUnit * from;
    struct BattleUnit * to;

    ClearBattleHits();
    gBattleHitIterator->info |= BATTLE_HIT_INFO_BEGIN;
    gSecondStrike.count = 0;
    sLanded[0] = sLanded[1] = 0;
    sEndured[0] = sEndured[1] = 0;

    if (Attack(&gBattleActor, &gBattleTarget, 0))
    {
        if (gBattleTarget.weapon != 0 && IS_SOMEONE(&gBattleTarget))
            Fighter_Of(&gBattleTarget.unit)->hasHitBack = TRUE;

        if (Attack(&gBattleTarget, &gBattleActor, BATTLE_HIT_ATTR_RETALIATE) && Rules_StrikesTwice(&from, &to))
            Attack(from, to, BATTLE_HIT_ATTR_FOLLOWUP);
    }

    gBattleHitIterator->info |= BATTLE_HIT_INFO_END;
}

static s8 MayAnswer(void)
{
    struct Answer answer;

    answer.unit = &gBattleTarget;
    answer.by = &gBattleActor;
    answer.no = FALSE;
    Tell_answer(&answer);

    return !answer.no;
}

void Rules_Exchange(struct Unit * actor, struct Unit * target)
{
    struct Fighter actorBefore, targetBefore;
    struct Fighter * actorNow = Fighter_Of(actor);
    struct Fighter * targetNow = target != NULL ? Fighter_Of(target) : NULL;
    s8 always = FALSE;
    u8 guards;

    gSecondStrike.count = 0;
    guards = Bar_Guards();

    if (target != NULL && Relic_AlwaysHitsBack(&gBattleTarget))
    {
        gBattleTarget.weapon = gBattleTarget.weaponBefore;
        gBattleTarget.canCounter = TRUE;
        always = TRUE;
    }

    ComputeBattleUnitStats(&gBattleActor, &gBattleTarget);
    ComputeBattleUnitStats(&gBattleTarget, &gBattleActor);
    ComputeBattleUnitEffectiveStats(&gBattleActor, &gBattleTarget);
    ComputeBattleUnitEffectiveStats(&gBattleTarget, &gBattleActor);

    if (target == NULL)
        ComputeBattleObstacleStats();

    if (!IS_PRACTICE)
    {
        sStrikeCount = 0;
        sHasEnded = FALSE;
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

    if (targetNow != NULL && ((targetNow->hasHitBack && !always) || targetNow->offBalance
        || Power_IsNeverHitBack(actor) || !MayAnswer() || Beast_IsNotHitBack(&gBattleActor, &gBattleTarget)))
    {
        gBattleTarget.weapon = 0;
        gBattleTarget.canCounter = FALSE; /* or the game takes the weapon from them for good */
    }

    sLanded[0] = sLanded[1] = 0;
    Remember(&gBattleActor, &gBattleTarget);
    Remember(&gBattleTarget, &gBattleActor);
    Show(&gBattleActor, &gBattleTarget);
    Show(&gBattleTarget, &gBattleActor);
    AllStrikes();

    if (IS_PRACTICE)
    {
        *actorNow = actorBefore;
        if (targetNow != NULL)
            *targetNow = targetBefore;

        Bar_SetGuards(guards);
    }
}

/* The game's experience. Levels come from winning a bout. */
void Rules_NoLessons(void)
{
}

/* How many strikes the forecast shows for one attack. */
void Rules_CountStrikes(struct BattleUnit * bu, u8 * strikes, int * uses)
{
    int count = SIDE(bu) == 0 && (bu->weaponAttributes & IA_BRAVE) ? 2 : 1;

    while (count-- > 0 && *uses > 0)
    {
        *strikes += 1;
        *uses -= 1;
    }
}

/* Wait has become Brace. After an attack there is nothing left to brace with. */
u8 Rules_Brace(struct MenuProc * menu, struct MenuItemProc * item)
{
    gActionData.unitActionType = UNIT_ACTION_WAIT;

    if (!(gActiveUnit->state & (US_CANTOING | US_HAS_MOVED))) /* who goes on after an attack isn't either */
        Fighter_Of(gActiveUnit)->braced = TRUE;

    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6A | MENU_ACT_CLEAR;
}

u32 Rules_Act(ProcPtr proc)
{
    struct Fighter * fighter = Fighter_Of(GetUnit(gActionData.subjectIndex));

    Crowd_ActionBegins();
    fighter->offBalance = FALSE;

    if (gActionData.unitActionType != UNIT_ACTION_WAIT)
        fighter->braced = FALSE;

    return Old_ApplyUnitAction(proc);
}

/* Rivals who only walk don't come by Rules_Act. Whether they brace is up to whoever plans for them. */
void Rules_RivalActs(ProcPtr proc)
{
    Fighter_Of(gActiveUnit)->offBalance = FALSE;
    Old_CpPerform_PerformAction(proc);
}

/* The screen has shown the blows. The units get their new health, and everyone hears of the strikes. */
static void Exchange_Ends(void)
{
    int i, count = sStrikeCount;

    Old_BattleApplyGameStateUpdates();
    Bar_Follows(GetUnit(gBattleActor.unit.index)); /* before anyone cheers: a bar that this emptied stays empty */
    Bar_Follows(GetUnit(gBattleTarget.unit.index));

    if (sUnbalanced[0] && gBattleActor.unit.curHP != 0)
        Fighter_Of(&gBattleActor.unit)->offBalance = TRUE;

    if (sUnbalanced[1] && gBattleTarget.unit.curHP != 0)
        Fighter_Of(&gBattleTarget.unit)->offBalance = TRUE;

    sStrikeCount = 0;
    sUnbalanced[0] = sUnbalanced[1] = FALSE;

    for (i = 0; i < count; i++)
        Tell_strike(&sStrikes[i]);
}

bool Rules_ExchangeEnds(void)
{
    if (sStrikeCount == 0)
        return FALSE;

    Exchange_Ends();
    sHasEnded = TRUE;
    return TRUE;
}

/* The game asks once the map is on its way back. */
void Rules_AfterExchange(void)
{
    if (!sHasEnded)
        Exchange_Ends();

    sHasEnded = FALSE;
}

void Fighter_Falls(struct Unit * unit, struct Unit * by, int how)
{
    struct Fall fall;

    if (Beast_GetsUp(unit))
        return;

    fall.unit = unit;
    fall.by = by;
    fall.how = how;
    fall.spared = FALSE;
    Tell_fall(&fall);

    /* they keep 0 health: the game puts anyone with more back on the sand after their own attack */
    if (fall.spared)
        unit->state |= US_HIDDEN | US_NOT_DEPLOYED;
    else
        UnitKill(unit);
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

#define MOST_CRIT 75       /* nobody gets a better chance than this for free */
#define MOST_CRIT_EARLY 40 /* and ours not before their second class */

int Crit_Most(struct Unit * unit)
{
    return gRun.step != STEP_NONE && Is_OurPerson(unit) && unit->level < SECOND_LEVEL ? MOST_CRIT_EARLY : MOST_CRIT;
}
