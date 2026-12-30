#ifndef REST_H
#define REST_H

/* What happens between two fights: levels, the reward, one rest action, and the shop. */

#include "roar.h"

/* Kept while the team rests, so that switching off brings back the same offers and nothing is had twice. */
struct Rest
{
    u16 pending[4];   /* won, and not handed out yet */
    u16 offers[3][3]; /* the reward: what each of the three holds. 0 for nothing */
    u8 recruits[3];   /* PID_ of the roll, with HAS_JOINED once they did */
    u8 madeFor;       /* what the roll above was made for: FOR_, or 0 if none is on */
    u16 stock[4];     /* the bigger shop: three weapons and something else. 0 once sold */
    u8 stockFor;      /* the fight it was laid out before */
    u8 after;         /* the bout that was just won. Everything here belongs to the rest behind it */
    u8 done;          /* DONE_ */
    u8 lessonExp;     /* a lesson that is being handed out: how much, */
    u8 lessonPeople;  /* and to how many more */
    u8 packs[3];      /* PACK_ of each offer, if they are gear packs */
};

enum
{
    DONE_LEVEL = 1,
    DONE_REWARD = 2,
    DONE_ACTION = 4,
};

#define HAS_JOINED 0x80

extern struct Rest gRest;

/* Clears what was left of the last rest, if this is a new one. Every screen asks this first. */
void Rest_Look(void);

int A_Third(int health); /* rounded up */
int Team_Size(void);
int Rest_WinPays(void);  /* the purse and what the roar is worth, for the bout just won */
void Rest_PatchUp(void); /* full health, and nobody is hurt */

/* fixes2.c: what a win paid, for the closing words, and those words */
void Pay_Is(int purse, int roar);
bool Pay_Say(char * to);

/* The run's dice for one purpose, ROLL_, and one of its uses in this rest. Then roll away. Always the same for the
   same run, so that switching off never brings anything better. */
void Rest_Dice(int purpose, int use);
int Rest_Roll(int below);

/* level.c */
void Level_Reach(struct Unit * unit, int level); /* for someone who joins */
void Level_SayStats(struct Unit * unit);
void Level_SayHealth(struct Unit * unit);
bool Train_IsPossible(void);
/* Asks who gets an extra lesson worth this much exp, as many times as it says. 100 is a level. */
void Train_Open(int exp, int people, ProcPtr parent);
void Train_OpenAgain(ProcPtr parent); /* one that was on when the game was switched off */

/* recruit.c: one roll of three fighters, of whom the player takes as many as there are places. */
void Recruit_Open(int madeFor, ProcPtr parent);
void Recruit_OpenAgain(ProcPtr parent); /* the roll that was on when the game was switched off */

/* reward.c */
enum
{
    FOR_NONE,
    FOR_REWARD,
    FOR_ACTION,
};

#endif
