/* What a circuit's road holds, all of it from the run's seed: arenas, teams, dangers and prizes (PATH.md), and
   the rivals at each stop (TEAMS.md). Nothing is remembered. Asked twice, it answers the same. road_map.c draws. */

#include "road.h"
#include "beasts.h"
#include "bosses.h"
#include "captains.h"
#include "gear.h"
#include "hall.h"
#include "houses.h"
#include "patrons.h"
#include "quarters.h"
#include "quirks.h"
#include "bmitem.h"

#define ROAD_STOPS 6 /* without the big one */
#define FIRST_ROUND 3
#define SCRATCH_STOPS 2 /* in each circuit */
#define FROM_NOWHERE(to) (5 - (to)) /* the one stop of the first round without a road to it, see ROAD_LEADS */
#define FAR_FROM_RESTS 0x100 /* so that these dice are nobody else's */
#define COUNT(list) ((int) (sizeof(list) / sizeof(*(list))))

static CONST_DATA u8 sArenas[] = {
    ARENA_COLONNADE, ARENA_FIRE_LANES, ARENA_CISTERN, ARENA_LIONS_CHAIN, ARENA_SINKING_FLOOR,
};

/* How strong the rivals of each bout are, in hundredths of the tables below. The simulator's, tuned for a typical
   team to win 95% on the road and 80% of the big ones, with hits that can miss: docs/devtools/MISS_SIMS.md. The first is also B67's setting. */
static CONST_DATA u8 sStrength[BOUTS] = {
    FIGHT_1_STRENGTH, 83, 144, 105, 133, 167, 126, 130, 160,
};

/* The same with a boss, whose rule counts for something too */
struct BossFight
{
    u8 boss;
    u8 arena;
    u8 strength[3]; /* by circuit. 0: they never turn up there (BOSSES.md) */
};

static CONST_DATA struct BossFight sBosses[] = {
    { BOSS_COLLECTOR, ARENA_TROPHY_HALL, { COLLECTOR_TEAM, COLLECTOR_TEAM_LATER, 0 } },
    { BOSS_BEAST_PIT, ARENA_BUTCHERS_YARD, { PIT_STRENGTH, 0, 0 } },
    { BOSS_TWINS, ARENA_HALL_OF_MIRRORS, { 0, TWINS_STRENGTH, TWINS_STRENGTH_LAST } },
    { BOSS_FAVORITE, ARENA_BIG_STAGE, { 0, FAVORITE_STRENGTH, FAVORITE_STRENGTH_LAST } },
    { BOSS_OLD_CHAMPION, ARENA_MEMORY_LANE, { 0, 0, CHAMPION_TEAM } }, /* only their team's. Not dealt like the others */
};

/* A player's very first run, so that it teaches the crowd */
static CONST_DATA u8 sFirstRun[] = { BOSS_COLLECTOR, BOSS_TWINS, BOSS_FAVORITE };

#define CHAMPION_ONE_IN 4 /* last fights, if there is one */

/* health, attack with the weapon counted, speed, defense, skill. From RIVAL and CAPTAIN in warlord.py, on a straight
   line between the bouts it has */
static CONST_DATA u8 sOrdinary[BOUTS][5] = {
    { 20, 10, 4, 3, 4 }, { 20, 10, 4, 3, 4 }, { 20, 10, 4, 3, 4 },
    { 22, 11, 5, 4, 5 }, { 24, 13, 6, 5, 5 }, { 26, 14, 7, 6, 6 },
    { 28, 16, 8, 7, 8 }, { 30, 19, 10, 8, 9 }, { 30, 19, 10, 8, 9 },
};

static CONST_DATA u8 sCaptain[BOUTS][5] = {
    { 26, 13, 6, 5, 6 }, { 26, 13, 6, 5, 6 }, { 26, 13, 6, 5, 6 },
    { 29, 15, 7, 6, 7 }, { 33, 16, 9, 7, 7 }, { 36, 18, 10, 8, 8 },
    { 40, 20, 12, 9, 10 }, { 45, 23, 13, 10, 11 }, { 45, 23, 13, 10, 11 },
};

enum
{
    KIND_SWORD,
    KIND_AXE,
    KIND_LANCE,
    KIND_HEAVY,
    KIND_BOW,
    KIND_MAGE,
    KIND_RUNNER, /* a scratch team has any of those up to here */
    KIND_HEXER,
    KIND_HEALER,
    KIND_NETTER,
    KIND_HANDLER,
    KIND_GIANT,
    KIND_KEEPER,
    KIND_HOUND, /* from here on beasts */
    KIND_SPIDER,
    KIND_DEAD_ONE,
    KIND_BONES,
    KINDS,
};

/* What makes a kind of rival different from the tables, after the strength is counted in */
struct Kind
{
    u8 person;
    u8 job;
    u8 light, heavy;           /* its weapon while attacks are low, and once they are high enough */
    u8 lightMight, heavyMight; /* what those do */
    s8 shape[6];               /* health, attack, speed, defense, skill, resistance */
};

