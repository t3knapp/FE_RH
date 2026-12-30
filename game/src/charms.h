#ifndef CHARMS_H
#define CHARMS_H

/* The fourteen charms, trading places and smoke: what the other pieces ask. docs/arena/CHARMS.md, CONSUMABLES.md

   Most charms work by themselves, by listening. A charm counts only while someone carries it (B49). */

#include "fight.h"

s8 Charm_Has(struct Unit * unit, int item); /* ITEM_RED_RIBBON and so on. A unit in battle can be asked too */

/* Whether x, y is beside someone who does something for those beside them: the four tiles that touch, and with the Tall
   Plume the corners too. For everything that a class, a staff or an item does for "teammates beside them". */
s8 Charm_Reaches(struct Unit * helper, int x, int y);

/* Calls this with everyone beside them in that sense, for the lists of the original. */
void Charm_ForEachBeside(struct Unit * helper, void (* func)(struct Unit * unit));

/* The health somebody has whom by has raised, or got back on their feet: all of it with the Grave Candle, or else
   what it would have been. */
int Charm_RaisedHealth(struct Unit * by, struct Unit * unit, int health);

/* The Ember Ring: fire heals them by as much as it would have hurt. Whoever deals harm by fire asks this first and calls
   Heal_Later in place of Harm_Later. */
s8 Charm_DrinksFire(struct Unit * unit);

/* The Spare Hand: a staff, a trick or an item may be had for free now. Ask Has while offering it, and Use as it is
   done. Staves and items are seen to already. */
s8 Charm_HasSpareHand(struct Unit * unit);
void Charm_UseSpareHand(struct Unit * unit);

/* moment goes_on: an action is over, and whoever did it may get to go on, as riders of the original do. Set goesOn
   once you have seen to it. The first who does has it. Nobody is asked once a fight is won or lost. */
struct GoesOn
{
    ProcPtr proc; /* the player's turn, to jump in with Proc_Goto */
    struct Unit * unit;
    u8 goesOn;
    u8 isOver; /* nobody does, riders neither */
};

/* Whether anyone on the team would get something out of this charm. For whatever offers one. */
bool Charm_Fits(int item);

/* Two of a side change places, and are back on balance, as after any step. Whoever is held or frozen can't, nor may one
   end up where they couldn't stand. The map shows it at once. */
s8 Swap_CanTrade(struct Unit * unit, struct Unit * other);
void Swap_Trade(struct Unit * unit, struct Unit * other);

/* Smoke lies there until our next turn begins. */
s8 Smoke_Covers(int x, int y);

/* Nobody shoots or casts into smoke or out of it: from further than the next tile, or with a bow or magic from there
   too. item is the weapon, or 0 for a trick, which is cast. */
s8 Smoke_Stops(int item, int fromX, int fromY, int toX, int toY);
void Smoke_HidesTargets(struct Unit * unit, int item); /* takes those whom it hides off the game's list of targets */

#endif
