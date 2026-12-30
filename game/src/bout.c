/* One bout: who stands where, and when it is over. */

#include "run.h"
#include "beasts.h"
#include "bosses.h"
#include "gear.h"
#include "crowdpleaser.h"
#include "unlocks.h"
#include "bm.h"
#include "bmsave.h"
#include "bmmap.h"
#include "bmtrick.h"
#include "bmudisp.h"
#include "chapterdata.h"
#include "event.h"
#include "eventinfo.h"
#include "eventcall.h"
#include "EAstdlib.h"
#include "constants/event-flags.h"

RUN_DATA struct Bout gBout = { 0 };

void Run_FillArena(void);
void Run_Won(void);
bool Run_IsLast(void);
void Place_Draw(void);
void Place_Open(ProcPtr scene);
void End_Open(ProcPtr scene);
void Hall_TellEnd(ProcPtr scene);

static CONST_DATA EventListScr Scene_Won[];
static CONST_DATA EventListScr Scene_WonInRun[];
static CONST_DATA EventListScr Scene_Free[];
static CONST_DATA EventListScr Scene_Lost[];

void Noble_PicksWeapon(ProcPtr proc);

/* AI: the first number is how a rival fights, the second where it goes. 0 and 0 chase whoever is near. */
static CONST_DATA u8 sRivalPlan[4] = { 0, 0, 0, 0 };

struct Unit * Bout_Spawn(const struct Spawn * spawn)
{
    struct UnitDefinition def;
    struct Unit * unit;
    int i;

    CpuFill16(0, &def, sizeof(def));
    def.charIndex = spawn->person;
    def.classIndex = spawn->job;
    def.allegiance = spawn->faction == FACTION_RED ? 2 : 0;
    def.level = spawn->level;
    def.xPosition = spawn->x;
    def.yPosition = spawn->y;

    for (i = 0; i < 4; i++)
    {
        def.items[i] = spawn->items[i];
        def.ai[i] = sRivalPlan[i];
    }

    unit = LoadUnit(&def);

    if (unit == NULL)
        return NULL;

    unit->maxHP = unit->curHP = spawn->stats[0];
    unit->pow = spawn->stats[1];
    unit->skl = spawn->stats[2];
    unit->spd = spawn->stats[3];
    unit->def = spawn->stats[4];
    unit->res = spawn->stats[5];

    if (Beast_KindOf(unit) != BEAST_NONE)
        Beast_Arm(unit, spawn->person == PID_OLD_CHAMPION && gBout.fight == FIGHT_OF_RUN ? gChampion.second : TIER_COMMON);

    return unit;
}

/* As this rival was when the bout began. By the place among the game's red units, which they fill in order. */
bool Bout_RivalAt(int place, struct Spawn * spawn)
{
    return Bout_Rival(Pit_WhoIsAt(place), spawn);
}

bool Bout_Rival(int place, struct Spawn * spawn)
{
    const struct Fight * fight = &gFights[gBout.fight];
    int i;

    if (gBout.fight == FIGHT_OF_RUN)
    {
        struct Muster muster;

        Road_Muster(&muster, gRun.won + 1, gRun.stop);

        if (place >= muster.count)
            return FALSE;

        *spawn = muster.rivals[place];
        return TRUE;
    }

    for (i = 0; i < fight->count; i++)
        if (fight->spawns[i].faction == FACTION_RED && place-- == 0)
        {
            *spawn = fight->spawns[i];
            return TRUE;
        }

    return FALSE;
}

/* Scenes call these. */

void Bout_Load(void)
{
    gBout.hadRivals = FALSE;

    if (gBout.fight == FIGHT_OF_RUN)
    {
        struct Stop stop;

        Road_Here(&stop);
        gBout.kind = stop.kind;
        Run_FillArena();
        gBout.hadRivals = TRUE;
    }
    else
    {
        const struct Fight * fight = &gFights[gBout.fight];
        int i, rivals = 0;

        gBout.kind = fight->kind;

        for (i = 0; i < fight->count; i++)
        {
            if (fight->spawns[i].faction == FACTION_RED)
            {
                gBout.hadRivals = TRUE;

                if (Pit_Waits(rivals++))
                    continue;
            }

            Bout_Spawn(&fight->spawns[i]);
        }
    }

    RefreshEntityBmMaps();
    RefreshUnitSprites();
    Tell_bout_begin(0);
}

/* A finished bout is over: Start should begin a new one, not offer the last move again. */
void Bout_Forget(void)
{
    Tell_bout_end(0);
    InvalidateSuspendSave(SAVE_ID_SUSPEND);
}

/* A run goes on after a win, but this bout must not. So the run is saved as won before anything is said. */
void Bout_Won(void)
{
    Tell_bout_end(0);
    Run_Won();
}

/* The game asks these after everything anybody does. */

s8 Bout_IsLost(struct EventInfo * info);

s8 Bout_IsWon(struct EventInfo * info)
{
    int i;
    u8 more = FALSE;

    /* The game plays the scene of every check that says yes. Losing comes first: when both fall at once,
       the bout is lost. */
    if (!gBout.hadRivals || Bout_IsLost(info))
        return FALSE;

    for (i = FACTION_RED + 1; i < FACTION_RED + 0x33; i++)
    {
        struct Unit * unit = GetUnit(i);

        if (!UNIT_IS_VALID(unit) || (unit->state & US_DEAD))
            continue;

        if (gBout.kind == BOUT_MELEE || (unit->pCharacterData->attributes & CA_BOSS))
            return FALSE;
    }

    Tell_more_rivals(&more);
    return !more;
}

