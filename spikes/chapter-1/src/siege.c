/* What a battle leaves behind: wounds, the gate, opened caches, the dead.
   The numbers live in the game's own save file, in flags the original story no longer sets,
   so saving, suspending and restarting a chapter all work without any code of ours. */

#include "global.h"
#include "bmbattle.h"
#include "bmio.h"
#include "bmitem.h"
#include "bmmap.h"
#include "bmsave.h"
#include "bmtrick.h"
#include "bmudisp.h"
#include "bmunit.h"
#include "chapterdata.h"
#include "event.h"
#include "eventinfo.h"

#include "generated.h"
#include "chapter.h"

#include "start.inc"

/* The flags a chapter does not clear run from 101 to 300. The game's own code uses a few below 190. */
#define FIRST_FLAG 200

static const u8 sSize[SIEGE_COUNT] = {
    [SIEGE_GATE_LEFT] = 6, [SIEGE_GATE_RIGHT] = 6,
    [SIEGE_SALVAGE] = 4,
    [SIEGE_CACHE_SALVAGE] = 1, [SIEGE_CACHE_BOW] = 1, [SIEGE_STORES] = 1,
    [SIEGE_GUNDA_GAVE] = 1, [SIEGE_FENN_GAVE] = 1,
    [SIEGE_GUNDA_DEAD] = 1, [SIEGE_FENN_DEAD] = 1, [SIEGE_CAPTAIN_DEAD] = 1,
    [SIEGE_SACKED] = 1,
    [SIEGE_WALL] = 1,
    [SIEGE_BARRICADE_WEST] = 1, [SIEGE_BARRICADE_STAIRS] = 1,
};

static int FirstFlag(int what)
{
    int i, flag = FIRST_FLAG;

    for (i = 0; i < what; i++)
        flag += sSize[i];

    return flag;
}

int Siege_Get(int what)
{
    int i, value = 0, flag = FirstFlag(what);

    for (i = 0; i < sSize[what]; i++)
        if (CheckFlag(flag + i))
            value |= 1 << i;

    return value;
}

void Siege_Set(int what, int value)
{
    int i, flag = FirstFlag(what);

    for (i = 0; i < sSize[what]; i++)
    {
        if (value >> i & 1)
            SetFlag(flag + i);
        else
            ClearFlag(flag + i);
    }
}

struct Trap * GetGateHalf(int half)
{
    struct Trap * trap = GetTrapAt(GATE_X + half, GATE_Y);

    if (trap == NULL || trap->type != TRAP_OBSTACLE)
        return NULL;

    return trap;
}

static bool IsGone(int pid)
{
    struct Unit * unit = GetUnitFromCharId(pid);

    return unit == NULL || (unit->state & US_DEAD);
}

/* Things opened or given in a battle: the chapter's own flag, and where the siege remembers it. */
static const u8 sLasting[][3] = {
    { FLAG_SALVAGE, SIEGE_CACHE_SALVAGE, CHANGE_SALVAGE },
    { FLAG_BOW, SIEGE_CACHE_BOW, CHANGE_BOW },
    { FLAG_STORES, SIEGE_STORES, CHANGE_STORES },
    { FLAG_GUNDA, SIEGE_GUNDA_GAVE, 0 },
    { FLAG_FENN, SIEGE_FENN_GAVE, 0 },
};

/* At the end of chapter 1. */
void Do_RememberSiege(void)
{
    int i;

    for (i = 0; i < 2; i++)
    {
        struct Trap * trap = GetGateHalf(i);
        Siege_Set(SIEGE_GATE_LEFT + i, trap != NULL ? trap->extra : 0);
    }

    for (i = 0; i < ARRAY_COUNT(sLasting); i++)
        Siege_Set(sLasting[i][1], CheckFlag(sLasting[i][0]));

    Siege_Set(SIEGE_SALVAGE, START_SALVAGE + (CheckFlag(FLAG_SALVAGE) ? CACHE_SALVAGE : 0));
    Siege_Set(SIEGE_GUNDA_DEAD, IsGone(PID_GUNDA));
    Siege_Set(SIEGE_FENN_DEAD, IsGone(PID_FENN));
    Siege_Set(SIEGE_CAPTAIN_DEAD, IsGone(PID_CAPTAIN));
    Siege_Set(SIEGE_SACKED, CheckFlag(FLAG_SACKED));

    /* The game heals everyone between chapters, so their health has to be written down. */
    for (i = 1; i < 0x40; i++)
    {
        struct Unit * unit = GetUnit(i);

        if (UNIT_IS_VALID(unit))
            unit->supports[UNIT_LEFT_HEALTH] = GetUnitCurrentHp(unit);
    }
}

static void ChangeMap(int change)
{
    ApplyMapChangesById(change);
    EnableMapChange(change);
}

