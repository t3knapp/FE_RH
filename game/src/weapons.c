/* What weapons do beyond their numbers. docs/arena/PACKS.md has the rules, trouble.h what a trouble does. */

#include "weapons.h"
#include "bosses.h"
#include "crowdpleaser.h"
#include "builds.h"
#include "relics.h"
#include "quirks.h"
#include "charms.h"
#include "trouble.h"
#include "crowd.h"
#include "loot.h"
#include "bmitem.h"
#include "bmmap.h"
#include "bmmind.h"
#include "bmphase.h"
#include "uimenu.h"
#include "bmmenu.h"
#include "bmtarget.h"
#include "uiselecttarget.h"
#include "ekrbattle.h"
#include "mapanim.h"

#define DEVIL_COSTS 3
#define DEVIL_COSTS_ROAR 1 /* for the Crowdpleaser */
#define FALLEN_ADDS 2 /* to Headstone and Dirge, for each who fell, */
#define FALLEN_MOST 3 /* up to so many */
#define SLOWED_TURNS 1
#define LOOTED_IRON_USES 10
#define HALF_OF(n) (((n) + 1) / 2)

RUN_DATA struct Arms gArms = { 0 };
SCRATCH_DATA static u8 sOwed[2] = { 0 }; /* ours, theirs: health that this action costs, and hasn't yet */

void Old_RegisterMapHpChangeAnim(int actor, int damage);
void Old_ParseBattleHitToBanimCmd(void);
u8 Old_WeaponSelectMenu_IsAvailable(const struct MenuItemDef * def, int number);
void Old_ExecRestore(ProcPtr proc);
void Old_SetStaffUseAction(struct Unit * unit);
int Old_GetUnitItemHealAmount(struct Unit * unit, int item);
void Old_ExecStatusStaff(ProcPtr proc);
void ExecStandardHeal(ProcPtr proc);
void ForEachAdjacentUnit(int x, int y, void (*tell)(struct Unit *));
void DoUseHealStaff(struct Unit * unit, void (*list)(struct Unit *));

/* ------------------------------------------------------------------------------------------- the numbers */

/* Attack, for a fight and for the lists alike. Against what a weapon is made for it counts twice, not three times. The
   Rapier still does three. */
void Weapons_Attack(struct BattleUnit * bu, struct BattleUnit * other)
{
    int might = GetItemMight(bu->weapon) + bu->wTriangleDmgBonus;

    if (IsItemEffectiveAgainst(bu->weapon, &other->unit))
        might *= ITEM_INDEX(bu->weapon) == ITEM_SWORD_RAPIER ? 3 : 2;

    bu->battleAttack = bu->unit.pow + might;
}

/* What a strike does to both, beyond the original's odds: no luck in it. */
void Weapons_Hit(struct BattleUnit * from, struct BattleUnit * to)
{
    s8 landed = !(gBattleHitIterator->attributes & BATTLE_HIT_ATTR_MISS);

    if (landed)
    {
        if (gBattleStats.damage > to->unit.curHP)
            gBattleStats.damage = to->unit.curHP;

        to->unit.curHP -= gBattleStats.damage;

        if (GetItemWeaponEffect(from->weapon) == WPN_EFFECT_HPDRAIN && !Bar_Covers(&from->unit))
        {
            from->unit.curHP += HALF_OF(gBattleStats.damage);

            if (from->unit.curHP > from->unit.maxHP)
                from->unit.curHP = from->unit.maxHP;

            gBattleHitIterator->attributes |= BATTLE_HIT_ATTR_HPSTEAL;
        }
    }

    gBattleHitIterator->hpChange = gBattleStats.damage;

    if ((landed || (from->weaponAttributes & (IA_UNCOUNTERABLE | IA_MAGIC))) && !Quirk_Is(&from->unit, PID_TULLY))
    {
        from->weapon = GetItemAfterUse(from->weapon);

        if (from->weapon == 0)
            from->weaponBroke = TRUE;
    }
}

