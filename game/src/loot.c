/* What lies on the sand. When someone falls, their weapon stays there, and whoever of ours ends a move on it takes
   it. */

#include "loot.h"
#include "bosses.h"
#include "beasts.h"
#include "moving.h"
#include "classes.h"
#include "pasts.h"
#include "weapons.h"
#include "collector.h"
#include "bm.h"
#include "bmitem.h"
#include "bb.h"
#include "bmmenu.h"
#include "bmmap.h"
#include "bmmind.h"
#include "bmudisp.h"
#include "cp_common.h"
#include "ctc.h"
#include "floor.h"
#include "gear.h"
#include "hardware.h"
#include "icon.h"
#include "statscreen.h"
#include "popup.h"
#include "soundwrapper.h"
#include "uimenu.h"
#include "variables.h"
#include "constants/songs.h"

#define TAKEN_ACTION_SAND (1 << 5) /* the game uses the first four, traps the next */

/* Room for drawings that the arena leaves free: two rows, so 14 things and the marks of trouble.c. And the colors of
   weather, which no arena has. */
#define TILE 0x280
#define COLORS 10
#define MOST_UPLOADS 4

RUN_DATA struct OnSand gSand[MOST_SAND] = { 0 };

SCRATCH_DATA static u8 sUploads = 0; /* this frame. The game has room for 32 of all kinds */

extern struct PopupInstruction CONST_DATA PopupScr_GotItem[];

void Old_PutUnitSpritesOam(void);

/* ------------------------------------------------------------------------------------------- what is there */

struct OnSand * Sand_At(int x, int y)
{
    int i;

    for (i = 0; i < MOST_SAND; i++)
        if (gSand[i].item != 0 && gSand[i].x == x && gSand[i].y == y)
            return &gSand[i];

    return NULL;
}

void Sand_Forget(void)
{
    CpuFill16(0, gSand, sizeof(gSand));
}

/* Where someone falls it may lie under whoever comes next. Beside them it has to be a free tile. The one who acts is
   on no map until they are done, and would pick it up without a word. */
static s8 HasRoom(int x, int y, int distance)
{
    if (x < 0 || y < 0 || x >= gBmMapSize.x || y >= gBmMapSize.y)
        return FALSE;

    if (distance != 0 && gActiveUnit != NULL && gActiveUnit->xPos == x && gActiveUnit->yPos == y)
        return FALSE;

    return Floor_IsOpen(x, y) && Sand_At(x, y) == NULL && (distance == 0 || gBmMapUnit[y][x] == 0);
}

static s8 DropFrom(int distance, int x, int y, int item, int from, int owner)
{
    int i, dx, dy;

    for (i = 0; i < MOST_SAND && gSand[i].item != 0; i++)
        ;

    if (i == MOST_SAND || item == 0)
        return FALSE;

    for (; distance < gBmMapSize.x + gBmMapSize.y; distance++)
    {
        for (dy = -distance; dy <= distance; dy++)
        {
            for (dx = -distance; dx <= distance; dx++)
            {
                if (ABS(dx) + ABS(dy) != distance || !HasRoom(x + dx, y + dy, distance))
                    continue;

                gSand[i].item = item;
                gSand[i].x = x + dx;
                gSand[i].y = y + dy;
                gSand[i].from = from;
                gSand[i].owner = owner;
                return TRUE;
            }
        }
    }

    return FALSE;
}

s8 Sand_Drop(int x, int y, int item, int from, int owner)
{
    return DropFrom(0, x, y, item, from, owner);
}

s8 Sand_DropBeside(int x, int y, int item, int from, int owner)
{
    return DropFrom(1, x, y, item, from, owner);
}

