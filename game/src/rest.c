/* The rest action: recruit, train or patch up. And what a rest remembers. */

#include "rest.h"
#include "crowdpleaser.h"
#include "page.h"
#include "run.h"
#include "chants.h"
#include "houses.h"
#include "fontgrp.h"

RUN_DATA struct Rest gRest = { 0 };
SCRATCH_DATA static struct Dice sDice = { 0 };

int Team_Size(void)
{
    return gRun.size;
}

void Rest_Dice(int purpose, int use)
{
    Dice_Start(&sDice, purpose, use * 0x10 + gRest.after);
}

int Rest_Roll(int below)
{
    return Dice_Roll(&sDice, below);
}

void Rest_Look(void)
{
    if (gRest.after == gRun.won)
        return;

    CpuFill16(0, &gRest, sizeof(gRest));
    gRest.after = gRun.won;
}

/* A win pays the circuit's purse, and a coin for each point of roar left, but for whoever lives off it and keeps it.
   The last one pays in freedom. */
void Rest_Purse(void)
{
    static CONST_DATA u8 purses[] = { PURSE_1, PURSE_2, PURSE_3 };
    int purse, roar;

    Pay_Is(0, 0);

    if (gRun.won >= BOUTS)
        return;

    purse = purses[CIRCUIT_OF(gRun.won) - 1];
    roar = Bar_IsHouse() ? 0 : gCrowd.roar * (Chant_Has(CHANT_SEASON_TICKETS) ? 2 : 1);
    gRun.coins += purse + roar;
    Pay_Is(purse, roar);
}

enum
{
    RECRUIT,
    TRAIN,
    PATCH_UP,
    LET_GO, /* free, and only for a Warlord */
    ACTIONS,
};

static int Rest_Count(void)
{
    return gRun.house == HOUSE_WARLORD && Team_Size() > 1 ? ACTIONS : ACTIONS - 1;
}

static bool SomeoneIsHurt(void)
{
    int i;

    if (Bar_IsHouse())
        return Bar_Left() < BAR_FULL;

    for (i = 0; i < Team_Size(); i++)
        if (Team_Get(i)->curHP < Team_Get(i)->maxHP || Team_Mate(Team_Get(i))->hurt)
            return TRUE;

    return FALSE;
}

static void Rest_Row(int row)
{
    static CONST_DATA u16 names[ACTIONS] = { MSG_REST_RECRUIT, MSG_REST_TRAIN, MSG_REST_PATCH, MSG_REST_LET_GO };

    if (row == TRAIN && !Train_IsPossible())
        SayColor(TEXT_COLOR_SYSTEM_GRAY);

    Say(names[row]);
}

static void Rest_About(int row)
{
    switch (row)
    {
    case RECRUIT:
        Say(MSG_REST_RECRUIT_HELP);
        SayLine(1);
        Say(Team_Size() < FIGHT_MOST ? MSG_REST_RECRUIT_ROOM : MSG_REST_RECRUIT_FULL);
        break;

    case TRAIN:
        Say(Train_IsPossible() ? MSG_REST_TRAIN_HELP : MSG_REST_TRAIN_DONE);
        SayLine(1);
        Say(MSG_REST_TRAIN_LIMIT);
        break;

    case PATCH_UP:
        Say(MSG_REST_PATCH_HELP);
        SayLine(1);
        Say(SomeoneIsHurt() ? MSG_REST_PATCH_HURT : MSG_REST_PATCH_FINE);
        break;

    case LET_GO:
        Say(MSG_REST_LET_GO_HELP);
        SayLine(1);
        Warlord_Say(Team_Size() - 1);
        break;
    }
}

/* Everyone's health, in gold if they are missing some, for it decides which to take */
static void Rest_Beside(int row)
{
    int i;

    if (Bar_IsHouse())
    {
        Say(MSG_BAR_ROAR);
        SayAt(44);
        if (Bar_Left() < BAR_FULL)
            SayColor(TEXT_COLOR_SYSTEM_GOLD);
        SayNumber(Bar_Left());
        return;
    }

    for (i = 0; i < Team_Size(); i++)
    {
        struct Unit * unit = Team_Get(i);

        SayLine(i);
        SayName(unit);
        SayAt(44);
        if (unit->curHP < unit->maxHP)
            SayColor(TEXT_COLOR_SYSTEM_GOLD);
        SayNumber(unit->curHP);
    }
}

static CONST_DATA struct Page sPageHealth;

static void PatchUp(void)
{
    int i;

    if (Bar_IsHouse())
        Bar_PatchUp();

    for (i = 0; i < Team_Size(); i++)
    {
        Team_Get(i)->curHP = Team_Get(i)->maxHP;
        Team_Mate(Team_Get(i))->hurt = FALSE;
    }
}

static int Rest_Pick(ProcPtr proc, int row)
{
    if (row == TRAIN && !Train_IsPossible())
        return PAGE_REFUSES;

    if (row == LET_GO)
    {
        Recruit_LetGo(proc);
        return PAGE_STAYS;
    }

    gRest.done |= DONE_ACTION;

    switch (row)
    {
    case RECRUIT:
        Recruit_Open(FOR_ACTION, proc);
        break;

    case TRAIN:
        Train_Open(100, 1, proc);
        break;

    case PATCH_UP:
        PatchUp();
        Run_Save();
        Page_Open(&sPageHealth, proc);
        break;
    }

    return PAGE_CLOSES;
}

static int Rest_Back(ProcPtr proc)
{
    return PAGE_REFUSES;
}

static CONST_DATA struct Page sPageRest = {
    .title = MSG_REST_TITLE,
    .side = TRUE,
    .count = Rest_Count,
    .row = Rest_Row,
    .about = Rest_About,
    .beside = Rest_Beside,
    .pick = Rest_Pick,
    .back = Rest_Back,
};

/* ---------------------------------------------------------------- everyone is patched up */

static int Health_Count(void)
{
    return Bar_IsHouse() ? 1 : Team_Size();
}

static void Health_Row(int row)
{
    struct Unit * unit = Team_Get(row);

    if (Bar_IsHouse())
        Say(MSG_BAR_ROAR);
    else
        SayName(unit);

    SayAt(72);
    SayColor(TEXT_COLOR_SYSTEM_GREEN);
    SayNumber(Bar_IsHouse() ? Bar_Left() : unit->curHP);
    Say(MSG_REST_SLASH);
    SayNumber(Bar_IsHouse() ? BAR_FULL : unit->maxHP);
}

static void Health_About(int row)
{
    Say(MSG_HEALTH_ABOUT);
}

static int Health_Pick(ProcPtr proc, int row)
{
    return PAGE_CLOSES;
}

static CONST_DATA struct Page sPageHealth = {
    .title = MSG_HEALTH_TITLE,
    .count = Health_Count,
    .row = Health_Row,
    .about = Health_About,
    .pick = Health_Pick,
    .back = Page_CloseAlways,
};

void Rest_Open(ProcPtr parent)
{
    Rest_Look();

    if (gRest.lessonPeople != 0)
        Train_OpenAgain(parent);
    else if (gRest.madeFor != FOR_NONE)
        Recruit_OpenAgain(parent);
    else if (!(gRest.done & DONE_ACTION))
        Page_Open(&sPageRest, parent);
}
