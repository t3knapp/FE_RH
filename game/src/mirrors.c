/* The Hall of Mirrors: step into one and out of its pair, and go on with the steps that are left. bosses.h */

#include "bosses.h"
#include "charms.h"
#include "floor.h"
#include "powers.h"
#include "trouble.h"
#include "bm.h"
#include "bmidoten.h"
#include "bmmap.h"
#include "bmmind.h"
#include "bmudisp.h"
#include "bmunit.h"
#include "cp_common.h"
#include "hardware.h"
#include "mu.h"
#include "soundwrapper.h"
#include "uimenu.h"
#include "bmmenu.h"
#include "constants/songs.h"

#define THROUGH 1 /* steps that it takes to go through */

/* What each of ours has walked this turn before they stepped through */
RUN_DATA static u8 sWalked[TEAM_MOST] = { 0 };

SCRATCH_DATA static u8 sSteps = FALSE; /* our active one goes through as soon as the game is done with them */

/* The rival who walks to a mirror to go through, and what the way there costs */
SCRATCH_DATA static struct Unit * sComes = NULL;
SCRATCH_DATA static u8 sComesX = 0;
SCRATCH_DATA static u8 sComesY = 0;
SCRATCH_DATA static u8 sCost = 0;

/* Is_OurPerson says no to everyone in the fixed fights of the tables */
static bool IsOurs(struct Unit * unit)
{
    return UNIT_FACTION(unit) == FACTION_BLUE && unit->index != 0 && unit->index <= TEAM_MOST && !Is_Risen(unit);
}

static bool IsHall(void)
{
    return gPlaySt.chapterIndex == ARENA_HALL_OF_MIRRORS;
}

/* The other mirror with the same frame. FALSE if this is none. */
static bool PairOf(int x, int y, int * pairX, int * pairY)
{
    int ground = Floor_GroundAt(x, y);
    int i, j;

    if (ground != GROUND_MIRROR_1 && ground != GROUND_MIRROR_2)
        return FALSE;

    for (j = 0; j < gBmMapSize.y; j++)
        for (i = 0; i < gBmMapSize.x; i++)
            if ((i != x || j != y) && Floor_GroundAt(i, j) == ground)
            {
                *pairX = i;
                *pairY = j;
                return TRUE;
            }

    return FALSE;
}

static bool CanGoThrough(int x, int y, int * pairX, int * pairY)
{
    return IsHall() && PairOf(x, y, pairX, pairY) && gBmMapUnit[*pairY][*pairX] == 0;
}

static void GoThrough(struct Unit * unit, int x, int y)
{
    unit->xPos = x;
    unit->yPos = y;
    Fighter_Of(unit)->braced = FALSE;
    EndAllMus();
    RefreshEntityBmMaps();
    RefreshUnitSprites();
    SetCursorMapPosition(x, y);
    PlaySoundEffect(SONG_AA);
}

/* ---------------------------------------------------------------- ours */

static u8 CanStep(const struct MenuItemDef * def, int number)
{
    int x, y;

    if ((gActiveUnit->state & US_CANTOING) || !IsOurs(gActiveUnit) || Trouble_IsStuck(gActiveUnit)
        || !CanGoThrough(gActiveUnit->xPos, gActiveUnit->yPos, &x, &y))
        return MENU_NOTSHOWN;

    return MENU_ENABLED;
}

static u8 Step(struct MenuProc * menu, struct MenuItemProc * item)
{
    sSteps = TRUE;
    gActionData.unitActionType = UNIT_ACTION_WAIT;

    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_CLEAR;
}

CONST_DATA struct MenuItemDef gStepCommand = {
    "Step in", MSG_STEP_THROUGH, MSG_HELP_STEP_THROUGH, 0, 0x93, CanStep, 0, Step, 0, 0, 0,
};

