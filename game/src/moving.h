#ifndef MOVING_H
#define MOVING_H

/* The four arenas that change by themselves, once a turn, after the rivals. docs/arena/BAD_FOOTING.md has the rules.
   moving.c says what changes, floor.c shows it and hurts whoever is there. */

#include "fight.h"

enum
{
    MOVES_NOT, /* only pillars that someone pushed */
    MOVES_FIRE,
    MOVES_WATER,
    MOVES_LION,
    MOVES_EDGE,
};

/* What kind the arena that is on is. The one place that says so: a stage that borrows a floor is one more line. */
int Moving_Kind(void);

/* Whether it does anything by itself at all. Memory Lane does, even while it is still MOVES_NOT. */
s8 Moving_IsAlive(void);

/* The floor acts: what was striped is as it was announced. Draw the arena afterwards. */
void Moving_Acts(void);

/* And over: stripe what changes a turn from now. Draw the arena afterwards. */
void Moving_Next(void);

/* What it takes from someone on a striped tile. */
int Moving_Damage(struct Unit * unit);

/* While the floor acts: whether the striped lanes are drawn in flames. */
s8 Moving_IsAflame(void);

/* MSG_ of what the box in the corner calls a tile, or 0 if the game's own word will do. */
int Moving_GroundName(int x, int y);

/* MSG_ of one line about what the arena does, or 0 */
int Moving_Rule(void);

/* Whether Memory Lane is another arena from the next turn on, and which part of it changes */
bool Memory_Next(int * left, int * top, int * right, int * bottom);

/* How bad it is to stand there when the floor acts next */
enum
{
    DANGER_NONE,
    DANGER_HURTS,
    DANGER_GONE, /* never stand here if there is any way out */
};

int Floor_Danger(int x, int y);

s8 Floor_IsGone(int x, int y); /* it has fallen away */

/* In the water, now or when the floor has acted. Someone who flies stays dry. */
s8 Floor_IsSoaked(struct Unit * unit);
s8 Floor_WillSoak(int x, int y);

#endif
