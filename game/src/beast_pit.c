/* The Beast Pit: two beasts at first, two more on turn 3 and the last two on turn 5. And the Butcher's Yard, where
   meat hangs that one can cut down. bosses.h */

#include "bosses.h"
#include "beasts.h"
#include "builds.h"
#include "crowd.h"
#include "floor.h"
#include "powers.h"
#include "road.h"
#include "trouble.h"
#include "bm.h"
#include "bmmap.h"
#include "bmmind.h"
#include "bmudisp.h"
#include "hardware.h"
#include "soundwrapper.h"
#include "uimenu.h"
#include "bmmenu.h"
#include "constants/songs.h"

enum
{
    MEAT_NONE,
    MEAT_HANGS,
    MEAT_LIES, /* bait */
    MEAT_EATEN,
};

struct Meat
{
    u8 x : 4;
    u8 y : 4;
    u8 state;
};

struct Pit
{
    u8 came;            /* how many of them, so far */
    u8 who[PIT_BEASTS]; /* by the place of the game's red units: who of the list got it last */
    struct Meat meat[MEATS];
};

RUN_DATA static struct Pit sPit = { 0 };

static bool IsPit(void)
{
    return gPlaySt.chapterIndex == ARENA_BUTCHERS_YARD;
}

/* ---------------------------------------------------------------- who comes when */

bool Pit_Waits(int place)
{
    return IsPit() && place >= PIT_PAIR;
}

int Pit_WhoIsAt(int place)
{
    return IsPit() && place < PIT_BEASTS ? sPit.who[place] : place;
}

static int TurnOf(int place)
{
    return place < 2 * PIT_PAIR ? PIT_SECOND_TURN : PIT_LAST_TURN;
}

/* Each has a gate: their place among the arena's starts, as Run_FillArena counts them */
static const u8 * GateOf(int place)
{
    const struct Starts * starts = gStarts;

    while (starts->arena != gPlaySt.chapterIndex)
        starts++;

    return starts->red[place < START_IN_FRONT ? place : place + 1];
}

s8 Gate_Rattles(int x, int y)
{
    int i;

    if (!IsPit())
        return FALSE;

    for (i = sPit.came; i < sPit.came + PIT_PAIR && i < PIT_BEASTS; i++)
        if (TurnOf(i) == gPlaySt.chapterTurnNumber + 1 && GateOf(i)[0] == x && GateOf(i)[1] == y)
            return TRUE;

    return FALSE;
}

/* As new: whoever had this place before may have left something behind */
static void ComesOut(int place)
{
    struct Spawn spawn;
    struct Unit * unit;
    int x = GateOf(place)[0];
    int y = GateOf(place)[1];

    if (!Bout_Rival(place, &spawn) || !Floor_FreeNear(&x, &y))
        return;

    spawn.x = x;
    spawn.y = y;
    unit = Bout_Spawn(&spawn);

    if (unit == NULL)
        return;

    sPit.who[(unit->index & 0x3F) - 1] = place;
    CpuFill16(0, Fighter_Of(unit), sizeof(struct Fighter));
    STRUCK(unit) = 0;
    RefreshEntityBmMaps(); /* the next one asks who stands where */
}

static bool AnyoneStands(void)
{
    int i;

    for (i = FACTION_RED + 1; i <= FACTION_RED + MOST_FIGHTERS; i++)
        if (Is_OnSand(GetUnit(i)))
            return TRUE;

    return FALSE;
}

void Pit_SideBegins(u8 * side)
{
    int i;

    if (!IsPit() || *side != FACTION_BLUE)
        return;

    /* Nobody was there to attack, so the crowd can't blame us */
    if (!AnyoneStands())
        gCrowd.attacked = TRUE;

    if (sPit.came < PIT_BEASTS && gPlaySt.chapterTurnNumber >= TurnOf(sPit.came))
    {
        for (i = 0; i < PIT_PAIR; i++)
            ComesOut(sPit.came + i);

        sPit.came += PIT_PAIR;
        RefreshUnitSprites();
        News_Say(NULL, MSG_GATES_OPEN, 0);
    }

    Floor_DrawAll();
    RenderBmMap();
}

void Pit_HasMore(u8 * more)
{
    if (IsPit() && sPit.came < PIT_BEASTS)
        *more = TRUE;
}

/* ---------------------------------------------------------------- the meat */

static void DrawMeat(void)
{
    static CONST_DATA u16 sLooks[] = { TILE_SAND, TILE_MEAT, TILE_BAIT, TILE_SAND };
    int i;

    for (i = 0; i < MEATS; i++)
        if (sPit.meat[i].state != MEAT_NONE)
            Floor_Becomes(sPit.meat[i].x, sPit.meat[i].y, sLooks[sPit.meat[i].state]);
}

void Pit_BoutBegins(void * nothing)
{
    int x, y, i, found = 0;

    CpuFill16(0, &sPit, sizeof(sPit));

    if (!IsPit())
        return;

    sPit.came = PIT_PAIR;
    for (i = 0; i < PIT_PAIR; i++)
        sPit.who[i] = i;

    for (y = 0; y < gBmMapSize.y; y++)
        for (x = 0; x < gBmMapSize.x; x++)
            if (gBmMapBaseTiles[y][x] == TILE_MEAT && found < MEATS)
            {
                sPit.meat[found].x = x;
                sPit.meat[found].y = y;
                sPit.meat[found].state = MEAT_HANGS;
                found++;
            }
}

/* The map was read from the cartridge again */
void Pit_IsLaid(void * nothing)
{
    if (IsPit())
        DrawMeat();
}

static struct Meat * HangsBeside(struct Unit * unit)
{
    int i;

