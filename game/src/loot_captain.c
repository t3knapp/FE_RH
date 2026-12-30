/* A beaten captain kneels, and the crowd looks to the player: finish them, or spare them? */

#include "loot.h"
#include "fixes5.h"
#include "bosses.h"
#include "beasts.h"
#include "teams.h"
#include "classes.h"
#include "weapons.h"
#include "crowd.h"
#include "crowdpleaser.h"
#include "gear.h"
#include "bb.h"
#include "bm.h"
#include "bmio.h"
#include "bmitem.h"
#include "bmudisp.h"
#include "ctc.h"
#include "fontgrp.h"
#include "functions.h"
#include "hardware.h"
#include "popup.h"
#include "soundwrapper.h"
#include "uimenu.h"
#include "uiutils.h"
#include "constants/songs.h"

extern struct ProcCmd CONST_DATA sProcScr_CombatAction[];
void ClearBg0Bg1(void);

RUN_DATA struct Spared gSpared[MOST_SPARED] = { 0 };
RUN_DATA u8 gSparedCount = 0;

/* Who kneels. They are off the sand already, so what the choice needs is kept here. */
struct Kneeling
{
    u8 isSeen; /* the choice is on the screen, and so are they */
    u8 waits; /* for the player's answer */
    u8 person;
    u8 job;
    u8 by; /* our unit who brought them down, or 0 */
    u8 x, y;
    u16 item;
};

SCRATCH_DATA static struct Kneeling sKneeling = { 0 };

s8 Captain_Is(struct Unit * unit)
{
    return (unit->pCharacterData->attributes & CA_BOSS) != 0;
}

void Captain_Owes(struct Unit * unit)
{
    Fighter_Of(unit)->owes = TRUE;
}

/* ----------------------------------------------------------------------------------------------- the choice */

static u8 Finish_Chosen(struct MenuProc * menu, struct MenuItemProc * item)
{
    struct Unit * by = sKneeling.by != 0 ? GetUnit(sKneeling.by) : NULL;

    Crowd_CheerOnTop(FINISH_ROAR);
    Tell_captain_finished(by);
    Team_CaptainFinished(sKneeling.person);

    if (sKneeling.item != 0)
    {
        if (by != NULL && UNIT_IS_VALID(by) && by->curHP != 0 && !Is_Beast(by)
            && Gear_HasHandsFor(by, sKneeling.item))
            sKneeling.waits = 2; /* handed over once the menu is gone */
        else
        {
            Sand_Drop(sKneeling.x, sKneeling.y, sKneeling.item, FROM_FALLEN, TEAMS_OWN);
            sKneeling.waits = 3; /* and that it is ours is said */
        }
    }

    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6A | MENU_ACT_CLEAR;
}

static u8 Spare_Chosen(struct MenuProc * menu, struct MenuItemProc * item)
{
    int i;

    if (item->availability == MENU_DISABLED)
    {
        MenuFrozenHelpBox(menu, MSG_BAR_CANT_SPARE);
        return MENU_ACT_SND6B;
    }

    Crowd_Pay(Crowd_Price(SPARE_COSTS));
    Tell_captain_spared(0);

    for (i = 0; i < gSparedCount && gSpared[i].person != sKneeling.person; i++)
        ;

    if (i == gSparedCount && gSparedCount < MOST_SPARED) /* nobody twice */
    {
        gSpared[gSparedCount].person = sKneeling.person;
        gSpared[gSparedCount].job = sKneeling.job;
        gSparedCount++;
    }

    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6A | MENU_ACT_CLEAR;
}

/* Always, but for a house that lives off the roar */
static u8 Spare_IsAvailable(const struct MenuItemDef * def, int number)
{
    return !Bar_IsOn() || Crowd_Affords(SPARE_COSTS) ? MENU_ENABLED : MENU_DISABLED;
}

static CONST_DATA struct MenuItemDef sChoices[] = {
    {
        .name = "Finish them",
        .helpMsgId = MSG_FINISH_HELP,
        .isAvailable = MenuAlwaysEnabled,
        .onSelected = Finish_Chosen,
    },
    {
        .name = "Spare them",
        .helpMsgId = MSG_SPARE_HELP,
        .isAvailable = Spare_IsAvailable,
        .onSelected = Spare_Chosen,
    },
    { 0 },
};

/* No way out with B: the crowd wants an answer. */
static CONST_DATA struct MenuDef sThumb = {
    .rect = { 10, 6, 10, 0 },
    .menuItems = sChoices,
    .onRPress = MenuAutoHelpBoxSelect,
    .onHelpBox = MenuStdHelpBox,
};

