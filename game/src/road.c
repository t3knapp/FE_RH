/* What a circuit's road holds, all of it from the run's seed: arenas, teams, dangers and prizes (PATH.md), and
   the rivals at each stop (TEAMS.md). Nothing is remembered. Asked twice, it answers the same. road_map.c draws. */

#include "road.h"
#include "bosses.h"
#include "houses.h"
#include "bmitem.h"

#define ROAD_STOPS 6 /* without the big one */
#define FIRST_ROUND 3
#define FROM_NOWHERE(to) (5 - (to)) /* the one stop of the first round without a road to it, see ROAD_LEADS */
#define COUNT(list) ((int) (sizeof(list) / sizeof(*(list))))

static CONST_DATA u8 sArenas[] = {
    ARENA_COLONNADE, ARENA_FIRE_LANES, ARENA_CISTERN, ARENA_LIONS_CHAIN, ARENA_SINKING_FLOOR,
};

/* How strong the rivals of each bout are, in hundredths of the tables below. The simulator's, tuned for a typical
   team to win 95% on the road and 80% of the big ones, with hits that can miss: docs/devtools/MISS_SIMS.md. The first is also B67's setting. */
static CONST_DATA u8 sStrength[BOUTS] = {
    FIGHT_1_STRENGTH, 83, 144, 123, 148, 167, 133, 126, 160,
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
    KIND_RUNNER,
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
    { PID_RIVAL_GUARD, JOB_SHIELD, ITEM_LANCE_IRON, ITEM_LANCE_STEEL, 7, 10, { 4, 0, -2, 3, -1, -1 } },
    { PID_RIVAL_ARCHER, JOB_ARCHER, ITEM_BOW_IRON, ITEM_BOW_STEEL, 6, 9, { -3, 0, 0, -1, 1, 0 } },
    { PID_RIVAL_CASTER, JOB_MAGE, ITEM_TRAINING_ANIMA, ITEM_ANIMA_FIRE, 5, 8, { -4, -1, 0, -2, 0, 3 } },
    { PID_RIVAL_RUNNER, JOB_TRAPPER, ITEM_SWORD_IRON, ITEM_SWORD_STEEL, 5, 8, { -3, -2, 3, -1, 0, 0 } },
};

#define SHOOTS(kind) ((kind) == KIND_BOW || (kind) == KIND_MAGE)
#define MOST_SHOOTERS 2 /* in a scratch team */
#define BLOOD_CAPTAIN 130 /* a blood bout's captain, in hundredths, on top of BLOOD_TEAM */

/* Who is in each type of team. The first two after the captain are always from the first list. */
struct Type
{
    u8 signature[3];
    u8 filler[3];
    u8 captain; /* KIND_ */
};

static CONST_DATA struct Type sTypes[] = {
    [TEAM_LONG_REACH] = { { KIND_BOW, KIND_MAGE, KIND_BOW }, { KIND_HEAVY, KIND_MAGE, KIND_LANCE }, KIND_BOW },
    [TEAM_IRON_WALL] = { { KIND_HEAVY, KIND_HEAVY, KIND_HEAVY }, { KIND_AXE, KIND_BOW, KIND_MAGE }, KIND_HEAVY },
    [TEAM_PACK] = { { KIND_SWORD, KIND_RUNNER, KIND_RUNNER }, { KIND_SWORD, KIND_LANCE, KIND_RUNNER }, KIND_SWORD },
    [TEAM_KILLERS] = { { KIND_SWORD, KIND_AXE, KIND_BOW }, { KIND_SWORD, KIND_AXE, KIND_BOW }, KIND_SWORD },
};

static void Shuffle(struct Dice * dice, u8 * list, int size)
{
    int i;

    for (i = size - 1; i > 0; i--)
    {
        int j = Dice_Roll(dice, i + 1);
        u8 kept = list[i];

        list[i] = list[j];
        list[j] = kept;
    }
}

/* ---------------------------------------------------------------- a circuit's stops */

static bool RecruitsFit(int a, int b)
{
    /* In one round, or with no road from one to the other: then four of the six ways meet exactly one (B68) */
    return a / FIRST_ROUND == b / FIRST_ROUND || (a < b ? !ROAD_LEADS(a, b) : !ROAD_LEADS(b, a));
}

