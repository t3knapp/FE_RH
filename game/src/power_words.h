#ifndef POWER_WORDS_H
#define POWER_WORDS_H

#include "roar.h"

/* Two lines about what a class's power or trick does, on the page that is open. */
void Power_Say(int job, bool asLegend);

/* The same for whoever adds the class at level 6. Four powers are smaller then: Power_IsSmall */
void Power_SayAsSecond(int job);

#endif
