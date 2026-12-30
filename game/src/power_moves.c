/* How far class powers let someone go and shoot: the Wyvern Lord flies, the Sniper reaches further, the Paladin moves
   again after an attack. */

#include "powers.h"
#include "beasts.h"
#include "houses.h"
#include "charms.h"
#include "floor.h"
#include "relics.h"
#include "bm.h"
#include "bmarena.h"
#include "bmidoten.h"
#include "bmio.h"
#include "bmitem.h"
#include "bmmap.h"
#include "bmmind.h"
#include "bmtarget.h"
#include "bmudisp.h"
#include "eventinfo.h"
#include "mu.h"
#include "playerphase.h"
#include "uimenu.h"
#include "bmmenu.h"
#include "uiselecttarget.h"
#include "constants/terrains.h"

#define LEGEND_REACH 5 /* tiles, with any bow */
#define MOST_TARGETS 0x40
#define WIDEST 16 /* no arena is larger, the build checks it */

SCRATCH_DATA static struct Unit * sReacher = 0;
SCRATCH_DATA static s8 sFlight[TERRAIN_COUNT] = { 0 };
SCRATCH_DATA static u8 sWalk[WIDEST * WIDEST] = { 0 };
SCRATCH_DATA static u8 sOnFoot = 0;

void Old_GenerateUnitMovementMapExt(struct Unit * unit, s8 movement);
void Old_GenerateUnitCompleteAttackRange(struct Unit * unit);
void Old_GenerateUnitStandingReachRange(struct Unit * unit, int reach);
u8 Old_AttackCommandUsability(const struct MenuItemDef * def, int number);

/* ----------------------------------------------------------------------------------------------- flying */

/* Whoever of the team can let unit fly to a tile around them, from this number on, or NULL. RELICS.md, HOUSES.md */
static struct Unit * NextGiver(struct Unit * unit, int number)
{
    int i;

    for (i = number; Is_OurPerson(unit) && i <= TEAM_MOST; i++)
    {
        struct Unit * giver = GetUnit(i);

        if (Is_OnSand(giver) && giver->index != unit->index
            && ((Relic_Shares(giver) && Power_Newest(giver) == JOB_WYVERN_LORD) || giver == Bearer_Of(JOB_WYVERN_LORD)))
            return giver;
    }

    return NULL;
}

static bool FliesTo(struct Unit * unit, int x, int y)
{
    struct Unit * giver;

    if (Power_Own(unit, JOB_WYVERN_LORD))
        return TRUE;

    for (giver = NextGiver(unit, FACTION_BLUE + 1); giver != NULL; giver = NextGiver(unit, giver->index + 1))
        if (ABS(giver->xPos - x) <= 1 && ABS(giver->yPos - y) <= 1)
            return TRUE;

    return FALSE;
}

bool Power_Flies(struct Unit * unit)
{
    return !sOnFoot && (Power_Own(unit, JOB_WYVERN_LORD) || NextGiver(unit, FACTION_BLUE + 1) != NULL);
}

/* The original's flight stops at pillars. The wall around the arena is of the same kind, but there is nothing behind
   it, and nobody lands on either. */
const s8 * Flight_Costs(struct Unit * unit)
{
    int i;

    if (Beast_Floats(unit) && !sOnFoot && !Power_Flies(unit))
        return GetClassData(JOB_WYVERN_LORD)->pMovCostTable[0]; /* the original's own flight: pits, but no walls */

    if (!Power_Flies(unit))
        return unit->pClassData->pMovCostTable[0]; /* no arena has weather */

    for (i = 0; i < TERRAIN_COUNT; i++)
        sFlight[i] = 1;

    sFlight[0] = -1;

    return sFlight;
}

