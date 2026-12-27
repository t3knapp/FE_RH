/* Chapter 2, "Ladders": both sides of the castle at once, and the gate.
   docs/chapters/02-ladders.md is the design. */

#include "global.h"
#include "bmunit.h"
#include "bmtrick.h"
#include "chapterdata.h"
#include "event.h"
#include "eventinfo.h"
#include "eventcall.h"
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
    FADU(16)
    CAMERA_CAHR(PID_MIREL)
    EVBIT_MODIFY(0)
    TIP(MSG_LADDERS_GOAL)
    ENDA
};

/* On turn 2 the player sees where the ladders will go up. */
static CONST_DATA EventListScr Scene_LaddersSeen[] = {
    CAMERA(LADDER_EAST_X, LADDER_EAST_Y)
    CUMO_AT(LADDER_EAST_X, LADDER_EAST_Y)
    STAL(40)
    CURE
    TIP(MSG_WARN_LADDER_EAST)
    IF_NOT(Ask_WallRepaired, 0)
    CAMERA(LADDER_WEST_X, LADDER_WEST_Y)
    CUMO_AT(LADDER_WEST_X, LADDER_WEST_Y)
    STAL(40)
    CURE
    TIP(MSG_WARN_LADDER_WEST)
LABEL(0)
    ENDA
};

static CONST_DATA EventListScr Scene_LaddersUp[] = {
    CAMERA(LADDER_EAST_X, LADDER_EAST_Y)
    TILECHANGE(CHANGE_LADDER_EAST)
    LOAD1(1, Units_East2)
    ENUN
    STAL(30)
    IF_NOT(Ask_WallRepaired, 0)
    CAMERA(LADDER_WEST_X, LADDER_WEST_Y)
    TILECHANGE(CHANGE_LADDER_WEST)
    LOAD1(1, Units_West2)
    ENUN
    STAL(30)
LABEL(0)
    ENDA
};

static CONST_DATA EventListScr Scene_Horns2[] = {
    CAMERA(BREACH_X, BREACH_Y)
    CUMO_AT(BREACH_X, BREACH_Y)
    STAL(40)
    CURE
    TIP(MSG_WARN_MYRMIDONS)
    ENDA
};

static CONST_DATA EventListScr Scene_Myrmidons[] = {
    CAMERA(BREACH_X, BREACH_Y)
    LOAD1(1, Units_Late2)
    ENUN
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
    TurnEventPlayer(0, Scene_LaddersUp, LADDER_TURN)
    TurnEventPlayer(0, Scene_Horns2, MYRMIDON_TURN - 1)
    TurnEventPlayer(0, Scene_Myrmidons, MYRMIDON_TURN)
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
