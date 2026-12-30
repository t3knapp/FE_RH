/* The Enchanter's and the Hexer's tricks: choosing one, and whom it is for. LOW_BLOWS.md has the rules, and trouble.c
   what follows. */

#include "tricks.h"
#include "consumables.h"
#include "trouble.h"
#include "builds.h"
#include "classes.h"
#include "floor.h"
#include "bm.h"
#include "bmio.h"
#include "bmmap.h"
#include "uimenu.h"
#include "bmmenu.h"
#include "bmmind.h"
#include "bmudisp.h"
#include "soundwrapper.h"
#include "uiselecttarget.h"
#include "unitinfowindow.h"
#include "bb.h"
#include "constants/songs.h"

#define TAKEN_ACTION_TRICK (1 << 6) /* the game uses the first four, traps and the sand the next two */

/* What was chosen. It happens in the same action, so nothing of it is saved. */
struct Chosen
{
    u8 from; /* 0: nothing */
    u8 to;   /* 0: a trap */
    u8 x, y;
    u8 element;
    u8 trouble;
};

SCRATCH_DATA static struct Chosen sChosen = { 0 };
SCRATCH_DATA static u8 sFree = 0; /* whoever goes on once their trick is done */
SCRATCH_DATA static u8 sElement = 0; /* picked in the menu, while the target isn't yet */
SCRATCH_DATA static u8 sTrouble = 0;

extern struct ProcCmd CONST_DATA gProcScr_UnitInfoWindow[];

void ClearBg0Bg1(void);
struct UnitInfoWindowProc;
void UnitInfoWindow_OnLoop(struct UnitInfoWindowProc * proc);

s8 Trick_Knows(struct Unit * unit, int job)
{
    return unit->pClassData->number == job || Power_Has(unit, job); /* by class for the fixed fights of the tables */
}

void Tricks_Forget(void)
{
    sChosen.from = 0;
    sFree = 0;
}

void Tricks_Do(void)
{
    struct Trick trick;

    if (sChosen.from == 0)
        return;

    trick.from = GetUnit(sChosen.from);
    trick.to = sChosen.to != 0 ? GetUnit(sChosen.to) : NULL;
    trick.element = sChosen.element;
    trick.trouble = sChosen.trouble;
    sChosen.from = 0;

    if (trick.element == ELEMENT_NONE)
        Trouble_Give(trick.to, trick.trouble, trick.from);
    else if (trick.to != NULL)
    {
        Weapon_Enchant(trick.to, trick.element, trick.from);
        News_Say(trick.to, MSG_ENCHANTED, Element_Name(trick.element));
    }
    else
    {
        Trap_Enchant(sChosen.x, sChosen.y, trick.element, trick.from);
        News_Say(NULL, MSG_TRAP_ENCHANTED, Element_Name(trick.element));
    }

    Tell_trick(&trick);
}

s8 Trick_IsFree(struct Unit * unit)
{
    return sFree != 0 && sFree == (u8) unit->index;
}

s8 Trick_WasFree(struct Unit * unit)
{
    if (!Trick_IsFree(unit))
        return FALSE;

    sFree = 0;
    gBmSt.taken_action |= TAKEN_ACTION_TRICK;
    return TRUE;
}

s8 Trick_IsOffered(void)
{
    return !(gActiveUnit->state & (US_HAS_MOVED | US_CANTOING)) && !(gBmSt.taken_action & TAKEN_ACTION_TRICK)
        && !(*Charm_NotesOf(gActiveUnit) & HAND_BUSY);
}

void Trick_Costs(void)
{
    struct TrickCost cost;

    cost.from = gActiveUnit;
    cost.free = FALSE;
    Tell_trick_cost(&cost);

    /* A free one is an action all the same, so that whatever harm it does is over before they choose again */
    sFree = cost.free ? gActiveUnitId : 0;
    gActionData.unitActionType = UNIT_ACTION_WAIT;
}

/* ------------------------------------------------------------------------------------------------- whom */

