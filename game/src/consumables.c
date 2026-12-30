/* What consumables do in a fight. Each takes the user's action, after moving, and is gone then. Using one is no
   attack, so the crowd waits on. docs/arena/CONSUMABLES.md

   The game saves right before an action and does it again when it resumes, so what was chosen goes in gActionData. */

#include "consumables.h"
#include "bosses.h"
#include "crowdpleaser.h"
#include "weapons.h"
#include "crowd.h"
#include "floor.h"
#include "gear.h"
#include "rest.h"
#include "trouble.h"
#include "bm.h"
#include "bmbattle.h"
#include "bmidoten.h"
#include "bmitem.h"
#include "bmitemuse.h"
#include "bmmap.h"
#include "uimenu.h"
#include "bmmenu.h"
#include "bmmind.h"
#include "bmudisp.h"
#include "bmusemind.h"
#include "face.h"
#include "fontgrp.h"
#include "functions.h"
#include "hardware.h"
#include "playerphase.h"
#include "popup.h"
#include "soundwrapper.h"
#include "uiselecttarget.h"
#include "uiutils.h"
#include "bb.h"
#include "constants/songs.h"

extern void SubtitleMapSelect_End(ProcPtr proc);

s8 Old_CanUnitUseItem(struct Unit * unit, int item);
void Old_DoItemUse(struct Unit * unit, int item);
void Old_ActionStaffDoorChestUseItem(ProcPtr proc);
int Old_GetItemCantUseMsgid(struct Unit * unit, int item);

/* What still works of what someone drank, wears or smells */
struct Dose
{
    u8 firewater : 1; /* the rest of the fight */
    u8 hoplon : 1;    /* the same */
    u8 water : 2;     /* rivals' turns still to come */
} __attribute__((packed)); /* or each takes four bytes */

RUN_DATA static struct Dose sDoses[MOST_FIGHTERS] = { 0 };
RUN_DATA static u8 sBouquet = 0; /* the next one felled this turn pays more */

static struct Dose * DoseOf(struct Unit * unit)
{
    int place = (unit->index & 0x3F) - 1;

    return &sDoses[place < MOST_FIGHTERS ? place : MOST_FIGHTERS - 1];
}

static s8 IsOurs(struct Unit * unit)
{
    return UNIT_FACTION(unit) == FACTION_BLUE && (unit->index & 0x3F) != 0;
}

void Doses_BoutBegins(void)
{
    CpuFill16(0, sDoses, sizeof(sDoses));
    sBouquet = FALSE;
}

void Doses_SideBegins(u8 * side)
{
    int i;

    sBouquet = FALSE;

    if (*side != FACTION_BLUE)
        return;

    for (i = 0; i < MOST_FIGHTERS; i++)
        if (sDoses[i].water != 0)
            sDoses[i].water--;
}

void Doses_ChangeBlow(struct Blow * blow)
{
    struct Unit * to = &blow->to->unit;

    if (IsOurs(&blow->from->unit) && DoseOf(&blow->from->unit)->firewater)
        blow->damage += FIREWATER_DAMAGE;

    if (IsOurs(to) && DoseOf(to)->water != 0 && (blow->from->weaponAttributes & IA_MAGIC))
        blow->halved = TRUE;
}

/* After everyone who gives a better chance of a critical */
void Doses_StopCrit(struct Blow * blow)
{
    if (IsOurs(&blow->to->unit) && DoseOf(&blow->to->unit)->hoplon)
        blow->crit = 0;
}

/* Nothing for a critical that was paid for, or a Bouquet would buy an encore and pay for it. The flowers wait for the
   next one. It doesn't add to a Show-Off either: the two pay 2 together. */
void Doses_SeeStrike(struct Strike * strike)
{
    if (!sBouquet || !strike->felled || strike->paidCrit || !IsOurs(strike->from) || IsOurs(strike->to)
        || !Twins_DownPays(strike->to))
        return;

    sBouquet = FALSE;
    Crowd_Cheer(BOUQUET_ROAR - Weapon_ShowsOff(strike));
}

/* ---------------------------------------------------------------- who and where */

