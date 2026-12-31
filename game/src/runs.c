/* The list of all runs (runs.h): what is written down as one ends, and the page that shows them. */

#include "runs.h"
#include "houses.h"
#include "loot.h"
#include "page.h"
#include "road.h"
#include "bmitem.h"
#include "fontgrp.h"


/* ---------------------------------------------------------------- what is kept */

/* The first weapon or staff they carry, as the hall has it */
static int WeaponOf(struct Unit * unit)
{
    int i;

    for (i = 0; i < UNIT_ITEM_COUNT; i++)
        if (unit->items[i] != 0 && (GetItemAttributes(unit->items[i]) & (IA_WEAPON | IA_STAFF)))
            return ITEM_INDEX(unit->items[i]);

    return 0;
}

void Runs_Keep(int how)
{
    struct EndedRun run;
    struct Unit * noble = Team_Get(0);
    struct Stop stop;
    int i;

    CpuFill16(0, &run, sizeof(run));
    Road_Here(&stop);

    run.number = gRecord.ended;
    run.house = gRun.house;
    run.won = gRun.won;
    run.how = how;
    run.type = stop.type;
    run.boss = stop.boss;
    run.spared = gSparedCount;

    run.level = noble->level;
    run.item = WeaponOf(noble);
    run.job = noble->pClassData->number;

    for (i = 1; i < gRun.size; i++)
    {
        struct Unit * unit = Team_Get(i);

        run.mates[i - 1] = unit->pCharacterData->number;
        run.levels[i - 1] = unit->level;
        if (unit->state & US_DEAD)
            run.fell |= 1 << (i - 1);
    }

    run.dead = Dead_Count();
    for (i = 0; i < run.dead && i < GONE_KEPT; i++)
        run.gone[i] = Dead_At(i);

    Save_KeepRun(&run);
}

/* ---------------------------------------------------------------- the page */

/* From the newest to the oldest that can be read. Those from before there was a list aren't on it. */
static int Listed(void)
{
    struct EndedRun run;
    int count = gRecord.ended < RUNS_MOST ? gRecord.ended : RUNS_MOST;

    while (count > 0 && !Save_ReadRun(&run, gRecord.ended - count + 1))
        count--;

    return count;
}

static int Runs_Count(void)
{
    int count = Listed();

    return count != 0 ? count : 1;
}

/* FALSE if nothing is there to tell. */
static bool ReadRow(int row, struct EndedRun * run)
{
    return row < gRecord.ended && Save_ReadRun(run, gRecord.ended - row);
}

#define TAB_RUNS 100 /* the arrows of page.c are before it */
#define TOP_WON 142
#define TOP_LOST 180

void Runs_SayTabs(bool isList)
{
    SayColor(isList ? TEXT_COLOR_SYSTEM_WHITE : TEXT_COLOR_SYSTEM_GOLD);
    Say(MSG_HALL_TITLE);
    SayAt(TAB_RUNS);
    SayColor(isList ? TEXT_COLOR_SYSTEM_GOLD : TEXT_COLOR_SYSTEM_WHITE);
    Say(MSG_RUNS_TITLE);

    if (!isList)
        return;

    SayAt(TOP_WON);
    SayColor(TEXT_COLOR_SYSTEM_BLUE);
    Say(MSG_RUNS_W);
    Say(MSG_RUNS_GAP);
    SayNumber(gRecord.won);
    SayAt(TOP_LOST);
    SayColor(COLOR_RELIC);
    Say(MSG_RUNS_L);
    Say(MSG_RUNS_GAP);
    SayNumber(gRecord.ended - gRecord.won);
}

static void Runs_Title(void)
{
    Runs_SayTabs(TRUE);
}

#define ROW_NUMBER 12
#define ROW_HOUSE 34
#define ROW_WON 101

static CONST_DATA u16 sHouses[] = {
    [HOUSE_NONE] = MSG_RUNS_WARLORD, /* only runs that tests start in the middle */
    [HOUSE_WARLORD] = MSG_RUNS_WARLORD,
    [HOUSE_BEASTMASTER] = MSG_RUNS_BEASTS,
    [HOUSE_STANDARD_BEARER] = MSG_RUNS_BEARER,
    [HOUSE_CROWDPLEASER] = MSG_RUNS_CROWD,
};

