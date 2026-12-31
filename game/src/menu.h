#ifndef MENU_H
#define MENU_H

#include "roar.h"

/* The opening menu, after the title. gameControl waits for it, and goes on to a run or back to the title. Before it
   opens the record has been read. */
void Menu_Open(ProcPtr gameControl);

/* Also while a page is open that it leads to. Then no run is on, whatever may be in memory */
bool Menu_IsOpen(void);

/* start.c */
bool Start_HasRun(void);                    /* one that was switched off */
void Start_Continue(ProcPtr gameControl);   /* goes on with it */
void Start_NewRun(ProcPtr gameControl);     /* ends it, if there is one */

#endif