static s8 IsOnTheSand(struct Unit * unit)
{
    return UNIT_IS_VALID(unit) && unit->curHP != 0 && !(unit->state & (US_DEAD | US_NOT_DEPLOYED | US_RESCUED));
}

static s8 IsShaken(struct Unit * unit)
{
    return Trouble_Count(unit) != 0 || Fighter_Of(unit)->offBalance;
}

/* Smelling Salts: the user, or one of ours beside them */
static void ListShaken(struct Unit * unit)
{
    int i;

    InitTargets(unit->xPos, unit->yPos);

    for (i = FACTION_BLUE + 1; i < FACTION_GREEN; i++)
    {
        struct Unit * other = GetUnit(i);

        if (IsOnTheSand(other) && IsShaken(other) && (other == unit || Charm_Reaches(unit, other->xPos, other->yPos)))
            AddTarget(other->xPos, other->yPos, i, 0);
    }
}

static void ListIfOpen(int x, int y)
{
    if (x >= 0 && y >= 0 && x < gBmMapSize.x && y < gBmMapSize.y && Trap_CanHide(x, y))
        AddTarget(x, y, 0, 0);
}

static void ListBeside(struct Unit * unit)
{
    InitTargets(unit->xPos, unit->yPos);

    ListIfOpen(unit->xPos, unit->yPos - 1);
    ListIfOpen(unit->xPos - 1, unit->yPos);
    ListIfOpen(unit->xPos + 1, unit->yPos);
    ListIfOpen(unit->xPos, unit->yPos + 1);
}

static void ListRivals(struct Unit * unit)
{
    int i;

    InitTargets(unit->xPos, unit->yPos);

    for (i = FACTION_RED + 1; i < FACTION_PURPLE; i++)
    {
        struct Unit * rival = GetUnit(i);

        if (IsOnTheSand(rival) && !(rival->state & US_HIDDEN)
            && RECT_DISTANCE(unit->xPos, unit->yPos, rival->xPos, rival->yPos) <= THROW_REACH)
            AddTarget(rival->xPos, rival->yPos, i, 0);
    }
}

static s8 IsWorn(int item)
{
    return item != 0 && Gear_KindOf(item) == GEAR_WEAPON && !(GetItemAttributes(item) & IA_UNBREAKABLE)
        && GetItemUses(item) < GetItemMaxUses(item);
}

static s8 AnythingWorn(struct Unit * unit)
{
    int i;

    for (i = 0; i < UNIT_ITEM_COUNT; i++)
        if (IsWorn(unit->items[i]))
            return TRUE;

    return FALSE;
}

/* ---------------------------------------------------------------- whether one can be used */

struct Use
{
    u8 item;
    u16 cant; /* MSG_: why not */
};

static CONST_DATA struct Use sUses[] = {
    { ITEM_ANTITOXIN, MSG_CANT_SALTS },
    { ITEM_PUREWATER, MSG_CANT_AGAIN },
    { ITEM_HOPLON_SHIELD, MSG_CANT_AGAIN },
    { ITEM_RAW_STEAK, MSG_CANT_STEAK },
    { ITEM_CALTROPS, MSG_CANT_CALTROPS },
    { ITEM_FIREBOMB, MSG_CANT_THROW },
    { ITEM_POWDER_KEG, MSG_CANT_THROW },
    { ITEM_WHETSTONE, MSG_CANT_WHETSTONE },
    { ITEM_FIREWATER, MSG_CANT_FIREWATER },
    { ITEM_BOUQUET, MSG_CANT_AGAIN },
    { ITEM_SMOKE_BOMB, MSG_CANT_AGAIN },
};

static const struct Use * UseOf(int item)
{
    int i;

    for (i = 0; i < ARRAY_COUNT(sUses); i++)
        if (sUses[i].item == ITEM_INDEX(item))
            return &sUses[i];

    return NULL;
}

static s8 HandIsFull(struct Unit * unit)
{
    return (*Charm_NotesOf(unit) & HAND_BUSY) != 0;
}

