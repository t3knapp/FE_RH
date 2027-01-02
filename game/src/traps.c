/* The Trapper's traps, and what they do to whoever walks into them. LOW_BLOWS.md has the rules. */

#include "floor.h"
#include "trouble.h"
#include "quirks.h"
#include "tricks.h"
#include "classes.h"
#include "bm.h"
#include "bmidoten.h"
#include "bmio.h"
#include "bmitemuse.h"
#include "bmmap.h"
#include "bmmind.h"
#include "bmsave.h"
#include "bmtrap.h"
#include "bmudisp.h"
#include "cp_common.h"
#include "hardware.h"
#include "mu.h"
#include "playerphase.h"
#include "soundwrapper.h"
#include "uimenu.h"
#include "bb.h"
#include "bmmenu.h"
#include "constants/songs.h"

#define TAKEN_ACTION_TRAP (1 << 4) /* the game uses the first four */

struct Hidden
{
    u8 x, y;
    u8 kind : 2;
    u8 element : 2;
    u8 enchanter : 4; /* the number of one of ours */
    u8 by;
};

RUN_DATA static struct Hidden sTraps[MOST_TRAPS] = { 0 };

/* A rival that a trap stopped goes on with the steps they had left. */
RUN_DATA static u8 sWalker = 0;
RUN_DATA static u8 sStepsTaken = 0;

SCRATCH_DATA static u8 sHiding = 0;    /* TRAP_KIND_ that is being placed */
SCRATCH_DATA static u8 sGoesAgain = 0; /* the rival who just sprang one */

void Old_GenerateMovementMap(int x, int y, int movement, int unitId);
void Old_UnitApplyWorkingMovementScript(struct Unit * unit, int x, int y);

static struct Hidden * Find(int x, int y)
{
    int i;

    for (i = 0; i < MOST_TRAPS; i++)
        if (sTraps[i].kind != TRAP_KIND_NONE && sTraps[i].x == x && sTraps[i].y == y)
            return &sTraps[i];

    return NULL;
}

static struct Hidden * FindRoom(void)
{
    int i;

    for (i = 0; i < MOST_TRAPS; i++)
        if (sTraps[i].kind == TRAP_KIND_NONE)
            return &sTraps[i];

    return NULL;
}

int Trap_At(int x, int y)
{
    struct Hidden * trap = Find(x, y);

    return trap != NULL ? trap->kind : TRAP_KIND_NONE;
}

void Trap_Remove(int x, int y)
{
    struct Hidden * trap = Find(x, y);

    if (trap != NULL)
        trap->kind = TRAP_KIND_NONE;
}

s8 Trap_CanHide(int x, int y)
{
    int ground = Floor_GroundAt(x, y);

    if (ground == GROUND_GATE || ground == GROUND_MIRROR_1 || ground == GROUND_MIRROR_2)
        return FALSE;

    return gBmMapUnit[y][x] == 0 && Floor_IsOpen(x, y) && Trap_At(x, y) == TRAP_KIND_NONE && FindRoom() != NULL;
}

s8 Trap_Hide(int x, int y, int kind, struct Unit * by)
{
    struct Hidden * trap = FindRoom();

    if (!Trap_CanHide(x, y))
        return FALSE;

    trap->x = x;
    trap->y = y;
    trap->kind = kind;
    trap->element = ELEMENT_NONE;
    trap->by = by != NULL ? by->index : 0;
    Floor_Draw(x, y);
    RenderBmMap();
    return TRUE;
}

void Trap_Enchant(int x, int y, int element, struct Unit * by)
{
    struct Hidden * trap = Find(x, y);

    if (trap == NULL)
        return;

    trap->element = element;
    trap->enchanter = by != NULL ? by->index & 0xF : 0;
}

int Trap_ElementAt(int x, int y)
{
    struct Hidden * trap = Find(x, y);

    return trap != NULL ? trap->element : ELEMENT_NONE;
}

s8 Trap_Enchanted(int number, int * x, int * y)
{
    *x = sTraps[number].x;
    *y = sTraps[number].y;
    return sTraps[number].kind != TRAP_KIND_NONE && sTraps[number].element != ELEMENT_NONE;
}

void Traps_Forget(void)
{
    CpuFill16(0, sTraps, sizeof(sTraps));
    sWalker = 0;
    sGoesAgain = 0;
}

/* ---------------------------------------------------------------------------------------------- hiding */

static s8 CanHideAt(int x, int y)
{
    int distance = ABS(x - gActiveUnit->xPos) + ABS(y - gActiveUnit->yPos);

    return distance > 0 && distance <= TRAP_REACH && Trap_CanHide(x, y);
}

