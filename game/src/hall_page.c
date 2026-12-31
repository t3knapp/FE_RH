/* The pages of the hall (hall.h): all twelve, from the page of the team or the opening menu, and once more when a team has just entered. */

#include "hall.h"
#include "deeds.h"
#include "page.h"
#include "road.h"
#include "runs.h"
#include "fontgrp.h"

SCRATCH_DATA static struct Unit sShown = { 0 }; /* one of them, for their face */

static const struct Hero * HeroAt(int row)
{
    return &gRecord.hall[row];
}

static int InHall(void)
{
    int count = 0;

    while (count < HALL_MOST && HeroAt(count)->as.person != 0)
        count++;

    return count;
}

static int Hall_Count(void)
{
    return InHall() != 0 ? InHall() : 1;
}

static void Hall_Row(int row)
{
    const struct Hero * hero = HeroAt(row);

    if (InHall() == 0)
    {
        SayColor(TEXT_COLOR_SYSTEM_GRAY);
        Say(MSG_HALL_EMPTY);
        return;
    }

    SayColor(hero->isRetired ? TEXT_COLOR_SYSTEM_GRAY : hero->isBest ? TEXT_COLOR_SYSTEM_GOLD : TEXT_COLOR_SYSTEM_WHITE);
    Say(GetCharacterData(hero->as.person)->nameTextId);
    SayAt(48);
    Say(GetClassData(hero->as.job)->nameTextId);
}

static void Hall_About(int row)
{
    const struct Hero * hero = HeroAt(row);
    int i;

    if (InHall() == 0)
    {
        Say(MSG_HALL_EMPTY_HELP);
        SayLine(1);
        SaySecond(MSG_HALL_EMPTY_HELP);
        return;
    }

    if (hero->epithets[0] == 0)
    {
        SayColor(TEXT_COLOR_SYSTEM_GRAY);
        Say(MSG_TEAM_NO_NAME);
    }

    for (i = 0; i < 2 && hero->epithets[i] != 0; i++)
    {
        SayColor(TEXT_COLOR_SYSTEM_GOLD);
        if (i != 0)
            Say(MSG_TEAM_COMMA);
        Say(Epithet_Name(hero->epithets[i]));
    }

    SayLine(1);
    Say(hero->isRetired ? MSG_HALL_RETIRED : hero->isBest ? MSG_HALL_BEST : MSG_HALL_MAY_RETURN);
}

static void Hall_Beside(int row)
{
    const struct Hero * hero = HeroAt(row);
    int i;

    if (InHall() == 0)
        return;

    CpuFill16(0, &sShown, sizeof(sShown));
    sShown.pCharacterData = GetCharacterData(hero->as.person);
    sShown.pClassData = GetClassData(hero->as.job);
    SayFace(&sShown);
    Say(MSG_LEVEL);
    SayNumber(hero->as.level);

    for (i = 0; i < 2; i++)
        if (hero->as.items[i] != 0)
        {
            SayLine(3 + i);
            SayItem(hero->as.items[i]);
        }
}

static int Hall_Pick(ProcPtr proc, int row)
{
    return PAGE_CLOSES;
}

static void Hall_Title(void)
{
    Runs_SayTabs(FALSE);
}

CONST_DATA struct Page gPageHall = {
    .sayTitle = Hall_Title,
    .side = TRUE,
    .count = Hall_Count,
    .row = Hall_Row,
    .about = Hall_About,
    .beside = Hall_Beside,
    .pick = Hall_Pick,
    .back = Page_CloseAlways,
    .turn = &gPageRuns,
};

static CONST_DATA struct Page sPageEntered = {
    .title = MSG_HALL_ENTERED,
    .side = TRUE,
    .count = Hall_Count,
    .row = Hall_Row,
    .about = Hall_About,
    .beside = Hall_Beside,
    .pick = Hall_Pick,
    .back = Page_CloseAlways,
    .slow = TRUE,
};

void Hall_Read(ProcPtr proc)
{
    Page_Open(&gPageHall, proc);
}

/* After the page about what became of everyone (last_page.c). Hall_Entered still knows an earlier run's after a loss. */
void Hall_TellEnd(ProcPtr proc)
{
    if (gRun.won == BOUTS && Hall_Entered() != 0)
        Page_Open(&sPageEntered, proc);
}