s8 Bout_IsLost(struct EventInfo * info)
{
    struct Unit * lord = GetUnitFromCharId(PID_LORD);

    return Bar_IsEmpty() || (lord != NULL && (lord->state & US_DEAD) != 0);
}

s8 Bout_IsWonInRun(struct EventInfo * info)
{
    return gBout.fight == FIGHT_OF_RUN && !Run_IsLast() && Bout_IsWon(info);
}

s8 Bout_IsFree(struct EventInfo * info)
{
    return gBout.fight == FIGHT_OF_RUN && Run_IsLast() && Bout_IsWon(info);
}

s8 Bout_IsWonAlone(struct EventInfo * info)
{
    return gBout.fight != FIGHT_OF_RUN && Bout_IsWon(info);
}

/* The original checks for itself whether anyone of ours is left, before it asks us. Without this, its own
   game over plays when the noble falls last, and the lost fight stays suspended for good.

   With no rival left either, and a noble whom the crowd let live, it is a win. */
void Bout_NobodyLeft(void)
{
    if (Bout_IsWon(NULL))
    {
        const EventListScr * scene = Bout_IsFree(NULL) ? Scene_Free : Bout_IsWonInRun(NULL) ? Scene_WonInRun : Scene_Won;

        SetFlag(EVFLAG_WIN);
        EventEngine_Create((u16 *) scene, EV_EXEC_CUTSCENE);
        return;
    }

    SetFlag(EVFLAG_GAMEOVER);
    EventEngine_Create((u16 *) Scene_Lost, EV_EXEC_CUTSCENE);
}

#define TIP(msg) \
    TUTORIALTEXTBOXSTART \
    SVAL(EVT_SLOT_B, 0xffffffff) \
    TEXTSHOW(msg) \
    TEXTEND \
    REMA

/* Runs when a check written in C says yes. */
#define WHEN(flag, scene, func) \
    _EvtParams2(EVT_LIST_CMD_E, (flag)), (EventListScr)(scene), (EventListScr)(func),

static CONST_DATA EventListScr Scene_Opening[] = {
    FADI(4) /* the screen is black already, but figures would stand on it */
    ASMC(Bout_Load)
    ASMC(Place_Draw)
    FADU(4)
    ASMC(Place_Open)
    ENDA
};

static CONST_DATA EventListScr Scene_Won[] = {
    ASMC(Tell_bout_prizes)
    ASMC(Bout_Forget)
    TIP(MSG_BOUT_WON)
    FADI(16)
    MNTS(0)
    ENDA
};

/* The game loads the next arena by itself. day.c comes in between, and says which one it is. */
static CONST_DATA EventListScr Scene_WonInRun[] = {
    ASMC(Tell_bout_prizes)
    ASMC(Bout_Won)
    TIP(MSG_BOUT_WON)
    FADI(16)
    MNC2(ARENA_COLONNADE)
    ENDA
};

static CONST_DATA EventListScr Scene_Free[] = {
    ASMC(Tell_bout_prizes)
    ASMC(Bout_Won)
    ASMC(Bout_Forget)
    TIP(MSG_FREE)
    FADI(16)
    ASMC(End_Open)
    STAL(1)
    ASMC(Hall_TellEnd)
    STAL(1)
    ASMC(Unlocks_TellEnd)
    MNTS(0)
    ENDA
};

static CONST_DATA EventListScr Scene_Lost[] = {
    ASMC(Bar_SaysLost)
    ASMC(Bout_Forget)
    TIP(MSG_BOUT_LOST)
    FADI(16)
    ASMC(End_Open)
    STAL(1)
    ASMC(Unlocks_TellEnd)
    MNTS(0)
    ENDA
};

static CONST_DATA EventListScr Scene_FirstTurn[] = {
    ASMC(Noble_PicksWeapon)
    ENDA
};

static CONST_DATA EventListScr sFirstTurn[] = {
    TURN(0, Scene_FirstTurn, 1, 1, FACTION_BLUE)
    END_MAIN
};

static CONST_DATA EventListScr sNever[] = { END_MAIN };
static CONST_DATA EventListScr * sNoTutorial[] = { 0 };
static CONST_DATA u8 sNoTraps[] = { TRAP_NONE };

static CONST_DATA EventListScr sWhenAnything[] = {
    WHEN(EVFLAG_GAMEOVER, Scene_Lost, Bout_IsLost)
    WHEN(EVFLAG_WIN, Scene_Won, Bout_IsWonAlone)
    WHEN(EVFLAG_WIN, Scene_WonInRun, Bout_IsWonInRun)
    WHEN(EVFLAG_WIN, Scene_Free, Bout_IsFree)
    END_MAIN
};

CONST_DATA struct ChapterEventGroup gArenaEvents = {
    .turnBasedEvents = sFirstTurn,
    .characterBasedEvents = sNever,
    .locationBasedEvents = sNever,
    .miscBasedEvents = sWhenAnything,
    .specialEventsWhenUnitSelected = sNever,
    .specialEventsWhenDestSelected = sNever,
    .specialEventsAfterUnitMoved = sNever,
    .tutorialEvents = sNoTutorial,
    .traps = sNoTraps,
    .extraTrapsInHard = sNoTraps,
    .playerUnitsInNormal = 0,
    .playerUnitsInHard = 0,
    .beginningSceneEvents = Scene_Opening,
    .endingSceneEvents = Scene_Won,
};

CONST_DATA struct MapChange gArenaChanges[] = { { -1 } };
