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

/* The kinds of ground that floor.c draws. All but pillars can be stood on and have a drawing with a trap in it. */
enum
{
    GROUND_SAND,
    GROUND_RUBBLE,
    GROUND_PILLAR,
    GROUND_LANE_1, /* these four are moving.c's */
    GROUND_LANE_2,
    GROUND_LOW,
    GROUND_WATER,
    GROUND_STATUE, /* and these the bosses' stages', bosses.h. A statue is a pillar with a price */
    GROUND_GATE,
    GROUND_MIRROR_1,
    GROUND_MIRROR_2,
    GROUND_OTHER, /* the floor never draws it again */
};

int Floor_GroundAt(int x, int y);
s8 Floor_IsOpen(int x, int y);

/* Another tile from now on, one without stripes or a trap. Floor_Draw adds those. */
void Floor_Becomes(int x, int y, int tile);

/* Something that stood there is in pieces: rubble from now on. */
void Floor_Breaks(int x, int y);

/* No rubble anywhere any more. Draw the arena afterwards. */
void Floor_Sweep(void);

/* The nearest tile to this one that is open and free. FALSE if there is none. */
s8 Floor_FreeNear(int * x, int * y);

/* Redraw one tile, once what is on it changed. RenderBmMap shows it. */
void Floor_Draw(int x, int y);
void Floor_DrawAll(void);

/* Takes the health off and lets them fall if none is left. TRUE if they did. Whoever they carried jumps off, and
   proc waits for that. */
s8 Floor_Hurts(ProcPtr proc, struct Unit * unit, struct Unit * by, int damage, int how);

/* Start showing someone get hurt. how is HARM_. Wait a frame, then Floor_HurtShown. */
void Floor_ShowHurt(struct Unit * unit, int damage, int how);
void Floor_HurtShown(void);

/* What the floor will do to someone who is there when it acts next, as things are now. The lion bites only the weakest. */
int Floor_HarmAt(struct Unit * unit, int x, int y);

/* Whether what was marked is still coming down. Something else may wait for it */
bool Floor_IsFalling(void);

/* A unit from the number we wrote down, or NULL if they are gone. */
struct Unit * Floor_Whose(int index);

int Trap_At(int x, int y); /* TRAP_KIND_ */

/* Hides one for whoever set it. FALSE if the team has MOST_TRAPS out, or it can't be hidden there. */
s8 Trap_CanHide(int x, int y);
s8 Trap_Hide(int x, int y, int kind, struct Unit * by);

/* An element on a hidden trap: whoever springs it gets the element's trouble, and so do the rivals beside them. */
void Trap_Enchant(int x, int y, int element, struct Unit * by);
int Trap_ElementAt(int x, int y); /* ELEMENT_, in trouble.h */
s8 Trap_Enchanted(int number, int * x, int * y); /* where it is, if the trap of this number is enchanted */
void Trap_Remove(int x, int y);

/* The rival who has just acted is to act again, before anyone else does. Call it while listening to acted. They have
   used up so many steps, or none at all if steps is GOES_ANEW. */
#define GOES_ANEW (-1)
void Rival_GoesAgain(int steps);
bool Rival_IsToGoOn(void); /* somebody has said so already, of the rival who has just acted */
void Rival_Spends(int steps); /* the rival who acts now has used up so many, and goes on by themselves */
int Rival_StepsLeft(struct Unit * unit);

#endif
