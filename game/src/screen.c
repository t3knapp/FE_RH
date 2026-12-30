/* Small repairs to what the original draws around a fight. */

#include "roar.h"
#include "bb.h"
#include "bmmap.h"
#include "ctc.h"
#include "constants/terrains.h"

#define PIECE 32 /* dots of the help line in one sprite */
#define PIECES_SHOWN 9
#define FIRST_HALF 0xE0 /* past here the words go on in a second strip, which starts a piece earlier */
#define SECOND_FROM 0xC0

/* The line at the bottom of the screen runs in circles, and its end meets its start. One that fits stands still. */
void Screen_PutHelpLine(struct SubtitleHelpProc * proc, int y)
{
    static CONST_DATA u8 tiles[] = { 0x00, 0x04, 0x08, 0x0C, 0x10, 0x14, 0x18, 0x44, 0x48, 0x4C, 0x50, 0x54, 0x58 };
    int length = Text_GetCursor(&proc->text[0]); /* the words themselves may be gone by now */
    int i;

    if (length > FIRST_HALF)
        length = SECOND_FROM + Text_GetCursor(&proc->text[1]);

    if (length <= DISPLAY_WIDTH)
    {
        for (i = 0; i * PIECE < length; i++)
            PutSprite(2, (DISPLAY_WIDTH - length) / 2 + i * PIECE, y, gObject_32x16, 0x4240 + tiles[i]);

        return;
    }

    for (i = 0; i < PIECES_SHOWN; i++)
        PutSprite(2, (i - 1) * PIECE + proc->textOffset, y, gObject_32x16, 0x4240 + tiles[(proc->textNum + i) % proc->textCount]);
}

/* Four tiles of the screen for one of the map: blue where they can walk, red where they can only strike. The
   original paints the red over walls and pillars too, and they seem to change color with it. */
void Screen_PutRange(u16 * bg, int x, int y, int column, int row)
{
    int look = 0;
    int i;

    bg += 2 * (row * 0x20 + column);

    if (gMapMovementSigned[y][x] >= 0)
        look = 0x4280;
    else if (gMapRangeSigned[y][x] && gBmMapTerrain[y][x] != TERRAIN_WALL_REGULAR)
        look = bg[0] != 0 ? 0x5284 : 0x5280;

    for (i = 0; i < 4; i++)
        bg[(i >> 1) * 0x20 + (i & 1)] = look != 0 ? look + i : 0;
}
