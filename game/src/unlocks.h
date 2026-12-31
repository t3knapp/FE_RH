#ifndef UNLOCKS_H
#define UNLOCKS_H

/* What earlier runs opened, for good. docs/arena/PROGRESSION.md has the rules.

   unlocks.c has the table of everything that is locked at first, the bar and its points. trials.c watches the fights for
   challenges, and unlocks_page.c has the pages. What is kept stands in struct Record, roar.h.

   Something is open unless the table says otherwise. So a new thing needs nothing here, and a new lock is one more row. */

#include "roar.h"

/* What a row of the table locks, and what the number beside it is */
enum
{
    LOCK_HOUSE,   /* HOUSE_ */
    LOCK_CLASS,   /* JOB_, for those that people start as */
    LOCK_PAST,    /* PAST_ */
    LOCK_PACK,    /* PACK_ */
    LOCK_ITEM,    /* ITEM_: consumables, charms and relics */
    LOCK_CHANT,   /* CHANT_ */
    LOCK_BEAST,   /* BEAST_, for recruits */
    LOCK_PERSON,  /* PID_ */
    LOCK_LEGENDS, /* 0 */
    LOCK_QUARTERS, /* 0 */
    LOCK_KINDS,
};

/* In gRecord.done, a bit each. Only ever add at the end */
enum
{
    CHALLENGE_THREE_PASTS,
    CHALLENGE_TWO_AT_ONCE,
    CHALLENGE_FULL_ROAR,
    CHALLENGE_SAVED_THREE,
    CHALLENGE_AROUND_NOBLE,
    CHALLENGE_FOUR_FOODS,
    CHALLENGE_NOBODY_FELL,
    CHALLENGE_OFF_THE_SAND,
    CHALLENGE_NO_ROAR_SPENT,
    CHALLENGE_ALL_SPARED,
    CHALLENGE_FREEDOM,
    CHALLENGE_FIVE_SPARED,
    CHALLENGE_LAST_STANDING,
    CHALLENGE_THREE_DEMANDS,
    CHALLENGE_BEAT_WINGED,
    CHALLENGE_BEAT_HORNED,
    CHALLENGE_FIGHT_SIX,
    CHALLENGES,
};

#define BAR_STEPS 11

/* What opens something: a step of the bar, 1 to BAR_STEPS, or a challenge */
#define BY_CHALLENGE(challenge) (BAR_STEPS + 1 + (challenge))
#define OPENERS (BAR_STEPS + CHALLENGES) /* they go from 1 to this */

struct Lock
{
    u8 kind; /* LOCK_ */
    u8 what;
    u8 opener;
};

extern CONST_DATA struct Lock gLocks[];
extern const u8 gLockCount;

/* ---------------------------------------------------------------- what is open */

bool Unlock_IsOpen(int kind, int what);
bool Unlock_HasItem(int item); /* the item is open, and so is the pack that it comes in */
bool Unlock_LetsJoin(int person, int job); /* a fighter who starts as this: PID_ and JOB_ */
bool Unlock_HasRow(int row);   /* of gLocks */
bool Unlock_IsReached(int opener);
int Unlock_RowOf(int kind, int what); /* -1 if it was never locked */

/* The very first run, which keeps things simple: until one has ended with at least one finished fight. */
bool Unlock_IsFirstRun(void);

/* ---------------------------------------------------------------- opening */

/* Opens whatever the points and challenges in gRecord are worth. Call it when they have changed or were read. */
void Unlock_CatchUp(void);

void Challenge_IsDone(int challenge); /* saves at once. It may be told as often as it happens */

/* Points for the bar. Each win and each end counts once, even if the game was switched off and it happens again.
   run: its number, as gRecord.runs had it when it began. Both answer whether it was new. Save after them. */
bool Bar_CountWin(int run, int won);
bool Bar_CountEnd(int run, bool isFree);

int Bar_Step(void);         /* how many steps are open */
int Bar_PointsFor(int step); /* 1 to BAR_STEPS */

/* ---------------------------------------------------------------- trials.c */

/* How far along a challenge is, and how far that has to go. Of those that are done or not, 0 of 1 */
int Challenge_Progress(int challenge, int * of);

/* Start was pressed with Select held: the run that was suspended ends here. */
void Trials_SeePaid(void); /* roar was spent */
void Trials_GiveUp(void);
int Trials_Downs(int person); /* how many rivals this one of the team, not the noble, brought down in this run */

/* ---------------------------------------------------------------- unlocks_page.c */

void Unlock_SayOpener(int opener); /* on one line of a page: what the bar needs for it, and how much there is */
void Unlocks_Read(ProcPtr proc);   /* the list of everything */
bool Unlocks_HasNews(void);
void Unlocks_TellNews(ProcPtr proc); /* what opened since the player was told last. No page if there is nothing */
void Unlocks_TellEnd(ProcPtr proc);  /* the same once a run is over, with the bar */

#endif
