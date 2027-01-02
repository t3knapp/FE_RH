#ifndef FIGHT_H
#define FIGHT_H

/* What the pieces of a fight tell each other, so that each can be built on its own. The moments are in
   hooks/fight.txt. "Fills in" names the piece that keeps a value true. Everyone else only reads it. */

#include "roar.h"
#include "bmbattle.h"

/* What our rules remember about someone on the sand. The game's own unit has no room for it. */
struct Fighter
{
    u8 offBalance; /* 1a fills in */
    u8 braced;     /* 1a */
    u8 hasHitBack; /* 1a. During the other side's turn that is on */
    u8 disarmed;   /* 1a. Their weapon was knocked loose */
    u8 held;       /* 1c. Turns of their own that they still can't move. Set it with Trouble_Give, trouble.h */
    u8 wounded;    /* 1b. Fell, and the crowd let them live. WOUNDED_BUT_SAVED: Latona did, and they start afresh */
    u8 owes;       /* 2c. A captain the player once spared: the first of ours they bring down lives */
    u8 snares;     /* 1c. How many caught them this bout */
    u8 fellX;      /* 1b. One more than where they fell, for the mark there. 0 while they stand */
    u8 fellY;

    /* 3b fills in the rest: trouble.h has what to call. How long each trouble still lasts */
    u8 burning : 2;
    u8 frozen : 2;
    u8 shocked : 2;
    u8 cracked : 2;
    u8 blinded : 2;
    u8 lured : 2;
    u8 singed : 1;
    u8 slowed : 2; /* 3c, both of these as held is: turns of their own that they walk half as far, */
    u8 bitten : 1; /* 3c. Nidhogg has hit them */
    u8 burnedBy; /* unit numbers, 0 for nobody */
    u8 luredBy;
    u8 element : 2; /* ELEMENT_ on their weapon, for so many hits */
    u8 elementHits : 2;
    u8 solid : 2; /* 3c. and turns of their own that they lose, frozen solid */
    u8 pinned : 2; /* 4d. PINNED: what a Pinner did, for as long as slowed is */
    u8 elementBy;
};

#define PINNED 1      /* half as far, rounded down */
#define PINNED_FAST 2 /* not at all */

#define WOUNDED_BUT_SAVED 2
#define MOST_FIGHTERS 10 /* on a side */

/* Never NULL. A unit past the last of its side shares the last place, so no fight may have more. */
struct Fighter * Fighter_Of(struct Unit * unit);

/* Tiles that the floor changes next. 1c fills in. One bit a tile, x from the lowest bit. */
#define ARENA_ROWS 16 /* no arena is higher or wider. tools/arenas.py checks */
extern u32 gMarkedRows[ARENA_ROWS];
#define IS_MARKED(x, y) ((gMarkedRows[y] >> (x)) & 1)

#define ENDURES_ALWAYS 2 /* crowdpleaser.h has two more */

/* moment blow: one side's numbers against the other, for the forecast, for the rivals' choices and for the
   real thing alike, so all three agree. Listeners change the numbers. 1a tells it. */
struct Blow
{
    struct BattleUnit * from;
    struct BattleUnit * to;
    s16 hit, damage, crit;
    u8 alwaysHits;
    u8 paidCrit; /* 1b sets it, with crit at 100 and alwaysHits */
    u8 halved;   /* set this instead of halving the damage, so that nothing halves a hit twice */
    u8 times;    /* what a critical multiplies the damage by. 2, unless someone raises it */
    u8 endures;  /* set it if a blow that would fell them leaves them at 1. Once an exchange, or ENDURES_ALWAYS */
    u8 already;  /* strikes of from's that landed earlier in this exchange. Only to read */
    u8 sharer;   /* the number of whoever takes the half that halved spares them, or 0. Only with halved */
};

/* TRUE if a hit now would knock them off balance. It goes by the tile in the battle unit, not by the map, so
   it is right in a practice battle too. Only between the numbers of a battle: right after BattleGenerate...,
   or while listening to blow. */
s8 Blow_Unbalances(struct BattleUnit * from, struct BattleUnit * to);

