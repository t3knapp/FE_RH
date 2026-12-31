/* The roar on screen: a thumb that points up when the fallen live and down when they die, the number, and a bar of ten
   steps with a line where the thumb turns. Where the roar is what the team lives off, a heart takes the thumb's place.
   On the map it sits at the top middle, the one spot no window of the game's covers, and behind any window that opens.
   Beside it is the Favorite's own roar, in the fight against them, and then ours is narrower. The battle screen shows
   the same meter, crowd_battle.c. */

#include "crowd_look.h"
#include "bosses.h"
#include "crowdpleaser.h"
#include "bmio.h"
#include "ctc.h"
#include "bmlib.h"
#include "hardware.h"
#include "pictures.h"
#include "variables.h"

struct BMapMainProc * Old_StartBMapMain(struct GameCtrlProc * control);
void Old_RestartBattleMap(void);
void Old_ApplyUnitSpritePalettes(void);

#define LEFT 104
#define TOP 0
#define ABOVE_FIGHTERS 1 /* they are on layer 2, and one on the top row would cover the number */
#define IN_FRONT 0       /* as the cursor's frame is, which would cover it when it lies on the top row */

#define WIDE 6 /* tiles, in 2 rows */
#define ROW (WIDE * CHR_SIZE)
#define PANEL 2 /* tiles: the thumb's */

/* The Favorite's, half as wide, on tiles that nothing uses: a corner of the first four rows. From 0x300 on they are
   those of faces in menus */
#define THEIR_LEFT 136
#define THEIR_TILE 0x5E
#define THEIR_WIDE 2

/* Colors of the game's palette for small things on the map, for the Favorite's */
#define DARK 15
#define LIGHT 14
#define PALE 3
#define DIES 12 /* red */

/* And of pictures/crowd.txt, for ours */
#define GOLD 7
#define BRIGHT 8
#define WHITE 13
#define EMPTY 15

#define HEART_LOW 3 /* so few left, and the heart is on red */

#define HOP_FRAMES 16

SCRATCH_DATA static u32 sTiles[2 * ROW / 4] = { 0 }; /* u32, or the copy to the screen reads it crooked */
SCRATCH_DATA static u8 sShown = 0; /* the roar in sTiles, plus one */
SCRATCH_DATA static u8 sHop = 0;
SCRATCH_DATA static u32 sTheirTiles[2 * THEIR_WIDE * CHR_SIZE / 4] = { 0 };
SCRATCH_DATA static u8 sTheirShown = 0; /* the Favorite's, plus one */

/* "FOE", and "x2" once they go twice, 11 dots wide */
static CONST_DATA u16 sFoe[5] = { 0x727, 0x454, 0x656, 0x454, 0x427 };
static CONST_DATA u16 sTwice[5] = { 0x0E0, 0x510, 0x260, 0x280, 0x5F0 };

/* 0 to 9, seven rows of four dots each, the top row first */
static CONST_DATA u32 sNumbers[10] = {
    0x6999996, 0x2622227, 0x691248F, 0xE11611E, 0x1359F11, 0xF88E11E, 0x688E996, 0xF122444, 0x6996996, 0x6997116,
};

static CONST_DATA u16 sPlate[] = { 1, OAM0_SHAPE_32x16, OAM1_SIZE_32x16, 0 };
static CONST_DATA u16 sSquare[] = { 1, OAM0_SHAPE_16x16, OAM1_SIZE_16x16, 0 };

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

/* Two rows of a picture, so many tiles wide, to this place on the plate */
static void Copy(const u32 * picture, int left, int wide)
{
    CpuFastCopy(picture, sTiles + left * CHR_SIZE / 4, wide * CHR_SIZE);
    CpuFastCopy(picture + wide * CHR_SIZE / 4, sTiles + (WIDE + left) * CHR_SIZE / 4, wide * CHR_SIZE);
}

static void Number(int left, int digit)
{
    int i;

    for (i = 0; i < 28; i++)
        if (sNumbers[digit] >> (27 - i) & 1)
            Dot(sTiles, WIDE, left + i % 4, 2 + i / 4, WHITE);
}

