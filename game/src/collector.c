/* The Collector. The crowd throws a weapon every turn, they go for whichever is nearest, and each one that they put in
   a glass case makes all their blows stronger. A critical knocks the newest loose, and a smashed case is gone. */

#include "collector.h"
#include "classes.h"
#include "floor.h"
#include "crowd.h"
#include "gear.h"
#include "run.h"
#include "road.h"
#include "relics.h"
#include "bb.h"
#include "bm.h"
#include "bmbattle.h"
#include "bmitem.h"
#include "bmmap.h"
#include "bmmind.h"
#include "bmudisp.h"
#include "ekrbattle.h"
#include "fontgrp.h"
#include "functions.h"
#include "hardware.h"
#include "rng.h"
#include "soundwrapper.h"
#include "uimenu.h"
#include "uiutils.h"
#include "constants/songs.h"
#include "popup.h"

#define OURS 16 /* the most there can be, as in fight.h */

RUN_DATA struct Collector gCollector = { 0 };

/* What the crowd throws */
static CONST_DATA u8 sKinds[] = { ITEM_SWORD_STEEL, ITEM_LANCE_STEEL, ITEM_AXE_STEEL };

#define KIND_BITS 3 /* up to five of each */

void Old_SetBattleUnitWeapon(struct BattleUnit * bu, int slot);
void ClearBg0Bg1(void);

struct Unit * Collector_Here(void)
{
    struct Unit * unit = gCollector.unit != 0 ? GetUnit(gCollector.unit) : NULL;

    return unit != NULL && UNIT_IS_VALID(unit) && !(unit->state & US_DEAD) && unit->curHP != 0 ? unit : NULL;
}

static s8 IsWeapon(int item)
{
    return (GetItemAttributes(item) & IA_WEAPON) != 0;
}

/* ------------------------------------------------------------------------------------------- glass cases */

static void DrawCase(struct Case * show)
{
    gBmMapBaseTiles[show->y][show->x] = show->item != 0 ? TILE_CASE_FULL : TILE_CASE;
}

/* The map is as its file has it, with every case empty. */
void Collector_DrawCases(void)
{
    int i;

    if (gCollector.unit == 0)
        return;

    for (i = 0; i < gCollector.cases; i++)
        if (!gCollector.show[i].smashed)
            DrawCase(&gCollector.show[i]);
}

static struct Case * CaseThere(int x, int y)
{
    int i;

    for (i = 0; i < gCollector.cases; i++)
        if (gCollector.show[i].x == x && gCollector.show[i].y == y && !gCollector.show[i].smashed)
            return &gCollector.show[i];

    return NULL;
}

int Collector_CaseAt(int x, int y)
{
    struct Case * show = CaseThere(x, y);

    return show == NULL ? CASE_NONE : show->item != 0 ? CASE_FULL : CASE_EMPTY;
}

int Collector_ShownAt(int x, int y)
{
    struct Case * show = CaseThere(x, y);

    return show == NULL ? 0 : show->item;
}

static struct Case * FreeCase(void)
{
    int i;

    for (i = 0; i < gCollector.cases; i++)
        if (gCollector.show[i].item == 0 && !gCollector.show[i].smashed)
            return &gCollector.show[i];

    return NULL;
}

int Collector_Shows(void)
{
    int i, count = 0;

    for (i = 0; i < gCollector.cases; i++)
        count += gCollector.show[i].item != 0;

    return count;
}

/* ------------------------------------------------------------------------------------------- the weapons */

/* The game's own room for whatever is worked out at once */
#define SPOTS ((struct Spot *) gGenericBuffer)

struct Spot
{
    u8 x, y;
};

#define ANYWHERE 64 /* more than any arena is long and wide */

static int NearestOf(const struct Spot * ours, int size, int x, int y)
{
    int i, nearest = 0xFF;

    for (i = 0; i < size; i++)
        if (RECT_DISTANCE(ours[i].x, ours[i].y, x, y) < nearest)
            nearest = RECT_DISTANCE(ours[i].x, ours[i].y, x, y);

    return nearest;
}

/* Lists where a weapon can land. Loud, the crowd throws it nearer ours, and otherwise nearer the Collector, or at most so
   many tiles further from them than from the others. Never behind the Collector, or they'd turn their back on the fight
   for it. */
