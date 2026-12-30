#ifndef CHANTS_OWN_H
#define CHANTS_OWN_H

/* Between the files of the Chants. chants.h is for everyone. */

#include "chants.h"

/* What happened this turn already */
enum
{
    USED_SHIELDS_UP = 1,
    USED_BOO = 2,
    USED_SWITCH = 4,
    USED_TRAP = 8,
    USED_DOWN = 16,
};

#define CHANTS_FOR_SALE 2

/* Tests write the first. */
struct Chants
{
    u8 owned[CHANT_SLOTS]; /* CHANT_, no gaps */
    u8 offers[CHANTS_FOR_SALE]; /* CHANT_ in the bigger shop, CHANT_NONE once sold */
    u8 offersFor;               /* the bout that these are before */

    /* the rest is for one bout */
    u8 usedNow : 5; /* USED_ */
    u8 armed : 1;   /* Arm Me is done for this fight */
    u8 payBack : 2; /* roar that comes back if encored doesn't attack */
    u8 encored;     /* the unit, or 0 */
    u8 booed;       /* the unit, or 0. Until our next turn */
    u8 scars;       /* who was paid for theirs, a bit a place */
};

extern struct Chants gChants;

/* MSG_ */
int Chant_Name(int chant);

#endif
