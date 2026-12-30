/* What the last playtest of version 1 found (docs/playtests/version-1.md) and that belongs to no other file: the page
   before the very first run, "are you sure", faces for those who have none, names in the forecast, the Giant's bars in
   the health box, and where a box covers the fewest fighters. */

#include "fixes5.h"
#include "page.h"
#include "teams.h"
#include "bksel.h"
#include "bmio.h"
#include "bmudisp.h"
#include "event.h"
#include "face.h"
#include "fontgrp.h"
#include "hardware.h"
#include "player_interface.h"
#include "constants/faces.h"

/* ---------------------------------------------------------------- before the very first run */

static int Welcome_Count(void)
{
    return 5;
}

static void Welcome_Row(int row)
{
    Say(MSG_WELCOME_1 + row);
}

static void Welcome_About(int row)
{
}

static int Welcome_Pick(ProcPtr proc, int row)
{
    return PAGE_CLOSES;
}

static CONST_DATA struct Page sPageWelcome = {
    .title = MSG_WELCOME_TITLE,
    .count = Welcome_Count,
    .row = Welcome_Row,
    .about = Welcome_About,
    .pick = Welcome_Pick,
    .back = Page_CloseAlways,
    .slow = TRUE,
};

void Welcome_Open(ProcPtr proc)
{
    Page_Open(&sPageWelcome, proc);
}

/* ---------------------------------------------------------------- are you sure */

struct Asking
{
    void (*about)(int row);
    void (*yes)(int row);
    int row;
};

SCRATCH_DATA static struct Asking sAsking = { 0 };

static int Ask_Count(void)
{
    return 2;
}

static void Ask_Row(int row)
{
    Say(row == 0 ? MSG_ASK_YES : MSG_ASK_NO);
}

static void Ask_About(int row)
{
    sAsking.about(sAsking.row);
}

static int Ask_Pick(ProcPtr proc, int row)
{
    if (row == 0)
        sAsking.yes(sAsking.row);

    return PAGE_CLOSES;
}

static CONST_DATA struct Page sPageAsk = {
    .title = MSG_ASK_TITLE,
    .count = Ask_Count,
    .row = Ask_Row,
    .about = Ask_About,
    .pick = Ask_Pick,
    .back = Page_CloseAlways,
};

void Page_AskAgain(ProcPtr proc, void (*about)(int row), void (*yes)(int row), int row)
{
    sAsking.about = about;
    sAsking.yes = yes;
    sAsking.row = row;
    Page_Open(&sPageAsk, proc);
}

/* ---------------------------------------------------------------- faces */

struct FaceProc * Old_StartFace(int slot, int face, int x, int y, int disp);

/* Beasts have only the small card of their class, and that in place of a face is a heap of pieces. The game wants
   something to start and end all the same, so it gets a face that is never drawn. Its eyes and mouth are figures of
   their own, so it is below the screen too. */
#define BELOW 180

struct FaceProc * Face_Start(int slot, int face, int x, int y, int disp)
{
    if (GetPortraitData(face)->img == NULL)
        return Old_StartFace(slot, FID_EIRIKA, x, BELOW, disp | FACE_DISP_HIDDEN);

    return Old_StartFace(slot, face, x, y, disp);
}

/* ---------------------------------------------------------------- the forecast */

#define NAME_WIDTH 48

/* "The Favorite" is too wide for the box, and "Favorite" says as much */
const char * Forecast_NameOf(struct Unit * unit)
{
    const char * name = GetStringFromIndex(unit->pCharacterData->nameTextId);

    if (GetStringTextLen(name) > NAME_WIDTH && name[0] == 'T' && name[1] == 'h' && name[2] == 'e' && name[3] == ' ')
        return name + 4;

    return name;
}

void Forecast_PutName(u16 * to, struct Text * text, struct Unit * unit)
{
    const char * name = Forecast_NameOf(unit);

    ClearText(text);
    PutDrawText(text, to, TEXT_COLOR_SYSTEM_WHITE, GetStringTextCenteredPos(NAME_WIDTH, name), 0, name);
}

