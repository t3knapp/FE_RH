/* A full screen with a list to pick from. page.h tells how to make one. */

#include "page.h"
#include "classes.h"
#include "menu.h"
#include "run.h"
#include "bm.h"
#include "bmio.h"
#include "bmitem.h"
#include "bmlib.h"
#include "bmshop.h"
#include "ctc.h"
#include "face.h"
#include "fontgrp.h"
#include "hardware.h"
#include "icon.h"
#include "soundwrapper.h"
#include "prepscreen.h"
#include "sysutil.h"
#include "uiutils.h"
#include "constants/songs.h"

#define ROWS 5
#define ABOUT_LINES 2
#define SLOW_FRAMES 60
#define TALL_LINES 3
#define SIDE_LINES 5

/* Everything in tiles of 8 dots */
#define LIST_TOP 2
#define LIST_HIGH 12
#define LIST_WIDE 30
#define LIST_NARROW 20
#define ABOUT_TOP 14
#define ABOUT_HIGH 6
#define TALLER 2 /* a tall page: so much higher is the lower box */

#define ICON_WIDE 2
#define ROW_LEFT (2 + ICON_WIDE)
#define TITLE_WIDE 16
#define TITLE_WIDER 28 /* on a page with another side, over the place of the coins */
#define ABOUT_WIDE 27
#define SIDE_WIDE 9 /* the last one lies on the frame, for the end of the longest names */

#define FACE_TILE 0x270
#define FACE_COLORS 2
#define ARROW_TILE 0x240
#define ARROW_COLORS 3
#define TURN_TILE 0x24C /* behind the arrows up and down */
#define TURN_LEFT 85 /* in dots */
#define TURN_TOP 4

/* Each line is kept as letters too, for tests to read */
#define LINES (1 + ROWS + ABOUT_LINES + SIDE_LINES + 1)
#define LINE_TITLE 0
#define LINE_ROWS 1
#define LINE_ABOUT (LINE_ROWS + ROWS)
#define LINE_SIDE (LINE_ABOUT + ABOUT_LINES)
#define LINE_THIRD (LINE_SIDE + SIDE_LINES) /* the third about the row, of a tall page */
#define LETTERS 48
#define NEW_LINE 1 /* in the words of the game */

/* The game's text has no red. Lines with a relic in them use these colors: the usual ones, with red for green. */
#define RED_COLORS 8
#define GREEN_AT 13 /* three shades */

struct PageSeen
{
    u8 at, top, count;
    u8 ready; /* waits for a button */
    char lines[LINES][LETTERS];
};

SCRATCH_DATA struct PageSeen gPageSeen = { 0 };
SCRATCH_DATA static struct Text sTexts[LINES] = { 0 };
SCRATCH_DATA static u8 sLine = 0, sFirstLine = 0, sColor = 0, sStartAt = 0, sGoTo = 0;
SCRATCH_DATA static u16 sRedLines = 0;
SCRATCH_DATA static u8 sTaller = 0; /* TALLER on a tall page, or 0 */

#define ROWS_NOW (sTaller ? ROWS - 1 : ROWS)
#define SIDE_NOW (sTaller ? SIDE_LINES - 1 : SIDE_LINES)

struct PageProc
{
    /* 00 */ PROC_HEADER;
    /* 2C */ const struct Page * page;
    /* 30 */ int at, top;
    /* 38 */ int wait; /* frames until it takes a button */
    /* 3C */ int lessons; /* how many more the old gambler may give */
};

/* ---------------------------------------------------------------- saying things */

