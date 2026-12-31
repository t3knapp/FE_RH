#ifndef ARENA_LOOKS_H
#define ARENA_LOOKS_H

/* What the arenas look like: B122 to B125. The rules keep a plain map in gBmMapBaseTiles, "sand" or "water". Which picture
   of it a tile gets is decided here, as the game draws it, by where it lies and by the state of the arena.
   tools/scenes.py paints the pictures, and tools/arenas.py makes the tables. */

#include "fight.h"

#define LOOKS_ACROSS 15
#define CROWD_FRAMES 3 /* sitting, and one half of them in the air, and the other half */

struct ArenaLooks
{
    const u8 * columns;                 /* by tile / 4: which column of planes, from 1. 0: it is drawn as it is */
    const u16 * const * planes;         /* for each VIEW_, for each column: a tile for each spot. NULL and 0: as it is */
    const void * crowd[CROWD_FRAMES];   /* the pieces that move. They lie together, right behind the empty one */
    u16 crowdSize;                      /* bytes */
    u16 columnCount;
};

#define ARENAS_END 16 /* no arena has a higher id */

extern struct ArenaLooks gArenaLooks[ARENAS_END];

#endif
