#ifndef QUARTERS_H
#define QUARTERS_H

/* Where the team lives, chosen at the start of a run once one was won. docs/arena/PROGRESSION.md. And who of a team of
   five sits out. */

#include "run.h"

enum
{
    QUARTERS_NONE,
    QUARTERS_BUNK,       /* a fifth can join */
    QUARTERS_GRINDSTONE, /* the first mend at each shop is free */
    QUARTERS_COT,        /* the wounded start at full health */
    QUARTERS_POSTS,      /* one free lesson a run */
    QUARTERS_FRIEND,     /* once a run, a way that the road doesn't have */
    QUARTERS_KINDS,
};

struct Quarters
{
    u8 kind;
    u8 used;     /* what is had once a run is gone */
    u8 mendedAt; /* the bout behind which something was mended last */
    u8 benched;  /* one bit for each place on the team: who sits out the next bout */
};

extern struct Quarters gQuarters;

void Quarters_Open(ProcPtr proc);
bool Quarters_Are(int kind);
bool Quarters_Have(int kind); /* and what is had once a run isn't used yet */

int Team_Room(void); /* how many can be on the team */

bool Bench_Stands(int place); /* whether this one of the team fights in the next bout */

/* Asks who sits out, until no more than this many are left. Nothing if there are no more. */
void Bench_Ask(int fighting, ProcPtr parent);

#endif