static u16 * LinePlace(int line)
{
    if (line == LINE_TITLE)
        return TILEMAP_LOCATED(gBG0TilemapBuffer, 1, 0);
    if (line < LINE_ABOUT)
        return TILEMAP_LOCATED(gBG0TilemapBuffer, ROW_LEFT, LIST_TOP + 1 + (line - LINE_ROWS) * 2);
    if (line < LINE_SIDE)
        return TILEMAP_LOCATED(gBG0TilemapBuffer, 2, ABOUT_TOP - sTaller + 1 + (line - LINE_ABOUT) * 2);
    if (line == LINE_THIRD)
        return TILEMAP_LOCATED(gBG0TilemapBuffer, 2, ABOUT_TOP - sTaller + 1 + ABOUT_LINES * 2);

    return TILEMAP_LOCATED(gBG0TilemapBuffer, LIST_NARROW + 1, LIST_TOP + 1 + (line - LINE_SIDE) * 2);
}

static void Record(const char * words)
{
    char * line = gPageSeen.lines[sLine];
    int i = 0;

    while (i < LETTERS - 1 && line[i] != 0)
        i++;
    while (i < LETTERS - 1 && *words != 0 && *words != 1)
        line[i++] = *words++;

    line[i] = 0;
}

static void StartLine(int line)
{
    sLine = line;
    sColor = TEXT_COLOR_SYSTEM_WHITE;
    Text_SetCursor(&sTexts[line], 0);
}

static void SayWords(const char * words)
{
    Text_SetColor(&sTexts[sLine], sColor);
    Text_DrawString(&sTexts[sLine], words);
    Record(words);
}

void SayLine(int line)
{
    StartLine(sFirstLine == LINE_ABOUT && line == ABOUT_LINES ? LINE_THIRD : sFirstLine + line);
}

void SayColor(int color)
{
    if (color == COLOR_RELIC)
        sRedLines |= 1 << sLine;

    sColor = color == COLOR_RELIC ? TEXT_COLOR_SYSTEM_GREEN : color;
}

void SayAt(int x)
{
    Text_SetCursor(&sTexts[sLine], x);
    Record(" ");
}

void Say(int message)
{
    SayWords(GetStringFromIndex(message));
}

static char * Digits(int number, char * end)
{
    *--end = 0;

    do
        *--end = '0' + number % 10;
    while ((number /= 10) != 0);

    return end;
}

void SaySecond(int message)
{
    const char * words = GetStringFromIndex(message);

    while (*words != 0 && *words != NEW_LINE)
        words++;

    if (*words != 0)
        SayWords(words + 1);
}

void SayNumber(int number)
{
    char digits[8];

    SayWords(Digits(number, digits + sizeof(digits)));
}

void SayItem(int item)
{
    if (sLine >= LINE_ROWS && sLine < LINE_ABOUT && Text_GetCursor(&sTexts[sLine]) == 0)
        DrawIcon(LinePlace(sLine) - ICON_WIDE, GetItemIconId(item), 0x4000);

    SayWords(GetItemName(item));
}

/* The list's last column. The box at the side makes it narrower. */
SCRATCH_DATA static u8 sListWide = 0;

void SayPrice(int coins)
{
    char digits[8];

    PutNumber(LinePlace(sLine) - ROW_LEFT + sListWide - 3,
        sColor == TEXT_COLOR_SYSTEM_GRAY ? TEXT_COLOR_SYSTEM_GRAY : TEXT_COLOR_SYSTEM_BLUE, coins);
    Record(" ");
    Record(Digits(coins, digits + sizeof(digits)));
}

void SayName(struct Unit * unit)
{
    SayWords(GetStringFromIndex(unit->pCharacterData->nameTextId));
}

void SayFace(struct Unit * unit)
{
    SayFaceOf(GetUnitMiniPortraitId(unit));
}

void SayFaceOf(int face)
{
    PutFaceChibi(face, LinePlace(LINE_SIDE) + 2, FACE_TILE, FACE_COLORS, FALSE);
    SayLine(2);
}

/* The upper right corner of the list, beside rows that are short enough */
#define CORNER_LEFT 25
#define CORNER_TOP (LIST_TOP + 1)
#define SMALL_SIZE 4

#define LARGE_X 176 /* its middle */
#define LARGE_Y (LIST_TOP * 8 + 8)

