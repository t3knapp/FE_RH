#ifndef CLASSES_H
#define CLASSES_H

/* The 28 classes: who has which power, and what a promotion gives. docs/arena/classes/classes.md has the rules.

   A power goes by the class it comes from. Someone keeps the trick of their starting class for good, and adds the
   power of their first class at level 4 and of a second one at level 6. One of those two can become a legend.

   power_blows.c has what the powers do to blows, power_strikes.c what follows a hit or a fall, power_moves.c how far they
   go and shoot, power_commands.c the commands, and promote.c the picks. */

#include "run.h"
#include "uimenu.h"

#define FIRST_LEVEL 4 /* everyone is there after the first boss, and with a lesson before that */
#define SECOND_LEVEL 6
#define LEGEND_LEVEL 9

/* ---------------------------------------------------------------- who has what */

/* Whether they have a class's power or trick now: their own, or one that somebody shares with them. Always FALSE for
   rivals, and for ours in the fixed fights of the tables. Ask with the game's unit or with a battle unit's. */
bool Power_Has(struct Unit * unit, int job);

/* Whose power it is: unit, or whoever shares it with them. NULL if they do not have it. */
struct Unit * Power_Keeper(struct Unit * unit, int job);

/* Only their own. Ask this while listening to power_shared. */
bool Power_Own(struct Unit * unit, int job);

/* Whether that power of theirs is a legend's. Legends are never shared. */
bool Power_IsLegend(struct Unit * unit, int job);

/* Whether that power counts for less, because its keeper added it as a second class. A legend's is whole again.
   Only four powers care: Swordmaster, Assassin, Paladin and Necromancer. classes.md has what is left of each. */
bool Power_IsSmall(struct Unit * unit, int job);

/* What they picked last: JOB_ of the second class, or the first, or the one they started as. 0 for a rival. */
int Power_Newest(struct Unit * unit);

/* moment power_shared: they don't have it themselves. Set has if somebody gives it to them where they stand. */
struct PowerAsk
{
    struct Unit * unit; /* xPos and yPos are where they would stand */
    u8 job;
    u8 has;
    struct Unit * giver; /* who shares it. Once a turn is then once for them and everyone around them */
};

/* TRUE for one of our people, FALSE for a rival and for one of the dead who fights for us. Only our people have a
   place in gRun.mates. */
bool Is_OurPerson(struct Unit * unit);

/* A dead rival whom a Necromancer got up to fight for us */
bool Is_Risen(struct Unit * unit);

/* ---------------------------------------------------------------- where the game's own functions ask */

/* Whether they fly: over rivals, pillars, pits and fire. They can still only land where others could stand. */
bool Power_Flies(struct Unit * unit); /* while the ways they can go are worked out */

/* Whoever they attack can't hit back. */
bool Power_IsNeverHitBack(struct Unit * unit);

/* Until it is called with NULL, how far a weapon reaches is asked for this one. A Sniper's bow goes further. */
void Reach_Of(struct Unit * unit);

/* Takes the one a riding Paladin has attacked off the game's list of targets. */
void Power_RidesPast(struct Unit * unit);

/* ---------------------------------------------------------------- promotions */

struct Path
{
    u8 from;
    u8 to[3];
};

struct Gains
{
    u8 job;
    s8 first[6]; /* health, power, skill, speed, defense, resistance */
    s8 second[6];
};

#define STARTING_JOBS 10

extern CONST_DATA struct Path gPaths[]; /* that many, and an empty one */
extern CONST_DATA struct Gains gGains[];
extern CONST_DATA s8 gLegendGains[6];

/* What they started as. Of the noble, the class that goes with their weapon */
int Class_Start(struct Unit * unit, const struct Mate * mate);
int Class_First(struct Unit * unit); /* 0 before level 4 */

/* How many of their three picks they have made: the forms of a beast, the classes of anyone else */
int Class_Picks(struct Unit * unit, const struct Mate * mate);

/* What they can become next, or have become once all picks are made: classes, or a beast's forms. Fills offers, which
   needs room for three, and says how many. */
int Class_Offers(struct Unit * unit, const struct Mate * mate, u8 * offers);

/* Says what one of Class_Offers is: a class, or a beast's form */
void Class_SayOffer(struct Unit * unit, int offer);

/* Lets them pick whatever they have earned, one screen after the other, and shows what each did. Starts nothing if
   nothing is due. */
void Promote_Open(ProcPtr parent);
bool Promote_IsDue(void);

/* Someone who joins later has picked already. By the dice of Rest_Dice, which must have been started. */
void Promote_Recruit(struct Unit * unit, struct Mate * mate, int level, const struct Hero * as);

/* TRUE if this class is open to the player. unlocks.c knows. */
bool Class_IsOpen(int job);

/* ---------------------------------------------------------------- the page of the team */

/* Everyone's level, classes, and what lies ahead. Opens on any other page with Start, and from the menu in a fight. */
void Ahead_Open(ProcPtr parent);
bool Ahead_IsOpen(void);
u8 Ahead_IsAvailable(const struct MenuItemDef * def, int number);
u8 Ahead_Chosen(struct MenuProc * menu, struct MenuItemProc * item);

#endif
