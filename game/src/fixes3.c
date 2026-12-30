/* What the playtest of the builds found: how sure a critical may be, and the words that say more than they did. The
   other parts are where they belong: crowd.c (what one attack pays), deeds.c (one name a bout), classes.c (powers that
   count for less as a second class), guide.c (the rules, to read in a fight). */

#include "rules.h"
#include "classes.h"
#include "houses.h"
#include "bksel.h"
#include "bmunit.h"
#include "bm.h"
#include "ctc.h"
#include "hardware.h"
#include "statscreen.h"
#include "uiselecttarget.h"
#include "uiutils.h"
#include "uimenu.h"

/* ---------------------------------------------------------------- B87 */

#define MOST_CRIT 75       /* nobody gets a better chance than this for free */
#define MOST_CRIT_EARLY 40 /* and ours not before their second class */

int Crit_Most(struct Unit * unit)
{
    return gRun.step != STEP_NONE && Is_OurPerson(unit) && unit->level < SECOND_LEVEL ? MOST_CRIT_EARLY : MOST_CRIT;
}

/* ---------------------------------------------------------------- the forecast */

#define TIMES_LOWER 6

/* The "x2" for someone who strikes twice. The original swings it from side to side, and over the damage. Beside the
   left box there is room for it. The right one ends with the screen, so there it stands between damage and chance. */
void Forecast_PutTimes(struct BattleForecastProc * proc)
{
    int x = proc->x * 8, y = proc->y * 8 + 40;

    if (proc->hitCountA > 1)
        PutSprite(4, x + (x == 0 ? 71 : 67), y + (x == 0 ? 0 : TIMES_LOWER), gObject_16x16, proc->hitCountA + 0x22E6);
    if (proc->hitCountB > 1)
        PutSprite(4, x + 23, y, gObject_16x16, proc->hitCountB + 0x22E6);
}

/* ---------------------------------------------------------------- picking someone */

extern struct ProcCmd CONST_DATA gProcScr_TargetSelection[];
void SubtitleMapSelect_End(ProcPtr proc);

/* Who goes again, who braces: with only words at the bottom of the screen, the cursor around someone was hard to see.
   So the menu's hand points at them too. */
void Picking_PutHand(void)
{
    static CONST_DATA u16 hand[] = { 1, OAM0_SHAPE_16x16, OAM1_SIZE_16x16, 0 };
    struct SelectTargetProc * proc = Proc_Find(gProcScr_TargetSelection);
    int x, y;

    if (proc == NULL || proc->currentTarget == NULL || proc->selectRoutines->onEnd != (void *) SubtitleMapSelect_End)
        return;

    x = proc->currentTarget->x * 16 - gBmSt.camera.x - 14 + GetGameClock() / 8 % 3;
    y = proc->currentTarget->y * 16 - gBmSt.camera.y;
    CallARM_PushToSecondaryOAM(OAM1_X(0x200 + x), OAM0_Y(0x100 + y), hand, OAM2_CHR(0) | OAM2_LAYER(2));
}

/* ---------------------------------------------------------------- the stat screen */

void Old_DisplayPage0(void);

/* What no rule of ours asks for is not shown: luck, build, aid, who is carried, affinity. */
void Stats_LeaveOut(void)
{
    static CONST_DATA u8 rows[][2] = { { 1, 7 }, { 9, 3 }, { 9, 5 }, { 9, 7 }, { 9, 9 } }; /* left and top, in tiles */
    int i, x, y;

    Old_DisplayPage0();

    for (i = 0; i < ARRAY_COUNT(rows); i++)
        for (y = rows[i][1]; y < rows[i][1] + 2; y++)
            for (x = rows[i][0]; x < rows[i][0] + 8; x++)
                gUiTmScratchA[TILEMAP_INDEX(x, y)] = gUiTmScratchC[TILEMAP_INDEX(x, y)] = 0;

    Stats_PutOurs(gStatScreen.unit);
}
