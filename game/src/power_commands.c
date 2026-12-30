/* Class powers with a command of their own: the Surgeon heals, the Necromancer raises a fallen rival, a legendary Bishop
   gets a teammate back up, and the Mage Knight picks an element. */

#include "powers.h"
#include "crowdpleaser.h"
#include "charms.h"
#include "deeds.h"
#include "hardware.h"
#include "floor.h"
#include "loot.h"
#include "tricks.h"
#include "trouble.h"
#include "bm.h"
#include "bmio.h"
#include "bmitem.h"
#include "bmmap.h"
#include "bmmind.h"
#include "bmudisp.h"
#include "bb.h"
#include "popup.h"
#include "soundwrapper.h"
#include "uimenu.h"
#include "bmmenu.h"
#include "variables.h"
#include "uiselecttarget.h"
#include "unitinfowindow.h"
#include "constants/songs.h"

#define SURGEON_HEALS 5 /* and their power, if it is their own trick */
#define BISHOP_REACH 2
#define RAISE_REACH 3
#define RISES_FRAMES 60

enum
{
    DO_NOTHING,
    DO_HEAL,
    DO_RAISE,
    DO_GET_UP,
};

/* What was chosen, and whom it is for. It happens in the same action, so nothing of it is saved. */
SCRATCH_DATA static u8 sCommand = 0;
SCRATCH_DATA static u8 sTarget = 0;
SCRATCH_DATA static u8 sSpreading = 0;

extern const struct MenuDef gUnitActionMenuDef;

void ClearBg0Bg1(void);


/* -------------------------------------------------------------------------------------------------- healing */

static bool ReachesWithHeal(struct Unit * by, struct Unit * unit)
{
    if (unit == by || !Can_BeMended(unit))
        return FALSE;

    if (Power_Has(by, JOB_BISHOP))
        return RECT_DISTANCE(by->xPos, by->yPos, unit->xPos, unit->yPos) <= BISHOP_REACH;

    return Charm_Reaches(by, unit->xPos, unit->yPos);
}

static void ListForHeal(void)
{
    int i;

    InitTargets(gActiveUnit->xPos, gActiveUnit->yPos);

    for (i = FACTION_BLUE + 1; i < FACTION_GREEN; i++)
    {
        struct Unit * unit = GetUnit(i);

        if (Is_OnSand(unit) && ReachesWithHeal(gActiveUnit, unit))
            AddTarget(unit->xPos, unit->yPos, unit->index, 0);
    }
}

static void HealAround(struct Unit * by, struct Unit * except, int amount)
{
    int i;

    for (i = FACTION_BLUE + 1; i < FACTION_GREEN; i++)
    {
        struct Unit * unit = GetUnit(i);

        if (Is_OnSand(unit) && unit != except && ReachesWithHeal(by, unit))
            Power_Heals(by, unit, amount);
    }
}

static void DoHeal(struct Unit * by, struct Unit * unit)
{
    int amount = SURGEON_HEALS + (Power_Own(by, JOB_SURGEON) ? by->pow : 0);

    sSpreading = TRUE;

    if (Power_Has(by, JOB_BISHOP))
        HealAround(by, NULL, amount);
    else
        Power_Heals(by, unit, amount);

    sSpreading = FALSE;
}

/* A Bishop's staff */
void Powers_SeeHeal(struct Heal * heal)
{
    if (sSpreading || gActionData.unitActionType != UNIT_ACTION_STAFF || heal->by != gActiveUnit
        || !Is_OurPerson(heal->by) || !Power_Has(heal->by, JOB_BISHOP))
        return;

    sSpreading = TRUE;
    HealAround(heal->by, heal->unit, GetUnitItemHealAmount(heal->by, gBattleActor.weaponBefore));
    sSpreading = FALSE;
}

/* ---------------------------------------------------------------------------------------- getting someone up */

bool Is_Risen(struct Unit * unit)
{
    int place = unit->index - 1;

    return UNIT_FACTION(unit) == FACTION_BLUE && place >= 0 && place < 8 * sizeof(gPowers.risen)
        && (gPowers.risen[place / 8] >> place % 8 & 1);
}

