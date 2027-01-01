/* What the old gambler teaches, and when (docs/arena/TUTORIAL.md). Each lesson comes once, the first time that its moment
   is there. How he talks is in gambler_talk.c. */

#include "gambler.h"
#include "bosses.h"
#include "charms.h"
#include "classes.h"
#include "collector.h"
#include "crowd.h"
#include "crowdpleaser.h"
#include "deeds.h"
#include "floor.h"
#include "gear.h"
#include "houses.h"
#include "pasts.h"
#include "patrons.h"
#include "quarters.h"
#include "rest.h"
#include "road.h"
#include "teams.h"
#include "trouble.h"
#include "unlocks.h"
#include "bm.h"
#include "bmmap.h"
#include "bmitem.h"
#include "bmlib.h"
#include "bmmind.h"
#include "uiselecttarget.h"
#include "bmunit.h"
#include "hardware.h"
#include "player_interface.h"
#include "playerphase.h"
#include "uimenu.h"

#define OURS 16
#define PLAYER_PHASE_ANEW 9 /* a label of the player's phase: the windows in the corners come back, and it waits */
#define SAME_IDLE 4 /* frames. After a longer gap something else was on the screen */

/* struct Lesson, flags */
#define NOT_WITH_BAR 1 /* it isn't true in the Crowdpleaser's house */
#define OF_ARENA 2     /* what the arena holds. It may follow the goal at once */

/* When several are due, the lowest goes first, and of two alike the one that comes first below */
enum
{
    FIRST, /* who is there, and the goal. Between bouts nearly all are the same */
    DANGER,
    NEWS,
    TIP,
    RANKS,
};

/* Where each has its bit in gRecord.taught, so only ever add at the end */
enum
{
    LESSON_COLLECTOR, LESSON_TWINS, LESSON_FAVORITE, LESSON_BEAST_PIT, LESSON_OLD_CHAMPION, LESSON_GIANT,
    LESSON_HALL_CHAMPION, LESSON_BEARER, LESSON_BEASTMASTER, LESSON_CROWDPLEASER,
    LESSON_GOAL, LESSON_ROAR, LESSON_THUMB, LESSON_SINKS /* none, ROAR says it */, LESSON_CRITICALS, LESSON_OFF_BALANCE, LESSON_SURE_CRIT,
    LESSON_ENCORE, LESSON_LOOSE, LESSON_GIFT, LESSON_STRIPES, LESSON_ON_SAND, LESSON_TROUBLES, LESSON_MEDICINE,
    LESSON_TRAPS, LESSON_ENCHANT, LESSON_CURSE, LESSON_DEMAND,
    LESSON_SETUP, LESSON_TWO_HITS, LESSON_PILLAR, LESSON_BRACE, LESSON_SWAP, LESSON_CAPTAIN,
    LESSON_WEAPON, LESSON_WARLORD, LESSON_LEVEL, LESSON_NAME, LESSON_CHANT, LESSON_REWARD, LESSON_REST, LESSON_SHOP,
    LESSON_BIG_SHOP, LESSON_ROAD, LESSON_PASTS, LESSON_DANGER, LESSON_BLOOD, LESSON_CLASS, LESSON_SECOND_CLASS,
    LESSON_LEGEND, LESSON_FULL_TEAM, LESSON_PATRONS, LESSON_OWN_DEAL, LESSON_UNLOCKS, LESSON_QUARTERS, LESSON_CASE,
    LESSONS,
};

struct Lesson
{
    u16 words; /* MSG_. 0: there is none any more */
    u8 place;  /* AT_ */
    u8 rank;
    u8 flags;
    bool (*isDue)(void); /* NULL: whenever the place is there */
};

/* A turn has room for one of each */
#define AS_IT_BEGINS 1 /* nobody has gone yet */
#define LATER 2
#define AFTER_GOAL 4   /* only what the arena holds, and only on the turn with the goal */

struct GamblerTurn
{
    u8 turn;
    u8 taken; /* of these three */
};

RUN_DATA static struct GamblerTurn sTurn = { 0 };
SCRATCH_DATA static u32 sLastIdle = 0;

