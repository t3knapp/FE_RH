/* How the old gambler talks: his face at the right, and a speech box at the bottom of whatever is on the screen. The
   box stays low, for the roar at the top hides behind anything that covers it. What he says and when is in gambler.c. */

#include "gambler.h"
#include "fixes5.h"
#include "bm.h"
#include "bmio.h"
#include "bmlib.h"
#include "ctc.h"
#include "fontgrp.h"
#include "hardware.h"
#include "pictures.h"
#include "soundwrapper.h"
#include "uiutils.h"
#include "constants/songs.h"

extern const char * const gOurText[];

/* In tiles */
#define BOX_TOP 14
#define BOX_WIDE 30
#define BOX_HIGH 6
#define LINES 2
#define LINE_LEFT 2
#define LINE_WIDE 27

/* In dots */
#define FACE_LEFT 142 /* or as far from the other side, mirrored */
#define FACE_RIGHT (DISPLAY_WIDTH - FACE_LEFT)
#define FACE_TOP 32
#define MORE_LEFT 220
#define MORE_TOP 144

/* Where the original has its speakers' faces: 12 tiles wide, 10 rows */
#define FACE_TILE 0x210
#define FACE_WIDE 12
#define FACE_HIGH 10
#define MOUTH_TILE (FACE_TILE + 6 * 0x20 + 3) /* 3 by 2 tiles of the face */
#define EYES_TILE (FACE_TILE + 3 * 0x20 + 3)  /* 4 by 2 */
#define MORE_TILE (FACE_TILE + FACE_WIDE)
#define FACE_COLORS 7

#define MOUTH_FRAMES 6
#define BLINK_EVERY 170
#define BLINK_FRAMES 6
#define NEVER 100 /* fighters: his face is not over the one it is about */
#define DEAF_FRAMES 8 /* the press that brought him here is not for him */

/* In the words of the game */
#define NEW_LINE 1
#define BOX_ENDS 3

SCRATCH_DATA struct GamblerSeen gGamblerSeen = { 0 };
SCRATCH_DATA static struct Text sTexts[LINES] = { 0 };
SCRATCH_DATA static u16 sOldColors[16] = { 0 }; /* whoever else had them */

struct FaceProc_
{
    PROC_HEADER;
    /* 2C */ int clock;
    /* 30 */ s8 mouthOpen, eyesShut, atLeft;
};

struct TalkProc
{
    PROC_HEADER;
    /* 2C */ const char * at; /* the next letter */
    /* 30 */ struct Text * lines;
    /* 34 */ int line, wait, deaf;
    /* 40 */ bool overMap;
};

/* ---------------------------------------------------------------- his face */

static CONST_DATA u16 sFaceSprite[] = {
    5,
    OAM0_SHAPE_64x64, OAM1_SIZE_64x64, 0,
    OAM0_SHAPE_32x64, OAM1_SIZE_32x64 + OAM1_X(64), OAM2_CHR(8),
    OAM0_SHAPE_32x16 + OAM0_Y(64), OAM1_SIZE_32x16, OAM2_CHR(8 * 0x20),
    OAM0_SHAPE_32x16 + OAM0_Y(64), OAM1_SIZE_32x16 + OAM1_X(32), OAM2_CHR(8 * 0x20 + 4),
    OAM0_SHAPE_32x16 + OAM0_Y(64), OAM1_SIZE_32x16 + OAM1_X(64), OAM2_CHR(8 * 0x20 + 8),
};

static CONST_DATA u16 sMirroredSprite[] = {
    5,
    OAM0_SHAPE_64x64, OAM1_SIZE_64x64 + OAM1_HFLIP + OAM1_X(32), 0,
    OAM0_SHAPE_32x64, OAM1_SIZE_32x64 + OAM1_HFLIP, OAM2_CHR(8),
    OAM0_SHAPE_32x16 + OAM0_Y(64), OAM1_SIZE_32x16 + OAM1_HFLIP + OAM1_X(64), OAM2_CHR(8 * 0x20),
    OAM0_SHAPE_32x16 + OAM0_Y(64), OAM1_SIZE_32x16 + OAM1_HFLIP + OAM1_X(32), OAM2_CHR(8 * 0x20 + 4),
    OAM0_SHAPE_32x16 + OAM0_Y(64), OAM1_SIZE_32x16 + OAM1_HFLIP, OAM2_CHR(8 * 0x20 + 8),
};

