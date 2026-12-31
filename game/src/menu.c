/* The opening menu: bronze plates in the passage under the stands, and a coin beside the one that A picks. */

#include "menu.h"
#include "credits.h"
#include "gambler.h"
#include "hall.h"
#include "options.h"
#include "scene.h"
#include "unlocks.h"
#include "bm.h"
#include "bmio.h"
#include "bmlib.h"
#include "ctc.h"
#include "fontgrp.h"
#include "gamecontrol.h"
#include "hardware.h"
#include "helpbox.h"
#include "soundwrapper.h"
#include "sysutil.h"
#include "uiconfig.h"
#include "constants/songs.h"

#define LGAMECTRL_TITLE_AGAIN 25 /* the title, without starting its music over */

#define SCENE_PACE 12
#define FADE 16
#define ROWS 6

/* In dots */
#define ROW_LEFT 14
#define ROW_PICKED 18 /* the picked one stands out */
#define ROW_TOP 31
#define ROW_HIGH 20
#define WORD_LEFT 9
#define WORD_TOP 1
#define COIN_LEFT 7
#define COIN_TOP 4
#define COIN_PACE 8

/* Tiles for figures. Each word has two rows of 32, plates and coins are behind them */
#define WORD_TILE 0
#define WORD_TILES 64
#define PLATE_TILE (WORD_TILE + ROWS * WORD_TILES)
#define PLATE_WIDE 12
#define PLATE_HIGH 4
#define LIT_TILE (PLATE_TILE + PLATE_WIDE)
#define COIN_TILE (LIT_TILE + PLATE_WIDE)

/* Colors for figures */
#define PLATE_COLORS 0
#define WORD_COLORS 1
#define PICKED_COLORS 2

/* The box for a question, in tiles of the backgrounds */
#define BOX_TILE 0x200
#define BOX_TOP 16
#define BOX_WIDE 30
#define BOX_HIGH 4
#define BOX_COLORS 3
#define ASK_LEFT 2
#define ASK_WIDE 26

struct MenuSeen
{
    u8 at, count;
    u8 asks;  /* the rows of a new run are on, not the menu */
    u8 ready; /* waits for a button */
    u16 rows[ROWS]; /* MSG_ */
};

SCRATCH_DATA struct MenuSeen gMenuSeen = { 0 };
SCRATCH_DATA static struct Font sFont = { 0 };
SCRATCH_DATA static struct Text sWords[ROWS] = { 0 }, sQuestion = { 0 };

struct MenuProc
{
    PROC_HEADER;
    /* 2C */ int row; /* MSG_ of what was picked last, or 0 on the way back to the title */
};

struct LookProc
{
    PROC_HEADER;
    /* 2C */ int clock;
};

/* ---------------------------------------------------------------- how it looks */

static CONST_DATA u16 sPlateSprite[] = {
    2,
    OAM0_SHAPE_64x32, OAM1_SIZE_64x32, OAM2_CHR(0),
    OAM0_SHAPE_32x32, OAM1_SIZE_32x32 + OAM1_X(64), OAM2_CHR(8),
};

static CONST_DATA u16 sWordSprite[] = {
    2,
    OAM0_SHAPE_32x16, OAM1_SIZE_32x16, OAM2_CHR(0),
    OAM0_SHAPE_32x16, OAM1_SIZE_32x16 + OAM1_X(32), OAM2_CHR(4),
};

/* The game draws a letter in three colors: its edge, itself, and its shadow */
static CONST_DATA u16 sWordColors[16] = { 0, RGB(22, 18, 17), RGB(30, 27, 24), RGB(4, 2, 6) };
static CONST_DATA u16 sPickedColors[16] = { 0, RGB(8, 4, 4), RGB(5, 2, 4), RGB(31, 26, 12) };

static CONST_DATA u8 sCoinTurns[] = { 0, 1, 2, 1 };

