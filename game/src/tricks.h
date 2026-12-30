#ifndef TRICKS_H
#define TRICKS_H

#include "global.h"

/* What an Enchanter or a Hexer has chosen happens now, once their walk is over. For traps.c. */
void Tricks_Do(void);

/* For every command that takes the place of an attack: whether gActiveUnit may do one now. Not after an attack, and not
   after another trick. */
s8 Trick_IsOffered(void);

/* It was chosen. Costs them their action, unless something makes it free (moment trick_cost). */
void Trick_Costs(void);

#endif
