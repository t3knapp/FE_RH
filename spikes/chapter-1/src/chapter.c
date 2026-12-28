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
#include "events.h"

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

/* What the map looks like after something breaks, opens or is built. Both chapters use these. */

CONST_DATA u16 Tiles_Rubble[] = { TILE_RUBBLE };
CONST_DATA u16 Tiles_ChestOpen[] = { TILE_CHEST_OPEN };
CONST_DATA u16 Tiles_Ladder[] = { TILE_LADDER };
CONST_DATA u16 Tiles_Wall[] = { TILES_WALL };
CONST_DATA u16 Tiles_Barricade[] = { TILE_BARRICADE };
CONST_DATA u16 Tiles_StairsLeft[] = { TILE_STAIRS_LEFT };
CONST_DATA u16 Tiles_StairsRight[] = { TILE_STAIRS_RIGHT };

CONST_DATA struct MapChange Chapter_MapChanges[] = {
    { 0, GATE_X,     GATE_Y, 1, 1, Tiles_Rubble },
    { 1, GATE_X + 1, GATE_Y, 1, 1, Tiles_Rubble },
    { CHANGE_SALVAGE, SALVAGE_X, SALVAGE_Y, 1, 1, Tiles_ChestOpen },
    { CHANGE_BOW,     BOW_X,     BOW_Y,     1, 1, Tiles_ChestOpen },
    { CHANGE_STORES,  STORES_X,  STORES_Y,  1, 1, Tiles_ChestOpen },
    { CHANGE_WALL, WALL_X, WALL_Y, WALL_WIDE, WALL_HIGH, Tiles_Wall },
    { CHANGE_LADDER_WEST, LADDER_WEST_X, LADDER_WEST_Y, 1, 1, Tiles_Ladder },
    { CHANGE_LADDER_EAST, LADDER_EAST_X, LADDER_EAST_Y, 1, 1, Tiles_Ladder },
    { CHANGE_BARRICADE + 0, BREACH_X, BREACH_Y - 1, 1, 1, Tiles_Barricade },
    { CHANGE_BARRICADE + 1, BREACH_X, BREACH_Y + 1, 1, 1, Tiles_Barricade },
    { CHANGE_BARRICADE + 2, STAIRS_X,     STAIRS_Y, 1, 1, Tiles_Barricade },
    { CHANGE_BARRICADE + 3, STAIRS_X + 2, STAIRS_Y, 1, 1, Tiles_Barricade },
    /* Last, because the game breaks a wall with the last change that covers it. */
    { CHANGE_BROKEN + 0, BREACH_X, BREACH_Y - 1, 1, 1, Tiles_Rubble },
    { CHANGE_BROKEN + 1, BREACH_X, BREACH_Y + 1, 1, 1, Tiles_Rubble },
    { CHANGE_BROKEN + 2, STAIRS_X,     STAIRS_Y, 1, 1, Tiles_StairsLeft },
    { CHANGE_BROKEN + 3, STAIRS_X + 2, STAIRS_Y, 1, 1, Tiles_StairsRight },
    { -1 },
};

CONST_DATA u8 Chapter_NoTraps[] = { TRAP_NONE, 0 };

