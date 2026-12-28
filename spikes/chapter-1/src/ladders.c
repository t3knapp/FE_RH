/* Chapter 2, "Ladders": both sides of the castle at once, and the gate.
   docs/chapters/02-ladders.md is the design. */

#include "global.h"
#include "bm.h"
#include "bmmap.h"
#include "bmmind.h"
#include "bmudisp.h"
#include "bmunit.h"
#include "bmtrick.h"
#include "chapterdata.h"
#include "event.h"
#include "eventinfo.h"
#include "eventcall.h"
#include "uimenu.h"
#include "EAstdlib.h"
#include "constants/characters.h"
#include "constants/classes.h"
#include "constants/items.h"
#include "constants/songs.h"
#include "constants/event-flags.h"

#include "generated.h"
#include "chapter.h"
#include "events.h"

#include "units2.inc"

static CONST_DATA EventListScr Scene_Opening2[] = {
    EVBIT_MODIFY(1) /* Start would skip the evening's own fades */
    LOAD1(1, Units_Resident2)
    ENUN
    ASMC(Do_RemoveTheDead)
    CAMERA_CAHR(PID_MIREL)
    FADU(16)
    MUSC(SONG_TREASURED_MEMORIES)
    TIP(MSG_SCOUT)
    ASMC(Do_Evening)
    FADI(16)
    ASMC(Do_RestoreCastle)
    LOAD1(1, Units_Player2)
    ENUN
    ASMC(Do_RestorePeople)
    LOAD1(1, Units_Enemy2)
    ENUN
    IF_NOT(Ask_CaptainLives, 0)
    LOAD1(1, Units_Captain2)
    ENUN
LABEL(0)
    IF_NOT(Ask_WallRepaired, 1)
    GOTO(2)
LABEL(1)
    LOAD1(1, Units_Breach2)
    ENUN
LABEL(2)
    ASMC(Do_WearLoot)
    FADU(16)
    CAMERA_CAHR(PID_MIREL)
    EVBIT_MODIFY(0)
    TIP(MSG_LADDERS_GOAL)
    TIP(MSG_TIP_TOPPLE)
    ENDA
};

/* The ladders. Flags hold how many more turns a toppled one stays down, and how many enemies came. */

static const struct Ladder
{
    u8 x, y, outside;
    u8 change, flag, sentFlag;
    const struct UnitDefinition * climbers; /* one for each turn from LADDER_TURN on */
} sLadders[] = {
    { LADDER_WEST_X, LADDER_WEST_Y, LADDER_WEST_X - 1, CHANGE_LADDER_WEST, FLAG_LADDER_WEST, FLAG_SENT_WEST, Units_West2 },
    { LADDER_EAST_X, LADDER_EAST_Y, LADDER_EAST_X + 1, CHANGE_LADDER_EAST, FLAG_LADDER_EAST, FLAG_SENT_EAST, Units_East2 },
};

enum { WEST, EAST };

enum { DOWN_BITS = 2, SENT_BITS = 3 };

static int ReadFlags(int first, int bits)
{
    int i, value = 0;

    for (i = 0; i < bits; i++)
        if (CheckFlag(first + i))
            value |= 1 << i;

    return value;
}

static void WriteFlags(int first, int bits, int value)
{
    int i;

    for (i = 0; i < bits; i++)
    {
        if (value >> i & 1)
            SetFlag(first + i);
        else
            ClearFlag(first + i);
    }
}

static void ShowMap(void)
{
    RefreshTerrainBmMap();
    UpdateRoofedUnits();
    RenderBmMap();
}

static void CountDown(const struct Ladder * ladder)
{
    int turns = ReadFlags(ladder->flag, DOWN_BITS);

    if (turns > 0)
        WriteFlags(ladder->flag, DOWN_BITS, turns - 1);

    gEventSlots[EVT_SLOT_C] = turns <= 1;
}