/* Two blocks with a gap between them. */
static void RaiseBarricade(int first)
{
    static const u8 sPlaces[][2] = {
        { BREACH_X, BREACH_Y - 1 }, { BREACH_X, BREACH_Y + 1 },
        { STAIRS_X, STAIRS_Y }, { STAIRS_X + 2, STAIRS_Y },
    };
    int i;

    for (i = first; i < first + 2; i++)
    {
        ChangeMap(CHANGE_BARRICADE + i);
        AddTrap(sPlaces[i][0], sPlaces[i][1], TRAP_OBSTACLE, BARRICADE_HEALTH);
    }
}

/* At the start of chapter 2, while the screen is still black. */
void Do_RestoreCastle(void)
{
    int i;

    for (i = 0; i < 2; i++)
    {
        struct Trap * trap = GetGateHalf(i);

        trap->extra = Siege_Get(SIEGE_GATE_LEFT + i);

        if (trap->extra == 0)
        {
            trap->type = TRAP_NONE;
            ChangeMap(i);
        }
    }

    for (i = 0; i < ARRAY_COUNT(sLasting); i++)
    {
        if (!Siege_Get(sLasting[i][1]))
            continue;

        SetFlag(sLasting[i][0]);

        if (sLasting[i][2] != 0)
            ChangeMap(sLasting[i][2]);
    }

    if (Siege_Get(SIEGE_WALL))
        ChangeMap(CHANGE_WALL);

    if (Siege_Get(SIEGE_BARRICADE_WEST))
        RaiseBarricade(0);

    if (Siege_Get(SIEGE_BARRICADE_STAIRS))
        RaiseBarricade(2);

    RefreshTerrainBmMap();
    UpdateRoofedUnits();
    RenderBmMap();
}

static void Remove(int pid)
{
    struct Unit * unit = GetUnitFromCharId(pid);

    if (unit != NULL)
        ClearUnit(unit);
}

/* Residents who died in chapter 1. */
void Do_RemoveTheDead(void)
{
    if (Siege_Get(SIEGE_GUNDA_DEAD))
        Remove(PID_GUNDA);

    if (Siege_Get(SIEGE_FENN_DEAD))
        Remove(PID_FENN);

    RefreshEntityBmMaps();
}

/* After the evening: whoever was woken joins, and everyone has the health they have left. */
void Do_RestorePeople(void)
{
    int i;

    for (i = 0; Units_Asleep2[i].charIndex != 0; i++)
    {
        struct Unit * unit = GetUnitFromCharId(Units_Asleep2[i].charIndex);

        if (unit != NULL)
            unit->state &= ~(US_HIDDEN | US_NOT_DEPLOYED);
    }

    for (i = 1; i < 0x40; i++)
    {
        struct Unit * unit = GetUnit(i);

        if (UNIT_IS_VALID(unit) && !(unit->state & US_DEAD) && unit->supports[UNIT_LEFT_HEALTH] != 0)
            SetUnitHp(unit, unit->supports[UNIT_LEFT_HEALTH]);
    }

    RefreshEntityBmMaps();
    RefreshUnitSprites();
}

/* What an enemy will drop is nearly broken. It is always the last thing they carry. */
void Do_WearLoot(void)
{
    int i;

    for (i = FACTION_RED + 1; i < FACTION_RED + 50; i++)
    {
        struct Unit * unit = GetUnit(i);

        if (UNIT_IS_VALID(unit) && (unit->state & US_DROP_ITEM))
            unit->items[GetUnitItemCount(unit) - 1] = BATTERED(unit->items[GetUnitItemCount(unit) - 1]);
    }
}

void Ask_NobodyDied(void)
{
    int i;

    gEventSlots[EVT_SLOT_C] = TRUE;

    for (i = 1; i < 0x40; i++)
    {
        struct Unit * unit = GetUnit(i);

        if (UNIT_IS_VALID(unit) && (unit->state & US_DEAD))
            gEventSlots[EVT_SLOT_C] = FALSE;
    }
}

void Ask_WallRepaired(void)
{
    gEventSlots[EVT_SLOT_C] = Siege_Get(SIEGE_WALL);
}

void Ask_CaptainLives(void)
{
    gEventSlots[EVT_SLOT_C] = !Siege_Get(SIEGE_CAPTAIN_DEAD);
}

/* For trying things out: a typical end of chapter 1, from tuning.toml, in the third save file. */
void Start_FromEvening(void)
{
    int i;

    WriteNewGameSave(2, FALSE, 1, 1);
    LoadUnits(Units_Player);
    Do_BeginTraining();
    ChapterChangeUnitCleanup();

    for (i = 0; sStartHealth[i][0] != 0; i++)
        GetUnitFromCharId(sStartHealth[i][0])->supports[UNIT_LEFT_HEALTH] = sStartHealth[i][1];

    for (i = 0; i < ARRAY_COUNT(sStartSiege); i++)
        Siege_Set(sStartSiege[i][0], sStartSiege[i][1]);

    gPlaySt.chapterIndex = 1;
    gPlaySt.save_menu_type = 2;
    WriteGameSave(2);
}