/* What a critical would multiply the damage by. Only right after BattleGenerate..., too. */
int Rules_CritTimes(struct BattleUnit * from, struct BattleUnit * to);

/* TRUE if this Blow.endures kept them up already in this exchange. Only while listening to blow */
s8 Rules_HasEndured(struct BattleUnit * who, int how);

/* moment strike: one strike is over, landed or not. It is told again for each strike. 1a tells it. */
struct Strike
{
    struct Unit * from;
    struct Unit * to;
    u8 damage;
    u8 landed;
    u8 crit;
    u8 paidCrit;
    u8 hittingBack;
    u8 felled;
    u8 element;    /* 3b: ELEMENT_ that was on the weapon and landed */
    u8 endured;    /* it would have felled them, but for this Blow.endures */
    u8 item;       /* the weapon, without its uses. It may have broken since */
    u8 full;       /* the damage, also what went beyond their health */
    u8 fromHealth; /* as it was when the strike fell */
    u8 toHealth;
    u8 first;      /* the first of the one who attacks. Not of whoever hits back */
    u8 already;    /* strikes of from's that landed earlier in this exchange */
    u8 sharer;     /* who took the other half, or 0 */
    u8 shared;     /* and how much that was */
};

/* moment answer: is there a reason why unit can't hit back at by? Whoever knows one sets no. Told for the forecast, the
   rivals' choices and the real thing alike. */
struct Answer
{
    struct BattleUnit * unit;
    struct BattleUnit * by;
    u8 no;
};

enum
{
    HARM_STRIKE,
    HARM_TRAP,
    HARM_FLOOR,
    HARM_SPLASH,  /* a blow at someone else that reached them too */
    HARM_TROUBLE, /* burning, a spark or coming undone */
    HARM_PRICE,   /* what someone's own weapon or drink costs them */
};

/* moment fall: someone's health is 0, before they leave the sand. 1a tells it for strikes, 1c for the rest.
   1b answers for our side: spared means that they live, and leave this fight. */
struct Fall
{
    struct Unit * unit;
    struct Unit * by; /* whose strike or trap, or NULL */
    u8 how;           /* HARM_ */
    u8 spared;
};

/* moment harm: someone is about to lose health to something that is no blow. Change damage. Floor_Hurts tells it. */
struct Harm
{
    struct Unit * unit;
    struct Unit * by; /* or NULL */
    int damage;
    u8 how; /* HARM_ */
};

/* Tells fall, then takes them off the sand: dead, or alive and out of this fight. Call it for anyone at 0. */
void Fighter_Falls(struct Unit * unit, struct Unit * by, int how);

/* moment errand: is there somewhere that this rival wants to go? Whoever says so sets found and the tile, which
   Rival_CanStopAt has to allow. An attack comes before it, unless first is set. Then they only attack from there. */
struct Errand
{
    struct Unit * unit;
    u8 found;
    u8 first;
    u8 busy; /* with first: they only go there, and attack nobody */
    u8 x, y;
};

/* moment rival_stays: a rival finds nothing better than the tile they are on. If that is where their errand sent them, do
   what they came for. The game would skip them: it never performs a move to the same tile. */
struct Stays
{
    struct Unit * unit;
    u8 moved; /* set it if they are somewhere else now. Then they look around once more */
};

/* moment rival_begins: a rival is about to choose. Set takes if they want what lies under them: they pick it up as acted is
   told, and then choose. */
struct Begins
{
    struct Unit * unit;
    u8 takes;
};

/* What the pickup is for the game: an action that is nothing in itself. It skips whoever goes nowhere and does nothing. */
#define AI_TAKES AI_ACTION_REFRESH

/* Whether a rival can end a move there. Only while listening to errand. */
s8 Rival_CanStopAt(struct Unit * rival, int x, int y);

/* Whether a critical from a rival who can reach them now could bring them down, by what the rivals' own forecast says. */
bool Rivals_CouldEnd(struct Unit * target);

/* moment trap_sprung: a unit stepped on a hidden trap. 1c tells it. */
struct Sprung
{
    struct Unit * unit;
    struct Unit * by;
};

#endif
