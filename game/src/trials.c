/* Watches the fights of a run for challenges, and counts its wins and its end for the bar. docs/arena/PROGRESSION.md

   What has to happen in one attack, one bout, one circuit or one run is kept here. What adds up over runs is in struct
   Record. */

#include "unlocks.h"
#include "beasts.h"
#include "chants.h"
#include "classes.h"
#include "crowd.h"
#include "fight.h"
#include "hall.h"
#include "houses.h"
#include "loot.h"
#include "pasts.h"
#include "quarters.h"
#include "run.h"
#include "runs.h"
#include "bmsave.h"

#define SAVED_BY_CROWD 3
#define AROUND_NOBLE 3
#define FOODS 4
#define SPARED_IN_ALL 5
#define DEMANDS 3
#define PASTS_AT_ONCE 3
#define BEGIN_WITH 3
#define LEGENDS_AFTER 6

#define EATERS 4 /* everyone but the noble */

/* What one of the others has done in this run */
struct Eater
{
    u16 foods; /* a bit for each FORM_ that it ate */
    u8 person; /* PID_ */
    u8 downs;  /* rivals they brought down */
};

struct Trials
{
    /* the run */
    u16 run; /* its number: gRecord.runs, when it began */
    u8 saved;
    u8 demands;
    struct Eater eaters[EATERS];

    /* the circuit */
    u8 anySpared : 1;
    u8 anyFinished : 1;

    /* the bout */
    u8 fell : 1;      /* someone of ours */
    u8 paid : 1;      /* roar was spent */
    u8 metDemand : 1;
    u8 wereMany : 1;  /* there were enough of us at the start */
    u8 lastFound : 1; /* the last rival to fall was struck down with a weapon off the sand */
    u8 manyPasts : 1;
    u8 beasts;        /* of theirs that fell, a bit for each BEAST_ */
    u8 spared;        /* captains */
    u8 around;        /* who brought a rival down beside the noble, a bit for each place in the team */

    /* the attack */
    u8 attacker; /* the unit, or 0 */
    u8 weapon;
    u8 felled;
};

RUN_DATA struct Trials gTrials = { 0 };

s8 Bout_IsLost(void * info);
s8 Bout_IsWon(void * info);
bool Save_LookAtRun(void);

static bool IsOn(void)
{
    return gBout.fight == FIGHT_OF_RUN;
}

/* One of our team, who isn't risen from their side */
static bool IsOurs(struct Unit * unit)
{
    return UNIT_FACTION(unit) == FACTION_BLUE && Is_OurPerson(unit);
}

/* Still in the fight. The original hides whoever is just attacking, so being hidden alone says nothing. */
static bool IsUp(struct Unit * unit)
{
    return UNIT_IS_VALID(unit) && !(unit->state & (US_DEAD | US_NOT_DEPLOYED)) && unit->curHP != 0;
}

static int Standing(void)
{
    int i, count = 0;

    for (i = 0; i < gRun.size; i++)
        count += IsUp(Team_Get(i));

    return count;
}

/* Someone who fought is gone. Some leave the sand without a fall, when its edge goes. Whoever sat out never was there */
static bool IsAnyGone(void)
{
    int i;

    for (i = 0; i < gRun.size; i++)
        if (Bench_Stands(i) && !IsUp(Team_Get(i)))
            return TRUE;

    return FALSE;
}

/* ---------------------------------------------------------------- the run and its bouts */

void Trials_RunBegins(void)
{
    gTrials.run = gRecord.runs;
}

void Trials_BoutBegins(void)
{
    if (!IsOn())
        return;

    if (gRun.won % BOUTS_A_CIRCUIT == 0)
        gTrials.anySpared = gTrials.anyFinished = FALSE;

    gTrials.fell = gTrials.paid = gTrials.metDemand = gTrials.lastFound = gTrials.manyPasts = FALSE;
    gTrials.spared = gTrials.around = gTrials.beasts = 0;
    gTrials.attacker = gTrials.felled = 0;
    gTrials.wereMany = Standing() >= BEGIN_WITH;
}

static bool ArePastsShared(void)
{
    int past, i, count = 0;

    for (past = PAST_NONE + 1; past < PASTS; past++)
        for (i = 0; i < gRun.size; i++)
            if (Past_IsShared(Team_Get(i), past))
            {
                count++;
                break;
            }

    return count >= PASTS_AT_ONCE;
}

