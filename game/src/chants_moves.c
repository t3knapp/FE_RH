/* The Chants that the player calls for, from the menu on the map: Shields Up, Boo, Switch and Arm Me. Each picks someone
   or something, pays, and the map goes on. */

#include "chants_own.h"
#include "builds.h"
#include "crowdpleaser.h"
#include "loot.h"
#include "page.h"
#include "trouble.h"
#include "bm.h"
#include "bb.h"
#include "bmitem.h"
#include "bmmap.h"
#include "bmudisp.h"
#include "bmunit.h"
#include "bksel.h"
#include "fontgrp.h"
#include "hardware.h"
#include "playerphase.h"
#include "soundwrapper.h"
#include "uimenu.h"
#include "uiselecttarget.h"
#include "uiutils.h"
#include "variables.h"
#include "constants/songs.h"

extern void SubtitleMapSelect_End(ProcPtr proc);

/* A menu goes where the map's menu was, away from the cursor. */
#define MENU_SIDE (gBmSt.cursorTarget.x - gBmSt.camera.x)

static void Pay(int costs)
{
    PlaySoundEffect(SONG_5A);
    Crowd_Pay(Crowd_Price(costs));
    Crowd_AfterPaying();
}

/* ---------------------------------------------------------------- picking someone */

static void ListThose(bool (*fits)(struct Unit * unit))
{
    int i;

    InitTargets(gBmSt.playerCursor.x, gBmSt.playerCursor.y);

    for (i = 1; i < 0xC0; i++)
    {
        struct Unit * unit = GetUnit(i);

        if (Build_IsUp(unit) && !(unit->state & US_HIDDEN) && fits(unit))
            AddTarget(unit->xPos, unit->yPos, unit->index, 0);
    }
}

static u8 LetGo(ProcPtr proc, struct SelectTarget * target)
{
    return TARGETSELECTION_ACTION_END | TARGETSELECTION_ACTION_SE_6B | TARGETSELECTION_ACTION_CLEARBGS;
}

static u8 LookAt(ProcPtr proc, struct SelectTarget * target)
{
    return 0;
}

#define PICKED (TARGETSELECTION_ACTION_END | TARGETSELECTION_ACTION_CLEARBGS)

#define SELECTION(name, ask, picked) \
    static CONST_DATA struct SelectInfo name = { \
        .onInit = ask, \
        .onEnd = SubtitleMapSelect_End, \
        .onSwitchIn = LookAt, \
        .onSelect = picked, \
        .onCancel = LetGo, \
    }

/* ---------------------------------------------------------------- Shields Up */

static bool CanBrace(struct Unit * unit)
{
    return UNIT_FACTION(unit) == FACTION_BLUE && (unit->state & US_UNSELECTABLE) && !Fighter_Of(unit)->braced;
}

static void Shields_Ask(ProcPtr proc)
{
    StartSubtitleHelp(proc, GetStringFromIndex(MSG_SHIELDS_UP_WHO));
}

static u8 Shields_Picked(ProcPtr proc, struct SelectTarget * target)
{
    Fighter_Of(GetUnit(target->uid))->braced = TRUE;
    gChants.usedNow |= USED_SHIELDS_UP;
    Pay(SHIELDS_UP_COSTS);
    return PICKED;
}

SELECTION(sPickShields, Shields_Ask, Shields_Picked);

/* ---------------------------------------------------------------- Boo */

static bool IsRival(struct Unit * unit)
{
    return UNIT_FACTION(unit) == FACTION_RED;
}

static void Boo_Ask(ProcPtr proc)
{
    StartSubtitleHelp(proc, GetStringFromIndex(MSG_BOO_WHO));
}

static u8 Boo_Picked(ProcPtr proc, struct SelectTarget * target)
{
    gChants.booed = target->uid;
    gChants.usedNow |= USED_BOO;
    Pay(BOO_COSTS);
    return PICKED;
}

SELECTION(sPickBoo, Boo_Ask, Boo_Picked);

/* ---------------------------------------------------------------- Switch */

SCRATCH_DATA static u8 sFirst = 0; /* who was picked first */

/* A rope or ice holds them where they are. */
static bool IsLoose(struct Unit * unit)
{
    return UNIT_FACTION(unit) == FACTION_BLUE && Build_IsUp(unit) && !Trouble_IsStuck(unit);
}

static bool IsNextToFirst(struct Unit * unit)
{
    return IsLoose(unit) && Build_Distance(unit, GetUnit(sFirst)) == 1;
}

static bool HasNeighbor(struct Unit * unit)
{
    int i;

    if (!IsLoose(unit))
        return FALSE;

    for (i = 0; i < TEAM_MOST; i++)
        if (Build_At(i) != NULL && IsLoose(Build_At(i)) && Build_Distance(unit, Build_At(i)) == 1)
            return TRUE;

    return FALSE;
}

static void Switch_Ask(ProcPtr proc)
{
    StartSubtitleHelp(proc, GetStringFromIndex(MSG_SWITCH_WHO));
}