static int ListSpots(struct Unit * collector, int further)
{
    struct Spot ours[OURS];
    int id, x, y, front, size = 0, count = 0;
    s8 loud = gCrowd.roar >= ROAR_LIVES;

    for (id = FACTION_BLUE + 1; id <= FACTION_BLUE + OURS; id++)
    {
        struct Unit * unit = GetUnit(id);

        if (UNIT_IS_VALID(unit) && !(unit->state & (US_DEAD | US_NOT_DEPLOYED | US_RESCUED)))
        {
            ours[size].x = unit->xPos;
            ours[size].y = unit->yPos;
            size++;
        }
    }

    front = further == ANYWHERE ? 0xFF : NearestOf(ours, size, collector->xPos, collector->yPos);

    for (y = 0; y < gBmMapSize.y; y++)
    {
        for (x = 0; x < gBmMapSize.x; x++)
        {
            int theirs = RECT_DISTANCE(collector->xPos, collector->yPos, x, y);
            int nearest = NearestOf(ours, size, x, y);

            if (nearest > front || (loud ? nearest - theirs : theirs - nearest) >= further)
                continue;

            if (!Throw_CanLand(x, y))
                continue;

            SPOTS[count].x = x;
            SPOTS[count].y = y;
            count++;
        }
    }

    return count;
}

/* As our turn begins, for the next one. */
static void ThrowNext(void)
{
    struct Unit * collector = Collector_Here();
    int further, pick, count = 0;

    if (collector == NULL || gPlaySt.chapterTurnNumber + 1 > RAIN_LAST_TURN)
        return;

    for (further = 0; further <= ANYWHERE && count == 0; further++)
        count = ListSpots(collector, further);

    if (count == 0)
        return;

    pick = NextRN_N(count);
    Throw_At(SPOTS[pick].x, SPOTS[pick].y, MakeNewItem(sKinds[NextRN_N(ARRAY_COUNT(sKinds))]), FROM_COLLECTORS_CROWD);
}

void Collector_SideBegins(const u8 * side)
{
    if (*side == FACTION_BLUE)
        ThrowNext();
}

s8 Collector_IsFirstThrow(void)
{
    if (gCollector.rainTold)
        return FALSE;

    gCollector.rainTold = TRUE;
    return TRUE;
}

static int CountOf(struct Unit * unit, int item)
{
    int slot, count = 0;

    for (slot = 0; slot < UNIT_ITEM_COUNT; slot++)
        count += unit->items[slot] != 0 && GetItemIndex(unit->items[slot]) == item;

    return count;
}

#define KIND_MOST ((1 << KIND_BITS) - 1)

/* How many of a kind one of ours holds that are their own */
static int OwnOf(int id, int item)
{
    int i;

    for (i = 0; i < ARRAY_COUNT(sKinds); i++)
        if (sKinds[i] == item)
            return (gCollector.own[id - 1] >> (KIND_BITS * i)) & KIND_MOST;

    return 0;
}

void Collector_SeesOwn(struct Unit * unit, int item, int more)
{
    int i, count;

    if (gCollector.unit == 0 || UNIT_FACTION(unit) != FACTION_BLUE || unit->index > OURS)
        return;

    for (i = 0; i < ARRAY_COUNT(sKinds); i++)
    {
        if (sKinds[i] != GetItemIndex(item))
            continue;

        count = OwnOf(unit->index, sKinds[i]) + more;

        if (count < 0 || count > KIND_MOST)
            return;

        gCollector.own[unit->index - 1] &= ~(KIND_MOST << (KIND_BITS * i));
        gCollector.own[unit->index - 1] |= count << (KIND_BITS * i);
    }
}

/* Everyone stands on the sand, and turn 1 is about to begin. */
void Collector_BoutBegins(void)
{
    int id, x, y, i;

    CpuFill16(0, &gCollector, sizeof(gCollector));

    for (id = FACTION_RED + 1; id < FACTION_RED + 0x33; id++)
    {
        struct Unit * unit = GetUnit(id);

        if (UNIT_IS_VALID(unit) && unit->pCharacterData->number == PID_COLLECTOR)
            gCollector.unit = id;
    }

    if (gCollector.unit == 0)
        return;

    for (id = FACTION_BLUE + 1; id <= FACTION_BLUE + OURS; id++)
        if (UNIT_IS_VALID(GetUnit(id)))
            for (i = 0; i < ARRAY_COUNT(sKinds); i++)
                gCollector.own[id - 1] |= CountOf(GetUnit(id), sKinds[i]) << (KIND_BITS * i);

    gCollector.grip = gBout.fight == FIGHT_OF_RUN && CIRCUIT_OF(gRun.won + 1) > 1 ? GRIP_LATER : GRIP_FIRST;

    for (y = 0; y < gBmMapSize.y; y++)
        for (x = 0; x < gBmMapSize.x; x++)
            if (gBmMapBaseTiles[y][x] == TILE_CASE && gCollector.cases < MOST_CASES)
            {
                gCollector.show[gCollector.cases].x = x;
                gCollector.show[gCollector.cases].y = y;
                gCollector.cases++;
            }
}

