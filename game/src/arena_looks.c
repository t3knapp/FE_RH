/* Which picture a tile gets, and the crowd that jumps. arena_looks.h says how it works. */

#include "arena_looks.h"
#include "bosses.h"
#include "collector.h"
#include "crowd.h"
#include "floor.h"
#include "moving.h"
#include "bmitem.h"
#include "bmmap.h"
#include "hardware.h"

#define SCREEN_WIDE 15 /* tiles */
#define SCREEN_HIGH 10
#define ROAR_JUMPS 8 /* B125 */
#define JUMP_FRAMES 10
#define RINGS 3
#define SPOUT_X 7 /* the low ground of the Cistern reaches up to there */
#define SPOUT_Y 1
#define COLORS 6 /* the map's first palette */
#define FOG_COLORS 11
#define MAP_PIECES ((u8 *)VRAM + 0x8000)

extern u16 sTilesetConfig[]; /* four corners for each tile */

/* tools/arenas.py fills it in, by the id of the arena */
CONST_DATA struct ArenaLooks gArenaLooks[ARENAS_END] = { { 0 } };

SCRATCH_DATA static u8 sFrame = 0; /* the picture of the crowd that is on the screen */
SCRATCH_DATA static u8 sClock = 0;

/* ------------------------------------------------------------------------------------------------- the floor */

/* How many rings have fallen into the pit */
static int RingsGone(void)
{
    int gone = 0;

    while (gone < RINGS && gBmMapBaseTiles[gone + 1][gone + 1] == TILE_HOLE)
        gone++;

    return gone;
}

/* The light has round corners. */
static int ViewOfLight(int x, int y)
{
    int west, north;

    if (!Light_IsOn(x, y))
        return VIEW_BIG_STAGE_DARK;

    west = !Light_IsOn(x - 1, y);
    north = !Light_IsOn(x, y - 1);

    if (!west && Light_IsOn(x + 1, y))
        return VIEW_BIG_STAGE_LIT;

    if (!north && Light_IsOn(x, y + 1))
        return VIEW_BIG_STAGE_LIT;

    if (north)
        return west ? VIEW_BIG_STAGE_LIT_NW : VIEW_BIG_STAGE_LIT_NE;

    return west ? VIEW_BIG_STAGE_LIT_SW : VIEW_BIG_STAGE_LIT_SE;
}

static int ViewOfCase(int x, int y)
{
    switch (GetItemType(Collector_ShownAt(x, y)))
    {
    case ITYPE_SWORD:
        return VIEW_TROPHY_HALL_SWORD;
    case ITYPE_LANCE:
        return VIEW_TROPHY_HALL_LANCE;
    case ITYPE_AXE:
        return VIEW_TROPHY_HALL_AXE;
    case ITYPE_BOW:
        return VIEW_TROPHY_HALL_BOW;
    case ITYPE_STAFF:
        return VIEW_TROPHY_HALL_STAFF;
    default:
        return VIEW_TROPHY_HALL_TOME;
    }
}

/* The state of the whole arena. It follows from the map where it can, so that both change together. */
static int ViewOfArena(int arena)
{
    if (arena == ARENA_CISTERN)
        return Floor_GroundAt(SPOUT_X, SPOUT_Y) == GROUND_WATER ? VIEW_CISTERN_WET : VIEW_CISTERN_DRY;

    if (arena == ARENA_SINKING_FLOOR)
        return VIEW_SINKING_FLOOR_EDGE_0 + RingsGone();

    if (arena != ARENA_MEMORY_LANE)
        return 0;

    switch (Moving_Kind())
    {
    case MOVES_NOT:
        return VIEW_MEMORY_LANE_PILLARS;
    case MOVES_FIRE:
        return VIEW_MEMORY_LANE_FIRE;
    default:
        return VIEW_MEMORY_LANE_EDGE_0 + RingsGone();
    }
}

