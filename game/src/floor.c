/* Pillars: push one, see the stripes, and it falls when the rivals have moved. BAD_FOOTING.md has the rules.

   A pillar that leans is one whose own tile is marked. So the marks and the rubble are all there is to remember,
   and every tile can be drawn from them. */

#include "floor.h"
#include "crowdpleaser.h"
#include "bm.h"
#include "bmio.h"
#include "bmmap.h"
#include "bmmind.h"
#include "bmudisp.h"
#include "bmusailment.h"
#include "event.h"
#include "functions.h"
#include "eventinfo.h"
#include "hardware.h"
#include "mu.h"
#include "soundwrapper.h"
#include "uimenu.h"
#include "bb.h"
#include "bmmenu.h"
#include "uiselecttarget.h"
#include "constants/songs.h"

#define MOST_MARKS 24
#define MOST_HURT 32
#define BIT(x) (1 << (x))

enum
{
    GROUND_SAND,
    GROUND_RUBBLE,
    GROUND_PILLAR,
    GROUND_OTHER, /* the floor never changes it */
};

/* As drawn: bare, with a snare, with spikes, then the same with stripes. */
static CONST_DATA u16 sTiles[GROUND_OTHER][6] = {
    { TILE_SAND, TILE_SAND_SNARE, TILE_SAND_SPIKES,
      TILE_SAND_MARKED, TILE_SAND_MARKED_SNARE, TILE_SAND_MARKED_SPIKES },
    { TILE_RUBBLE, TILE_RUBBLE_SNARE, TILE_RUBBLE_SPIKES,
      TILE_RUBBLE_MARKED, TILE_RUBBLE_MARKED_SNARE, TILE_RUBBLE_MARKED_SPIKES },
    { TILE_PILLAR, TILE_PILLAR, TILE_PILLAR,
      TILE_PILLAR_MARKED, TILE_PILLAR_MARKED, TILE_PILLAR_MARKED },
};

#define SPOT(x, y) ((y) << 4 | (x))

RUN_DATA static u16 sRubble[ARENA_ROWS] = { 0 };
RUN_DATA static u8 sPushedAt[MOST_MARKS] = { 0 }; /* what is about to come down there */
RUN_DATA static u8 sPushedBy[MOST_MARKS] = { 0 }; /* was pushed by them */
RUN_DATA static u8 sPushedCount = 0;

SCRATCH_DATA static u32 sPreview[ARENA_ROWS] = { 0 }; /* stripes while choosing a pillar */
SCRATCH_DATA static u8 sHurt[MOST_HURT] = { 0 };
SCRATCH_DATA static u8 sHurtCount = 0;

void ClearBg0Bg1(void);
void FinishDamageDisplay(void);
void DropRescueOnDeath(ProcPtr proc, struct Unit * unit);

/* ------------------------------------------------------------------------------------------- the tiles */

static int GroundAt(int x, int y)
{
    int tile, ground, i;

    if (x < 0 || y < 0 || x >= gBmMapSize.x || y >= gBmMapSize.y)
        return GROUND_OTHER;

    if (sRubble[y] & BIT(x))
        return GROUND_RUBBLE;

    tile = gBmMapBaseTiles[y][x];

    for (ground = 0; ground < GROUND_OTHER; ground++)
        for (i = 0; i < 6; i++)
            if (sTiles[ground][i] == tile)
                return ground;

    return GROUND_OTHER;
}

s8 Floor_IsOpen(int x, int y)
{
    int ground = GroundAt(x, y);

    return ground == GROUND_SAND || ground == GROUND_RUBBLE;
}

void Floor_Draw(int x, int y)
{
    int ground = GroundAt(x, y);
    int striped = IS_MARKED(x, y) || (sPreview[y] & BIT(x));

    if (ground == GROUND_OTHER)
        return;

    gBmMapBaseTiles[y][x] = sTiles[ground][Trap_At(x, y) + (striped ? 3 : 0)];
    gBmMapTerrain[y][x] = GetTrueTerrainAt(x, y);
}

static void DrawAll(void)
{
    int x, y;

    for (y = 0; y < gBmMapSize.y; y++)
        for (x = 0; x < gBmMapSize.x; x++)
            Floor_Draw(x, y);
}

/* The map was just read afresh, at the start of a fight or after resuming one. The game would now lay its own
   doors and chests, which are in no arena. */
void Floor_Lay(void)
{
    CpuFill16(0, sPreview, sizeof(sPreview));
    DrawAll();
    Tell_floor_laid(0);
}

void Floor_Breaks(int x, int y)
{
    sRubble[y] |= BIT(x);
    Floor_Draw(x, y);
}

void Floor_Forget(void)
{
    CpuFill16(0, gMarkedRows, sizeof(gMarkedRows));
    CpuFill16(0, sRubble, sizeof(sRubble));
    CpuFill16(0, sPreview, sizeof(sPreview));
    sPushedCount = 0;
}

