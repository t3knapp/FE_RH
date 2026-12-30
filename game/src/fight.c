/* What is remembered about everyone in a fight. fight.h says who fills it in. */

#include "fight.h"

RUN_DATA struct Fighter gFighters[2 * MOST_FIGHTERS] = { 0 };
RUN_DATA u32 gMarkedRows[ARENA_ROWS] = { 0 };

struct Fighter * Fighter_Of(struct Unit * unit)
{
    int place = (unit->index & 0x3F) - 1;

    if (place >= MOST_FIGHTERS)
        place = MOST_FIGHTERS - 1;

    return &gFighters[(UNIT_FACTION(unit) == FACTION_RED ? MOST_FIGHTERS : 0) + place];
}

void Fighters_Forget(void)
{
    CpuFill16(0, gFighters, sizeof(gFighters));
    CpuFill16(0, gMarkedRows, sizeof(gMarkedRows));
}
