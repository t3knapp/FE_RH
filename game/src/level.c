/* Levels and lessons: what everyone gains after a fight, and what training adds. */

#include "rest.h"
#include "deeds.h"
#include "crowdpleaser.h"
#include "classes.h"
#include "beasts.h"
#include "charms.h"
#include "gear.h"
#include "page.h"
#include "pasts.h"
#include "run.h"
#include "fontgrp.h"

#define A_LEVEL 100    /* exp */
#define LEVEL_MOST 20  /* the game's own limit */
#define HEALTH_MOST 63
#define STAT_MOST 31
#define FOR_A_LESSON 0x100 /* its dice are not those of the level after the fight */

int A_Third(int health)
{
    return (health + 2) / 3;
}

/* ---------------------------------------------------------------- one level */

enum
{
    POWER,
    SKILL,
    SPEED,
    DEFENSE,
    RESISTANCE,
    STATS,
};

/* What a level raised, for the page that shows it. A bit a stat, and the number of levels. */
struct Gain
{
    u8 levels;
    u8 health;
    u8 stats[STATS];
};

SCRATCH_DATA static struct Gain sGains[TEAM_MOST] = { 0 };

static s8 * StatOf(struct Unit * unit, int stat)
{
    switch (stat)
    {
    case POWER:
        return &unit->pow;
    case SKILL:
        return &unit->skl;
    case SPEED:
        return &unit->spd;
    case DEFENSE:
        return &unit->def;
    default:
        return &unit->res;
    }
}

static int GrowthOf(struct Unit * unit, int stat)
{
    const struct ClassData * job = unit->pClassData;

    switch (stat)
    {
    case POWER:
        return job->growthPow;
    case SKILL:
        return job->growthSkl;
    case SPEED:
        return job->growthSpd;
    case DEFENSE:
        return job->growthDef;
    default:
        return job->growthRes;
    }
}

/* One health and three different stats, or four with the Unfinished Book, each as likely as its class says. One at its most is passed over. */
static void RaiseOnce(struct Unit * unit, struct Gain * gain)
{
    int i, picked, chances[STATS], sum = 0;

    unit->level++;
    gain->levels++;

    if (unit->maxHP < HEALTH_MOST)
    {
        unit->maxHP++;
        unit->curHP++;
        gain->health++;
    }

    for (i = 0; i < STATS; i++)
    {
        chances[i] = *StatOf(unit, i) < STAT_MOST ? GrowthOf(unit, i) : 0;
        sum += chances[i];
    }

    for (picked = 0; picked < (Charm_Has(unit, ITEM_UNFINISHED_BOOK) ? 4 : 3) && sum > 0; picked++)
    {
        int roll = Rest_Roll(sum);

        for (i = 0; roll >= chances[i]; i++)
            roll -= chances[i];

        (*StatOf(unit, i))++;
        gain->stats[i]++;
        sum -= chances[i];
        chances[i] = 0;
    }
}

static void Gain(struct Unit * unit, int exp, struct Gain * gain)
{
    exp += unit->exp;

    while (exp >= A_LEVEL && unit->level < LEVEL_MOST)
    {
        RaiseOnce(unit, gain);
        exp -= A_LEVEL;
    }

    unit->exp = exp < A_LEVEL ? exp : A_LEVEL - 1;
}

void Level_Reach(struct Unit * unit, int level)
{
    struct Gain nobodyLooks;

    while (unit->level < level)
        RaiseOnce(unit, &nobodyLooks);

    unit->curHP = unit->maxHP;
}

/* ---------------------------------------------------------------- the page that shows it */

static int Level_Count(void)
{
    return Team_Size();
}

static void Level_Row(int row)
{
    struct Unit * unit = Team_Get(row);
    struct Gain * gain = &sGains[row];

    SayName(unit);
    SayAt(56);
    Say(MSG_LEVEL);
    if (gain->levels != 0)
    {
        SayNumber(unit->level - gain->levels);
        Say(MSG_LEVEL_TO);
        SayColor(TEXT_COLOR_SYSTEM_GREEN);
    }
    SayNumber(unit->level);
    SayColor(TEXT_COLOR_SYSTEM_WHITE);

    if (Team_Mate(unit)->hurt)
    {
        SayAt(136);
        SayColor(TEXT_COLOR_SYSTEM_GOLD);
        Say(MSG_LEVEL_HURT);
    }
}