/* --------------------------------------------------------------------------------------------- pushing */

static s8 IsUpright(int x, int y)
{
    return GroundAt(x, y) == GROUND_PILLAR && !IS_MARKED(x, y);
}

/* Stripe everything that comes down if this pillar goes this way. */
static void Topple(u32 * rows, int x, int y, int dx, int dy)
{
    int left = PILLAR_LENGTH;

    rows[y] |= BIT(x);

    while (left-- > 0)
    {
        x += dx;
        y += dy;

        if (IsUpright(x, y))
            left = PILLAR_LENGTH; /* it goes too, and lands as far again */
        else if (!Floor_IsOpen(x, y))
            return;

        rows[y] |= BIT(x);
    }
}

static void Preview(int x, int y)
{
    CpuFill16(0, sPreview, sizeof(sPreview));

    if (IsUpright(x, y))
        Topple(sPreview, x, y, x - gActiveUnit->xPos, y - gActiveUnit->yPos);

    DrawAll();
    RenderBmMap();
}

static void ListPillars(void)
{
    static CONST_DATA s8 sBeside[4][2] = { { 0, -1 }, { 1, 0 }, { 0, 1 }, { -1, 0 } };
    int i;

    InitTargets(gActiveUnit->xPos, gActiveUnit->yPos);

    for (i = 0; i < 4; i++)
    {
        int x = gActiveUnit->xPos + sBeside[i][0];
        int y = gActiveUnit->yPos + sBeside[i][1];

        if (IsUpright(x, y))
            AddTarget(x, y, 0, 0);
    }
}

static u8 CanPush(const struct MenuItemDef * def, int number)
{
    if (gActiveUnit->state & US_CANTOING)
        return MENU_NOTSHOWN;

    ListPillars();
    return GetSelectTargetCount() != 0 ? MENU_ENABLED : MENU_NOTSHOWN;
}

static void Choosing_Begin(ProcPtr proc)
{
    StartSubtitleHelp(proc, GetStringFromIndex(MSG_PUSH_WHICH));
}

static void Choosing_End(ProcPtr proc)
{
    EndSubtitleHelp();
    ClearBg0Bg1();
}

static u8 Choosing_LookAt(ProcPtr proc, struct SelectTarget * target)
{
    ChangeActiveUnitFacing(target->x, target->y);
    Preview(target->x, target->y);
    return 0;
}

static u8 Choosing_Push(ProcPtr proc, struct SelectTarget * target)
{
    int x, y;

    for (y = 0; y < gBmMapSize.y; y++)
    {
        for (x = 0; x < gBmMapSize.x; x++)
        {
            /* where two pillars land, the first to be pushed counts */
            if (!(sPreview[y] & BIT(x)) || IS_MARKED(x, y) || sPushedCount == MOST_MARKS)
                continue;

            sPushedAt[sPushedCount] = SPOT(x, y);
            sPushedBy[sPushedCount] = gActiveUnitId;
            sPushedCount++;
        }

        gMarkedRows[y] |= sPreview[y];
        sPreview[y] = 0;
    }

    PlaySoundEffect(SONG_B0);
    gActionData.unitActionType = UNIT_ACTION_WAIT;

    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_CLEAR;
}

static u8 Choosing_Cancel(ProcPtr proc, struct SelectTarget * target)
{
    CpuFill16(0, sPreview, sizeof(sPreview));
    DrawAll();
    RenderBmMap();

    return GenericSelection_BackToUM(proc, target);
}

static CONST_DATA struct SelectInfo sChoosePillar = {
    .onInit = Choosing_Begin,
    .onEnd = Choosing_End,
    .onSwitchIn = Choosing_LookAt,
    .onSelect = Choosing_Push,
    .onCancel = Choosing_Cancel,
};

static u8 ChoosePillar(struct MenuProc * menu, struct MenuItemProc * item)
{
    ClearBg0Bg1();
    ListPillars();
    NewTargetSelection(&sChoosePillar);

    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6A;
}

CONST_DATA struct MenuItemDef gPushCommand = {
    "Push", MSG_PUSH, MSG_HELP_PUSH, 0, 0x70, CanPush, 0, ChoosePillar, 0, 0, 0,
};

/* --------------------------------------------------------------------------------------------- falling */

struct Unit * Floor_Whose(int index)
{
    struct Unit * unit = index != 0 ? GetUnit(index) : NULL;

    return unit != NULL && UNIT_IS_VALID(unit) ? unit : NULL;
}

void Floor_ShowHurt(struct Unit * unit, int damage, int how)
{
    gActionData.subjectIndex = unit->index;
    HideUnitSprite(unit);
    BeginUnitCritDamageAnim(unit, Bar_ShowsHarm(unit, damage, how));
}

void Floor_HurtShown(void)
{
    FinishDamageDisplay();
}

