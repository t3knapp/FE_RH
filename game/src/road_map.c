/* The first screens of a run and the map of a circuit. Stand-ins for now. */

#include "road.h"
#include "bmitem.h"

void Road_Open(ProcPtr proc)
{
    int i = 0;

    while (!Road_IsOpen(i))
        i++;

    gRun.stop = i;
    if (gRun.won % BOUTS_A_CIRCUIT == 0)
        gRun.round1 = i;
}

void Start_House(ProcPtr proc)
{
}

void Start_Weapon(ProcPtr proc)
{
    UnitAddItem(Team_Add(PID_LORD, JOB_LORD), MakeNewItem(ITEM_SWORD_STEEL));
}

void Start_Fighters(ProcPtr proc)
{
    int i, j;

    for (i = 0; i < 2; i++)
    {
        struct Unit * unit = Team_Add(gRoster[i].person, gRoster[i].job);

        for (j = 0; j < 2; j++)
            if (gRoster[i].items[j] != 0)
                UnitAddItem(unit, MakeNewItem(gRoster[i].items[j]));
    }
}