static CONST_DATA u16 sStatNames[STATS] = {
    MSG_LEVEL_POWER, MSG_LEVEL_SKILL, MSG_LEVEL_SPEED, MSG_LEVEL_DEFENSE, MSG_LEVEL_RESISTANCE,
};

static void SayGain(int name, int now, int gained)
{
    Say(name);
    SayColor(gained != 0 ? TEXT_COLOR_SYSTEM_GREEN : TEXT_COLOR_SYSTEM_BLUE);
    SayNumber(now);
    SayColor(TEXT_COLOR_SYSTEM_WHITE);
}

static void SayStats(struct Unit * unit, const struct Gain * gain)
{
    int i;

    for (i = 0; i < STATS; i++)
        SayGain(sStatNames[i], *StatOf(unit, i), gain != NULL ? gain->stats[i] : 0);
}

void Level_SayStats(struct Unit * unit)
{
    SayStats(unit, NULL);
}

/* In numbers, but for the Crowdpleaser. There nobody has health, and all that counts is which hits cost nothing */
void Level_SayHealth(struct Unit * unit)
{
    if (Bar_IsHouse())
    {
        Say(MSG_LEVEL_SHRUGS);
        SayNumber(Bar_ShrugsOff(unit->maxHP));
        return;
    }

    Say(MSG_LEVEL_HEALTH);
    SayNumber(unit->maxHP);
}

#define LEGEND_AT 88

static void Level_About(int row)
{
    struct Unit * unit = Team_Get(row);

    if (Bar_IsHouse())
        Level_SayHealth(unit);
    else
    {
        SayGain(MSG_LEVEL_HEALTH, unit->curHP, 0);
        SayGain(MSG_GEAR_OF, unit->maxHP, sGains[row].health);
    }

    if (unit->level >= LEGEND_LEVEL && Class_Picks(unit, Team_Mate(unit)) == 2 && Epithet_Count(unit) < EPITHETS_MOST)
    {
        SayAt(LEGEND_AT); /* why there is no legend to pick */
        Say(MSG_LEGEND_LACKS);
        SayNumber(Epithet_Count(unit));
        Say(MSG_LEGEND_LACKS_OF);
    }
    else if (unit->exp != 0)
    {
        Say(MSG_LEVEL_EXP);
        SayNumber(unit->exp);
        Say(MSG_LEVEL_EXP_OF);
    }

    SayLine(1);
    SayStats(unit, &sGains[row]);
}

/* What found no place after the bout comes next. Lessons show this page too, and have nothing to do with it. */
static int Level_Back(ProcPtr proc)
{
    if (gRun.step == STEP_LEVEL)
        Gear_GivePending(proc);

    return PAGE_CLOSES;
}

static int Level_Pick(ProcPtr proc, int row)
{
    return Level_Back(proc);
}

static CONST_DATA struct Page sPageGains = {
    .title = MSG_LEVEL_TITLE,
    .count = Level_Count,
    .row = Level_Row,
    .about = Level_About,
    .pick = Level_Pick,
    .back = Level_Back,
    .lessons = AT_LEVELS,
};

static void ShowGains(ProcPtr parent)
{
    Page_Open(&sPageGains, parent);
}

/* ---------------------------------------------------------------- the day after a fight */

void Rest_Level(ProcPtr parent)
{
    int i;

    Rest_Look();
    CpuFill16(0, sGains, sizeof(sGains));

    if (!(gRest.done & DONE_LEVEL))
    {
        for (i = 0; i < Team_Size(); i++)
        {
            struct Unit * unit = Team_Get(i);

            Rest_Dice(ROLL_LEVEL, unit->pCharacterData->number);
            Gain(unit, A_LEVEL + Past_ExtraExp(unit), &sGains[i]);

            if (Team_Mate(unit)->hurt)
                unit->curHP = (unit->maxHP + 1) / 2;
            else
                unit->curHP = unit->curHP + A_Third(unit->maxHP) < unit->maxHP
                    ? unit->curHP + A_Third(unit->maxHP) : unit->maxHP;
        }

        Gear_Tidy();
        gRest.done |= DONE_LEVEL;
        Run_Save();
    }

    ShowGains(parent);
}