/* What they took goes back out of sight. The borrowed ones were settled before. */
void Collector_BoutEnds(void)
{
    CpuFill16(0, &gCollector, sizeof(gCollector));
}

/* ------------------------------------------------------------------------------------------- what they do */

/* A relic stays with the team, so it is nothing for a case. */
static s8 IsForShow(int item)
{
    return IsWeapon(item) && !Relic_Is(item);
}

/* The nearest weapon that they can reach comes before anything else. */
void Collector_Wants(struct Errand * errand)
{
    int i, nearest = 0;

    if (errand->unit != Collector_Here() || FreeCase() == NULL)
        return;

    for (i = 0; i < MOST_SAND; i++)
    {
        int x = gSand[i].x, y = gSand[i].y;

        if (gSand[i].item == 0 || !IsForShow(gSand[i].item) || !Rival_CanStopAt(errand->unit, x, y))
            continue;

        if (errand->found && gBmMapMovement[y][x] >= nearest)
            continue;

        nearest = gBmMapMovement[y][x];
        errand->found = TRUE;
        errand->first = TRUE;
        errand->x = x;
        errand->y = y;
    }
}

/* One lay under them as their go began */
void Collector_SeesBegin(struct Begins * begins)
{
    struct OnSand * thing = Sand_At(begins->unit->xPos, begins->unit->yPos);

    if (begins->unit == Collector_Here() && FreeCase() != NULL && thing != NULL && IsForShow(thing->item))
        begins->takes = TRUE;
}

/* Theirs goes into a case. While they stand, one of ours with full hands throws it out of the arena, so that getting
   there first always counts. */
void Collector_SeesMoveEnd(struct SandEnd * end)
{
    struct Unit * collector = Collector_Here();
    struct OnSand * thing = end->thing;
    int item = thing->item;

    if (collector == NULL || !IsForShow(item))
        return;

    if (end->unit == collector)
    {
        struct Case * show = FreeCase();

        if (show == NULL)
            return;

        show->item = item;
        show->from = thing->from;
        show->order = ++gCollector.order;
        DrawCase(show);
        RenderBmMap();
        PlaySoundEffect(SONG_B1);
        Collector_SaysTaken(end->proc, collector, item);
    }
    else
    {
        if (UNIT_FACTION(end->unit) != FACTION_BLUE || thing->owner != 0
            || Gear_HasHandsFor(end->unit, item))
            return;

        PlaySoundEffect(SONG_B0);
    }

    thing->item = 0;
    end->handled = TRUE;
}

/* How much more they do for it */
int Collector_Adds(void)
{
    return Collector_Shows() * gCollector.grip;
}

/* Each weapon on show is in every blow. */
void Collector_ChangesBlow(struct Blow * blow)
{
    if (gCollector.unit != 0 && (u8) blow->from->unit.index == gCollector.unit)
        blow->damage += Collector_Adds();
}

/* The game lets whoever is attacked hold on to what is in their hand. The Collector pulls out what beats the
   attacker's. */
void Collector_Arms(struct BattleUnit * bu, int slot)
{
    if (slot == BU_ISLOT_AUTO && bu == &gBattleTarget && gCollector.unit != 0
        && (u8) bu->unit.index == gCollector.unit && gBattleActor.weaponType <= ITYPE_AXE)
    {
        int i, wanted = gBattleActor.weaponType == ITYPE_AXE ? ITYPE_SWORD : gBattleActor.weaponType + 1;

        for (i = 0; i < UNIT_ITEM_COUNT && bu->unit.items[i] != 0; i++)
            if (GetItemType(bu->unit.items[i]) == wanted && CanUnitUseWeapon(&bu->unit, bu->unit.items[i]))
            {
                slot = i;
                break;
            }
    }

    Reach_Of(&bu->unit);
    Old_SetBattleUnitWeapon(bu, slot);
    Reach_Of(NULL);
}