#define IS_NARROW (gFavorite.unit != 0)

void Meter_Draw(int roar, int earned, bool narrow)
{
    int turns = Bar_IsOn() ? HEART_LOW + 1 : Crowd_LivesAt();
    int start = narrow ? 18 : 17; /* of the bar */
    int step = narrow ? 1 : 3;
    int number = narrow ? 21 : 39;
    int i, y, line;

    if (Bar_IsOn())
        Copy(roar >= turns ? gPicture_HEART : gPicture_HEART_LOW, 0, PANEL);
    else
        Copy(roar >= turns ? gPicture_LIVES : gPicture_DIES, 0, PANEL);

    if (narrow)
        Copy(gPicture_PLATE_SMALL, PANEL, 2);
    else
        Copy(gPicture_PLATE, PANEL, 4);

    if (roar >= 10)
    {
        number -= narrow ? 3 : 2;
        Number(number, roar / 10);
        number += 5;
    }
    Number(number, roar % 10);

    /* The line stands behind so many steps. Narrow, there is no gap for it, so what follows moves over by a dot. */
    line = turns > ROAR_MAX ? ROAR_MAX : Bar_IsOn() ? HEART_LOW : turns;

    if (narrow && line < ROAR_MAX)
        for (y = 11; y < 14; y++)
            Dot(sTiles, WIDE, start + ROAR_MAX, y, EMPTY);

    for (i = 0; i < roar; i++)
        for (y = 11; y < 14; y++)
        {
            int color = i >= roar - earned ? (y == 11 ? WHITE : BRIGHT) : (y == 11 ? BRIGHT : GOLD);
            int x = start + i * step + (narrow && i >= line);

            Dot(sTiles, WIDE, x, y, color);
            if (!narrow)
                Dot(sTiles, WIDE, x + 1, y, color);
        }

    if (line < ROAR_MAX)
        for (y = narrow ? 11 : 10; y < 15; y++)
            Dot(sTiles, WIDE, start + line * step - !narrow, y, WHITE);

    sShown = roar + 1;
}

void Meter_Put(int x, int y, int colors, int layer, bool narrow)
{
    int look = OAM2_CHR(TILE_METER) | OAM2_PAL(colors) | OAM2_LAYER(layer);

    CallARM_PushToSecondaryOAM(x, y, sPlate, look);
    if (!narrow)
        CallARM_PushToSecondaryOAM(x + 32, y, sSquare, look + 4);
}

/* Each frame, because battles and menus draw over it */
void Meter_Upload(void)
{
    RegisterDataMove(sTiles, OBJ_CHR_ADDR(TILE_METER), ROW);
    RegisterDataMove((u8 *) sTiles + ROW, OBJ_CHR_ADDR(TILE_METER + 0x20), ROW);
}

void Colors_Apply(void)
{
    Old_ApplyUnitSpritePalettes();
    ApplyPalette(gColors_crowd, 0x10 + COLORS_ON_MAP);
    Tell_map_colors(0);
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
    int x, y;

    for (y = TOP / 8; y < TOP / 8 + 2; y++)
        for (x = LEFT / 8; x < LEFT / 8 + WIDE; x++) /* the narrow one and the Favorite's are as wide */
            if (gBG0TilemapBuffer[y * 0x20 + x] != 0 || gBG1TilemapBuffer[y * 0x20 + x] != 0)
                return TRUE;

    return FALSE;
}

static void PutPlates(int y, int layer)
{
    Meter_Put(LEFT, y, COLORS_ON_MAP, layer, IS_NARROW);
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
        Meter_Draw(gCrowd.roar, 0, IS_NARROW);
    }

    if (sHop != 0)
    {
        sHop--;
        y += (sHop & 4) >> 1;
    }

    Meter_Upload();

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
    Proc_Start(sProc_Meter, PROC_TREE_3); /* before the fighters are put, or they shine through where a plate is empty */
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