/* The screens think that who drains gets all of it. On the map: */
void Weapons_MapHealth(int actor, int damage)
{
    if (damage < 0 && (gManimSt.hitAttributes & BATTLE_HIT_ATTR_HPSTEAL))
        damage = -HALF_OF(-damage);

    Old_RegisterMapHpChangeAnim(actor, damage);
}

/* and in a battle scene, where each side has a list of the health it will show. */
void Weapons_SceneHealth(void)
{
    struct BattleHit * hit;
    int at[2] = { 0, 0 }; /* left, right: how far each list is */

    Old_ParseBattleHitToBanimCmd();

    if (gEkrDistanceType == EKR_DISTANCE_PROMOTION || (gBattleStats.config & BATTLE_CONFIG_REFRESH))
        return;

    for (hit = gBattleHitArray; !(hit->info & BATTLE_HIT_INFO_END); hit++)
    {
        int back = (hit->info & BATTLE_HIT_INFO_RETALIATION) != 0;
        int from = gBanimPositionIsEnemy[POS_L] == back ? POS_L : POS_R;
        int health, most;

        if (hit->attributes & BATTLE_HIT_ATTR_MISS)
            continue;

        health = gEfxHpLut[at[!from] * 2 + !from] - hit->hpChange;
        at[!from]++;
        gEfxHpLut[at[!from] * 2 + !from] = health < 0 ? 0 : health;

        if (!(hit->attributes & BATTLE_HIT_ATTR_HPSTEAL))
            continue;

        most = gBanimMaxHP[from];
        health = gEfxHpLut[at[from] * 2 + from] + HALF_OF(hit->hpChange);
        at[from]++;
        gEfxHpLut[at[from] * 2 + from] = health > most ? most : health;
    }
}

void Weapons_ChangeBlow(struct Blow * blow)
{
    switch (ITEM_INDEX(blow->from->weaponBefore))
    {
    case ITEM_HEADSTONE:
    case ITEM_DIRGE:
        blow->damage += gArms.fallen * FALLEN_ADDS;
        break;
    }
}

/* ------------------------------------------------------------------------------------------- what follows */

struct Leaves
{
    u8 item, trouble;
};

static CONST_DATA struct Leaves sLeaves[] = {
    { ITEM_RUST, TROUBLE_CRACKED },
    { ITEM_WEIGHTED_NET, TROUBLE_HELD },
    { ITEM_MATADOR, TROUBLE_LURED },
    { ITEM_SALT_LANCE, TROUBLE_BLINDED },
    { ITEM_FLASH, TROUBLE_BLINDED },
    { ITEM_TORCH_AXE, TROUBLE_BURNING },
    { ITEM_FIRE_ARROWS, TROUBLE_BURNING },
    { ITEM_FROSTBITE, TROUBLE_FROZEN },
};

int Weapon_Trouble(int item)
{
    int i;

    for (i = 0; i < ARRAY_COUNT(sLeaves); i++)
        if (sLeaves[i].item == ITEM_INDEX(item))
            return sLeaves[i].trouble;

    return -1;
}

static s8 IsShowOff(int item)
{
    switch (item)
    {
    case ITEM_PEACOCK_SWORD:
    case ITEM_PARADE_LANCE:
    case ITEM_GILDED_AXE:
    case ITEM_RIBBON_BOW:
    case ITEM_FIREWORKS:
        return TRUE;
    }

    return FALSE;
}

static s8 Slows(int item)
{
    return item == ITEM_SWORD_ZANBATO || item == ITEM_LANCE_HORSESLAYER || item == ITEM_AXE_HALBERD;
}

