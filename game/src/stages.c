/* What the bosses' stages are called and say for themselves. bosses.h says where each one's rules are. */

#include "bosses.h"
#include "builds.h"
#include "floor.h"
#include "bm.h"
#include "bmmap.h"

static bool IsNextLight(int x, int y)
{
    int left, top, right, bottom;

    return Light_Next(&left, &top, &right, &bottom) && x >= left && x <= right && y >= top && y <= bottom;
}

int Stage_GroundName(int x, int y)
{
    int tile = gBmMapBaseTiles[y][x];

    if (tile == TILE_MEAT)
        return MSG_GROUND_MEAT;
    if (tile == TILE_BAIT)
        return MSG_GROUND_BAIT;

    switch (Floor_GroundAt(x, y))
    {
    case GROUND_GATE:
        return Gate_Rattles(x, y) ? MSG_GROUND_RATTLES : MSG_GROUND_GATE;
    case GROUND_MIRROR_1:
    case GROUND_MIRROR_2:
        return MSG_GROUND_MIRROR;
    case GROUND_STATUE:
        return MSG_GROUND_STATUE;
    case GROUND_SAND:
        return Light_IsOn(x, y) ? MSG_GROUND_LIGHT : IsNextLight(x, y) ? MSG_GROUND_LIGHT_NEXT : 0;
    default:
        return 0;
    }
}

int Stage_Rule(void)
{
    switch (gPlaySt.chapterIndex)
    {
    case ARENA_COLONNADE:
        return MSG_RULE_COLONNADE;
    case ARENA_TROPHY_HALL:
        return MSG_RULE_TROPHY_HALL;
    case ARENA_BUTCHERS_YARD:
        return MSG_RULE_BUTCHERS_YARD;
    case ARENA_HALL_OF_MIRRORS:
        return MSG_RULE_HALL_OF_MIRRORS;
    case ARENA_BIG_STAGE:
        return MSG_RULE_BIG_STAGE;
    case ARENA_MEMORY_LANE:
        return MSG_RULE_MEMORY_LANE;
    default:
        return 0;
    }
}

/* Memory Lane becomes the next arena on turns 3 and 5, and says so the turn before */
static CONST_DATA u16 sMemoryNews[] = { 0, 0, MSG_FLOOR_SHUDDERS, MSG_FLOOR_BURNS, MSG_FLOOR_SHUDDERS, MSG_FLOOR_SINKS };

/* Last of all who listen. What the others had to say as this side's turn begins is read before anyone moves. */
void Stages_SideBegins(u8 * side)
{
    int turn = gPlaySt.chapterTurnNumber;

    if (*side == FACTION_BLUE && gPlaySt.chapterIndex == ARENA_MEMORY_LANE && turn < ARRAY_COUNT(sMemoryNews)
        && sMemoryNews[turn] != 0)
        News_Say(NULL, sMemoryNews[turn], 0);

    if (Stage_Rule() != 0)
        News_Show(Proc_Find(gProc_BMapMain));
}