static void Look_Shows(struct LookProc * proc)
{
    int i, x, y;

    proc->clock++;

    for (i = 0; i < gMenuSeen.count; i++)
    {
        bool picked = i == gMenuSeen.at;

        x = picked ? ROW_PICKED : ROW_LEFT;
        y = ROW_TOP + i * ROW_HIGH;

        if (picked)
            CallARM_PushToSecondaryOAM(COIN_LEFT, y + COIN_TOP, gObject_8x8,
                OAM2_CHR(COIN_TILE + sCoinTurns[proc->clock / COIN_PACE % 4]) | OAM2_PAL(PLATE_COLORS));

        CallARM_PushToSecondaryOAM(x + WORD_LEFT, y + WORD_TOP, sWordSprite,
            OAM2_CHR(WORD_TILE + i * WORD_TILES) | OAM2_PAL(picked ? PICKED_COLORS : WORD_COLORS));
        CallARM_PushToSecondaryOAM(x, y, sPlateSprite,
            OAM2_CHR(picked ? LIT_TILE : PLATE_TILE) | OAM2_PAL(PLATE_COLORS));
    }
}

static CONST_DATA struct ProcCmd sProc_Look[] = {
    PROC_REPEAT(Look_Shows),
    PROC_END
};

static void PutRows(void)
{
    int i;

    SetTextFont(&sFont);

    for (i = 0; i < gMenuSeen.count; i++)
    {
        SpriteText_Clear(&sWords[i]);
        Text_DrawString(&sWords[i], GetStringFromIndex(gMenuSeen.rows[i]));
    }

    SetTextFont(NULL);
}

/* A line in the box at the bottom. 0: no box */
static void PutBox(int message)
{
    int i, x, y;

    BG_EnableSyncByMask(BG0_SYNC_BIT | BG1_SYNC_BIT);
    if (message == 0)
    {
        BG_Fill(gBG0TilemapBuffer, 0);
        BG_Fill(gBG1TilemapBuffer, 0);
        return;
    }

    for (y = 0; y < BOX_HIGH; y++)
        for (x = 0; x < BOX_WIDE; x++)
            gBG1TilemapBuffer[(BOX_TOP + y) * 0x20 + x] = TILEREF(BOX_TILE + y * BOX_WIDE + x, BOX_COLORS);

    ClearText(&sQuestion);
    Text_DrawString(&sQuestion, GetStringFromIndex(message));
    PutText(&sQuestion, TILEMAP_LOCATED(gBG0TilemapBuffer, ASK_LEFT, BOX_TOP + 1));

    for (i = 1; i <= 3; i++)
        PAL_BG_COLOR(0, i) = sWordColors[i];
    EnablePaletteSync();
}

/* ---------------------------------------------------------------- what is on it */

static void AddRow(int message)
{
    gMenuSeen.rows[gMenuSeen.count++] = message;
}

/* The rows of the menu, with the coin on this one if it is there */
static void ListRows(int row)
{
    int i;

    gMenuSeen.count = 0;
    gMenuSeen.asks = FALSE;

    if (Start_HasRun())
        AddRow(MSG_MENU_CONTINUE);
    AddRow(MSG_MENU_NEW_RUN);
    AddRow(MSG_MENU_CHAMPIONS);
    AddRow(MSG_MENU_UNLOCKS);
    AddRow(MSG_MENU_OPTIONS);
    AddRow(MSG_MENU_CREDITS);

    gMenuSeen.at = 0;
    for (i = 0; i < gMenuSeen.count; i++)
        if (gMenuSeen.rows[i] == row)
            gMenuSeen.at = i;
}

/* What the box says about the row that the coin is on */
static void Explain(void)
{
    if (gMenuSeen.rows[gMenuSeen.at] == MSG_MENU_RESET)
        PutBox(MSG_MENU_RESET_HELP);
    else
        PutBox(Start_HasRun() ? MSG_MENU_ENDS_RUN : 0);
}

