#ifndef HOUSES_H
#define HOUSES_H

/* The noble's house, picked first of all in a run: one power, and one burden. docs/arena/HOUSES.md has the rules.
   warlord.c, bearer.c, beasts*.c and crowdpleaser.c each hold one. beasts.h is what the others ask about a beast. */

#include "run.h"

/* gRun.house. Rows of the first page, from 1 on */
enum
{
    HOUSE_NONE, /* the fixed fights */
    HOUSE_WARLORD,
    HOUSE_BEASTMASTER,
    HOUSE_STANDARD_BEARER,
    HOUSE_CROWDPLEASER,
    HOUSE_END,
};

/* The Warlord: what the noble gains in a team of this size, on the line that is on. Nothing for the other houses. */
void Warlord_Say(int size);

void House_SayName(int house); /* on a page */

/* The noble's own face, as the player chose it for this run. 0 in the fixed fights */
int Noble_Face(void);
bool Noble_IsWoman(void);

/* In the first fight alone: the menu where the noble takes a weapon. A scene calls it. */
void Noble_PicksWeapon(ProcPtr proc);

/* The same for any run, by how they looked in it: Noble_Looks as that run ended */
int Noble_FaceIn(int house, int looks);
int Noble_Looks(void);

/* recruit.c. Someone goes and nobody comes, which only a Warlord wants. */
void Recruit_LetGo(ProcPtr parent);

/* Whether unit has a power of the noble's from where they stand, and whose it is, by the Standard Bearer's rule. */
struct PowerAsk;
void Bearer_Shares(struct PowerAsk * ask);

/* A power that the Standard Bearer shares with anyone around them. NULL if it isn't one, or it isn't that house. */
struct Unit * Bearer_Of(int job);

/* The powers that they share, one after the other: JOB_, or 0 */
#define LENT_MOST 2
int Bearer_Lends(int which);

/* On the stat screen: what a beast has eaten, or what the Standard Bearer gives this one from where they stand */
void Stats_PutOurs(struct Unit * unit);

#endif
