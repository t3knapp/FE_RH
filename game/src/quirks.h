#ifndef QUIRKS_H
#define QUIRKS_H

/* What is special about each of the 24 fighters. docs/arena/FIGHTERS.md has them all. A quirk only counts in a run, never
   in the fixed fights of the tables, and it is never shared or doubled. */

#include "fight.h"

/* TRUE if this is one of our people in a run, and that one: PID_. The game's unit or a battle unit's */
bool Quirk_Is(struct Unit * unit, int person);

/* Says a person's quirk, on one line. Nothing for the noble and for beasts */
void Quirk_Say(int person);

/* Whether someone of ours is a captain whom the player spared, by their PID_ */
bool Is_OnceCaptain(int person);

#define YSTRA_REACH 2 /* tiles */
#define VEY_FASTER 3  /* this much faster strikes twice */
#define LARK_COSTS 2  /* roar, for their encore */

#endif