static CONST_DATA struct Kind sKinds[KINDS] = {
    { PID_RIVAL_BLADE, JOB_BLADE, ITEM_SWORD_IRON, ITEM_SWORD_STEEL, 5, 8, { -1, -1, 2, -1, 1, 0 } },
    { PID_RIVAL_BRUTE, JOB_CRUSHER, ITEM_AXE_IRON, ITEM_AXE_STEEL, 8, 11, { 2, 2, -1, 0, -1, 0 } },
    { PID_RIVAL, JOB_SPEAR, ITEM_LANCE_IRON, ITEM_LANCE_STEEL, 7, 10, { 0, 0, 0, 1, 0, 0 } },
    { PID_RIVAL_GUARD, JOB_SHIELD, ITEM_LANCE_IRON, ITEM_LANCE_STEEL, 7, 10, { 4, 0, -2, 3, -1, -3 } },
    { PID_RIVAL_ARCHER, JOB_ARCHER, ITEM_BOW_IRON, ITEM_BOW_STEEL, 6, 9, { -3, 0, 0, -1, 1, 0 } },
    { PID_RIVAL_CASTER, JOB_MAGE, ITEM_TRAINING_ANIMA, ITEM_ANIMA_FIRE, 5, 8, { -4, -1, 0, -2, 0, 3 } },
    { PID_RIVAL_RUNNER, JOB_TRAPPER, ITEM_SWORD_IRON, ITEM_SWORD_STEEL, 5, 8, { -3, -2, 3, -1, 0, 0 } },
    { PID_RIVAL_HEXER, JOB_HEXER, ITEM_TRAINING_DARK, ITEM_DARK_FLUX, 7, 10, { -4, -1, -1, -2, 0, 3 } },
    { PID_RIVAL_HEALER, JOB_SURGEON, ITEM_STAFF_HEAL, ITEM_STAFF_HEAL, 0, 0, { -5, 0, 0, -2, 0, 3 } },
    { PID_RIVAL, JOB_SPEAR, ITEM_WEIGHTED_NET, ITEM_WEIGHTED_NET, 0, 0, { 0, 0, 1, 0, 1, 0 } },
    { PID_RIVAL_KEEPER, JOB_TRAPPER, ITEM_SWORD_IRON, ITEM_SWORD_STEEL, 5, 8, { 0, 0, 0, 0, 0, 0 } },
    { PID_RIVAL_BRUTE, JOB_WARRIOR, ITEM_AXE_IRON, ITEM_AXE_STEEL, 8, 11, { 0, 3, -3, 0, -1, 0 } },
    { PID_RIVAL_KEEPER, JOB_TRAPPER, ITEM_SWORD_IRON, ITEM_SWORD_STEEL, 5, 8, { -3, -2, 1, -1, 0, 0 } },
    { PID_RIVAL_BEAST, JOB_HOUND, ITEM_FANGS, ITEM_FANGS, 7, 10, { -2, 0, 3, -1, 0, 0 } },
    { PID_RIVAL_BEAST, JOB_SPIDER, ITEM_STINGER, ITEM_STINGER, 7, 10, { 0, 0, 0, 1, 0, 0 } },
    { PID_RIVAL_BEAST, JOB_DEAD_ONE, ITEM_ROTTEN_CLAWS, ITEM_ROTTEN_CLAWS, 7, 10, { 5, 1, -3, 0, -1, -1 } },
    { PID_RIVAL_BEAST, JOB_BONES, ITEM_BONE_BLADE, ITEM_BONE_BLADE, 7, 10, { -1, 0, 1, 0, 1, 0 } },
};

#define SHOOTS(kind) ((kind) == KIND_BOW || (kind) == KIND_MAGE || (kind) == KIND_HEXER)
#define MOST_SHOOTERS 2 /* in a scratch team */
/* A blood bout's team, and its captain on top of that, in hundredths */
#define BLOOD_FOR_TEAM(bout) (CIRCUIT_OF(bout) == 1 ? BLOOD_TEAM : BLOOD_TEAM_LATER)
#define BLOOD_FOR_CAPTAIN(bout) (CIRCUIT_OF(bout) == 1 ? BLOOD_CAPTAIN : BLOOD_CAPTAIN_LATER)

/* Who is in each type of team. The first two after the captain are always from the first list. The Menagerie's others
   are beasts too. The Mirror and scratch teams aren't here. */
struct Type
{
    u8 signature[3];
    u8 filler[3];
    u8 captain; /* KIND_ */
};

static CONST_DATA struct Type sTypes[] = {
    [TEAM_LONG_REACH] = { { KIND_BOW, KIND_MAGE, KIND_BOW }, { KIND_HEAVY, KIND_MAGE, KIND_LANCE }, KIND_BOW },
    [TEAM_IRON_WALL] = { { KIND_HEAVY, KIND_HEAVY, KIND_HEAVY }, { KIND_AXE, KIND_BOW, KIND_HEALER }, KIND_HEAVY },
    [TEAM_PACK] = { { KIND_SWORD, KIND_RUNNER, KIND_RUNNER }, { KIND_SWORD, KIND_LANCE, KIND_RUNNER }, KIND_SWORD },
    [TEAM_KILLERS] = { { KIND_SWORD, KIND_AXE, KIND_BOW }, { KIND_SWORD, KIND_AXE, KIND_BOW }, KIND_SWORD },
    [TEAM_COVEN] = { { KIND_HEXER, KIND_HEXER, KIND_MAGE }, { KIND_HEXER, KIND_LANCE, KIND_HEALER }, KIND_HEXER },
    [TEAM_NETTERS] = { { KIND_RUNNER, KIND_MAGE, KIND_RUNNER }, { KIND_SWORD, KIND_LANCE, KIND_AXE }, KIND_NETTER },
    [TEAM_MENAGERIE] = { { KIND_HOUND, KIND_SPIDER, KIND_BONES }, { KIND_DEAD_ONE, KIND_HOUND, KIND_SPIDER }, KIND_HANDLER },
    [TEAM_TWO_CAPTAINS] = { { KIND_AXE, KIND_LANCE, KIND_HEAVY }, { 0 }, KIND_SWORD },
    [TEAM_GIANT] = { { KIND_KEEPER, KIND_KEEPER, KIND_KEEPER }, { KIND_KEEPER, KIND_KEEPER, KIND_KEEPER }, KIND_GIANT },
};