/* ---------------------------------------------------------------- extra lessons */

/* Wherever it comes from, nobody has more than one in a circuit. */
static bool CanLearn(struct Unit * unit)
{
    return Team_Mate(unit)->lessonIn != CIRCUIT_OF(gRest.after) && unit->level < LEVEL_MOST;
}

bool Train_IsPossible(void)
{
    int i;

    for (i = 0; i < Team_Size(); i++)
        if (CanLearn(Team_Get(i)))
            return TRUE;

    return FALSE;
}

static void Teach(int row)
{
    struct Unit * unit = Team_Get(row);

    if (!CanLearn(unit))
        return;

    Team_Mate(unit)->lessonIn = CIRCUIT_OF(gRest.after);
    Rest_Dice(ROLL_LEVEL, unit->pCharacterData->number + FOR_A_LESSON);
    Gain(unit, gRest.lessonExp, &sGains[row]);
}

static int Train_Count(void)
{
    return Team_Size();
}

static bool CanPick(int row)
{
    return CanLearn(Team_Get(row));
}

static void Train_Row(int row)
{
    struct Unit * unit = Team_Get(row);

    SayColor(CanPick(row) ? TEXT_COLOR_SYSTEM_WHITE : TEXT_COLOR_SYSTEM_GRAY);
    SayName(unit);
    SayAt(56);
    Say(MSG_LEVEL);
    SayNumber(unit->level);
    SayAt(88);
    Say(unit->pClassData->nameTextId);
}

static void Train_About(int row)
{
    struct Unit * unit = Team_Get(row);

    if (CanPick(row))
    {
        Say(MSG_TRAIN_EXP);
        SayNumber(gRest.lessonExp);
        Say(MSG_TRAIN_ON_TOP);
        SayNumber(unit->exp);
        Say(MSG_TRAIN_FULL);
    }
    else
        Say(MSG_TRAIN_DONE);

    SayLine(1);
    Level_SayStats(unit);
}

static bool Train_IsOver(void)
{
    int i;

    if (gRest.lessonPeople != 0)
        for (i = 0; i < Team_Size(); i++)
            if (CanPick(i))
                return FALSE;

    gRest.lessonPeople = 0;
    return TRUE;
}

static int Train_Pick(ProcPtr proc, int row)
{
    if (!CanPick(row))
        return PAGE_REFUSES;

    Teach(row);
    gRest.lessonPeople--;
    Run_Save();

    if (Train_IsOver())
        ShowGains(proc);

    return PAGE_STAYS;
}

static int Train_Back(ProcPtr proc)
{
    return PAGE_REFUSES;
}

static CONST_DATA struct Page sPageTrain = {
    .title = MSG_TRAIN_WHO,
    .count = Train_Count,
    .row = Train_Row,
    .about = Train_About,
    .pick = Train_Pick,
    .back = Train_Back,
    .isOver = Train_IsOver,
};

void Train_OpenAgain(ProcPtr parent)
{
    CpuFill16(0, sGains, sizeof(sGains));

    if (!Train_IsOver())
        Page_Open(&sPageTrain, parent);
}

void Train_Open(int exp, int people, ProcPtr parent)
{
    int i;

    gRest.lessonExp = exp;
    gRest.lessonPeople = people;

    if (people < Team_Size())
    {
        Run_Save();
        Train_OpenAgain(parent);
        return;
    }

    CpuFill16(0, sGains, sizeof(sGains));
    for (i = 0; i < Team_Size(); i++)
        Teach(i);

    gRest.lessonPeople = 0;
    Run_Save();
    ShowGains(parent);
}