/* The movement map is what the blue tiles are drawn from. FALSE if there is nowhere. */
static s8 ListSpots(void)
{
    s8 any = FALSE;
    int x, y;

    BmMapFill(gBmMapMovement, -1);
    BmMapFill(gBmMapRange, 0);

    for (y = 0; y < gBmMapSize.y; y++)
    {
        for (x = 0; x < gBmMapSize.x; x++)
        {
            if (CanHideAt(x, y))
            {
                gBmMapMovement[y][x] = 0;
                any = TRUE;
            }
        }
    }

    return any;
}

static u8 CanTrap(const struct MenuItemDef * def, int number)
{
    int x, y;

    if (!Trick_Knows(gActiveUnit, JOB_TRAPPER) || (gBmSt.taken_action & TAKEN_ACTION_TRAP)
        || (gActiveUnit->state & US_CANTOING))
        return MENU_NOTSHOWN;

    if (FindRoom() == NULL)
        return MENU_NOTSHOWN;

    for (y = 0; y < gBmMapSize.y; y++)
        for (x = 0; x < gBmMapSize.x; x++)
            if (CanHideAt(x, y))
                return MENU_ENABLED;

    return MENU_NOTSHOWN;
}

static void Hiding_Begin(struct WarpSelectProc * proc)
{
    StartSubtitleHelp(proc, GetStringFromIndex(MSG_TRAP_WHERE));
    EnsureCameraOntoPosition(proc, gActiveUnit->xPos, gActiveUnit->yPos);
    HideMoveRangeGraphics();
    ListSpots();
    gBmSt.gameStateBits &= ~BM_FLAG_1;
    DisplayMoveRangeGraphics(1);
    SetCursorMapPosition(gActiveUnit->xPos, gActiveUnit->yPos);
}

static void Hiding_Choose(struct WarpSelectProc * proc)
{
    int x = gBmSt.playerCursor.x;
    int y = gBmSt.playerCursor.y;

    HandlePlayerCursorMovement();

    if (gKeyStatusPtr->newKeys & A_BUTTON)
    {
        if (CanHideAt(x, y))
        {
            Trap_Hide(x, y, sHiding, gActiveUnit);
            PlaySoundEffect(SONG_SE_SYS_WINDOW_SELECT1);
            Proc_Break(proc);
            return;
        }

        PlaySoundEffect(SONG_6C);
    }

    if (gKeyStatusPtr->newKeys & B_BUTTON)
    {
        PlaySoundEffect(SONG_SE_SYS_WINDOW_CANSEL1);
        Proc_Goto(proc, 99);
        return;
    }

    PutMapCursor(gBmSt.playerCursorDisplay.x, gBmSt.playerCursorDisplay.y, 1);
}

/* It was free: the menu comes back, as it does after a visit to the supplies, but walking back is over. */
static void Hiding_Done(struct WarpSelectProc * proc)
{
    WarpSelect_OnConfirm(proc);
    gBmSt.taken_action |= TAKEN_ACTION_TRAP;
    gActionData.unitActionType = UNIT_ACTION_TRADED_SUPPLY;
}

static CONST_DATA struct ProcCmd sHide[] = {
    PROC_CALL(LockGame),
    PROC_CALL(Hiding_Begin),
    PROC_WHILE_EXISTS(ProcScr_CamMove),
    PROC_REPEAT(Hiding_Choose),
    PROC_CALL(Hiding_Done),
    PROC_GOTO(100),

PROC_LABEL(99),
    PROC_CALL(WarpSelect_OnCancel),
    PROC_SLEEP(0),

PROC_LABEL(100),
    PROC_CALL(UnlockGame),
    PROC_END,
};

static u8 ChooseSpot(struct MenuProc * menu, struct MenuItemProc * item)
{
    sHiding = item->def->nameMsgId == MSG_SNARE ? TRAP_KIND_SNARE : TRAP_KIND_SPIKES;
    Proc_Start(sHide, PROC_TREE_3);

    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6A | MENU_ACT_CLEAR;
}

static CONST_DATA struct MenuItemDef sKinds[] = {
    { "Snare", MSG_SNARE, MSG_HELP_SNARE, 0, 0x71, MenuAlwaysEnabled, 0, ChooseSpot, 0, 0, 0 },
    { "Spikes", MSG_SPIKES, MSG_HELP_SPIKES, 0, 0x72, MenuAlwaysEnabled, 0, ChooseSpot, 0, 0, 0 },
    { 0 },
};

static CONST_DATA struct MenuDef sKindMenu = {
    { 1, 3, 7, 0 }, 0, sKinds, 0, 0, 0, ItemMenu_ButtonBPressed, MenuAutoHelpBoxSelect, MenuStdHelpBox,
};