#define FILLERS_FROM 3 /* everyone before is the captain or has a signature. The first of these can be hired help */

/* A scratch team's wild card is one of these in place of what the kind usually is: a later class, or a trick weapon */
struct Wild
{
    u8 job, weapon;
};

static CONST_DATA struct Wild sWild[KIND_RUNNER] = {
    { JOB_SWORDMASTER, ITEM_MATADOR }, { JOB_BERSERKER, ITEM_TORCH_AXE }, { JOB_PALADIN, ITEM_SALT_LANCE },
    { JOB_GENERAL, ITEM_SALT_LANCE }, { JOB_SNIPER, ITEM_FIRE_ARROWS }, { JOB_SAGE, ITEM_FROSTBITE },
};

#define WILD_PLACE 1 /* who the wild card is. The captain is an ordinary one */
#define SCRATCH_LEAST 4
#define SCRATCH_MOST 5
#define OLD_FACES 2 /* so many of them in the third circuit are as they were at this bout (B59) */
#define OLD_BOUT 2
#define IRON_ATTACK 7 /* nobody hits for less than their weapon does */
#define LEAST_HEALTH 6

/* ---------------------------------------------------------------- a circuit's stops */

static bool RecruitsFit(int a, int b)
{
    /* In one round, or with no road from one to the other: then four of the six ways meet exactly one (B68) */
    return a / FIRST_ROUND == b / FIRST_ROUND || (a < b ? !ROAD_LEADS(a, b) : !ROAD_LEADS(b, a));
}

static void DealPrizes(struct Dice * dice, struct Stop * stops, int blood, bool hasHero)
{
    u8 rest[3] = { PRIZE_TRAINING, PRIZE_PACK, PRIZE_CONSUMABLES };
    int a, b, i, next = 0;

    do
    {
        a = Dice_Roll(dice, ROAD_STOPS);
        b = Dice_Roll(dice, ROAD_STOPS);
    } while (a == b || a == blood || b == blood || !RecruitsFit(a, b));

    Dice_Shuffle(dice, rest, COUNT(rest));

    for (i = 0; i < ROAD_STOPS; i++)
        stops[i].prize = i == blood ? (hasHero ? PRIZE_CHARM : PRIZE_ELITE_PACK) : i == a || i == b ? PRIZE_RECRUIT : rest[next++];
}

/* Whether a bout against them can be won with the captain. The Giant and one of two would be too few, and nobody would
   see beasts without their handler */
#define CAPTAIN_WINS(type) ((type) != TEAM_GIANT && (type) != TEAM_TWO_CAPTAINS && (type) != TEAM_MENAGERIE)

/* No type twice in a circuit. A blood bout is never a scratch team, and a run never starts against the Killers or the
   Giant. Both rounds need someone for a captain's bout. Whoever comes from the hall needs a team that anyone can lead. */
/* If the Old Champion was a captain once, the last circuit has no Two Captains. So it has a name to spare, and nobody
   else has theirs (captains.c). */
static void DealTypes(struct Dice * dice, struct Stop * stops, int circuit, int blood, bool hasHero)
{
    u8 pool[TEAM_BOSS - TEAM_LONG_REACH];
    u8 types[ROAD_STOPS];
    int i;
    bool good;

    for (i = 0; i < COUNT(pool); i++)
        pool[i] = TEAM_LONG_REACH + i;

    do
    {
        int wins[2] = { 0, 0 };

        Dice_Shuffle(dice, pool, COUNT(pool));
        for (i = 0; i < ROAD_STOPS; i++)
            types[i] = i < SCRATCH_STOPS ? TEAM_SCRATCH : pool[i];
        Dice_Shuffle(dice, types, ROAD_STOPS);

        good = types[blood] != TEAM_SCRATCH && (!hasHero || Captain_CanLead(types[blood]));

        for (i = 0; i < ROAD_STOPS; i++)
        {
            if (circuit == 1 && i < FIRST_ROUND && (types[i] == TEAM_KILLERS || types[i] == TEAM_GIANT))
                good = FALSE;
            if (types[i] == TEAM_TWO_CAPTAINS && circuit == BOUTS / BOUTS_A_CIRCUIT && Road_CaptainIsOld())
                good = FALSE;
            if (i != blood && CAPTAIN_WINS(types[i]))
                wins[i / FIRST_ROUND]++;
        }

        good = good && wins[0] != 0 && wins[1] != 0;
    } while (!good);

    for (i = 0; i < ROAD_STOPS; i++)
        stops[i].type = types[i];
}

/* A run begins in one of the first three of sArenas, which are easier to read. Their order stays as it was dealt. */
static void GentleFirst(u8 * arenas)
{
    u8 sorted[COUNT(sArenas)];
    int late, i, next = 0;

    for (late = 0; late < 2; late++)
        for (i = 0; i < COUNT(sArenas); i++)
            if ((arenas[i] == ARENA_LIONS_CHAIN || arenas[i] == ARENA_SINKING_FLOOR) == late)
                sorted[next++] = arenas[i];

    for (i = 0; i < COUNT(sArenas); i++)
        arenas[i] = sorted[i];
}