static void Upload(const u32 * picture, int tile, int wide, int high)
{
    int y;

    for (y = 0; y < high; y++)
        RegisterDataMove(picture + y * wide * CHR_SIZE / 4, OBJ_CHR_ADDR(tile + y * 0x20), wide * CHR_SIZE);
}

/* A part of the face as it is when he does nothing */
static void UploadPart(int tile, int wide, int high)
{
    int at = tile - FACE_TILE, y;

    for (y = 0; y < high; y++)
        RegisterDataMove(gPicture_GAMBLER + ((at / 0x20 + y) * FACE_WIDE + at % 0x20) * CHR_SIZE / 4,
            OBJ_CHR_ADDR(tile + y * 0x20), wide * CHR_SIZE);
}

static void Face_Begins(struct FaceProc_ * proc)
{
    CpuCopy16(&PAL_OBJ_COLOR(FACE_COLORS, 0), sOldColors, sizeof(sOldColors));
    ApplyPalette(gColors_gambler, 0x10 + FACE_COLORS);
    Upload(gPicture_GAMBLER, FACE_TILE, FACE_WIDE, FACE_HIGH);
    Upload(gPicture_GAMBLER_MORE, MORE_TILE, 1, 1);
    gGamblerSeen.typing = FALSE; /* until he says something */
    gGamblerSeen.ready = FALSE;
    proc->clock = 0;
    proc->mouthOpen = FALSE;
    proc->eyesShut = FALSE;
}

static void Face_Shows(struct FaceProc_ * proc)
{
    bool open = gGamblerSeen.typing && proc->clock / MOUTH_FRAMES % 2 == 0;
    bool shut = proc->clock % BLINK_EVERY >= BLINK_EVERY - BLINK_FRAMES;

    proc->clock++;

    if (open != proc->mouthOpen)
    {
        if (open)
            Upload(gPicture_GAMBLER_TALKS, MOUTH_TILE, 3, 2);
        else
            UploadPart(MOUTH_TILE, 3, 2);
        proc->mouthOpen = open;
    }

    if (shut != proc->eyesShut)
    {
        if (shut)
            Upload(gPicture_GAMBLER_BLINKS, EYES_TILE, 4, 2);
        else
            UploadPart(EYES_TILE, 4, 2);
        proc->eyesShut = shut;
    }

    CallARM_PushToSecondaryOAM(proc->atLeft ? FACE_RIGHT - FACE_WIDE * 8 : FACE_LEFT, FACE_TOP,
        proc->atLeft ? sMirroredSprite : sFaceSprite, OAM2_CHR(FACE_TILE) | OAM2_PAL(FACE_COLORS));

    if (gGamblerSeen.ready)
        CallARM_PushToSecondaryOAM(MORE_LEFT, MORE_TOP + (proc->clock / 16 & 1), gObject_8x8,
            OAM2_CHR(MORE_TILE) | OAM2_PAL(FACE_COLORS));
}

static void Face_Ends(struct FaceProc_ * proc)
{
    ApplyPalette(sOldColors, 0x10 + FACE_COLORS);
}

static CONST_DATA struct ProcCmd sProc_Face[] = {
    PROC_SET_END_CB(Face_Ends),
    PROC_CALL(Face_Begins),
    PROC_YIELD,
    PROC_REPEAT(Face_Shows),
    PROC_END
};

ProcPtr Gambler_ShowFace(ProcPtr parent)
{
    ProcPtr face = Proc_Find(sProc_Face);

    return face != NULL ? face : Proc_Start(sProc_Face, parent);
}

/* ---------------------------------------------------------------- his words */

static void NextBox(struct TalkProc * proc)
{
    int i;

    for (i = 0; i < LINES; i++)
        ClearText(&proc->lines[i]);

    proc->line = 0;
    proc->wait = 0;
    gGamblerSeen.box++;
    gGamblerSeen.ready = FALSE;
    gGamblerSeen.typing = TRUE;
}

/* How bad it would be to have his face there */
static int Under(int left)
{
    int right = left + FACE_WIDE * 8;
    int x = gActiveUnit != NULL ? gActiveUnit->xPos * 16 - gBmSt.camera.x : -16;

    return Fighters_Under(left, FACE_TOP, right, BOX_TOP * 8) + (x + 16 > left && x < right ? NEVER : 0);
}