/* One enemy appears at the foot of the ladder, beside anyone still waiting there. */
static bool SendClimber(const struct Ladder * ladder, const struct UnitDefinition * climber)
{
    static const s8 sBeside[] = { 0, -1, 1, -2, 2 };
    enum { SIZE = sizeof(struct UnitDefinition) / 4 };
    struct UnitDefinition next[2];
    int i;

    /* A list of one. The compiler would copy these with functions the game does not have. */
    for (i = 0; i < SIZE; i++)
    {
        ((u32 *) &next[0])[i] = ((const u32 *) climber)[i];
        ((u32 *) &next[1])[i] = 0;
    }

    for (i = 0; i < ARRAY_COUNT(sBeside); i++)
    {
        if (gBmMapUnit[ladder->y + sBeside[i]][ladder->outside] != 0)
            continue;

        next[0].xPosition = ladder->outside;
        next[0].yPosition = ladder->y + sBeside[i];
        LoadUnits(next);
        Do_WearLoot();
        RefreshEntityBmMaps();
        RefreshUnitSprites();
        return TRUE;
    }

    return FALSE;
}

/* One is due each turn. Whoever could not come while the ladder was down comes now too. */
static void SendClimbers(const struct Ladder * ladder)
{
    int sent = ReadFlags(ladder->sentFlag, SENT_BITS);

    while (sent <= gPlaySt.chapterTurnNumber - LADDER_TURN && ladder->climbers[sent].charIndex != 0
        && SendClimber(ladder, &ladder->climbers[sent]))
        sent++;

    WriteFlags(ladder->sentFlag, SENT_BITS, sent);
}

static void RaiseLadder(const struct Ladder * ladder)
{
    if (IsMapChangeEnabled(ladder->change))
        return;

    ApplyMapChangesById(ladder->change);
    EnableMapChange(ladder->change);
    ShowMap();
}

static void Ask_WestComes(void)
{
    CountDown(&sLadders[WEST]);
}

static void Ask_EastComes(void)
{
    CountDown(&sLadders[EAST]);
}

static void Do_WestComes(void)
{
    if (Siege_Get(SIEGE_WALL)) /* without a wall they walk in */
        RaiseLadder(&sLadders[WEST]);

    SendClimbers(&sLadders[WEST]);
}

static void Do_EastComes(void)
{
    RaiseLadder(&sLadders[EAST]);
    SendClimbers(&sLadders[EAST]);
}

/* A ladder that is up, with nobody on it, beside the unit. */
static const struct Ladder * GetLadderBeside(struct Unit * unit)
{
    int i;

    for (i = 0; i < ARRAY_COUNT(sLadders); i++)
    {
        const struct Ladder * ladder = &sLadders[i];

        if (ABS(unit->xPos - ladder->x) + ABS(unit->yPos - ladder->y) == 1
            && IsMapChangeEnabled(ladder->change) && gBmMapUnit[ladder->y][ladder->x] == 0)
            return ladder;
    }

    return NULL;
}

u8 Topple_IsAvailable(const struct MenuItemDef * def, int number)
{
    if (gPlaySt.chapterIndex != 1 || (gActiveUnit->state & US_HAS_MOVED) || GetLadderBeside(gActiveUnit) == NULL)
        return MENU_NOTSHOWN;

    return MENU_ENABLED;
}

u8 Topple_OnSelect(struct MenuProc * menu, struct MenuItemProc * item)
{
    const struct Ladder * ladder = GetLadderBeside(gActiveUnit);

    RevertMapChange(ladder->change);
    DisableMapChange(ladder->change);

    /* That brought back the map as it was drawn, with the breach. */
    if (ladder == &sLadders[WEST])
        ApplyMapChangesById(CHANGE_WALL);

    ShowMap();
    WriteFlags(ladder->flag, DOWN_BITS, LADDER_DOWN_TURNS);

    gActionData.unitActionType = UNIT_ACTION_WAIT;
    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6A | MENU_ACT_CLEAR;
}

/* build.py puts this right after Patch. */
CONST_DATA struct MenuItemDef Topple_MenuItem = {
    " Topple", 0, MSG_TOPPLE_HELP, 0, 0x6B, Topple_IsAvailable, 0, Topple_OnSelect, 0, 0, 0,
};