/* The first three stops have an arena each. The second round has the two others, and one of the first again, at the stop
   that no road leads to from there. So no way meets one twice (B4), and no choice is between two of a kind. */
static void DealArenas(struct Dice * dice, struct Stop * stops, int circuit)
{
    u8 arenas[COUNT(sArenas)];
    int i, again = Dice_Roll(dice, FIRST_ROUND), next = FIRST_ROUND;

    for (i = 0; i < COUNT(arenas); i++)
        arenas[i] = sArenas[i];

    Dice_Shuffle(dice, arenas, COUNT(arenas));

    if (circuit == 1)
        GentleFirst(arenas);

    for (i = 0; i < FIRST_ROUND; i++)
        stops[i].arena = arenas[i];

    for (i = 0; i < FIRST_ROUND; i++)
        stops[FIRST_ROUND + i].arena = i == again ? arenas[FROM_NOWHERE(FIRST_ROUND + i)] : arenas[next++];
}

static const struct BossFight * FightOf(int boss)
{
    int i = 0;

    while (sBosses[i].boss != boss)
        i++;

    return &sBosses[i];
}

/* A Warlord may be alone, and alone the Twins are too much for a second big fight (BOSSES.md). It goes by the house and
   not by who is with them, so that the map never changes. */
static bool CanMeet(int boss, int circuit)
{
    return FightOf(boss)->strength[circuit - 1] != 0 && boss != BOSS_OLD_CHAMPION
        && !(boss == BOSS_TWINS && circuit == 2 && gRun.house == HOUSE_WARLORD);
}

/* Never the same boss twice in a run (B73). So the circuits before are dealt first. NULL if nobody is left. */
static const struct BossFight * BossOf(int circuit)
{
    const struct BossFight * found = NULL;
    u32 seen = 0;
    int i, now;

    if (gRecord.runs <= 1)
        return FightOf(sFirstRun[circuit > 1 && gRun.house == HOUSE_WARLORD ? 4 - circuit : circuit - 1]);

    for (now = 1; now <= circuit; now++)
    {
        u8 open[COUNT(sBosses)];
        struct Dice dice;
        int count = 0;

        for (i = 0; i < COUNT(sBosses); i++)
            if (CanMeet(sBosses[i].boss, now) && !(seen & 1 << i))
                open[count++] = i;

        found = NULL;

        if (count == 0)
            continue;

        Dice_Start(&dice, ROLL_BOSS, now);
        i = open[Dice_Roll(&dice, count)];
        seen |= 1 << i;
        found = &sBosses[i];

        if (now == 3 && gChampion.person != 0 && Dice_Roll(&dice, CHAMPION_ONE_IN) == 0)
            found = FightOf(BOSS_OLD_CHAMPION);
    }

    return found;
}

bool Road_HasOldChampion(void)
{
    const struct BossFight * boss = BossOf(3);

    return boss != NULL && boss->boss == BOSS_OLD_CHAMPION;
}

bool Road_CaptainIsOld(void)
{
    return Road_HasOldChampion() && Is_OnceCaptain(gChampion.person);
}

static void DealCircuit(struct Stop * stops, int circuit)
{
    struct Dice dice;
    const struct BossFight * boss = BossOf(circuit);
    int i, first, blood, harder;
    bool hasHero = Hall_LeadsIn(circuit) != 0;

    Dice_Start(&dice, ROLL_ROAD, circuit);
    CpuFill16(0, stops, sizeof(struct Stop) * STOPS);

    /* A run never starts with blood. Later circuits can. One of the first three may still be harder than the others,
       and pays more. */
    first = circuit == 1 ? FIRST_ROUND : 0;
    blood = first + Dice_Roll(&dice, ROAD_STOPS - first);
    harder = circuit == 1 ? 1 : 2;

    for (i = 0; i < ROAD_STOPS; i++)
        stops[i].danger = i == blood ? 3 : 1;

    while (harder > 0)
    {
        i = Dice_Roll(&dice, ROAD_STOPS);

        if (stops[i].danger == 1)
        {
            stops[i].danger = 2;
            harder--;
        }
    }

    DealArenas(&dice, stops, circuit);
    DealTypes(&dice, stops, circuit, blood, hasHero);
    DealPrizes(&dice, stops, blood, hasHero);

    /* The Crowdpleaser starts with nothing that could carry them through blood. The rest of the road stays as it is. */
    if (circuit == 1 && gRun.house == HOUSE_CROWDPLEASER)
    {
        stops[blood].danger = 2;
        stops[blood].prize = PRIZE_PACK;
    }

    for (i = 0; i < STOPS; i++)
        stops[i].demand = DEMAND_FIRST_BLOOD + Dice_Roll(&dice, DEMAND_ALL_BLOOD);

    /* One of each round is won with the captain. Never a blood bout, nor a run's first. Rolled last, so that the
       rest of the road is as it was without them. */
    for (i = first; i < ROAD_STOPS; i += FIRST_ROUND)
    {
        int place;

        do
            place = i + Dice_Roll(&dice, FIRST_ROUND);
        while (place == blood || !CAPTAIN_WINS(stops[place].type));

        stops[place].kind = BOUT_CAPTAIN;
    }

    stops[STOP_BIG].arena = boss != NULL ? boss->arena : ARENA_TROPHY_HALL; /* no road leads there otherwise (B4) */
    stops[STOP_BIG].type = TEAM_BOSS;
    stops[STOP_BIG].danger = 3;
    stops[STOP_BIG].boss = boss != NULL ? boss->boss : BOSS_NONE;
}

