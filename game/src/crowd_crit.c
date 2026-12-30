/* The sure critical: a command below Attack, which offers only rivals who are off balance. It is Attack in
   everything else, and is paid for when the blow falls (Crowd_SeesStrike). */

#include "charms.h"
#include "crowd.h"
#include "classes.h"
#include "weapons.h"
#include "uimenu.h"
#include "uiselecttarget.h"
#include "bmitem.h"
#include "bmmenu.h"
#include "bmtarget.h"
#include "menu_def.h"

void Old_MakeTargetListForWeapon(struct Unit * unit, int item);
struct MenuProc * Old_StartSemiCenteredOrphanMenu(const struct MenuDef * def, int subject, int left, int right);

#define MOST_TARGETS 50

static bool IsOffBalance(struct Unit * unit)
{
    return unit != NULL && UNIT_FACTION(unit) == FACTION_RED && Fighter_Of(unit)->offBalance;
}

void Crit_ListTargets(struct Unit * unit, int item)
{
    u8 found[MOST_TARGETS];
    int i, count = 0;

    Reach_Of(unit);
    Old_MakeTargetListForWeapon(unit, item);
    Reach_Of(NULL);
    Power_RidesPast(unit); /* a Paladin's second attack isn't for the same rival */
    Smoke_HidesTargets(unit, item);

    if (!gCrowd.sureCrit)
        return;

    for (i = 0; i < GetSelectTargetCount() && count < MOST_TARGETS; i++)
    {
        if (GetTarget(i)->uid != 0 && IsOffBalance(GetUnit(GetTarget(i)->uid)))
            found[count++] = GetTarget(i)->uid;
    }

    InitTargets(unit->xPos, unit->yPos);

    for (i = 0; i < count; i++)
    {
        struct Unit * rival = GetUnit(found[i]);
        AddTarget(rival->xPos, rival->yPos, rival->index, 0);
    }
}

/* Back at the first menu, nothing has been decided. */
struct MenuProc * Crit_OpenMenu(const struct MenuDef * def, int subject, int left, int right)
{
    if (def == &gUnitActionMenuDef)
        gCrowd.sureCrit = gArms.allIn = FALSE;

    return Old_StartSemiCenteredOrphanMenu(def, subject, left, right);
}

static bool AnyoneInReach(void)
{
    bool found = FALSE;
    int i;

    gCrowd.sureCrit = TRUE; /* so that the list has only those off balance */

    for (i = 0; i < UNIT_ITEM_COUNT && gActiveUnit->items[i] != 0 && !found; i++)
    {
        int item = gActiveUnit->items[i];

        if ((GetItemAttributes(item) & IA_WEAPON) && CanUnitUseWeaponNow(gActiveUnit, item))
        {
            MakeTargetListForWeapon(gActiveUnit, item);
            found = GetSelectTargetCount() != 0;
        }
    }

    gCrowd.sureCrit = FALSE;
    return found;
}

static u8 Crit_IsAvailable(const struct MenuItemDef * def, int number)
{
    if ((gActiveUnit->state & US_HAS_MOVED) || !AnyoneInReach())
        return MENU_NOTSHOWN;

    return Crowd_Affords(ROAR_CRIT_COSTS) ? MENU_ENABLED : MENU_DISABLED;
}

static u8 Crit_Chosen(struct MenuProc * menu, struct MenuItemProc * item)
{
    if (item->availability == MENU_DISABLED)
    {
        MenuFrozenHelpBox(menu, MSG_SURE_CRIT_POOR);
        return MENU_ACT_SND6B;
    }

    gCrowd.sureCrit = TRUE;
    return UnitActionMenu_Attack(menu, item);
}

void Crit_ChangesBlow(struct Blow * blow)
{
    if (!gCrowd.sureCrit || blow->from->unit.index != gActiveUnit->index)
        return;
    if (blow->to->unit.index == 0 || !IsOffBalance(GetUnit(blow->to->unit.index)))
        return;

    blow->crit = 100;
    blow->alwaysHits = TRUE;
    blow->paidCrit = TRUE;
}

CONST_DATA struct MenuItemDef gSureCritCommand = {
    .name = " Sure crit",
    .helpMsgId = MSG_SURE_CRIT_HELP,
    .isAvailable = Crit_IsAvailable,
    .onSelected = Crit_Chosen,
};
