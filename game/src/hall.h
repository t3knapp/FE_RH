#ifndef HALL_H
#define HALL_H

/* The hall of champions: the last twelve fighters who won a run, never the noble. docs/arena/PROGRESSION.md

   They are kept in gRecord.hall. One of them can lead the team of a blood bout, at most once a run, and the best of the
   last winning team can be the Old Champion. Who is there comes from the run's seed, so nothing about it is saved.
   road.c gives whoever leads a team their numbers, teams.c their epithets, and old_champion.c their powers. */

#include "run.h"

/* The team has just won its freedom. Before the record is saved */
void Hall_Enter(void);

/* Fills gChampion from the record. Once a game begins, for the last boss must not change in the middle of a run */
void Hall_FindChampion(void);

/* Who is on the road in this run */
int Hall_LeadsIn(int circuit); /* one more than their place in gRecord.hall, or 0 */
int Hall_Circuit(void);        /* where that is, or 0 */
int Hall_Returns(void);        /* PID_, or 0 */

/* They are on the other side in this run, on the road or as the Old Champion. So nobody can meet them as a recruit,
   unless the player spares them */
bool Hall_IsAway(int person);

bool Hall_Wears(struct Unit * unit); /* the laurel (B44) */

bool Hall_Help(char * to); /* what is written about whoever leads this team */

/* Its left half. The right one is the mirror. On the arena it is this tile, and the road's map has a place of its own */
#define LAUREL_TILE 0x3D
extern CONST_DATA u32 gLaurel[8];

/* hall_page.c */
void Hall_Read(ProcPtr proc);
void Hall_TellEnd(ProcPtr scene); /* who has just entered */
int Hall_Entered(void);           /* how many that were */

#endif