/* A critical on them knocks out the newest. */
void Collector_SeesStrike(struct Strike * strike)
{
    struct Case * newest = NULL;
    int i;

    if (gCollector.unit == 0 || strike->to == NULL || !strike->landed || !strike->crit || strike->felled
        || (u8) strike->to->index != gCollector.unit)
        return;

    for (i = 0; i < gCollector.cases; i++)
        if (gCollector.show[i].item != 0 && (newest == NULL || gCollector.show[i].order > newest->order))
            newest = &gCollector.show[i];

    if (newest == NULL)
        return;

    Sand_DropBeside(strike->to->xPos, strike->to->yPos, newest->item, newest->from, 0);
    newest->item = 0;
    DrawCase(newest);

    if (Proc_Find(gProc_ekrBattle) == NULL) /* there it would go over the battle's backdrop. The map is drawn anew after */
        RenderBmMap();
}

/* --------------------------------------------------------------------------------------------- smashing */

static struct Case * FullCaseBeside(void)
{
    int i;

    for (i = 0; i < gCollector.cases; i++)
        if (gCollector.show[i].item != 0
            && RECT_DISTANCE(gCollector.show[i].x, gCollector.show[i].y, gActiveUnit->xPos, gActiveUnit->yPos) == 1)
            return &gCollector.show[i];

    return NULL;
}

static u8 Smash_IsAvailable(const struct MenuItemDef * def, int number)
{
    return FullCaseBeside() != NULL && !(gActiveUnit->state & US_CANTOING) ? MENU_ENABLED : MENU_NOTSHOWN;
}

/* No tile is beside two cases, so there is nothing to choose. */
static u8 Smash_Chosen(struct MenuProc * menu, struct MenuItemProc * item)
{
    struct Case * show = FullCaseBeside();

    show->item = 0;
    show->smashed = TRUE;
    Floor_Breaks(show->x, show->y);
    RenderBmMap();
    PlaySoundEffect(SONG_SE_SHATTER_STONE);
    gActionData.unitActionType = UNIT_ACTION_WAIT;

    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_CLEAR;
}

CONST_DATA struct MenuItemDef gSmashCommand = {
    .name = "Smash",
    .helpMsgId = MSG_SMASH_HELP,
    .isAvailable = Smash_IsAvailable,
    .onSelected = Smash_Chosen,
};

/* -------------------------------------------------------------------------------------- after the bout */

void Collector_SeesTaken(struct Unit * unit, int item)
{
    int i;

    for (i = 0; i < ARRAY_COUNT(gCollector.borrowed); i++)
    {
        if (gCollector.borrowed[i].item != 0)
            continue;

        gCollector.borrowed[i].item = GetItemIndex(item);
        gCollector.borrowed[i].by = unit->index;
        return;
    }
}

s8 Collector_TakesBack(struct Unit * unit, int item)
{
    int i;

    for (i = 0; i < ARRAY_COUNT(gCollector.borrowed); i++)
        if (gCollector.borrowed[i].by == (u8) unit->index && gCollector.borrowed[i].item == GetItemIndex(item))
        {
            gCollector.borrowed[i].item = 0;
            return TRUE;
        }

    return FALSE;
}

static int SlotOf(struct Unit * unit, int item)
{
    int slot;

    if (!UNIT_IS_VALID(unit))
        return -1;

    /* theirs came last */
    for (slot = UNIT_ITEM_COUNT - 1; slot >= 0; slot--)
        if (unit->items[slot] != 0 && GetItemIndex(unit->items[slot]) == item)
            return slot;

    return -1;
}

/* Whoever took it, or whoever they gave it to: someone with more of its kind than are their own. NULL if it is gone. */
static struct Unit * HolderOf(struct Borrowed * borrowed)
{
    int id;

    if (SlotOf(GetUnit(borrowed->by), borrowed->item) >= 0)
        return GetUnit(borrowed->by);

    for (id = FACTION_BLUE + 1; id <= FACTION_BLUE + OURS; id++)
        if (UNIT_IS_VALID(GetUnit(id)) && CountOf(GetUnit(id), borrowed->item) > OwnOf(id, borrowed->item))
            return GetUnit(id);

    return NULL;
}

