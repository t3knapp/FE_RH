#ifndef BOSSES_H
#define BOSSES_H

/* The four bosses beside the Collector, and their stages. docs/arena/BOSSES.md and BOSS_STAGES.md have the rules.

   beast_pit.c has the gates and the meat of the Butcher's Yard, twins.c who gets up again, mirrors.c the Hall of
   Mirrors, favorite.c the other roar and the Big Stage, and old_champion.c the fighter from an earlier run. Memory
   Lane is in moving.c. */

#include "run.h"
#include "fight.h"

/* ---------------------------------------------------------------- the stages, for whoever draws and names them */

int Stage_GroundName(int x, int y); /* MSG_ for the box in the corner, or 0 */
int Stage_Rule(void);               /* MSG_ of one line about the stage, or 0 */
s8 Gate_Rattles(int x, int y);      /* beasts come out of there as our next turn begins */
s8 Light_IsOn(int x, int y);
bool Light_Next(int * left, int * top, int * right, int * bottom); /* its tiles on the next turn, the last included */

/* ---------------------------------------------------------------- the Beast Pit */

/* TRUE for the beasts who aren't there from the start, by their place in the list of who waits */
bool Pit_Waits(int place);

/* Who stands in this place of the game's red units, by the same list. Places are used again in the pit. */
int Pit_WhoIsAt(int place);

/* moment more_rivals: u8. Set it as long as somebody is still to come, or to get up. */

/* ---------------------------------------------------------------- the Twins */

bool Twin_Is(int person);

/* FALSE if this one has been down before. Asked while they go down, by a strike or by anything else */
bool Twins_DownPays(struct Unit * unit);

/* ---------------------------------------------------------------- the Favorite */

/* One of their statues begins to fall */
void Favorite_LosesStatue(void);

struct Favorite
{
    u8 unit;  /* 0: this bout has no Favorite */
    u8 meter; /* their roar, 0 to FAVORITE_MOST */
    u8 twice; /* they act twice this turn, and haven't yet */
};

extern struct Favorite gFavorite;

/* ---------------------------------------------------------------- the Old Champion */

/* The best fighter of the last winning team, never the noble, as they were when it won. person is 0 if there is none.
   hall.c fills it in from the record whenever a game begins, and it stays the same for the whole run. */
extern struct Champion gChampion;

/* Whether this rival, the Old Champion or one from the hall who leads a team, has the power of a class. Those they
   picked later only count from the level on at which they are picked. */
bool Champion_HasPower(struct Unit * unit, int job);

#endif