CONST_DATA EventListScr Scene_Opening[] = {
    LOAD1(1, Units_Player)
    ENUN
    ASMC(Do_BeginTraining)
    LOAD1(1, Units_Resident)
    ENUN
    LOAD1(1, Units_Enemy)
    ENUN
    ASMC(Do_WearLoot)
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
    CAMERA_CAHR(PID_GUNDA)
    FlashCursor(PID_GUNDA, 40)
    TIP(MSG_TIP_ROOMS)
    CAMERA_CAHR(PID_TAMSIN)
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

/* Once the gate is down he stops for nobody, so somebody has to stand in his way. */
CONST_DATA EventListScr Scene_CaptainCharges[] = {
    CHECK_ALIVE(PID_CAPTAIN)
    BEQ(0, EVT_SLOT_C, EVT_SLOT_0)
    ASMC(Do_CaptainCharge)
    CAMERA_CAHR(PID_CAPTAIN)
    FlashCursor(PID_CAPTAIN, 40)
    TIP(MSG_WARN_CHARGE)
LABEL(0)
    ENDA
};

CONST_DATA EventListScr Scene_Sacked[] = {
    SVAL(EVT_SLOT_1, AI_FIGHT + (AI_PLAN_THRONE << 8))
    CHAI(PID_RAIDER)
    CAMERA(INFIRMARY_X, INFIRMARY_Y)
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

CONST_DATA EventListScr Scene_Stores[] = {
    TILECHANGE(CHANGE_STORES)
    TIP(MSG_STORES)
    SVAL(EVT_SLOT_3, ITEM_LANCE_JAVELIN)
    GIVEITEMTO(-1)
    ENDA
};

CONST_DATA EventListScr Scene_Gunda[] = {
    Text(MSG_SCENE_GUNDA)
    SVAL(EVT_SLOT_3, ITEM_AXE_HANDAXE)
    GIVEITEMTO(-1)
    ENDA
};

CONST_DATA EventListScr Scene_Fenn[] = {
    Text(MSG_SCENE_FENN)
    SVAL(EVT_SLOT_3, ITEM_VULNERARY)
    GIVEITEMTO(-1)
    ENDA
};

/* The last enemy to move can take the throne without the check above seeing it in time. */
CONST_DATA EventListScr Scene_Ending[] = {
    IF_NOT(Ask_ThroneTaken, 3)
    CALL(Scene_ThroneLost)
LABEL(3)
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
    GOTO(4)
LABEL(2)
    IF_NOT(Ask_NobodyDied, 4)
    TIP(MSG_END_ALIVE)
LABEL(4)
    ASMC(Do_RememberSiege)
    FADI(16)
    MNC2(1)
    ENDA
};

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
    House(FLAG_STORES, Scene_Stores, STORES_X, STORES_Y)
    END_MAIN
};

/* Anyone may do the talking, but each resident only gives something once. */
CONST_DATA EventListScr When_Talking[] = {
    CHAR(FLAG_GUNDA, Scene_Gunda, PID_TAMSIN, PID_GUNDA)
    CHAR(FLAG_GUNDA, Scene_Gunda, PID_HARROD, PID_GUNDA)
    CHAR(FLAG_GUNDA, Scene_Gunda, PID_JOSS, PID_GUNDA)
    CHAR(FLAG_GUNDA, Scene_Gunda, PID_ODO, PID_GUNDA)
    CHAR(FLAG_FENN, Scene_Fenn, PID_TAMSIN, PID_FENN)
    CHAR(FLAG_FENN, Scene_Fenn, PID_HARROD, PID_FENN)
    CHAR(FLAG_FENN, Scene_Fenn, PID_JOSS, PID_FENN)
    CHAR(FLAG_FENN, Scene_Fenn, PID_ODO, PID_FENN)
    CHAR(FLAG_GUNDA, Scene_Gunda, PID_WREN, PID_GUNDA)
    CHAR(FLAG_GUNDA, Scene_Gunda, PID_PELL, PID_GUNDA)
    CHAR(FLAG_GUNDA, Scene_Gunda, PID_BRAM, PID_GUNDA)
    CHAR(FLAG_GUNDA, Scene_Gunda, PID_KESH, PID_GUNDA)
    CHAR(FLAG_FENN, Scene_Fenn, PID_WREN, PID_FENN)
    CHAR(FLAG_FENN, Scene_Fenn, PID_PELL, PID_FENN)
    CHAR(FLAG_FENN, Scene_Fenn, PID_BRAM, PID_FENN)
    CHAR(FLAG_FENN, Scene_Fenn, PID_KESH, PID_FENN)
    END_MAIN
};

CONST_DATA EventListScr When_Misc[] = {
    WHEN(0, Scene_ThroneLost, Check_ThroneTaken)
    WHEN(FLAG_CHARGE, Scene_CaptainCharges, Check_GateFallen)
    WHEN(FLAG_SACKED, Scene_Sacked, Check_InfirmaryReached)
    END_MAIN
};

CONST_DATA EventListScr When_Never[] = { END_MAIN };
CONST_DATA EventListScr * NoTutorial[] = { NULL };

CONST_DATA struct ChapterEventGroup Chapter_Events = {
    .turnBasedEvents = When_Turn,
    .characterBasedEvents = When_Talking,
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
