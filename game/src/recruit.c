/* Recruiting: one roll of three fighters. As many join as there are empty places, and with a full team
   someone can go first. The level and gear they bring go by the fight, as in docs/arena/BREAK.md. */

#include "rest.h"
#include "beasts.h"
#include "captains.h"
#include "classes.h"
#include "gear.h"
#include "hall.h"
#include "houses.h"
#include "mastery.h"
#include "page.h"
#include "pasts.h"
#include "quirks.h"
#include "run.h"
#include "unlocks.h"
#include "bmitem.h"
#include "fontgrp.h"

#define ROLLED ARRAY_COUNT(gRest.recruits)

/* Everyone who was on the team in some bout, a bit for each place in Team_Roster. Someone who died or left does not
   turn up again while there are others. */
RUN_DATA static u32 sKnown = 0;

void Recruit_KnowTheTeam(void)
{
    int i, size;
    const struct Recruit * roster = Team_Roster(&size);

    for (i = 0; i < size; i++)
        if (Team_Has(roster[i].person))
            sKnown |= 1 << i;
}

/* Someone from the hall whom the player spared joins with the build they had, as far as their level goes */
static const struct Hero * HeroOf(int person)
{
    return person != 0 && person == Hall_Returns() ? &gRecord.hall[Hall_LeadsIn(Hall_Circuit()) - 1] : NULL;
}

/* What they learned before, and what they bring. Always the same for the same person after the same bout. */
static void Prepare(struct Unit * unit, struct Mate * mate)
{
    Rest_Dice(ROLL_RECRUIT, unit->pCharacterData->number);

    if (Is_Beast(unit))
    {
        Beast_Fatten(mate);
        Promote_Recruit(unit, mate, gRest.after + 1, NULL);
        Beast_Arm(unit, gRest.after < 4 ? TIER_COMMON : TIER_UNCOMMON);
        return;
    }

    Promote_Recruit(unit, mate, gRest.after + 1, HeroOf(unit->pCharacterData->number));

    unit->items[0] = Gear_RollWeapon(gRest.after < 4 ? TIER_COMMON : TIER_UNCOMMON, unit, NULL, 0);
    unit->items[1] = 0;

    if (unit->ranks[ITYPE_STAFF] != 0)
        unit->items[1] = MakeNewItem(ITEM_STAFF_HEAL);

    if (gRest.after >= 8)
        unit->items[unit->items[1] == 0 ? 1 : 2] = MakeNewItem(ITEM_VULNERARY);
}

static int StartJob(int person)
{
    struct Spared * spared = Spared_Of(person);

    if (HeroOf(person) != NULL)
        return HeroOf(person)->as.first;

    return spared != NULL ? Spared_StartJob(spared) : GetCharacterData(person)->defaultClass;
}

/* One of the rolled as they would join. */
SCRATCH_DATA static struct Unit sRecruit = { 0 };
SCRATCH_DATA static struct Mate sRecruitMate = { 0 };

static struct Unit * Meet(int row)
{
    struct Unit * unit = &sRecruit;
    const struct ClassData * job;
    int i;

    CpuFill16(0, unit, sizeof(*unit));
    unit->pCharacterData = GetCharacterData(gRest.recruits[row]);
    unit->pClassData = job = GetClassData(StartJob(gRest.recruits[row]));
    unit->level = 1;
    unit->maxHP = job->baseHP;
    unit->pow = job->basePow;
    unit->skl = job->baseSkl;
    unit->spd = job->baseSpd;
    unit->def = job->baseDef;
    unit->res = job->baseRes;
    for (i = 0; i < 8; i++)
        unit->ranks[i] = job->baseRanks[i];

    CpuFill16(0, &sRecruitMate, sizeof(sRecruitMate));
    sRecruitMate.start = job->number;
    Prepare(unit, &sRecruitMate);
    return unit;
}

static bool HasJoined(int row)
{
    return (gRest.recruits[row] & HAS_JOINED) != 0;
}

static bool IsRecruit(int row)
{
    return row < ROLLED;
}

static int Recruit_Count(void)
{
    return ROLLED + 1;
}