/* Those of the bout go with its points, so that a bout that is fought twice after switching off counts once. */
static void CountSpared(void)
{
    gRecord.spared = gRecord.spared + gTrials.spared < 0xFF ? gRecord.spared + gTrials.spared : 0xFF;
    gTrials.spared = 0;

    if (gRecord.spared >= SPARED_IN_ALL)
        Challenge_IsDone(CHALLENGE_FIVE_SPARED);
}

static void RunEnds(int how)
{
    if (!Bar_CountEnd(gTrials.run, how == ENDED_FREE))
        return;

    CountSpared();

    if (how == ENDED_FREE)
        Hall_Enter();

    Runs_Keep(how);

    Record_Save();
}

/* Before bout_won, and before pasts.c forgets who shared what. */
void Trials_BoutEnds(void)
{
    if (!IsOn())
        return;

    if (Bout_IsLost(NULL))
        RunEnds(ENDED_LOST);
    else if (Bout_IsWon(NULL))
    {
        gTrials.manyPasts = ArePastsShared();
        if (IsAnyGone())
            gTrials.fell = TRUE;
    }
    else if (gRun.won != 0 || Standing() == 0) /* given up in the middle, or the crowd let all of them live */
        RunEnds(Standing() != 0 ? ENDED_GIVEN_UP : ENDED_LOST);
}

/* Fallen, or still on the sand when only their captain had to go */
static bool WereThere(int beast)
{
    int i;

    if (gTrials.beasts >> beast & 1)
        return TRUE;

    for (i = FACTION_RED + 1; i <= FACTION_RED + STARTS_RED; i++)
        if (UNIT_IS_VALID(GetUnit(i)) && Beast_KindOf(GetUnit(i)) == beast)
            return TRUE;

    return FALSE;
}

/* gRun.won counts this one already. */
void Trials_BoutWon(void)
{
    if (Bar_CountWin(gTrials.run, gRun.won))
    {
        CountSpared();
        Record_Save();
    }

    if (gTrials.manyPasts)
        Challenge_IsDone(CHALLENGE_THREE_PASTS);
    if (gCrowd.roar == ROAR_MAX)
        Challenge_IsDone(CHALLENGE_FULL_ROAR);
    if (gTrials.lastFound)
        Challenge_IsDone(CHALLENGE_OFF_THE_SAND);
    if (gTrials.wereMany && Standing() == 1)
        Challenge_IsDone(CHALLENGE_LAST_STANDING);
    if (WereThere(BEAST_WINGED))
        Challenge_IsDone(CHALLENGE_BEAT_WINGED);
    if (WereThere(BEAST_HORNED))
        Challenge_IsDone(CHALLENGE_BEAT_HORNED);
    if (gRun.won >= LEGENDS_AFTER)
        Challenge_IsDone(CHALLENGE_FIGHT_SIX);

    if (IS_BIG(gRun.won))
    {
        if (!gTrials.fell)
            Challenge_IsDone(CHALLENGE_NOBODY_FELL);
        if (!gTrials.paid)
            Challenge_IsDone(CHALLENGE_NO_ROAR_SPENT);
        if (gTrials.anySpared && !gTrials.anyFinished)
            Challenge_IsDone(CHALLENGE_ALL_SPARED);
    }

    if (gRun.won == BOUTS)
    {
        Challenge_IsDone(CHALLENGE_FREEDOM);
        RunEnds(ENDED_FREE);
    }
}

void Trials_GiveUp(void)
{
    if (!Save_LookAtRun() || gRun.step == STEP_NONE || gRun.won == 0)
        return;

    ReadSuspendSave(SAVE_ID_SUSPEND); /* the team too, for the list of runs. The new run clears it all */
    RunEnds(ENDED_GIVEN_UP);
}

/* ---------------------------------------------------------------- what happens in a bout */

/* Told before the fall that a strike leads to. Whoever attacks strikes first, and what follows belongs to that. */
void Trials_SeeStrike(struct Strike * strike)
{
    if (strike->first)
    {
        gTrials.attacker = strike->from->index;
        gTrials.felled = 0;
    }

    gTrials.weapon = strike->item;
}

/* Its own place, or the one of somebody who is gone */
static struct Eater * EaterOf(int person)
{
    struct Eater * eater;

    for (eater = gTrials.eaters; eater < gTrials.eaters + EATERS; eater++)
        if (eater->person == person)
            return eater;

    for (eater = gTrials.eaters; eater < gTrials.eaters + EATERS - 1; eater++)
        if (eater->person == 0 || !Team_Has(eater->person))
            break;

