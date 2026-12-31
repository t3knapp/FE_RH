/* The title: the name of the game over the Colosseum at dusk. It waits for the player as long as it takes.

   The original's film before its title never begins, and neither does the parade of classes after it. */

#include "options.h"
#include "roar.h"
#include "scene.h"
#include "bmlib.h"
#include "ctc.h"
#include "fontgrp.h"
#include "gamecontrol.h"
#include "hardware.h"
#include "soundwrapper.h"
#include "sysutil.h"
#include "constants/songs.h"

#define SCENE_PACE 9
#define FADE 16

/* In tiles */
#define NAME_TILE 0x200
#define NAME_WIDE 30
#define NAME_HIGH 6
#define NAME_COLORS 3
#define PRESS_LEFT 10
#define PRESS_TOP 18
#define PRESS_WIDE 10

#define BLINK 64 /* frames, and it is away for the last few */
#define BLINK_SEEN 44

#define SPARK_TILE 0
#define SPARK_COLORS 0
#define SPARKS 24
#define SPARKS_TOP 20 /* they die out here, on the way up from the fires inside */
#define SPARKS_HIGH 60

SCRATCH_DATA static struct Text sPress = { 0 };

struct TitleProc
{
    PROC_HEADER;
    /* 2C */ int clock;
    /* 30 */ int music; /* TITLE_ */
};

enum
{
    TITLE_STARTS_MUSIC,
    TITLE_KEEPS_MUSIC, /* back from the menu, where it is lower */
};

/* ---------------------------------------------------------------- sparks */

/* One dot each, of two colors */
static CONST_DATA u32 sSparkTiles[2 * 8] = { [0] = 1, [8] = 2 };
static CONST_DATA u16 sSparkColors[16] = { 0, RGB(31, 25, 11), RGB(31, 18, 6) };

static void Sparks_Show(struct TitleProc * proc)
{
    int i, x, y, speed;

    proc->clock++;

    for (i = 0; i < SPARKS; i++)
    {
        speed = 3 + i * 5 % 4; /* sixteenths of a dot in a frame */
        y = SPARKS_TOP + SPARKS_HIGH - 1 - (i * 23 + proc->clock * speed / 16) % SPARKS_HIGH;
        x = 50 + i * 53 % 140 + (SIN(y * 8 + i * 40) * 3 >> 12);

        CallARM_PushToSecondaryOAM(x, y, gObject_8x8,
            OAM2_CHR(SPARK_TILE + (i % 3 == 0)) | OAM2_PAL(SPARK_COLORS) | OAM2_LAYER(2)); /* behind the name */
    }
}

static CONST_DATA struct ProcCmd sProc_Sparks[] = {
    PROC_REPEAT(Sparks_Show),
    PROC_END
};

/* ---------------------------------------------------------------- the title */

static void PutName(void)
{
    int x, y;

    CpuFastCopy(gPicture_NAME_OF_GAME, BG_CHR_ADDR(NAME_TILE), sizeof(gPicture_NAME_OF_GAME));
    ApplyPalette(gColors_name, NAME_COLORS);

    for (y = 0; y < NAME_HIGH; y++)
        for (x = 0; x < NAME_WIDE; x++)
            gBG1TilemapBuffer[y * 0x20 + x] = TILEREF(NAME_TILE + y * NAME_WIDE + x, NAME_COLORS);
}

/* The game draws a letter in three colors: its edge, itself, and its shadow. Whoever draws words next brings the usual ones */
static CONST_DATA u16 sPressColors[] = { RGB(20, 16, 12), RGB(31, 30, 24), RGB(3, 1, 5) };

static void PutPress(void)
{
    const char * words = GetStringFromIndex(MSG_TITLE_PRESS);
    int i;

    ResetText();
    InitText(&sPress, PRESS_WIDE);
    Text_SetCursor(&sPress, (PRESS_WIDE * 8 - GetStringTextLen(words)) / 2);
    Text_DrawString(&sPress, words);
    PutText(&sPress, TILEMAP_LOCATED(gBG0TilemapBuffer, PRESS_LEFT, PRESS_TOP));

    for (i = 0; i < ARRAY_COUNT(sPressColors); i++)
        PAL_BG_COLOR(0, 1 + i) = sPressColors[i];
}

static void Title_Begins(struct TitleProc * proc)
{
    struct TitleProc * sparks;

    /* Music that is off stays off here too. The game turned it on right before this. */
    Record_Load();
    Options_Bring();

    if (proc->music == TITLE_STARTS_MUSIC)
        StartBgmExt(SONG_MAIN_THEME, 0, 0);
    else
        StartBgmVolumeChange(0xC0, 0x100, 0x20, 0); /* the game lowered it for the menu */

    Scene_Open(&gScene_title, SCENE_PACE, proc);
    PutName();
    PutPress();

    CpuCopy16(sSparkTiles, OBJ_CHR_ADDR(SPARK_TILE), sizeof(sSparkTiles));
    ApplyPalette(sSparkColors, 0x10 + SPARK_COLORS);
    sparks = Proc_Start(sProc_Sparks, proc);
    sparks->clock = 0;

    proc->clock = 0;
    NewFadeIn(FADE, proc);
}

static bool Title_IsFadingIn(struct TitleProc * proc)
{
    return FadeInExists();
}

static void Title_Waits(struct TitleProc * proc)
{
    gLCDControlBuffer.dispcnt.bg0_on = proc->clock++ % BLINK < BLINK_SEEN;

    if (!(gKeyStatusPtr->newKeys & (A_BUTTON | START_BUTTON)))
        return;

    PlaySoundEffect(SONG_6D);
    SetNextGameActionId(GAME_ACTION_EVENT_RETURN);
    NewFadeOut(FADE, proc);
    Proc_Break(proc);
}

static bool Title_IsFadingOut(struct TitleProc * proc)
{
    return FadeOutExists();
}

static void Title_Ends(struct TitleProc * proc)
{
    Proc_EndEach(sProc_Sparks);
    Scene_Close();
}

static CONST_DATA struct ProcCmd sProc_Title[] = {
    PROC_YIELD,
    PROC_CALL(Title_Begins),
    PROC_WHILE(Title_IsFadingIn),
    PROC_REPEAT(Title_Waits),
    PROC_WHILE(Title_IsFadingOut),
    PROC_CALL(Title_Ends),
    PROC_END
};

void Title_Open(ProcPtr parent)
{
    struct TitleProc * proc = Proc_StartBlocking(sProc_Title, parent);

    proc->music = TITLE_STARTS_MUSIC;
}

void Title_OpenAgain(ProcPtr parent)
{
    struct TitleProc * proc = Proc_StartBlocking(sProc_Title, parent);

    proc->music = TITLE_KEEPS_MUSIC;
}

/* In place of the first step of the original's film: as if the player had pressed it away */
void Title_NoFilm(ProcPtr film)
{
    Sound_FadeOutBGM(1);
    SetNextGameActionId(GAME_ACTION_USR_SKIPPED);
    Proc_End(film);
}
