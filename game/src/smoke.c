/* Smoke: the nine tiles around where a Smoke Bomb went off, until our next turn. */

#include "consumables.h"
#include "bm.h"
#include "bmitem.h"
#include "bmmap.h"
#include "bmtarget.h"
#include "bmudisp.h"
#include "ctc.h"
#include "floor.h"
#include "functions.h"
#include "hardware.h"
#include "rules.h"
#include "uiselecttarget.h"

void TryAddUnitToSleepTargetList(struct Unit * unit);
void ForEachUnitInMagBy2Range(void (* func)(struct Unit * unit));

#define MOST_SMOKE 4 /* as many of ours as there are */

struct Smoke
{
    u8 x, y; /* one more than the tile in the middle. 0 for none */
} __attribute__((packed)); /* or each takes four bytes */

RUN_DATA static struct Smoke sSmoke[MOST_SMOKE] = { 0 };

/* A flat cloud of 16 by 8 dots, the leftmost lowest. The game's own colors: gray with a dark edge */
static CONST_DATA u32 sCloud[16] = {
    0xE0000000, 0xEEE00000, 0xEEEEE000, 0xEEEEEEE0, 0xEEEEEEEE, 0xDEEEEEEE, 0xDDDEEED0, 0x0DDDDD00,
    0x000000EE, 0x000EEEEE, 0x00EEEEEE, 0x0EEEEEEE, 0xEEEEEEEE, 0xDEEEEEED, 0x0DDEEDDD, 0x000DDD00,
};

void Smoke_Clears(void)
{
    CpuFill16(0, sSmoke, sizeof(sSmoke));
}

void Smoke_SideBegins(u8 * side)
{
    if (*side == FACTION_BLUE)
        Smoke_Clears();
}

void Smoke_At(int x, int y)
{
    int i;

    for (i = 0; i < MOST_SMOKE - 1 && sSmoke[i].x != 0; i++)
        ;

    sSmoke[i].x = x + 1;
    sSmoke[i].y = y + 1;
}

s8 Smoke_Covers(int x, int y)
{
    int i;

    for (i = 0; i < MOST_SMOKE; i++)
        if (sSmoke[i].x != 0 && ABS(sSmoke[i].x - 1 - x) <= 1 && ABS(sSmoke[i].y - 1 - y) <= 1)
            return TRUE;

    return FALSE;
}

s8 Smoke_Stops(int item, int fromX, int fromY, int toX, int toY)
{
    if (sSmoke[0].x == 0 || !(Smoke_Covers(fromX, fromY) || Smoke_Covers(toX, toY)))
        return FALSE;

    return item == 0 || (GetItemAttributes(item) & IA_MAGIC) || GetItemType(item) == ITYPE_BOW
        || RECT_DISTANCE(fromX, fromY, toX, toY) > 1;
}

/* Nobody answers with magic out of it either */
void Smoke_Answer(struct Answer * answer)
{
    struct Unit * unit = &answer->unit->unit;
    struct Unit * by = &answer->by->unit;

    if (answer->unit->weapon != 0 && Smoke_Stops(answer->unit->weapon, unit->xPos, unit->yPos, by->xPos, by->yPos))
        answer->no = TRUE;
}

#define MOST_TARGETS 50

/* Takes everyone off the list of targets whom smoke hides */
void Smoke_HidesTargets(struct Unit * unit, int item)
{
    struct SelectTarget kept[MOST_TARGETS];
    int i, count = 0, all = GetSelectTargetCount();

    if (sSmoke[0].x == 0)
        return;

    for (i = 0; i < all && count < MOST_TARGETS; i++)
        if (!Smoke_Stops(item, unit->xPos, unit->yPos, GetTarget(i)->x, GetTarget(i)->y))
            kept[count++] = *GetTarget(i);

    InitTargets(unit->xPos, unit->yPos);

    for (i = 0; i < count; i++)
        AddTarget(kept[i].x, kept[i].y, kept[i].uid, kept[i].extra);
}

/* The Sleep staff, the only one that is meant for rivals. Otherwise as in the original. */
void Smoke_ListForSleep(struct Unit * unit)
{
    gSubjectUnit = unit;
    BmMapFill(gBmMapRange, 0);
    ForEachUnitInMagBy2Range(TryAddUnitToSleepTargetList);
    Smoke_HidesTargets(unit, 0);
}

/* ---------------------------------------------------------------- how it looks */

static void PutCloud(int x, int y, int layer)
{
    if (x < -16 || x > DISPLAY_WIDTH || y < -8 || y > DISPLAY_HEIGHT)
        return;

    CallARM_PushToSecondaryOAM(OAM1_X(0x200 + x), OAM0_Y(0x100 + y), gObject_16x8, OAM2_CHR(SMOKE_TILE) | OAM2_LAYER(layer));
}

/* Two clouds on each tile, that drift against each other: one at the feet of whoever stands there and one behind them,
   so that everyone can still be told apart. Only the first, if there is much of it: a screen has only so many
   pictures. */
void Smoke_Show(void)
{
    int x, y, drift = GetGameClock() / 16 % 4;
    s8 isThin = sSmoke[1].x != 0;

    if (sSmoke[0].x == 0)
        return;

    drift = drift == 3 ? 1 : drift;

    for (y = 0; y < gBmMapSize.y; y++)
        for (x = 0; x < gBmMapSize.x; x++)
        {
            if (!Smoke_Covers(x, y) || !Floor_IsOpen(x, y))
                continue;

            PutCloud(x * 16 - gBmSt.camera.x + drift - 1, y * 16 - gBmSt.camera.y + 10, 2);

            if (!isThin)
                PutCloud(x * 16 - gBmSt.camera.x - drift + 5, y * 16 - gBmSt.camera.y + 1, 3);
        }

    RegisterDataMove(sCloud, OBJ_CHR_ADDR(SMOKE_TILE), sizeof(sCloud)); /* each frame, because battles draw over it */
}
