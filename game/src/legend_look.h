#ifndef LEGEND_LOOK_H
#define LEGEND_LOOK_H

/* The one legend of a run is gold: B143 to B146. Only colors change, never a drawing. */

#include "roar.h"

/* The set of colors for figures that the legend has on the map and on pages. In a battle it is the right fighter's, and
   the map puts its own back after one. */
#define COLORS_OF_LEGEND 9

/* One color that turns into another */
struct Swap
{
    u16 from, to;
};

#define LOOK_COLORS 8 /* the most that turn gold in one look */

/* What turns gold in battle on someone who looks like a class. The community's figures and the original's have their
   own rows, for men and women too: a row counts if all of its colors are there. Ends with job 0 */
struct GoldLook
{
    u8 job;
    struct Swap swaps[LOOK_COLORS + 1]; /* a 0 behind the last */
};

extern struct GoldLook gGoldLooks[];

bool Is_Legend(struct Unit * unit); /* one of the player's people, a beast too */

#endif
