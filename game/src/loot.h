#ifndef LOOT_H
#define LOOT_H

/* What lies on the sand, what the crowd throws, and captains who kneel. The rules are in docs/arena/CROWD.md.

   loot.c has what lies there and who takes it, loot_throw.c what is in the air, loot_captain.c the thumb. */

#include "fight.h"

#define MOST_SAND 14
#define MOST_THROWN 2 /* in the air at once: the gift, and the Collector's */

enum
{
    FROM_FALLEN,
    FROM_GIFT,
    FROM_COLLECTORS_CROWD, /* the crowd wants all but one of them back */
    FROM_SWAP,             /* one of ours put it down for something else */
};

#define TEAMS_OWN 0xFF /* a finished captain's. It comes along after a win, whoever picks it up or doesn't */

/* One thing on the sand. */
struct OnSand
{
    u16 item; /* with the uses it has left. 0: nothing here */
    u8 x, y;
    u8 from;
    u8 owner; /* our unit who dropped it, TEAMS_OWN, or 0 */
};

/* One thing that lands soon. */
struct Thrown
{
    u16 item; /* 0: nothing */
    u8 x, y;
    u8 from;
    u8 lands; /* on this turn, as ours begins */
    u8 told;  /* the player has read about it */
};

extern struct OnSand gSand[MOST_SAND];
extern struct Thrown gThrown[MOST_THROWN];

struct OnSand * Sand_At(int x, int y); /* NULL if there is nothing */

struct OnSand * Sand_InReach(void);     /* what the active one could take from where they stand, or NULL */

/* On that tile, or the nearest free one beside it. FALSE if there is no room at all. */
s8 Sand_Drop(int x, int y, int item, int from, int owner);

/* The same, but never on that tile itself. */
s8 Sand_DropBeside(int x, int y, int item, int from, int owner);

/* Part of the floor is gone: what lay there now lies on the nearest free tile. */
void Sand_LeavesHoles(void);

/* A weapon or whatever else in the first free hand. FALSE if both are full. */
s8 Sand_Give(struct Unit * unit, struct OnSand * thing);

/* "Got" and what it is, in a box. */
void Sand_SaysGot(ProcPtr proc, int item);

/* The same for someone else. */
void Sand_SaysTaken(ProcPtr proc, struct Unit * unit, int item);

/* moment sand_end: someone's move ended on something. It is told before anyone takes it. Whoever deals with it
   some other way sets handled, and has taken it off the sand. */
struct SandEnd
{
    ProcPtr proc; /* start whatever the screen should show on this */
    struct Unit * unit;
    struct OnSand * thing;
    u8 handled;
};

/* moment taken: someone found this on the sand, in a bout. Not told of what one of ours had put down or left there as
   they fell with something of the crowd's. */
struct Taken
{
    struct Unit * unit;
    int item;
};

/* TRUE if the crowd can throw something more. */
s8 Throw_HasRoom(void);

/* Shows what is on its way, if the player hasn't read about it yet. */
void Throw_Tells(ProcPtr proc);

/* TRUE if something can land there: open, and nobody and nothing on it or about to be. */
s8 Throw_CanLand(int x, int y);

/* TRUE if something is about to land there. */
s8 Throw_LandsAt(int x, int y);

/* Four corners around a tile where something lands next, so that it looks like nothing that lies there. marks.c */
void Mark_Put(int x, int y);

/* The same four corners around a whole piece of the arena, the last tiles included */
void Frame_Put(int left, int top, int right, int bottom);

/* The crowd throws something. It blinks where it lands until our next turn begins. */
void Throw_At(int x, int y, int item, int from);

/* Captains are the people with captain = true in tables/. */
s8 Captain_Is(struct Unit * unit);

/* Captains whom the player spared, this run. */
#define MOST_SPARED 8

struct Spared
{
    u8 person;
    u8 job;
};

extern struct Spared gSpared[MOST_SPARED];
extern u8 gSparedCount;

/* A spared captain is back as a rival: the first of ours whom they bring down lives, whatever the roar. Call it once
   the bout has begun. */
void Captain_Owes(struct Unit * unit);

#endif
