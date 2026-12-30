/* The arenas that change by themselves: lanes that burn, ground that floods, a lion on a chain, and an edge that falls
   away. moving.h says who does what.

   All there is to remember is how often the floor has acted in this bout and how long the chain is. Whatever is
   burning, flooded or gone follows from that, after switching off too. */

#include "moving.h"
#include "crowdpleaser.h"
#include "floor.h"
#include "bosses.h"
#include "loot.h"
#include "trouble.h"
#include "powers.h"
#include "bm.h"
#include "bmidoten.h"
#include "bmmap.h"
#include "uimenu.h"
#include "bmmenu.h"
#include "bmmind.h"
#include "hardware.h"
#include "soundwrapper.h"
#include "constants/songs.h"
#include "constants/terrains.h"

#define RINGS 3

RUN_DATA static u8 sActed = 0; /* so it is turn sActed + 1, as long as the floor hasn't acted in it */
RUN_DATA static u8 sChain = 0;

SCRATCH_DATA static u8 sAflame = FALSE;
SCRATCH_DATA static u8 sActing = FALSE; /* until it is over, the floor is still what it was */

/* A ring of the edge, from outside in, falls when the floor acts for the so-many-th time. */
static CONST_DATA u8 sFallsAt[RINGS] = { 2, 3, 5 };

/* Memory Lane is three arenas, one after the other. Its edge falls as the Sinking Floor's does, from its turn 5 on. */
#define MEMORY_BURNS 2 /* once the floor has acted so often */
#define MEMORY_SINKS 4
#define MEMORY_LATER 3 /* that much later each ring falls */
#define MEMORY_LANES 5 /* the first lane, and the last */
#define MEMORY_LANES_END 9

static int MemoryAt(int acted)
{
    return acted < MEMORY_BURNS ? MOVES_NOT : acted < MEMORY_SINKS ? MOVES_FIRE : MOVES_EDGE;
}

static int FallsAt(int ring)
{
    return sFallsAt[ring] + (gPlaySt.chapterIndex == ARENA_MEMORY_LANE ? MEMORY_LATER : 0);
}

int Moving_Kind(void)
{
    switch (gPlaySt.chapterIndex)
    {
    case ARENA_FIRE_LANES:
        return MOVES_FIRE;
    case ARENA_CISTERN:
        return MOVES_WATER;
    case ARENA_LIONS_CHAIN:
        return MOVES_LION;
    case ARENA_SINKING_FLOOR:
        return MOVES_EDGE;
    case ARENA_MEMORY_LANE:
        return MemoryAt(sActing ? sActed - 1 : sActed);
    default:
        return MOVES_NOT;
    }
}

s8 Moving_IsAlive(void)
{
    return gPlaySt.chapterIndex == ARENA_MEMORY_LANE || Moving_Kind() != MOVES_NOT;
}

s8 Moving_IsAflame(void)
{
    return sAflame;
}

/* ------------------------------------------------------------------------------------- what is where, and when */

/* Dry for a turn, wet for two, dry for two, and so on */
static s8 IsWet(int acted)
{
    return (acted + 1) / 2 & 1;
}

/* 0 for the tiles along the wall */
static int RingOf(int x, int y)
{
    int across = x - 1 < gBmMapSize.x - 2 - x ? x - 1 : gBmMapSize.x - 2 - x;
    int down = y - 1 < gBmMapSize.y - 2 - y ? y - 1 : gBmMapSize.y - 2 - y;

    return across < down ? across : down;
}

static s8 IsNext(int kind, int x, int y)
{
    int ground = Floor_GroundAt(x, y);
    int ring;

    switch (kind)
    {
    case MOVES_FIRE:
        return ground == (sActed % 2 == 0 ? GROUND_LANE_1 : GROUND_LANE_2);

    case MOVES_WATER:
        return (ground == GROUND_LOW || ground == GROUND_WATER) && IsWet(sActed) != IsWet(sActed + 1);

    case MOVES_EDGE:
        ring = RingOf(x, y);
        return ring >= 0 && ring < RINGS && FallsAt(ring) == sActed + 1 && Floor_IsOpen(x, y);

    default:
        return FALSE;
    }
}

