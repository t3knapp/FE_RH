/* The roar on screen: a hand that points up when the fallen live and down when they die, and the number. Where the
   roar is what the team lives off, a heart takes the hand's place. It sits at the top middle, the one spot no window
   of the game's covers, and behind any window that opens. Beside it is the Favorite's own roar, in the fight against
   them. */

#include "crowd.h"
#include "bosses.h"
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
#define ABOVE_FIGHTERS 1 /* they are on layer 2, and one on the top row would cover the number */
#define IN_FRONT 0       /* as the cursor's frame is, which would cover it when it lies on the top row */

/* Where the original keeps drawings of weather, which no arena has. It asks for 4 tiles in 2 rows. */
#define TILE 0x18
#define WIDE 4
#define ROW (WIDE * CHR_SIZE)

#define HAND_TILE 6

/* The Favorite's, half as wide, on tiles that nothing uses: a corner of the first four rows. From 0x300 on they are
   those of faces in menus */
#define THEIR_LEFT (LEFT + WIDE * 8)
#define THEIR_TILE 0x5E
#define THEIR_WIDE 2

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
SCRATCH_DATA static u32 sTheirTiles[2 * THEIR_WIDE * CHR_SIZE / 4] = { 0 };
SCRATCH_DATA static u8 sTheirShown = 0; /* the Favorite's, plus one */

/* "ROAR", a row at a time, 15 dots wide */
static CONST_DATA u16 sWord[5] = { 0x6226, 0x5555, 0x6576, 0x5555, 0x5255 };

/* "FOE", and "x2" once they go twice, 11 dots wide */
static CONST_DATA u16 sFoe[5] = { 0x727, 0x454, 0x656, 0x454, 0x427 };
static CONST_DATA u16 sTwice[5] = { 0x0E0, 0x510, 0x260, 0x280, 0x5F0 };
/* 10 dots wide */
static CONST_DATA u16 sHeart[9] = { 0x186, 0x3CF, 0x3FF, 0x3FF, 0x3FF, 0x1FE, 0x0FC, 0x078, 0x030 };

static CONST_DATA u16 sPlate[] = { 1, OAM0_SHAPE_32x16, OAM1_SIZE_32x16, 0 };
static CONST_DATA u16 sSquare[] = { 1, OAM0_SHAPE_16x16, OAM1_SIZE_16x16, 0 };
static CONST_DATA u16 sHandUp[] = { 1, OAM0_SHAPE_16x16, OAM1_SIZE_16x16 | OAM1_VFLIP, 0 };

static void Dot(u32 * tiles, int wide, int x, int y, int color)
{
    u8 * at = (u8 *) tiles + (y / 8) * wide * CHR_SIZE + (x / 8) * CHR_SIZE + (y % 8) * 4 + (x % 8) / 2;

    if (x & 1)
        *at = (*at & 0x0F) | color << 4;
    else
        *at = (*at & 0xF0) | color;
}

