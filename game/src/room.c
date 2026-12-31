/* Where a box covers the fewest fighters. */

#include "room.h"
#include "bmudisp.h"
#include "event.h"

int Fighters_Under(int left, int top, int right, int bottom)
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
        int under = Fighters_Under(left, top, right, bottom);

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
        int under = Fighters_Under(WORDS_LEFT, tops[i] - 8, WORDS_RIGHT, tops[i] + WORDS_HIGH);

        if (under < least)
        {
            least = under;
            best = tops[i];
        }
    }

    gEventSlots[SLOT_PLACE] = IN_THE_MIDDLE | best << 16;
}