static void PutFaces(const struct Page * page, int row)
{
    int face = page->large != NULL ? page->large(row) : 0;

    if (page->face != NULL && page->face() != 0)
        PutFaceChibi(page->face(), TILEMAP_LOCATED(gBG0TilemapBuffer, CORNER_LEFT, CORNER_TOP), FACE_TILE, FACE_COLORS, FALSE);

    if (gFaces[0] != NULL && gFaces[0]->faceId != face)
        EndFaceById(0);
    if (gFaces[0] == NULL && face != 0)
        StartFace(0, face, LARGE_X, LARGE_Y, FACE_DISP_KIND(FACE_96x80) | FACE_DISP_HLAYER(FACE_HLAYER_0));
}

/* ---------------------------------------------------------------- the screen */

/* Lightest first */
static CONST_DATA u16 sReds[] = { RGB(31, 13, 11), RGB(25, 7, 7), RGB(14, 5, 6) };

static void MixRed(void)
{
    int i;

    for (i = 0; i < 16; i++)
        PAL_BG_COLOR(RED_COLORS, i) = PAL_BG_COLOR(0, i);
    for (i = 0; i < ARRAY_COUNT(sReds); i++)
        PAL_BG_COLOR(RED_COLORS, GREEN_AT + i) = sReds[i];

    EnablePaletteSync();
}

/* Text gets its colors from its tiles. The usual ones are only sure to be there once words are drawn */
static void PaintRed(void)
{
    int line, i;

    if (sRedLines != 0)
        MixRed();

    for (line = 0; line < LINES; line++)
        if (sRedLines & (1 << line))
            for (i = 0; i < sTexts[line].tile_width; i++)
            {
                LinePlace(line)[i] = (LinePlace(line)[i] & 0x0FFF) | OAM2_PAL(RED_COLORS);
                LinePlace(line)[0x20 + i] = (LinePlace(line)[0x20 + i] & 0x0FFF) | OAM2_PAL(RED_COLORS);
            }
}

static void SetUpScreen(void)
{
    SetupBackgrounds(0);
    SetWinEnable(0, 0, 0);
    SetBlendConfig(0, 0, 0, 0);

    gLCDControlBuffer.bg0cnt.priority = 0;
    gLCDControlBuffer.bg1cnt.priority = 1;
    gLCDControlBuffer.bg2cnt.priority = 2;
    gLCDControlBuffer.bg3cnt.priority = 3;

    ResetFaces();
    LoadUiFrameGraphics();
    LoadObjUIGfx();
    LoadIconPalettes(4);
    UnpackUiVArrowGfx(ARROW_TILE, ARROW_COLORS);
}

static void MakeTexts(const struct Page * page)
{
    int i;

    ResetText();
    ResetIconGraphics_();

    InitText(&sTexts[LINE_TITLE], page->turn != NULL ? TITLE_WIDER : TITLE_WIDE);
    for (i = 0; i < ROWS; i++)
        InitText(&sTexts[LINE_ROWS + i], sListWide - ROW_LEFT - 1);
    for (i = 0; i < ABOUT_LINES; i++)
        InitText(&sTexts[LINE_ABOUT + i], ABOUT_WIDE);
    for (i = 0; i < SIDE_LINES; i++)
        InitText(&sTexts[LINE_SIDE + i], SIDE_WIDE);
    InitText(&sTexts[LINE_THIRD], sTaller ? ABOUT_WIDE : 1);
}