#define THEIR_COLORS 0xD000 /* of figures on the map */
#define CHOICE_HIGH 6 /* tiles */
#define DRAWN_LAST 13 /* the marks are drawn too late in a frame for any other group of figures */

/* Off the sand or not: the crowd looks at them */
void Captain_PutKneeling(void * nothing)
{
    if (sKneeling.isSeen)
        PutUnitSpriteForClassId(DRAWN_LAST, sKneeling.x * 16 - gBmSt.camera.x, sKneeling.y * 16 - gBmSt.camera.y,
            THEIR_COLORS | OAM2_LAYER(2), sKneeling.job);
}

static void Kneel_Ask(ProcPtr proc)
{
    struct MenuRect rect = sThumb.rect;

    sKneeling.isSeen = TRUE;
    Menu_FindRoom(&rect, CHOICE_HIGH, sKneeling.x, sKneeling.y);

    LoadUiFrameGraphics();
    ResetTextFont();
    ClearBg0Bg1();
    StartSubtitleHelp(proc, GetStringFromIndex(Twin_Is(sKneeling.person) ? MSG_TWINS_KNEEL : MSG_CAPTAIN_KNEELS));
    StartMenuAt(&sThumb, rect, proc);
}

static void Kneel_Answered(ProcPtr proc)
{
    sKneeling.isSeen = FALSE;
    EndSubtitleHelp();
    ClearBg0Bg1();
}

static CONST_DATA struct PopupInstruction sPopupOurs[] = {
    POPUP_SOUND(SONG_5C),
    POPUP_ITEM_ICON,
    POPUP_SPACE(1),
    POPUP_COLOR(TEXT_COLOR_SYSTEM_BLUE),
    POPUP_ITEM_NAME,
    POPUP_COLOR(TEXT_COLOR_SYSTEM_WHITE),
    POPUP_MSG(MSG_CAPTAIN_WEAPON),
    POPUP_END
};

#define OURS_FRAMES 100

static void Kneel_HandOver(ProcPtr proc)
{
    if (sKneeling.waits == 2)
    {
        UnitAddItem(GetUnit(sKneeling.by), sKneeling.item);
        Sand_SaysGot(proc, sKneeling.item);
    }
    else if (sKneeling.waits == 3)
    {
        SetPopupItem(sKneeling.item);
        NewPopup_Simple(sPopupOurs, OURS_FRAMES, 0, proc);
    }

    sKneeling.waits = 0;
}

static CONST_DATA struct ProcCmd sKneel[] = {
    PROC_SLEEP(8),
    PROC_CALL(Kneel_Ask),
    PROC_SLEEP(0),
    PROC_CALL(Kneel_Answered),
    PROC_SLEEP(1),
    PROC_CALL(Kneel_HandOver),
    PROC_SLEEP(0),
    PROC_END,
};

/* Asks about whoever knelt last, and keeps proc waiting. After a strike this happens by itself, after anything else
   once the screen has shown the fall. */
void Captain_Asks(ProcPtr proc)
{
    if (sKneeling.waits)
        Proc_StartBlocking(sKneel, proc);
}

void Captain_BoutBegins(void)
{
    sKneeling.isSeen = FALSE;
    sKneeling.waits = 0;
}

void Captain_SeesFall(struct Fall * fall)
{
    struct Unit * unit = fall->unit;
    int i;

    if (UNIT_FACTION(unit) != FACTION_RED || !Captain_Is(unit) || fall->spared)
        return;

    sKneeling.waits = 1;
    sKneeling.person = Team_RealPerson(unit->pCharacterData->number);
    sKneeling.job = unit->pClassData->number;
    sKneeling.by = fall->by != NULL && UNIT_FACTION(fall->by) == FACTION_BLUE ? fall->by->index : 0;
    sKneeling.x = unit->xPos;
    sKneeling.y = unit->yPos;
    sKneeling.item = 0;

    for (i = 0; i < UNIT_ITEM_COUNT && sKneeling.item == 0 && !Fighter_Of(unit)->disarmed; i++)
        if (GetItemAttributes(unit->items[i]) & IA_WEAPON)
            sKneeling.item = Weapon_AsLoot(unit->items[i]);

    if (fall->how == HARM_STRIKE)
        Captain_Asks(Proc_Find(sProcScr_CombatAction));
}

/* A captain who owes the player holds back once. The crowd's own answer comes after this, and lets it stand. */
void Captain_PaysBack(struct Fall * fall)
{
    if (fall->by == NULL || Is_Risen(fall->unit) || UNIT_FACTION(fall->unit) != FACTION_BLUE || UNIT_FACTION(fall->by) != FACTION_RED)
        return;

    if (Fighter_Of(fall->by)->owes)
    {
        Fighter_Of(fall->by)->owes = FALSE;
        fall->spared = TRUE;
    }
}