    for (i = 0; i < MEATS && IsPit(); i++)
        if (sPit.meat[i].state == MEAT_HANGS
            && RECT_DISTANCE(unit->xPos, unit->yPos, sPit.meat[i].x, sPit.meat[i].y) == 1)
            return &sPit.meat[i];

    return NULL;
}

static u8 CanCut(const struct MenuItemDef * def, int number)
{
    return (gActiveUnit->state & US_CANTOING) || HangsBeside(gActiveUnit) == NULL ? MENU_NOTSHOWN : MENU_ENABLED;
}

static u8 Cut(struct MenuProc * menu, struct MenuItemProc * item)
{
    HangsBeside(gActiveUnit)->state = MEAT_LIES;
    DrawMeat();
    RenderBmMap();
    PlaySoundEffect(SONG_B0);
    gActionData.unitActionType = UNIT_ACTION_WAIT;

    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_CLEAR;
}

CONST_DATA struct MenuItemDef gCutCommand = {
    "Cut", MSG_CUT, MSG_HELP_CUT, 0, 0x92, CanCut, 0, Cut, 0, 0, 0,
};

/* Every beast goes for the nearest bait, and thinks of nothing else */
void Pit_Tempts(struct Errand * errand)
{
    int nearest = 0;
    int i, x, y;

    if (!IsPit() || !Is_Beast(errand->unit))
        return;

    for (i = 0; i < MEATS; i++)
    {
        if (sPit.meat[i].state != MEAT_LIES)
            continue;

        for (y = 0; y < gBmMapSize.y; y++)
        {
            for (x = 0; x < gBmMapSize.x; x++)
            {
                int far;

                if (!Rival_CanStopAt(errand->unit, x, y))
                    continue;

                /* and among tiles as near, the one with the shortest way */
                far = RECT_DISTANCE(x, y, sPit.meat[i].x, sPit.meat[i].y) * 256 + gBmMapMovement[y][x];

                if (nearest != 0 && far >= nearest)
                    continue;

                nearest = far;
                errand->found = errand->first = errand->busy = TRUE;
                errand->x = x;
                errand->y = y;
            }
        }
    }
}

/* Once they have all moved, bait with a beast beside it is gone */
void Pit_RivalsDone(ProcPtr proc)
{
    bool any = FALSE;
    int i, id;

    for (i = 0; i < MEATS && IsPit(); i++)
    {
        if (sPit.meat[i].state != MEAT_LIES)
            continue;

        for (id = FACTION_RED + 1; id <= FACTION_RED + MOST_FIGHTERS; id++)
        {
            struct Unit * unit = GetUnit(id);

            if (Is_OnSand(unit) && Is_Beast(unit)
                && RECT_DISTANCE(unit->xPos, unit->yPos, sPit.meat[i].x, sPit.meat[i].y) == 1)
            {
                sPit.meat[i].state = MEAT_EATEN;
                any = TRUE;
            }
        }
    }

    if (!any)
        return;

    DrawMeat();
    RenderBmMap();
    PlaySoundEffect(SONG_B1);
}

/* ---------------------------------------------------------------- who they are in a run */

/* Health, attack with the claws counted, skill, speed, defense, resistance: beasts of the third bout, from beasts.py */
struct Look
{
    u8 person, job;
    u8 stats[6];
};

static CONST_DATA struct Look sBeasts[] = {
    { PID_PIT_HOUND, JOB_HOUND, { 21, 16, 6, 10, 3, 2 } },
    { PID_PIT_SPIDER, JOB_SPIDER, { 24, 16, 3, 6, 5, 2 } },
    { PID_PIT_DEAD, JOB_DEAD_ONE, { 30, 18, 3, 3, 3, 3 } },
    { PID_PIT_BONES, JOB_BONES, { 22, 16, 3, 7, 8, 2 } },
    { PID_PIT_EYE, JOB_EYE, { 20, 17, 3, 6, 3, 7 } },
    { PID_PIT_WINGED, JOB_WINGED, { 22, 16, 3, 8, 5, 2 } }, /* the last two, always */
    { PID_PIT_HORNED, JOB_HORNED, { 26, 18, 4, 6, 3, 2 } },
};

#define EARLY 5 /* any of the first ones, but never the same twice */
#define CLAWS_MIGHT 7

static int Scaled(int n, int strength)
{
    return (n * strength + 50) / 100;
}

void Pit_Musters(struct Muster * muster)
{
    u8 order[ARRAY_COUNT(sBeasts)];
    struct Dice dice;
    int i, k;

    if (muster->stop.boss != BOSS_BEAST_PIT)
        return;

    for (i = 0; i < ARRAY_COUNT(order); i++)
        order[i] = i;

    Dice_Start(&dice, ROLL_TEAM, muster->bout * STOPS + muster->place);

    for (i = EARLY - 1; i > 0; i--)
    {
        int j = Dice_Roll(&dice, i + 1);
        u8 kept = order[i];

        order[i] = order[j];
        order[j] = kept;
    }

    order[4] = EARLY;
    order[5] = EARLY + 1;
    muster->count = PIT_BEASTS;

    for (i = 0; i < PIT_BEASTS; i++)
    {
        const struct Look * look = &sBeasts[order[i]];
        struct Spawn * spawn = &muster->rivals[i];

        CpuFill16(0, spawn, sizeof(*spawn));
        spawn->faction = FACTION_RED;
        spawn->person = look->person;
        spawn->job = look->job;
        spawn->level = muster->bout;

        for (k = 0; k < 6; k++)
            spawn->stats[k] = Scaled(look->stats[k], muster->strength);

        spawn->stats[0] = STURDY_HEALTH(spawn->stats[0]);
        spawn->stats[1] = STURDY_ATTACK(spawn->stats[1]) - CLAWS_MIGHT;
    }
}
