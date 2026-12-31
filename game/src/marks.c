/* Small marks over the sand: where something lands, what a charge, the light and Memory Lane do next, and the
   hand at whoever is being picked. */

#include "loot.h"
#include "bosses.h"
#include "classes.h"
#include "moving.h"
#include "powers.h"
#include "bm.h"
#include "bmmap.h"
#include "ctc.h"
#include "hardware.h"
#include "menu_def.h"
#include "uiselecttarget.h"

/* One corner, eight rows of eight dots with the leftmost lowest. The others are its mirror. */
static CONST_DATA u32 sCorner[8] = {
    0x0FFFFFFF, 0x0FCCCCCF, 0x0FFFFECF, 0x00000FCF, 0x00000FCF, 0x00000FFF, 0x00000000, 0x00000000,
};

void Mark_Put(int x, int y)
{
    int i;

    x = x * 16 - gBmSt.camera.x;
    y = y * 16 - gBmSt.camera.y;

    if (x < -16 || x > DISPLAY_WIDTH || y < -16 || y > DISPLAY_HEIGHT)
        return;

    for (i = 0; i < 4; i++)
        CallARM_PushToSecondaryOAM(OAM1_X(0x200 + x + i % 2 * 8) | (i % 2 ? OAM1_HFLIP : 0) | (i / 2 ? OAM1_VFLIP : 0),
            OAM0_Y(0x100 + y + i / 2 * 8), gObject_8x8, OAM2_CHR(MARK_TILE) | OAM2_LAYER(2));

    RegisterDataMove(sCorner, OBJ_CHR_ADDR(MARK_TILE), CHR_SIZE); /* each frame, because battles draw over it */
}

static void PutCorner(int x, int y, int flips)
{
    CallARM_PushToSecondaryOAM(OAM1_X(0x200 + x - gBmSt.camera.x) | flips, OAM0_Y(0x100 + y - gBmSt.camera.y), gObject_8x8,
        OAM2_CHR(MARK_TILE) | OAM2_LAYER(2));
}

void Frame_Put(int left, int top, int right, int bottom)
{
    int x1 = left * 16, y1 = top * 16, x2 = right * 16 + 8, y2 = bottom * 16 + 8;

    PutCorner(x1, y1, 0);
    PutCorner(x2, y1, OAM1_HFLIP);
    PutCorner(x1, y2, OAM1_VFLIP);
    PutCorner(x2, y2, OAM1_HFLIP | OAM1_VFLIP);
    RegisterDataMove(sCorner, OBJ_CHR_ADDR(MARK_TILE), CHR_SIZE);
}

extern struct ProcCmd CONST_DATA gProcScr_TargetSelection[];

/* The rivals behind the one that a legendary Great Knight points at */
static void MarkCharge(void)
{
    struct SelectTargetProc * proc = Proc_Find(gProcScr_TargetSelection);
    struct Unit * to;
    int i, dx, dy;

    if (proc == NULL || proc->currentTarget == NULL || proc->selectRoutines != &gSelectInfo_Attack
        || !Power_IsLegend(gActiveUnit, JOB_GREAT_KNIGHT))
        return;

    to = GetUnit(proc->currentTarget->uid);

    if (to == NULL)
        return;

    dx = to->xPos - gActiveUnit->xPos;
    dy = to->yPos - gActiveUnit->yPos;

    if (ABS(dx) + ABS(dy) != 1)
        return;

    for (i = 1; i <= CHARGE_TILES; i++)
    {
        int x = to->xPos + i * dx;
        int y = to->yPos + i * dy;

        if (x >= 0 && y >= 0 && x < gBmMapSize.x && y < gBmMapSize.y && gBmMapUnit[y][x] != 0
            && UNIT_FACTION(GetUnit(gBmMapUnit[y][x])) == FACTION_RED)
            Mark_Put(x, y);
    }
}

void Coming_PutMarks(void)
{
    int left, top, right, bottom;

    MarkCharge();

    if (gPlaySt.faction == FACTION_BLUE && (Light_Next(&left, &top, &right, &bottom) || Memory_Next(&left, &top, &right, &bottom)))
        Frame_Put(left, top, right, bottom);
}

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
