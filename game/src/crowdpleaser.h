#ifndef CROWDPLEASER_H
#define CROWDPLEASER_H

/* The Crowdpleaser: nobody on the team has health of their own, and the roar is everyone's. docs/arena/CROWDPLEASER.md

   In a bout of this house each of ours has the roar for their health, out of 10, and crowdpleaser.c keeps it so. What
   they really have is put away until the bout is over. So whatever reads somebody's health reads the bar, and only what
   takes health, gives it or asks how much someone really has must ask here. For the other houses every answer is no. */

#include "fight.h"

#define BAR_FULL 10
#define BAR_PRICE 2   /* of everything the crowd sells. The last ones can't be spent */
#define BAR_WORTH 4   /* about how much health a point is, for rivals who weigh what a hit does */
#define BAR_PATCHED 4 /* what a rest gives back */

/* Blow.endures, for what would empty the bar. As in fight.h, but it says who is to thank */
#define ENDURES_OWED 3
#define ENDURES_SAVED 4

bool Bar_IsHouse(void); /* also between bouts */
bool Bar_IsOn(void);    /* a bout of this house */
bool Bar_Covers(struct Unit * unit); /* one of ours in it. A unit in battle can be asked too */
bool Bar_IsEmpty(void); /* the run is over */

/* The crowd throws a gift at so much roar. This house begins with that, so it has to come back up to it first. */
bool Bar_GiftIsDue(void);

/* What somebody really has, for rules that go by it: health for what is left of the bar, and what is missing. */
int Bar_HealthOf(struct Unit * unit);

/* The hardest hit that costs nothing on someone who really has that much health */
int Bar_ShrugsOff(int health);
int Bar_Missing(struct Unit * unit);

/* What so much damage to somebody costs the bar. Takes uses up what guards them, Shows only looks. */
int Bar_Shows(struct Unit * unit, int damage, bool crit);
int Bar_Takes(struct Unit * unit, int damage, bool crit);

/* The same for harm that is no blow. HARM_PRICE is points already, and never takes the last. */
int Bar_ShowsHarm(struct Unit * unit, int damage, int how);
int Bar_TakesHarm(struct Unit * unit, int damage, int how);

/* They are over an edge. That costs what a hit does, and they are out of this bout, but nobody dies in this house. */
#define ALL_OF_IT 99
void Bar_FallsOut(struct Unit * unit);

/* unit's health has just changed, and the bar and everyone else go with it. */
void Bar_Follows(struct Unit * unit);

/* A new turn costs so much. */
void Bar_Drains(int points);

/* TRUE if the turn that begins has something to show for it: the bar is empty, or was saved. Only once */
bool Bar_TurnMatters(void);

/* Healing doesn't fill the bar. It guards: the next hit on them that would cost something doesn't. */
void Bar_Guard(struct Unit * unit);
bool Bar_IsGuarded(struct Unit * unit);
u8 Bar_Guards(void); /* all of them, to put back after a practice battle */
void Bar_SetGuards(u8 guards);

/* Whether healing would do anything for them. In every house */
bool Can_BeMended(struct Unit * unit);

/* Between bouts */
int Bar_Left(void);
void Bar_PatchUp(void);

/* Some words are different here. Any MSG_ in, and what to say out */
int Bar_Words(int message);

/* Before the closing words of a lost bout: what happened */
void Bar_SaysLost(ProcPtr proc);

#endif
