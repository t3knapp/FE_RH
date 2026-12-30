/* Who has which power, and what those that just count do to every blow. classes.h explains, and
   docs/arena/classes/classes.md has the rules. */

#include "classes.h"
#include "beasts.h"
#include "crowd.h"

bool Is_OurPerson(struct Unit * unit)
{
    return UNIT_FACTION(unit) == FACTION_BLUE && unit->index != 0 && unit->index <= TEAM_MOST
        && gRun.mates[unit->index - 1].start != 0;
}

int Class_Start(struct Unit * unit, const struct Mate * mate)
{
    return mate->start == JOB_LORD ? JOB_BLADE : mate->start;
}

int Class_First(struct Unit * unit)
{
    int i;

    for (i = 0; gGains[i].job != 0; i++)
        if (gGains[i].job == unit->pClassData->number)
            return gGains[i].job;

    return 0;
}

bool Power_Own(struct Unit * unit, int job)
{
    struct Mate * mate;

    if (!Is_OurPerson(unit))
        return FALSE;

    mate = Team_Mate(unit);
    return job == Class_Start(unit, mate) || job == mate->second || job == Class_First(unit) || Beast_HasPower(unit, job);
}

struct Unit * Power_Keeper(struct Unit * unit, int job)
{
    struct PowerAsk ask;

    if (Power_Own(unit, job))
        return unit;
    if (!Is_OurPerson(unit))
        return NULL;

    ask.unit = unit;
    ask.job = job;
    ask.has = FALSE;
    ask.giver = NULL;
    Tell_power_shared(&ask);

    return ask.has ? ask.giver : NULL;
}

bool Power_Has(struct Unit * unit, int job)
{
    return Power_Keeper(unit, job) != NULL;
}

bool Power_IsLegend(struct Unit * unit, int job)
{
    if (!Is_OurPerson(unit))
        return FALSE;

    return Team_Mate(unit)->legend == job || Beast_IsLegendPower(unit, job);
}

bool Power_IsSmall(struct Unit * unit, int job)
{
    struct Unit * keeper = Power_Keeper(unit, job);

    return keeper != NULL && !Is_Beast(keeper) && Team_Mate(keeper)->second == job && !Power_IsLegend(keeper, job);
}

int Power_Newest(struct Unit * unit)
{
    struct Mate * mate;

    if (!Is_OurPerson(unit))
        return 0;

    mate = Team_Mate(unit);
    if (mate->second != 0)
        return mate->second;

    return Class_First(unit) != 0 ? Class_First(unit) : Class_Start(unit, mate);
}
