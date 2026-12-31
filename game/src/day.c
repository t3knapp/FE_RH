/* The day between two bouts: which screen comes when, and in and out of the arena. Every finished screen is saved,
   so switching off comes back to the one that was open. */

#include "road.h"
#include "classes.h"
#include "crowd.h"
#include "gambler.h"
#include "patrons.h"
#include "quarters.h"
#include "unlocks.h"
#include "bm.h"
#include "bmio.h"
#include "bmsave.h"
#include "worldmap.h"
#include "gamecontrol.h"
#include "mu.h"

void Team_Settle(void);

/* Open the screen of this step. One with nothing to choose opens nothing. */
static void Day_Open(ProcPtr proc)
{
    gCrowd.watching = FALSE; /* or the roar of the last bout shows over the next arena while it is still black */

    switch (gRun.step)
    {
    case STEP_HOUSE:
        Start_House(proc);
        break;

    case STEP_NOBLE:
        Start_Noble(proc);
        break;

    case STEP_WEAPON:
        Start_Weapon(proc);
        break;

    case STEP_PAST:
        Start_Past(proc);
        break;

    case STEP_FIGHTERS:
        Start_Fighters(proc);
        break;

    case STEP_CHANT:
        if (!Unlock_IsFirstRun())
            Start_Chant(proc);
        break;

    case STEP_QUARTERS:
        Quarters_Open(proc);
        break;

    case STEP_WON:
        Team_Settle();
        break;

    case STEP_LEVEL:
        Rest_Level(proc);
        break;

    case STEP_DEAL:
        Patron_Pays(proc);
        break;

    case STEP_REWARD:
        Reward_Open(proc);
        break;

    case STEP_REST:
        Rest_Open(proc);
        break;

    case STEP_SHOP:
        Shop_Open(proc);
        break;

    case STEP_ROAD:
        gRun.named = PRIZE_NONE;
        Patron_Forget();
        Road_Open(proc);
        break;

    case STEP_NAME:
        if (gRun.stop == STOP_BIG && gRun.won + 1 < BOUTS)
            Reward_Name(proc);
        break;

    case STEP_PATRON:
        Patron_Open(proc);
        break;
    }
}

/* Levels come at STEP_LEVEL and from lessons after it. The next thing on the screen is what they lead to. */
static void Day_Promotes(ProcPtr proc)
{
    if (gRun.step > STEP_LEVEL && gRun.step <= STEP_READY)
        Promote_Open(proc);
}

/* What a run opened is told on its last pages, in fixes2.c. One that was given up from the title has none, so the next
   run starts with it. The very first one has none. Before all that, the old gambler asks whoever he doesn't know yet. */
static void Day_TellsNews(ProcPtr proc)
{
    if (gRun.step != STEP_HOUSE)
        return;

    if (Gambler_IsNew())
    {
        Hello_Open(proc);
        Proc_Goto(proc, 1); /* the news come after him */
    }
    else if (gRecord.runs > 1 || !Unlock_IsFirstRun())
        Unlocks_TellNews(proc);
}

static void Day_FirstChant(ProcPtr proc)
{
    if (gRun.step > STEP_WON && gRun.step <= STEP_READY && Start_ChantIsDue())
        Start_Chant(proc);
}

static void Day_Next(ProcPtr proc)
{
    if (gRun.step == STEP_READY)
        return;

    gRun.step = gRun.step == STEP_QUARTERS ? STEP_ROAD : gRun.step + 1;
    Run_Save();

    if (gRun.step != STEP_READY)
        Proc_Goto(proc, 0);
}

static void Day_Over(void)
{
    struct Stop stop;

    Road_Here(&stop);
    gPlaySt.chapterIndex = stop.arena;
    gBout.fight = FIGHT_OF_RUN;
}

static CONST_DATA struct ProcCmd sProc_Day[] = {
    PROC_NAME("DAY"),
    PROC_SLEEP(1),
PROC_LABEL(0),
    PROC_CALL(Day_TellsNews),
    PROC_YIELD,
    PROC_CALL(Day_FirstChant),
    PROC_YIELD,
    PROC_CALL(Day_Promotes),
    PROC_YIELD,
    PROC_CALL(Day_Open),
    PROC_SLEEP(0),
    PROC_CALL(Day_Next),
    PROC_CALL(Day_Over),
    PROC_END,
PROC_LABEL(1),
    PROC_YIELD, /* until his page is closed */
    PROC_GOTO(0),
    PROC_END
};

/* From the title, a new run or one that was switched off between bouts. The arena follows. */
void Day_Start(ProcPtr proc)
{
    Proc_StartBlocking(sProc_Day, proc);
}

/* The original would heal everyone here, and then ask where to save. */
void Day_AfterBout(ProcPtr proc)
{
    if (gRun.step != STEP_NONE)
        Day_Start(proc);
}

void Day_KeepTeam(ProcPtr proc)
{
}

/* The original heals the whole team each time a map loads, in two places. These two leave that out, and
   Team_Settle has done the rest. */
void Day_KeepWounds(void)
{
}

void Day_ClearSand(void)
{
    int i;

    for (i = FACTION_GREEN + 1; i < FACTION_PURPLE; i++)
        if (UNIT_IS_VALID(GetUnit(i)))
            ClearUnit(GetUnit(i));
}

/* The original takes some chapter numbers for chance meetings on its world map. */
u32 Day_MapKind(void)
{
    return BATTLEMAP_KIND_STORY;
}