/* One weapon in someone's hands answers for one borrowed, never for two. */
void Collector_ForgetsUsedUp(void)
{
    int i, j;

    for (i = 0; i < ARRAY_COUNT(gCollector.borrowed); i++)
    {
        struct Borrowed * borrowed = &gCollector.borrowed[i];
        struct Unit * unit = borrowed->item != 0 ? HolderOf(borrowed) : NULL;
        int room;

        if (unit == NULL)
        {
            borrowed->item = 0;
            continue;
        }

        /* What someone took themselves comes before what a friend may have given them. */
        room = CountOf(unit, borrowed->item);
        if (borrowed->by != (u8) unit->index)
            room -= OwnOf(unit->index, borrowed->item);

        for (j = 0; j < ARRAY_COUNT(gCollector.borrowed); j++)
            if (j != i && (j < i || borrowed->by != (u8) unit->index)
                && gCollector.borrowed[j].item == borrowed->item && HolderOf(&gCollector.borrowed[j]) == unit)
                room--;

        if (room <= 0)
            borrowed->item = 0;
    }
}

/* Only if what else they hold of this kind doesn't cover what they borrowed: one is as good as the other. */
s8 Collector_IsPutDown(struct Unit * unit, int slot)
{
    struct Borrowed * found = NULL;
    int item = GetItemIndex(unit->items[slot]);
    int i, count = 0;

    for (i = 0; i < ARRAY_COUNT(gCollector.borrowed); i++)
        if (gCollector.borrowed[i].item == item && item != 0 && HolderOf(&gCollector.borrowed[i]) == unit)
        {
            found = &gCollector.borrowed[i];
            count++;
        }

    for (i = 0; i < UNIT_ITEM_COUNT; i++)
        if (i != slot && unit->items[i] != 0 && GetItemIndex(unit->items[i]) == item)
            count--;

    if (count <= 0)
        return FALSE;

    found->item = 0;
    return TRUE;
}

static int CountBorrowed(int item)
{
    int i, count = 0;

    for (i = 0; i < ARRAY_COUNT(gCollector.borrowed); i++)
        if (gCollector.borrowed[i].item != 0 && (item == 0 || gCollector.borrowed[i].item == item))
            count++;

    return count;
}

/* The crowd takes back all but one of this kind. */
static void KeepOne(int item)
{
    s8 kept = FALSE;
    int i;

    for (i = 0; i < ARRAY_COUNT(gCollector.borrowed); i++)
    {
        struct Borrowed * borrowed = &gCollector.borrowed[i];
        struct Unit * unit;

        if (borrowed->item == 0)
            continue;

        if (borrowed->item == item && !kept)
            kept = TRUE;
        else if ((unit = HolderOf(borrowed)) != NULL)
            UnitRemoveItem(unit, SlotOf(unit, borrowed->item));

        borrowed->item = 0;
    }
}

static u8 Keep_IsAvailable(const struct MenuItemDef * def, int number)
{
    return CountBorrowed(sKinds[number]) != 0 ? MENU_ENABLED : MENU_NOTSHOWN;
}

static u8 Keep_Chosen(struct MenuProc * menu, struct MenuItemProc * item)
{
    KeepOne(sKinds[item->def->overrideId - 1]);

    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6A | MENU_ACT_CLEAR;
}

static CONST_DATA struct MenuItemDef sKeepChoices[] = {
    { "Steel Sword", 0, MSG_KEEP_HELP, 0, 1, Keep_IsAvailable, 0, Keep_Chosen, 0, 0, 0 },
    { "Steel Lance", 0, MSG_KEEP_HELP, 0, 2, Keep_IsAvailable, 0, Keep_Chosen, 0, 0, 0 },
    { "Steel Axe", 0, MSG_KEEP_HELP, 0, 3, Keep_IsAvailable, 0, Keep_Chosen, 0, 0, 0 },
    { 0 },
};

static CONST_DATA struct MenuDef sKeepMenu = {
    .rect = { 10, 6, 10, 0 },
    .menuItems = sKeepChoices,
    .onRPress = MenuAutoHelpBoxSelect,
    .onHelpBox = MenuStdHelpBox,
};

static void Keep_Ask(ProcPtr proc)
{
    LoadUiFrameGraphics();
    ResetTextFont();
    ClearBg0Bg1();
    StartSubtitleHelp(proc, GetStringFromIndex(MSG_KEEP_WHICH));
    StartMenu(&sKeepMenu, proc);
}

static void Keep_Answered(ProcPtr proc)
{
    EndSubtitleHelp();
    ClearBg0Bg1();
}

static CONST_DATA struct ProcCmd sKeep[] = {
    PROC_SLEEP(8),
    PROC_CALL(Keep_Ask),
    PROC_SLEEP(0),
    PROC_CALL(Keep_Answered),
    PROC_SLEEP(1),
    PROC_END,
};