    eater->person = person;
    eater->foods = 0;
    eater->downs = 0;
    return eater;
}

int Trials_Downs(int person)
{
    return EaterOf(person)->downs;
}

static bool IsBesideNoble(struct Unit * unit)
{
    struct Unit * noble = Team_Get(0);
    int x = unit->xPos - noble->xPos;
    int y = unit->yPos - noble->yPos;

    return unit != noble && IsUp(noble) && x >= -1 && x <= 1 && y >= -1 && y <= 1;
}

static int Bits(int mask)
{
    int count = 0;

    for (; mask != 0; mask &= mask - 1)
        count++;

    return count;
}

static void RivalFell(struct Unit * by, int how)
{
    int place;

    gTrials.lastFound = FALSE;

    if (by == NULL || !IsOurs(by))
        return;

    if (by != Team_Get(0) && EaterOf(by->pCharacterData->number)->downs < 0xFF)
        EaterOf(by->pCharacterData->number)->downs++;

    if (how == HARM_STRIKE || how == HARM_SPLASH)
    {
        gTrials.lastFound = Past_FoundIt(by, gTrials.weapon) && !Is_Beast(by);

        if (by->index == gTrials.attacker && ++gTrials.felled == 2)
            Challenge_IsDone(CHALLENGE_TWO_AT_ONCE);
    }

    if (gRun.house == HOUSE_STANDARD_BEARER && IsBesideNoble(by))
    {
        for (place = 0; Team_Get(place) != by; place++)
            ;

        gTrials.around |= 1 << place;

        if (Bits(gTrials.around) >= AROUND_NOBLE)
            Challenge_IsDone(CHALLENGE_AROUND_NOBLE);
    }
}

/* Before the crowd has its say, while the roar is what it judges by */
void Trials_SeeFall(struct Fall * fall)
{
    if (!IsOn())
        return;

    if (UNIT_FACTION(fall->unit) == FACTION_RED)
    {
        gTrials.beasts |= 1 << Beast_KindOf(fall->unit);
        RivalFell(fall->by, fall->how);
        return;
    }

    if (!IsOurs(fall->unit))
        return;

    gTrials.fell = TRUE;

    if (gCrowd.roar < Crowd_LivesAt())
        return;

    if (gTrials.saved < SAVED_BY_CROWD)
        gTrials.saved++;
    if (gTrials.saved == SAVED_BY_CROWD)
        Challenge_IsDone(CHALLENGE_SAVED_THREE);
}

void Trials_SeePaid(void)
{
    gTrials.paid = TRUE;
}

void Trials_SeeSpared(void)
{
    if (!IsOn())
        return;

    gTrials.anySpared = TRUE;
    gTrials.spared++;
}

void Trials_SeeFinished(void)
{
    gTrials.anyFinished = TRUE;
}

void Trials_SeeDemandMet(void)
{
    if (!IsOn() || gTrials.metDemand)
        return;

    gTrials.metDemand = TRUE;

    if (gTrials.demands < DEMANDS)
        gTrials.demands++;
    if (gTrials.demands == DEMANDS)
        Challenge_IsDone(CHALLENGE_THREE_DEMANDS);
}

/* ---------------------------------------------------------------- meals */

void Trials_SeeMeal(struct Meal * meal)
{
    struct Eater * eater;

    if (gRun.step == STEP_NONE || gRun.house != HOUSE_BEASTMASTER)
        return;

    eater = EaterOf(meal->unit->pCharacterData->number);
    eater->foods |= 1 << meal->food;

    if (Bits(eater->foods) >= FOODS)
        Challenge_IsDone(CHALLENGE_FOUR_FOODS);
}

/* ---------------------------------------------------------------- for the pages */

static int MostFoods(void)
{
    int i, most = 0;

    for (i = 0; i < EATERS; i++)
        if (Bits(gTrials.eaters[i].foods) > most)
            most = Bits(gTrials.eaters[i].foods);

    return most;
}

int Challenge_Progress(int challenge, int * of)
{
    switch (challenge)
    {
    case CHALLENGE_SAVED_THREE:
        *of = SAVED_BY_CROWD;
        return gTrials.saved;

    case CHALLENGE_FOUR_FOODS:
        *of = FOODS;
        return MostFoods();

    case CHALLENGE_FIVE_SPARED:
        *of = SPARED_IN_ALL;
        return gRecord.spared;

    case CHALLENGE_THREE_DEMANDS:
        *of = DEMANDS;
        return gTrials.demands;
    }

    *of = 1;
    return 0;
}