void Road_StopAt(struct Stop * stop, int circuit, int place)
{
    struct Stop stops[STOPS];

    DealCircuit(stops, circuit);
    *stop = stops[place];
}

int Road_BloodAt(int circuit)
{
    struct Stop stops[STOPS];
    int i;

    DealCircuit(stops, circuit);

    for (i = 0; stops[i].danger != 3; i++)
        ;

    return i;
}

/* The number of the bout that Road_Here means */
static int BoutHere(void)
{
    bool over = (gRun.step >= STEP_WON && gRun.step <= STEP_SHOP) || gRun.step == STEP_FREE;

    return over ? gRun.won : gRun.won + 1;
}

void Road_Here(struct Stop * stop)
{
    Road_StopAt(stop, CIRCUIT_OF(BoutHere()), gRun.stop);

    if (gRun.stop == STOP_BIG)
        stop->prize = gRun.named;
}

bool Road_NeedsFriend(int place)
{
    return gRun.won % BOUTS_A_CIRCUIT == 1 && place >= FIRST_ROUND && place < STOP_BIG && !ROAD_LEADS(gRun.round1, place)
        && Quarters_Have(QUARTERS_FRIEND);
}

bool Road_IsOpen(int place)
{
    switch (gRun.won % BOUTS_A_CIRCUIT)
    {
    case 0:
        return place < FIRST_ROUND;

    case 1:
        return place >= FIRST_ROUND && place < STOP_BIG && (ROAD_LEADS(gRun.round1, place) || Road_NeedsFriend(place));

    default:
        return place == STOP_BIG;
    }
}

/* ---------------------------------------------------------------- the rivals at a stop */

static int Clamp(int n, int most)
{
    return n < 0 ? 0 : n > most ? most : n;
}

/* What decides how strong one rival is, beside the tables */
struct Making
{
    int bout;
    int strength; /* in hundredths */
    int health;   /* of what the strength gives, in hundredths */
    int type;
};

static int Might(int item)
{
    return GetItemData(item)->might;
}

/* Another weapon. Their attack stays the same, but a weapon always does its own damage */
static void Hold(struct Spawn * spawn, int item)
{
    spawn->stats[1] = Clamp(spawn->stats[1] + Might(spawn->items[0]) - Might(item), 31);
    spawn->items[0] = item;
}

static void MakeRival(struct Dice * dice, struct Spawn * spawn, const struct Making * making, const struct Kind * kind,
    bool captain)
{
    int bout = making->bout, strength = making->strength;
    const u8 * row = captain ? sCaptain[bout - 1] : sOrdinary[bout - 1];
    int n[6];
    int i;
    bool heavy;

    for (i = 0; i < 5; i++)
        n[i] = (row[i] * strength + 50) / 100 + kind->shape[i];

    n[5] = RESISTANCE((row[3] * strength + 50) / 100) + kind->shape[5];

    if (making->type == TEAM_KILLERS) /* thin, and out for a critical, which goes by skill */
    {
        n[0] -= KILLERS_LESS_HEALTH;
        n[4] += KILLERS_MORE_SKILL;
    }

    n[0] = n[0] * making->health / 100;

    /* Someone set up must still stand, and whoever steps forward must live. docs/devtools/STURDY_SIMS.md */
    n[0] = STURDY_HEALTH(n[0]) + Dice_Roll(dice, 3) - 1;
    n[1] = STURDY_ATTACK(n[1]) + Dice_Roll(dice, 3) - 1;

    /* There are no heavy claws. How good they are goes by the circuit: teams.c */
    heavy = kind->person == PID_RIVAL_BEAST ? CIRCUIT_OF(bout) > 1 : n[1] >= kind->heavyMight;

    CpuFill16(0, spawn, sizeof(*spawn));
    spawn->faction = FACTION_RED;
    spawn->person = captain ? PID_CAPTAIN : kind->person;
    spawn->job = kind->job;
    spawn->level = captain ? bout + CAPTAIN_LEVELS : bout;
    spawn->items[0] = heavy ? kind->heavy : kind->light;
    spawn->stats[0] = Clamp(n[0], RIVAL_HEALTH_MOST);
    spawn->stats[1] = Clamp(n[1] - (heavy ? kind->heavyMight : kind->lightMight), 31);
    spawn->stats[2] = Clamp(n[4], 31);
    spawn->stats[3] = Clamp(n[2], 31);
    spawn->stats[4] = Clamp(n[3], 31);
    spawn->stats[5] = Clamp(n[5], 31);
}

/* Someone of any class, for the Mirror and for whoever is back */
static void KindOfJob(struct Kind * kind, int job)
{
    static CONST_DATA u8 kinds[] = {
        [ITYPE_SWORD] = KIND_SWORD, [ITYPE_LANCE] = KIND_LANCE, [ITYPE_AXE] = KIND_AXE, [ITYPE_BOW] = KIND_BOW,
        [ITYPE_ANIMA] = KIND_MAGE, [ITYPE_LIGHT] = KIND_MAGE, [ITYPE_DARK] = KIND_HEXER,
    };
    int i, type = Job_WeaponType(job), claws = Claws_Of(job);

    for (i = KIND_HOUND; i < KINDS; i++)
        if (sKinds[i].job == job)
        {
            *kind = sKinds[i];
            return;
        }

    if (claws != 0)
    {
        *kind = sKinds[KIND_SPIDER];
        kind->job = job;
        kind->light = kind->heavy = claws;
        return;
    }

    *kind = sKinds[type < 0 ? KIND_HEALER : kinds[type]];
    kind->job = job;

    if (type == ITYPE_LIGHT)
    {
        kind->light = ITEM_TRAINING_LIGHT;
        kind->lightMight = Might(ITEM_TRAINING_LIGHT);
        kind->heavy = ITEM_LIGHT_LIGHTNING;
        kind->heavyMight = Might(ITEM_LIGHT_LIGHTNING);
    }
}

