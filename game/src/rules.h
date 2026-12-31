#ifndef RULES_H
#define RULES_H

/* Between rules.c, which works the fight out, and rules_show.c, which shows it. fight.h is for everyone. */

#include "fight.h"

/* The attacker's second strike in the last battle worked out. The first may have used up a brace or a lost
   balance, and then the second has other numbers. */
struct SecondStrike
{
    u8 count; /* their strikes in all. Below 2, the rest means nothing */
    u8 damage, hit, crit;
};

extern struct SecondStrike gSecondStrike;

int Rules_TheirStrikes(void); /* of whoever is aimed at in the forecast, when it is their turn */

/* The best chance of a critical that this one can have without paying (B87) */
int Crit_Most(struct Unit * unit);

/* For the battle screen, once the blows are shown: does at once what else would wait for the map, so what they earned
   is known. FALSE if there were none. */
bool Rules_ExchangeEnds(void);

#endif
