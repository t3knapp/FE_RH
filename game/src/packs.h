#ifndef PACKS_H
#define PACKS_H

/* The gear packs that a won bout can pay: three are laid out, and one is kept. docs/arena/PACKS.md */

#include "roar.h"

enum
{
    PACK_NONE,
    PACK_FINE_STEEL,
    PACK_BLOOD_SHOW,
    PACK_ARMOR_BUSTER,
    PACK_LONG_ARM,
    PACK_FIELD_MEDIC,
    PACK_SHOW_OFFS,
    PACK_NO_ESCAPE, /* from here on they are to be unlocked */
    PACK_TROUBLEMAKERS,
    PACK_TURNCOATS,
    PACK_STAND_FAST,
    PACK_JUNK_HEAP,
    PACK_DEATH_WISH,
    PACK_GRAVE_GOODS,
    PACK_THEMES,
    PACK_RELIC = PACK_THEMES, /* one relic, alone. Only elites have it */
    PACK_MIXED,               /* when no theme has two things that this team can use */
    PACK_KINDS,
};

/* Whether this pack can turn up. unlocks.c knows. */
bool Pack_IsOpen(int pack);
u32 Pack_AllOpen(void); /* a bit for each, to ask only once for a whole roll */
void Pack_SayName(int pack); /* on a page */

/* Fills gRest.packs and gRest.offers, by the odds after this fight, 1 to 8. */
void Packs_Roll(int fight, int isElite);

/* Lays out what is in gRest. The first time, it is rolled. */
void Packs_Open(int fight, int isElite, ProcPtr parent);

#endif
