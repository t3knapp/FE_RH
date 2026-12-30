/* The crowd's demand: one thing they ask for in each bout of a run. It pays roar, once, and costs nothing to
   ignore (CROWD.md, "The demand"). The three are Full Voice's. The road map shows which it is. */

#include "road.h"
#include "crowd.h"
#include "bm.h"

#define DEMAND_PAYS 2
#define FIRST_BLOOD_TURNS 2

struct Demand
{
    u8 kind; /* DEMAND_, or DEMAND_NONE once it is met */
    u8 bloody; /* who of ours has hurt a rival, one bit each */
};

RUN_DATA struct Demand gDemand = { 0 };

void Demand_Begins(void * nothing)
{
    struct Stop stop;

    gDemand.kind = DEMAND_NONE;
    gDemand.bloody = 0;

    if (gBout.fight == FIGHT_OF_RUN)
    {
        Road_Here(&stop);
        gDemand.kind = stop.demand;
    }
}

static void Meet(void)
{
    gDemand.kind = DEMAND_NONE;
    Crowd_Cheer(DEMAND_PAYS);
}

static bool IsUp(struct Unit * unit)
{
    return UNIT_IS_VALID(unit) && !(unit->state & (US_DEAD | US_HIDDEN | US_NOT_DEPLOYED)) && unit->curHP != 0;
}

static bool IsLastRival(struct Unit * unit)
{
    int i;

    for (i = FACTION_RED + 1; i <= FACTION_RED + STARTS_RED; i++)
        if (GetUnit(i) != unit && IsUp(GetUnit(i)))
            return FALSE;

    return TRUE;
}

void Demand_SeesFall(struct Fall * fall)
{
    if (UNIT_FACTION(fall->unit) != FACTION_RED)
        return;

    if (gDemand.kind == DEMAND_FIRST_BLOOD && gPlaySt.chapterTurnNumber <= FIRST_BLOOD_TURNS)
        Meet();

    if (gDemand.kind == DEMAND_LAST_BLOW && fall->by != NULL && fall->by->pCharacterData->number == PID_LORD
        && IsLastRival(fall->unit))
        Meet();
}

void Demand_SeesStrike(struct Strike * strike)
{
    int i;

    if (gDemand.kind != DEMAND_ALL_BLOOD || !strike->landed || strike->damage == 0
        || UNIT_FACTION(strike->from) != FACTION_BLUE || strike->from->index > 8)
        return;

    gDemand.bloody |= 1 << (strike->from->index - 1);

    for (i = 0; i < gRun.size; i++)
        if (IsUp(Team_Get(i)) && !(gDemand.bloody >> i & 1))
            return;

    Meet();
}