void Sand_LeavesHoles(void)
{
    int i;

    for (i = 0; i < MOST_SAND; i++)
    {
        struct OnSand thing = gSand[i];

        if (thing.item == 0 || Floor_IsOpen(thing.x, thing.y))
            continue;

        gSand[i].item = 0;

        if (!Sand_DropBeside(thing.x, thing.y, thing.item, thing.from, thing.owner))
            gSand[i] = thing; /* it is still the team's after the bout */
    }
}

s8 Sand_Give(struct Unit * unit, struct OnSand * thing)
{
    struct Taken taken;

    Collector_ForgetsUsedUp();

    if (!UnitAddItem(unit, thing->item))
        return FALSE;

    if (thing->from != FROM_SWAP && !(thing->from == FROM_COLLECTORS_CROWD && thing->owner != 0))
    {
        taken.unit = unit;
        taken.item = thing->item;
        Tell_taken(&taken);
    }

    if (thing->from == FROM_COLLECTORS_CROWD && UNIT_FACTION(unit) == FACTION_BLUE)
        Collector_SeesTaken(unit, thing->item);
    else
        Collector_SeesOwn(unit, thing->item, 1);

    thing->item = 0;
    return TRUE;
}

/* ------------------------------------------------------------------------------------------------ falling */

/* Our dead drop the weapon in their hand, rivals all they have. A captain's is up to the player. Whoever the crowd saves
   keeps theirs, unless it is the crowd's own. */
void Sand_SeesFall(struct Fall * fall)
{
    struct Unit * unit = fall->unit;
    int ours = UNIT_FACTION(unit) == FACTION_BLUE;
    int i;

    if ((!ours && Captain_Is(unit)) || Is_Risen(unit)) /* what the risen carry lies there since they fell first */
        return;

    if (Fighter_Of(unit)->disarmed) /* theirs lies there already */
        Weapon_LoseStandIn(unit);

    for (i = 0; i < UNIT_ITEM_COUNT && unit->items[i] != 0; )
    {
        int item = unit->items[i];
        s8 borrowed;

        if (Is_Claw(item) || (ours && !(GetItemAttributes(item) & IA_WEAPON)))
        {
            i++;
            continue;
        }

        borrowed = ours && Collector_TakesBack(unit, item);

        if (ours && fall->spared && !borrowed)
            return;

        if (!Sand_Drop(unit->xPos, unit->yPos, ours ? item : Weapon_AsLoot(item),
                borrowed ? FROM_COLLECTORS_CROWD : FROM_FALLEN, ours ? unit->index : 0))
        {
            i++;
            continue;
        }

        UnitRemoveItem(unit, i);

        if (ours && !borrowed)
            Collector_SeesOwn(unit, item, -1);

        if (ours)
            return;
    }
}

/* What nobody took goes back to whoever of ours dropped it, the dead too: their gear stays with the team. But the crowd
   wants its own back. What is the team's own waits for bout_won. */
void Sand_BoutEnds(void)
{
    int i;

    for (i = 0; i < MOST_SAND; i++)
    {
        struct Unit * unit;

        if (gSand[i].item != 0 && gSand[i].owner == TEAMS_OWN)
            continue;

        unit = gSand[i].item != 0 && gSand[i].owner != 0 && gSand[i].from != FROM_COLLECTORS_CROWD
            ? GetUnit(gSand[i].owner) : NULL;

        if (unit != NULL && UNIT_IS_VALID(unit) && !Sand_Give(unit, &gSand[i]))
        {
            gSand[i].owner = TEAMS_OWN; /* they swapped so often that they can't hold it all */
            continue;
        }

        gSand[i].item = 0;
    }
}

/* Only now does the rest know which bout it follows. */
void Sand_BoutWon(void)
{
    int i;

    for (i = 0; i < MOST_SAND; i++)
        if (gSand[i].item != 0)
            Gear_Keep(gSand[i].item);

    Sand_Forget();
}

/* ------------------------------------------------------------------------------------------------- taking */