static s8 IsNear(int x, int y)
{
    return RECT_DISTANCE(gActiveUnit->xPos, gActiveUnit->yPos, x, y) <= TRICK_REACH;
}

static void ListUnits(int side)
{
    int i;

    for (i = side + 1; i < side + 0x40; i++)
    {
        struct Unit * unit = GetUnit(i);

        if (unit != NULL && UNIT_IS_VALID(unit) && !(unit->state & (US_DEAD | US_NOT_DEPLOYED | US_RESCUED))
            && IsNear(unit->xPos, unit->yPos))
            AddTarget(unit->xPos, unit->yPos, unit->index, 0);
    }
}

/* Weapons of ours, their own too, and hidden traps that nobody stands over */
static void ListForEnchant(void)
{
    int x, y;

    InitTargets(gActiveUnit->xPos, gActiveUnit->yPos);
    ListUnits(FACTION_BLUE);

    for (y = 0; y < gBmMapSize.y; y++)
        for (x = 0; x < gBmMapSize.x; x++)
            if (Trap_At(x, y) != TRAP_KIND_NONE && gBmMapUnit[y][x] == 0 && IsNear(x, y))
                AddTarget(x, y, 0, 0);
}

static void ListForCurse(void)
{
    InitTargets(gActiveUnit->xPos, gActiveUnit->yPos);
    ListUnits(FACTION_RED);
    Smoke_HidesTargets(gActiveUnit, 0);
}

struct WindowProc
{
    PROC_HEADER;
};

static void DrawNobody(struct WindowProc * proc)
{
}

/* A trap has no window, so nobody stands in it either. */
static void Window_Hide(void)
{
    struct WindowProc * window = Proc_Find(gProcScr_UnitInfoWindow);

    window->proc_idleCb = (ProcFunc) DrawNobody;
    ClearBg0Bg1();
}

static void Window_Show(struct Unit * unit)
{
    struct WindowProc * window = Proc_Find(gProcScr_UnitInfoWindow);

    window->proc_idleCb = (ProcFunc) UnitInfoWindow_OnLoop;
    RefreshUnitHpStatusInfoWindow(unit);
}

static void Picking_Begin(ProcPtr proc)
{
    StartUnitHpStatusInfoWindow(proc);
    Window_Hide();
    StartSubtitleHelp(proc, GetStringFromIndex(sElement != ELEMENT_NONE ? MSG_ENCHANT_WHERE : MSG_CURSE_WHO));
}

static void Picking_End(ProcPtr proc)
{
    EndSubtitleHelp();
    ClearBg0Bg1();
}

static u8 Picking_LookAt(ProcPtr proc, struct SelectTarget * target)
{
    if (target->x != gActiveUnit->xPos || target->y != gActiveUnit->yPos)
        ChangeActiveUnitFacing(target->x, target->y);

    if (target->uid != 0)
        Window_Show(GetUnit(target->uid));
    else
        Window_Hide();

    return 0;
}

static u8 Picking_Done(ProcPtr proc, struct SelectTarget * target)
{
    sChosen.from = gActiveUnitId;
    sChosen.to = target->uid;
    sChosen.x = target->x;
    sChosen.y = target->y;
    sChosen.element = sElement;
    sChosen.trouble = sTrouble;
    PlaySoundEffect(SONG_AA);
    Trick_Costs();

    return TARGETSELECTION_ACTION_END | TARGETSELECTION_ACTION_ENDFAST | TARGETSELECTION_ACTION_CLEARBGS;
}

static CONST_DATA struct SelectInfo sPicking = {
    .onInit = Picking_Begin,
    .onEnd = Picking_End,
    .onSwitchIn = Picking_LookAt,
    .onSelect = Picking_Done,
    .onCancel = GenericSelection_BackToUM,
};

/* ------------------------------------------------------------------------------------------------- which */

static u8 PickEnchantment(struct MenuProc * menu, struct MenuItemProc * item)
{
    int name = item->def->nameMsgId;

    sElement = name == MSG_FIRE ? ELEMENT_FIRE : name == MSG_FROST ? ELEMENT_FROST : ELEMENT_SPARK;
    ClearBg0Bg1();
    ListForEnchant();
    NewTargetSelection(&sPicking);

    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6A;
}

