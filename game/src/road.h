#ifndef ROAD_H
#define ROAD_H

/* The road: what kinds of teams and rivals there are, and how a circuit's map is drawn up. */

#include "run.h"

enum
{
    TEAM_SCRATCH, /* random fighters */
    TEAM_LONG_REACH,
    TEAM_IRON_WALL,
    TEAM_PACK,
    TEAM_KILLERS,
    TEAM_COVEN,
    TEAM_NETTERS,
    TEAM_MENAGERIE,    /* beasts who turn on everyone once their handler falls. teams.c has what types do in a bout */
    TEAM_TWO_CAPTAINS, /* and nobody else. The second goes wild once the first falls */
    TEAM_GIANT,        /* one with GIANT_BARS health bars */
    TEAM_MIRROR,       /* the classes of the player's team */
    TEAM_BOSS,
    TEAM_KINDS,
};

/* From the second circuit on, what is special about a team that is of a type */
enum
{
    TRAIT_NONE,
    TRAIT_VETERANS,   /* a little better at everything */
    TRAIT_WELL_FED,   /* more health */
    TRAIT_SHOWMEN,    /* the roar starts 1 lower */
    TRAIT_DESPERATE,  /* stronger under half health */
    TRAIT_HIRED_HELP, /* one of them is from another type */
    TRAITS,
};

/* What the crowd asks for */
enum
{
    DEMAND_NONE,
    DEMAND_FIRST_BLOOD, /* down someone by turn 2 */
    DEMAND_LAST_BLOW,   /* the noble downs the last rival */
    DEMAND_ALL_BLOOD,   /* everyone still standing has hurt someone */
};

/* The one of the bout that is on. demand.c */
int Demand_Now(void);

/* What the road calls things */
struct RoadWords
{
    u16 types[TEAM_KINDS];
    u16 prizes[PRIZE_KINDS];
    u16 bosses[BOSS_KINDS];
    u16 bossRules[BOSS_KINDS];
    u16 demands[4];
    u16 traits[TRAITS];
};

extern CONST_DATA struct RoadWords gRoadWords;

/* TRUE if the road goes from a stop of the first round to one of the second */
#define ROAD_LEADS(from, to) ((from) + (to) != 5)

/* Whether the player may go to this stop next. Only while the road is on. */
bool Road_IsOpen(int place);

bool Road_HasOldChampion(void); /* the run's last boss is the Old Champion */
bool Road_CaptainIsOld(void); /* and they were a captain with a name before they joined the player */
int Road_BloodAt(int circuit);  /* the stop of its blood bout */

void Road_Open(ProcPtr proc);    /* the map. Sets gRun.stop */
void Start_House(ProcPtr proc);  /* the first screens of a run */
void Start_Noble(ProcPtr proc);
void Start_Weapon(ProcPtr proc);
void Start_Past(ProcPtr proc);   /* builds_page.c */
void Start_Fighters(ProcPtr proc);
int Start_Back(ProcPtr proc);    /* for B on any of them but the first */
void Start_Chant(ProcPtr proc);  /* chants_page.c */
bool Start_ChantIsDue(void);     /* the same. In the very first run, once a fight is won */

/* One rival more than the road shows, for a patron: a strong fighter, or a beast. Always the same for the same bout */
void Road_MakeOneMore(struct Spawn * spawn, int bout, bool isBeast);

/* A second round's stop that no road leads to, while the friend at the gate can still help. quarters.h */
bool Road_NeedsFriend(int place);

/* Every rival, bosses too: more health and less attack than the simulator's tables. docs/devtools/STURDY_SIMS.md */
#define STURDY_HEALTH(n) (((n) * RIVAL_HEALTH + 50) / 100)
#define STURDY_ATTACK(n) (((n) * RIVAL_ATTACK + 50) / 100)
#define RESISTANCE(defense) ((defense) * 2 / 3) /* of a rival. Any less, and magic hits them for twice what a blade does */
/* For whoever listens to muster: makes a rival a boss, with the numbers of a captain of that bout and what their
   weapon does taken off. Without dice. */
void Road_FillBoss(struct Muster * muster, int place, int person, int job, int item, int might);

#define RIVAL_HEALTH_MOST 99 /* as many as the map shows. The battle screen says ?? above 80. Ours stop at 63, for the save */

#endif
