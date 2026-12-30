/* The roar on screen: a hand that points up when the fallen live and down when they die, and the number. Where the
   roar is what the team lives off, a heart takes the hand's place. It sits at the top middle, the one spot no window
   of the game's covers, and behind any window that opens. */

#include "crowd.h"
#include "crowdpleaser.h"
#include "bmio.h"
#include "ctc.h"
#include "bmlib.h"
#include "hardware.h"
#include "variables.h"

struct BMapMainProc * Old_StartBMapMain(struct GameCtrlProc * control);
void Old_RestartBattleMap(void);

#define LEFT 104
#define TOP 0

/* Where the original keeps drawings of weather, which no arena has. It asks for 4 tiles in 2 rows. */
#define TILE 0x18
#define WIDE 4
#define ROW (WIDE * CHR_SIZE)

#define HAND_TILE 6

/* Colors of the game's palette for small things on the map */
#define DARK 15
#define LIGHT 14
#define PALE 3
#define LIVES 7 /* blue */
#define DIES 12 /* red */

#define HEART_LEFT 3
#define HEART_TOP 4
#define HEART_LOW 3 /* so few left, and the heart is on red */

#define HOP_FRAMES 16

SCRATCH_DATA static u32 sTiles[2 * ROW / 4] = { 0 }; /* u32, or the copy to the screen reads it crooked */
SCRATCH_DATA static u8 sShown = 0; /* the roar in sTiles, plus one */
SCRATCH_DATA static u8 sHasHeart = 0; /* what is in sTiles. It stays while a lost run is already forgotten */
SCRATCH_DATA static u8 sHop = 0;

/* "ROAR", a row at a time, 15 dots wide */
static CONST_DATA u16 sWord[5] = { 0x6226, 0x5555, 0x6576, 0x5555, 0x5255 };

/* 10 dots wide */
static CONST_DATA u16 sHeart[9] = { 0x186, 0x3CF, 0x3FF, 0x3FF, 0x3FF, 0x1FE, 0x0FC, 0x078, 0x030 };

static CONST_DATA u16 sPlate[] = { 1, OAM0_SHAPE_32x16, OAM1_SIZE_32x16, 0 };
static CONST_DATA u16 sHandDown[] = { 1, OAM0_SHAPE_16x16, OAM1_SIZE_16x16, 0 };
static CONST_DATA u16 sHandUp[] = { 1, OAM0_SHAPE_16x16, OAM1_SIZE_16x16 | OAM1_VFLIP, 0 };

static void Dot(int x, int y, int color)
{
    u8 * at = (u8 *) sTiles + (y / 8) * ROW + (x / 8) * CHR_SIZE + (y % 8) * 4 + (x % 8) / 2;

    if (x & 1)
        *at = (*at & 0x0F) | color << 4;
    else
        *at = (*at & 0xF0) | color;
}

/* gGenericBuffer holds the game's own small digits. */
static void Digit(int left, int digit)
{
    int x, y;

    for (y = 0; y < 8; y++)
        for (x = 0; x < 8; x++)
        {
            int two = gGenericBuffer[digit * CHR_SIZE + y * 4 + x / 2];

            if ((x & 1 ? two >> 4 : two & 15) != 0)
                Dot(left + x, 8 + y, LIGHT);
        }
}

static void DrawPlate(int roar)
{
    int x, y;

    sHasHeart = Bar_IsOn();
    CpuFill16(DARK * 0x1111, sTiles, sizeof(sTiles));

    /* the hand looks much the same both ways, so the color behind it tells them apart at a glance */
    for (y = 1; y < 15; y++)
        for (x = 1; x < 15; x++)
            Dot(x, y, (sHasHeart ? roar > HEART_LOW : roar >= Crowd_LivesAt()) ? LIVES : DIES);

    if (sHasHeart)
        for (y = 0; y < 9; y++)
            for (x = 0; x < 10; x++)
                if (sHeart[y] >> (9 - x) & 1)
                    Dot(HEART_LEFT + x, HEART_TOP + y, LIGHT);

    for (y = 0; y < 5; y++)
        for (x = 0; x < 15; x++)
            if (sWord[y] >> (14 - x) & 1)
                Dot(16 + x, 2 + y, PALE);

    Decompress(gGfx_PlayerInterfaceNumbers, gGenericBuffer);

    if (roar >= 10)
    {
        Digit(16, roar / 10);
        Digit(23, roar % 10);
    }
    else
        Digit(20, roar);
}

/* A window of the game's lies over some of the plate. Half a plate would look like part of the window. */
static bool IsCovered(void)
{
    int x, y;

    for (y = TOP / 8; y < TOP / 8 + 2; y++)
        for (x = LEFT / 8; x < LEFT / 8 + WIDE; x++)
            if (gBG0TilemapBuffer[y * 0x20 + x] != 0 || gBG1TilemapBuffer[y * 0x20 + x] != 0)
                return TRUE;

    return FALSE;
}

static void Meter_Show(ProcPtr proc)
{
    int y = TOP;

    if (!gCrowd.watching || IsCovered())
        return;

    if (gCrowd.roar + 1 != sShown)
    {
        if (sShown != 0)
            sHop = HOP_FRAMES;
        DrawPlate(gCrowd.roar);
        sShown = gCrowd.roar + 1;
    }

    if (sHop != 0)
    {
        sHop--;
        y += (sHop & 4) >> 1;
    }

    /* Each frame, because battles draw over it */
    RegisterDataMove(sTiles, OBJ_CHR_ADDR(TILE), ROW);
    RegisterDataMove((u8 *) sTiles + ROW, OBJ_CHR_ADDR(TILE + 0x20), ROW);

    if (!sHasHeart)
        CallARM_PushToSecondaryOAM(LEFT, y, gCrowd.roar >= Crowd_LivesAt() ? sHandUp : sHandDown, OAM2_CHR(HAND_TILE) | OAM2_LAYER(2));
    CallARM_PushToSecondaryOAM(LEFT, y, sPlate, OAM2_CHR(TILE) | OAM2_LAYER(2));
}

static CONST_DATA struct ProcCmd sProc_Meter[] = {
    PROC_END_DUPLICATES,
    PROC_MARK(PROC_MARK_DISP), /* the game stops these while another screen is up */
    PROC_SLEEP(0),
    PROC_REPEAT(Meter_Show),
    PROC_END
};

static void Meter_Start(void)
{
    sShown = 0;
    sHop = 0;
    Proc_Start(sProc_Meter, PROC_TREE_4);
    Tell_map_starts(0);
}

/* A new fight, and one that goes on */
struct BMapMainProc * Meter_StartMap(struct GameCtrlProc * control)
{
    struct BMapMainProc * map = Old_StartBMapMain(control);

    Meter_Start();
    return map;
}

void Meter_RestartMap(void)
{
    Old_RestartBattleMap();
    Meter_Start();
}