s8 Items_CanUse(struct Unit * unit, int item)
{
    if (HandIsFull(unit))
        return FALSE;

    switch (ITEM_INDEX(item))
    {
    case ITEM_ANTITOXIN:
        ListShaken(unit);
        return GetSelectTargetCount() != 0;

    case ITEM_PUREWATER:
        return DoseOf(unit)->water < WATER_TURNS;

    case ITEM_HOPLON_SHIELD:
        return !DoseOf(unit)->hoplon;

    case ITEM_RAW_STEAK:
        return Can_BeMended(unit);

    case ITEM_VULNERARY:
    case ITEM_ELIXIR:
        if (Bar_Covers(unit))
            return Can_BeMended(unit);
        break;

    case ITEM_CALTROPS:
        ListBeside(unit);
        return GetSelectTargetCount() != 0;

    case ITEM_FIREBOMB:
    case ITEM_POWDER_KEG:
        ListRivals(unit);
        return GetSelectTargetCount() != 0;

    case ITEM_WHETSTONE:
        return AnythingWorn(unit);

    case ITEM_FIREWATER:
        return !DoseOf(unit)->firewater && (Bar_Covers(unit) ? Crowd_Affords(BAR_PRICE) : unit->curHP > 1);

    case ITEM_BOUQUET:
        return !sBouquet;

    case ITEM_SMOKE_BOMB:
        return !Smoke_Covers(unit->xPos, unit->yPos);
    }

    return Old_CanUnitUseItem(unit, item);
}

int Items_WhyNot(struct Unit * unit, int item)
{
    const struct Use * use = UseOf(item);

    if (HandIsFull(unit))
        return MSG_CANT_HAND;

    return use != NULL ? use->cant : Old_GetItemCantUseMsgid(unit, item);
}

/* ---------------------------------------------------------------- choosing */

static void UseIt(void)
{
    gActionData.unitActionType = UNIT_ACTION_USE_ITEM;
}

static u8 Pick_Done(ProcPtr proc, struct SelectTarget * target)
{
    gActionData.targetIndex = target->uid;
    gActionData.xOther = target->x;
    gActionData.yOther = target->y;
    UseIt();

    return TARGETSELECTION_ACTION_ENDFAST | TARGETSELECTION_ACTION_END | TARGETSELECTION_ACTION_SE_6A | TARGETSELECTION_ACTION_CLEARBGS;
}

static u8 Pick_LookAt(ProcPtr proc, struct SelectTarget * target)
{
    return 0;
}

static CONST_DATA struct SelectInfo sPick = {
    .onEnd = SubtitleMapSelect_End,
    .onSwitchIn = Pick_LookAt,
    .onSelect = Pick_Done,
    .onCancel = GenericSelection_BackToUM,
};

static int BlastOf(int item)
{
    return ITEM_INDEX(item) == ITEM_POWDER_KEG ? KEG_BLAST : BOMB_BLAST;
}

/* Red wherever it will burn, for it burns friends too */
static u8 Throw_LookAt(ProcPtr proc, struct SelectTarget * target)
{
    HideMoveRangeGraphics();
    BmMapFill(gBmMapMovement, -1);
    BmMapFill(gBmMapRange, 0);
    MapAddInRange(target->x, target->y, BlastOf(gActiveUnit->items[gActionData.itemSlotIndex]), 1);
    DisplayMoveRangeGraphics(2);
    return 0;
}

/* The game takes only blue tiles away by itself */
static void Throw_Over(ProcPtr proc)
{
    HideMoveRangeGraphics();
    BG_Fill(gBG2TilemapBuffer, 0);
    BG_EnableSyncByMask(BG2_SYNC_BIT);
    SubtitleMapSelect_End(proc);
}

static CONST_DATA struct SelectInfo sThrow = {
    .onEnd = Throw_Over,
    .onSwitchIn = Throw_LookAt,
    .onSelect = Pick_Done,
    .onCancel = GenericSelection_BackToUM,
};

static void Ask(const struct SelectInfo * pick, int message)
{
    BmMapFill(gBmMapMovement, -1);
    StartSubtitleHelp(NewTargetSelection(pick), GetStringFromIndex(message));
}

