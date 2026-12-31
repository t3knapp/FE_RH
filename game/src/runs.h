#ifndef RUNS_H
#define RUNS_H

/* The list of all runs: every one that ended and counted for the bar. It is the other side of the hall's page.

   The save keeps each on its own (save.c), and nothing of it stays in memory. A run's number is how many had ended
   with it, gRecord.ended. */

#include "roar.h"

enum
{
    ENDED_NONE,
    ENDED_FREE,
    ENDED_LOST,
    ENDED_GIVEN_UP,
};

#define RUNS_MOST 220
#define MATES_KEPT 4 /* everyone but the noble */
#define GONE_KEPT 4

/* How a run ended. 32 bytes, and old saves hold them, so nothing in here ever moves */
struct EndedRun
{
    u16 number;
    u8 house; /* HOUSE_ */
    u8 won;   /* bouts */
    u8 how;   /* ENDED_ */
    u8 type;  /* TEAM_ of the last bout */
    u8 boss;  /* BOSS_ */
    u8 spared;

    /* the noble */
    u8 level;
    u8 item; /* ITEM_ of what they fought with, or 0 */
    u8 looks; /* Noble_Looks */
    u8 job;

    u8 mates[MATES_KEPT]; /* PID_, 0 for nobody */
    u8 levels[MATES_KEPT];

    u8 fell; /* a bit for each of the mates */
    u8 dead; /* how many had died before the last bout, */
    u8 gone[GONE_KEPT]; /* and the first of them, by their PID_ */
    u8 spare[2];
    u32 sum;
};

/* The run that is on has just ended, and gRecord.ended counts it. The team is as it was then. Before the record is
   saved: if the game is switched off between the two, the run ends once more and is written over this one. */
void Runs_Keep(int how);

/* save.c */
void Save_KeepRun(struct EndedRun * run);
bool Save_ReadRun(struct EndedRun * run, int number); /* FALSE if it isn't there, or is damaged */

/* Only at the title: brings back what is ours of the suspended fight, and nothing of the game's. */
bool Save_LookAtRun(void);

/* The tops of both sides: which of them is up */
void Runs_SayTabs(bool isList);

extern CONST_DATA struct Page gPageHall; /* hall_page.c */
extern CONST_DATA struct Page gPageRuns;

#endif
