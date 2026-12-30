#ifndef TEAMS_H
#define TEAMS_H

/* What a team's type, trait and captain do once the bout is on. Who is in a team is up to road.c, who leads it to
   captains.c. */

#include "fight.h"

/* PID_ of who this captain really is, in a run. Anyone else's own */
int Team_RealPerson(int person);

/* The player had a captain finished. person as Team_RealPerson has it */
void Team_CaptainFinished(int person);

/* What else to say in place of a message about the captain, for Words_GetInBuffer */
int Team_Words(int message);

bool Teams_AreShowmen(void); /* the crowd likes them: 1 roar less to begin with */

#endif