extern CONST_DATA struct MenuItemDef gSwapCommand;

static bool WasGiven(int lesson)
{
    return gRecord.taught[lesson / 32] >> lesson % 32 & 1;
}

/* ---------------------------------------------------------------- on the sand */

static bool IsUp(struct Unit * unit)
{
    return UNIT_IS_VALID(unit) && !(unit->state & (US_HIDDEN | US_DEAD | US_NOT_DEPLOYED | US_RESCUED | US_BIT16));
}

/* The first of a side for whom this is so */
static bool AnyOf(int faction, bool (*is)(struct Unit * unit))
{
    int i;

    for (i = faction + 1; i <= faction + OURS; i++)
        if (IsUp(GetUnit(i)) && is(GetUnit(i)))
            return TRUE;

    return FALSE;
}

static bool AnyRival(bool (*is)(struct Unit * unit))
{
    return AnyOf(FACTION_RED, is);
}

static bool AnyOfOurs(bool (*is)(struct Unit * unit))
{
    return AnyOf(FACTION_BLUE, is);
}

static bool Collector_IsHere(void)
{
    return Collector_Here() != NULL;
}

static bool IsTwin(struct Unit * unit)
{
    return Twin_Is(unit->pCharacterData->number);
}

static bool Twins_AreHere(void)
{
    return AnyRival(IsTwin);
}

static bool Favorite_IsHere(void)
{
    return gFavorite.unit != 0;
}

static bool IsOfThePit(struct Unit * unit)
{
    int person = unit->pCharacterData->number;

    return person >= PID_PIT_HOUND && person <= PID_PIT_HORNED;
}

static bool Pit_IsHere(void)
{
    return AnyRival(IsOfThePit);
}

static bool IsOldChampion(struct Unit * unit)
{
    return unit->pCharacterData->number == PID_OLD_CHAMPION;
}

static bool OldChampion_IsHere(void)
{
    return AnyRival(IsOldChampion);
}

static bool HasBars(struct Unit * unit)
{
    return Teams_BarsBehind(unit) != 0;
}

static bool Giant_IsHere(void)
{
    return AnyRival(HasBars);
}

static bool IsOfTheHall(struct Unit * unit)
{
    return Team_HeroOf(unit) != NULL;
}

static bool Hall_IsHere(void)
{
    return AnyRival(IsOfTheHall);
}

static bool IsFirstTurn(void)
{
    return gPlaySt.chapterTurnNumber == 1;
}

static bool IsHouse(int house)
{
    return IsFirstTurn() && gBout.fight == FIGHT_OF_RUN && gRun.house == house;
}

static bool Bearer_Begins(void)
{
    return IsHouse(HOUSE_STANDARD_BEARER);
}

static bool Beasts_Begin(void)
{
    return IsHouse(HOUSE_BEASTMASTER);
}

static bool Bar_Begins(void)
{
    return IsHouse(HOUSE_CROWDPLEASER);
}

static bool IsUnderHalf(struct Unit * unit)
{
    return unit->curHP * 2 < unit->maxHP;
}

static bool Thumb_Matters(void)
{
    return Crowd_LivesAt() == ROAR_LIVES && (gPlaySt.chapterTurnNumber >= 3 || AnyOfOurs(IsUnderHalf));
}

static bool Roar_HasSunk(void)
{
    return gPlaySt.chapterTurnNumber >= 2;
}

static bool HasGone(struct Unit * unit)
{
    return (unit->state & US_UNSELECTABLE) != 0;
}

static bool Noble_IsInDanger(void)
{
    struct Unit * noble = GetUnitFromCharId(PID_LORD);

    return noble != NULL && IsUp(noble) && !AnyOfOurs(HasGone) && Rivals_CouldEnd(noble);
}

static bool IsOffBalance(struct Unit * unit)
{
    return Fighter_Of(unit)->offBalance;
}

static bool OffBalance_IsSeen(void)
{
    return AnyRival(IsOffBalance);
}

static bool SureCrit_IsSold(void)
{
    return Crowd_Affords(ROAR_CRIT_COSTS) && AnyRival(IsOffBalance);
}

static bool IsDisarmed(struct Unit * unit)
{
    return Fighter_Of(unit)->disarmed;
}

