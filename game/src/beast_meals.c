/* Eating in a fight: off the sand, and out of the noble's hands. docs/arena/HOUSES.md */

#include "beasts.h"
#include "builds.h"
#include "gear.h"
#include "consumables.h"
#include "houses.h"
#include "loot.h"
#include "powers.h"
#include "rest.h"
#include "trouble.h"
#include "bb.h"
#include "bm.h"
#include "bmio.h"
#include "bmitem.h"
#include "bmmap.h"
#include "bmmind.h"
#include "bmudisp.h"
#include "bmarena.h"
#include "bmtarget.h"
#include "hardware.h"
#include "icon.h"
#include "popup.h"
#include "soundwrapper.h"
#include "uimenu.h"
#include "uiselecttarget.h"
#include "bmmenu.h"
#include "unitinfowindow.h"
#include "constants/songs.h"

#define TAKEN_ACTION_SAND (1 << 5) /* as loot.c has it */
#define POPUP_FRAMES 80

void ClearBg0Bg1(void);
void Old_TryAddUnitToTradeTargetList(struct Unit * unit);
u8 Old_ItemCommandUsability(const struct MenuItemDef * def, int number);

/* ---------------------------------------------------------------- off the sand */

/* A beast doesn't eat what fell out of the noble's own hands. */
static bool IsFood(struct OnSand * thing)
{
    return thing != NULL && Beast_CanEat(thing->item) && thing->owner != FACTION_BLUE + 1;
}

/* Told once whoever acts is done */
static void SaysMeal(struct Unit * unit, int item, int before)
{
    int food = Food_Of(item);

    News_Say(unit, food != FORM_NONE ? MSG_NEWS_ATE : MSG_NEWS_ATE_STONE, food != FORM_NONE ? Form_Message(food) : 0);

    if (Claws_Might(Beast_Claws(unit)) > before)
        News_Say(unit, MSG_NEWS_BITES, 0);
}

static void EatsUp(struct Unit * unit, struct OnSand * thing)
{
    struct Taken taken;
    int before = Claws_Might(Beast_Claws(unit));

    Beast_Eats(unit, thing->item);
    SaysMeal(unit, thing->item, before);
    thing->item = 0;

    /* What it took is what it bites with from now on. So a Thief among them bites harder. */
    taken.unit = unit;
    taken.item = Beast_Claws(unit);
    Tell_taken(&taken);
}

static void SaysEaten(ProcPtr proc, struct Unit * unit, int item)
{
    static CONST_DATA struct PopupInstruction words[] = {
        POPUP_SOUND(SONG_5C),
        POPUP_COLOR(TEXT_COLOR_SYSTEM_BLUE),
        POPUP_UNIT_NAME,
        POPUP_COLOR(TEXT_COLOR_SYSTEM_WHITE),
        POPUP_MSG(MSG_BEAST_EATS),
        POPUP_COLOR(TEXT_COLOR_SYSTEM_BLUE),
        POPUP_ITEM_NAME,
        POPUP_SPACE(1),
        POPUP_ITEM_ICON,
        POPUP_END
    };

    SetPopupUnit(unit);
    SetPopupItem(item);
    NewPopup_Simple(words, POPUP_FRAMES, 0, proc);
}

/* A beast never picks anything up. */
void Beasts_SeeSandEnd(struct SandEnd * end)
{
    int item = end->thing->item;

    if (end->handled || !Is_OurBeast(end->unit))
        return;

    end->handled = TRUE;

    if (IsFood(end->thing))
    {
        EatsUp(end->unit, end->thing);
        SaysEaten(end->proc, end->unit, item);
    }
}

static u8 Eat_IsAvailable(const struct MenuItemDef * def, int number)
{
    return Is_OurBeast(gActiveUnit) && !(gActiveUnit->state & US_CANTOING) && IsFood(Sand_InReach()) ? MENU_ENABLED
        : MENU_NOTSHOWN;
}

/* As free as taking something: the menu comes back, but walking back is over. */
static u8 Eat_Chosen(struct MenuProc * menu, struct MenuItemProc * item)
{
    EatsUp(gActiveUnit, Sand_InReach());
    gBmSt.taken_action |= TAKEN_ACTION_SAND;
    gActionData.unitActionType = UNIT_ACTION_TRADED_SUPPLY;
    PlaySoundEffect(SONG_5C);

    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_CLEAR;
}