static bool SomeoneHasRisen(void)
{
    int i;

    for (i = FACTION_BLUE + 1; i <= MOST_FIGHTERS; i++)
        if (Is_Risen(GetUnit(i)) && Is_OnSand(GetUnit(i)))
            return TRUE;

    return FALSE;
}

/* Somewhere to stand for whoever fell there: the same tile, or one beside it. Whoever raises them has walked, and isn't on
   the map of units there yet. */
static bool FindTile(struct Fighter * fallen, int * x, int * y)
{
    static CONST_DATA s8 near[5][2] = { { 0, 0 }, { 0, 1 }, { 1, 0 }, { -1, 0 }, { 0, -1 } };
    int i;

    for (i = 0; i < ARRAY_COUNT(near); i++)
    {
        *x = fallen->fellX - 1 + near[i][0];
        *y = fallen->fellY - 1 + near[i][1];

        if (*x >= 0 && *y >= 0 && *x < gBmMapSize.x && *y < gBmMapSize.y && gBmMapUnit[*y][*x] == 0
            && (*x != gActiveUnit->xPos || *y != gActiveUnit->yPos) /* whoever acts is lifted off that map */
            && Floor_IsOpen(*x, *y))
            return TRUE;
    }

    return FALSE;
}

/* Where they fell goes on the list, for the cursor. extra is whose place it is. */
static void ListFallen(int side, int reach)
{
    int i;

    InitTargets(gActiveUnit->xPos, gActiveUnit->yPos);

    for (i = side + 1; i <= side + MOST_FIGHTERS; i++)
    {
        struct Unit * unit = GetUnit(i);
        struct Fighter * fighter = Fighter_Of(unit);
        struct Spawn spawn;
        int x, y;

        if (fighter->fellX == 0 || Is_OnSand(unit)
            || RECT_DISTANCE(gActiveUnit->xPos, gActiveUnit->yPos, fighter->fellX - 1, fighter->fellY - 1) > reach
            || !FindTile(fighter, &x, &y))
            continue;

        if (side == FACTION_BLUE ? !Is_OurPerson(unit)
            : !Bout_RivalAt(i - side - 1, &spawn) || (GetCharacterData(spawn.person)->attributes & CA_BOSS))
            continue;

        AddTarget(fighter->fellX - 1, fighter->fellY - 1, 0, i);
    }
}

static void Rises(ProcPtr proc, struct Unit * unit)
{
    /* A Grave Candle, for one */
    static CONST_DATA struct PopupInstruction whole[] = {
        POPUP_SOUND(SONG_5A),
        POPUP_COLOR(TEXT_COLOR_SYSTEM_BLUE),
        POPUP_UNIT_NAME,
        POPUP_COLOR(TEXT_COLOR_SYSTEM_WHITE),
        POPUP_MSG(MSG_GETS_UP_WHOLE),
        POPUP_END
    };
    static CONST_DATA struct PopupInstruction words[] = {
        POPUP_SOUND(SONG_5A),
        POPUP_COLOR(TEXT_COLOR_SYSTEM_BLUE),
        POPUP_UNIT_NAME,
        POPUP_COLOR(TEXT_COLOR_SYSTEM_WHITE),
        POPUP_MSG(MSG_GETS_UP),
        POPUP_END
    };

    RefreshEntityBmMaps();
    RefreshUnitSprites();
    SetPopupUnit(unit);
    NewPopup_Simple(unit->curHP == unit->maxHP ? whole : words, RISES_FRAMES, 0, proc);
}

/* A risen one who fell again gives the place back. */
static void ClearFallenAgain(void)
{
    int i;

    for (i = FACTION_BLUE + 1; i <= MOST_FIGHTERS; i++)
        if (Is_Risen(GetUnit(i)) && !Is_OnSand(GetUnit(i)))
        {
            ClearUnit(GetUnit(i));
            gPowers.risen[(i - 1) / 8] &= ~(1 << (i - 1) % 8);
        }
}

