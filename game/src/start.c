/* From the title or its menu (menu.c) into a run: a new one, or the one that was switched off. */

#include "hall.h"
#include "houses.h"
#include "menu.h"
#include "options.h"
#include "pasts.h"
#include "run.h"
#include "unlocks.h"
#include "bm.h"
#include "bmio.h"
#include "bmitem.h"
#include "bmsave.h"
#include "gamecontrol.h"
#include "hardware.h"
#include "m4a.h"
#include "soundwrapper.h"

#define LGAMECTRL_RESUME 8

extern u8 run_start[], run_end[];

SCRATCH_DATA u8 gWantedFight = 0;
SCRATCH_DATA struct WantedRun gWantedRun = { 0 };

void Day_Start(ProcPtr proc);

/* A run that tests can start in the middle */
static void SkipAhead(void)
{
    static CONST_DATA u8 team[3] = { PID_LORD, PID_ORSA, PID_KESH };
    static CONST_DATA u8 items[3] = { ITEM_SWORD_STEEL, ITEM_AXE_STEEL, ITEM_SWORD_STEEL };
    static CONST_DATA u8 pack[3] = { PID_LORD, PID_BRAMBLE, PID_NEEDLE };
    int i;

    gRun.step = gWantedRun.step;
    gRun.won = gWantedRun.won;
    gRun.stop = gWantedRun.stop;
    gRun.house = gWantedRun.house;
    Past_OfNoble(gWantedRun.past);

    if (gRun.house == HOUSE_BEASTMASTER)
    {
        for (i = 0; i < 3; i++)
            Team_Add(pack[i], GetCharacterData(pack[i])->defaultClass);

        UnitAddItem(Team_Get(0), MakeNewItem(items[0]));
        return;
    }

    for (i = 0; i < 3; i++)
        UnitAddItem(Team_Add(team[i], GetCharacterData(team[i])->defaultClass), MakeNewItem(items[i]));
}

static void NewRun(void)
{
    InitRN(GetGameClock());
    WriteNewGameSave(0, FALSE, 1, 1);
    Options_Bring();
    CpuFill16(0, run_start, run_end - run_start);

    gRecord.runs++;
    Record_Save();

    if (gWantedFight != 0)
    {
        gBout.fight = gWantedFight - 1;
        gPlaySt.chapterIndex = gFights[gBout.fight].arena;
    }
    else
    {
        gRun.seed = gWantedRun.seed != 0 ? gWantedRun.seed : GetGameClock() + gRecord.runs * 0x10001;
        gRun.step = STEP_HOUSE;

        if (gWantedRun.step != STEP_NONE)
            SkipAhead();
    }

    gWantedFight = 0;
    CpuFill16(0, &gWantedRun, sizeof(gWantedRun));

    Tell_run_begin(0);

    if (gRun.step != STEP_NONE)
        Run_Save(); /* so that switching off on the first screen comes back to the same run */
}

bool Start_HasRun(void)
{
    return IsValidSuspendSave(SAVE_ID_SUSPEND);
}

/* The day, or the arena if there is none */
static void Begin(ProcPtr gameControl)
{
    Proc_Goto(gameControl, LGAMECTRL_EXEC_BM_EXT);

    if (gRun.step != STEP_NONE)
        Day_Start(gameControl); /* the arena waits for it */
}

void Start_Continue(ProcPtr gameControl)
{
    ReadSuspendSave(SAVE_ID_SUSPEND);
    Options_Bring(); /* they may have changed after it was saved */

    if (gRun.step == STEP_NONE || gRun.step == STEP_FIGHT)
        Proc_Goto(gameControl, LGAMECTRL_RESUME);
    else
        Begin(gameControl);
}

void Start_NewRun(ProcPtr gameControl)
{
    Trials_GiveUp();
    NewRun();
    Begin(gameControl);
}

/* The title is gone. With Select held a new run begins at once, without the menu. */
void Start_FromTitle(ProcPtr gameControl)
{
    gBmSt.lock = 0; /* a lost fight leaves this set, and the next one would never start */
    Record_Load();
    Hall_FindChampion();
    Unlock_CatchUp();

    if (gKeyStatusPtr->heldKeys & SELECT_BUTTON)
    {
        Start_NewRun(gameControl);
        return;
    }

    /* No run is on, but the last one may still be in memory */
    CpuFill16(0, run_start, run_end - run_start);
    InitPlayConfig(0, 0);
    Options_Bring();
    Menu_Open(gameControl);
}

/* The original story and its world map would come first otherwise. */
void Start_SkipStory(ProcPtr proc)
{
    gBmSt.lock = 0;
    Proc_Goto(proc, LGAMECTRL_EXEC_BM_EXT);
}

/* The original shows a chapter's name for eight seconds, and its names are pictures. A bout just begins:
   the opening scene fades in. */
void Start_NoChapterTitle(ProcPtr proc)
{
}