/* Someone from the hall, once they have the numbers of a captain in this bout: more of what they were best at, and a
   weapon one grade above their team's. Their own, if it is no better than that. */
static void MakeHero(struct Spawn * spawn, const struct Kind * kind, const struct Hero * hero)
{
    static CONST_DATA u8 better[] = {
        [ITYPE_SWORD] = ITEM_FINE_SWORD, [ITYPE_LANCE] = ITEM_FINE_LANCE, [ITYPE_AXE] = ITEM_FINE_AXE,
        [ITYPE_BOW] = ITEM_FINE_BOW, [ITYPE_STAFF] = ITEM_STAFF_MEND, [ITYPE_ANIMA] = ITEM_ANIMA_ELFIRE,
        [ITYPE_LIGHT] = ITEM_LIGHT_SHINE, [ITYPE_DARK] = ITEM_DARK_LUNA,
    };
    int type = Job_WeaponType(hero->as.job), item = hero->as.items[0];
    int i, first = 0, second = 0;

    for (i = 1; i < 6; i++) /* not health */
        if (first == 0 || hero->as.stats[i] > hero->as.stats[first])
        {
            second = first;
            first = i;
        }
        else if (second == 0 || hero->as.stats[i] > hero->as.stats[second])
            second = i;

    if (Claws_Of(hero->as.job) == 0) /* those get better in teams.c */
    {
        if (Gear_TierOf(item) != TIER_UNCOMMON || !(GetItemAttributes(item) & (IA_WEAPON | IA_STAFF)))
            item = better[type < 0 ? ITYPE_STAFF : type];

        Hold(spawn, item);

        if (type >= 0 && Might(item) > kind->heavyMight)
            spawn->stats[1] = Clamp(spawn->stats[1] + Might(item) - kind->heavyMight, 31);
    }

    spawn->stats[first] = Clamp(spawn->stats[first] + HERO_MORE, 31);
    spawn->stats[second] = Clamp(spawn->stats[second] + HERO_MORE, 31);
}

static int DealTrait(struct Dice * dice, int type, int count)
{
    int trait;

    do
        trait = 1 + Dice_Roll(dice, TRAITS - 1);
    while (trait == TRAIT_HIRED_HELP && (!Captain_CanLead(type) || count <= FILLERS_FROM));

    return trait;
}

/* What someone costs: their health, and their attack twice (B56) */
static int Points(const struct Spawn * spawn)
{
    return spawn->stats[0] + 2 * (spawn->stats[1] + Might(spawn->items[0]));
}

static int UsualPoints(const struct Making * making, bool captain, int strength)
{
    const u8 * row = captain ? sCaptain[making->bout - 1] : sOrdinary[making->bout - 1];
    int attack = STURDY_ATTACK((row[1] * strength + 50) / 100);

    return STURDY_HEALTH((row[0] * strength + 50) / 100 * making->health / 100) + 2 * (attack < IRON_ATTACK ? IRON_ATTACK : attack);
}

/* A team of more than the usual number still costs what the usual one does. They have less health each. What blood and
   a trait add is on top, for everyone. */
static void Fit(struct Muster * muster, const struct Making * making, int usual)
{
    int i, cost = 0;
    int captain = muster->stop.danger == 3 ? making->strength * BLOOD_FOR_CAPTAIN(muster->bout) / 100 : making->strength;
    int most = UsualPoints(making, TRUE, captain) + (usual - 1) * UsualPoints(making, FALSE, making->strength);
    bool canGive = TRUE;

    for (i = 0; i < muster->count; i++)
        cost += Points(&muster->rivals[i]);

    while (cost > most && canGive)
    {
        canGive = FALSE;

        for (i = 0; i < muster->count && cost > most; i++)
            if (muster->rivals[i].stats[0] > LEAST_HEALTH)
            {
                muster->rivals[i].stats[0]--;
                cost--;
                canGive = TRUE;
            }
    }
}

/* The first scratch team on the third circuit's map has old faces */
static bool HasOldFaces(int circuit, int place)
{
    struct Stop stops[STOPS];
    int i;

    DealCircuit(stops, circuit);

    for (i = 0; stops[i].type != TEAM_SCRATCH; i++)
        ;

    return circuit == 3 && i == place;
}

/* How many there are: three at first, for a team of three. Danger adds one more. */
static int UsualCount(const struct Muster * muster)
{
    return (muster->bout < BOUTS_A_CIRCUIT ? 3 : 4) + (muster->place != STOP_BIG && muster->stop.danger > 1);
}

static int CountOf(const struct Muster * muster)
{
    /* In a captain's bout they don't all have to go down, so there is one more in the way */
    int count = UsualCount(muster) + (muster->stop.kind == BOUT_CAPTAIN);

    switch (muster->stop.type)
    {
    case TEAM_SCRATCH:
        return HasOldFaces(CIRCUIT_OF(muster->bout), muster->place) || count > SCRATCH_MOST ? SCRATCH_MOST
            : count < SCRATCH_LEAST ? SCRATCH_LEAST : count;

    case TEAM_MENAGERIE:
        return count < 4 ? 4 : count;

    case TEAM_MIRROR:
        return count < gRun.size ? gRun.size : count;

    case TEAM_TWO_CAPTAINS:
        return 2;

    case TEAM_GIANT:
        return muster->stop.danger > 1 ? 4 : 3;

    default:
        return count;
    }
}

