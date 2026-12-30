/* A Thief may fight with a weapon that their class has no pose for, and no beast can be drawn spitting. The battle
   screen would have nothing to draw, or wait forever, so such a fight is shown on the map. */

#include "beasts.h"
#include "anime.h"
#include "bmbattle.h"
#include "bmitem.h"

#define NO_POSE 0xFFFF

int Old_sub_8055BC4(void);

static bool HasPose(struct BattleUnit * bu)
{
    u32 pose;

    return (bu->unit.index & 0x3F) == 0 || bu->unit.pClassData == NULL || bu->weaponBefore == 0
        || GetBattleAnimationId(&bu->unit, bu->unit.pClassData->pBattleAnimDef, bu->weaponBefore, &pose) != NO_POSE;
}

/* Claws from further away than claws reach */
static bool Spits(struct BattleUnit * bu)
{
    return Beast_Further(&bu->unit, bu->weaponBefore) != 0
        && gBattleStats.range > (GetItemData(ITEM_INDEX(bu->weaponBefore))->encodedRange & 0xF);
}

int Look_IsBattle(void)
{
    if (Spits(&gBattleActor) || Spits(&gBattleTarget) || !HasPose(&gBattleActor) || !HasPose(&gBattleTarget))
        return FALSE;

    return Old_sub_8055BC4();
}