static void DealPrizes(struct Dice * dice, struct Stop * stops, int blood)
{
    u8 rest[3] = { PRIZE_TRAINING, PRIZE_PACK, PRIZE_CONSUMABLES };
    int a, b, i, next = 0;

    do
    {
        a = Dice_Roll(dice, ROAD_STOPS);
        b = Dice_Roll(dice, ROAD_STOPS);
    } while (a == b || a == blood || b == blood || !RecruitsFit(a, b));

    Shuffle(dice, rest, COUNT(rest));

    for (i = 0; i < ROAD_STOPS; i++)
        stops[i].prize = i == blood ? PRIZE_ELITE_PACK : i == a || i == b ? PRIZE_RECRUIT : rest[next++];
}

/* No type twice in a circuit. A blood bout is never a scratch team, and a run never starts against the Killers. */
static void DealTypes(struct Dice * dice, struct Stop * stops, int circuit, int blood)
{
    u8 types[ROAD_STOPS] = {
        TEAM_SCRATCH, TEAM_SCRATCH, TEAM_LONG_REACH, TEAM_IRON_WALL, TEAM_PACK, TEAM_KILLERS,
    };
    int i;
    bool good;

    do
    {
        Shuffle(dice, types, ROAD_STOPS);
        good = types[blood] != TEAM_SCRATCH;

        if (circuit == 1)
            for (i = 0; i < FIRST_ROUND; i++)
                good = good && types[i] != TEAM_KILLERS;
    } while (!good);

    for (i = 0; i < ROAD_STOPS; i++)
        stops[i].type = types[i];
}

/* The first three stops have an arena each. The second round has the two others, and one of the first again, at the stop
   that no road leads to from there. So no way meets one twice (B4), and no choice is between two of a kind. */