/* The Whetstone asks which weapon */
static u8 Stone_IsShown(const struct MenuItemDef * def, int number)
{
    int item = gActiveUnit->items[number];

    if (item == 0 || Gear_KindOf(item) != GEAR_WEAPON)
        return MENU_NOTSHOWN;

    return IsWorn(item) ? MENU_ENABLED : MENU_DISABLED;
}

static int Stone_Draw(struct MenuProc * menu, struct MenuItemProc * row)
{
    int item = gActiveUnit->items[row->itemNumber];

    DrawItemMenuLineLong(&row->text, item, IsWorn(item), TILEMAP_LOCATED(gBG0TilemapBuffer, row->xTile, row->yTile));
    BG_EnableSyncByMask(BG0_SYNC_BIT);
    return 0;
}

static u8 Stone_Picked(struct MenuProc * menu, struct MenuItemProc * row)
{
    if (row->availability == MENU_DISABLED)
        return MENU_ACT_SND6B;

    gActionData.trapType = row->itemNumber;
    EndSubtitleHelp();
    UseIt();
    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6A | MENU_ACT_CLEAR | MENU_ACT_ENDFACE;
}

static u8 Stone_Back(struct MenuProc * menu, struct MenuItemProc * row)
{
    EndSubtitleHelp();
    return ItemMenu_ButtonBPressed(menu, row);
}

#define WEAPON { .name = "", .isAvailable = Stone_IsShown, .onDraw = Stone_Draw, .onSelected = Stone_Picked }

static CONST_DATA struct MenuItemDef sStoneRows[] = { WEAPON, WEAPON, WEAPON, WEAPON, WEAPON, { 0 } };

static CONST_DATA struct MenuDef sStoneMenu = {
    .rect = { 1, 3, 16, 0 },
    .menuItems = sStoneRows,
    .onBPress = Stone_Back,
};

void Items_Choose(struct Unit * unit, int item)
{
    if (UseOf(item) == NULL)
    {
        Old_DoItemUse(unit, item);
        return;
    }

    ClearBg0Bg1();
    EndFaceById(0);

    switch (ITEM_INDEX(item))
    {
    case ITEM_ANTITOXIN:
        ListShaken(unit);
        Ask(&sPick, MSG_ASK_SALTS);
        break;

    case ITEM_CALTROPS:
        ListBeside(unit);
        Ask(&sPick, MSG_ASK_CALTROPS);
        break;

    case ITEM_FIREBOMB:
    case ITEM_POWDER_KEG:
        ListRivals(unit);
        Ask(&sThrow, MSG_ASK_THROW);
        break;

    default:
        UseIt();
        break;
    }
}

/* The word Use, as in the original (ItemSubMenu_UseItem). It closes every menu, so the Whetstone's opens after that. */
u8 Items_PickUse(struct MenuProc * menu, struct MenuItemProc * row)
{
    int item = gActiveUnit->items[gActionData.itemSlotIndex];

    if (row->availability == MENU_DISABLED)
    {
        MenuFrozenHelpBox(menu, GetItemCantUseMsgid(gActiveUnit, item));
        return MENU_ACT_SND6B;
    }

    ClearBg0Bg1();

    if (ITEM_INDEX(item) != ITEM_WHETSTONE)
        DoItemUse(gActiveUnit, item);

    PlaySoundEffect(SONG_SE_SYS_WINDOW_SELECT1);
    SetTextFont(NULL);
    ResetTextFont();
    EndAllMenus();

    if (ITEM_INDEX(item) == ITEM_WHETSTONE)
        StartSubtitleHelp(StartOrphanMenu(&sStoneMenu), GetStringFromIndex(MSG_ASK_WHETSTONE));

    return MENU_ACT_SKIPCURSOR | MENU_ACT_ENDFACE;
}

/* ---------------------------------------------------------------- doing it */

static void UsedUp(struct Unit * unit)
{
    int slot = gActionData.itemSlotIndex;

    unit->items[slot] = GetItemAfterUse(unit->items[slot]);
    UnitRemoveInvalidItems(unit);
}