static bool Weapon_IsLoose(void)
{
    return AnyRival(IsDisarmed);
}

static bool Gift_IsComing(void)
{
    int i;

    for (i = 0; i < MOST_THROWN; i++)
        if (gThrown[i].item != 0 && gThrown[i].from == FROM_GIFT)
            return TRUE;

    return FALSE;
}

static bool Stripes_AreSeen(void)
{
    int y;

    for (y = 0; y < ARENA_ROWS; y++)
        if (gMarkedRows[y] != 0)
            return TRUE;

    return FALSE;
}

static bool Weapon_Lies(void)
{
    int i;

    for (i = 0; i < MOST_SAND; i++)
        if (gSand[i].item != 0 && gSand[i].from == FROM_FALLEN)
            return TRUE;

    return FALSE;
}

static bool HasTrouble(struct Unit * unit)
{
    return Trouble_Count(unit) != 0;
}

static bool Trouble_IsSeen(void)
{
    return AnyRival(HasTrouble);
}

static bool NeedsMedicine(struct Unit * unit)
{
    int i;

    if (!IsUnderHalf(unit) || HasGone(unit))
        return FALSE;

    for (i = 0; i < UNIT_ITEM_COUNT; i++)
        if (GetItemIndex(unit->items[i]) == ITEM_VULNERARY)
            return TRUE;

    return FALSE;
}

static bool Medicine_Helps(void)
{
    return AnyOfOurs(NeedsMedicine);
}

static bool Pillar_Stands(void)
{
    int x, y;

    for (y = 0; y < gBmMapSize.y; y++)
        for (x = 0; x < gBmMapSize.x; x++)
            if (Floor_GroundAt(x, y) == GROUND_PILLAR)
                return TRUE;

    return FALSE;
}

static bool Case_IsFull(void)
{
    return Collector_Here() != NULL && Collector_Shows() != 0;
}

/* ---------------------------------------------------------------- where someone has gone */

/* Whether is() holds for any attack of the active one from where they are now. The practice battle has its numbers, unless
   it is NULL */
static bool AnyAttack(bool (*is)(struct Unit * target))
{
    struct Unit * unit = gActiveUnit;
    int i, slot;
    bool found = FALSE;

    Reach_Of(unit);

    for (i = FACTION_RED + 1; i <= FACTION_RED + OURS && !found; i++)
    {
        struct Unit * target = GetUnit(i);
        int distance;

        if (!IsUp(target))
            continue;

        distance = RECT_DISTANCE(target->xPos, target->yPos, unit->xPos, unit->yPos);

        for (slot = 0; slot < UNIT_ITEM_COUNT && unit->items[slot] != 0 && !found; slot++)
        {
            int item = unit->items[slot];

            if (!CanUnitUseWeapon(unit, item) || distance < GetItemMinRange(item) || distance > GetItemMaxRange(item)
                || Smoke_Stops(item, unit->xPos, unit->yPos, target->xPos, target->yPos))
                continue;

            if (is != NULL)
                BattleGenerateSimulation(unit, target, unit->xPos, unit->yPos, slot);

            found = is == NULL || is(target);
        }
    }

    Reach_Of(NULL);
    return found;
}

static bool Unbalances(struct Unit * target)
{
    return !Fighter_Of(target)->offBalance && Blow_Unbalances(&gBattleActor, &gBattleTarget);
}

static bool SetUp_IsPossible(void)
{
    return WasGiven(LESSON_OFF_BALANCE) && AnyAttack(Unbalances);
}

static bool StrikesTwice(struct Unit * target)
{
    struct BattleHit * strike;
    int strikes = 0, answers = 0;

    for (strike = gBattleHitArray; strike < gBattleHitIterator; strike++)
        if (strike->info & BATTLE_HIT_INFO_RETALIATION)
            answers++;
        else
            strikes++;

    return strikes > 1 || answers > 1;
}

static bool Someone_StrikesTwice(void)
{
    return AnyAttack(StrikesTwice);
}

static bool Trapper_Goes(void)
{
    return Trick_Knows(gActiveUnit, JOB_TRAPPER);
}

