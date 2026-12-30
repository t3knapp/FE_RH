#ifndef EXTRA_H
#define EXTRA_H

/* What a blow does to others beside the one who was attacked: an axe that goes on into the next rival, a lance that
   runs through two. These work out who and how much. Showing it, and who falls of it, is Harm_Later in trouble.h, as
   HARM_SPLASH.

   Ask while listening to strike, for strikes that are not hittingBack. */

#include "fight.h"

/* This much to the rival beside x, y who has the least health. Nobody there: nothing. */
void Extra_Splash(struct Unit * by, int x, int y, int damage);

/* To unit what a plain hit of by's would do, struck from the tile fromX, fromY. */
void Extra_PlainHit(struct Unit * by, struct Unit * unit, int fromX, int fromY);

/* Half of that. lives: and never the last of their health */
void Extra_HalfHit(struct Unit * by, struct Unit * unit, int fromX, int fromY, bool lives);

/* by strikes unit as well, from where they stand, with their own weapon and luck, and is not hit back. It costs no
   use and leaves unit's balance alone. */
void Extra_Strike(struct Unit * by, struct Unit * unit);

#endif
