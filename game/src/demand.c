/* The crowd's demand: one thing they ask for in each bout of a run. It pays roar, once, and costs nothing to
   ignore (CROWD.md, "The demand"). The three are Full Voice's. The road map shows which it is. */

#include "road.h"
#include "crowd.h"
#include "pasts.h"
#include "builds.h"
#include "bm.h"

#define DEMAND_PAYS 2
#define FIRST_BLOOD_TURNS 2

struct Demand
{
    u8 kind; /* DEMAND_, or DEMAND_NONE once it is met */
    u8 bloody; /* who of ours has hurt a rival, one bit each */
    u8 again;  /* this is the second one, which three Performers get */
};

RUN_DATA struct Demand gDemand = { 0 };

void Demand_Begins(void * nothing)
{
    struct Stop stop;

    gDemand.kind = DEMAND_NONE;
    gDemand.bloody = 0;
    gDemand.again = FALSE;

    if (gBout.fight == FIGHT_OF_RUN)
    {
        Road_Here(&stop);
        gDemand.kind = stop.demand;
    }
}

int Demand_Now(void)
{
    return gDemand.kind;
}

/* With three Performers the crowd wants something more: whatever can still be done after the first. */
static void AskAgain(int met)
{
    if (gDemand.again || met == DEMAND_LAST_BLOW || !Past_IsBig(PAST_PERFORMER))
        return;

    gDemand.again = TRUE;
    gDemand.kind = met == DEMAND_FIRST_BLOOD ? DEMAND_ALL_BLOOD : DEMAND_LAST_BLOW;
    News_Say(NULL, MSG_DEMAND_AGAIN, gRoadWords.demands[gDemand.kind]);
}

static void Meet(void)
{
    int met = gDemand.kind;

    gDemand.kind = DEMAND_NONE;
    AskAgain(met);
    Tell_demand_met(0);
    Crowd_Cheer(DEMAND_PAYS);
}

static bool IsUp(struct Unit * unit)
{
    return UNIT_IS_VALID(unit) && !(unit->state & (US_DEAD | US_HIDDEN | US_NOT_DEPLOYED)) && unit->curHP != 0;
}

static bool IsLastRival(struct Unit * unit)
{
    int i;
    u8 more = FALSE;

    if (gBout.kind == BOUT_CAPTAIN)
        return (unit->pCharacterData->attributes & CA_BOSS) != 0;

    for (i = FACTION_RED + 1; i <= FACTION_RED + STARTS_RED; i++)
        if (GetUnit(i) != unit && IsUp(GetUnit(i)))
            return FALSE;

    Tell_more_rivals(&more);
    return !more;
}

static bool IsFirstBlood(struct Fall * fall)
{
    return gDemand.kind == DEMAND_FIRST_BLOOD && UNIT_FACTION(fall->unit) == FACTION_RED
        && gPlaySt.chapterTurnNumber <= FIRST_BLOOD_TURNS;
}

static bool IsLastBlow(struct Fall * fall)
{
    return gDemand.kind == DEMAND_LAST_BLOW && UNIT_FACTION(fall->unit) == FACTION_RED
        && fall->by != NULL && fall->by->pCharacterData->number == PID_LORD && IsLastRival(fall->unit);
}

void Demand_SeesFall(struct Fall * fall)
{
    if (IsFirstBlood(fall))
        Meet();

    if (IsLastBlow(fall))
        Meet();
}

void Demand_WillPay(struct FallPays * pays)
{
    if (IsFirstBlood(&pays->fall) || IsLastBlow(&pays->fall))
        pays->roar += DEMAND_PAYS;
}

void Demand_SeesStrike(struct Strike * strike)
{
    int i;

    if (!strike->landed || strike->damage == 0
        || UNIT_FACTION(strike->from) != FACTION_BLUE || strike->from->index > 8)
        return;

    gDemand.bloody |= 1 << (strike->from->index - 1);

    if (gDemand.kind != DEMAND_ALL_BLOOD)
        return;

    for (i = 0; i < gRun.size; i++)
        if (IsUp(Team_Get(i)) && !(gDemand.bloody >> i & 1))
            return;

    Meet();
}
