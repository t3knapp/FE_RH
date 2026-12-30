#ifndef CONSUMABLES_H
#define CONSUMABLES_H

/* The twelve items that are used up, beside the Vulnerary. consumables.c has what they do in a fight, smoke.c the smoke,
   and kits.c how rewards and the shop roll them and charms. docs/arena/CONSUMABLES.md */

#include "charms.h"

/* TIER_ of a consumable or a charm. TIER_NONE for anything else */
int Kit_TierOf(int item);

/* A consumable of this tier, or else the nearest that none of the count in taken is. Use Rest_Dice first. */
int Kit_Roll(int tier, const u16 * taken, int count);

/* A charm that somebody can use, and none of those in taken. 0 if there is none left. */
int Kit_RollCharm(const u16 * taken, int count);

/* The reward: three offers of what the road or the player named, of which one is kept. PRIZE_CONSUMABLES or
   PRIZE_CHARM. fight is what the rolls go by. */
void Kit_Open(int prize, int fight, ProcPtr parent);

/* smoke.c */
void Smoke_At(int x, int y);
void Smoke_Show(void); /* once a frame, for rules_show.c */

/* charms.c: what is remembered of each of ours during a bout */
enum
{
    MIRROR_BROKE = 1, /* the first hit has come */
    HAND_SPENT = 2,

    /* and these until the turn is over */
    HAS_ROSE = 4,     /* they go again, with the Rose */
    HAS_HOPPED = 8,
    HAS_SWAPPED = 16, /* by the Tether */
    HAND_BUSY = 32,   /* it did its work: no second staff, trick or item */
};

u8 * Charm_NotesOf(struct Unit * unit);

#endif