/* What the active one can take: what they stand on, or the nearest weapon as far as they reach. */
struct OnSand * Sand_InReach(void)
{
    struct OnSand * best = Sand_At(gActiveUnit->xPos, gActiveUnit->yPos);
    int i, nearest = Past_Reach(gActiveUnit) + 1;

    if (best != NULL)
        return best;

    for (i = 0; i < MOST_SAND; i++)
    {
        int distance = RECT_DISTANCE(gSand[i].x, gSand[i].y, gActiveUnit->xPos, gActiveUnit->yPos);

        if (gSand[i].item != 0 && distance < nearest && (GetItemAttributes(gSand[i].item) & IA_WEAPON)
            && gBmMapUnit[gSand[i].y][gSand[i].x] == 0)
        {
            best = &gSand[i];
            nearest = distance;
        }
    }

    return best;
}

static u8 Take_IsAvailable(const struct MenuItemDef * def, int number)
{
    if (Sand_InReach() == NULL || Is_Beast(gActiveUnit) || Is_Risen(gActiveUnit) || (gActiveUnit->state & US_CANTOING))
        return MENU_NOTSHOWN;

    if (Gear_HasHandsFor(gActiveUnit, Sand_InReach()->item)
        || Gear_Held(gActiveUnit, Gear_KindOf(Sand_InReach()->item)) != 0)
        return MENU_ENABLED;

    return MENU_DISABLED;
}

/* ---------------------------------------------------------------- with full hands they leave something for it */

static u8 Leave_IsAvailable(const struct MenuItemDef * def, int number)
{
    int item = gActiveUnit->items[number];

    return item != 0 && Gear_KindOf(item) == Gear_KindOf(Sand_InReach()->item) ? MENU_ENABLED : MENU_NOTSHOWN;
}

static int Leave_Draw(struct MenuProc * menu, struct MenuItemProc * item)
{
    DrawItemMenuLine(&item->text, gActiveUnit->items[item->itemNumber], TRUE,
        gBG0TilemapBuffer + TILEMAP_INDEX(item->xTile, item->yTile));
    BG_EnableSyncByMask(BG0_SYNC_BIT);
    return 0;
}

static u8 Leave_Help(struct MenuProc * menu, struct MenuItemProc * item)
{
    StartItemHelpBox(item->xTile * 8, item->yTile * 8, gActiveUnit->items[item->itemNumber]);
    return 0;
}

static u8 Take_IsDone(void)
{
    gBmSt.taken_action |= TAKEN_ACTION_SAND;
    gActionData.unitActionType = UNIT_ACTION_TRADED_SUPPLY;
    PlaySoundEffect(SONG_5A);

    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_CLEAR;
}

/* They trade places. Ours lies where the other one did, also if that is a few tiles away. */
static u8 Leave_Chosen(struct MenuProc * menu, struct MenuItemProc * item)
{
    struct OnSand * thing = Sand_InReach();
    int slot = item->itemNumber;
    struct OnSand left;

    left.item = gActiveUnit->items[slot];
    left.x = thing->x;
    left.y = thing->y;
    left.from = Collector_IsPutDown(gActiveUnit, slot) ? FROM_COLLECTORS_CROWD : FROM_SWAP;
    left.owner = gActiveUnit->index;

    if (left.from == FROM_SWAP)
        Collector_SeesOwn(gActiveUnit, left.item, -1);

    UnitRemoveItem(gActiveUnit, slot);
    Sand_Give(gActiveUnit, thing);
    *thing = left;

    return Take_IsDone();
}

/* Says what they would get: the box in the corner only knows its kind. */
static void Leave_Ask(ProcPtr menu)
{
    SCRATCH_DATA static char words[48] = { 0 };
    char * to = words;
    const char * from;

    for (from = GetStringFromIndex(MSG_TAKE_SWAPS); *from > 1; from++)
        *to++ = *from;
    for (from = GetItemName(Sand_InReach()->item); *from > 1 && to < words + sizeof(words) - 2; from++)
        *to++ = *from;
    *to++ = '?';
    *to = 0;

    StartSubtitleHelp(menu, words);
}