static void DrawAll(struct PageProc * proc)
{
    const struct Page * page = proc->page;
    int i, coins;

    sListWide = page->side ? LIST_NARROW : LIST_WIDE;
    sTaller = page->tall ? TALLER : 0;
    gPageSeen.count = page->count();

    if (proc->at >= gPageSeen.count)
        proc->at = gPageSeen.count - 1;
    if (proc->top > proc->at)
        proc->top = proc->at;
    if (proc->top < proc->at - (ROWS_NOW - 1))
        proc->top = proc->at - (ROWS_NOW - 1);
    if (proc->top > 0 && proc->top > gPageSeen.count - ROWS_NOW)
        proc->top = gPageSeen.count > ROWS_NOW ? gPageSeen.count - ROWS_NOW : 0;

    CpuFill16(0, gPageSeen.lines, sizeof(gPageSeen.lines));
    sRedLines = 0;
    gPageSeen.at = proc->at;
    gPageSeen.top = proc->top;

    BG_Fill(gBG0TilemapBuffer, 0);
    BG_Fill(gBG1TilemapBuffer, 0);
    MakeTexts(page);

    DrawUiFrame2(0, LIST_TOP, sListWide, LIST_HIGH - sTaller, 0);
    if (page->side)
        DrawUiFrame2(LIST_NARROW, LIST_TOP, LIST_WIDE - LIST_NARROW, LIST_HIGH - sTaller, 0);
    DrawUiFrame2(0, ABOUT_TOP - sTaller, LIST_WIDE, ABOUT_HIGH + sTaller, 0);

    StartLine(LINE_TITLE);
    if (page->sayTitle != NULL)
        page->sayTitle();
    else
        Say(page->title);
    PutText(&sTexts[LINE_TITLE], LinePlace(LINE_TITLE));

    if (!Menu_IsOpen() && page->turn == NULL)
    {
        coins = gRun.coins;
        PutNumber(TILEMAP_LOCATED(gBG0TilemapBuffer, 27, 0), TEXT_COLOR_SYSTEM_BLUE, coins);
        PutSpecialChar(TILEMAP_LOCATED(gBG0TilemapBuffer, 28, 0), TEXT_COLOR_SYSTEM_GOLD, TEXT_SPECIAL_G);
    }

    for (i = 0; i < ROWS_NOW && proc->top + i < gPageSeen.count; i++)
    {
        StartLine(LINE_ROWS + i);
        PutText(&sTexts[LINE_ROWS + i], LinePlace(LINE_ROWS + i)); /* first, for prices go on top */
        page->row(proc->top + i);
    }

    sFirstLine = LINE_ABOUT;
    SayLine(0);
    page->about(proc->at);
    for (i = 0; i < ABOUT_LINES; i++)
        PutText(&sTexts[LINE_ABOUT + i], LinePlace(LINE_ABOUT + i));
    if (sTaller)
        PutText(&sTexts[LINE_THIRD], LinePlace(LINE_THIRD));

    if (page->side)
    {
        for (i = 0; i < SIDE_NOW; i++)
            PutText(&sTexts[LINE_SIDE + i], LinePlace(LINE_SIDE + i));
        sFirstLine = LINE_SIDE;
        SayLine(0);
        page->beside(proc->at);
    }

    PutFaces(page, proc->at);
    PaintRed();
    BG_EnableSyncByMask(BG0_SYNC_BIT | BG1_SYNC_BIT);
}

/* ---------------------------------------------------------------- opening, moving, closing */

static CONST_DATA struct ProcCmd sProc_Page[];

/* Opened by another page, which has made the screen already */
static bool IsOnPage(struct PageProc * proc)
{
    struct Proc * parent = proc->proc_parent;

    return !PROC_IS_ROOT(parent) && parent->proc_script == sProc_Page;
}

static void Page_Begins(struct PageProc * proc)
{
    proc->at = sStartAt;
    proc->top = 0;
    proc->wait = proc->page->slow ? SLOW_FRAMES : 0;
    proc->lessons = proc->page->lessons != AT_NOTHING ? LESSONS_A_PAGE : 0;
    sStartAt = 0;

    if (IsOnPage(proc))
        return;

    SetUpScreen();
    StartMuralBackground(proc, 0, -1);
    DrawAll(proc);
    NewFadeIn(16, proc);
}

enum
{
    AGAIN,
    CLOSING,
};