static void Switch_AskWith(ProcPtr proc)
{
    StartSubtitleHelp(proc, GetStringFromIndex(MSG_SWITCH_WITH));
}

/* Both have moved, so both have their feet under them again. */
static u8 Switch_Both(ProcPtr proc, struct SelectTarget * target)
{
    struct Unit * one = GetUnit(sFirst);
    struct Unit * other = GetUnit(target->uid);
    int x = one->xPos, y = one->yPos;

    one->xPos = other->xPos;
    one->yPos = other->yPos;
    other->xPos = x;
    other->yPos = y;
    Fighter_Of(one)->offBalance = Fighter_Of(other)->offBalance = FALSE;
    RefreshEntityBmMaps();
    RefreshUnitSprites();
    gChants.usedNow |= USED_SWITCH;
    Pay(SWITCH_COSTS);
    return PICKED;
}

SELECTION(sPickSecond, Switch_AskWith, Switch_Both);

static void Switch_Second(ProcPtr proc)
{
    ListThose(IsNextToFirst);
    NewTargetSelection(&sPickSecond);
}

/* The first selection takes its words off the screen as it ends, so the second waits for that. */
static CONST_DATA struct ProcCmd sSecondPick[] = {
    PROC_SLEEP(2),
    PROC_CALL(Switch_Second),
    PROC_END,
};

static u8 Switch_First(ProcPtr proc, struct SelectTarget * target)
{
    sFirst = target->uid;
    Proc_StartBlocking(sSecondPick, Proc_Find(gProcScr_PlayerPhase));
    return PICKED;
}

SELECTION(sPickFirst, Switch_Ask, Switch_First);

/* ---------------------------------------------------------------- Arm Me */

static CONST_DATA u8 sArms[] = { ITEM_SWORD_SILVER, ITEM_LANCE_SILVER, ITEM_AXE_SILVER, ITEM_BOW_SILVER, ITEM_ELIXIR };

static int ArmOf(int number)
{
    return sArms[number] | (sArms[number] == ITEM_ELIXIR ? GIFT_ELIXIR_USES : GIFT_WEAPON_USES) << 8;
}

/* Only what someone on the sand can use */
static u8 Arm_IsAvailable(const struct MenuItemDef * def, int number)
{
    int i;

    if (sArms[number] == ITEM_ELIXIR)
        return Bar_IsOn() ? MENU_NOTSHOWN : MENU_ENABLED;

    for (i = 0; i < TEAM_MOST; i++)
        if (Build_At(i) != NULL && Build_IsUp(Build_At(i)) && CanUnitUseWeapon(Build_At(i), ArmOf(number)))
            return MENU_ENABLED;

    return MENU_NOTSHOWN;
}

static int Arm_Draw(struct MenuProc * menu, struct MenuItemProc * item)
{
    DrawItemMenuLine(&item->text, ArmOf(item->itemNumber), TRUE, TILEMAP_LOCATED(gBG0TilemapBuffer, item->xTile, item->yTile));
    return 0;
}

/* The free tile nearest to the noble, or to whoever is left */
static bool FindLanding(int * landX, int * landY)
{
    struct Unit * near = NULL;
    int i, x, y, best = 0x7F;

    for (i = TEAM_MOST - 1; i >= 0; i--)
        if (Build_At(i) != NULL && Build_IsUp(Build_At(i)))
            near = Build_At(i);

    for (y = 0; near != NULL && y < gBmMapSize.y; y++)
        for (x = 0; x < gBmMapSize.x; x++)
        {
            int distance = RECT_DISTANCE(x, y, near->xPos, near->yPos);

            if (distance < best && Throw_CanLand(x, y))
            {
                best = distance;
                *landX = x;
                *landY = y;
            }
        }

    return best != 0x7F;
}

static u8 Arm_Chosen(struct MenuProc * menu, struct MenuItemProc * item)
{
    int x, y;

    if (!FindLanding(&x, &y))
        return MENU_ACT_SND6B;

    Throw_At(x, y, ArmOf(item->itemNumber), FROM_GIFT);
    gChants.armed = TRUE;
    Pay(ARM_ME_COSTS);
    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_CLEAR;
}

#define ARM { .name = "", .isAvailable = Arm_IsAvailable, .onDraw = Arm_Draw, .onSelected = Arm_Chosen }

static CONST_DATA struct MenuItemDef sArmRows[] = { ARM, ARM, ARM, ARM, ARM, { 0 } };

static CONST_DATA struct MenuDef sArmMenu = {
    .rect = { 1, 3, 14, 0 },
    .menuItems = sArmRows,
    .onBPress = MenuCancelSelect,
};

/* ---------------------------------------------------------------- the menu */

enum
{
    SHIELDS_UP,
    BOO,
    SWITCH,
    ARM_ME,
    MOVES,
};