s8 Floor_Hurts(ProcPtr proc, struct Unit * unit, struct Unit * by, int damage, int how)
{
    struct Harm harm;
    int left;

    harm.unit = unit;
    harm.by = by;
    harm.damage = damage;
    harm.how = how;
    Tell_harm(&harm);

    if (Bar_Covers(unit))
        harm.damage = damage = Bar_TakesHarm(unit, harm.damage, how);

    left = unit->curHP - harm.damage;

    if (damage > 0)
        Tell_harmed(unit);

    if (left > 0)
    {
        unit->curHP = left;
        Bar_Follows(unit);
        return FALSE;
    }

    unit->curHP = 0;
    Bar_Follows(unit);
    Fighter_Falls(unit, by, how);
    RefreshEntityBmMaps();
    DropRescueOnDeath(proc, unit);
    RefreshEntityBmMaps();
    RefreshUnitSprites();

    return TRUE;
}

struct FallProc
{
    PROC_HEADER;
    s16 next;
    s16 fell;
};

static struct Unit * NextHurt(struct FallProc * proc)
{
    return GetUnit(sHurt[proc->next]);
}

static void Fall_ListHurt(int side)
{
    int i;

    for (i = side + 1; i < side + 0x40; i++)
    {
        struct Unit * unit = GetUnit(i);

        if (unit == NULL || !UNIT_IS_VALID(unit) || (unit->state & (US_DEAD | US_NOT_DEPLOYED | US_RESCUED)))
            continue;

        if (IS_MARKED(unit->xPos, unit->yPos) && sHurtCount < MOST_HURT)
            sHurt[sHurtCount++] = i;
    }
}

static void Fall_Begin(struct FallProc * proc)
{
    int x, y;

    proc->next = 0;

    /* Theirs first, so that the roar they pay is there when one of ours falls too */
    sHurtCount = 0;
    Fall_ListHurt(FACTION_RED);
    Fall_ListHurt(FACTION_BLUE);

    RenderBmMapOnBg2();

    for (y = 0; y < gBmMapSize.y; y++)
    {
        for (x = 0; x < gBmMapSize.x; x++)
        {
            if (!IS_MARKED(x, y))
                continue;

            Trap_Remove(x, y);
            sRubble[y] |= BIT(x);
        }

        gMarkedRows[y] = 0;
    }

    DrawAll();
    RenderBmMap();
    PlaySoundEffect(SONG_SE_SHATTER_STONE);
    MakeNew6CBMXFADE2(FALSE, proc);
}

static void Fall_LookAt(struct FallProc * proc)
{
    if (proc->next == sHurtCount)
        Proc_Goto(proc, 1);
    else
        EnsureCameraOntoPosition(proc, NextHurt(proc)->xPos, NextHurt(proc)->yPos);
}

static void Fall_Show(struct FallProc * proc)
{
    Floor_ShowHurt(NextHurt(proc), PILLAR_DAMAGE, HARM_FLOOR);
}

static void Fall_Hurt(struct FallProc * proc)
{
    struct Unit * unit = NextHurt(proc);
    struct Unit * by = NULL;
    int i;

    for (i = 0; i < sPushedCount; i++)
        if (sPushedAt[i] == SPOT(unit->xPos, unit->yPos))
            by = Floor_Whose(sPushedBy[i]);

    proc->next++;

    proc->fell = Floor_Hurts(proc, unit, by, PILLAR_DAMAGE, HARM_FLOOR);
}

static void Fall_Told(struct FallProc * proc)
{
    if (proc->fell)
        Tell_fallen(proc);
}

/* Only now, when all of it has come down: is the bout over? */
static void Fall_End(struct FallProc * proc)
{
    sPushedCount = 0;

    if (sHurtCount == 0)
        return;

    gActiveUnit = GetUnit(sHurt[0]); /* the check wants somewhere to look */

    if (CheckForWaitEvents())
        RunWaitEvents();
}

static CONST_DATA struct ProcCmd sFall[] = {
    PROC_CALL(Fall_Begin),
    PROC_SLEEP(16),

PROC_LABEL(0),
    PROC_CALL(Fall_LookAt),
    PROC_SLEEP(0),
    PROC_CALL(Fall_Show),
    PROC_SLEEP(0),
    PROC_CALL(Floor_HurtShown),
    PROC_CALL(Fall_Hurt),
    PROC_SLEEP(0),
    PROC_CALL(Fall_Told),
    PROC_SLEEP(0),
    PROC_GOTO(0),

PROC_LABEL(1),
    PROC_CALL(Fall_End),
    PROC_WHILE(EventEngineExists),
    PROC_END,
};

void Floor_Falls(ProcPtr proc)
{
    int y;

    for (y = 0; y < gBmMapSize.y; y++)
    {
        if (gMarkedRows[y] != 0)
        {
            Proc_StartBlocking(sFall, proc);
            return;
        }
    }
}
