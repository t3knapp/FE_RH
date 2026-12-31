#ifndef ROAR_H
#define ROAR_H

/* What every part of the hack shares. README.md tells how the parts fit together. */

#include "global.h"
#include "proc.h"
#include "bmunit.h"
#include "constants/items.h"

#include "generated.h"

/* Our own memory. The rest of the game's is taken, so every variable says where it lives.

   RUN_DATA      saved with a suspended fight and back when it resumes. Cleared when a new run starts
   SCRATCH_DATA  forgotten when the game is switched off, and never cleared for you

   Write "= { 0 }" behind each, or the compiler puts it somewhere else and the build stops. No other
   starting value will be there. What outlives a run goes in struct Record, below. */
#define RUN_DATA __attribute__((section(".run")))
#define SCRATCH_DATA __attribute__((section(".scratch")))

/* A fighter of ours as they were when their team won: what the hall keeps, and who the Old Champion is (bosses.h) */
struct Champion
{
    u8 person;
    u8 job;    /* JOB_ of what they look like */
    u8 first;  /* JOB_ of the class they began as, and of the powers they added, as in struct Mate */
    u8 second; /* a beast has no second class. Here is the TIER_ of its claws */
    u8 legend;
    u8 level;
    u8 stats[6]; /* health, power, skill, speed, defense, resistance */
    u8 items[4]; /* ITEM_ */
};

struct Hero
{
    struct Champion as; /* person is 0 for an empty place */
    u8 epithets[2];     /* EPITHET_ */
    u8 isBest;          /* of the last team that won, the noble aside */
    u8 isRetired;       /* beaten as the Old Champion: they never come back (B78) */
};

#define HALL_MOST 12

/* What outlives a run. Only ever add at the end: old saves are read into newer versions of this, with
   zeros for whatever they didn't know yet. save.c keeps two copies, each with room for 1,064 bytes.

   Add in whole words of 4 bytes, so that the size never changes by itself. */
struct Record
{
    u32 runs; /* how many were started */
    u32 options[2]; /* as the player left them. options.c */
    u32 optionsKept; /* 0 until they have changed any */

    /* unlocks.c */
    u32 open[4]; /* a bit for each row of gLocks */
    u32 told[4]; /* the same, once the player has read that it opened */
    u32 done;    /* a bit for each CHALLENGE_ */
    u16 points;  /* on the bar (B71) */
    u16 ended;   /* runs that ended after at least one finished fight, won or lost */
    u16 won;     /* runs that ended in freedom */
    u8 wonWith;  /* a bit for each HOUSE_ */
    u8 spared;   /* captains, over all runs */
    u16 run;     /* the last run that got points, by its number in runs, */
    u8 counted;  /* and how many of its wins did. RUN_IS_OVER once it has ended, so that nothing counts twice */
    u8 spare;

    struct Hero hall[HALL_MOST]; /* hall.c. The newest first, no gaps */

    /* gambler.c */
    u32 taught[2]; /* a bit for each lesson that the old gambler has given */
    u32 gambler;   /* GAMBLER_: whether he teaches */
};

extern struct Record gRecord;

void Record_Load(void);
void Record_Save(void);

/* Someone to put on the sand. */
struct Spawn
{
    u8 faction; /* FACTION_BLUE or FACTION_RED */
    u8 person;  /* PID_ */
    u8 job;     /* JOB_ */
    u8 level;
    u8 x, y;
    s8 stats[6]; /* health, power, skill, speed, defense, resistance */
    u8 items[4];
};

/* How a bout is won */
enum
{
    BOUT_MELEE,   /* nobody of theirs is left */
    BOUT_CAPTAIN, /* their captain is down */
};

/* One fight, as the tables have it. */
struct Fight
{
    u8 arena; /* ARENA_, which is also the chapter's number */
    u8 kind;  /* BOUT_ */
    u8 count;
    const struct Spawn * spawns;
};

extern CONST_DATA struct Fight gFights[];

/* Where teams stand at first in each arena, as arenas/ has it */
#define STARTS_BLUE 5
#define STARTS_RED 8
#define START_IN_FRONT 4 /* of red: the one who is in reach on turn 1 */

struct Starts
{
    u8 arena; /* ARENA_ */
    u8 blueCount, redCount;
    u8 blue[STARTS_BLUE][2];
    u8 red[STARTS_RED][2];
};

extern CONST_DATA struct Starts gStarts[];

/* The bout that is on. */
struct Bout
{
    u8 fight;     /* FIGHT_, or FIGHT_OF_RUN */
    u8 hadRivals; /* an arena with nobody in it can't be won */
    u8 kind;      /* BOUT_ */
};

extern struct Bout gBout;

/* Start from the title: which fight. Tests write here before they press Start. It is FIGHT_ plus one,
   and 0 is the usual start, a new run. run.h has the same for a run. */
extern u8 gWantedFight;

struct Unit * Bout_Spawn(const struct Spawn * spawn);
bool Bout_RivalAt(int place, struct Spawn * spawn);
bool Bout_Rival(int place, struct Spawn * spawn); /* by the place in the list of who waits, instead */

/* The game asks these after everything anybody does. Nothing in info is read. */
struct EventInfo;
s8 Bout_IsWon(struct EventInfo * info);
s8 Bout_IsLost(struct EventInfo * info);

/* A finished bout is over: Start should begin a new one, not offer the last move again. */
void Bout_Forget(void);

/* The game's own functions that its headers leave out */
void StartSaveMenu(ProcPtr proc);
void InitRN(int seed);

#endif