static void Runs_Row(int row)
{
    struct EndedRun run;

    if (!ReadRow(row, &run))
    {
        SayColor(TEXT_COLOR_SYSTEM_GRAY);
        Say(Listed() == 0 ? MSG_RUNS_EMPTY : MSG_RUNS_UNREADABLE);
        return;
    }

    SayColor(run.how == ENDED_FREE ? TEXT_COLOR_SYSTEM_BLUE : COLOR_RELIC);
    Say(run.how == ENDED_FREE ? MSG_RUNS_W : MSG_RUNS_L);
    SayColor(TEXT_COLOR_SYSTEM_WHITE);
    SayAt(ROW_NUMBER);
    SayNumber(run.number);
    SayAt(ROW_HOUSE);
    Say(sHouses[run.house]);
    SayAt(ROW_WON);
    SayNumber(run.won);
    Say(MSG_RUNS_OF_NINE);
}

static void SayPerson(int person)
{
    Say(GetCharacterData(person)->nameTextId);
}

static void SayMates(const struct EndedRun * run)
{
    int i;

    if (run->mates[0] == 0)
    {
        SayColor(TEXT_COLOR_SYSTEM_GRAY);
        Say(MSG_RUNS_ALONE);
    }

    for (i = 0; i < MATES_KEPT && run->mates[i] != 0; i++)
    {
        if (i != 0)
            Say(MSG_RUNS_COMMA);
        SayColor(run->fell >> i & 1 ? TEXT_COLOR_SYSTEM_GRAY : TEXT_COLOR_SYSTEM_WHITE);
        SayPerson(run->mates[i]);
        Say(MSG_RUNS_GAP);
        SayNumber(run->levels[i]);
    }
}

static void SayGone(const struct EndedRun * run)
{
    int i;

    SayColor(TEXT_COLOR_SYSTEM_GRAY);

    if (run->dead == 0)
    {
        Say(MSG_RUNS_NONE_GONE);
        return;
    }

    Say(MSG_RUNS_GONE);

    for (i = 0; i < run->dead && i < GONE_KEPT; i++)
    {
        if (i != 0)
            Say(MSG_RUNS_COMMA);
        SayPerson(run->gone[i]);
    }

    if (run->dead > GONE_KEPT)
    {
        Say(MSG_RUNS_AND_MORE);
        SayNumber(run->dead - GONE_KEPT);
    }
}

#define ABOUT_SPARED 160

static void SayEnd(const struct EndedRun * run)
{
    if (run->how == ENDED_LOST)
    {
        Say(MSG_RUNS_LOST_TO);
        Say(run->type == TEAM_BOSS ? gRoadWords.bosses[run->boss] : gRoadWords.types[run->type]);
    }
    else
        Say(run->how == ENDED_FREE ? MSG_RUNS_FREE : MSG_RUNS_GIVEN_UP);

    SayAt(ABOUT_SPARED);
    Say(MSG_RUNS_SPARED);
    SayNumber(run->spared);
}

static void Runs_About(int row)
{
    struct EndedRun run;

    if (!ReadRow(row, &run))
    {
        int help = Listed() == 0 ? MSG_RUNS_EMPTY_HELP : MSG_RUNS_UNREADABLE_HELP;

        Say(help);
        SayLine(1);
        SaySecond(help);
        return;
    }

    SayMates(&run);
    SayLine(1);
    SayGone(&run);
    SayLine(2);
    SayEnd(&run);
}

static void Runs_Beside(int row)
{
    struct EndedRun run;
    struct Unit noble;

    if (!ReadRow(row, &run))
        return;

    CpuFill16(0, &noble, sizeof(noble));
    noble.pCharacterData = GetCharacterData(PID_LORD);
    noble.pClassData = GetClassData(run.job);
    SayFace(&noble);
    Say(MSG_LEVEL);
    SayNumber(run.level);

    if (run.item != 0)
    {
        SayLine(3);
        SayItem(run.item);
    }
}

static int Runs_Pick(ProcPtr proc, int row)
{
    return PAGE_CLOSES;
}

CONST_DATA struct Page gPageRuns = {
    .sayTitle = Runs_Title,
    .side = TRUE,
    .tall = TRUE,
    .count = Runs_Count,
    .row = Runs_Row,
    .about = Runs_About,
    .beside = Runs_Beside,
    .pick = Runs_Pick,
    .back = Page_CloseAlways,
    .turn = &gPageHall,
};