CONST_DATA struct MenuItemDef gEatCommand = {
    .name = "Eat",
    .helpMsgId = MSG_EAT_HELP,
    .isAvailable = Eat_IsAvailable,
    .onSelected = Eat_Chosen,
};

/* ---------------------------------------------------------------- the noble feeds one */

SCRATCH_DATA static u8 sSlot = 0; /* of what was picked in the menu, while whom it is for isn't yet */

static bool IsMedicine(int item)
{
    return ITEM_INDEX(item) == ITEM_VULNERARY || ITEM_INDEX(item) == ITEM_ELIXIR || ITEM_INDEX(item) == ITEM_RAW_STEAK;
}

static bool IsFor(struct Unit * unit, int item)
{
    if (!Is_OurBeast(unit) || !Is_OnSand(unit) || !Charm_Reaches(gActiveUnit, unit->xPos, unit->yPos))
        return FALSE;

    /* Medicine is an item, and a hand that has done its work holds no second one */
    return Beast_CanEat(item)
        || (IsMedicine(item) && unit->curHP < unit->maxHP && !(*Charm_NotesOf(gActiveUnit) & HAND_BUSY));
}

static void ListFor(int item)
{
    int i;

    InitTargets(gActiveUnit->xPos, gActiveUnit->yPos);

    for (i = FACTION_BLUE + 1; i <= TEAM_MOST; i++)
        if (IsFor(GetUnit(i), item))
            AddTarget(GetUnit(i)->xPos, GetUnit(i)->yPos, i, 0);
}

/* The last weapon that the noble can fight with is not food: fed by mistake, they would stand there with bare hands. */
static bool IsLastWeapon(int number)
{
    int i;

    if (!Beast_CanEat(gActiveUnit->items[number]) || !Gear_CanUse(gActiveUnit, gActiveUnit->items[number]))
        return FALSE;

    for (i = 0; i < UNIT_ITEM_COUNT; i++)
        if (i != number && gActiveUnit->items[i] != 0 && Gear_KindOf(gActiveUnit->items[i]) == GEAR_WEAPON
            && Gear_CanUse(gActiveUnit, gActiveUnit->items[i]))
            return FALSE;

    return TRUE;
}

static u8 Item_IsAvailable(const struct MenuItemDef * def, int number)
{
    int item = gActiveUnit->items[number];

    if (item == 0 || IsLastWeapon(number))
        return MENU_NOTSHOWN;

    ListFor(item);
    return GetSelectTargetCount() != 0 ? MENU_ENABLED : MENU_NOTSHOWN;
}

static int Item_Draw(struct MenuProc * menu, struct MenuItemProc * item)
{
    DrawItemMenuLine(&item->text, gActiveUnit->items[item->itemNumber], TRUE,
        gBG0TilemapBuffer + TILEMAP_INDEX(item->xTile, item->yTile));
    BG_EnableSyncByMask(BG0_SYNC_BIT);
    return 0;
}

static void Picking_Begin(ProcPtr proc)
{
    StartUnitHpStatusInfoWindow(proc);
    StartSubtitleHelp(proc, GetStringFromIndex(MSG_FEED_WHO));
}

static void Picking_End(ProcPtr proc)
{
    EndSubtitleHelp();
    ClearBg0Bg1();
}

static u8 Picking_LookAt(ProcPtr proc, struct SelectTarget * target)
{
    ChangeActiveUnitFacing(target->x, target->y);
    RefreshUnitHpStatusInfoWindow(GetUnit(target->uid));
    return 0;
}

