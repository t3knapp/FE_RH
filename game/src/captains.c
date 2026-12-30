/* Captains with names (captains.h). Everything here comes from the run's seed and from gSpared. */

#include "captains.h"
#include "bosses.h"
#include "deeds.h"
#include "hall.h"
#include "quirks.h"
#include "road.h"
#include "bmitem.h"

#define NAMES_A_CIRCUIT (CAPTAINS / 3) /* one for each stop on the road, and the second of Two Captains */
#define SECOND_NAME STOP_BIG

/* Which of the run's dice is for what */
#define ROLL_ORDER 0
#define ROLL_BACK 1
#define ROLL_EPITHET 200

/* If someone from the hall was a captain once, their name is that of the stop where they lead. So nobody else has it */
static void KeepName(u8 * names)
{
    int circuit = Hall_Circuit(), person = Hall_Returns();
    int i, at;

    if (Road_CaptainIsOld()) /* and that of the Old Champion is one that nobody reads: road.c deals no Two Captains there */
    {
        person = gChampion.person;
        at = (BOUTS / BOUTS_A_CIRCUIT - 1) * NAMES_A_CIRCUIT + SECOND_NAME;
    }
    else if (circuit == 0 || !Is_OnceCaptain(person))
        return;
    else
        at = (circuit - 1) * NAMES_A_CIRCUIT + Road_BloodAt(circuit);

    for (i = 0; names[i] != person - PID_ENZO; i++)
        ;

    names[i] = names[at];
    names[at] = person - PID_ENZO;
}

static void NamesOf(u8 * names)
{
    struct Dice dice;
    int i;

    for (i = 0; i < CAPTAINS; i++)
        names[i] = i;

    Dice_Start(&dice, ROLL_NAMES, ROLL_ORDER);
    Dice_Shuffle(&dice, names, CAPTAINS);
    KeepName(names);
}

int Captain_Epithet(int name)
{
    static CONST_DATA u8 epithets[] = { EPITHET_OX, EPITHET_GIANTSLAYER, EPITHET_GHOST, EPITHET_WALL };
    struct Dice dice;

    Dice_Start(&dice, ROLL_NAMES, ROLL_EPITHET + name);
    return epithets[Dice_Roll(&dice, ARRAY_COUNT(epithets))];
}

bool Captain_CanLead(int type)
{
    return type != TEAM_MENAGERIE && type != TEAM_TWO_CAPTAINS && type != TEAM_GIANT && type != TEAM_MIRROR
        && type != TEAM_BOSS;
}

/* The first circuit in which someone could be back is the one after their own */
static int CircuitOfName(const u8 * names, int name)
{
    int i;

    for (i = 0; names[i] != name; i++)
        ;

    return i / NAMES_A_CIRCUIT + 1;
}

/* Everyone who was spared leads one team in each later circuit, as far as there is room for them */
static struct Spared * WhoIsBack(const u8 * names, int circuit, int place)
{
    u8 open[STOP_BIG];
    int i, j, count = 0;

    for (i = 0; i < STOP_BIG; i++)
    {
        struct Stop stop;

        Road_StopAt(&stop, circuit, i);
        if (Captain_CanLead(stop.type) && !(stop.danger == 3 && Hall_LeadsIn(circuit) != 0))
            open[count++] = i;
    }

    for (i = 0; i < gSparedCount && count != 0; i++)
    {
        struct Spared * spared = &gSpared[i];
        struct Dice dice;

        if ((spared->job & SPARED_GONE) || !Is_OnceCaptain(spared->person)
            || spared->person == Hall_Returns() || CircuitOfName(names, spared->person - PID_ENZO) >= circuit)
            continue;

        Dice_Start(&dice, ROLL_NAMES, ROLL_BACK + circuit * MOST_SPARED + i);
        j = Dice_Roll(&dice, count);

        if (open[j] == place)
            return spared;

        open[j] = open[--count];
    }

    return NULL;
}

struct Spared * Captain_Announce(struct Muster * muster)
{
    int circuit = CIRCUIT_OF(muster->bout);
    struct Spared * back = NULL;
    u8 names[CAPTAINS];

    if (muster->place == STOP_BIG)
        return NULL;

    NamesOf(names);
    muster->name = names[(circuit - 1) * NAMES_A_CIRCUIT + muster->place];
    muster->second = names[(circuit - 1) * NAMES_A_CIRCUIT + SECOND_NAME];

    if (muster->stop.danger == 3 && Hall_LeadsIn(circuit) != 0)
    {
        muster->hero = Hall_LeadsIn(circuit);
        muster->epithet = gRecord.hall[muster->hero - 1].epithets[0];
        return NULL;
    }

    if (circuit > 1 && gSparedCount != 0)
        back = WhoIsBack(names, circuit, muster->place);

    if (back != NULL)
    {
        muster->name = back->person - PID_ENZO;
        muster->isBack = TRUE;
    }

    muster->epithet = Captain_Epithet(muster->name);
    return back;
}

/* ---------------------------------------------------------------- as recruits */

struct Spared * Spared_Of(int person)
{
    int i;

    if (!Is_OnceCaptain(person) && (person == 0 || person != Hall_Returns()))
        return NULL;

    for (i = 0; i < gSparedCount; i++)
        if (gSpared[i].person == person && !(gSpared[i].job & SPARED_GONE))
            return &gSpared[i];

    return NULL;
}

int Job_WeaponType(int job)
{
    static CONST_DATA u8 types[] = {
        ITYPE_SWORD, ITYPE_LANCE, ITYPE_AXE, ITYPE_BOW, ITYPE_ANIMA, ITYPE_LIGHT, ITYPE_DARK,
    };
    int i;

    for (i = 0; i < ARRAY_COUNT(types); i++)
        if (GetClassData(job)->baseRanks[types[i]] != 0)
            return types[i];

    return -1;
}

int Spared_StartJob(struct Spared * spared)
{
    static CONST_DATA u8 first[] = {
        JOB_BLADE, JOB_CRUSHER, JOB_SHIELD, JOB_SPEAR, JOB_ARCHER, JOB_MAGE, JOB_SURGEON, JOB_TRAPPER, JOB_ENCHANTER,
        JOB_HEXER,
    };
    int job = SPARED_JOB(spared);
    int i;

    for (i = 0; i < ARRAY_COUNT(first); i++)
        if (first[i] == job)
            return job;

    switch (Job_WeaponType(job))
    {
    case ITYPE_LANCE:
        return JOB_SPEAR;
    case ITYPE_AXE:
        return JOB_CRUSHER;
    case ITYPE_BOW:
        return JOB_ARCHER;
    case ITYPE_ANIMA:
        return JOB_MAGE;
    case ITYPE_DARK:
        return JOB_HEXER;
    case ITYPE_SWORD:
        return JOB_BLADE;
    default:
        return JOB_SURGEON;
    }
}