static void StripeReach(void)
{
    int lionX = 0, lionY = 0;
    int x, y;

    for (y = 0; y < gBmMapSize.y; y++)
        for (x = 0; x < gBmMapSize.x; x++)
            if (gBmMapBaseTiles[y][x] == TILE_LION)
                lionX = x, lionY = y;

    for (y = 0; y < gBmMapSize.y; y++)
        for (x = 0; x < gBmMapSize.x; x++)
            if (RECT_DISTANCE(lionX, lionY, x, y) <= sChain && Floor_IsOpen(x, y))
                gMarkedRows[y] |= 1 << x;
}

/* The turn before Memory Lane is another arena: the part of it that changes. None of it hurts by itself */
bool Memory_Next(int * left, int * top, int * right, int * bottom)
{
    if (gPlaySt.chapterIndex != ARENA_MEMORY_LANE || sActing || MemoryAt(sActed) == MemoryAt(sActed + 1))
        return FALSE;

    *left = MEMORY_LANES;
    *top = 1;
    *right = MEMORY_LANES_END;
    *bottom = gBmMapSize.y - 2;
    return TRUE;
}

/* All of it from the wall in, whatever stood there */
static void LayMemory(int kind)
{
    int x, y;

    if (kind == MOVES_NOT) /* as it is on the cartridge */
        return;

    for (y = 0; y < gBmMapSize.y; y++)
    {
        for (x = 0; x < gBmMapSize.x; x++)
        {
            int ring = RingOf(x, y);
            int tile = TILE_SAND;

            if (ring < 0)
                continue;

            if (kind == MOVES_FIRE && x >= MEMORY_LANES && x <= MEMORY_LANES_END)
                tile = (x - MEMORY_LANES) % 2 == 0 ? TILE_LANE_1 : TILE_LANE_2;

            if (kind == MOVES_EDGE && ring < RINGS && sActed >= FallsAt(ring))
                tile = TILE_HOLE;

            Floor_Becomes(x, y, tile);
        }
    }
}

void Moving_Next(void)
{
    int before = Moving_Kind();
    int kind, x, y;

    sAflame = FALSE;
    sActing = FALSE;
    kind = Moving_Kind();

    if (kind != before) /* Memory Lane is another place now */
    {
        CpuFill16(0, gMarkedRows, sizeof(gMarkedRows));
        Floor_Sweep();
        LayMemory(kind);
    }

    if (kind == MOVES_NOT)
        return;

    for (y = 0; y < gBmMapSize.y; y++)
    {
        gMarkedRows[y] = 0;

        for (x = 0; x < gBmMapSize.x; x++)
            if (IsNext(kind, x, y))
                gMarkedRows[y] |= 1 << x;
    }

    if (kind == MOVES_LION)
        StripeReach();
}

/* The tiles as they are after the floor acted so often. The map from the cartridge has them as they are at first. */
static void Lay(void)
{
    int kind = Moving_Kind();
    int x, y;

    if (gPlaySt.chapterIndex == ARENA_MEMORY_LANE)
    {
        LayMemory(kind);
        return;
    }

    for (y = 0; y < gBmMapSize.y; y++)
    {
        for (x = 0; x < gBmMapSize.x; x++)
        {
            int ground = Floor_GroundAt(x, y);

            if (kind == MOVES_WATER && (ground == GROUND_LOW || ground == GROUND_WATER))
                Floor_Becomes(x, y, IsWet(sActed) ? TILE_WATER : TILE_LOW);

            if (kind == MOVES_EDGE)
            {
                int ring = RingOf(x, y);

                if (ring >= 0 && ring < RINGS && (ground == GROUND_SAND || gBmMapBaseTiles[y][x] == TILE_HOLE))
                    Floor_Becomes(x, y, sActed >= FallsAt(ring) ? TILE_HOLE : TILE_SAND);
            }
        }
    }
}

