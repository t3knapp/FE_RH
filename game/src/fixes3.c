/* What the playtest of the builds found: how sure a critical may be, and the words that say more than they did. The
   other parts are where they belong: crowd.c (what one attack pays), deeds.c (one name a bout), classes.c (powers that
   count for less as a second class), guide.c (the rules, to read in a fight). */

#include "rules.h"
#include "classes.h"
#include "bksel.h"
#include "bmunit.h"
#include "bm.h"
#include "ctc.h"
#include "hardware.h"
#include "statscreen.h"

/* ---------------------------------------------------------------- B87 */

#define MOST_CRIT 75       /* nobody gets a better chance than this for free */
#define MOST_CRIT_EARLY 40 /* and ours not before their second class */

int Crit_Most(struct Unit * unit)
{
    return gRun.step != STEP_NONE && Is_OurPerson(unit) && unit->level < SECOND_LEVEL ? MOST_CRIT_EARLY : MOST_CRIT;
}

/* ---------------------------------------------------------------- the forecast */

/* The "x2" for someone who strikes twice. The original swings it from side to side, and over the damage. */
void Forecast_PutTimes(struct BattleForecastProc * proc)
{
    int y = proc->y * 8 + 40 + (COS((proc->unk_2C * 4) & 0xFF) * 2 >> 12);

    if (proc->hitCountA > 1)
        PutSprite(4, proc->x * 8 + (proc->x == 0 ? 71 : 67), y, gObject_16x16, proc->hitCountA + 0x22E6);
    if (proc->hitCountB > 1)
        PutSprite(4, proc->x * 8 + 23, y, gObject_16x16, proc->hitCountB + 0x22E6);
}
