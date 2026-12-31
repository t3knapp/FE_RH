#ifndef CREDITS_H
#define CREDITS_H

/* The Credits screen: who made what is in the game. credits.txt has the list, and tools/credits.py makes these lines */

#include "roar.h"

struct CreditLine
{
    const char * what; /* a section's name if it has no who. NULL where the makers of the line above go on */
    const char * who;  /* NULL too on an empty line */
};

extern const struct CreditLine gCreditLines[];
extern const int gCreditLineCount;

/* On a black screen. Keeps parent waiting until B, and leaves a black screen */
void Credits_Read(ProcPtr parent);

#endif
