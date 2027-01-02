#ifndef COLLECTOR_H
#define COLLECTOR_H

/* The Collector, and the glass cases of their Trophy Hall. The rules are in docs/arena/BOSSES.md and
   BOSS_STAGES.md. */

#include "loot.h"

#define MOST_CASES 5

/* One glass case of the arena. */
struct Case
{
    u16 item; /* on show, or 0 */
    u8 x, y;
    u8 from;  /* FROM_, as it lay on the sand */
    u8 order; /* the highest came last */
    u8 smashed;
};

/* A weapon of the crowd's that one of ours picked up. */
struct Borrowed
{
    u8 item; /* ITEM_, or 0 */
    u8 by;
};

struct Collector
{
    u8 unit;  /* 0: this bout has no Collector */
    u8 grip;  /* the damage that each weapon on show adds */
    u8 order; /* counts what they took */
    u8 rainTold;
    u8 cases; /* how many the arena has */
    struct Case show[MOST_CASES];
    struct Borrowed borrowed[8];
    u16 own[16]; /* how many of each of the crowd's kinds ours hold that are theirs */
};

extern struct Collector gCollector;

/* Who they are on the sand, or NULL once they are down. */
struct Unit * Collector_Here(void);

enum
{
    CASE_NONE,
    CASE_EMPTY,
    CASE_FULL,
};

int Collector_CaseAt(int x, int y);

/* ITEM_ of what a case shows, or 0 */
int Collector_ShownAt(int x, int y);

/* How many weapons are on show, and how much more every blow of theirs does for it */
int Collector_Shows(void);
int Collector_Adds(void);

/* The line about a weapon they put on show, with what it does. */
void Collector_SaysTaken(ProcPtr proc, struct Unit * unit, int item);

/* One of ours took something that the crowd threw for the Collector. */
void Collector_SeesTaken(struct Unit * unit, int item);

/* They get this many more of their own, or fewer. What a beast ate or what broke isn't told. */
void Collector_SeesOwn(struct Unit * unit, int item, int more);

/* Before anyone gets a weapon: a borrowed one that is used up is forgotten, or the new one would pass for it. */
void Collector_ForgetsUsedUp(void);

/* They fall and drop this. TRUE if it was one of those, which it is again. */
s8 Collector_TakesBack(struct Unit * unit, int item);

/* The same for what is in this slot, as they put it down, also if someone else had picked it up first */
s8 Collector_IsPutDown(struct Unit * unit, int slot);

/* TRUE once a bout: the player should read what is going on. */
s8 Collector_IsFirstThrow(void);

#endif