/* Where the player can send them. The game draws the blue tiles from it and works out the way there by itself. */
void Flight_Shows(struct Unit * unit, s8 movement)
{
    const s8 * lands = GetClassData(JOB_BLADE)->pMovCostTable[0];
    int x, y;

    if (!Power_Flies(unit))
    {
        Old_GenerateUnitMovementMapExt(unit, movement);

        for (y = 0; y < gBmMapSize.y && Beast_Floats(unit); y++)
            for (x = 0; x < gBmMapSize.x; x++)
                if (lands[gBmMapTerrain[y][x]] < 0)
                    gBmMapMovement[y][x] = 0xFF;

        return;
    }

    sOnFoot = TRUE;
    Old_GenerateUnitMovementMapExt(unit, movement);
    sOnFoot = FALSE;

    for (y = 0; y < gBmMapSize.y; y++)
        for (x = 0; x < gBmMapSize.x; x++)
            sWalk[y * WIDEST + x] = gBmMapMovement[y][x];

    Old_GenerateUnitMovementMapExt(unit, movement);

    for (y = 0; y < gBmMapSize.y; y++)
        for (x = 0; x < gBmMapSize.x; x++)
        {
            if (!FliesTo(unit, x, y))
                gBmMapMovement[y][x] = sWalk[y * WIDEST + x];
            else if (lands[gBmMapTerrain[y][x]] < 0)
                gBmMapMovement[y][x] = 0xFF;
        }
}

/* ---------------------------------------------------------------------------------------------- shooting */

void Reach_Of(struct Unit * unit)
{
    sReacher = unit;
}

/* Further by how much. Shared, the tile more goes for any weapon. */
static int Further(struct Unit * unit, int item)
{
    if (unit != NULL && Beast_Further(unit, item) != 0)
        return Beast_Further(unit, item);

    if (unit == NULL || !(GetItemAttributes(item) & IA_WEAPON) || !Power_Has(unit, JOB_SNIPER))
        return 0;

    if (GetItemType(item) != ITYPE_BOW)
        return Power_Own(unit, JOB_SNIPER) ? 0 : 1;

    if (!Power_IsLegend(unit, JOB_SNIPER))
        return 1;

    return LEGEND_REACH - (GetItemData(ITEM_INDEX(item))->encodedRange & 0xF);
}

int Reach_Most(int item)
{
    return (GetItemData(ITEM_INDEX(item))->encodedRange & 0xF) + Further(sReacher, item);
}

s8 Reach_Covers(int item, int range)
{
    return GetItemMinRange(item) <= range && range <= Reach_Most(item);
}

/* A legendary Sniper with a bow at hand */
static bool ShootsFar(struct Unit * unit)
{
    int i;

    if (!Power_IsLegend(unit, JOB_SNIPER))
        return FALSE;

    for (i = 0; i < UNIT_ITEM_COUNT && unit->items[i] != 0; i++)
        if (GetItemType(unit->items[i]) == ITYPE_BOW && CanUnitUseWeapon(unit, unit->items[i]))
            return TRUE;

    return FALSE;
}

/* As the game's tiles in reach are drawn: a bit for each distance. Of one weapon, or with slot -1 of all they can use. */
int Reach_Bits(struct Unit * unit, int slot)
{
    int i, bits = 0;

    for (i = 0; i < UNIT_ITEM_COUNT && unit->items[i] != 0; i++)
    {
        int item = unit->items[i];

        if (slot >= 0 ? slot != i : !CanUnitUseWeapon(unit, item))
            continue;

        bits |= GetItemReachBits(item);

        if (Beast_Further(unit, item) != 0)
        {
            static CONST_DATA u16 upTo[] = {
                0, REACH_RANGE1, REACH_RANGE1 | REACH_RANGE2, REACH_RANGE1 | REACH_RANGE2 | REACH_RANGE3,
                REACH_RANGE1 | REACH_TO10, /* drawn as one to four */
            };

            bits |= upTo[(GetItemData(ITEM_INDEX(item))->encodedRange & 0xF) + Beast_Further(unit, item)];
        }
        else if (Further(unit, item) != 0)
            bits |= (GetItemData(ITEM_INDEX(item))->encodedRange & 0xF) == 1 ? REACH_RANGE2 : REACH_RANGE3;
    }

    return bits;
}