static void Leave_Ends(struct MenuProc * menu)
{
    EndSubtitleHelp();
}

#define LEAVE { .name = "", .isAvailable = Leave_IsAvailable, .onDraw = Leave_Draw, .onSelected = Leave_Chosen }

static CONST_DATA struct MenuItemDef sLeaveRows[] = { LEAVE, LEAVE, LEAVE, LEAVE, LEAVE, { 0 } };

static CONST_DATA struct MenuDef sLeaveMenu = {
    .rect = { 1, 3, 14, 0 },
    .menuItems = sLeaveRows,
    .onEnd = Leave_Ends,
    .onBPress = ItemMenu_ButtonBPressed,
    .onRPress = MenuAutoHelpBoxSelect,
    .onHelpBox = Leave_Help,
};

/* It is free: the menu comes back, as it does after a visit to the supplies, but walking back is over. */
static u8 Take_Chosen(struct MenuProc * menu, struct MenuItemProc * item)
{
    if (item->availability == MENU_DISABLED)
    {
        MenuFrozenHelpBox(menu, MSG_TAKE_FULL);
        return MENU_ACT_SND6B;
    }

    if (!Gear_HasHandsFor(gActiveUnit, Sand_InReach()->item))
    {
        ResetTextFont();
        Leave_Ask(StartSemiCenteredOrphanMenu(&sLeaveMenu, gBmSt.cursorTarget.x - gBmSt.camera.x, 1, 15));
        return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6A | MENU_ACT_CLEAR;
    }

    Sand_Give(gActiveUnit, Sand_InReach());
    return Take_IsDone();
}

CONST_DATA struct MenuItemDef gTakeCommand = {
    .name = "Take",
    .helpMsgId = MSG_TAKE_HELP,
    .isAvailable = Take_IsAvailable,
    .onSelected = Take_Chosen,
};

/* Someone took something: also for the Collector. */
static CONST_DATA struct PopupInstruction sPopupTaken[] = {
    POPUP_SOUND(SONG_5C),
    POPUP_COLOR(TEXT_COLOR_SYSTEM_BLUE),
    POPUP_UNIT_NAME,
    POPUP_COLOR(TEXT_COLOR_SYSTEM_WHITE),
    POPUP_MSG(MSG_RIVAL_TAKES),
    POPUP_COLOR(TEXT_COLOR_SYSTEM_BLUE),
    POPUP_ITEM_NAME,
    POPUP_SPACE(1),
    POPUP_ITEM_ICON,
    POPUP_END
};

#define POPUP_FRAMES 80

void Sand_SaysTaken(ProcPtr proc, struct Unit * unit, int item)
{
    SetPopupUnit(unit);
    SetPopupItem(item);
    NewPopup_Simple(sPopupTaken, POPUP_FRAMES, 0, proc);
}

/* Not the game's own box for this: that one hands the thing over too, and as good as new. */
void Sand_SaysGot(ProcPtr proc, int item)
{
    SetPopupItem(item);
    NewPopup_Simple(PopupScr_GotItem, POPUP_FRAMES, 0, proc);
}

/* Whoever lost their weapon goes for any that they can fight with. But what is the team's stays there for the team. */
static s8 IsMissed(struct Unit * unit, struct OnSand * thing)
{
    return UNIT_FACTION(unit) == FACTION_RED && Fighter_Of(unit)->disarmed && thing->owner == 0
        && (GetItemAttributes(thing->item) & IA_WEAPON) && Gear_CanUse(unit, thing->item);
}

/* Rivals only care for gifts, unless they have lost their weapon. */
static bool Tempts(struct Unit * rival, struct OnSand * thing)
{
    return IsMissed(rival, thing) || (thing->from == FROM_GIFT && GetUnitItemCount(rival) != UNIT_ITEM_COUNT);
}

