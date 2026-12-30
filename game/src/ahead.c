/* The team, with everyone's classes and what the next promotion can bring (B24). It opens over any other page with
   Start, and from the menu in a fight. */

#include "classes.h"
#include "beasts.h"
#include "builds.h"
#include "deeds.h"
#include "page.h"
#include "power_words.h"
#include "bm.h"
#include "bmio.h"
#include "bmlib.h"
#include "bmudisp.h"
#include "fontgrp.h"
#include "mu.h"
#include "playerphase.h"
#include "sysutil.h"
#include "uimenu.h"
#include "rest.h"
#include "unlocks.h"

#define A_LEVEL 100

int Class_Offers(struct Unit * unit, const struct Mate * mate, u8 * offers);

SCRATCH_DATA static u8 sIsOpen = 0;

bool Ahead_IsOpen(void)
{
    return sIsOpen;
}

static int Ahead_Count(void)
{
    return Team_Size() + 1; /* and the way to their pasts, names and Chants */
}

static void Ahead_Row(int row)
{
    struct Unit * unit = Team_Get(row);
    struct Mate * mate;
    int i;

    if (row == Team_Size())
    {
        SayColor(TEXT_COLOR_SYSTEM_GOLD);
        Say(MSG_AHEAD_MORE);
        return;
    }

    mate = Team_Mate(unit);
    SayName(unit);
    SayAt(44);
    Say(MSG_LEVEL);
    SayNumber(unit->level);
    SayAt(76);

    if (Is_Beast(unit))
    {
        /* what it is, and what became of it */
        Say(GetClassData(Beast_Trick(unit))->nameTextId);

        for (i = 0; i < 2; i++)
            if (Beast_Form(mate, i) != FORM_NONE)
            {
                Say(MSG_AHEAD_AND);
                Form_Name(Beast_Form(mate, i));
            }

        return;
    }

    Say(unit->pClassData->nameTextId);

    if (mate->second != 0)
    {
        Say(MSG_AHEAD_AND);
        Say(GetClassData(mate->second)->nameTextId);
    }
}

static void Ahead_About(int row)
{
    struct Unit * unit = Team_Get(row);
    struct Mate * mate;
    int level, picks, i, count;
    u8 offers[3];

    if (row == Team_Size())
    {
        Say(MSG_AHEAD_MORE_HELP);
        return;
    }

    mate = Team_Mate(unit);
    picks = Class_Picks(unit, mate);
    level = picks == 0 ? FIRST_LEVEL : SECOND_LEVEL;

    if (picks == 3 && Is_Beast(unit))
    {
        Form_Say(Beast_Legend(mate), TRUE);
        return;
    }

    if (picks == 3)
    {
        Power_Say(mate->legend, TRUE);
        return;
    }

    if (picks == 2 && !Unlock_IsOpen(LOCK_LEGENDS, 0))
    {
        Say(MSG_AHEAD_NO_LEGENDS);
    }
    else if (picks == 2)
    {
        Say(MSG_AHEAD_LEGEND);
        SayNumber(Epithet_Count(unit));
        Say(MSG_NEW_STOP);
    }
    else
    {
        int left = (level - unit->level) * A_LEVEL - unit->exp;

        if (Is_Beast(unit))
            Say(picks == 0 ? MSG_AHEAD_FORM_FIRST : MSG_AHEAD_FORM_SECOND);
        else
            Say(picks == 0 ? MSG_AHEAD_FIRST : MSG_AHEAD_SECOND);
        SayNumber(left > 0 ? left : 0);
        Say(MSG_AHEAD_IN);
    }

    SayLine(1);
    count = Class_Offers(unit, mate, offers);

    for (i = 0; i < count; i++)
    {
        if (i != 0)
            Say(MSG_AHEAD_AND);
        Class_SayOffer(unit, offers[i]);
    }
}

static int Ahead_Pick(ProcPtr proc, int row)
{
    if (row == Team_Size())
        Team_Open(proc);
    else
        Deeds_Open(proc, Team_Get(row));

    return PAGE_STAYS;
}

static int Ahead_Back(ProcPtr proc)
{
    sIsOpen = FALSE;
    return PAGE_CLOSES;
}

static CONST_DATA struct Page sPageAhead = {
    .title = MSG_AHEAD_TITLE,
    .count = Ahead_Count,
    .row = Ahead_Row,
    .about = Ahead_About,
    .pick = Ahead_Pick,
    .back = Ahead_Back,
};

void Ahead_Open(ProcPtr parent)
{
    sIsOpen = TRUE;
    Page_Open(&sPageAhead, parent);
}

/* ---------------------------------------------------------------- from the map */

static u8 Ahead_IsAvailable(const struct MenuItemDef * def, int number)
{
    return gRun.step != STEP_NONE ? MENU_ENABLED : MENU_NOTSHOWN;
}

static CONST_DATA struct ProcCmd sProc_AheadOnMap[] = {
    PROC_CALL(LockGame),
    PROC_CALL_ARG(NewFadeOut, 16),
    PROC_WHILE(FadeOutExists),
    PROC_CALL(BMapDispSuspend),
    PROC_YIELD,
    PROC_CALL(Ahead_Open),
    PROC_YIELD,
    PROC_CALL(BMapDispResume),
    PROC_CALL(RefreshBMapGraphics),
    PROC_CALL(StartFastFadeFromBlack),
    PROC_REPEAT(WaitForFade),
    PROC_CALL(UnlockGame),
    PROC_END
};

static u8 Ahead_Chosen(struct MenuProc * menu, struct MenuItemProc * item)
{
    Proc_Start(sProc_AheadOnMap, PROC_TREE_3);
    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6A | MENU_ACT_CLEAR;
}

CONST_DATA struct MenuItemDef gAheadCommand = {
    .name = " Classes",
    .helpMsgId = MSG_AHEAD_HELP,
    .isAvailable = Ahead_IsAvailable,
    .onSelected = Ahead_Chosen,
};
