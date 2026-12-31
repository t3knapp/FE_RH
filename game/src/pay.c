/* What the last win paid, and the closing words that say so (B15). docs/arena/RUN.md */

#include "rest.h"
#include "crowdpleaser.h"
#include "road.h"

extern const char * const gOurText[];

/* Of the last win: the purse, what the roar was worth, and both */
SCRATCH_DATA static u8 sPaid[3] = { 0 };

void Pay_Is(int purse, int roar)
{
    sPaid[0] = purse;
    sPaid[1] = roar;
    sPaid[2] = purse + roar;
}

static char * AddNumber(char * to, int number)
{
    if (number >= 10)
        to = AddNumber(to, number / 10);

    *to++ = '0' + number % 10;
    return to;
}

/* The closing words of a run's bout, with a number for each # in them. FALSE if nothing was paid. */
bool Pay_Say(char * to)
{
    const char * from = gOurText[Bar_Words(MSG_BOUT_PAYS) - MSG_FIRST];
    int i = 0;

    if (gBout.fight != FIGHT_OF_RUN || sPaid[2] == 0)
        return FALSE;

    for (; *from != 0; from++)
        if (*from == '#')
            to = AddNumber(to, sPaid[i++]);
        else
            *to++ = *from;

    *to = 0;
    return TRUE;
}