static u8 ChooseKind(struct MenuProc * menu, struct MenuItemProc * item)
{
    ResetTextFont();
    StartSemiCenteredOrphanMenu(&sKindMenu, gBmSt.cursorTarget.x - gBmSt.camera.x, 1, 22);

    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6A | MENU_ACT_CLEAR;
}

CONST_DATA struct MenuItemDef gTrapCommand = {
    "Trap", MSG_TRAP, MSG_HELP_TRAP, 0, 0x73, CanTrap, 0, ChooseKind, 0, 0, 0,
};

/* ------------------------------------------------------------------------------------------- springing */

/* How many of so many steps someone can take: none if held, and less if a trap broke their walk off. */
static int StepsOf(struct Unit * unit, int movement)
{
    struct Steps steps;

    steps.unit = unit;
    steps.movement = movement;
    Tell_steps(&steps);

    if (Trouble_IsStuck(unit))
        return 0;

    if (sWalker != (u8) unit->index)
        return steps.movement;

    return steps.movement > sStepsTaken ? steps.movement - sStepsTaken : 0;
}

int Rival_StepsLeft(struct Unit * unit)
{
    return StepsOf(unit, UNIT_MOV(unit));
}

/* How far someone can go */
void Traps_StepsLeft(int x, int y, int movement, int unitId)
{
    struct Unit * unit = unitId != 0 ? GetUnit(unitId) : gActiveUnit;

    /* the longest are for finding a way over the whole arena, whoever asks */
    if (movement < MAP_MOVEMENT_EXTENDED && unit != NULL && unit->pCharacterData != NULL
        && unit->xPos == x && unit->yPos == y)
        movement = StepsOf(unit, movement);

    Old_GenerateMovementMap(x, y, movement, unit != NULL && (Power_Flies(unit) || Quirk_Is(unit, PID_SEN)) ? 0 : unitId);
}

/* A rival's way is known. Cut it off at the first trap. The movement map still has what each step costs. */
void Traps_StopWalk(struct Unit * unit, int x, int y)
{
    u8 * step = gWorkingMovementScript;
    int xNow = x;
    int yNow = y;

    if (UNIT_FACTION(unit) == FACTION_RED && !(UNIT_CATTRIBUTES(unit) & CA_FLYER))
    {
        for (; *step != MOVE_CMD_HALT; step++)
        {
            switch (*step)
            {
            case MOVE_CMD_MOVE_UP:
                yNow--;
                break;

            case MOVE_CMD_MOVE_DOWN:
                yNow++;
                break;

            case MOVE_CMD_MOVE_LEFT:
                xNow--;
                break;

            case MOVE_CMD_MOVE_RIGHT:
                xNow++;
                break;

            default:
                continue;
            }

            /* nobody can stop where someone stands, so they step over it */
            if (Trap_At(xNow, yNow) == TRAP_KIND_NONE || gBmMapUnit[yNow][xNow] != 0)
                continue;

            step[1] = MOVE_CMD_HALT;
            gActionData.unitActionType = UNIT_ACTION_TRAPPED;
            gActionData.xMove = xNow;
            gActionData.yMove = yNow;

            if (sWalker != (u8) unit->index)
                sStepsTaken = 0;

            sWalker = unit->index;
            sStepsTaken += gBmMapMovement[yNow][xNow];
            return;
        }
    }

    Old_UnitApplyWorkingMovementScript(unit, x, y);
}

void Rival_Spends(int steps)
{
    if (sWalker != gActiveUnitId)
        sStepsTaken = 0;

    sWalker = gActiveUnitId;
    sStepsTaken += steps;
}

bool Rival_IsToGoOn(void)
{
    return sGoesAgain == gActiveUnitId;
}

void Rival_GoesAgain(int steps)
{
    if (steps == GOES_ANEW)
        sWalker = 0;
    else
        Rival_Spends(steps);

    /* The list of rivals goes one back, so they are the next */
    gAiState.unitIt--;
    sGoesAgain = gActiveUnitId;
    Fighter_Of(gActiveUnit)->braced = FALSE;
}

struct SpringProc
{
    PROC_HEADER;
    s16 kind;
    s16 by;
    u8 element;
    u8 enchanter;
};

static int DamageOf(int kind)
{
    return Harm_Now(kind == TRAP_KIND_SNARE ? SNARE_DAMAGE : SPIKES_DAMAGE);
}