/* A swing costs health, landed or not. Never the last point, however many swings there were. */
void Weapons_SeeSwing(struct Strike * strike)
{
    u8 * owed = &sOwed[UNIT_FACTION(strike->from) == FACTION_RED];
    int costs = Bar_Covers(strike->from) ? DEVIL_COSTS_ROAR : DEVIL_COSTS;

    if (GetItemWeaponEffect(strike->item) != WPN_EFFECT_DEVIL)
        return;

    if (costs > strike->from->curHP - 1 - *owed)
        costs = strike->from->curHP - 1 - *owed;

    if (costs > 0)
    {
        *owed += costs;
        Harm_Later(strike->from, NULL, costs, HARM_PRICE);
    }
}

/* Harm_Later has taken it by now */
void Weapons_Paid(ProcPtr proc)
{
    sOwed[0] = sOwed[1] = 0;
}

/* A Show-Off pays for the first one felled in a turn */
s8 Weapon_ShowsOff(struct Strike * strike)
{
    return IsShowOff(strike->item) && strike->felled && !strike->hittingBack && !strike->paidCrit && !gArms.showedOff
        && UNIT_FACTION(strike->from) == FACTION_BLUE && Twins_DownPays(strike->to);
}

void Weapons_SeeStrike(struct Strike * strike)
{
    if (!strike->landed)
        return;

    if (Weapon_Trouble(strike->item) >= 0)
        Trouble_Give(strike->to, Weapon_Trouble(strike->item), strike->from);

    /* Hit in a turn of their own, that one doesn't count */
    if (Slows(strike->item))
        Fighter_Of(strike->to)->slowed = SLOWED_TURNS + (gPlaySt.faction == UNIT_FACTION(strike->to));

    if (Weapon_ShowsOff(strike))
    {
        gArms.showedOff = TRUE;
        Crowd_Cheer(1);
    }
}

void Weapons_ShortenSteps(struct Steps * steps)
{
    struct Fighter * fighter = Fighter_Of(steps->unit);

    if (!fighter->slowed)
        return;

    if (fighter->pinned == PINNED_FAST)
        steps->movement = 0;
    else
        steps->movement = fighter->pinned ? steps->movement / 2 : HALF_OF(steps->movement);
}

void Weapons_CountFallen(struct Fall * fall)
{
    if (gArms.fallen < FALLEN_MOST)
        gArms.fallen++;
}

void Weapons_BoutBegins(void)
{
    gArms.showedOff = gArms.froze = gArms.allIn = gArms.gaveAll = FALSE;
    gArms.fallen = 0;
    sOwed[0] = sOwed[1] = 0;
    gArms.chained[0] = gArms.chained[1] = 0;
}

/* The other side's turn is over */
void Weapons_SideBegins(u8 * side)
{
    int other = *side == FACTION_BLUE ? FACTION_RED : FACTION_BLUE;
    int i;

    for (i = other + 1; i < other + 0x40; i++)
    {
        struct Unit * unit = GetUnit(i);

        if (unit == NULL || !UNIT_IS_VALID(unit))
            continue;

        if (Fighter_Of(unit)->slowed)
            Fighter_Of(unit)->slowed--;
        if (!Fighter_Of(unit)->slowed)
            Fighter_Of(unit)->pinned = 0;
        if (Fighter_Of(unit)->solid)
            Fighter_Of(unit)->solid--;
    }

    gArms.allIn = FALSE;

    if (*side == FACTION_BLUE)
    {
        gArms.showedOff = gArms.froze = FALSE;
        gArms.chained[0] = gArms.chained[1] = 0;
    }
}

/* -------------------------------------------------------------------------------------------- knocked loose */

int Weapon_AsLoot(int item)
{
    switch (ITEM_INDEX(item))
    {
    case ITEM_SWORD_IRON:
    case ITEM_LANCE_IRON:
    case ITEM_AXE_IRON:
    case ITEM_BOW_IRON:
        if (GetItemUses(item) > LOOTED_IRON_USES)
            return ITEM_INDEX(item) | LOOTED_IRON_USES << 8;
    }

    return item;
}