/* The rows of a new run */
static void Ask(void)
{
    gMenuSeen.count = 0;
    gMenuSeen.asks = TRUE;
    AddRow(Start_HasRun() ? MSG_MENU_YES : MSG_MENU_BEGIN);
    if (Gambler_HasTaught())
        AddRow(MSG_MENU_RESET);
    AddRow(Start_HasRun() ? MSG_MENU_NO : MSG_MENU_BACK);
    gMenuSeen.at = Start_HasRun() ? gMenuSeen.count - 1 : 0;

    PutRows();
    Explain();
}

static void DontAsk(void)
{
    ListRows(MSG_MENU_NEW_RUN);
    PutRows();
    PutBox(0);
}

/* ---------------------------------------------------------------- the menu */

enum
{
    SHOW,
    LEAVE,
};

static void Menu_Shows(struct MenuProc * proc)
{
    struct LookProc * look;
    int i;

    gMenuSeen.ready = FALSE;
    Scene_Open(&gScene_menu, SCENE_PACE, proc);

    ResetText();
    InitText(&sQuestion, ASK_WIDE);
    CpuFastCopy(gPicture_MENU_BOX, BG_CHR_ADDR(BOX_TILE), sizeof(gPicture_MENU_BOX));
    ApplyPalette(gColors_plates, BOX_COLORS);

    InitSpriteTextFont(&sFont, OBJ_CHR_ADDR(WORD_TILE), WORD_COLORS);
    SetTextFontGlyphs(0);
    for (i = 0; i < ROWS; i++)
        InitSpriteText(&sWords[i]);

    Scene_PutFigure(gPicture_MENU_PLATE, PLATE_TILE, PLATE_WIDE, PLATE_HIGH);
    Scene_PutFigure(gPicture_MENU_PLATE_LIT, LIT_TILE, PLATE_WIDE, PLATE_HIGH);
    Scene_PutFigure(gPicture_COIN_0, COIN_TILE, 1, 1);
    Scene_PutFigure(gPicture_COIN_1, COIN_TILE + 1, 1, 1);
    Scene_PutFigure(gPicture_COIN_2, COIN_TILE + 2, 1, 1);
    ApplyPalette(gColors_plates, 0x10 + PLATE_COLORS);
    ApplyPalette(sWordColors, 0x10 + WORD_COLORS);
    ApplyPalette(sPickedColors, 0x10 + PICKED_COLORS);

    BG_SetPosition(BG_0, 0, 1); /* or the longest letters of the question touch the edge of its box */
    ListRows(proc->row);
    PutRows();
    look = Proc_Start(sProc_Look, proc);
    look->clock = 0;

    NewFadeIn(FADE, proc);
}

static bool Menu_IsFadingIn(struct MenuProc * proc)
{
    return FadeInExists();
}

static void Move(int by)
{
    gMenuSeen.at = (gMenuSeen.at + by + gMenuSeen.count) % gMenuSeen.count;
    PlaySoundEffect(SONG_SE_SYS_CURSOR_UD1);
    if (gMenuSeen.asks)
        Explain();
}

static void Menu_Waits(struct MenuProc * proc)
{
    gMenuSeen.ready = TRUE;

    if (gKeyStatusPtr->repeatedKeys & DPAD_UP)
        Move(-1);
    else if (gKeyStatusPtr->repeatedKeys & DPAD_DOWN)
        Move(1);

    if (gKeyStatusPtr->newKeys & (A_BUTTON | START_BUTTON))
    {
        PlaySoundEffect(SONG_SE_SYS_WINDOW_SELECT1);
        proc->row = gMenuSeen.rows[gMenuSeen.at];
    }
    else if (gKeyStatusPtr->newKeys & B_BUTTON)
    {
        PlaySoundEffect(SONG_SE_SYS_WINDOW_CANSEL1);
        proc->row = gMenuSeen.asks ? MSG_MENU_NO : 0;
    }
    else
        return;

    if (proc->row == MSG_MENU_NO || proc->row == MSG_MENU_BACK)
        DontAsk();
    else if (proc->row == MSG_MENU_NEW_RUN && (Start_HasRun() || Gambler_HasTaught()))
        Ask();
    else if (proc->row == MSG_MENU_RESET)
    {
        Gambler_SetMode(GAMBLER_STARTS_OVER);
        PutBox(MSG_MENU_RESET_DONE);
    }
    else
    {
        gMenuSeen.ready = FALSE;
        NewFadeOut(FADE, proc);
        Proc_Break(proc);
    }
}