/* Of one tile. Most arenas look the same all over, and each tile of these two has its own. */
static int ViewOfTile(int x, int y)
{
    if (gPlaySt.chapterIndex == ARENA_BIG_STAGE)
        return ViewOfLight(x, y);

    return gBmMapBaseTiles[y][x] == TILE_CASE_FULL ? ViewOfCase(x, y) : VIEW_TROPHY_HALL_PLAIN;
}

/* The whole map is drawn each time a menu closes. That must not cost a frame, so the state of the arena is worked out
   once, and each row is found once. */
static void DrawMap(u16 * screen)
{
    int arena = gPlaySt.chapterIndex;
    const struct ArenaLooks * looks = arena < ARENAS_END ? &gArenaLooks[arena] : NULL;
    const u16 * const * planes = NULL;
    bool each = arena == ARENA_BIG_STAGE || arena == ARENA_TROPHY_HALL;
    int x, y;

    if (looks != NULL && looks->columns != NULL)
        planes = looks->planes + (each ? 0 : ViewOfArena(arena) * looks->columnCount) - 1; /* columns begin at 1 */

    gBmSt.mapRenderOrigin.x = gBmSt.camera.x >> 4;
    gBmSt.mapRenderOrigin.y = gBmSt.camera.y >> 4;

    for (y = 0; y < SCREEN_HIGH; y++)
    {
        int row = gBmSt.mapRenderOrigin.y + y;
        const u16 * tiles = gBmMapBaseTiles[row] + gBmSt.mapRenderOrigin.x;
        const u8 * fog = gBmMapFog[row] + gBmSt.mapRenderOrigin.x;
        u16 * out = screen + y * 0x40;

        for (x = 0; x < SCREEN_WIDE; x++, out += 2)
        {
            int tile = tiles[x];
            const u16 * corners;
            int colors;

            if (planes != NULL)
            {
                int column = looks->columns[tile >> 2];

                if (column != 0)
                {
                    const u16 * plane = planes[each ? column + ViewOfTile(x, row) * looks->columnCount : column];

                    if (plane != NULL && plane[row * LOOKS_ACROSS + x] != 0)
                        tile = plane[row * LOOKS_ACROSS + x];
                }
            }

            corners = sTilesetConfig + tile;
            colors = (fog[x] != 0 ? COLORS : FOG_COLORS) << 12;

            out[0x00] = corners[0] + colors;
            out[0x01] = corners[1] + colors;
            out[0x20] = corners[2] + colors;
            out[0x21] = corners[3] + colors;
        }
    }
}

/* These two are in place of the game's own, and the only ways a map is drawn: no arena is larger than the screen, so
   none ever scrolls. */
void Looks_DrawMap(void)
{
    DrawMap(gBG3TilemapBuffer);
    BG_EnableSyncByMask(BG3_SYNC_BIT);
    BG_SetPosition(BG_3, 0, 0);
    SetDispEnable(TRUE, TRUE, TRUE, TRUE, TRUE);
}

void Looks_DrawMapInFront(void)
{
    SetBackgroundTileDataOffset(BG_2, 0x8000);
    DrawMap(gBG2TilemapBuffer);
    BG_EnableSyncByMask(BG2_SYNC_BIT);
    BG_SetPosition(BG_2, 0, 0);
}

/* ------------------------------------------------------------------------------------------------- the crowd */

/* In place of the game's own moving tiles, which no arena has. It runs between two pictures of the screen, and only
   while the map's pieces are in their place. */
void Looks_Crowd(ProcPtr proc)
{
    const struct ArenaLooks * looks = &gArenaLooks[gPlaySt.chapterIndex];
    int jumps = gCrowd.roar >= ROAR_JUMPS;

    if (gPlaySt.chapterIndex >= ARENAS_END || looks->crowdSize == 0 || (!jumps && sFrame == 0))
        return;

    if (++sClock < JUMP_FRAMES)
        return;

    sClock = 0;
    sFrame = !jumps ? 0 : sFrame == 1 ? 2 : 1;
    CpuFastCopy(looks->crowd[sFrame], MAP_PIECES + TILE_SIZE_4BPP, looks->crowdSize);
}