static void DoRaise(ProcPtr proc, struct Unit * by, int number)
{
    struct Fighter * fallen = Fighter_Of(GetUnit(number));
    struct Spawn spawn;
    struct Unit * unit;
    int x, y;

    ClearFallenAgain();

    if (!Bout_RivalAt((number & 0x3F) - 1, &spawn) || !FindTile(fallen, &x, &y))
        return;

    spawn.faction = FACTION_BLUE;
    spawn.x = x;
    spawn.y = y;
    unit = Bout_Spawn(&spawn);

    if (unit == NULL)
        return;

    fallen->fellX = 0;
    CpuFill16(0, Fighter_Of(unit), sizeof(struct Fighter));
    gPowers.risen[(unit->index - 1) / 8] |= 1 << (unit->index - 1) % 8;
    FEATS(by)->raised = TRUE;
    unit->curHP = Charm_RaisedHealth(by, unit, (unit->maxHP + 1) / 2);
    unit->state |= US_UNSELECTABLE; /* until our next turn */
    Rises(proc, unit);
}

static void DoGetUp(ProcPtr proc, struct Unit * by, struct Unit * unit)
{
    struct Fighter * fallen = Fighter_Of(unit);
    int x, y;

    if (!FindTile(fallen, &x, &y))
        return;

    CpuFill16(0, fallen, sizeof(*fallen));
    FEATS(by)->mercy = TRUE;
    unit->state &= ~(US_DEAD | US_HIDDEN | US_NOT_DEPLOYED);
    unit->xPos = x;
    unit->yPos = y;
    unit->curHP = Charm_RaisedHealth(by, unit, (unit->maxHP + 1) / 2);
    Rises(proc, unit);
}

/* The walk is over. In front of all else that waits for that */
void Powers_DoCommand(ProcPtr proc)
{
    u8 command = sCommand;

    sCommand = DO_NOTHING;

    if (command == DO_RAISE)
        DoRaise(proc, gActiveUnit, sTarget);
    else if (command == DO_GET_UP)
        DoGetUp(proc, gActiveUnit, GetUnit(sTarget));
}

void Powers_ForgetCommand(void)
{
    sCommand = DO_NOTHING;
}

/* They go with the bout. */
void Powers_LayToRest(void)
{
    int i;

    for (i = FACTION_BLUE + 1; i <= MOST_FIGHTERS; i++)
        if (Is_Risen(GetUnit(i)))
            ClearUnit(GetUnit(i));

    gPowers.risen[0] = gPowers.risen[1] = 0;
}

/* ------------------------------------------------------------------------------------------------- whom */

static void Picking_Begin(ProcPtr proc)
{
    /* Only with somebody to show from the start: until then it draws whatever its memory held before. */
    if (sCommand == DO_HEAL)
        StartUnitHpStatusInfoWindow(proc);

    StartSubtitleHelp(proc, GetStringFromIndex(sCommand == DO_HEAL ? MSG_HEAL_WHO : sCommand == DO_RAISE ? MSG_RAISE_WHO
        : MSG_GET_UP_WHO));
}

static void Picking_End(ProcPtr proc)
{
    EndSubtitleHelp();
    ClearBg0Bg1();
}

static u8 Picking_LookAt(ProcPtr proc, struct SelectTarget * target)
{
    ChangeActiveUnitFacing(target->x, target->y);

    if (sCommand == DO_HEAL)
        RefreshUnitHpStatusInfoWindow(GetUnit(target->uid));

    return 0;
}

static u8 Picking_Done(ProcPtr proc, struct SelectTarget * target)
{
    if (sCommand == DO_HEAL)
    {
        DoHeal(gActiveUnit, GetUnit(target->uid));
        sCommand = DO_NOTHING;
    }
    else
        sTarget = target->extra;

    PlaySoundEffect(SONG_AA);
    Trick_Costs();

    return TARGETSELECTION_ACTION_END | TARGETSELECTION_ACTION_ENDFAST | TARGETSELECTION_ACTION_CLEARBGS;
}

static u8 Picking_LetGo(ProcPtr proc, struct SelectTarget * target)
{
    sCommand = DO_NOTHING;
    return GenericSelection_BackToUM(proc, target);
}

