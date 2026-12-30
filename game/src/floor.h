#ifndef FLOOR_H
#define FLOOR_H

/* The floor and what is hidden in it. floor.c has the pillars and draws every tile that changes, traps.c the
   traps. */

#include "fight.h"

enum
{
    TRAP_KIND_NONE,
    TRAP_KIND_SNARE,
    TRAP_KIND_SPIKES,
};

/* TRUE for sand and rubble: whatever can be stood on and has a drawing with a trap in it. */
s8 Floor_IsOpen(int x, int y);

/* Something that stood there is in pieces: rubble from now on. */
void Floor_Breaks(int x, int y);

/* Redraw one tile, once what is on it changed. RenderBmMap shows it. */
void Floor_Draw(int x, int y);

/* Takes the health off and lets them fall if none is left. TRUE if they did. Whoever they carried jumps off, and
   proc waits for that. */
s8 Floor_Hurts(ProcPtr proc, struct Unit * unit, struct Unit * by, int damage, int how);

/* Start showing someone get hurt. Wait a frame, then Floor_HurtShown. */
void Floor_ShowHurt(struct Unit * unit, int damage);
void Floor_HurtShown(void);

/* A unit from the number we wrote down, or NULL if they are gone. */
struct Unit * Floor_Whose(int index);

int Trap_At(int x, int y); /* TRAP_KIND_ */
void Trap_Remove(int x, int y);

#endif
