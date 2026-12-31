/* Quarters, and who sits out (quarters.h). What each of them does stands where it happens: rest.c, shop.c, run.c and
   road.c ask here. */

#include "quarters.h"
#include "crowdpleaser.h"
#include "page.h"
#include "unlocks.h"
#include "fontgrp.h"

RUN_DATA struct Quarters gQuarters = { 0 };

bool Quarters_Are(int kind)
{
    return gQuarters.kind == kind;
}

bool Quarters_Have(int kind)
{
    return gQuarters.kind == kind && !gQuarters.used;
}

int Team_Room(void)
{
    return Quarters_Are(QUARTERS_BUNK) ? TEAM_MOST : FIGHT_MOST;
}

/* ---------------------------------------------------------------- the choice */

struct Words
{
    u16 name;
    u16 about; /* two lines */
};

static CONST_DATA struct Words sWords[QUARTERS_KINDS] = {
    [QUARTERS_BUNK] = { MSG_QUARTERS_BUNK, MSG_QUARTERS_BUNK_ABOUT },
    [QUARTERS_GRINDSTONE] = { MSG_QUARTERS_GRINDSTONE, MSG_QUARTERS_GRINDSTONE_ABOUT },
    [QUARTERS_COT] = { MSG_QUARTERS_COT, MSG_QUARTERS_COT_ABOUT },
    [QUARTERS_POSTS] = { MSG_QUARTERS_POSTS, MSG_QUARTERS_POSTS_ABOUT },
    [QUARTERS_FRIEND] = { MSG_QUARTERS_FRIEND, MSG_QUARTERS_FRIEND_ABOUT },
};

static int Quarters_Count(void)
{
    return QUARTERS_KINDS - 1;
}

/* The Crowdpleaser's people have no health to get back. */
static bool IsUseless(int row)
{
    return row + 1 == QUARTERS_COT && Bar_IsHouse();
}

static void Quarters_Row(int row)
{
    if (IsUseless(row))
        SayColor(TEXT_COLOR_SYSTEM_GRAY);

    Say(sWords[row + 1].name);
}

static void Quarters_About(int row)
{
    Say(sWords[row + 1].about);
    SayLine(1);
    SaySecond(sWords[row + 1].about);
}

static void Quarters_MoveIn(int row)
{
    gQuarters.kind = row + 1;
}

static int Quarters_Pick(ProcPtr proc, int row)
{
    if (IsUseless(row))
        return PAGE_REFUSES;

    Page_AskAgain(proc, Quarters_About, Quarters_MoveIn, row);
    return PAGE_STAYS;
}

static bool Quarters_IsOver(void)
{
    return gQuarters.kind != QUARTERS_NONE;
}

static CONST_DATA struct Page sPageQuarters = {
    .title = MSG_QUARTERS_TITLE,
    .count = Quarters_Count,
    .row = Quarters_Row,
    .about = Quarters_About,
    .pick = Quarters_Pick,
    .isOver = Quarters_IsOver,
    .lessons = AT_QUARTERS,
};

void Quarters_Open(ProcPtr proc)
{
    if (Unlock_IsOpen(LOCK_QUARTERS, 0))
        Page_Open(&sPageQuarters, proc);
}

/* ---------------------------------------------------------------- the bench */

SCRATCH_DATA static u8 sFighting = 0; /* how many are to be left */

static bool IsBenched(int place)
{
    return gQuarters.benched >> place & 1;
}

/* A fifth never fits on the sand, whether anybody was asked or not. */
bool Bench_Stands(int place)
{
    int i, before = 0;

    for (i = 0; i < place; i++)
        before += !IsBenched(i);

    return !IsBenched(place) && before < FIGHT_MOST;
}

static int StillIn(void)
{
    int i, count = 0;

    for (i = 0; i < gRun.size; i++)
        count += !IsBenched(i);

    return count;
}

/* The place on the team of the row-th who could sit out. Never the noble */
static int PlaceAt(int row)
{
    int i;

    for (i = 1; IsBenched(i) || row-- != 0; i++)
        ;

    return i;
}

static int Bench_Count(void)
{
    return StillIn() - 1;
}

static void Bench_Row(int row)
{
    struct Unit * unit = Team_Get(PlaceAt(row));

    SayName(unit);
    SayAt(48);
    Say(unit->pClassData->nameTextId);

    if (Bar_IsHouse())
        return;

    SayAt(120);
    Say(MSG_BENCH_HEALTH);
    SayNumber(unit->curHP);
    Say(MSG_BENCH_OF);
    SayNumber(unit->maxHP);
}

static void Bench_About(int row)
{
    Say(MSG_BENCH_ABOUT);
    SayLine(1);
    SaySecond(MSG_BENCH_ABOUT);
}

static int Bench_Pick(ProcPtr proc, int row)
{
    gQuarters.benched |= 1 << PlaceAt(row);
    Run_Save();
    return PAGE_STAYS;
}

static bool Bench_IsOver(void)
{
    return StillIn() <= sFighting;
}

static CONST_DATA struct Page sPageBench = {
    .title = MSG_BENCH_TITLE,
    .count = Bench_Count,
    .row = Bench_Row,
    .about = Bench_About,
    .pick = Bench_Pick,
    .isOver = Bench_IsOver,
};

void Bench_Ask(int fighting, ProcPtr parent)
{
    sFighting = fighting;

    if (!Bench_IsOver())
        Page_Open(&sPageBench, parent);
}