static bool Enchanter_Goes(void)
{
    return Trick_Knows(gActiveUnit, JOB_ENCHANTER);
}

static bool Hexer_Goes(void)
{
    return Trick_Knows(gActiveUnit, JOB_HEXER);
}

static bool Nobody_IsInReach(void)
{
    return !AnyAttack(NULL);
}

/* The command lists the partners it finds */
static bool Swap_Helps(void)
{
    int i;

    if (gSwapCommand.isAvailable(&gSwapCommand, 0) != MENU_ENABLED)
        return FALSE;

    if (IsUnderHalf(gActiveUnit))
        return TRUE;

    for (i = 0; i < GetSelectTargetCount(); i++)
        if (IsUnderHalf(GetUnit(GetTarget(i)->uid)))
            return TRUE;

    return FALSE;
}

/* ---------------------------------------------------------------- between bouts */

/* Extra lessons show the same page */
static bool Win_IsShared(void)
{
    return gRun.step == STEP_LEVEL;
}

static bool Someone_HasAName(void)
{
    int i;

    if (!Win_IsShared())
        return FALSE;

    for (i = 0; i < Team_Size(); i++)
        if (Epithet_Count(Team_Get(i)) != 0)
            return TRUE;

    return FALSE;
}

static bool Shop_IsBig(void)
{
    return IS_BIG(gRun.won + 1);
}

static bool Past_IsHadTwice(void)
{
    int past;

    for (past = PAST_NONE + 1; past < PASTS; past++)
        if (Past_Count(past) >= 2)
            return TRUE;

    return FALSE;
}

static bool Danger_IsOpen(int danger)
{
    struct Stop stop;
    int i;

    for (i = 0; i < STOP_BIG; i++)
    {
        Road_StopAt(&stop, CIRCUIT_OF(gRun.won + 1), i);
        if (Road_IsOpen(i) && stop.danger == danger)
            return TRUE;
    }

    return FALSE;
}

/* The first stop that is open is under the hand as the map opens, with its wish */
static bool Wish_IsShown(void)
{
    struct Stop stop;
    int i;

    for (i = 0; i < STOP_BIG; i++)
        if (Road_IsOpen(i) && !Road_NeedsFriend(i))
        {
            Road_StopAt(&stop, CIRCUIT_OF(gRun.won + 1), i);
            return stop.demand != DEMAND_NONE;
        }

    return FALSE;
}

static bool Danger_TwoIsOpen(void)
{
    return Danger_IsOpen(2);
}

static bool Blood_IsOpen(void)
{
    return Danger_IsOpen(3);
}

static bool Team_IsFull(void)
{
    return Team_Size() >= Team_Room();
}

static bool Deal_IsHis(void)
{
    return gDeal.patron == PATRON_GAMBLER;
}

/* ---------------------------------------------------------------- all of them */

