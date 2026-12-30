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
    TEAM_BOSS,
};

/* What the crowd asks for */
enum
{
    DEMAND_NONE,
    DEMAND_FIRST_BLOOD, /* down someone by turn 2 */
    DEMAND_LAST_BLOW,   /* the noble downs the last rival */
    DEMAND_ALL_BLOOD,   /* everyone still standing has hurt someone */
};

/* What the road calls things */
struct RoadWords
{
    u16 types[6];
    u16 prizes[PRIZE_KINDS];
    u16 bosses[BOSS_KINDS];
    u16 bossRules[BOSS_KINDS];
    u16 demands[4];
};

extern CONST_DATA struct RoadWords gRoadWords;

/* TRUE if the road goes from a stop of the first round to one of the second */
#define ROAD_LEADS(from, to) ((from) + (to) != 5)

/* Whether the player may go to this stop next. Only while the road is on. */
bool Road_IsOpen(int place);

void Road_Open(ProcPtr proc);    /* the map. Sets gRun.stop */
void Start_House(ProcPtr proc);  /* the first screens of a run */
void Start_Weapon(ProcPtr proc);
void Start_Past(ProcPtr proc);   /* builds_page.c */
void Start_Fighters(ProcPtr proc);
int Start_Back(ProcPtr proc);    /* for B on any of them but the first */
void Start_Chant(ProcPtr proc);  /* chants_page.c */

/* Every rival, bosses too: more health and less attack than the simulator's tables. docs/devtools/STURDY_SIMS.md */
#define STURDY_HEALTH(n) (((n) * RIVAL_HEALTH + 50) / 100)
#define STURDY_ATTACK(n) (((n) * RIVAL_ATTACK + 50) / 100)
/* For whoever listens to muster: makes a rival a boss, with the numbers of a captain of that bout and what their
   weapon does taken off. Without dice. */
void Road_FillBoss(struct Muster * muster, int place, int person, int job, int item, int might);

#define RIVAL_HEALTH_MOST 99 /* as many as the map shows. The battle screen says ?? above 80. Ours stop at 63, for the save */

#endif