void Reach_FromEverywhere(struct Unit * unit)
{
    bool far = ShootsFar(unit);
    int x, y;

    /* Before the original, which leaves with another map to work on */
    for (y = 0; y < gBmMapSize.y && far; y++)
        for (x = 0; x < gBmMapSize.x; x++)
            if (gBmMapMovement[y][x] <= MAP_MOVEMENT_MAX && gBmMapUnit[y][x] == 0 && gBmMapOther[y][x] == 0)
                MapAddInBoundedRange(x, y, 2, LEGEND_REACH);

    Old_GenerateUnitCompleteAttackRange(unit);
}

void Reach_FromHere(struct Unit * unit, int reach)
{
    if (ShootsFar(unit) && (reach & REACH_RANGE2))
        MapAddInBoundedRange(unit->xPos, unit->yPos, reach & REACH_RANGE1 ? 1 : 2, LEGEND_REACH);
    else
        Old_GenerateUnitStandingReachRange(unit, reach);
}

/* ----------------------------------------------------------------------------------------------- riding on */

/* An Assassin has earned another turn. Before anyone else goes on, because gActiveUnit is somebody else after that. */
void Again_GoesOn(struct GoesOn * ask)
{
    if (Power_GoesAgain()) /* the player picks whom to move next, as after an encore */
        ask->isOver = TRUE;
}

void Ride_GoesOn(struct GoesOn * ask)
{
    if (ask->goesOn || ask->isOver)
        return;

    if (gActionData.unitActionType != UNIT_ACTION_COMBAT || !Is_OurPerson(gActiveUnit) || !Is_OnSand(gActiveUnit)
        || (gActiveUnit->state & (US_HAS_MOVED | US_BIT16)) || !Power_Has(gActiveUnit, JOB_PALADIN))
        return;

    /* Their full distance, however far they came. Half of it for whoever added the class later */
    gActionData.moveCount = Power_IsSmall(gActiveUnit, JOB_PALADIN) ? (UNIT_MOV(gActiveUnit) + 1) / 2 : 0;

    if (!CanUnitMove())
        return;

    gPowers.rodeFrom = Power_IsLegend(gActiveUnit, JOB_PALADIN) ? gActionData.targetIndex : 0;

    BmMapFill(gBmMapRange, 0);
    UnitBeginCantoAction(gActiveUnit);
    gActiveUnit->state |= US_HAS_MOVED;
    gActiveUnit->state &= ~US_UNSELECTABLE;
    EndAllMus();
    StartMu(gActiveUnit);
    SetAutoMuDefaultFacing();
    Proc_Goto(ask->proc, 1);
    ask->goesOn = TRUE;
}

static bool HasSecondAttack(void)
{
    return gPowers.rodeFrom != 0 && (gActiveUnit->state & (US_HAS_MOVED | US_HAS_MOVED_AI)) && Power_IsLegend(gActiveUnit, JOB_PALADIN);
}

void Power_RidesPast(struct Unit * unit)
{
    u8 found[MOST_TARGETS];
    int i, count = 0;

    if (unit != gActiveUnit || !HasSecondAttack())
        return;

    for (i = 0; i < GetSelectTargetCount() && count < MOST_TARGETS; i++)
        if (GetTarget(i)->uid != 0 && (u8) GetTarget(i)->uid != gPowers.rodeFrom)
            found[count++] = GetTarget(i)->uid;

    InitTargets(unit->xPos, unit->yPos);

    for (i = 0; i < count; i++)
    {
        struct Unit * rival = GetUnit(found[i]);
        AddTarget(rival->xPos, rival->yPos, rival->index, 0);
    }
}

u8 Ride_CanAttack(const struct MenuItemDef * def, int number)
{
    u8 can;

    if (!HasSecondAttack())
        return Old_AttackCommandUsability(def, number);

    /* The game hides it from whoever moves for a second time. The list still has to know that they do. */
    gActiveUnit->state &= ~US_HAS_MOVED;
    gActiveUnit->state |= US_HAS_MOVED_AI;
    can = Old_AttackCommandUsability(def, number);
    gActiveUnit->state &= ~US_HAS_MOVED_AI;
    gActiveUnit->state |= US_HAS_MOVED;

    return can;
}
