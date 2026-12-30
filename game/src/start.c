/* From the title straight to the sand. A suspended fight goes on where it was, unless Select is held. */

#include "hall.h"
#include "houses.h"
#include "options.h"
#include "pasts.h"
#include "run.h"
#include "unlocks.h"
#include "bm.h"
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

void Start_FromTitle(ProcPtr proc)
{
    gBmSt.lock = 0; /* a lost fight leaves this set, and the next one would never start */
    Record_Load();
    Hall_FindChampion();
    Unlock_CatchUp();

    if (IsValidSuspendSave(SAVE_ID_SUSPEND) && !(gKeyStatusPtr->heldKeys & SELECT_BUTTON))
    {
        ReadSuspendSave(SAVE_ID_SUSPEND);
        Options_Bring(); /* they may have changed after it was saved */

        if (gRun.step == STEP_NONE || gRun.step == STEP_FIGHT)
        {
            Proc_Goto(proc, LGAMECTRL_RESUME);
            return;
        }
    }
    else
    {
        Trials_GiveUp();
        NewRun();
    }

    Proc_Goto(proc, LGAMECTRL_EXEC_BM_EXT);

    if (gRun.step != STEP_NONE)
        Day_Start(proc); /* the arena waits for it */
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