/* The original's water that glitters over someone, for whatever is drunk or worn */
static void Glitter(ProcPtr proc)
{
    BattleInitItemEffect(gActiveUnit, gActionData.itemSlotIndex);
    gBattleActor.weaponBefore = ITEM_PUREWATER;
    BattleApplyItemEffect(proc);
    BeginBattleAnimations();
}

static void Burn(struct Unit * by, int x, int y, int blast)
{
    int i;

    for (i = FACTION_BLUE + 1; i < FACTION_PURPLE; i++)
    {
        struct Unit * unit = GetUnit(i);

        if (IsOnTheSand(unit) && RECT_DISTANCE(unit->xPos, unit->yPos, x, y) <= blast)
            Trouble_Give(unit, TROUBLE_BURNING, by);
    }
}

static CONST_DATA struct PopupInstruction sPopupSharp[] = {
    POPUP_SOUND(SONG_5A),
    POPUP_ITEM_ICON,
    POPUP_SPACE(1),
    POPUP_COLOR(TEXT_COLOR_SYSTEM_BLUE),
    POPUP_ITEM_NAME,
    POPUP_COLOR(TEXT_COLOR_SYSTEM_WHITE),
    POPUP_MSG(MSG_SHARPENED),
    POPUP_END
};

#define POPUP_FRAMES 80

static void Sharpen(ProcPtr proc, struct Unit * unit)
{
    int item = unit->items[gActionData.trapType];
    int uses = GetItemUses(item) + WHETSTONE_USES;

    if (uses > GetItemMaxUses(item))
        uses = GetItemMaxUses(item);

    unit->items[gActionData.trapType] = ITEM_INDEX(item) | uses << 8;
    SetPopupItem(item);
    NewPopup_Simple(sPopupSharp, POPUP_FRAMES, 0, proc);
}

void Items_Use(ProcPtr proc)
{
    struct Unit * unit = GetUnit(gActionData.subjectIndex);
    int item = unit->items[gActionData.itemSlotIndex];
    int costs;

    if (UseOf(item) == NULL)
    {
        Old_ActionStaffDoorChestUseItem(proc);
        return;
    }

    gBattleActor.hasItemEffectTarget = FALSE;
    gBattleTarget.statusOut = -1;

    switch (ITEM_INDEX(item))
    {
    case ITEM_ANTITOXIN:
        Trouble_EndAll(GetUnit(gActionData.targetIndex));
        Fighter_Of(GetUnit(gActionData.targetIndex))->offBalance = FALSE;
        Glitter(proc);
        break;

    case ITEM_PUREWATER:
        DoseOf(unit)->water = WATER_TURNS;
        Glitter(proc);
        break;

    case ITEM_HOPLON_SHIELD:
        DoseOf(unit)->hoplon = TRUE;
        Glitter(proc);
        break;

    case ITEM_BOUQUET:
        sBouquet = TRUE;
        Glitter(proc);
        break;

    case ITEM_FIREWATER:
        DoseOf(unit)->firewater = TRUE;
        costs = Bar_Covers(unit) ? BAR_PRICE : A_Third(GetUnitMaxHp(unit));
        Harm_Later(unit, NULL, costs < unit->curHP ? costs : unit->curHP - 1, HARM_PRICE);
        Glitter(proc);
        break;

    case ITEM_RAW_STEAK:
        ExecVulneraryItem(proc, (GetUnitMaxHp(unit) + 1) / 2);
        break;

    case ITEM_CALTROPS:
        Trap_Hide(gActionData.xOther, gActionData.yOther, TRAP_KIND_SPIKES, unit);
        PlaySoundEffect(SONG_B1);
        UsedUp(unit);
        break;

    case ITEM_FIREBOMB:
    case ITEM_POWDER_KEG:
        UsedUp(unit);
        StartFireTrapAnim(proc, gActionData.xOther, gActionData.yOther);
        Burn(unit, gActionData.xOther, gActionData.yOther, BlastOf(item));
        break;

    case ITEM_WHETSTONE:
        Sharpen(proc, unit);
        UsedUp(unit);
        break;

    case ITEM_SMOKE_BOMB:
        Smoke_At(gActionData.xMove, gActionData.yMove);
        PlaySoundEffect(SONG_BA);
        UsedUp(unit);
        break;
    }
}
