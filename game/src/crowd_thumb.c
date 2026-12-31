/* The large thumb: the crowd's over its words, and the player's own beside a kneeling captain (loot_captain.c). */

#include "crowd_look.h"
#include "fixes5.h"
#include "ctc.h"
#include "hardware.h"
#include "pictures.h"
#include "popup.h"

#define THUMB 32 /* dots, both ways */
#define THUMB_WIDE 4 /* tiles */
#define LAYER 1 /* above the fighters */

#define WORDS_LEFT 40 /* dots. The game puts the words in the middle, and how wide they are is only known later */
#define WORDS_RIGHT 200
#define WORDS_HIGH 32

static CONST_DATA u16 sHalf[] = { 1, OAM0_SHAPE_32x16, OAM1_SIZE_32x16, 0 };

struct ThumbProc
{
    PROC_HEADER;
    const u32 * picture;
    struct PopupProc * words;
    int top;
};

void Picture_Upload(const u32 * picture, int tile, int wide)
{
    RegisterDataMove(picture, OBJ_CHR_ADDR(tile), wide * CHR_SIZE);
    RegisterDataMove(picture + wide * CHR_SIZE / 4, OBJ_CHR_ADDR(tile + 0x20), wide * CHR_SIZE);
}

void Thumb_Put(const u32 * picture, int x, int y)
{
    int look = OAM2_PAL(COLORS_ON_MAP) | OAM2_LAYER(LAYER);

    Picture_Upload(picture, TILE_THUMB_TOP, THUMB_WIDE);
    Picture_Upload(picture + 2 * THUMB_WIDE * CHR_SIZE / 4, TILE_THUMB_BOTTOM, THUMB_WIDE);
    CallARM_PushToSecondaryOAM(x, y, sHalf, look | OAM2_CHR(TILE_THUMB_TOP));
    CallARM_PushToSecondaryOAM(x, y + THUMB / 2, sHalf, look | OAM2_CHR(TILE_THUMB_BOTTOM));
}

static void Thumb_Stays(struct ThumbProc * proc)
{
    if (Proc_Find(ProcScr_Popup) != proc->words)
    {
        Proc_Break(proc);
        return;
    }

    Thumb_Put(proc->picture, (DISPLAY_WIDTH - THUMB) / 2, proc->top);
}

static CONST_DATA struct ProcCmd sProc_Thumb[] = {
    PROC_SLEEP(12), /* as long as the words take to appear */
    PROC_REPEAT(Thumb_Stays),
    PROC_END,
};

/* In tiles from the top: the words. The thumb is right above them. */
static int FindRoom(void)
{
    static CONST_DATA u8 rows[] = { 13, 11, 9, 7, 15 };
    int i, best = 0, least = 0xFF;

    for (i = 0; i < ARRAY_COUNT(rows); i++)
    {
        int top = rows[i] * 8;
        int under = Fighters_Under(WORDS_LEFT, top, WORDS_RIGHT, top + WORDS_HIGH)
            + Fighters_Under((DISPLAY_WIDTH - THUMB) / 2, top - THUMB, (DISPLAY_WIDTH + THUMB) / 2, top);

        if (under < least)
        {
            least = under;
            best = rows[i];
        }
    }

    return best;
}

void Thumb_WithWords(ProcPtr words, bool lives)
{
    struct PopupProc * box = words;
    struct ThumbProc * proc = Proc_Start(sProc_Thumb, PROC_TREE_3);

    box->yTileParam = FindRoom();
    proc->picture = lives ? gPicture_THUMB_UP : gPicture_THUMB_DOWN;
    proc->words = box;
    proc->top = box->yTileParam * 8 - THUMB;
}
