#ifndef FIXES5_H
#define FIXES5_H

#include "roar.h"
#include "bm.h"
#include "uimenu.h"

/* How many fighters are under this, in dots from the corner of the screen */
int Fighters_Under(int left, int top, int right, int bottom);

/* Moves a menu, so many tiles high, to where it covers the fewest fighters, and never this tile */
void Menu_FindRoom(struct MenuRect * rect, int high, int x, int y);

/* ASMC(Words_FindRoom) in a scene, in place of SVAL(EVT_SLOT_B, -1): the next box covers the fewest fighters */
void Words_FindRoom(void);

#endif
