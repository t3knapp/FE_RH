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

#endif