static void PutOut(void)
{
    int i;

    for (i = 1; i < 0xC0; i++)
    {
        struct Unit * unit = GetUnit(i);

        if (unit == NULL || !UNIT_IS_VALID(unit) || !Floor_IsSoaked(unit))
            continue;

        Trouble_End(unit, TROUBLE_BURNING);
        Fighter_Of(unit)->singed = FALSE;
    }
}

void Moving_Acts(void)
{
    int kind = Moving_Kind();
    int x, y;

    if (kind == MOVES_EDGE)
        for (y = 0; y < gBmMapSize.y; y++)
            for (x = 0; x < gBmMapSize.x; x++)
                if (IS_MARKED(x, y))
                    Trap_Remove(x, y);

    sActed++;
    sActing = TRUE;
    sAflame = kind == MOVES_FIRE;
    Lay();

    if (kind == MOVES_WATER || kind == MOVES_EDGE)
        CpuFill16(0, gMarkedRows, sizeof(gMarkedRows));

    if (kind == MOVES_WATER)
        PutOut();

    if (kind == MOVES_EDGE)
        Sand_LeavesHoles();
}

int Moving_Damage(struct Unit * unit)
{
    switch (Moving_Kind())
    {
    case MOVES_FIRE:
        return Harm_Now(FIRE_DAMAGE);
    case MOVES_LION:
        return Harm_Now(BITE_DAMAGE);
    default: /* all of it */
        return Bar_Covers(unit) ? ALL_OF_IT : unit->curHP;
    }
}

/* ---------------------------------------------------------------------------------------------- as a bout goes */

void Moving_BoutBegins(void * nothing)
{
    sActed = 0;
    sActing = FALSE;
    sChain = LION_REACH;

    if (Moving_Kind() == MOVES_NOT)
        return;

    Lay();
    Moving_Next();
    Floor_DrawAll();
}

/* After switching off. The stripes are remembered, what was laid isn't. */
void Moving_IsLaid(void * nothing)
{
    sAflame = FALSE;
    sActing = FALSE;

    if (!Moving_IsAlive())
        return;

    Lay();
    Floor_DrawAll();
}

/* ------------------------------------------------------------------------------------------------- the water */

s8 Floor_IsSoaked(struct Unit * unit)
{
    return Moving_Kind() == MOVES_WATER && Floor_GroundAt(unit->xPos, unit->yPos) == GROUND_WATER && !Power_Flies(unit)
        && !(UNIT_CATTRIBUTES(unit) & CA_FLYER);
}

s8 Floor_WillSoak(int x, int y)
{
    int ground;

    if (Moving_Kind() != MOVES_WATER || !IsWet(sActed + 1))
        return FALSE;

    ground = Floor_GroundAt(x, y);
    return ground == GROUND_LOW || ground == GROUND_WATER;
}

void Water_ChangesBlow(struct Blow * blow)
{
    if (Floor_IsSoaked(&blow->to->unit))
        blow->damage += SOAKED_DAMAGE;
}

void Water_SeesTrouble(struct Affliction * affliction)
{
    if (affliction->trouble == TROUBLE_BURNING && Floor_IsSoaked(affliction->unit))
        affliction->refused = TRUE;
}

/* ---------------------------------------------------------------------------------------------------- winches */

static s8 IsWinch(int x, int y)
{
    return gBmMapBaseTiles[y][x] == TILE_WINCH;
}

static u8 CanTurn(int most)
{
    int x = gActiveUnit->xPos;
    int y = gActiveUnit->yPos;

    if ((gActiveUnit->state & US_CANTOING) || sChain == most || Moving_Kind() != MOVES_LION)
        return MENU_NOTSHOWN;

    return IsWinch(x + 1, y) || IsWinch(x - 1, y) || IsWinch(x, y + 1) || IsWinch(x, y - 1) ? MENU_ENABLED : MENU_NOTSHOWN;
}