/* It lay under them as their go began */
void Sand_SeesBegin(struct Begins * begins)
{
    struct OnSand * thing = Sand_At(begins->unit->xPos, begins->unit->yPos);

    if (thing != NULL && !Is_Risen(begins->unit) && Tempts(begins->unit, thing))
        begins->takes = TRUE;
}

static void PickUp(ProcPtr proc)
{
    struct SandEnd end;
    struct Unit * unit = gActiveUnit;
    int item;

    if (!UNIT_IS_VALID(unit) || unit->curHP == 0 || (unit->state & (US_DEAD | US_NOT_DEPLOYED | US_RESCUED)))
        return;

    if (Is_Risen(unit)) /* they are gone with the bout, and it would be too */
        return;

    end.thing = Sand_At(unit->xPos, unit->yPos);

    if (end.thing == NULL)
        return;

    end.proc = proc;
    end.unit = unit;
    end.handled = FALSE;
    Tell_sand_end(&end);

    if (end.handled)
        return;

    item = end.thing->item;

    if (IsMissed(unit, end.thing))
    {
        Weapon_LoseStandIn(unit);
        Fighter_Of(unit)->disarmed = FALSE;
        Sand_Give(unit, end.thing);
        Sand_SaysTaken(proc, unit, item);
        return;
    }

    if (UNIT_FACTION(unit) == FACTION_BLUE)
    {
        if (gActionData.unitActionType == UNIT_ACTION_COMBAT) /* they could have picked Take, and didn't */
            return;

        if (!Gear_HasHandsFor(unit, item))
            return;

        Sand_Give(unit, end.thing);
        Sand_SaysGot(proc, item);
    }
    else if (Tempts(unit, end.thing))
    {
        Sand_Give(unit, end.thing);
        Sand_SaysTaken(proc, unit, item);
    }
}

/* Everyone's move ends here. */
void Sand_SeesMoveEnd(ProcPtr proc)
{
    int x = gActiveUnit->xPos, y = gActiveUnit->yPos;

    PickUp(proc);

    /* Only once it is gone, or they'd take it for ever */
    if (gPlaySt.faction == FACTION_RED && gAiDecision.actionId == AI_TAKES && Sand_At(x, y) == NULL)
        Rival_GoesAgain(0);
}

/* With nobody to attack, a rival goes for a gift in reach, or for a weapon if theirs is gone. */
void Sand_TemptsRival(struct Errand * errand)
{
    int i;

    if (errand->found)
        return;

    for (i = 0; i < MOST_SAND; i++)
    {
        if (gSand[i].item == 0)
            continue;

        if (Tempts(errand->unit, &gSand[i]) && Rival_CanStopAt(errand->unit, gSand[i].x, gSand[i].y))
        {
            errand->found = TRUE;
            errand->x = gSand[i].x;
            errand->y = gSand[i].y;
            return;
        }
    }
}

/* ------------------------------------------------------------------------------------------------ showing */

void Sand_MapStarts(void)
{
    ApplyPalette(item_icon_palette[0], 0x10 + COLORS);
}

void Old_RefreshBMapGraphics(void);

void Sand_MapIsBack(void)
{
    Old_RefreshBMapGraphics();
    Sand_MapStarts();
}

/* Battles and whole screens draw over ours, and don't say so. So look each time. TRUE if the icon is there. */
static s8 IsDrawn(const u32 * icon, int tile)
{
    const u32 * top = OBJ_CHR_ADDR(tile);
    const u32 * bottom = OBJ_CHR_ADDR(tile + 0x20);
    int i;

    for (i = 0; i < 2 * CHR_SIZE / 4; i++)
    {
        if (top[i] != icon[i] || bottom[i] != icon[2 * CHR_SIZE / 4 + i])
        {
            if (sUploads < MOST_UPLOADS)
            {
                RegisterDataMove(icon, OBJ_CHR_ADDR(tile), 2 * CHR_SIZE);
                RegisterDataMove(icon + 2 * CHR_SIZE / 4, OBJ_CHR_ADDR(tile + 0x20), 2 * CHR_SIZE);
                sUploads++;
            }

            return FALSE; /* it is there from the next frame on */
        }
    }

    return TRUE;
}

