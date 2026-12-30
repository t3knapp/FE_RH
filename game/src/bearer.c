/* The Standard Bearer: whoever stands in one of the eight tiles around the noble has the noble's class powers too, but
   never a legend's. */

#include "houses.h"
#include "powers.h"

/* The trick they started with, until their first class takes its place. */
static bool IsShared(struct Unit * noble, int job)
{
    int first = Class_First(noble);

    if (job == 0)
        return FALSE;

    return job == (first != 0 ? first : Class_Start(noble, Team_Mate(noble))) || job == Team_Mate(noble)->second;
}

struct Unit * Bearer_Of(int job)
{
    struct Unit * noble = GetUnit(FACTION_BLUE + 1);

    return gRun.house == HOUSE_STANDARD_BEARER && Is_OurPerson(noble) && Is_OnSand(noble) && IsShared(noble, job) ? noble : NULL;
}

int Bearer_Lends(int which)
{
    struct Unit * noble = GetUnit(FACTION_BLUE + 1);
    int first;

    if (gRun.house != HOUSE_STANDARD_BEARER || !Is_OurPerson(noble) || !Is_OnSand(noble))
        return 0;

    first = Class_First(noble);

    return which != 0 ? Team_Mate(noble)->second : first != 0 ? first : Class_Start(noble, Team_Mate(noble));
}

void Bearer_Shares(struct PowerAsk * ask)
{
    struct Unit * noble = Bearer_Of(ask->job);
    int dx, dy;

    if (ask->has || noble == NULL || noble->index == (u8) ask->unit->index)
        return;

    dx = noble->xPos - ask->unit->xPos;
    dy = noble->yPos - ask->unit->yPos;

    if (ABS(dx) <= 1 && ABS(dy) <= 1)
    {
        ask->has = TRUE;
        ask->giver = noble;
    }
}