static void DealArenas(struct Dice * dice, struct Stop * stops)
{
    u8 arenas[COUNT(sArenas)];
    int i, again = Dice_Roll(dice, FIRST_ROUND), next = FIRST_ROUND;

    for (i = 0; i < COUNT(arenas); i++)
        arenas[i] = sArenas[i];

    Shuffle(dice, arenas, COUNT(arenas));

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

static void DealCircuit(struct Stop * stops, int circuit)
{
    struct Dice dice;
    const struct BossFight * boss = BossOf(circuit);
    int i, first, blood, harder;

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

    DealArenas(&dice, stops);
    DealTypes(&dice, stops, circuit, blood);
    DealPrizes(&dice, stops, blood);

    for (i = 0; i < STOPS; i++)
        stops[i].demand = DEMAND_FIRST_BLOOD + Dice_Roll(&dice, DEMAND_ALL_BLOOD);

    /* One of each round is won with the captain. Never a blood bout, nor a run's first. Rolled last, so that the
       rest of the road is as it was without them. */
    for (i = first; i < ROAD_STOPS; i += FIRST_ROUND)
    {
        int place;

        do
            place = i + Dice_Roll(&dice, FIRST_ROUND);
        while (place == blood);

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

bool Road_IsOpen(int place)
{
    switch (gRun.won % BOUTS_A_CIRCUIT)
    {
    case 0:
        return place < FIRST_ROUND;

    case 1:
        return place >= FIRST_ROUND && place < STOP_BIG && ROAD_LEADS(gRun.round1, place);

    default:
        return place == STOP_BIG;
    }
}

/* ---------------------------------------------------------------- the rivals at a stop */

static int Clamp(int n, int most)
{
    return n < 0 ? 0 : n > most ? most : n;
}

static void MakeRival(struct Dice * dice, struct Spawn * spawn, int bout, int number, bool captain, int strength, int type)
{
    const struct Kind * kind = &sKinds[number];
    const u8 * row = captain ? sCaptain[bout - 1] : sOrdinary[bout - 1];
    int n[6];
    int i;

    for (i = 0; i < 5; i++)
        n[i] = (row[i] * strength + 50) / 100 + kind->shape[i];

    n[5] = (row[3] * strength + 50) / 100 / 3 + kind->shape[5];

    if (type == TEAM_KILLERS) /* thin, and out for a critical, which goes by skill */
    {
        n[0] -= KILLERS_LESS_HEALTH;
        n[4] += KILLERS_MORE_SKILL;
    }

    /* Someone set up must still stand, and whoever steps forward must live. docs/devtools/STURDY_SIMS.md */
    n[0] = STURDY_HEALTH(n[0]) + Dice_Roll(dice, 3) - 1;
    n[1] = STURDY_ATTACK(n[1]) + Dice_Roll(dice, 3) - 1;

    CpuFill16(0, spawn, sizeof(*spawn));
    spawn->faction = FACTION_RED;
    spawn->person = captain ? PID_CAPTAIN : kind->person;
    spawn->job = kind->job;
    spawn->level = captain ? bout + CAPTAIN_LEVELS : bout;
    spawn->items[0] = n[1] >= kind->heavyMight ? kind->heavy : kind->light;
    spawn->stats[0] = Clamp(n[0], RIVAL_HEALTH_MOST);
    spawn->stats[1] = Clamp(n[1] - (n[1] >= kind->heavyMight ? kind->heavyMight : kind->lightMight), 31);
    spawn->stats[2] = Clamp(n[4], 31);
    spawn->stats[3] = Clamp(n[2], 31);
    spawn->stats[4] = Clamp(n[3], 31);
    spawn->stats[5] = Clamp(n[5], 31);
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
    spawn->stats[5] = Clamp(n[3] / 3, 31);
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
    int i, shooters = 0;
    u32 met = 1 << KIND_HEAVY; /* the simulator's bosses never had one of those with them */
    int strength = sStrength[bout - 1];

    CpuFill16(0, muster, sizeof(*muster));
    muster->bout = bout;
    muster->place = place;
    Road_StopAt(&muster->stop, CIRCUIT_OF(bout), place);
    if (place == STOP_BIG && BossOf(CIRCUIT_OF(bout)) != NULL)
        strength = BossOf(CIRCUIT_OF(bout))->strength[CIRCUIT_OF(bout) - 1];
    else if (place != STOP_BIG && muster->stop.danger == 3)
        strength = strength * BLOOD_TEAM / 100;

    muster->strength = strength;
    Dice_Start(&dice, ROLL_TEAM, bout * STOPS + place);

    /* Three at first, for a team of three. Danger adds one more, and blood a better captain too. */
    muster->count = bout < BOUTS_A_CIRCUIT ? 3 : 4;
    if (place != STOP_BIG && muster->stop.danger > 1)
        muster->count++;

    if (muster->stop.kind == BOUT_CAPTAIN) /* they don't all have to go down, so there is one more in the way */
        muster->count++;

    for (i = 0; i < muster->count; i++)
    {
        int type = muster->stop.boss == BOSS_OLD_CHAMPION ? ChampionsTeam() : muster->stop.type;
        int kind;

        if (type == TEAM_SCRATCH || type == TEAM_BOSS)
        {
            do
                kind = i == 0 ? KIND_SWORD + Dice_Roll(&dice, KIND_HEAVY + 1) : Dice_Roll(&dice, KIND_RUNNER);
            while ((SHOOTS(kind) && shooters == MOST_SHOOTERS) || (type == TEAM_BOSS && i != 0 && (met & 1 << kind)));

            if (i != 0) /* whoever stands beside a boss is one of a kind */
                met |= 1 << kind;
        }
        else if (i == 0)
            kind = sTypes[type].captain;
        else if (i <= 2)
            kind = sTypes[type].signature[Dice_Roll(&dice, 3)];
        else
            kind = sTypes[type].filler[Dice_Roll(&dice, 3)];

        shooters += SHOOTS(kind);
        MakeRival(&dice, &muster->rivals[i], bout, kind, i == 0,
            i == 0 && muster->stop.danger == 3 && place != STOP_BIG ? strength * BLOOD_CAPTAIN / 100 : strength, type);
    }

    Tell_muster(muster);
}

CONST_DATA struct RoadWords gRoadWords = {
    { MSG_TEAM_SCRATCH, MSG_TEAM_LONG_REACH, MSG_TEAM_IRON_WALL, MSG_TEAM_PACK, MSG_TEAM_KILLERS, MSG_TEAM_BOSS },
    { MSG_PRIZE_NONE, MSG_PRIZE_RECRUIT, MSG_PRIZE_TRAINING, MSG_PRIZE_PACK, MSG_PRIZE_ELITE_PACK, MSG_PRIZE_CONSUMABLES,
      MSG_PRIZE_CHARM },
    { MSG_BOSS_NONE, MSG_BOSS_COLLECTOR, MSG_BOSS_BEAST_PIT, MSG_BOSS_TWINS, MSG_BOSS_FAVORITE, MSG_BOSS_OLD_CHAMPION },
    { MSG_BOSS_NONE_RULE, MSG_BOSS_COLLECTOR_RULE, MSG_BOSS_BEAST_PIT_RULE, MSG_BOSS_TWINS_RULE, MSG_BOSS_FAVORITE_RULE,
      MSG_BOSS_OLD_CHAMPION_RULE },
    { MSG_PRIZE_NONE, MSG_DEMAND_FIRST_BLOOD, MSG_DEMAND_LAST_BLOW, MSG_DEMAND_ALL_BLOOD },
};
