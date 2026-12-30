#ifndef CAPTAINS_H
#define CAPTAINS_H

/* Who the captains on the road are. Each stop's has a name of their own, and one epithet that goes with it. One whom
   the player spared can come back: as a recruit, or in a later circuit as a captain who owes one. */

#include "run.h"
#include "loot.h"

/* Marks on Spared.job, for whoever is on the team or was finished: they never come back */
#define SPARED_GONE 0x80
#define SPARED_JOB(spared) ((spared)->job & ~SPARED_GONE)

/* Fills in who they are. The stop must be known. Returns the spared captain who is back here, or NULL. */
struct Spared * Captain_Announce(struct Muster * muster);

int Captain_Epithet(int name); /* EPITHET_. Always the same for the same name in a run */

/* Whether a type's captain can be someone who comes back */
bool Captain_CanLead(int type);

/* For recruits. person is a PID_ */
struct Spared * Spared_Of(int person); /* NULL if they aren't one or are gone */
int Spared_StartJob(struct Spared * spared); /* the class they join as. Everyone starts as one of the first ten */

/* The weapon someone of this class carries: ITYPE_, or -1 for none */
int Job_WeaponType(int job);

#endif
