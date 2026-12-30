#ifndef EXTRA_H
#define EXTRA_H

/* Harm to others beside the one who was attacked: an axe that goes on into the next rival, a lance that runs through
   two. It waits until the exchange is over and the map is back, and then the screen shows one after another. The health
   is taken as HARM_EXTRA, so the crowd, captains and traps know what to do about whoever falls.

   Ask for it while listening to strike, for strikes that are not hittingBack and not helping. */

#include "fight.h"

/* This much to the rival beside x, y who has the least health. Nobody there: nothing. */
void Extra_Splash(struct Unit * by, int x, int y, int damage);

/* To unit what a plain hit of by's would do, struck from the tile fromX, fromY. */
void Extra_PlainHit(struct Unit * by, struct Unit * unit, int fromX, int fromY);

/* by strikes unit as well, with their own weapon and luck, and is not hit back. It costs no use. It is told as a
   strike, with helping set. */
void Extra_Strike(struct Unit * by, struct Unit * unit);

#endif
