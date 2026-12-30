/* Until 3e's code is merged. Its headers are here already. */

#include "deeds.h"
#include "mastery.h"
#include "run.h"

int Epithet_Count(struct Unit * unit)
{
    struct Mate * mate = Team_Mate(unit);

    return (mate->epithets[0] != 0) + (mate->epithets[1] != 0);
}

void Mastery_ClassChanged(struct Unit * unit, const struct ClassData * before)
{
}