static void Page_Draws(struct PageProc * proc)
{
    if (proc->page->isOver != NULL && proc->page->isOver())
        Proc_Goto(proc, CLOSING);
    else
        DrawAll(proc);
}

static bool Page_IsFading(struct PageProc * proc)
{
    return FadeInExists();
}

static void Move(struct PageProc * proc, int by)
{
    int at = proc->at + by;

    /* From end to end only with a fresh press, so that holding the button stops there */
    if (at < 0 || at >= gPageSeen.count)
    {
        if (!(gKeyStatusPtr->newKeys & (DPAD_UP | DPAD_DOWN)))
            return;
        at = at < 0 ? gPageSeen.count - 1 : 0;
    }

    if (at == proc->at)
        return;

    proc->at = at;
    PlaySoundEffect(SONG_SE_SYS_CURSOR_UD1);
    DrawAll(proc);
}

/* It points right. Eight rows of eight dots with the leftmost lowest */
static CONST_DATA u32 sTurnArrow[8] = {
    0x00000FF0, 0x000FF5F0, 0x0FF555F0, 0xF55555F0, 0xF66666F0, 0x0FF666F0, 0x000FF6F0, 0x00000FF0,
};

/* Between the names of both sides, one to the left and one to the right */
static void PutTurnArrows(void)
{
    int i;

    for (i = 0; i < 2; i++)
        CallARM_PushToSecondaryOAM(OAM1_X(TURN_LEFT + i * 9) | (i == 0 ? OAM1_HFLIP : 0), TURN_TOP, gObject_8x8,
            OAM2_CHR(TURN_TILE) | OAM2_PAL(ARROW_COLORS));

    RegisterDataMove(sTurnArrow, OBJ_CHR_ADDR(TURN_TILE), CHR_SIZE);
}

/* To the other side, from its top */
static void Turn(struct PageProc * proc)
{
    proc->page = proc->page->turn;
    proc->at = 0;
    proc->top = 0;
    PlaySoundEffect(SONG_SE_SYS_CURSOR_LR1);
    DrawAll(proc);
}

static void Wipe(int x, int y, int wide, int high)
{
    TileMap_FillRect(TILEMAP_LOCATED(gBG0TilemapBuffer, x, y), wide - 1, high - 1, 0);
    TileMap_FillRect(TILEMAP_LOCATED(gBG1TilemapBuffer, x, y), wide - 1, high - 1, 0);
}

/* His box is as high as that of a page that isn't tall, and his face stands where the side is */
static void MakeRoom(const struct Page * page)
{
    if (page->face != NULL)
        TileMap_FillRect(TILEMAP_LOCATED(gBG0TilemapBuffer, CORNER_LEFT, CORNER_TOP), SMALL_SIZE - 1, SMALL_SIZE - 1, 0);

    if (sTaller)
        Wipe(0, ABOUT_TOP - TALLER, LIST_WIDE, TALLER);

    if (sListWide != LIST_WIDE)
        Wipe(sListWide, LIST_TOP, LIST_WIDE - sListWide, LIST_HIGH - sTaller);
}

void Page_LetSpeak(ProcPtr proc, int message)
{
    Gambler_Says(message, &sTexts[LINE_ABOUT], FALSE, proc);
}

/* Whether something comes before the player's turn on this page. It is drawn again afterwards */
static bool Page_IsFirst(struct PageProc * proc)
{
    if (proc->page->first != NULL && proc->page->first(proc))
        return TRUE;

    if (proc->lessons == 0)
        return FALSE;

    if (Gambler_Speaks(proc->page->lessons, &sTexts[LINE_ABOUT], proc))
    {
        MakeRoom(proc->page);
        proc->lessons--;
        return TRUE;
    }

    proc->lessons = 0;
    return FALSE;
}