struct Picking
{
    struct Dice * dice;
    int type, trait;
    int shooters;
    u32 met; /* one bit for each KIND_ */
};

/* KIND_ of the next one. isOld: one of the old faces, who are all plain fighters */
static int PickKind(struct Picking * now, int place, bool isOld)
{
    const struct Type * type = &sTypes[now->type];
    int kind;

    if (now->type == TEAM_SCRATCH || now->type == TEAM_BOSS)
    {
        do
            kind = place == 0 ? Dice_Roll(now->dice, KIND_HEAVY + 1) : Dice_Roll(now->dice, KIND_RUNNER);
        while ((SHOOTS(kind) && now->shooters == MOST_SHOOTERS) || (isOld && (kind == KIND_HEAVY || kind == KIND_MAGE))
            || (now->type == TEAM_BOSS && place != 0 && (now->met & 1 << kind)));
    }
    else if (place == 0)
        return type->captain;
    else if (place == FILLERS_FROM && now->trait == TRAIT_HIRED_HELP)
    {
        do
            kind = TEAM_LONG_REACH + Dice_Roll(now->dice, TEAM_NETTERS);
        while (kind == now->type);

        kind = sTypes[kind].signature[Dice_Roll(now->dice, 3)];
    }
    else if (place < FILLERS_FROM)
        kind = type->signature[Dice_Roll(now->dice, 3)];
    else
        do
            kind = type->filler[Dice_Roll(now->dice, 3)];
        while (kind == KIND_HEALER && (now->met & 1 << KIND_HEALER)); /* one is enough */

    if (place != 0)
        now->met |= 1 << kind;

    now->shooters += SHOOTS(kind);
    return kind;
}

void Road_FillBoss(struct Muster * muster, int place, int person, int job, int item, int might)
{
    const u8 * row = sCaptain[muster->bout - 1];
    struct Spawn * spawn = &muster->rivals[place];
    int n[5];
    int i;

    for (i = 0; i < 5; i++)
        n[i] = (row[i] * muster->strength + 50) / 100;

    CpuFill16(0, spawn, sizeof(*spawn));
    spawn->faction = FACTION_RED;
    spawn->person = person;
    spawn->job = job;
    spawn->level = muster->bout + CAPTAIN_LEVELS;
    spawn->items[0] = item;
    spawn->stats[0] = Clamp(STURDY_HEALTH(n[0]), RIVAL_HEALTH_MOST);
    spawn->stats[1] = Clamp(STURDY_ATTACK(n[1]) - might, 31);
    spawn->stats[2] = Clamp(n[4], 31);
    spawn->stats[3] = Clamp(n[2], 31);
    spawn->stats[4] = Clamp(n[3], 31);
    spawn->stats[5] = Clamp(RESISTANCE(n[3]), 31);
}

/* The Old Champion's own people go with their weapon: shots behind bows and magic, walls behind lances */
static int ChampionsTeam(void)
{
    switch (GetItemType(gChampion.items[0]))
    {
    case ITYPE_BOW:
    case ITYPE_ANIMA:
    case ITYPE_LIGHT:
    case ITYPE_DARK:
        return TEAM_LONG_REACH;
    case ITYPE_LANCE:
        return TEAM_IRON_WALL;
    case ITYPE_SWORD:
        return TEAM_PACK;
    default:
        return TEAM_BOSS;
    }
}

