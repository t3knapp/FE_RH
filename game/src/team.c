/* The team between bouts, and the rack. The noble is always the first. */

#include "run.h"
#include "beasts.h"
#include "fight.h"
#include "gear.h"
#include "houses.h"
#include "bmitem.h"

void Day_ClearSand(void);

struct Unit * Team_Get(int place)
{
    return place >= 0 && place < gRun.size ? GetUnit(FACTION_BLUE + 1 + place) : NULL;
}

struct Mate * Team_Mate(struct Unit * unit)
{
    return &gRun.mates[unit->index - 1];
}

bool Team_Has(int person)
{
    int i;

    for (i = 0; i < gRun.size; i++)
        if (Team_Get(i)->pCharacterData->number == person)
            return TRUE;

    return FALSE;
}

struct Unit * Team_Add(int person, int job)
{
    struct Spawn spawn;
    const struct ClassData * data = GetClassData(job);
    struct Unit * unit;

    if (gRun.size >= TEAM_MOST)
        return NULL;

    CpuFill16(0, &spawn, sizeof(spawn));
    spawn.faction = FACTION_BLUE;
    spawn.person = person;
    spawn.job = job;
    spawn.level = 1;
    spawn.stats[0] = data->baseHP;
    spawn.stats[1] = data->basePow;
    spawn.stats[2] = data->baseSkl;
    spawn.stats[3] = data->baseSpd;
    spawn.stats[4] = data->baseDef;
    spawn.stats[5] = data->baseRes;

    unit = Bout_Spawn(&spawn);
    unit->state = US_HIDDEN | US_NOT_DEPLOYED;
    CpuFill16(0, &gRun.mates[gRun.size], sizeof(struct Mate));
    gRun.mates[gRun.size].start = job;
    gRun.size++;

    if (Is_Beast(unit))
        Beast_Arm(unit, TIER_COMMON);

    return unit;
}

void Team_Remove(struct Unit * unit)
{
    int place = unit->index - 1;

    if (place == 0)
        return;

    for (; place < gRun.size - 1; place++)
    {
        CopyUnit(Team_Get(place + 1), Team_Get(place));
        gRun.mates[place] = gRun.mates[place + 1];
    }

    ClearUnit(Team_Get(gRun.size - 1));
    CpuFill16(0, &gRun.mates[gRun.size - 1], sizeof(struct Mate));
    gRun.size--;
}

bool Rack_Add(int item)
{
    int i;

    for (i = 0; i < RACK_SIZE; i++)
        if (gRun.rack[i] == 0)
        {
            gRun.rack[i] = item;
            return TRUE;
        }

    return FALSE;
}

void Rack_Remove(int place)
{
    for (; place < RACK_SIZE - 1; place++)
        gRun.rack[place] = gRun.rack[place + 1];

    gRun.rack[RACK_SIZE - 1] = 0;
}

/* Who died in an earlier bout of this run, for its last page. 0 behind the last */
RUN_DATA static u8 sDead[DEAD_MOST] = { 0 };

static void Dead_Remember(int person)
{
    int i;

    for (i = 0; i < DEAD_MOST; i++)
        if (sDead[i] == 0)
        {
            sDead[i] = person;
            return;
        }
}

int Dead_Count(void)
{
    int count = 0;

    while (count < DEAD_MOST && sDead[count] != 0)
        count++;

    return count;
}

int Dead_At(int which)
{
    return sDead[which];
}

/* After a won bout. The dead leave, and their gear stays. Whoever the crowd let live is hurt. */
void Team_Settle(void)
{
    int i, j;

    Day_ClearSand();

    for (i = gRun.size - 1; i >= 0; i--)
    {
        struct Unit * unit = Team_Get(i);

        if (unit->state & US_DEAD)
        {
            for (j = 0; j < UNIT_ITEM_COUNT; j++)
                if (unit->items[j] != 0 && !Is_Claw(unit->items[j]))
                    Gear_Keep(unit->items[j]);

            Dead_Remember(unit->pCharacterData->number);
            Team_Remove(unit);
            continue;
        }

        if (unit->curHP == 0)
        {
            bool isSaved = Fighter_Of(unit)->wounded == WOUNDED_BUT_SAVED;

            Team_Mate(unit)->hurt = !isSaved;
            unit->curHP = isSaved ? unit->maxHP : (unit->maxHP + 1) / 2;
        }

        SetUnitStatus(unit, UNIT_STATUS_NONE);
        unit->torchDuration = 0;
        unit->barrierDuration = 0;
        unit->rescue = 0;
        unit->state = US_HIDDEN | US_NOT_DEPLOYED;
    }
}

