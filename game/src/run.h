#ifndef RUN_H
#define RUN_H

/* A run: nine bouts in three circuits, and the days between them. docs/arena/RUN.md, PATH.md and BREAK.md have
   the rules. run.c keeps the run and its dice, team.c the team, day.c the order of the screens, road.c the map
   of a circuit and who waits there.

   Everything here is saved whenever a screen is done, and with every suspended fight. So what a player has taken
   is theirs, and switching off never gives it twice. */

#include "roar.h"

#define BOUTS 9
#define BOUTS_A_CIRCUIT 3
#define TEAM_MOST 5   /* with the extra bunk. Without it FIGHT_MOST */
#define FIGHT_MOST 4  /* as many of ours stand on the sand */
#define RACK_SIZE 4

/* ---------------------------------------------------------------- the run */

/* Which screen is on, or is next. In this order after a win: LEVEL, DEAL, REWARD, REST, SHOP, ROAD, NAME, PATRON, READY. */
enum
{
    STEP_NONE, /* no run. A fixed fight from the tables has this too */

    STEP_HOUSE, /* the start */
    STEP_NOBLE, /* a man or a woman */
    STEP_WEAPON,
    STEP_PAST,
    STEP_FIGHTERS,
    STEP_CHANT,
    STEP_QUARTERS, /* Quarters_Open, once a run was won */

    STEP_WON,    /* a bout was won, and the team isn't tidied up yet */
    STEP_LEVEL,  /* Rest_Level */
    STEP_DEAL,   /* Patron_Pays, if there was a deal */
    STEP_REWARD, /* Reward_Open */
    STEP_REST,   /* Rest_Open */
    STEP_SHOP,   /* Shop_Open */

    STEP_ROAD,
    STEP_NAME,  /* Reward_Name, only before bouts 3 and 6 */
    STEP_PATRON, /* Patron_Open, and who sits out */
    STEP_READY, /* everything is chosen, and the arena loads next */
    STEP_FIGHT,
    STEP_FREE, /* the last bout is won */
};

/* What a stop on the road pays */
enum
{
    PRIZE_NONE, /* a big bout, until the player has named one */
    PRIZE_RECRUIT,
    PRIZE_TRAINING,
    PRIZE_PACK,
    PRIZE_ELITE_PACK,
    PRIZE_CONSUMABLES,
    PRIZE_CHARM, /* only for a big bout */
    PRIZE_KINDS,
};

/* What we remember of someone on the team, beside the game's own unit */
struct Mate
{
    u8 hurt;     /* they fell and lived. They start the next bout at half health, unless patched up (B10) */
    u8 lessonIn; /* the circuit of their last extra lesson, 1 to 3, or 0. One each a circuit (B69) */
    u8 epithets[2]; /* EPITHET_, deeds.h. Read them with Epithet_Of */
    u8 practice[3]; /* fights with each kind of weapon, mastery.h. Read them with Mastery_Fights */
    u8 lastBlows;   /* how many bouts in a row they ended, up to the last one */
    u8 start;  /* JOB_ of the class they began as, or 0 outside a run. classes.h */
    u8 second; /* JOB_ of the class whose power they added at level 6. The first is their class */
    u8 legend; /* JOB_ of the power that became a legend's */
    u8 spare;
};

struct Run
{
    u32 seed; /* makes the roads, teams, fighters and shops (B5) */
    u8 step;  /* STEP_ */
    u8 won;   /* bouts won so far, 0 to 9. After a win, that is also the number of the bout just won */
    u8 stop;  /* which stop of the circuit was picked last. Read it with Road_Here */
    u8 house; /* HOUSE_, houses.h */
    u8 size;  /* how many are on the team, the noble included */
    u8 named; /* PRIZE_ the player named for the big bout, or PRIZE_NONE */
    u8 round1; /* the stops fought in this circuit's first two rounds, to draw the way */
    u8 round2;
    u16 coins;
    u16 rack[RACK_SIZE]; /* spare items with their uses, as units carry them. No gaps, 0 behind the last */
    u8 hadLegend; /* TRUE once someone was made the run's one legend, whatever became of them */
    struct Mate mates[TEAM_MOST];
};