void Road_Muster(struct Muster * muster, int bout, int place)
{
    struct Dice dice;
    struct Spared * back;
    const struct Hero * hero;
    struct Making making;
    struct Picking picking;
    int i, type, oldFrom;

    CpuFill16(0, muster, sizeof(*muster));
    muster->bout = bout;
    muster->place = place;
    Road_StopAt(&muster->stop, CIRCUIT_OF(bout), place);
    muster->count = CountOf(muster);
    type = muster->stop.type;
    back = Captain_Announce(muster);
    hero = muster->hero != 0 ? &gRecord.hall[muster->hero - 1] : NULL;

    making.bout = bout;
    making.strength = sStrength[bout - 1];
    making.health = 100;
    making.type = muster->stop.boss == BOSS_OLD_CHAMPION ? ChampionsTeam() : type;
    if (place == STOP_BIG && BossOf(CIRCUIT_OF(bout)) != NULL)
        making.strength = BossOf(CIRCUIT_OF(bout))->strength[CIRCUIT_OF(bout) - 1];
    else if (place != STOP_BIG && muster->stop.danger == 3)
        making.strength = making.strength * BLOOD_FOR_TEAM(bout) / 100;

    muster->strength = making.strength;
    Dice_Start(&dice, ROLL_TEAM, bout * STOPS + place);

    if (CIRCUIT_OF(bout) > 1 && type != TEAM_SCRATCH && type != TEAM_BOSS)
        muster->trait = DealTrait(&dice, type, muster->count);
    if (type == TEAM_COVEN || type == TEAM_NETTERS)
        making.strength = making.strength * TRICKSTERS_STRENGTH / 100;
    if (muster->trait == TRAIT_VETERANS)
        making.strength = making.strength * VETERANS / 100;
    if (muster->trait == TRAIT_WELL_FED)
        making.health = WELL_FED;

    picking.dice = &dice;
    picking.type = making.type;
    picking.trait = muster->trait;
    picking.shooters = 0;
    picking.met = 1 << KIND_HEAVY; /* the simulator's bosses never had one of those with them */

    oldFrom = type == TEAM_SCRATCH && HasOldFaces(CIRCUIT_OF(bout), place) ? muster->count - OLD_FACES : muster->count;

    for (i = 0; i < muster->count; i++)
    {
        struct Making now = making;
        struct Kind kind;
        int number = KINDS;

        if (type == TEAM_MIRROR)
            KindOfJob(&kind, Team_Get(i % gRun.size)->pClassData->number);
        else if (i == 0 && back != NULL)
        {
            KindOfJob(&kind, SPARED_JOB(back));
            picking.shooters += Job_WeaponType(SPARED_JOB(back)) >= ITYPE_BOW; /* bows and all magic */
            now.strength = now.strength * BACK_STRENGTH / 100;
        }
        else if (i == 0 && hero != NULL)
        {
            KindOfJob(&kind, hero->as.job);
            picking.shooters += Job_WeaponType(hero->as.job) >= ITYPE_BOW;
        }
        else
        {
            number = PickKind(&picking, i, i >= oldFrom);
            kind = sKinds[number];
        }

        if (i == 0 && muster->stop.danger == 3 && place != STOP_BIG)
            now.strength = now.strength * BLOOD_FOR_CAPTAIN(bout) / 100;

        if (type == TEAM_TWO_CAPTAINS)
            now.strength = now.strength * TWO_CAPTAINS_STRENGTH / 100;
        else if (number == KIND_GIANT)
            now.health = now.health * GIANT_HEALTH / 100;
        else if (number == KIND_KEEPER)
            now.strength = now.strength * KEEPER_STRENGTH / 100;

        if (i >= oldFrom)
        {
            now.bout = OLD_BOUT;
            now.strength = sStrength[OLD_BOUT - 1];
        }

        MakeRival(&dice, &muster->rivals[i], &now, &kind, i == 0 || type == TEAM_TWO_CAPTAINS);

        if (i == 0 && hero != NULL)
            MakeHero(&muster->rivals[0], &kind, hero);

        if (type == TEAM_SCRATCH && i == WILD_PLACE)
        {
            if (Dice_Roll(&dice, 2) == 0)
                muster->rivals[i].job = sWild[number].job;
            else
                Hold(&muster->rivals[i], sWild[number].weapon);
        }
    }

    if (type == TEAM_TWO_CAPTAINS)
        muster->rivals[1].person = PID_CAPTAIN_TWO;

    /* The Coven drains, once the player has seen one that doesn't */
    if (type == TEAM_COVEN && CIRCUIT_OF(bout) > 1 && back == NULL && hero == NULL)
        Hold(&muster->rivals[0], ITEM_DARK_NOSFERATU);

    if (type == TEAM_SCRATCH || type == TEAM_MENAGERIE || type == TEAM_MIRROR)
        Fit(muster, &making, UsualCount(muster));

    Tell_muster(muster);
}

void Road_MakeOneMore(struct Spawn * spawn, int bout, bool isBeast)
{
    struct Dice dice;
    struct Making making;

    making.bout = bout;
    making.strength = sStrength[bout - 1] * (isBeast ? 100 : EXTRA_RIVAL) / 100;
    making.health = 100;
    making.type = TEAM_SCRATCH;

    Dice_Start(&dice, ROLL_PATRON, FAR_FROM_RESTS + bout);
    MakeRival(&dice, spawn, &making,
        &sKinds[isBeast ? KIND_HOUND + Dice_Roll(&dice, KINDS - KIND_HOUND) : Dice_Roll(&dice, KIND_HEAVY + 1)], FALSE);
}

CONST_DATA struct RoadWords gRoadWords = {
    { MSG_TEAM_SCRATCH, MSG_TEAM_LONG_REACH, MSG_TEAM_IRON_WALL, MSG_TEAM_PACK, MSG_TEAM_KILLERS, MSG_TEAM_COVEN,
      MSG_TEAM_NETTERS, MSG_TEAM_MENAGERIE, MSG_TEAM_TWO_CAPTAINS, MSG_TEAM_GIANT, MSG_TEAM_MIRROR, MSG_TEAM_BOSS },
    { MSG_PRIZE_NONE, MSG_PRIZE_RECRUIT, MSG_PRIZE_TRAINING, MSG_PRIZE_PACK, MSG_PRIZE_ELITE_PACK, MSG_PRIZE_CONSUMABLES,
      MSG_PRIZE_CHARM },
    { MSG_BOSS_NONE, MSG_BOSS_COLLECTOR, MSG_BOSS_BEAST_PIT, MSG_BOSS_TWINS, MSG_BOSS_FAVORITE, MSG_BOSS_OLD_CHAMPION },
    { MSG_BOSS_NONE_RULE, MSG_BOSS_COLLECTOR_RULE, MSG_BOSS_BEAST_PIT_RULE, MSG_BOSS_TWINS_RULE, MSG_BOSS_FAVORITE_RULE,
      MSG_BOSS_OLD_CHAMPION_RULE },
    { MSG_PRIZE_NONE, MSG_DEMAND_FIRST_BLOOD, MSG_DEMAND_LAST_BLOW, MSG_DEMAND_ALL_BLOOD },
    { MSG_PRIZE_NONE, MSG_TRAIT_VETERANS, MSG_TRAIT_WELL_FED, MSG_TRAIT_SHOWMEN, MSG_TRAIT_DESPERATE, MSG_TRAIT_HIRED_HELP },
};
