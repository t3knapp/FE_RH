/* What is remembered about everyone in a fight. fight.h says who fills it in. */

#include "fight.h"

#define A_SIDE 16

RUN_DATA struct Fighter gFighters[2 * A_SIDE] = { 0 };
RUN_DATA u32 gMarkedRows[24] = { 0 };

struct Fighter * Fighter_Of(struct Unit * unit)
{
    int place = (unit->index & 0x3F) - 1;

    if (place >= A_SIDE)
        place = A_SIDE - 1;

    return &gFighters[(UNIT_FACTION(unit) == FACTION_RED ? A_SIDE : 0) + place];
}

void Fighters_Forget(void)
{
    CpuFill16(0, gFighters, sizeof(gFighters));
    CpuFill16(0, gMarkedRows, sizeof(gMarkedRows));
}