static CONST_DATA struct Move
{
    u8 chant;
    u8 costs;
    u8 used; /* USED_, or 0 for Arm Me, which is once a fight */
    u16 nobody; /* MSG_ for when there is nobody to pick */
    bool (*fits)(struct Unit * unit);
    const struct SelectInfo * pick;
} sMoves[MOVES] = {
    { CHANT_SHIELDS_UP, SHIELDS_UP_COSTS, USED_SHIELDS_UP, MSG_SHIELDS_UP_NOBODY, CanBrace, &sPickShields },
    { CHANT_BOO, BOO_COSTS, USED_BOO, MSG_CHANT_NO_ROOM, IsRival, &sPickBoo },
    { CHANT_SWITCH, SWITCH_COSTS, USED_SWITCH, MSG_SWITCH_NOBODY, HasNeighbor, &sPickFirst },
    { CHANT_ARM_ME, ARM_ME_COSTS, 0, MSG_CHANT_NO_ROOM, NULL, NULL },
};

/* Why not, in words, or 0 */
static int Refusal(const struct Move * move)
{
    int x, y;

    if (move->used != 0 && (gChants.usedNow & move->used))
        return MSG_CHANT_USED;
    if (move->used == 0 && gChants.armed)
        return MSG_ARM_ME_USED;
    if (!Crowd_Affords(move->costs))
        return MSG_CHANT_POOR;

    if (move->fits == NULL)
        return Throw_HasRoom() && FindLanding(&x, &y) ? 0 : move->nobody;

    ListThose(move->fits);
    return GetSelectTargetCount() != 0 ? 0 : move->nobody;
}

static u8 Move_IsAvailable(const struct MenuItemDef * def, int number)
{
    if (!Chant_Has(sMoves[number].chant))
        return MENU_NOTSHOWN;

    return Refusal(&sMoves[number]) == 0 ? MENU_ENABLED : MENU_DISABLED;
}

static u8 Move_Chosen(struct MenuProc * menu, struct MenuItemProc * item)
{
    const struct Move * move = &sMoves[item->itemNumber];

    if (item->availability == MENU_DISABLED)
    {
        MenuFrozenHelpBox(menu, Refusal(move));
        return MENU_ACT_SND6B;
    }

    if (move->pick == NULL)
    {
        ClearBg0Bg1();
        StartOrphanMenuAdjusted(&sArmMenu, MENU_SIDE, 1, 15);
        return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6A;
    }

    ListThose(move->fits);
    NewTargetSelection(move->pick);
    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6A | MENU_ACT_CLEAR;
}

#define COSTS_AT 60

/* Its name, and what it costs */
static int Move_Draw(struct MenuProc * menu, struct MenuItemProc * item)
{
    bool can = item->availability != MENU_DISABLED;

    Text_SetColor(&item->text, can ? TEXT_COLOR_SYSTEM_WHITE : TEXT_COLOR_SYSTEM_GRAY);
    Text_DrawString(&item->text, item->def->name);
    Text_SetCursor(&item->text, COSTS_AT);
    Text_SetColor(&item->text, can ? TEXT_COLOR_SYSTEM_BLUE : TEXT_COLOR_SYSTEM_GRAY);
    Text_DrawNumber(&item->text, sMoves[item->itemNumber].costs);
    PutText(&item->text, TILEMAP_LOCATED(BG_GetMapBuffer(menu->frontBg), item->xTile, item->yTile));
    return 0;
}

/* The others work by themselves, and are only there to read about. */
static u8 Read_Chosen(struct MenuProc * menu, struct MenuItemProc * item)
{
    return Page_FromMap(Chants_Read);
}

#define MOVE(words, help) \
    { .name = words, .helpMsgId = help, .isAvailable = Move_IsAvailable, .onDraw = Move_Draw, .onSelected = Move_Chosen }

static CONST_DATA struct MenuItemDef sMoveRows[] = {
    MOVE(" Shields Up", MSG_SHIELDS_UP_HELP),
    MOVE(" Boo", MSG_BOO_HELP),
    MOVE(" Switch", MSG_SWITCH_HELP),
    MOVE(" Arm Me", MSG_ARM_ME_HELP),
    { .name = " What they do", .helpMsgId = MSG_CHANT_READ_HELP, .isAvailable = MenuAlwaysEnabled, .onSelected = Read_Chosen },
    { 0 },
};

static CONST_DATA struct MenuDef sMoveMenu = {
    .rect = { 1, 3, 11, 0 },
    .menuItems = sMoveRows,
    .onBPress = MenuCancelSelect,
    .onRPress = MenuAutoHelpBoxSelect,
    .onHelpBox = MenuStdHelpBox,
};

static u8 Chant_IsAvailable(const struct MenuItemDef * def, int number)
{
    return Chant_Count() != 0 ? MENU_ENABLED : MENU_NOTSHOWN;
}

static u8 Chant_Chosen(struct MenuProc * menu, struct MenuItemProc * item)
{
    ClearBg0Bg1();
    StartOrphanMenuAdjusted(&sMoveMenu, MENU_SIDE, 1, 18);
    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6A;
}

CONST_DATA struct MenuItemDef gChantCommand = {
    .name = " Chant",
    .helpMsgId = MSG_CHANT_HELP,
    .isAvailable = Chant_IsAvailable,
    .onSelected = Chant_Chosen,
};