static CONST_DATA struct Lesson sLessons[LESSONS] = {
    [LESSON_COLLECTOR] = { MSG_OLDMAN_COLLECTOR, AT_SAND, FIRST, 0, Collector_IsHere },
    [LESSON_TWINS] = { MSG_OLDMAN_TWINS, AT_SAND, FIRST, 0, Twins_AreHere },
    [LESSON_FAVORITE] = { MSG_OLDMAN_FAVORITE, AT_SAND, FIRST, 0, Favorite_IsHere },
    [LESSON_BEAST_PIT] = { MSG_OLDMAN_BEAST_PIT, AT_SAND, FIRST, 0, Pit_IsHere },
    [LESSON_OLD_CHAMPION] = { MSG_OLDMAN_OLD_CHAMPION, AT_SAND, FIRST, 0, OldChampion_IsHere },
    [LESSON_GIANT] = { MSG_OLDMAN_GIANT, AT_SAND, FIRST, 0, Giant_IsHere },
    [LESSON_HALL_CHAMPION] = { MSG_OLDMAN_HALL_CHAMPION, AT_SAND, FIRST, 0, Hall_IsHere },
    [LESSON_BEARER] = { MSG_OLDMAN_BEARER, AT_SAND, FIRST, 0, Bearer_Begins },
    [LESSON_BEASTMASTER] = { MSG_OLDMAN_BEASTMASTER, AT_SAND, FIRST, 0, Beasts_Begin },
    [LESSON_CROWDPLEASER] = { MSG_OLDMAN_CROWDPLEASER, AT_SAND, FIRST, 0, Bar_Begins },
    [LESSON_GOAL] = { MSG_OLDMAN_GOAL, AT_SAND, FIRST, 0, IsFirstTurn },
    [LESSON_ROAR] = { MSG_OLDMAN_ROAR, AT_SAND, NEWS, NOT_WITH_BAR, Roar_HasSunk },
    [LESSON_THUMB] = { MSG_OLDMAN_THUMB, AT_SAND, DANGER, NOT_WITH_BAR, Thumb_Matters },
    [LESSON_CRITICALS] = { MSG_OLDMAN_CRITICALS, AT_SAND, DANGER, NOT_WITH_BAR, Noble_IsInDanger },
    [LESSON_OFF_BALANCE] = { MSG_OLDMAN_OFF_BALANCE, AT_SAND, NEWS, 0, OffBalance_IsSeen },
    [LESSON_SURE_CRIT] = { MSG_OLDMAN_SURE_CRIT, AT_SAND, TIP, NOT_WITH_BAR, SureCrit_IsSold },
    [LESSON_ENCORE] = { MSG_OLDMAN_ENCORE, AT_SAND, TIP, NOT_WITH_BAR, Crowd_SellsEncore },
    [LESSON_LOOSE] = { MSG_OLDMAN_LOOSE, AT_SAND, NEWS, 0, Weapon_IsLoose },
    [LESSON_GIFT] = { MSG_OLDMAN_GIFT, AT_SAND, NEWS, NOT_WITH_BAR, Gift_IsComing },
    [LESSON_STRIPES] = { MSG_OLDMAN_STRIPES, AT_SAND, DANGER, OF_ARENA, Stripes_AreSeen },
    [LESSON_ON_SAND] = { MSG_OLDMAN_ON_SAND, AT_SAND, NEWS, 0, Weapon_Lies },
    [LESSON_TROUBLES] = { MSG_OLDMAN_TROUBLES, AT_SAND, NEWS, 0, Trouble_IsSeen },
    [LESSON_MEDICINE] = { MSG_OLDMAN_MEDICINE, AT_SAND, TIP, NOT_WITH_BAR, Medicine_Helps },
    [LESSON_TRAPS] = { MSG_OLDMAN_TRAPS, AT_CHOOSING, NEWS, 0, Trapper_Goes },
    [LESSON_ENCHANT] = { MSG_OLDMAN_ENCHANT, AT_CHOOSING, NEWS, 0, Enchanter_Goes },
    [LESSON_CURSE] = { MSG_OLDMAN_CURSE, AT_CHOOSING, NEWS, 0, Hexer_Goes },
    [LESSON_DEMAND] = { MSG_OLDMAN_DEMAND, AT_ROAD, NEWS, 0, Wish_IsShown },
    [LESSON_SETUP] = { MSG_OLDMAN_SETUP, AT_CHOOSING, NEWS, 0, SetUp_IsPossible },
    [LESSON_TWO_HITS] = { MSG_OLDMAN_TWO_HITS, AT_CHOOSING, NEWS, 0, Someone_StrikesTwice },
    [LESSON_PILLAR] = { MSG_OLDMAN_PILLAR, AT_SAND, NEWS, OF_ARENA, Pillar_Stands },
    [LESSON_BRACE] = { MSG_OLDMAN_BRACE, AT_CHOOSING, NEWS, 0, Nobody_IsInReach },
    [LESSON_SWAP] = { MSG_OLDMAN_SWAP, AT_CHOOSING, TIP, 0, Swap_Helps },
    [LESSON_CAPTAIN] = { MSG_OLDMAN_CAPTAIN, AT_KNEELING, FIRST, NOT_WITH_BAR },
    [LESSON_WEAPON] = { MSG_OLDMAN_WEAPON, AT_WEAPON },
    [LESSON_WARLORD] = { MSG_OLDMAN_WARLORD, AT_WARLORD },
    [LESSON_LEVEL] = { MSG_OLDMAN_LEVEL, AT_LEVELS, FIRST, 0, Win_IsShared },
    [LESSON_NAME] = { MSG_OLDMAN_NAME, AT_LEVELS, FIRST, 0, Someone_HasAName },
    [LESSON_CHANT] = { MSG_OLDMAN_CHANT, AT_CHANT },
    [LESSON_REWARD] = { MSG_OLDMAN_REWARD, AT_REWARD },
    [LESSON_REST] = { MSG_OLDMAN_REST, AT_REST, FIRST, NOT_WITH_BAR },
    [LESSON_SHOP] = { MSG_OLDMAN_SHOP, AT_SHOP, FIRST, NOT_WITH_BAR },
    [LESSON_BIG_SHOP] = { MSG_OLDMAN_BIG_SHOP, AT_SHOP, FIRST, 0, Shop_IsBig },
    [LESSON_ROAD] = { MSG_OLDMAN_ROAD, AT_ROAD },
    [LESSON_PASTS] = { MSG_OLDMAN_PASTS, AT_ROAD, TIP, 0, Past_IsHadTwice },
    [LESSON_DANGER] = { MSG_OLDMAN_DANGER, AT_ROAD, TIP, 0, Danger_TwoIsOpen },
    [LESSON_BLOOD] = { MSG_OLDMAN_BLOOD, AT_ROAD, TIP, 0, Blood_IsOpen },
    [LESSON_CLASS] = { MSG_OLDMAN_CLASS, AT_CLASS },
    [LESSON_SECOND_CLASS] = { MSG_OLDMAN_SECOND_CLASS, AT_SECOND_CLASS },
    [LESSON_LEGEND] = { MSG_OLDMAN_LEGEND, AT_LEGEND },
    [LESSON_FULL_TEAM] = { MSG_OLDMAN_FULL_TEAM, AT_RECRUIT, FIRST, 0, Team_IsFull },
    [LESSON_PATRONS] = { MSG_OLDMAN_PATRONS, AT_PATRON },
    [LESSON_OWN_DEAL] = { MSG_OLDMAN_OWN_DEAL, AT_PATRON, FIRST, 0, Deal_IsHis },
    [LESSON_UNLOCKS] = { MSG_OLDMAN_UNLOCKS, AT_NEWS, FIRST, 0, Unlocks_HasNews },
    [LESSON_QUARTERS] = { MSG_OLDMAN_QUARTERS, AT_QUARTERS },
    [LESSON_CASE] = { MSG_OLDMAN_CASE, AT_SAND, DANGER, 0, Case_IsFull },
};

