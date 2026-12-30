#ifndef RELICS_H
#define RELICS_H

/* The famous weapons, each with a rule of its own: docs/arena/RELICS.md. They never break, nobody can knock them loose,
   and only elites pay them. */

#include "fight.h"

s8 Relic_Is(int item);

/* Anywhere in their hands. Relics that only change blows have to be the weapon of that blow. */
s8 Relic_Has(struct Unit * unit, int item);

/* Vidofnir: they count as two people for each of their pasts. */
s8 Relic_CountsTwice(struct Unit * unit);

/* Sieglinde: teammates in the eight tiles around them have their newest power too. */
s8 Relic_Shares(struct Unit * giver);

/* Siegmund, with no teammate around: they hit back at everyone, every time, from any distance. */
s8 Relic_AlwaysHitsBack(struct BattleUnit * bu);

/* Latona: once a circuit, someone the crowd condemned lives. TRUE if this one does, and then it is used up. */
s8 Relic_Saves(struct Unit * unit);

/* The same for the Crowdpleaser's whole team. now: use it up, and not only ask */
s8 Relic_SavesTeam(s8 now);

#endif
