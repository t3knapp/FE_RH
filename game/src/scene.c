/* Full pictures for the title and the opening menu. scene.h tells how to use them. */

#include "scene.h"
#include "bm.h"
#include "bmlib.h"
#include "face.h"
#include "hardware.h"

#define SCENE_VRAM ((u8 *) BG_VRAM + 0x8000)
#define TILE_SIZE 64 /* bytes, with a byte for each dot */
#define WIDE 30
#define HIGH 20
#define TILES_AT_ONCE 64 /* copied in one frame of the screen. More could still be under way when it is drawn */

struct SceneProc
{
    PROC_HEADER;
    /* 2C */ const struct Scene * scene;
    /* 30 */ int pace, clock, frame;
    /* 3C */ int copied; /* tiles of this frame that are in place */
};

static const u32 * FrameOf(const struct Scene * scene, int frame)
{
    return scene->moving + frame * scene->movingCount * (TILE_SIZE / 4);
}

static void Scene_Moves(struct SceneProc * proc)
{
    const struct Scene * scene = proc->scene;
    int count = scene->movingCount - proc->copied;

    if (count > TILES_AT_ONCE)
        count = TILES_AT_ONCE;

    if (count > 0)
    {
        RegisterDataMove(FrameOf(scene, proc->frame) + proc->copied * (TILE_SIZE / 4),
            SCENE_VRAM + proc->copied * TILE_SIZE, count * TILE_SIZE);
        proc->copied += count;
    }

    if (++proc->clock >= proc->pace)
    {
        proc->clock = 0;
        proc->copied = 0;
        proc->frame = (proc->frame + 1) % scene->frames;
    }
}

static CONST_DATA struct ProcCmd sProc_Scene[] = {
    PROC_YIELD,
    PROC_REPEAT(Scene_Moves),
    PROC_END
};

void Scene_Open(const struct Scene * scene, int pace, ProcPtr parent)
{
    struct SceneProc * proc;
    int x, y;

    SetupBackgrounds(0);
    SetWinEnable(0, 0, 0);
    SetBlendConfig(0, 0, 0, 0);
    ResetFaces();

    gLCDControlBuffer.dispcnt.obj1dMap = 0;
    gLCDControlBuffer.bg0cnt.priority = 0;
    gLCDControlBuffer.bg1cnt.priority = 1;
    gLCDControlBuffer.bg2cnt.priority = 2;
    gLCDControlBuffer.bg3cnt.priority = 3;
    BG_SetColorBpp(3, 8);

    CpuFastCopy(scene->moving, SCENE_VRAM, scene->movingCount * TILE_SIZE);
    CpuFastCopy(scene->still, SCENE_VRAM + scene->movingCount * TILE_SIZE, scene->stillCount * TILE_SIZE);
    CpuCopy16(scene->colors, &gPaletteBuffer[SCENE_COLORS], scene->colorCount * 2);
    EnablePaletteSync();

    for (y = 0; y < HIGH; y++)
        for (x = 0; x < WIDE; x++)
            gBG3TilemapBuffer[y * 0x20 + x] = scene->places[y * WIDE + x];

    BG_EnableSyncByMask(BG0_SYNC_BIT | BG1_SYNC_BIT | BG2_SYNC_BIT | BG3_SYNC_BIT);

    proc = Proc_Start(sProc_Scene, parent);
    proc->scene = scene;
    proc->pace = pace;
    proc->clock = 0;
    proc->frame = 0;
    proc->copied = scene->movingCount;
}

void Scene_Close(void)
{
    Proc_EndEach(sProc_Scene);
    SetupBackgrounds(0); /* with 4 bits a dot again */
    LoadObjUIGfx(); /* the hand and its like, which figures of ours went over */
}

void Scene_PutFigure(const u32 * picture, int tile, int wide, int high)
{
    int y;

    for (y = 0; y < high; y++)
        CpuCopy16(picture + y * wide * (CHR_SIZE / 4), OBJ_CHR_ADDR(tile + y * 0x20), wide * CHR_SIZE);
}
