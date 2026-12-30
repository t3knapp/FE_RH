/* Where the pieces of the first real fight meet, and none of them could settle it alone. */

#include "crowd.h"
#include "bmphase.h"

#define PLAYER_PHASE_OVER 3 /* the label in gProcScr_PlayerPhase */

/* An option of the original's ends the turn once everyone has gone. With an encore for sale, someone may go
   again. */
void Join1_EndTurnByItself(ProcPtr proc)
{
    if (gPlaySt.config.disableAutoEndTurns || GetPhaseAbleUnitCount(gPlaySt.faction) != 0 || Crowd_SellsEncore())
        return;

    Proc_Goto(proc, PLAYER_PHASE_OVER);
}