static void Recruit_Row(int row)
{
    struct Unit * unit;

    if (!IsRecruit(row))
        Say(MSG_RECRUIT_ENOUGH);
    else if (HasJoined(row))
    {
        SayColor(TEXT_COLOR_SYSTEM_GRAY);
        Say(GetCharacterData(gRest.recruits[row] & ~HAS_JOINED)->nameTextId);
        SayAt(48);
        Say(MSG_RECRUIT_IS_IN);
    }
    else
    {
        unit = Meet(row);
        SayName(unit);
        SayAt(48);
        Say(unit->pClassData->nameTextId);
    }
}

static void Recruit_About(int row)
{
    struct Unit * unit;

    if (!IsRecruit(row))
    {
        Say(MSG_RECRUIT_ENOUGH_HELP);
        SayLine(1);
        Warlord_Say(Team_Size());
        return;
    }

    if (HasJoined(row))
        return;

    unit = Meet(row);
    if (Is_Beast(unit))
        Beast_SayBelly(&sRecruitMate);
    else
        Level_SayStats(unit);
    SayLine(2);
    Quirk_Say(gRest.recruits[row]);
    SayLine(1);
    if (sRecruitMate.second != 0) /* two class names don't fit in the row */
    {
        Say(MSG_RECRUIT_ALSO);
        Say(GetClassData(sRecruitMate.second)->nameTextId);
        Say(MSG_RECRUIT_ALSO_STOP);
    }
    SayPasts(gRest.recruits[row]);
}

static void Recruit_Beside(int row)
{
    struct Unit * unit;

    if (!IsRecruit(row) || HasJoined(row))
        return;

    unit = Meet(row);
    SayFace(unit);
    SayLine(2);
    Say(MSG_LEVEL_HEALTH);
    SayNumber(unit->maxHP);
    SayLine(3);
    SayItem(unit->items[0]);
}

#define NOBODY 0xFF

SCRATCH_DATA static u8 sPicked = 0; /* the row of who joins, or NOBODY */

static void Joins(int row)
{
    int person = gRest.recruits[row];
    struct Spared * spared = Spared_Of(person);
    struct Unit * unit = Team_Add(person, StartJob(person));
    const struct ClassData * before = unit->pClassData;

    Prepare(unit, Team_Mate(unit));
    if (unit->pClassData != before)
        Mastery_ClassChanged(unit, before);

    if (spared != NULL) /* the crowd remembers what it called them */
    {
        const struct Hero * hero = HeroOf(person);

        Team_Mate(unit)->epithets[0] = hero != NULL ? hero->epithets[0] : Captain_Epithet(person - PID_ENZO);
        Team_Mate(unit)->epithets[1] = hero != NULL ? hero->epithets[1] : 0;
        spared->job |= SPARED_GONE;
    }

    gRest.recruits[row] |= HAS_JOINED;
    Run_Save();
}

/* ---------------------------------------------------------------- who goes */

/* The noble is always the first, and always stays. */
static int Leave_Count(void)
{
    return Team_Size() - 1;
}

static void Leave_Row(int row)
{
    struct Unit * unit = Team_Get(row + 1);

    SayName(unit);
    SayAt(48);
    Say(unit->pClassData->nameTextId);
}

static void Leave_About(int row)
{
    Level_SayStats(Team_Get(row + 1));
    SayLine(1);
    Say(MSG_LEAVE_HELP);
}

static void Leave_Beside(int row)
{
    struct Unit * unit = Team_Get(row + 1);
    int i;

    SayFace(unit);
    for (i = 0; i < 3; i++)
    {
        SayLine(2 + i);
        if (unit->items[i] != 0)
            SayItem(unit->items[i]);
    }
}

static int Leave_Pick(ProcPtr proc, int row)
{
    Team_Remove(Team_Get(row + 1));

    if (sPicked != NOBODY)
        Joins(sPicked);
    else
        Run_Save();

    return PAGE_CLOSES;
}

static CONST_DATA struct Page sPageLeave = {
    .title = MSG_LEAVE_TITLE,
    .side = TRUE,
    .count = Leave_Count,
    .row = Leave_Row,
    .about = Leave_About,
    .beside = Leave_Beside,
    .pick = Leave_Pick,
    .back = Page_CloseAlways,
};

