/* Before a run's bout: who stands on which of our starting places (RUN.md, "The day between"). */

#include "run.h"
#include "moving.h"
#include "bm.h"
#include "bb.h"
#include "bmmap.h"
#include "bmudisp.h"
#include "fontgrp.h"
#include "soundwrapper.h"
#include "constants/songs.h"
#include "uimenu.h"
#include "uiselecttarget.h"
#include "uiutils.h"

struct PlaceProc
{
    PROC_HEADER;
    u8 next;
    s8 x, y; /* the place picked first */
};

enum
{
    NEXT_MENU,
    NEXT_WHO, /* trades places */
    NEXT_WHERE,
    NEXT_FIGHT,
};

static CONST_DATA struct ProcCmd sProc_Place[];

static struct Unit * StandsAt(int x, int y)
{
    int i;

    for (i = 0; i < gRun.size; i++)
        if (!(Team_Get(i)->state & US_NOT_DEPLOYED) && Team_Get(i)->xPos == x && Team_Get(i)->yPos == y)
            return Team_Get(i);

    return NULL;
}

static void Trade(int x1, int y1, int x2, int y2)
{
    struct Unit * one = StandsAt(x1, y1);
    struct Unit * other = StandsAt(x2, y2);

    one->xPos = x2;
    one->yPos = y2;

    if (other != NULL)
    {
        other->xPos = x1;
        other->yPos = y1;
    }

    RefreshEntityBmMaps();
    RefreshUnitSprites();
}

/* ---------------------------------------------------------------- picking two places */

extern void SubtitleMapSelect_End(ProcPtr proc);

static u8 Pick_Nothing(ProcPtr proc, struct SelectTarget * target)
{
    return 0;
}

static u8 Pick_One(ProcPtr select, struct SelectTarget * target)
{
    struct PlaceProc * proc = Proc_Find(sProc_Place);

    if (proc->next == NEXT_WHO)
    {
        proc->x = target->x;
        proc->y = target->y;
        proc->next = NEXT_WHERE;
    }
    else
    {
        Trade(proc->x, proc->y, target->x, target->y);
        proc->next = NEXT_MENU;
    }

    return TARGETSELECTION_ACTION_END | TARGETSELECTION_ACTION_SE_6A | TARGETSELECTION_ACTION_CLEARBGS;
}

static u8 Pick_Back(ProcPtr select, struct SelectTarget * target)
{
    struct PlaceProc * proc = Proc_Find(sProc_Place);

    proc->next = proc->next == NEXT_WHERE ? NEXT_WHO : NEXT_MENU;

    return TARGETSELECTION_ACTION_END | TARGETSELECTION_ACTION_SE_6B | TARGETSELECTION_ACTION_CLEARBGS;
}

static void Pick_Ask(ProcPtr select)
{
    struct PlaceProc * proc = Proc_Find(sProc_Place);

    StartSubtitleHelp(select, GetStringFromIndex(proc->next == NEXT_WHO ? MSG_PLACE_WHO : MSG_PLACE_WHERE));
}

static CONST_DATA struct SelectInfo sPick = {
    .onInit = Pick_Ask,
    .onEnd = SubtitleMapSelect_End,
    .onSwitchIn = Pick_Nothing,
    .onSelect = Pick_One,
    .onCancel = Pick_Back,
};

static void Place_Pick(struct PlaceProc * proc)
{
    const struct Starts * starts = gStarts;
    int i;

    while (starts->arena != gPlaySt.chapterIndex)
        starts++;

    InitTargets(Team_Get(0)->xPos, Team_Get(0)->yPos);

    for (i = 0; i < starts->blueCount; i++)
    {
        int x = starts->blue[i][0];
        int y = starts->blue[i][1];

        if (proc->next == NEXT_WHO ? StandsAt(x, y) != NULL : x != proc->x || y != proc->y)
            AddTarget(x, y, 0, 0);
    }

    NewTargetSelection(&sPick);
}

/* ---------------------------------------------------------------- the menu */

static u8 Fight_Chosen(struct MenuProc * menu, struct MenuItemProc * item)
{
    struct PlaceProc * proc = Proc_Find(sProc_Place);

    proc->next = NEXT_FIGHT;
    EndSubtitleHelp();

    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6A | MENU_ACT_CLEAR;
}

static u8 Trade_Chosen(struct MenuProc * menu, struct MenuItemProc * item)
{
    struct PlaceProc * proc = Proc_Find(sProc_Place);

    proc->next = NEXT_WHO;
    EndSubtitleHelp();

    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6A | MENU_ACT_CLEAR;
}

static CONST_DATA struct MenuItemDef sCommands[] = {
    { .name = " Fight", .helpMsgId = MSG_PLACE_FIGHT_HELP, .isAvailable = MenuAlwaysEnabled, .onSelected = Fight_Chosen },
    { .name = " Trade places", .helpMsgId = MSG_PLACE_TRADE_HELP, .isAvailable = MenuAlwaysEnabled, .onSelected = Trade_Chosen },
    { 0 },
};

static CONST_DATA struct MenuDef sMenu = {
    .rect = { 1, 12, 11, 0 },
    .menuItems = sCommands,
    .onHelpBox = MenuStdHelpBox,
};

extern struct ProcCmd CONST_DATA gProcScr_TargetSelection[];

static void Place_Step(struct PlaceProc * proc)
{
    if (Proc_Find(gProcScr_TargetSelection) != NULL)
        return;

    if (proc->next == NEXT_MENU)
    {
        StartMenu(&sMenu, proc);

        if (Moving_Rule() != 0)
            StartSubtitleHelp(proc, GetStringFromIndex(Moving_Rule()));
    }
    else if (proc->next == NEXT_FIGHT)
        Proc_Break(proc);
    else
        Place_Pick(proc);
}

static CONST_DATA struct ProcCmd sProc_Place[] = {
    PROC_SLEEP(1),
    PROC_REPEAT(Place_Step),
    PROC_END
};

/* A scene hasn't drawn the arena or the frames of menus yet at this point. The original does it afterwards. */
void Place_Draw(void)
{
    SetTextFont(NULL);
    InitSystemTextFont();
    LoadUiFrameGraphics();
    UnpackChapterMapPalette();
    RenderBmMap();
}

/* The opening scene calls this once everyone is on the sand, and waits. */
void Place_Open(ProcPtr scene)
{
    if (gBout.fight == FIGHT_OF_RUN)
    {
        struct PlaceProc * proc = Proc_StartBlocking(sProc_Place, scene);

        proc->next = NEXT_MENU;
    }
}