static u8 CanLetOut(const struct MenuItemDef * def, int number)
{
    return CanTurn(LION_REACH_MOST);
}

static u8 CanPullIn(const struct MenuItemDef * def, int number)
{
    return CanTurn(LION_REACH_LEAST);
}

static u8 Turn(int by)
{
    sChain += by;
    Moving_Next();
    Floor_DrawAll();
    RenderBmMap();
    PlaySoundEffect(SONG_B0);
    gActionData.unitActionType = UNIT_ACTION_WAIT;

    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_CLEAR;
}

static u8 LetOut(struct MenuProc * menu, struct MenuItemProc * item)
{
    return Turn(1);
}

static u8 PullIn(struct MenuProc * menu, struct MenuItemProc * item)
{
    return Turn(-1);
}

CONST_DATA struct MenuItemDef gLetOutCommand = {
    "Let out", MSG_LET_OUT, MSG_HELP_LET_OUT, 0, 0x90, CanLetOut, 0, LetOut, 0, 0, 0,
};

CONST_DATA struct MenuItemDef gPullInCommand = {
    "Pull in", MSG_PULL_IN, MSG_HELP_PULL_IN, 0, 0x91, CanPullIn, 0, PullIn, 0, 0, 0,
};

/* --------------------------------------------------------------------------------------- for whoever looks at it */

int Floor_Danger(int x, int y)
{
    if (!IS_MARKED(x, y))
        return DANGER_NONE;

    switch (Moving_Kind())
    {
    case MOVES_WATER: /* that hurts nobody by itself */
        return DANGER_NONE;
    case MOVES_EDGE:
        return DANGER_GONE;
    default:
        return DANGER_HURTS;
    }
}

s8 Floor_IsGone(int x, int y)
{
    return gBmMapBaseTiles[y][x] == TILE_HOLE;
}

static bool IsPartThatChanges(int x, int y)
{
    int left, top, right, bottom;

    return Memory_Next(&left, &top, &right, &bottom) && x >= left && x <= right && y >= top && y <= bottom;
}

int Moving_GroundName(int x, int y)
{
    int kind = Moving_Kind();
    int ground = Floor_GroundAt(x, y);
    int marked = IS_MARKED(x, y);

    if (!marked && IsPartThatChanges(x, y))
        return MSG_GROUND_CHANGES;

    switch (kind)
    {
    case MOVES_FIRE:
        return marked ? MSG_GROUND_BURNS : ground == GROUND_LANE_1 || ground == GROUND_LANE_2 ? MSG_GROUND_LANE : 0;

    case MOVES_WATER:
        if (ground == GROUND_WATER)
            return marked ? MSG_GROUND_DRAINS : MSG_GROUND_WATER;

        return ground != GROUND_LOW ? 0 : marked ? MSG_GROUND_FLOODS : MSG_GROUND_LOW;

    case MOVES_LION:
        if (gBmMapBaseTiles[y][x] == TILE_LION)
            return MSG_GROUND_LION;

        return marked ? MSG_GROUND_BITES : IsWinch(x, y) ? MSG_GROUND_WINCH : 0;

    case MOVES_EDGE:
        return marked ? MSG_GROUND_FALLS : gBmMapBaseTiles[y][x] == TILE_HOLE ? MSG_GROUND_GONE : 0;

    default:
        return 0;
    }
}

int Moving_Rule(void)
{
    static CONST_DATA u16 sRules[] = {
        [MOVES_NOT] = 0,
        [MOVES_FIRE] = MSG_RULE_FIRE_LANES,
        [MOVES_WATER] = MSG_RULE_CISTERN,
        [MOVES_LION] = MSG_RULE_LIONS_CHAIN,
        [MOVES_EDGE] = MSG_RULE_SINKING_FLOOR,
    };

    int rule = Stage_Rule();

    return rule != 0 ? rule : sRules[Moving_Kind()];
}
