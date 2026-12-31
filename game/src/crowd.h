#ifndef CROWD_H
#define CROWD_H

/* The crowd: one pot of roar from 0 to 10, and what it buys. The rules are in docs/arena/CROWD.md. */

#include "fight.h"

#define ROAR_START 3
#define ROAR_MAX 10
#define ROAR_LIVES 5 /* from here on, whoever of ours falls lives. Ask Crowd_LivesAt */
#define ROAR_ENCORE_NEEDS 4
#define ROAR_ENCORE_COSTS 3
#define ROAR_CRIT_COSTS 3

struct Crowd
{
    u8 roar;
    u8 attacked;   /* someone of ours has attacked since our turn began */
    u8 encoreUsed; /* this turn */
    u8 sureCrit;   /* our active fighter's next attack is to be a paid critical. Paid when it lands */
    u8 watching;   /* the first bout has begun, so there is a roar to show */
};

extern struct Crowd gCrowd;

/* Changes the roar, within its limits. One attack of ours never pays more than ATTACK_PAYS in all (B7). */
int Crowd_Cheer(int change); /* by how much it did change */

/* The same, on top of what the attack may pay: a finished captain */
int Crowd_CheerOnTop(int change);

/* How much was earned since counting began, without what was spent again: with all the roar in one blow, nothing */
void Crowd_CountEarned(void);
int Crowd_Earned(void);

/* How much of this Crowd_Cheer would let in now */
int Crowd_WouldPay(int change);

/* moment fall_pays: a fall that everyone will hear of later, and what they will then cheer for. Add to roar */
struct FallPays
{
    struct Fall fall;
    int roar;
};

/* Someone is about to do what the player or the rival chose. */
void Crowd_ActionBegins(void);
void Crowd_ActionEnds(ProcPtr proc);

/* Spend roar, because the player chose to. moment roar_paid follows. */
void Crowd_Pay(int points);

/* The same from the map's menu: call it behind what was bought. Shows what follows from paying, and saves. */
void Crowd_AfterPaying(void);

/* What something costs that is this much in most houses, and whether there is enough for something that needs so much.
   crowdpleaser.h */
int Crowd_Price(int costs);
bool Crowd_Affords(int needs);

/* From how much roar on whoever of ours falls lives */
int Crowd_LivesAt(void);

/* Whether an encore can be bought now: enough roar, none yet this turn, and someone who has gone. */
bool Crowd_SellsEncore(void);

/* Shows how the crowd judged whoever of ours fell last, and keeps proc waiting meanwhile. Does nothing if
   nobody was judged since. After a strike this happens by itself. After any other harm, call it after
   Fighter_Falls. */
void Crowd_ShowVerdict(ProcPtr proc);

#endif