/* gGenericBuffer holds the game's own small digits. */
static void Digit(u32 * tiles, int wide, int left, int digit)
{
    int x, y;

    for (y = 0; y < 8; y++)
        for (x = 0; x < 8; x++)
        {
            int two = gGenericBuffer[digit * CHR_SIZE + y * 4 + x / 2];

            if ((x & 1 ? two >> 4 : two & 15) != 0)
                Dot(tiles, wide, left + x, 8 + y, LIGHT);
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
            Dot(sTiles, WIDE, x, y, (sHasHeart ? roar > HEART_LOW : roar >= Crowd_LivesAt()) ? LIVES : DIES);

    if (sHasHeart)
        for (y = 0; y < 9; y++)
            for (x = 0; x < 10; x++)
                if (sHeart[y] >> (9 - x) & 1)
                    Dot(sTiles, WIDE, HEART_LEFT + x, HEART_TOP + y, LIGHT);

    for (y = 0; y < 5; y++)
        for (x = 0; x < 15; x++)
            if (sWord[y] >> (14 - x) & 1)
                Dot(sTiles, WIDE, 16 + x, 2 + y, PALE);

    Decompress(gGfx_PlayerInterfaceNumbers, gGenericBuffer);

    if (roar >= 10)
    {
        Digit(sTiles, WIDE, 16, roar / 10);
        Digit(sTiles, WIDE, 23, roar % 10);
    }
    else
        Digit(sTiles, WIDE, 20, roar);
}

/* Red with x2 once it is enough for a second turn, so there is a whole turn to do something about it */
static void DrawTheirs(int roar)
{
    bool lit = roar >= FAVORITE_LIT;
    int x, y;

    CpuFill16(DARK * 0x1111, sTheirTiles, sizeof(sTheirTiles));

    for (y = 1; y < 15 && lit; y++)
        for (x = 1; x < 15; x++)
            Dot(sTheirTiles, THEIR_WIDE, x, y, DIES);

    for (y = 0; y < 5; y++)
        for (x = 0; x < 11; x++)
            if ((lit ? sTwice : sFoe)[y] >> (10 - x) & 1)
                Dot(sTheirTiles, THEIR_WIDE, 3 + x, 2 + y, lit ? LIGHT : PALE);

    Decompress(gGfx_PlayerInterfaceNumbers, gGenericBuffer);

    if (roar >= 10)
    {
        Digit(sTheirTiles, THEIR_WIDE, 1, roar / 10);
        Digit(sTheirTiles, THEIR_WIDE, 8, roar % 10);
    }
    else
        Digit(sTheirTiles, THEIR_WIDE, 5, roar);
}

static void PutTheirs(int layer)
{
    if (gFavorite.unit == 0)
        return;

    if (gFavorite.meter + 1 != sTheirShown)
    {
        DrawTheirs(gFavorite.meter);
        sTheirShown = gFavorite.meter + 1;
    }

    RegisterDataMove(sTheirTiles, OBJ_CHR_ADDR(THEIR_TILE), THEIR_WIDE * CHR_SIZE);
    RegisterDataMove((u8 *) sTheirTiles + THEIR_WIDE * CHR_SIZE, OBJ_CHR_ADDR(THEIR_TILE + 0x20), THEIR_WIDE * CHR_SIZE);
    CallARM_PushToSecondaryOAM(THEIR_LEFT, TOP, sSquare, OAM2_CHR(THEIR_TILE) | OAM2_LAYER(layer));
}

/* A window of the game's lies over some of the plate. Half a plate would look like part of the window. */
static bool IsCovered(void)
{
    int x, y, wide = gFavorite.unit != 0 ? WIDE + THEIR_WIDE : WIDE;

    for (y = TOP / 8; y < TOP / 8 + 2; y++)
        for (x = LEFT / 8; x < LEFT / 8 + wide; x++)
            if (gBG0TilemapBuffer[y * 0x20 + x] != 0 || gBG1TilemapBuffer[y * 0x20 + x] != 0)
                return TRUE;

    return FALSE;
}

static void PutPlates(int y, int layer)
{
    if (!sHasHeart)
        CallARM_PushToSecondaryOAM(LEFT, y, gCrowd.roar >= Crowd_LivesAt() ? sHandUp : sSquare, OAM2_CHR(HAND_TILE) | OAM2_LAYER(layer));
    CallARM_PushToSecondaryOAM(LEFT, y, sPlate, OAM2_CHR(TILE) | OAM2_LAYER(layer));
    PutTheirs(layer);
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

    if (gBmSt.playerCursor.y * 16 - gBmSt.camera.y <= 16)
        PutPlates(y, IN_FRONT);
    PutPlates(y, ABOVE_FIGHTERS);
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
    sTheirShown = 0;
    sHop = 0;
    Proc_Start(sProc_Meter, PROC_TREE_3); /* before the fighters are put, or they shine through where the hand is empty */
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