static u8 Picking_Done(ProcPtr proc, struct SelectTarget * target)
{
    struct Unit * unit = GetUnit(target->uid);
    int item = gActiveUnit->items[sSlot];
    int amount = A_Third(unit->maxHP);
    bool isFree = ITEM_INDEX(item) == ITEM_RAW_STEAK;

    gActionData.unitActionType = UNIT_ACTION_WAIT;

    if (Beast_CanEat(item))
    {
        int before = Claws_Might(Beast_Claws(unit));

        Beast_Digests(unit, Team_Mate(unit), item);
        SaysMeal(unit, item, before);
        UnitRemoveItem(gActiveUnit, sSlot);
    }
    else
    {
        gActiveUnit->items[sSlot] = GetItemAfterUse(item);
        UnitRemoveInvalidItems(gActiveUnit);

        if (ITEM_INDEX(item) == ITEM_ELIXIR)
            amount = unit->maxHP;
        if (isFree)
            amount = (unit->maxHP + 1) / 2;
        else if (Charm_HasSpareHand(gActiveUnit))
        {
            Charm_UseSpareHand(gActiveUnit);
            isFree = TRUE;
        }
    }

    if (isFree)
    {
        /* the menu comes back */
        unit->curHP += amount;
        if (unit->curHP > unit->maxHP)
            unit->curHP = unit->maxHP;

        gBmSt.taken_action |= TAKEN_ACTION_SAND;
        gActionData.unitActionType = UNIT_ACTION_TRADED_SUPPLY;
        PlaySoundEffect(SONG_5C);
    }
    else
    {
        Power_Heals(gActiveUnit, unit, amount);
        PlaySoundEffect(SONG_5C);
    }

    return TARGETSELECTION_ACTION_END | TARGETSELECTION_ACTION_ENDFAST | TARGETSELECTION_ACTION_CLEARBGS;
}

static CONST_DATA struct SelectInfo sPicking = {
    .onInit = Picking_Begin,
    .onEnd = Picking_End,
    .onSwitchIn = Picking_LookAt,
    .onSelect = Picking_Done,
    .onCancel = GenericSelection_BackToUM,
};

static u8 Item_Chosen(struct MenuProc * menu, struct MenuItemProc * item)
{
    sSlot = item->itemNumber;
    ClearBg0Bg1();
    ListFor(gActiveUnit->items[sSlot]);
    NewTargetSelection(&sPicking);

    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6A;
}

#define ITEM { .name = "", .isAvailable = Item_IsAvailable, .onDraw = Item_Draw, .onSelected = Item_Chosen }

static CONST_DATA struct MenuItemDef sItems[] = { ITEM, ITEM, ITEM, ITEM, ITEM, { 0 } };

static CONST_DATA struct MenuDef sItemMenu = {
    { 1, 1, 14, 0 }, 0, sItems, 0, 0, 0, ItemMenu_ButtonBPressed, 0, 0,
};

static u8 Feed_IsAvailable(const struct MenuItemDef * def, int number)
{
    int i;

    if (gRun.house != HOUSE_BEASTMASTER || !Is_OurPerson(gActiveUnit) || gActiveUnit->index != FACTION_BLUE + 1
        || (gActiveUnit->state & (US_HAS_MOVED | US_CANTOING)))
        return MENU_NOTSHOWN;

    for (i = 0; i < UNIT_ITEM_COUNT; i++)
        if (Item_IsAvailable(NULL, i) == MENU_ENABLED)
            return MENU_ENABLED;

    return MENU_NOTSHOWN;
}

static u8 Feed_Chosen(struct MenuProc * menu, struct MenuItemProc * item)
{
    ResetIconGraphics();
    LoadIconPalettes(4);
    ResetTextFont();
    StartOrphanMenu(&sItemMenu);

    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6A | MENU_ACT_CLEAR;
}

CONST_DATA struct MenuItemDef gFeedCommand = {
    .name = "Feed",
    .helpMsgId = MSG_FEED_HELP,
    .isAvailable = Feed_IsAvailable,
    .onSelected = Feed_Chosen,
};

/* ---------------------------------------------------------------- nothing changes hands */

void Beasts_ListForTrade(struct Unit * unit)
{
    if (!Is_Beast(unit) && !Is_Beast(gSubjectUnit))
        Old_TryAddUnitToTradeTargetList(unit);
}

/* All that a beast has is its claws. */
u8 Beasts_CanLookAtItems(const struct MenuItemDef * def, int number)
{
    return Is_Beast(gActiveUnit) ? MENU_NOTSHOWN : Old_ItemCommandUsability(def, number);
}