static CONST_DATA struct SelectInfo sPicking = {
    .onInit = Picking_Begin,
    .onEnd = Picking_End,
    .onSwitchIn = Picking_LookAt,
    .onSelect = Picking_Done,
    .onCancel = Picking_LetGo,
};

static u8 Pick(int command)
{
    sCommand = command;
    ClearBg0Bg1();
    NewTargetSelection(&sPicking);

    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6A;
}

static u8 IfAnyone(void)
{
    return GetSelectTargetCount() != 0 ? MENU_ENABLED : MENU_NOTSHOWN;
}

static u8 CanHeal(const struct MenuItemDef * def, int number)
{
    if (!Trick_IsOffered() || !Power_Has(gActiveUnit, JOB_SURGEON))
        return MENU_NOTSHOWN;

    ListForHeal();
    return IfAnyone();
}

static u8 ChooseHeal(struct MenuProc * menu, struct MenuItemProc * item)
{
    ListForHeal();
    return Pick(DO_HEAL);
}

static u8 CanRaise(const struct MenuItemDef * def, int number)
{
    if (!Trick_IsOffered() || !Power_Has(gActiveUnit, JOB_NECROMANCER) || SomeoneHasRisen()
        || (FEATS(gActiveUnit)->raised && !Power_IsLegend(gActiveUnit, JOB_NECROMANCER)))
        return MENU_NOTSHOWN;

    ListFallen(FACTION_RED, Power_IsSmall(gActiveUnit, JOB_NECROMANCER) ? 1 : RAISE_REACH);
    return IfAnyone();
}

static u8 ChooseRaise(struct MenuProc * menu, struct MenuItemProc * item)
{
    ListFallen(FACTION_RED, Power_IsSmall(gActiveUnit, JOB_NECROMANCER) ? 1 : RAISE_REACH);
    return Pick(DO_RAISE);
}

static u8 CanGetUp(const struct MenuItemDef * def, int number)
{
    if (!Trick_IsOffered() || !Power_IsLegend(gActiveUnit, JOB_BISHOP) || FEATS(gActiveUnit)->mercy)
        return MENU_NOTSHOWN;

    ListFallen(FACTION_BLUE, BISHOP_REACH);
    return IfAnyone();
}

static u8 ChooseGetUp(struct MenuProc * menu, struct MenuItemProc * item)
{
    ListFallen(FACTION_BLUE, BISHOP_REACH);
    return Pick(DO_GET_UP);
}

/* ----------------------------------------------------------------------------------------------- the element */

static u8 PickFirst(struct MenuProc * menu, struct MenuItemProc * item);
static u8 PickSecond(struct MenuProc * menu, struct MenuItemProc * item);
static u8 CanBeSecond(const struct MenuItemDef * def, int number);

static int ElementOf(const struct MenuItemDef * def)
{
    return def->nameMsgId == MSG_FIRE ? ELEMENT_FIRE : def->nameMsgId == MSG_FROST ? ELEMENT_FROST : ELEMENT_SPARK;
}

/* The one that is on is green */
static int Element_Draw(struct MenuProc * menu, struct MenuItemProc * item)
{
    int now = FEATS(gActiveUnit)->element != ELEMENT_NONE ? FEATS(gActiveUnit)->element : ELEMENT_FIRE;

    Text_SetColor(&item->text, ElementOf(item->def) == now ? TEXT_COLOR_SYSTEM_GREEN : TEXT_COLOR_SYSTEM_WHITE);
    Text_DrawString(&item->text, GetStringFromIndex(item->def->nameMsgId));
    PutText(&item->text, TILEMAP_LOCATED(BG_GetMapBuffer(menu->frontBg), item->xTile, item->yTile));
    return 0;
}

