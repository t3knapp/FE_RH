#ifndef CROWD_LOOK_H
#define CROWD_LOOK_H

/* What the crowd shows, drawn by us: pictures/crowd.txt. The rules are B101 to B104. */

#include "crowd.h"

/* Sets of colors for figures that nothing else uses there */
#define COLORS_ON_MAP 11   /* a fourth army's, and no fight here has one */
#define COLORS_IN_BATTLE 3 /* a speaker's in a battle, and nobody speaks there */

/* Tiles for figures that nothing else uses, on the map, in menus or in battle: 18 in a row, in two rows */
#define TILE_METER 0x148
#define TILE_EARNED 0x14E       /* never at the same time as a large thumb */
#define TILE_THUMB_TOP 0x14E
#define TILE_THUMB_BOTTOM 0x152
#define TILE_KNEELING 0x156

/* The meter as a picture: with so much roar, of which so much was just earned. Then upload it and put it, each frame */
void Meter_Draw(int roar, int earned, bool narrow);
void Meter_Upload(void);
void Meter_Put(int x, int y, int colors, int layer, bool narrow);

/* A large thumb, 32 by 32, this frame */
void Thumb_Put(const u32 * picture, int x, int y);

/* Two rows of tiles of a picture, to be there for this frame */
void Picture_Upload(const u32 * picture, int tile, int wide);

/* The crowd's own, with its words: where they cover the fewest fighters, for as long as the words are there. The box
   is the one that NewPopup_Simple gave back. */
void Thumb_WithWords(ProcPtr words, bool lives);

#endif
