/* The reward for a won bout: three offers of the kind the road promised, of which one is kept. And naming
   that kind before a big bout. docs/arena/REWARDS.md */

#include "rest.h"
#include "beasts.h"
#include "consumables.h"
#include "gear.h"
#include "houses.h"
#include "packs.h"
#include "page.h"
#include "run.h"
#include "bmitem.h"
#include "fontgrp.h"

#define OFFERS ARRAY_COUNT(gRest.offers)

/* ---------------------------------------------------------------- what it is */

/* Rolls go by the fight. A dangerous one rolls as if it were a fight later, and an elite one two. */
static int RollAs(void)
{
    struct Stop stop;

    Road_Here(&stop);

    return gRest.after + (stop.prize == PRIZE_ELITE_PACK ? 2 : stop.danger >= 2 ? 1 : 0);
}

static int Prize(void)
{
    struct Stop stop;

    Road_Here(&stop);
    return stop.prize;
}

static int Offers_Count(void)
{
    return OFFERS;
}

static int Reward_Back(ProcPtr proc)
{
    return PAGE_REFUSES;
}

/* ---------------------------------------------------------------- three ways to train */

struct Lesson
{
    u16 name, help;
    u8 exp, people;
};

static CONST_DATA struct Lesson sLessons[OFFERS] = {
    { MSG_REWARD_ONE, MSG_REWARD_ONE_HELP, 100, 1 },
    { MSG_REWARD_TWO, MSG_REWARD_TWO_HELP, 60, 2 },
    { MSG_REWARD_ALL, MSG_REWARD_ALL_HELP, 40, TEAM_MOST },
};

static void Lesson_Row(int row)
{
    Say(sLessons[row].name);
}

static void Lesson_About(int row)
{
    Say(sLessons[row].help);
    SayLine(1);
    Say(MSG_REST_TRAIN_LIMIT);
}

static int Lesson_Pick(ProcPtr proc, int row)
{
    gRest.done |= DONE_REWARD;
    Train_Open(sLessons[row].exp, sLessons[row].people, proc);
    return PAGE_CLOSES;
}

static CONST_DATA struct Page sPageLessons = {
    .title = MSG_REWARD_TITLE,
    .count = Offers_Count,
    .row = Lesson_Row,
    .about = Lesson_About,
    .pick = Lesson_Pick,
    .back = Reward_Back,
};

/* ---------------------------------------------------------------- ways in */

void Reward_Open(ProcPtr parent)
{
    Rest_Look();

    if (gRest.done & DONE_REWARD)
    {
        /* Switched off halfway */
        if (gRest.lessonPeople != 0)
            Train_OpenAgain(parent);
        else if (gRest.madeFor != FOR_NONE)
            Recruit_OpenAgain(parent);
        else
            Gear_GivePending(parent);
        return;
    }

    if (Prize() == PRIZE_RECRUIT)
    {
        gRest.done |= DONE_REWARD;
        Recruit_Open(FOR_REWARD, parent);
    }
    else if (Prize() == PRIZE_TRAINING && Train_IsPossible())
        Page_Open(&sPageLessons, parent);
    else if (Prize() == PRIZE_CONSUMABLES || Prize() == PRIZE_CHARM)
        Kit_Open(Prize(), RollAs(), parent);
    else
        Packs_Open(RollAs(), Prize() == PRIZE_ELITE_PACK, parent);
}

/* ---------------------------------------------------------------- naming it, before a big bout */

struct Name
{
    u8 kind;
    u16 name, help;
};

static CONST_DATA struct Name sPrizes[] = {
    { PRIZE_RECRUIT, MSG_NAME_PRIZE_RECRUIT, MSG_NAME_PRIZE_RECRUIT_HELP },
    { PRIZE_TRAINING, MSG_NAME_PRIZE_TRAINING, MSG_NAME_PRIZE_TRAINING_HELP },
    { PRIZE_PACK, MSG_NAME_PRIZE_PACK, MSG_NAME_PRIZE_PACK_HELP },
    { PRIZE_CONSUMABLES, MSG_NAME_PRIZE_KIT, MSG_NAME_PRIZE_KIT_HELP },
    { PRIZE_CHARM, MSG_NAME_PRIZE_CHARM, MSG_NAME_PRIZE_CHARM_HELP },
};

static int Name_Count(void)
{
    return ARRAY_COUNT(sPrizes);
}

static void Name_Row(int row)
{
    Say(sPrizes[row].name);
}

static void Name_About(int row)
{
    Say(sPrizes[row].help);
}

static int Name_Pick(ProcPtr proc, int row)
{
    gRun.named = sPrizes[row].kind;
    Run_Save();
    return PAGE_CLOSES;
}

static CONST_DATA struct Page sPageName = {
    .title = MSG_NAME_PRIZE_TITLE,
    .count = Name_Count,
    .row = Name_Row,
    .about = Name_About,
    .pick = Name_Pick,
    .back = Reward_Back,
};

void Reward_Name(ProcPtr parent)
{
    Page_Open(&sPageName, parent);
}