static void Put(int place, int item, int x, int y, int rise)
{
    int tile = TILE + place * 2;

    if (!IsDrawn((const u32 *) (item_icon_tiles + GetItemIconId(item) * 4 * CHR_SIZE), tile))
        return;

    x = x * 16 - gBmSt.camera.x;
    y = y * 16 - gBmSt.camera.y;

    if (x < -16 || x > DISPLAY_WIDTH || y < -16 || y > DISPLAY_HEIGHT)
        return;

    CallARM_PushToSecondaryOAM(
        OAM1_X(0x200 + x), OAM0_Y(0x100 + y - rise), gObject_16x16, OAM2_CHR(tile) | OAM2_PAL(COLORS) | OAM2_LAYER(2));
}

/* Its drawing takes the room of something that isn't there. If the sand is full, only the mark shows. */
static void PutInTheAir(struct Thrown * thrown, int rise)
{
    int i, skip = thrown - gThrown;

    for (i = MOST_SAND - 1; i >= 0; i--)
        if (gSand[i].item == 0 && skip-- == 0)
        {
            Put(i, thrown->item, thrown->x, thrown->y, rise);
            return;
        }
}

/* After everyone's figures, so that whoever stands on something hides it. */
void Sand_Show(void)
{
    int i, clock = GetGameClock();

    Old_PutUnitSpritesOam();
    sUploads = 0;

    for (i = 0; i < MOST_SAND; i++)
        if (gSand[i].item != 0)
            Put(i, gSand[i].item, gSand[i].x, gSand[i].y, 0);

    for (i = 0; i < MOST_THROWN; i++)
    {
        if (gThrown[i].item == 0)
            continue;

        if (clock % 32 < 20)
            PutInTheAir(&gThrown[i], 4 + clock % 32 / 5);

        Mark_Put(gThrown[i].x, gThrown[i].y);
    }
}

/* The box in the corner says what kind of thing lies under the cursor. Its whole name wouldn't fit. */
char * Sand_GroundName(int terrain)
{
    static CONST_DATA u16 kinds[] = { MSG_KIND_SWORD, MSG_KIND_LANCE, MSG_KIND_AXE, MSG_KIND_BOW, MSG_KIND_STAFF,
        MSG_KIND_TOME, MSG_KIND_TOME, MSG_KIND_TOME };
    struct OnSand * thing = Sand_At(gBmSt.playerCursor.x, gBmSt.playerCursor.y);
    int kind;

    kind = Collector_CaseAt(gBmSt.playerCursor.x, gBmSt.playerCursor.y);

    if (kind != CASE_NONE)
        return GetStringFromIndex(kind == CASE_FULL ? MSG_CASE_FULL : MSG_CASE_EMPTY);

    if (thing == NULL && Throw_LandsAt(gBmSt.playerCursor.x, gBmSt.playerCursor.y))
        return GetStringFromIndex(MSG_LANDS_NEXT);

    if (thing == NULL)
    {
        int name = Moving_GroundName(gBmSt.playerCursor.x, gBmSt.playerCursor.y);

        if (name == 0)
            name = Stage_GroundName(gBmSt.playerCursor.x, gBmSt.playerCursor.y);

        return GetStringFromIndex(name != 0 ? name : gUnknown_0880D374[terrain]);
    }

    kind = GetItemType(thing->item);
    return GetStringFromIndex(kind < ARRAY_COUNT(kinds) ? kinds[kind] : MSG_KIND_OTHER);
}
