#ifndef PASTS_H
#define PASTS_H

/* Who everyone was before the chains, and what those who share a past do for each other. docs/arena/PAST_LIVES.md */

#include "fight.h"

enum
{
    PAST_NONE,
    PAST_SOLDIER,
    PAST_SAILOR,
    PAST_DUELIST,
    PAST_THIEF,
    PAST_BRAWLER,
    PAST_PRIEST,
    PAST_PERFORMER,
    PAST_SCHOLAR,
    PASTS,
};

/* What someone was. which is 0 or 1. The noble has one, picked at the start of a run, and everyone else two, in the
   table in pasts.c. PAST_NONE for nothing. */
int Past_Of(int person, int which);

void Past_OfNoble(int past);

/* moment past_counts: something may make this one count for more than one person in both of their pasts. */
struct PastCounts
{
    struct Unit * unit;
    int people; /* 1, until someone who listens says more */
};

/* How many of the team have it now, between bouts. */
int Past_Count(int past);

/* In the bout that is on. As it was counted when the bout began: nobody's fall changes it. */
bool Past_IsShared(struct Unit * unit, int past); /* the small bonus: they have it, and somebody else too */
bool Past_IsBig(int past);                        /* three have it, and the whole team has the big one */

/* The exp that a Scholar's team has on top after the bout that was just won. 0 mostly. */
int Past_ExtraExp(struct Unit * unit);

/* TRUE if they can fight with any weapon in their hands, because it came off the sand. */
bool Past_UsesAnyWeapon(struct Unit * unit);

/* TRUE for the last weapon that they took off the sand in this bout. */
bool Past_FoundIt(struct Unit * unit, int item);

/* builds_page.c. Both pasts on a line of a page, green if the team has them too */
void SayPasts(int person);
void SayPast(int person, int which); /* only the first or the second */

void Past_SayName(int past);

/* How far someone reaches for a weapon on the sand: 0, or 2 with three Thieves. */
int Past_Reach(struct Unit * unit);

#endif