static void Page_Waits(struct PageProc * proc)
{
    int answer;

    if (Page_IsFirst(proc))
    {
        Proc_Goto(proc, AGAIN);
        return;
    }

    if (proc->wait != 0)
    {
        proc->wait--;
        return;
    }

    gPageSeen.ready = TRUE;
    DisplayUiHand(12, (LIST_TOP + 1 + (proc->at - proc->top) * 2) * 8);

    if (proc->top > 0)
        DisplayUiVArrow(sListWide * 4 - 8, LIST_TOP * 8 - 2, OAM2_PAL(ARROW_COLORS) + ARROW_TILE, TRUE);
    if (proc->top + ROWS_NOW < gPageSeen.count)
        DisplayUiVArrow(sListWide * 4 - 8, (ABOUT_TOP - sTaller) * 8 - 6, OAM2_PAL(ARROW_COLORS) + ARROW_TILE, FALSE);

    if (proc->page->turn != NULL)
        PutTurnArrows();

    if (gKeyStatusPtr->repeatedKeys & DPAD_UP)
        Move(proc, -1);
    else if (gKeyStatusPtr->repeatedKeys & DPAD_DOWN)
        Move(proc, 1);
    else if (proc->page->turn != NULL && (gKeyStatusPtr->newKeys & (DPAD_LEFT | DPAD_RIGHT)))
        Turn(proc);

    if (gKeyStatusPtr->newKeys & A_BUTTON)
    {
        sGoTo = proc->at;
        answer = proc->page->pick(proc, proc->at);
        proc->at = sGoTo;
    }
    else if ((gKeyStatusPtr->newKeys & B_BUTTON) && proc->page->back != NULL)
        answer = proc->page->back(proc);
    else if ((gKeyStatusPtr->newKeys & START_BUTTON) && gRun.size != 0 && !Ahead_IsOpen())
    {
        Ahead_Open(proc);
        answer = PAGE_STAYS;
    }
    else
        return;

    gPageSeen.ready = FALSE;
    PlaySoundEffect(answer == PAGE_REFUSES || (gKeyStatusPtr->newKeys & B_BUTTON)
        ? SONG_SE_SYS_WINDOW_CANSEL1 : SONG_SE_SYS_WINDOW_SELECT1);
    Proc_Goto(proc, answer == PAGE_CLOSES ? CLOSING : AGAIN);
}

static void Page_Closes(struct PageProc * proc)
{
    if (!IsOnPage(proc))
        NewFadeOut(16, proc);
}

static bool Page_IsFadingOut(struct PageProc * proc)
{
    return FadeOutExists();
}

static void Page_Ends(struct PageProc * proc)
{
    if (IsOnPage(proc))
        return;

    EndFaceById(0);
    EndMuralBackground();
    BG_Fill(gBG0TilemapBuffer, 0);
    BG_Fill(gBG1TilemapBuffer, 0);
    BG_Fill(gBG3TilemapBuffer, 0);
    BG_EnableSyncByMask(BG0_SYNC_BIT | BG1_SYNC_BIT | BG3_SYNC_BIT);
}

static CONST_DATA struct ProcCmd sProc_Page[] = {
    PROC_YIELD, /* Page_Open says which page it is after this starts */
    PROC_CALL(Page_Begins),
    PROC_WHILE(Page_IsFading),
PROC_LABEL(AGAIN),
    PROC_CALL(Page_Draws),
    PROC_YIELD, /* or the press that opened it would pick its first row too */
    PROC_REPEAT(Page_Waits),
PROC_LABEL(CLOSING),
    PROC_CALL(Page_Closes),
    PROC_WHILE(Page_IsFadingOut),
    PROC_CALL(Page_Ends),
    PROC_END
};

void Page_Open(const struct Page * page, ProcPtr parent)
{
    struct PageProc * proc = Proc_StartBlocking(sProc_Page, parent);

    proc->page = page;
}

void Page_StartAt(int row)
{
    sStartAt = row;
}

void Page_GoTo(int row)
{
    sGoTo = row;
}

int Page_CloseAlways(ProcPtr proc)
{
    return PAGE_CLOSES;
}