static bool Menu_IsFadingOut(struct MenuProc * proc)
{
    return FadeOutExists();
}

static void Menu_Hides(struct MenuProc * proc)
{
    Proc_EndEach(sProc_Look);
    Scene_Close();
}

/* ---------------------------------------------------------------- options */

/* The original's screen, without what it needs a map or a team for: its list of fighters who show their battles, and the
   map's own song when the music is turned on */
static void Options_Wait(struct ConfigProc * proc)
{
    bool wasOff = gPlaySt.config.disableBgm;

    gKeyStatusPtr->newKeys &= ~A_BUTTON;
    Config_Loop_KeyHandler(proc);

    if (wasOff && !gPlaySt.config.disableBgm)
        StartBgm(SONG_MAIN_THEME, NULL);
}

static CONST_DATA struct ProcCmd sProc_MenuOptions[] = {
    PROC_CALL(LockGame),
    PROC_YIELD,
    PROC_CALL(Config_Init),
    PROC_CALL_ARG(NewFadeIn, FADE),
    PROC_WHILE(FadeInExists),
    PROC_REPEAT(Options_Wait),
    PROC_CALL_ARG(NewFadeOut, FADE),
    PROC_WHILE(FadeOutExists),
    PROC_CALL(EndHelpBox),
    PROC_CALL_2(Config_HandleExit),
    PROC_CALL(UnlockGame),
    PROC_END
};

/* ---------------------------------------------------------------- where it leads */

static void Menu_Leads(struct MenuProc * proc)
{
    ProcPtr gameControl = proc->proc_parent;

    switch (proc->row)
    {
    case MSG_MENU_CHAMPIONS:
        Hall_Read(proc);
        return;
    case MSG_MENU_UNLOCKS:
        Unlocks_Read(proc);
        return;
    case MSG_MENU_OPTIONS:
        Proc_StartBlocking(sProc_MenuOptions, proc);
        return;
    case MSG_MENU_CREDITS:
        Credits_Read(proc);
        return;
    case MSG_MENU_CONTINUE:
        Start_Continue(gameControl);
        break;
    case MSG_MENU_NEW_RUN:
    case MSG_MENU_BEGIN:
    case MSG_MENU_YES:
        Start_NewRun(gameControl);
        break;
    default:
        Proc_Goto(gameControl, LGAMECTRL_TITLE_AGAIN);
    }

    Proc_Goto(proc, LEAVE);
}

static CONST_DATA struct ProcCmd sProc_Opening[] = {
    PROC_YIELD,
PROC_LABEL(SHOW),
    PROC_CALL(Menu_Shows),
    PROC_WHILE(Menu_IsFadingIn),
    PROC_REPEAT(Menu_Waits),
    PROC_WHILE(Menu_IsFadingOut),
    PROC_CALL(Menu_Hides),
    PROC_CALL(Menu_Leads),
    PROC_YIELD, /* until the page it opened is closed */
    PROC_GOTO(SHOW),
PROC_LABEL(LEAVE),
    PROC_END
};

void Menu_Open(ProcPtr gameControl)
{
    struct MenuProc * proc = Proc_StartBlocking(sProc_Opening, gameControl);

    proc->row = 0;
}

bool Menu_IsOpen(void)
{
    return Proc_Find(sProc_Opening) != NULL;
}