static void Talk_Begins(struct TalkProc * proc)
{
    struct FaceProc_ * face;
    int i, x, y;

    if (proc->lines == NULL)
    {
        ResetTextFont();
        proc->lines = sTexts;
        for (i = 0; i < LINES; i++)
            InitText(&sTexts[i], LINE_WIDE);
    }

    for (y = BOX_TOP; y < BOX_TOP + BOX_HIGH; y++)
        for (x = 0; x < BOX_WIDE; x++)
        {
            gBG0TilemapBuffer[y * 0x20 + x] = 0;
            gBG1TilemapBuffer[y * 0x20 + x] = 0;
        }

    LoadUiFrameGraphics();
    DrawUiFrame2(0, BOX_TOP, BOX_WIDE, BOX_HIGH, 0);

    for (i = 0; i < LINES; i++)
        PutText(&proc->lines[i], TILEMAP_LOCATED(gBG0TilemapBuffer, LINE_LEFT, BOX_TOP + 1 + i * 2));

    BG_EnableSyncByMask(BG0_SYNC_BIT | BG1_SYNC_BIT);
    face = Gambler_ShowFace(proc);
    face->atLeft = proc->overMap && Under(FACE_LEFT) > Under(FACE_RIGHT - FACE_WIDE * 8);
    gGamblerSeen.box = 0;
    proc->deaf = DEAF_FRAMES;
    NextBox(proc);
}

/* One letter, or what stands between them. FALSE at the end of a box */
static bool Types(struct TalkProc * proc)
{
    if (*proc->at == 0 || *proc->at == BOX_ENDS)
        return FALSE;

    if (*proc->at == NEW_LINE)
    {
        proc->line++;
        proc->at++;
    }

    Text_SetColor(&proc->lines[proc->line], TEXT_COLOR_SYSTEM_WHITE);
    proc->at = Text_DrawCharacter(&proc->lines[proc->line], proc->at);
    return TRUE;
}

static void Talk_Goes(struct TalkProc * proc)
{
    int keys = gKeyStatusPtr->newKeys;
    bool hurry = FALSE;

    if (proc->deaf != 0)
    {
        proc->deaf--;
        keys = 0;
    }

    if (keys & START_BUTTON)
    {
        PlaySoundEffect(SONG_SE_SYS_WINDOW_CANSEL1);
        Proc_Break(proc);
        return;
    }

    if (gGamblerSeen.ready)
    {
        if (!(keys & (A_BUTTON | B_BUTTON)))
            return;

        if (*proc->at == 0)
        {
            Proc_Break(proc);
            return;
        }

        proc->at++;
        if (*proc->at == NEW_LINE)
            proc->at++;
        NextBox(proc);
        return;
    }

    if ((keys & (A_BUTTON | B_BUTTON)) || GetTextDisplaySpeed() == 0)
        hurry = TRUE;
    else if (proc->wait-- > 0)
        return;

    proc->wait = GetTextDisplaySpeed() / 2;

    while (Types(proc))
        if (!hurry)
        {
            if (gGamblerSeen.typed++ % 2 == 0)
                PlaySoundEffect(SONG_6E);
            return;
        }

    gGamblerSeen.typing = FALSE;
    gGamblerSeen.ready = TRUE;
}

static void Talk_Ends(struct TalkProc * proc)
{
    if (proc->overMap)
    {
        ClearBg0Bg1();
        ResetTextFont();
    }

    gGamblerSeen.typing = FALSE;
    gGamblerSeen.ready = FALSE;
    gGamblerSeen.box = 0;
    Gambler_HasSpoken(gGamblerSeen.message);
}

static CONST_DATA struct ProcCmd sProc_Talk[] = {
    PROC_NAME("GAMBLER"),
    PROC_YIELD,
    PROC_CALL(Talk_Begins),
    PROC_REPEAT(Talk_Goes),
    PROC_CALL(Talk_Ends),
    PROC_END
};

void Gambler_Says(int message, struct Text * lines, ProcPtr parent)
{
    struct TalkProc * proc = Proc_StartBlocking(sProc_Talk, parent);

    gGamblerSeen.message = message;
    proc->at = gOurText[message - MSG_FIRST];
    proc->lines = lines;
    proc->overMap = lines == NULL;
}
