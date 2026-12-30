/* From the title straight to the sand. A suspended fight goes on where it was, unless Select is held. */

#include "roar.h"
#include "bm.h"
#include "bmsave.h"
#include "gamecontrol.h"
#include "hardware.h"
#include "m4a.h"
#include "soundwrapper.h"

#define LGAMECTRL_RESUME 8

extern u8 run_start[], run_end[];

SCRATCH_DATA u8 gWantedFight = 0;

static void NewRun(void)
{
    InitRN(GetGameClock());
    WriteNewGameSave(0, FALSE, 1, 1);
    gPlaySt.config.disableAutoEndTurns = TRUE; /* with everyone done there may still be roar to spend */
    CpuFill16(0, run_start, run_end - run_start);

    gRecord.runs++;
    Record_Save();

    gBout.fight = gWantedFight != 0 ? gWantedFight - 1 : FIGHT_FIRST;
    gWantedFight = 0;
    gPlaySt.chapterIndex = gFights[gBout.fight].arena;

    Tell_run_begin(0);
}

void Start_FromTitle(ProcPtr proc)
{
    gBmSt.lock = 0; /* a lost fight leaves this set, and the next one would never start */
    Record_Load();

    if (IsValidSuspendSave(SAVE_ID_SUSPEND) && !(gKeyStatusPtr->heldKeys & SELECT_BUTTON))
    {
        ReadSuspendSave(SAVE_ID_SUSPEND);
        Proc_Goto(proc, LGAMECTRL_RESUME);
        return;
    }

    NewRun();
    Proc_Goto(proc, LGAMECTRL_EXEC_BM_EXT);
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
