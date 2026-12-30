#ifndef MASTERY_H
#define MASTERY_H

/* Practice with a kind of weapon. docs/arena/TEAM.md, "Weapon mastery" */

#include "fight.h"

#define MASTERY_FIRST 3  /* fights: 2 more damage */
#define MASTERY_SECOND 6 /* fights: the weapon's perk too */
#define MASTERY_HEAD 2   /* fights that the weapon of a new class starts with */

/* Fights so far, 0 to 6. kind is ITYPE_. 0 for staves, and for rivals. */
int Mastery_Fights(struct Unit * unit, int kind);

/* 0, 1 or 2 */
int Mastery_Step(struct Unit * unit, int kind);

/* Someone's class just changed. Every kind they can use now, and could not in the old class, starts with some practice. */
void Mastery_ClassChanged(struct Unit * unit, const struct ClassData * before);

#endif