extern struct Run gRun;

/* 1 to 3. Of a bout by its number, 1 to 9 */
#define CIRCUIT_OF(bout) (((bout) - 1) / BOUTS_A_CIRCUIT + 1)

/* TRUE for 3, 6 and 9 */
#define IS_BIG(bout) ((bout) % BOUTS_A_CIRCUIT == 0)

/* Save the run as it is, between bouts. The day does it after every screen. Call it yourself after something that
   must not be done twice, in the middle of a screen. */
void Run_Save(void);

/* In and out of a bout, for bout.c. Everyone on the sand, ours at the starts of this arena in the order of the team */
void Run_FillArena(void);
void Run_Won(void);
bool Run_IsLast(void);

/* day.c. From the title, a new run or one that was switched off between bouts. The arena follows. */
void Day_Start(ProcPtr proc);
void Day_ClearSand(void);

/* ---------------------------------------------------------------- its dice */

/* The same seed always rolls the same for one purpose and number, whatever else was rolled before. So a shop is
   the same after switching off. Never use the game's own dice for what the run offers.

       struct Dice dice;
       Dice_Start(&dice, ROLL_SHOP, gRun.won);
       item = sWares[Dice_Roll(&dice, 12)];          0 to 11 */
enum
{
    ROLL_ROAD,     /* 2a: a circuit's stops */
    ROLL_TEAM,     /* 2a: who waits at a stop */
    ROLL_FIGHTERS, /* 2a: the five at the start */
    ROLL_REWARD,
    ROLL_RECRUIT,
    ROLL_LEVEL,
    ROLL_SHOP,
    ROLL_LOOT,
    ROLL_BOSS,
    ROLL_CHANT, /* 3e: what the crowd offers to sing */
    ROLL_NAMES, /* 4c: the captains' names and epithets, and where those come back whom the player spared */
    ROLL_HALL,   /* 5b: whether someone from the hall is on the road, who, and where */
    ROLL_PATRON, /* 5c: who comes with a deal, and what they pay */
};

struct Dice
{
    u32 state;
};

void Dice_Start(struct Dice * dice, int purpose, int which);
int Dice_Roll(struct Dice * dice, int below);
void Dice_Shuffle(struct Dice * dice, u8 * list, int size);

/* ---------------------------------------------------------------- the team */

/* The team is the game's own units: our first gRun.size ones, the noble first, no gaps. So everything the game can
   do with a unit works, between bouts too. Items are in unit->items with their uses.

   Between bouts nobody stands on a map. curHP is what they have left, and everyone is alive. Somebody the crowd
   didn't spare is gone from here by STEP_LEVEL, and what they carried is on the rack, as far as it has room. */
struct Unit * Team_Get(int place); /* 0 is the noble. NULL past the last */
struct Mate * Team_Mate(struct Unit * unit);
bool Team_Has(int person);

/* Somebody new, at level 1 with their class's stats and nothing in hand. NULL if there is no place. */
struct Unit * Team_Add(int person, int job);

/* They leave with what they carry. Everyone behind them moves up a place. Never the noble. */
void Team_Remove(struct Unit * unit);

/* After a won bout. The dead leave, and their gear stays. Whoever the crowd let live is hurt. */
void Team_Settle(void);

/* Who died in the bouts before this one, by their PID_. The first of them, if there are ever more */
#define DEAD_MOST 8
int Dead_Count(void);
int Dead_At(int which);

/* FALSE if the rack is full */
bool Rack_Add(int item);
void Rack_Remove(int place);

/* Everyone who can join a team. */
struct Recruit
{
    u8 person;
    u8 job;
    u8 items[2]; /* what they bring at level 1 */
};

#define ROSTER_MOST 24

/* Who can come along in this run: people, or the beasts of the Beastmaster, two of each kind and in its order */
const struct Recruit * Team_Roster(int * size);

/* ---------------------------------------------------------------- the road */

