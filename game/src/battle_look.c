/* A Thief may fight with a weapon that their class has no pose for. The battle screen would have nothing to draw, so
   such a fight is shown on the map. */

#include "roar.h"
#include "anime.h"
#include "bmbattle.h"

#define NO_POSE 0xFFFF

int Old_sub_8055BC4(void);

static bool HasPose(struct BattleUnit * bu)
{
    u32 pose;

    return (bu->unit.index & 0x3F) == 0 || bu->unit.pClassData == NULL || bu->weaponBefore == 0
        || GetBattleAnimationId(&bu->unit, bu->unit.pClassData->pBattleAnimDef, bu->weaponBefore, &pose) != NO_POSE;
}

int Look_IsBattle(void)
{
    if (!HasPose(&gBattleActor) || !HasPose(&gBattleTarget))
        return FALSE;

    return Old_sub_8055BC4();
}