/* ---------------------------------------------------------------- the Giant's health box */

#define BOX_NAME_WIDTH 56

void Old_DrawUnitMapUi(struct PlayerInterfaceProc * proc, struct Unit * unit);

/* "Enzo x3": so many bars, with the one that shows */
void Bars_ShowInBox(struct PlayerInterfaceProc * proc, struct Unit * unit)
{
    char words[32];
    char * end = words;

    Old_DrawUnitMapUi(proc, unit);

    if (Teams_BarsBehind(unit) == 0)
        return;

    GetStringFromIndexInBuffer(unit->pCharacterData->nameTextId, words);
    while (*end != 0)
        end++;
    *end++ = ' ';
    *end++ = 'x';
    *end++ = '1' + Teams_BarsBehind(unit);
    *end = 0;

    ClearText(proc->texts);
    Text_SetParams(proc->texts, GetStringTextCenteredPos(BOX_NAME_WIDTH, words), TEXT_COLOR_SYSTEM_BLACK);
    Text_DrawString(proc->texts, words);
    PutText(proc->texts, TILEMAP_LOCATED(gUiTmScratchA, 5, 1)); /* it has two sets of tiles, and clearing changes over */
}

/* ---------------------------------------------------------------- where a box covers the fewest */

/* How many fighters are under this, in dots from the corner of the screen */
static int CountUnder(int left, int top, int right, int bottom)
{
    int i, count = 0;

    for (i = 1; i < 0xC0; i++)
    {
        struct Unit * unit = GetUnit(i);
        int x, y;

        if (!UNIT_IS_VALID(unit) || (unit->state & (US_HIDDEN | US_DEAD | US_NOT_DEPLOYED)))
            continue;

        x = unit->xPos * 16 - gBmSt.camera.x;
        y = unit->yPos * 16 - gBmSt.camera.y;
        count += x + 16 > left && x < right && y + 16 > top && y - 8 < bottom;
    }

    return count;
}

#define NEVER 100

void Menu_FindRoom(struct MenuRect * rect, int high, int x, int y)
{
    static CONST_DATA u8 places[][2] = { { 10, 6 }, { 1, 6 }, { 19, 6 }, { 1, 10 }, { 19, 10 }, { 1, 2 }, { 19, 2 }, { 10, 10 }, { 10, 2 } };
    int i, least = NEVER * 2;

    x = x * 16 - gBmSt.camera.x;
    y = y * 16 - gBmSt.camera.y;

    for (i = 0; i < ARRAY_COUNT(places); i++)
    {
        int left = places[i][0] * 8, top = places[i][1] * 8;
        int right = left + rect->w * 8, bottom = top + high * 8;
        int under = CountUnder(left, top, right, bottom);

        if (x + 16 > left && x < right && y + 16 > top && y - 16 < bottom)
            under += NEVER;

        if (under < least)
        {
            least = under;
            rect->x = places[i][0];
            rect->y = places[i][1];
        }
    }
}

#define WORDS_LEFT 32
#define WORDS_RIGHT 208
#define WORDS_HIGH 40
#define IN_THE_MIDDLE 0xFF
#define SLOT_PLACE 0xB /* where the game looks for the place of a scene's box: across, and down */

/* A scene calls this before its words. They stay in the middle from left to right. */
void Words_FindRoom(void)
{
    static CONST_DATA u8 tops[] = { 56, 24, 104 };
    int i, best = 0, least = NEVER;

    for (i = 0; i < ARRAY_COUNT(tops); i++)
    {
        int under = CountUnder(WORDS_LEFT, tops[i] - 8, WORDS_RIGHT, tops[i] + WORDS_HIGH);

        if (under < least)
        {
            least = under;
            best = tops[i];
        }
    }

    gEventSlots[SLOT_PLACE] = IN_THE_MIDDLE | best << 16;
}
