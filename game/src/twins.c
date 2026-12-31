/* The Twins: down one, and they get up again as our next turn begins, unless the other goes down too. One who goes down
   on the rivals' turn stays there for the whole of our next one. bosses.h */

#include "bosses.h"
#include "builds.h"
#include "classes.h"
#include "floor.h"
#include "loot.h"
#include "powers.h"
#include "road.h"
#include "rules.h"
#include "weapons.h"
#include "bm.h"
#include "bmitem.h"
#include "bmmap.h"
#include "bmudisp.h"
#include "soundwrapper.h"
#include "constants/songs.h"

#define TWINS 2

struct Twin
{
    u8 unit; /* 0: this bout has none */
    u8 wasDown : 1; /* before this fall */
    u8 isDown : 1;  /* and gets up again */
    u8 isLate : 1;  /* went down on the rivals' own turn, so not before our turn after the next */
    u16 weapon; /* as it fell on the sand, or 0 if they had none left to lose */
    u8 x, y;    /* where it lies */
};

RUN_DATA static struct Twin sTwins[TWINS] = { 0 };

bool Twin_Is(int person)
{
    return person == PID_CASTOR || person == PID_POL;
}

static struct Twin * TwinOf(struct Unit * unit)
{
    int i;

    for (i = 0; i < TWINS; i++)
        if (sTwins[i].unit != 0 && sTwins[i].unit == (u8) unit->index)
            return &sTwins[i];

    return NULL;
}

bool Twins_DownPays(struct Unit * unit)
{
    struct Twin * twin = TwinOf(unit);

    return twin == NULL || !twin->wasDown;
}

void Twins_BoutBegins(void * nothing)
{
    int id, found = 0;

    CpuFill16(0, sTwins, sizeof(sTwins));

    for (id = FACTION_RED + 1; id <= FACTION_RED + MOST_FIGHTERS; id++)
    {
        struct Unit * unit = GetUnit(id);

        if (UNIT_IS_VALID(unit) && Twin_Is(unit->pCharacterData->number) && found < TWINS)
            sTwins[found++].unit = id;
    }
}

/* They keep the item in hand meanwhile. If the one on the sand is gone, it only stands for the bare fists that the
   game has no idea of: that is how everyone disarmed fights. */
static void LosesWeapon(struct Twin * twin, struct Unit * unit)
{
    int i;

    twin->weapon = 0;

    if (Fighter_Of(unit)->disarmed)
        return;

    if (!Sand_DropBeside(unit->xPos, unit->yPos, Weapon_AsLoot(unit->items[0]), FROM_FALLEN, 0))
        return;

    for (i = 0; i < MOST_SAND; i++)
        if (gSand[i].item == Weapon_AsLoot(unit->items[0]) && RECT_DISTANCE(gSand[i].x, gSand[i].y, unit->xPos, unit->yPos) <= 2)
        {
            twin->weapon = gSand[i].item;
            twin->x = gSand[i].x;
            twin->y = gSand[i].y;
        }
}

/* Before the crowd and the captains hear of it: whoever is spared here doesn't kneel */
void Twins_SeeFall(struct Fall * fall)
{
    struct Twin * twin = TwinOf(fall->unit);
    struct Twin * other;

    if (twin == NULL)
        return;

    other = &sTwins[twin == sTwins];

    if (other->unit != 0 && Is_OnSand(GetUnit(other->unit)))
    {
        twin->isDown = TRUE;
        twin->isLate = gPlaySt.faction == FACTION_RED;
        fall->spared = TRUE;
        LosesWeapon(twin, fall->unit);
        News_Say(fall->unit, twin->isLate ? MSG_TWIN_DOWN_LATE : MSG_TWIN_DOWN, 0);
        return;
    }

    if (other->isDown)
    {
        other->isDown = FALSE;
        UnitKill(GetUnit(other->unit));
    }
}

/* Behind the crowd, who pays for the first time only */
void Twins_CountFall(struct Fall * fall)
{
    struct Twin * twin = TwinOf(fall->unit);

    if (twin != NULL)
        twin->wasDown = TRUE;
}

static void GetsUp(struct Twin * twin)
{
    struct Unit * unit = GetUnit(twin->unit);
    struct OnSand * thing = twin->weapon != 0 ? Sand_At(twin->x, twin->y) : NULL;
    int x = unit->xPos;
    int y = unit->yPos;
    bool armed = FALSE;

    if (!Floor_FreeNear(&x, &y))
        return;

    if (thing != NULL && thing->item == twin->weapon)
    {
        thing->item = 0;
        armed = TRUE;
    }

    twin->isDown = FALSE;
    unit->curHP = unit->maxHP;
    unit->xPos = x;
    unit->yPos = y;
    unit->state &= ~(US_HIDDEN | US_NOT_DEPLOYED | US_UNSELECTABLE);
    CpuFill16(0, Fighter_Of(unit), sizeof(struct Fighter));
    Fighter_Of(unit)->disarmed = !armed;
    RefreshEntityBmMaps();
    RefreshUnitSprites();
    News_Say(unit, armed ? MSG_TWIN_RISES : MSG_TWIN_RISES_UNARMED, 0);
}

void Twins_SideBegins(u8 * side)
{
    int i;

    if (*side != FACTION_BLUE)
        return;

    for (i = 0; i < TWINS; i++)
    {
        if (sTwins[i].isLate)
            sTwins[i].isLate = FALSE;
        else if (sTwins[i].isDown)
            GetsUp(&sTwins[i]);
    }
}

void Twins_HaveMore(u8 * more)
{
    int i;

    /* whoever is down gets up as long as the other stands */
    for (i = 0; i < TWINS; i++)
        if (sTwins[i].isDown && GetUnit(sTwins[!i].unit)->curHP != 0)
            *more = TRUE;
}

void Twins_Muster(struct Muster * muster)
{
    if (muster->stop.boss != BOSS_TWINS)
        return;

    muster->count = TWINS;
    Road_FillBoss(muster, 0, PID_CASTOR, JOB_SPEAR, ITEM_LANCE_STEEL, 10);
    Road_FillBoss(muster, 1, PID_POL, JOB_CRUSHER, ITEM_AXE_STEEL, 11);
}