/* The player picks them again, as after an encore */
void Mirrors_GoOn(struct GoesOn * ask)
{
    int x, y;
    bool steps = sSteps;

    sSteps = FALSE;

    if (!IsHall() || !IsOurs(ask->unit))
        return;

    if (!steps || !Is_OnSand(ask->unit) || !CanGoThrough(ask->unit->xPos, ask->unit->yPos, &x, &y))
    {
        /* that was their turn. Whoever gets another has all their steps again */
        sWalked[ask->unit->index - 1] = 0;
        return;
    }

    sWalked[ask->unit->index - 1] += gActionData.moveCount + THROUGH;
    ask->unit->state &= ~(US_UNSELECTABLE | US_HAS_MOVED | US_HAS_MOVED_AI);
    GoThrough(ask->unit, x, y);
    ask->isOver = TRUE;
}

void Mirrors_ShortenSteps(struct Steps * steps)
{
    int walked;

    if (!IsHall() || !IsOurs(steps->unit))
        return;

    walked = sWalked[steps->unit->index - 1];
    steps->movement = steps->movement > walked ? steps->movement - walked : 0;
}

void Mirrors_Forget(void * nothing)
{
    CpuFill16(0, sWalked, sizeof(sWalked));
    sSteps = FALSE;
    sComes = NULL;
}

/* ---------------------------------------------------------------- theirs */

/* Told while a rival looks for a way to someone out of reach: gBmMapMovement has where they can go, and gBmMapRange how
   far it is from there. A mirror is worth it if they are nearer behind it than they could walk. After BestAttack it means
   nothing, and nobody listens to it there. */
void Mirrors_Tempt(struct Errand * errand)
{
    int x, y, nearest;

    sComes = NULL;

    if (errand->found || !IsHall() || Trouble_IsStuck(errand->unit))
        return;

    nearest = MAP_MOVEMENT_EXTENDED + 1;

    for (y = 0; y < gBmMapSize.y; y++)
        for (x = 0; x < gBmMapSize.x; x++)
            if (Rival_CanStopAt(errand->unit, x, y) && gBmMapRange[y][x] < nearest)
                nearest = gBmMapRange[y][x];

    for (y = 0; y < gBmMapSize.y; y++)
    {
        for (x = 0; x < gBmMapSize.x; x++)
        {
            int outX, outY, cost, left, far;

            if (!Rival_CanStopAt(errand->unit, x, y) || !CanGoThrough(x, y, &outX, &outY))
                continue;

            cost = gBmMapMovement[y][x] + THROUGH;
            left = Rival_StepsLeft(errand->unit) - cost;

            if (left < 0 && x == errand->unit->xPos && y == errand->unit->yPos)
                continue; /* every time through costs a step, so nobody goes back and forth without end */

            far = gBmMapRange[outY][outX] - (left > 0 ? left : 0);

            if (far < 0)
                far = 0;

            if (far >= nearest)
                continue;

            nearest = far;
            sComes = errand->unit;
            sComesX = x;
            sComesY = y;
            sCost = cost;
            errand->found = TRUE;
            errand->x = x;
            errand->y = y;
        }
    }
}

/* They stood on it already */
void Mirrors_SeeStay(struct Stays * stays)
{
    int x, y;

    if (!IsHall() || sComes != stays->unit)
        return;

    sComes = NULL;

    if (stays->unit->xPos != sComesX || stays->unit->yPos != sComesY || !CanGoThrough(sComesX, sComesY, &x, &y))
        return;

    GoThrough(stays->unit, x, y);
    Rival_Spends(sCost);
    stays->moved = TRUE;
}

void Mirrors_SeeMoveEnd(ProcPtr proc)
{
    struct Unit * unit = gActiveUnit;
    int x, y;

    if (!IsHall() || UNIT_FACTION(unit) != FACTION_RED || sComes != unit)
        return;

    sComes = NULL;

    if (gActionData.unitActionType == UNIT_ACTION_COMBAT || !Is_OnSand(unit) || Trouble_IsStuck(unit)
        || unit->xPos != sComesX || unit->yPos != sComesY || !CanGoThrough(unit->xPos, unit->yPos, &x, &y))
        return;

    GoThrough(unit, x, y);
    gAiDecision.xMove = x; /* the game puts them there once more */
    gAiDecision.yMove = y;
    Rival_GoesAgain(sCost);
}