/* ---------------------------------------------------------------- the roll */

static int Recruit_Pick(ProcPtr proc, int row)
{
    if (!IsRecruit(row))
    {
        gRest.madeFor = FOR_NONE;
        Run_Save();
        return PAGE_CLOSES;
    }

    if (HasJoined(row))
        return PAGE_REFUSES;

    if (Team_Size() < FIGHT_MOST)
        Joins(row);
    else
    {
        sPicked = row;
        Page_Open(&sPageLeave, proc);
    }

    return PAGE_STAYS;
}

static int Recruit_Back(ProcPtr proc)
{
    return PAGE_REFUSES;
}

static CONST_DATA struct Page sPageRecruit = {
    .title = MSG_RECRUIT_TITLE,
    .side = TRUE,
    .tall = TRUE,
    .count = Recruit_Count,
    .row = Recruit_Row,
    .about = Recruit_About,
    .beside = Recruit_Beside,
    .pick = Recruit_Pick,
    .back = Recruit_Back,
};

static bool IsRolled(int place, bool alike)
{
    int i, j, size;
    const struct Recruit * roster = Team_Roster(&size);

    for (i = 0; i < ROLLED; i++)
        for (j = 0; j < size; j++)
            if (roster[j].person == gRest.recruits[i] && (j == place || (alike && roster[j].job == roster[place].job)))
                return TRUE;

    return FALSE;
}

/* Someone who could still turn up. known: from among those who were here before. other: with a class that none of
   those rolled already has. */
static bool CanTurnUp(int i, bool known, bool other)
{
    int size;
    const struct Recruit * one = Team_Roster(&size) + i;

    if (gRun.house == HOUSE_BEASTMASTER && !Beast_IsOpen(1 + i / 2)) /* two of each kind */
        return FALSE;

    if (gRun.house != HOUSE_BEASTMASTER && !Unlock_LetsJoin(one->person, one->job))
        return FALSE;

    return !Team_Has(one->person) && !IsRolled(i, other) && (sKnown >> i & 1) == known && !Hall_IsAway(one->person);
}

static int RollPerson(bool known, bool other)
{
    int i, size, count = 0;
    const struct Recruit * roster = Team_Roster(&size);

    for (i = 0; i < size; i++)
        if (CanTurnUp(i, known, other))
            count++;

    if (count == 0)
        return 0;

    count = Rest_Roll(count);

    for (i = 0; !CanTurnUp(i, known, other) || count-- != 0; i++)
        ;

    return roster[i].person;
}

/* A captain whom the player spared, by the run's dice, or 0. Beasts only join beasts, and people people. */
static int RollCaptain(void)
{
    u8 open[MOST_SPARED];
    int i, count = 0;

    for (i = 0; i < gSparedCount; i++)
        if (Spared_Of(gSpared[i].person) != NULL
            && (Claws_Of(SPARED_JOB(&gSpared[i])) != 0) == (gRun.house == HOUSE_BEASTMASTER))
            open[count++] = gSpared[i].person;

    return count == 0 || Rest_Roll(2) == 0 ? 0 : open[Rest_Roll(count)];
}

void Recruit_Open(int madeFor, ProcPtr parent)
{
    int i;

    for (i = 0; i < ROLLED; i++)
        gRest.recruits[i] = 0;

    Recruit_KnowTheTeam();
    Rest_Dice(ROLL_RECRUIT, madeFor << 8);

    for (i = 0; i < ROLLED; i++)
    {
        int person = RollPerson(FALSE, TRUE);

        if (person == 0)
            person = RollPerson(FALSE, FALSE);

        gRest.recruits[i] = person != 0 ? person : RollPerson(TRUE, FALSE);
    }

    i = RollCaptain();
    if (i != 0)
        gRest.recruits[0] = i;

    gRest.madeFor = madeFor;
    Run_Save();
    Recruit_OpenAgain(parent);
}

void Recruit_OpenAgain(ProcPtr parent)
{
    Page_Open(&sPageRecruit, parent);
}

void Recruit_LetGo(ProcPtr parent)
{
    Recruit_KnowTheTeam();
    sPicked = NOBODY;
    Page_Open(&sPageLeave, parent);
}
