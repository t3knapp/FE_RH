#ifndef BUILDS_H
#define BUILDS_H

/* What pasts, epithets, mastery and Chants share. */

#include "run.h"
#include "fight.h"
#include "uimenu.h"

/* A place on the team, 0 is the noble. -1 for a rival, or for nobody. */
int Build_Place(struct Unit * unit);

struct Unit * Build_At(int place); /* NULL if nobody is there. Works in fixed fights too */

bool Build_IsUp(struct Unit * unit); /* on the sand, with health left */
int Build_CountUp(int side);         /* FACTION_ */
int Build_Distance(struct Unit * one, struct Unit * other);

/* The page of the whole team, builds_page.c. The screen is a page already, or black. */
void Team_Open(ProcPtr proc);
u8 Team_Chosen(struct MenuProc * menu, struct MenuItemProc * item); /* the same, from a menu over the map */

/* A line in a box once whoever is acting is done: who, and MSG_. unit may be NULL, and so may more, a second MSG_. */
void News_Say(struct Unit * unit, int message, int more);
void News_Show(ProcPtr proc); /* all that waits, one after the other. Starts nothing if there is nothing */

#endif
