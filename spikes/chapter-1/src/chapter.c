/* Chapter 1, "The Vanguard": who appears, what they want, and what happens when.
   Numbers come from tuning.toml and words from text.txt, through generated.h. */

#include "global.h"
#include "bmunit.h"
#include "bmtrick.h"
#include "bmmap.h"
#include "chapterdata.h"
#include "cp_script.h"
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

#include "units.inc"

/* Enemy plans. The first number in an enemy's ai is how it fights (7: anyone in reach
   except Mirel), the second is where it goes. */

CONST_DATA struct AiScr AiPlan_Throne[] = {
    AI_MOVE_TOWARDS(THRONE_X, THRONE_Y),
    AI_GOTO_START,
};

CONST_DATA struct AiScr AiPlan_Infirmary[] = {
    AI_MOVE_TOWARDS(INFIRMARY_X, INFIRMARY_Y),
    AI_GOTO_START,
};

/* What the map looks like after something breaks or opens. */

CONST_DATA u16 Tiles_Rubble[] = { TILE_RUBBLE };
CONST_DATA u16 Tiles_ChestOpen[] = { TILE_CHEST_OPEN };

CONST_DATA struct MapChange Chapter_MapChanges[] = {
    { 0, GATE_X,     GATE_Y, 1, 1, Tiles_Rubble },
    { 1, GATE_X + 1, GATE_Y, 1, 1, Tiles_Rubble },
    { CHANGE_SALVAGE, SALVAGE_X, SALVAGE_Y, 1, 1, Tiles_ChestOpen },
    { CHANGE_BOW,     BOW_X,     BOW_Y,     1, 1, Tiles_ChestOpen },
    { -1 },
};

CONST_DATA u8 Chapter_NoTraps[] = { TRAP_NONE, 0 };

#define TIP(msg) \
    TUTORIALTEXTBOXSTART \
    SVAL(EVT_SLOT_B, 0xffffffff) \
    TEXTSHOW(msg) \
    TEXTEND \
    REMA

#define IF_NOT(func, label) \
    ASMC(func) \
    BEQ(label, EVT_SLOT_C, EVT_SLOT_0)

CONST_DATA EventListScr Scene_Opening[] = {
    LOAD1(1, Units_Player)
    ENUN
    LOAD1(1, Units_Resident)
    ENUN
    LOAD1(1, Units_Enemy)
    ENUN
    SVAL(EVT_SLOT_1, JOSS_START_HEALTH)
    SET_HP(PID_JOSS)
    FADU(16)
    CAMERA_CAHR(PID_JOSS)
    FlashCursor(PID_JOSS, 40)
    MUSC(SONG_TREASURED_MEMORIES)
    Text(MSG_SCENE_HEAL)
    SVAL(EVT_SLOT_1, JOSS_HEALTH)
    SET_HP(PID_JOSS)
    CAMERA_CAHR(PID_TAMSIN)
    TIP(MSG_TIP_GOAL)
    ENDA
};

CONST_DATA EventListScr Scene_Turn2[] = {
    CAMERA(GAP_X, GAP_Y)
    CUMO_AT(GAP_X, GAP_Y)
    STAL(40)
    CURE
    TIP(MSG_TIP_GAPS)
    CAMERA_CAHR(PID_ODO)
    TIP(MSG_TIP_GATE)
    ENDA
};

CONST_DATA EventListScr Scene_Horns[] = {
    CAMERA(BREACH_X, BREACH_Y)
    CUMO_AT(BREACH_X, BREACH_Y)
    STAL(40)
    CURE
    TIP(MSG_WARN_HORNS)
    ENDA
};

CONST_DATA EventListScr Scene_LateSoldiers[] = {
    CAMERA(BREACH_X, BREACH_Y)
    LOAD1(1, Units_Late)
    ENUN
    STAL(30)
    ENDA
};