s8 Weapon_KnockLoose(struct Unit * unit)
{
    int slot = GetUnitEquippedWeaponSlot(unit);

    if (UNIT_FACTION(unit) != FACTION_RED || unit->curHP == 0 || Captain_Is(unit) || Fighter_Of(unit)->disarmed || slot < 0
        || Relic_Is(unit->items[slot]))
        return FALSE;

    if (!Sand_DropBeside(unit->xPos, unit->yPos, Weapon_AsLoot(unit->items[slot]), FROM_FALLEN, 0))
        return FALSE;

    EquipUnitItemSlot(unit, slot);
    Fighter_Of(unit)->disarmed = TRUE;
    News_Say(unit, MSG_KNOCKED_LOOSE, 0);
    return TRUE;
}

void Weapon_LoseStandIn(struct Unit * unit)
{
    int i;

    for (i = 0; i < UNIT_ITEM_COUNT; i++)
        if (GetItemAttributes(unit->items[i]) & IA_WEAPON)
        {
            UnitRemoveItem(unit, i);
            return;
        }
}

/* ---------------------------------------------------------------------------------------- one weapon only */

int Weapon_Only(void)
{
    return gArms.allIn ? ITEM_LIGHT_IVALDI : 0;
}

u8 Weapons_IsListed(const struct MenuItemDef * def, int number)
{
    if (Weapon_Only() != 0 && ITEM_INDEX(gActiveUnit->items[number]) != Weapon_Only())
        return MENU_NOTSHOWN;

    return Old_WeaponSelectMenu_IsAvailable(def, number);
}

/* ------------------------------------------------------------------------------------------------- staves */

/* Restore ends every trouble, and Latona heals like Mend: whoever is beside them. */
static void AddTroubled(struct Unit * unit)
{
    if (AreUnitsAllied(gSubjectUnit->index, unit->index) && !(unit->state & US_RESCUED) && Trouble_Count(unit) != 0)
        AddTarget(unit->xPos, unit->yPos, unit->index, 0);
}

void Weapons_ListTroubled(struct Unit * unit)
{
    gSubjectUnit = unit;
    Charm_ForEachBeside(unit, AddTroubled);
}

void Weapons_Restore(ProcPtr proc)
{
    Trouble_EndAll(GetUnit(gActionData.targetIndex));
    Old_ExecRestore(proc);
}

void Weapons_ListForLatona(struct Unit * unit)
{
    MakeTargetListForAdjacentHeal(unit);
}

/* Latona has no choice of whom to heal in the original, and comes here at once, with a unit. A choice comes without. */
void Weapons_UseStaff(struct Unit * unit)
{
    if (unit != NULL && ITEM_INDEX(unit->items[gActionData.itemSlotIndex]) == ITEM_STAFF_LATONA)
        DoUseHealStaff(unit, MakeTargetListForAdjacentHeal);
    else
        Old_SetStaffUseAction(unit);
}

void Weapons_LatonaHeals(ProcPtr proc)
{
    ExecStandardHeal(proc);
}

int Weapons_HealAmount(struct Unit * unit, int item)
{
    return Old_GetUnitItemHealAmount(unit, ITEM_INDEX(item) == ITEM_STAFF_LATONA ? ITEM_STAFF_MEND : item);
}

/* The original's Sleep staff, but what it leaves is ours. */
void Weapons_StatusStaff(ProcPtr proc)
{
    Old_ExecStatusStaff(proc);

    if (ITEM_INDEX(gBattleActor.weaponBefore) == ITEM_STAFF_SLEEP && gBattleTarget.statusOut == UNIT_STATUS_SLEEP)
    {
        gBattleTarget.statusOut = -1;
        Trouble_Give(GetUnit(gActionData.targetIndex), TROUBLE_HELD, GetUnit(gActionData.subjectIndex));
    }
}