static u8 PickCurse(struct MenuProc * menu, struct MenuItemProc * item)
{
    int name = item->def->nameMsgId;

    sElement = ELEMENT_NONE;
    sTrouble = name == MSG_CRACK ? TROUBLE_CRACKED : name == MSG_BLIND ? TROUBLE_BLINDED : TROUBLE_LURED;
    ClearBg0Bg1();
    ListForCurse();
    NewTargetSelection(&sPicking);

    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6A;
}

static CONST_DATA struct MenuItemDef sElements[] = {
    { "Fire", MSG_FIRE, MSG_HELP_FIRE, 0, 0x74, MenuAlwaysEnabled, 0, PickEnchantment, 0, 0, 0 },
    { "Frost", MSG_FROST, MSG_HELP_FROST, 0, 0x75, MenuAlwaysEnabled, 0, PickEnchantment, 0, 0, 0 },
    { "Spark", MSG_SPARK, MSG_HELP_SPARK, 0, 0x76, MenuAlwaysEnabled, 0, PickEnchantment, 0, 0, 0 },
    { 0 },
};

static CONST_DATA struct MenuItemDef sCurses[] = {
    { "Crack", MSG_CRACK, MSG_HELP_CRACK, 0, 0x77, MenuAlwaysEnabled, 0, PickCurse, 0, 0, 0 },
    { "Blind", MSG_BLIND, MSG_HELP_BLIND, 0, 0x78, MenuAlwaysEnabled, 0, PickCurse, 0, 0, 0 },
    { "Lure", MSG_LURE, MSG_HELP_LURE, 0, 0x79, MenuAlwaysEnabled, 0, PickCurse, 0, 0, 0 },
    { 0 },
};

static CONST_DATA struct MenuDef sElementMenu = {
    { 1, 3, 7, 0 }, 0, sElements, 0, 0, 0, ItemMenu_ButtonBPressed, MenuAutoHelpBoxSelect, MenuStdHelpBox,
};

static CONST_DATA struct MenuDef sCurseMenu = {
    { 1, 3, 7, 0 }, 0, sCurses, 0, 0, 0, ItemMenu_ButtonBPressed, MenuAutoHelpBoxSelect, MenuStdHelpBox,
};

static u8 Open(const struct MenuDef * menu)
{
    ResetTextFont();
    StartSemiCenteredOrphanMenu(menu, gBmSt.cursorTarget.x - gBmSt.camera.x, 1, 22);

    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6A | MENU_ACT_CLEAR;
}

static s8 CanTrick(int job)
{
    return Trick_Knows(gActiveUnit, job) && Trick_IsOffered();
}

static u8 CanEnchant(const struct MenuItemDef * def, int number)
{
    return CanTrick(JOB_ENCHANTER) ? MENU_ENABLED : MENU_NOTSHOWN;
}

static u8 CanCurse(const struct MenuItemDef * def, int number)
{
    if (!CanTrick(JOB_HEXER))
        return MENU_NOTSHOWN;

    ListForCurse();
    return GetSelectTargetCount() != 0 ? MENU_ENABLED : MENU_NOTSHOWN;
}

static u8 ChooseElement(struct MenuProc * menu, struct MenuItemProc * item)
{
    return Open(&sElementMenu);
}

static u8 ChooseCurse(struct MenuProc * menu, struct MenuItemProc * item)
{
    return Open(&sCurseMenu);
}

CONST_DATA struct MenuItemDef gEnchantCommand = {
    "Enchant", MSG_ENCHANT, MSG_HELP_ENCHANT, 0, 0x7A, CanEnchant, 0, ChooseElement, 0, 0, 0,
};

CONST_DATA struct MenuItemDef gCurseCommand = {
    "Curse", MSG_CURSE, MSG_HELP_CURSE, 0, 0x7B, CanCurse, 0, ChooseCurse, 0, 0, 0,
};
