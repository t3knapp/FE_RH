#ifndef CHANTS_H
#define CHANTS_H

/* Chants: what the team has bought to change what roar does. docs/arena/CHANTS.md */

#include "crowd.h"

enum
{
    CHANT_NONE,

    /* new moves */
    CHANT_SHIELDS_UP,
    CHANT_BOO,
    CHANT_SWITCH,
    CHANT_ARM_ME,

    /* cheaper or stronger */
    CHANT_STAGEHANDS,
    CHANT_SHOWSTOPPER,
    CHANT_LOYAL_CROWD,
    CHANT_HEADLINER,

    /* new ways to earn */
    CHANT_TRAP_GALLERY,
    CHANT_UNDERDOGS,
    CHANT_SCARS,
    CHANT_SEASON_TICKETS,

    CHANTS,
};

#define CHANT_SLOTS 3

bool Chant_Has(int chant);

/* What an encore costs for this one now. It is taken for granted that they get it. */
int Chants_EncoreCosts(struct Unit * unit);

int Chant_Tier(int chant); /* TIER_, gear.h */
int Chant_Count(void);     /* how many are owned */
/* Whether it does anything for the house that is on. For whatever offers one */
bool Chant_Fits(int chant);

int Chant_Owned(int slot); /* CHANT_NONE past the last */

/* Takes the first free slot, or that one, whose Chant is gone then */
void Chant_Learn(int chant, int slot);

/* chants_page.c. What it is called, and two lines about it on a page */
void SayChant(int chant);
void SayChantAbout(int chant);

void Chants_Read(ProcPtr proc); /* those that are owned */
void Chants_Shop(ProcPtr proc);
bool Chants_ForSale(void); /* the bigger shop has some left */

#endif