typedef char LessonsFit[LESSONS <= sizeof(gRecord.taught) * 8 ? 1 : -1];

/* ---------------------------------------------------------------- when he speaks */

static bool IsOn(void)
{
    return gRecord.gambler == GAMBLER_TEACHES || gRecord.gambler == GAMBLER_STARTS_OVER;
}

static bool IsInBout(int place)
{
    return place == AT_SAND || place == AT_CHOOSING;
}

/* Which room of the turn this lesson would take */
static int RoomFor(const struct Lesson * lesson, int place)
{
    /* An encore lets the only one who has gone go again, so the later room also stays the later one */
    if (place == AT_CHOOSING || (sTurn.taken & LATER) || AnyOfOurs(HasGone))
        return LATER;

    return (lesson->flags & OF_ARENA) && (sTurn.taken & AFTER_GOAL) ? AFTER_GOAL : AS_IT_BEGINS;
}

/* AFTER_GOAL is there while its bit is set, the others while theirs isn't */
static bool HasRoom(const struct Lesson * lesson, int place)
{
    int room = RoomFor(lesson, place);

    return ((sTurn.taken & room) != 0) == (room == AFTER_GOAL);
}

/* Everyone can brace, and has nobody to hit as a run begins. What else is new then can still be told a turn later */
static bool IsKeptForBrace(const struct Lesson * lesson, int place)
{
    return IsFirstTurn() && !WasGiven(LESSON_BRACE) && lesson != &sLessons[LESSON_BRACE] && lesson->rank != DANGER
        && RoomFor(lesson, place) == LATER;
}