static void Spring_Show(struct SpringProc * proc)
{
    struct Hidden * trap = Find(gActionData.xMove, gActionData.yMove);

    gActiveUnit->xPos = trap->x;
    gActiveUnit->yPos = trap->y;
    proc->kind = trap->kind;
    proc->by = trap->by;
    proc->element = trap->element;
    proc->enchanter = trap->enchanter;
    trap->kind = TRAP_KIND_NONE;
    Floor_Draw(trap->x, trap->y);
    RenderBmMap();

    EndAllMus();
    PlaySoundEffect(SONG_B1);
    Floor_ShowHurt(gActiveUnit, DamageOf(proc->kind), HARM_TRAP);
}

/* An enchanted trap goes off all around. */
static void Spring_Element(struct SpringProc * proc, struct Unit * sprung)
{
    struct Unit * by = Floor_Whose(proc->enchanter);
    int trouble = Trouble_OfElement(proc->element);
    int i;

    Trouble_Give(sprung, trouble, by);

    for (i = FACTION_RED + 1; i < FACTION_RED + 0x40; i++)
    {
        struct Unit * unit = GetUnit(i);

        if (unit != NULL && UNIT_IS_VALID(unit) && RECT_DISTANCE(unit->xPos, unit->yPos, sprung->xPos, sprung->yPos) == 1)
            Trouble_Give(unit, trouble, by);
    }
}

static void Spring_Hurt(struct SpringProc * proc)
{
    struct Sprung sprung;
    s8 fell;

    sprung.unit = gActiveUnit;
    sprung.by = Floor_Whose(proc->by);
    Tell_trap_sprung(&sprung);

    fell = Floor_Hurts(proc, gActiveUnit, sprung.by, DamageOf(proc->kind), HARM_TRAP);

    if (proc->kind == TRAP_KIND_SNARE)
        Trouble_Give(gActiveUnit, TROUBLE_HELD, sprung.by);

    if (proc->element != ELEMENT_NONE)
        Spring_Element(proc, gActiveUnit);

    if (fell)
        Tell_fallen(proc);
}

static void Spring_GoOn(struct SpringProc * proc)
{
    if (!UNIT_IS_VALID(gActiveUnit) || gActiveUnit->curHP == 0)
        return;

    /* They choose again from here. So the list of rivals goes one back, and what the game does at the end of
       someone's turn is skipped. */
    gActiveUnit->state &= ~US_HIDDEN;
    gAiState.unitIt--;
    sGoesAgain = gActiveUnitId;
    Proc_Goto(proc->proc_parent, 1);
}

static CONST_DATA struct ProcCmd sSpring[] = {
    PROC_SLEEP(1), /* or the first two steps run in one frame, before the map animation can hold us up */
    PROC_CALL(Spring_Show),
    PROC_SLEEP(0),
    PROC_CALL(Floor_HurtShown),
    PROC_CALL(Spring_Hurt),
    PROC_SLEEP(0),
    PROC_CALL(Trouble_Settle),
    PROC_SLEEP(0),
    PROC_CALL(Spring_GoOn),
    PROC_SLEEP(0),
    PROC_END,
};

static CONST_DATA struct ProcCmd sAfterwards[] = {
    PROC_CALL(Tricks_Do),
    PROC_CALL(Trouble_Settle),
    PROC_SLEEP(0),
    PROC_CALL(Tell_acted),
    PROC_SLEEP(0),
    PROC_END,
};

/* The game asks after everything anyone does. TRUE to go on at once. Its own mines and fire are in no arena. */
bool Traps_Spring(ProcPtr proc)
{
    if (gActionData.unitActionType != UNIT_ACTION_TRAPPED || UNIT_FACTION(gActiveUnit) != FACTION_RED
        || Trap_At(gActionData.xMove, gActionData.yMove) == TRAP_KIND_NONE)
    {
        Proc_StartBlocking(sAfterwards, proc);
        return FALSE;
    }

    Proc_StartBlocking(sSpring, proc);
    return FALSE;
}

/* The game saves after each rival. A resumed turn skips whoever is noted as having gone, so whoever goes again is
   saved without that note. They keep it here, for the rivals' plans: it says that they go on. */
void Traps_SaveBetweenRivals(ProcPtr proc)
{
    struct Unit * unit = sGoesAgain != 0 ? GetUnit(sGoesAgain) : NULL;

    if (unit != NULL)
        unit->state &= ~(US_HAS_MOVED_AI | US_UNSELECTABLE); /* and the game goes past whoever is gray */

    if (UNIT_FACTION(gActiveUnit) == FACTION_BLUE)
        gActionData.suspendPointType = SUSPEND_POINT_BSKPHASE;
    else
        gActionData.suspendPointType = SUSPEND_POINT_CPPHASE;

    WriteSuspendSave(SAVE_ID_SUSPEND);

    if (unit != NULL)
        unit->state |= US_HAS_MOVED_AI;

    sGoesAgain = 0;
}

void Traps_NextSide(u8 * side)
{
    sWalker = 0;
}