/* The bout is won. Of the crowd's weapons in our hands, one stays. */
void Collector_AsksWhichToKeep(ProcPtr proc)
{
    int i, kinds = 0, last = 0;

    if (gCollector.unit == 0)
        return;

    Collector_ForgetsUsedUp();

    /* What the dead still hold, the crowd takes, and needs no answer. */
    for (i = 0; i < ARRAY_COUNT(gCollector.borrowed); i++)
    {
        struct Borrowed * borrowed = &gCollector.borrowed[i];
        struct Unit * unit = borrowed->item != 0 ? HolderOf(borrowed) : NULL;

        if (unit != NULL && !(unit->state & US_DEAD))
            continue;

        if (unit != NULL)
            UnitRemoveItem(unit, SlotOf(unit, borrowed->item));

        borrowed->item = 0;
    }

    for (i = 0; i < ARRAY_COUNT(sKinds); i++)
        if (CountBorrowed(sKinds[i]) != 0)
        {
            kinds++;
            last = sKinds[i];
        }

    if (kinds > 1)
        Proc_StartBlocking(sKeep, proc);
    else if (kinds == 1)
        KeepOne(last);
}

/* ------------------------------------------------------------------------------------------- on the road */

/* health, attack, speed, defense, skill: CAPTAIN in devtools/fightsim/warlord.py at fights 3 and 6, times 1.55 and
   1.73 (docs/devtools/MISS_SIMS.md). At fight 3 a fifth less, since only who had a lesson has a class by then
   (docs/devtools/CIRCUIT_1_REAL.md) */
static CONST_DATA u8 sStrength[2][5] = { { 32, 16, 7, 6, 7 }, { 62, 31, 17, 14, 14 } };

#define STEEL_MIGHT 10 /* of the lance, which lies between the others */

/* They lead whoever waits at their stop. */
void Collector_Musters(struct Muster * muster)
{
    struct Spawn * boss = &muster->rivals[0];
    const u8 * n = sStrength[muster->bout > BOUTS_A_CIRCUIT];

    if (muster->stop.boss != BOSS_COLLECTOR)
        return;

    boss->person = PID_COLLECTOR;
    boss->job = JOB_GENERAL;
    boss->items[0] = ITEM_SWORD_STEEL;
    boss->items[1] = ITEM_LANCE_STEEL;
    boss->items[2] = ITEM_AXE_STEEL;
    boss->items[3] = 0;
    boss->stats[0] = STURDY_HEALTH(n[0]);
    boss->stats[1] = STURDY_ATTACK(n[1]) - STEEL_MIGHT;
    boss->stats[2] = n[4];
    boss->stats[3] = n[2];
    boss->stats[4] = n[3];
    boss->stats[5] = RESISTANCE(n[3]);
}

/* ---------------------------------------------------------------- what they show */

static CONST_DATA struct PopupInstruction sPopupGrows[] = {
    POPUP_SOUND(SONG_5C),
    POPUP_COLOR(TEXT_COLOR_SYSTEM_BLUE),
    POPUP_UNIT_NAME,
    POPUP_COLOR(TEXT_COLOR_SYSTEM_WHITE),
    POPUP_MSG(MSG_RIVAL_TAKES),
    POPUP_COLOR(TEXT_COLOR_SYSTEM_BLUE),
    POPUP_ITEM_NAME,
    POPUP_SPACE(1),
    POPUP_ITEM_ICON,
    POPUP_COLOR(TEXT_COLOR_SYSTEM_GOLD),
    POPUP_STR("  +"),
    POPUP_NUM,
    POPUP_MSG(MSG_COLLECTOR_GROWS),
    POPUP_END
};

#define GROWS_FRAMES 120

void Collector_SaysTaken(ProcPtr proc, struct Unit * unit, int item)
{
    SetPopupUnit(unit);
    SetPopupItem(item);
    SetPopupNumber(Collector_Adds());
    NewPopup_Simple(sPopupGrows, GROWS_FRAMES, 0, proc);
}

void Old_BattleGenerateUiStats(struct Unit * unit, s8 slot);

/* The stat screen's numbers. In a fight the same comes with every blow. */
void Collector_ShowsStrength(struct Unit * unit, s8 slot)
{
    Old_BattleGenerateUiStats(unit, slot);

    if (gCollector.unit != 0 && (u8) unit->index == gCollector.unit)
        gBattleActor.battleAttack += Collector_Adds();
}