static void TakeRoom(const struct Lesson * lesson, int place)
{
    sTurn.taken ^= RoomFor(lesson, place);

    if (lesson == &sLessons[LESSON_GOAL])
        sTurn.taken |= AFTER_GOAL;
}

void Gambler_BoutBegins(void * nothing)
{
    sTurn.turn = 0;
    sTurn.taken = 0;
}

static bool IsDue(int i, int place)
{
    const struct Lesson * lesson = &sLessons[i];

    return lesson->words != 0 && lesson->place == place && !WasGiven(i) && !((lesson->flags & NOT_WITH_BAR) && Bar_IsHouse())
        && (!IsInBout(place) || (HasRoom(lesson, place) && !IsKeptForBrace(lesson, place))) && (lesson->isDue == NULL || lesson->isDue());
}

bool Gambler_Speaks(int place, struct Text * lines, ProcPtr proc)
{
    int i, rank;

    if (!IsOn())
        return FALSE;

    if (sTurn.turn != gPlaySt.chapterTurnNumber)
    {
        sTurn.turn = gPlaySt.chapterTurnNumber;
        sTurn.taken = 0;
    }

    for (rank = FIRST; rank < RANKS; rank++)
        for (i = 0; i < LESSONS; i++)
        {
            if (sLessons[i].rank != rank || !IsDue(i, place))
                continue;

            if (IsInBout(place))
                TakeRoom(&sLessons[i], place);

            Gambler_Says(sLessons[i].words, lines, IsInBout(place) || place == AT_KNEELING || place == AT_ROAD, proc);
            return TRUE;
        }

    return FALSE;
}

void Gambler_HasSpoken(int message)
{
    int lesson = 0;

    while (lesson < LESSONS && sLessons[lesson].words != message)
        lesson++;

    if (lesson == LESSONS) /* his hello */
        return;

    gRecord.taught[lesson / 32] |= 1 << lesson % 32;
    if (gRecord.gambler == GAMBLER_STARTS_OVER)
        gRecord.gambler = GAMBLER_TEACHES;
    Record_Save();
}

int Gambler_Mode(void)
{
    return gRecord.gambler;
}

void Gambler_SetMode(int mode)
{
    gRecord.gambler = mode;
    if (mode == GAMBLER_STARTS_OVER)
        gRecord.taught[0] = gRecord.taught[1] = 0;
    Record_Save();
}

bool Gambler_HasTaught(void)
{
    return (gRecord.taught[0] | gRecord.taught[1]) != 0;
}

/* ---------------------------------------------------------------- where the game waits for us */

void Old_PlayerPhase_MainIdle(ProcPtr proc);
void Old_PlayerPhase_ApplyUnitMovement(ProcPtr proc);
void EndPlayerPhaseSideWindows(void);

/* Every frame while nobody is picked. He looks around once each time that this begins anew */
void Gambler_WatchesTurn(ProcPtr proc)
{
    bool isNew = GetGameClock() - sLastIdle > SAME_IDLE;

    if (isNew && !DoesBMXFADEExist() && Gambler_Speaks(AT_SAND, NULL, proc))
    {
        EndPlayerPhaseSideWindows();
        Proc_Goto(proc, PLAYER_PHASE_ANEW);
        return;
    }

    if (!DoesBMXFADEExist())
        sLastIdle = GetGameClock(); /* after looking around, which can take a few frames */

    Old_PlayerPhase_MainIdle(proc);
}

/* Someone has walked, and their menu opens next. The game calls this again until it did */
void Gambler_WatchesWalk(ProcPtr proc)
{
    if (gActionData.unitActionType != UNIT_ACTION_TRAPPED && gBmSt.taken_action == 0
        && !(gActiveUnit->state & (US_HAS_MOVED | US_CANTOING)))
    {
        gActiveUnit->xPos = gActionData.xMove;
        gActiveUnit->yPos = gActionData.yMove;

        if (Gambler_Speaks(AT_CHOOSING, NULL, proc))
            return;
    }

    Old_PlayerPhase_ApplyUnitMovement(proc);
}
