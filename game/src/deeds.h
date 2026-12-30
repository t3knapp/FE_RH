#ifndef DEEDS_H
#define DEEDS_H

/* Epithets: what the crowd names someone for. Deeds are done in a bout, and the name comes at its end.
   docs/arena/TEAM.md has the twelve. */

#include "fight.h"

enum
{
    EPITHET_NONE,
    EPITHET_UNDYING,
    EPITHET_OX,
    EPITHET_GIANTSLAYER,
    EPITHET_PEERLESS,
    EPITHET_GHOST,
    EPITHET_WALL,
    EPITHET_REAPER,
    EPITHET_EXECUTIONER,
    EPITHET_SCAVENGER,
    EPITHET_KIND,
    EPITHET_CLOSER,
    EPITHET_BELOVED,
    EPITHETS,
};

#define EPITHETS_MOST 2 /* a fighter. A legend needs both */

/* Ours only. Always FALSE and 0 for a rival. One that was earned in the bout that is on counts once it is won. */
bool Epithet_Has(struct Unit * unit, int epithet);
int Epithet_Count(struct Unit * unit);
int Epithet_Of(struct Unit * unit, int which); /* 0 or 1. EPITHET_NONE for an empty place */

/* moment healed: someone of ours gave another health, in a fight. Whatever heals another tells it, once each. Staves
   do already, from deeds.c. Potions that someone drinks themselves don't. */
struct Heal
{
    struct Unit * by;
    struct Unit * unit;
    u8 before; /* their health until then */
};

/* moment captain_finished: struct Unit *, who brought the captain down that the player had finished. Or NULL. */

#endif