CONST_DATA EventListScr Scene_CaptainRides[] = {
    CHECK_ALIVE(PID_CAPTAIN)
    BEQ(0, EVT_SLOT_C, EVT_SLOT_0)
    SVAL(EVT_SLOT_1, AI_FIGHT + (AI_PLAN_GATE << 8))
    CHAI(PID_CAPTAIN)
    CAMERA_CAHR(PID_CAPTAIN)
    FlashCursor(PID_CAPTAIN, 40)
    TIP(MSG_WARN_CAPTAIN)
LABEL(0)
    ENDA
};

CONST_DATA EventListScr Scene_Sacked[] = {
    SVAL(EVT_SLOT_1, AI_FIGHT + (AI_PLAN_THRONE << 8))
    CHAI(PID_RAIDER)
    TIP(MSG_SACKED)
    ENDA
};

CONST_DATA EventListScr Scene_ThroneLost[] = {
    TIP(MSG_THRONE_LOST)
    CALL(EventScr_GameOver)
    ENDA
};

CONST_DATA EventListScr Scene_CacheSalvage[] = {
    TILECHANGE(CHANGE_SALVAGE)
    TIP(MSG_CACHE_SALVAGE)
    ENDA
};

CONST_DATA EventListScr Scene_CacheBow[] = {
    TILECHANGE(CHANGE_BOW)
    TIP(MSG_CACHE_BOW)
    SVAL(EVT_SLOT_3, ITEM_BOW_IRON)
    GIVEITEMTO(-1)
    ENDA
};

CONST_DATA EventListScr Scene_Ending[] = {
    MUSC(SONG_VICTORY)
    TIP(MSG_ENDING)
    IF_NOT(Ask_GateStands, 0)
    TIP(MSG_END_GATE)
LABEL(0)
    IF_NOT(Ask_CacheOpened, 1)
    TIP(MSG_END_CACHE)
LABEL(1)
    IF_NOT(Ask_Sacked, 2)
    TIP(MSG_END_SACKED)
LABEL(2)
    TIP(MSG_END_THANKS)
    FADI(16)
    MNTS(0)
    ENDA
};

/* Runs when a check written in C says yes. */
#define WHEN(flag, scene, func) \
    _EvtParams2(EVT_LIST_CMD_E, (flag)), (EventListScr)(scene), (EventListScr)(func),

CONST_DATA EventListScr When_Turn[] = {
    TurnEventPlayer(0, Scene_Turn2, 2)
    TurnEventPlayer(0, Scene_Horns, REINFORCEMENT_TURN - 1)
    TurnEventPlayer(0, Scene_LateSoldiers, REINFORCEMENT_TURN)
    TurnEventPlayer(0, Scene_CaptainRides, CAPTAIN_TURN)
    TurnEventPlayer(EVFLAG_WIN, Scene_Ending, HOLD_TURNS + 1)
    END_MAIN
};

CONST_DATA EventListScr When_Location[] = {
    House(FLAG_SALVAGE, Scene_CacheSalvage, SALVAGE_X, SALVAGE_Y)
    House(FLAG_BOW, Scene_CacheBow, BOW_X, BOW_Y)
    END_MAIN
};

CONST_DATA EventListScr When_Misc[] = {
    WHEN(0, Scene_ThroneLost, Check_ThroneTaken)
    WHEN(FLAG_SACKED, Scene_Sacked, Check_InfirmaryReached)
    END_MAIN
};

CONST_DATA EventListScr When_Never[] = { END_MAIN };
CONST_DATA EventListScr * NoTutorial[] = { NULL };

CONST_DATA struct ChapterEventGroup Chapter_Events = {
    .turnBasedEvents = When_Turn,
    .characterBasedEvents = When_Never,
    .locationBasedEvents = When_Location,
    .miscBasedEvents = When_Misc,
    .specialEventsWhenUnitSelected = When_Never,
    .specialEventsWhenDestSelected = When_Never,
    .specialEventsAfterUnitMoved = When_Never,
    .tutorialEvents = NoTutorial,
    .traps = Chapter_NoTraps,
    .extraTrapsInHard = Chapter_NoTraps,
    .playerUnitsInNormal = Units_Player,
    .playerUnitsInHard = Units_Player,
    .beginningSceneEvents = Scene_Opening,
    .endingSceneEvents = Scene_Ending,
};