#define STOPS 7     /* a circuit's: 0 to 2 in the first round, 3 to 5 in the second, and the big bout */
#define STOP_BIG 6
#define MUSTER_MOST 7 /* as many fit on the map's screen */

struct Stop
{
    u8 arena;  /* ARENA_ */
    u8 type;   /* TEAM_, in road.h */
    u8 danger; /* 1 to 3. 3 is a blood bout */
    u8 prize;  /* PRIZE_ */
    u8 boss;   /* BOSS_, 0 on the road */
    u8 demand; /* DEMAND_ */
    u8 kind;   /* BOUT_: what wins it */
};

enum
{
    BOSS_NONE,
    BOSS_COLLECTOR,
    BOSS_BEAST_PIT,
    BOSS_TWINS,
    BOSS_FAVORITE,
    BOSS_OLD_CHAMPION,
    BOSS_KINDS,
};

/* A stop of a circuit, 1 to 3, as the map shows it. Always the same for the same run. */
void Road_StopAt(struct Stop * stop, int circuit, int place);

/* The stop of the bout that is on, or was just won. From STEP_ROAD on, once picked, the one that comes next.
   For a big bout, prize is what the player named. */
void Road_Here(struct Stop * stop);

/* The rivals who wait at a stop. The map shows them and the bout puts them on the sand, both by asking the moment
   muster, so they always match. Whoever listens may change them, but only by the seed and what is in here. The
   captain is the first. */
struct Muster
{
    u8 bout; /* 1 to 9 */
    u8 place;
    u8 count;
    u8 strength; /* in hundredths of the tables */
    struct Stop stop;
    struct Spawn rivals[MUSTER_MOST]; /* x and y are filled in later, from the arena */
    u8 name;    /* who the captain is: the person PID_ENZO + name */
    u8 second;  /* the same for the other one of Two Captains */
    u8 epithet; /* EPITHET_ of the captain, deeds.h */
    u8 trait;   /* TRAIT_, road.h */
    u8 isBack;  /* the player spared this captain in an earlier circuit */
    u8 hero;    /* someone from the hall leads them: one more than their place there. 0 otherwise (B43) */
};

void Road_Muster(struct Muster * muster, int bout, int place);

/* ---------------------------------------------------------------- the screens of a day */

/* Each starts with Proc_StartBlocking on the proc it is given, and ends when the player is done. There is no map.
   The screen is black before and must be black after. Each may also start nothing, if there is nothing to choose. */
void Rest_Level(ProcPtr proc);  /* 2b: a level for everyone, and a third of their health back */
void Reward_Open(ProcPtr proc); /* 2b: one of three of the kind that Road_Here says */
void Rest_Open(ProcPtr proc);   /* 2b: recruit, train or patch up */
void Shop_Open(ProcPtr proc);   /* 2b: the basics, and the bigger shop if IS_BIG(gRun.won + 1) */
void Reward_Name(ProcPtr proc); /* 2b: sets gRun.named before a big bout */

/* What a bout's scenes call, and wait for. place.c: the arena's name, once everyone is on the sand. Place_Draw first,
   because a scene hasn't drawn the arena or the frames of menus yet. last_page.c: the last page of a run. */
void Place_Draw(void);
void Place_Open(ProcPtr scene);
void End_Open(ProcPtr scene);

/* moment bout_won: every rival of a run's bout is down. The team, the sand and the roar are as they were at that
   instant, and gRun.won counts this win already. Take the purse and what lies on the sand here: the run is saved
   right after, before any words. */

/* ---------------------------------------------------------------- for tests */

/* Written before Start is pressed. step 0 is the usual start. Otherwise a run with this seed begins at that step,
   after so many wins, with the noble, Orsa and Kesh. */
struct WantedRun
{
    u32 seed; /* 0: by the clock */
    u8 step;
    u8 won;
    u8 stop;
    u8 past; /* who the noble was, PAST_ */
    u8 house; /* HOUSE_, houses.h */
};

extern struct WantedRun gWantedRun;

#endif