/* ---------------------------------------------------------------- who there is */

static CONST_DATA struct Recruit sPeople[] = {
    { PID_ORSA, JOB_CRUSHER, { ITEM_AXE_STEEL, 0 } },
    { PID_KESH, JOB_BLADE, { ITEM_SWORD_STEEL, 0 } },
    { PID_WICK, JOB_TRAPPER, { ITEM_SWORD_STEEL, 0 } },
    { PID_TEVAL, JOB_SHIELD, { ITEM_LANCE_STEEL, 0 } },
    { PID_YSTRA, JOB_ARCHER, { ITEM_BOW_STEEL, 0 } },
    { PID_CAEL, JOB_SURGEON, { ITEM_LIGHT_LIGHTNING, ITEM_STAFF_HEAL } },
    { PID_MOTH, JOB_MAGE, { ITEM_ANIMA_FIRE, 0 } },
    { PID_SEN, JOB_TRAPPER, { ITEM_SWORD_STEEL, 0 } },
    { PID_VEY, JOB_BLADE, { ITEM_SWORD_STEEL, 0 } },
    { PID_DUNMAR, JOB_CRUSHER, { ITEM_AXE_STEEL, 0 } },
    { PID_BRAM, JOB_CRUSHER, { ITEM_AXE_STEEL, 0 } },
    { PID_CORIN, JOB_ARCHER, { ITEM_BOW_STEEL, 0 } },
    { PID_BERRIN, JOB_SHIELD, { ITEM_LANCE_STEEL, 0 } },
    { PID_MIREL, JOB_SURGEON, { ITEM_LIGHT_LIGHTNING, ITEM_STAFF_HEAL } },
    { PID_IDRIS, JOB_SPEAR, { ITEM_LANCE_STEEL, 0 } },
    { PID_NETTLE, JOB_SPEAR, { ITEM_LANCE_STEEL, 0 } },
    { PID_SABRA, JOB_HEXER, { ITEM_DARK_FLUX, 0 } },
    { PID_ROOK, JOB_BLADE, { ITEM_SWORD_STEEL, 0 } },
    { PID_TULLY, JOB_ENCHANTER, { ITEM_ANIMA_FIRE, 0 } },
    { PID_QUILL, JOB_MAGE, { ITEM_ANIMA_FIRE, 0 } },
    { PID_VESPER, JOB_HEXER, { ITEM_DARK_FLUX, 0 } },
    { PID_MARREK, JOB_SPEAR, { ITEM_LANCE_STEEL, 0 } },
    { PID_ASH, JOB_ARCHER, { ITEM_BOW_STEEL, 0 } },
    { PID_LARK, JOB_ENCHANTER, { ITEM_ANIMA_FIRE, 0 } },
};

/* Their claws come with their class. */
static CONST_DATA struct Recruit sBeasts[] = {
    { PID_BRAMBLE, JOB_HOUND, { 0, 0 } },
    { PID_RAKE, JOB_HOUND, { 0, 0 } },
    { PID_NEEDLE, JOB_SPIDER, { 0, 0 } },
    { PID_VELVET, JOB_SPIDER, { 0, 0 } },
    { PID_OLD_TAM, JOB_DEAD_ONE, { 0, 0 } },
    { PID_MOURN, JOB_DEAD_ONE, { 0, 0 } },
    { PID_RATTLE, JOB_BONES, { 0, 0 } },
    { PID_CROOK, JOB_BONES, { 0, 0 } },
    { PID_GAZE, JOB_EYE, { 0, 0 } },
    { PID_WISP, JOB_EYE, { 0, 0 } },
    { PID_GALE, JOB_WINGED, { 0, 0 } },
    { PID_SOOT, JOB_WINGED, { 0, 0 } },
    { PID_TUSK, JOB_HORNED, { 0, 0 } },
    { PID_BELLOW, JOB_HORNED, { 0, 0 } },
};

const struct Recruit * Team_Roster(int * size)
{
    if (gRun.house == HOUSE_BEASTMASTER)
    {
        *size = ARRAY_COUNT(sBeasts);
        return sBeasts;
    }

    *size = ARRAY_COUNT(sPeople);
    return sPeople;
}
