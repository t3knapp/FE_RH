/* The Credits screen. credits.h tells what is on it. */

#include "credits.h"
#include "bm.h"
#include "bmlib.h"
#include "bmshop.h"
#include "ctc.h"
#include "fontgrp.h"
#include "hardware.h"
#include "prepscreen.h"
#include "soundwrapper.h"
#include "sysutil.h"
#include "uiutils.h"
#include "constants/songs.h"

#define FADE 16
#define SHOWN 8 /* lines at once */

/* In tiles of 8 dots */
#define WIDE 30
#define TITLE_WIDE 16
#define LIST_TOP 2
#define LIST_HIGH 18
#define WHAT_LEFT 2
#define WHAT_WIDE 11
#define WHO_LEFT 13
#define WHO_WIDE 15

#define ARROW_TILE 0x240
#define ARROW_COLORS 3

struct CreditsSeen
{
    u8 ready; /* waits for a button */
    const struct CreditLine * lines[SHOWN]; /* for tests to read */
};

SCRATCH_DATA struct CreditsSeen gCreditsSeen = { 0 };

/* Our own memory is full, so these are the texts of the original's screens before a battle, which never show here.
   A line of the list keeps its texts while it is on the screen, so a move draws only the line that is new */
#define TITLE_TEXT (&gPrepItemTexts[0])
#define LINE_TEXTS(line) (&gPrepItemTexts[1 + (line) % SHOWN * 2]) /* what, and who */

struct CreditsProc
{
    PROC_HEADER;
    /* 2C */ int top;
};

static void Write(struct Text * text, int color, const char * words)
{
    ClearText(text);
    Text_SetColor(text, color);
    if (words != NULL)
        Text_DrawString(text, words);
}

static void DrawLine(int line)
{
    const struct CreditLine * credit = &gCreditLines[line];
    struct Text * texts = LINE_TEXTS(line);

    Write(&texts[0], credit->who != NULL ? TEXT_COLOR_SYSTEM_WHITE : TEXT_COLOR_SYSTEM_GOLD, credit->what);
    Write(&texts[1], TEXT_COLOR_SYSTEM_BLUE, credit->who);
}

static void PutLines(int top)
{
    int i;

    for (i = 0; i < SHOWN && top + i < gCreditLineCount; i++)
    {
        struct Text * texts = LINE_TEXTS(top + i);
        int y = LIST_TOP + 1 + i * 2;

        PutText(&texts[0], TILEMAP_LOCATED(gBG0TilemapBuffer, WHAT_LEFT, y));
        PutText(&texts[1], TILEMAP_LOCATED(gBG0TilemapBuffer, WHO_LEFT, y));
        gCreditsSeen.lines[i] = &gCreditLines[top + i];
    }

    BG_EnableSyncByMask(BG0_SYNC_BIT);
}

static void Credits_Begins(struct CreditsProc * proc)
{
    int i;

    proc->top = 0;

    SetupBackgrounds(0);
    SetWinEnable(0, 0, 0);
    SetBlendConfig(0, 0, 0, 0);
    LoadUiFrameGraphics();
    UnpackUiVArrowGfx(ARROW_TILE, ARROW_COLORS);
    StartMuralBackground(proc, 0, -1);

    BG_Fill(gBG0TilemapBuffer, 0);
    BG_Fill(gBG1TilemapBuffer, 0);
    DrawUiFrame2(0, LIST_TOP, WIDE, LIST_HIGH, 0);

    ResetText();
    InitText(TITLE_TEXT, TITLE_WIDE);
    Write(TITLE_TEXT, TEXT_COLOR_SYSTEM_WHITE, GetStringFromIndex(MSG_MENU_CREDITS));
    PutText(TITLE_TEXT, TILEMAP_LOCATED(gBG0TilemapBuffer, 1, 0));

    for (i = 0; i < SHOWN; i++)
    {
        InitText(LINE_TEXTS(i), WHAT_WIDE);
        InitText(LINE_TEXTS(i) + 1, WHO_WIDE);
        if (i < gCreditLineCount)
            DrawLine(i);
    }

    PutLines(0);
    BG_EnableSyncByMask(BG0_SYNC_BIT | BG1_SYNC_BIT);
    NewFadeIn(FADE, proc);
}

static bool Credits_IsFadingIn(struct CreditsProc * proc)
{
    return FadeInExists();
}

static void Credits_Waits(struct CreditsProc * proc)
{
    gCreditsSeen.ready = TRUE;

    if (proc->top > 0)
        DisplayUiVArrow(WIDE * 4 - 8, LIST_TOP * 8 - 2, OAM2_PAL(ARROW_COLORS) + ARROW_TILE, TRUE);
    if (proc->top + SHOWN < gCreditLineCount)
        DisplayUiVArrow(WIDE * 4 - 8, (LIST_TOP + LIST_HIGH) * 8 - 8, OAM2_PAL(ARROW_COLORS) + ARROW_TILE, FALSE);

    if ((gKeyStatusPtr->repeatedKeys & DPAD_UP) && proc->top > 0)
    {
        proc->top--;
        DrawLine(proc->top);
        PutLines(proc->top);
    }
    else if ((gKeyStatusPtr->repeatedKeys & DPAD_DOWN) && proc->top + SHOWN < gCreditLineCount)
    {
        proc->top++;
        DrawLine(proc->top + SHOWN - 1);
        PutLines(proc->top);
    }

    if (gKeyStatusPtr->newKeys & B_BUTTON)
    {
        gCreditsSeen.ready = FALSE;
        PlaySoundEffect(SONG_SE_SYS_WINDOW_CANSEL1);
        NewFadeOut(FADE, proc);
        Proc_Break(proc);
    }
}

static bool Credits_IsFadingOut(struct CreditsProc * proc)
{
    return FadeOutExists();
}

static void Credits_Ends(struct CreditsProc * proc)
{
    EndMuralBackground();
    BG_Fill(gBG0TilemapBuffer, 0);
    BG_Fill(gBG1TilemapBuffer, 0);
    BG_Fill(gBG3TilemapBuffer, 0);
    BG_EnableSyncByMask(BG0_SYNC_BIT | BG1_SYNC_BIT | BG3_SYNC_BIT);
}

static CONST_DATA struct ProcCmd sProc_Credits[] = {
    PROC_YIELD,
    PROC_CALL(Credits_Begins),
    PROC_WHILE(Credits_IsFadingIn),
    PROC_REPEAT(Credits_Waits),
    PROC_WHILE(Credits_IsFadingOut),
    PROC_CALL(Credits_Ends),
    PROC_END
};

void Credits_Read(ProcPtr parent)
{
    gCreditsSeen.ready = FALSE;
    Proc_StartBlocking(sProc_Credits, parent);
}