static CONST_DATA struct MenuItemDef sFirst[] = {
    { "Fire", MSG_FIRE, MSG_HELP_CARRY_FIRE, 0, 0x7C, MenuAlwaysEnabled, Element_Draw, PickFirst, 0, 0, 0 },
    { "Frost", MSG_FROST, MSG_HELP_CARRY_FROST, 0, 0x7D, MenuAlwaysEnabled, Element_Draw, PickFirst, 0, 0, 0 },
    { "Spark", MSG_SPARK, MSG_HELP_CARRY_SPARK, 0, 0x7E, MenuAlwaysEnabled, Element_Draw, PickFirst, 0, 0, 0 },
    { 0 },
};

static CONST_DATA struct MenuItemDef sSecond[] = {
    { "Fire", MSG_FIRE, MSG_HELP_CARRY_FIRE, 0, 0x7C, CanBeSecond, 0, PickSecond, 0, 0, 0 },
    { "Frost", MSG_FROST, MSG_HELP_CARRY_FROST, 0, 0x7D, CanBeSecond, 0, PickSecond, 0, 0, 0 },
    { "Spark", MSG_SPARK, MSG_HELP_CARRY_SPARK, 0, 0x7E, CanBeSecond, 0, PickSecond, 0, 0, 0 },
    { 0 },
};

static CONST_DATA struct MenuDef sFirstMenu = {
    { 1, 3, 7, 0 }, 0, sFirst, 0, 0, 0, ItemMenu_ButtonBPressed, MenuAutoHelpBoxSelect, MenuStdHelpBox,
};

static CONST_DATA struct MenuDef sSecondMenu = {
    { 1, 3, 7, 0 }, 0, sSecond, 0, 0, 0, ItemMenu_ButtonBPressed, MenuAutoHelpBoxSelect, MenuStdHelpBox,
};

static u8 Open(const struct MenuDef * menu)
{
    ResetTextFont();
    StartSemiCenteredOrphanMenu(menu, gBmSt.cursorTarget.x - gBmSt.camera.x, 1, 22);

    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6A | MENU_ACT_CLEAR;
}

/* Choosing is free, and nothing has happened yet: back to what they can do. */
static u8 PickFirst(struct MenuProc * menu, struct MenuItemProc * item)
{
    FEATS(gActiveUnit)->element = ElementOf(item->def);

    if (Power_IsLegend(gActiveUnit, JOB_MAGE_KNIGHT))
        return Open(&sSecondMenu);

    return Open(&gUnitActionMenuDef);
}

static u8 CanBeSecond(const struct MenuItemDef * def, int number)
{
    return FEATS(gActiveUnit)->element != ElementOf(def) ? MENU_ENABLED : MENU_NOTSHOWN;
}

static u8 PickSecond(struct MenuProc * menu, struct MenuItemProc * item)
{
    FEATS(gActiveUnit)->second = ElementOf(item->def);

    return Open(&gUnitActionMenuDef);
}

/* No trick of its own, so also after a free one */
static u8 CanChooseElement(const struct MenuItemDef * def, int number)
{
    return !(gActiveUnit->state & (US_HAS_MOVED | US_CANTOING)) && Power_Has(gActiveUnit, JOB_MAGE_KNIGHT) && !FEATS(Power_Keeper(gActiveUnit, JOB_MAGE_KNIGHT))->stormed ? MENU_ENABLED
        : MENU_NOTSHOWN;
}

static u8 ChooseElement(struct MenuProc * menu, struct MenuItemProc * item)
{
    return Open(&sFirstMenu);
}

CONST_DATA struct MenuItemDef gHealCommand = {
    " Heal", 0, MSG_HELP_HEAL, 0, 0x7F, CanHeal, 0, ChooseHeal, 0, 0, 0,
};

CONST_DATA struct MenuItemDef gRaiseCommand = {
    " Raise", 0, MSG_HELP_RAISE, 0, 0x80, CanRaise, 0, ChooseRaise, 0, 0, 0,
};

CONST_DATA struct MenuItemDef gGetUpCommand = {
    " Get up", 0, MSG_HELP_GET_UP, 0, 0x81, CanGetUp, 0, ChooseGetUp, 0, 0, 0,
};

CONST_DATA struct MenuItemDef gElementCommand = {
    " Element", 0, MSG_HELP_ELEMENT, 0, 0x82, CanChooseElement, 0, ChooseElement, 0, 0, 0,
};