/* On turn 2 the player sees where the ladders will go up. */
static CONST_DATA EventListScr Scene_LaddersSeen[] = {
    CAMERA(LADDER_EAST_X, LADDER_EAST_Y)
    CUMO_AT(LADDER_EAST_X, LADDER_EAST_Y)
    STAL(40)
    CURE
    TIP(MSG_WARN_LADDER_EAST)
    CAMERA(LADDER_WEST_X, LADDER_WEST_Y)
    CUMO_AT(LADDER_WEST_X, LADDER_WEST_Y)
    STAL(40)
    CURE
    IF_NOT(Ask_WallRepaired, 0)
    TIP(MSG_WARN_LADDER_WEST)
    GOTO(1)
LABEL(0)
    TIP(MSG_WARN_BREACH)
LABEL(1)
    ENDA
};

/* Every turn from LADDER_TURN on. */
static CONST_DATA EventListScr Scene_TheyClimb[] = {
    IF_NOT(Ask_EastComes, 0)
    CAMERA(LADDER_EAST_X, LADDER_EAST_Y)
    ASMC(Do_EastComes)
    STAL(30)
LABEL(0)
    IF_NOT(Ask_WestComes, 1)
    CAMERA(LADDER_WEST_X, LADDER_WEST_Y)
    ASMC(Do_WestComes)
    STAL(30)
LABEL(1)
    ENDA
};

static CONST_DATA EventListScr Scene_SouthSeen[] = {
    CAMERA(GATE_X, GATE_Y + 4)
    TIP(MSG_WARN_SOUTH)
    ENDA
};

static CONST_DATA EventListScr Scene_South[] = {
    CAMERA(GATE_X, GATE_Y + 4)
    LOAD1(1, Units_South2)
    ENUN
    ASMC(Do_WearLoot)
    STAL(30)
    ENDA
};

static CONST_DATA EventListScr Scene_Ending2[] = {
    IF_NOT(Ask_ThroneTaken, 3)
    CALL(Scene_ThroneLost)
LABEL(3)
    MUSC(SONG_VICTORY)
    TIP(MSG_LADDERS_WON)
    IF_NOT(Ask_GateStands, 0)
    TIP(MSG_LADDERS_GATE)
LABEL(0)
    TIP(MSG_END_THANKS)
    FADI(16)
    ASMC(Do_ForgetSuspend)
    MNTS(0)
    ENDA
};

static CONST_DATA EventListScr When_Turn2[] = {
    TurnEventPlayer(0, Scene_LaddersSeen, LADDER_TURN - 1)
    TurnEventPlayer_(0, Scene_TheyClimb, LADDER_TURN, LADDERS_HOLD_TURNS - LADDER_TURN + 1)
    TurnEventPlayer(0, Scene_SouthSeen, SOUTH_TURN - 1)
    TurnEventPlayer(0, Scene_South, SOUTH_TURN)
    TurnEventPlayer(EVFLAG_WIN, Scene_Ending2, LADDERS_HOLD_TURNS + 1)
    END_MAIN
};

static CONST_DATA EventListScr When_Misc2[] = {
    WHEN(0, Scene_ThroneLost, Check_ThroneTaken)
    END_MAIN
};

CONST_DATA struct ChapterEventGroup Ladders_Events = {
    .turnBasedEvents = When_Turn2,
    .characterBasedEvents = When_Talking,
    .locationBasedEvents = When_Location,
    .miscBasedEvents = When_Misc2,
    .specialEventsWhenUnitSelected = When_Never,
    .specialEventsWhenDestSelected = When_Never,
    .specialEventsAfterUnitMoved = When_Never,
    .tutorialEvents = NoTutorial,
    .traps = Chapter_NoTraps,
    .extraTrapsInHard = Chapter_NoTraps,
    .playerUnitsInNormal = Units_Player2,
    .playerUnitsInHard = Units_Player2,
    .beginningSceneEvents = Scene_Opening2,
    .endingSceneEvents = Scene_Ending2,
};
