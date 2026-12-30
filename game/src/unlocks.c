/* What is locked at first, what opens it, and the bar. unlocks.h tells the rest what to ask. */

#include "unlocks.h"
#include "beasts.h"
#include "chants.h"
#include "gear.h"
#include "houses.h"
#include "packs.h"
#include "pasts.h"
#include "bmitem.h"

#define A_WIN 1
#define AN_END 2
#define POINTS_MOST 999
#define RUN_IS_OVER 0xFF /* gRecord.counted */

/* A row's number is its bit in gRecord.open and gRecord.told, in every save out there. So only ever add at the end, and
   never take one away. The first row of a step of the bar is the one that it is named after. */
CONST_DATA struct Lock gLocks[] = {
    { LOCK_CLASS, JOB_SPEAR, 1 },
    { LOCK_PACK, PACK_STAND_FAST, 1 },
    { LOCK_HOUSE, HOUSE_BEASTMASTER, 2 },
    { LOCK_ITEM, ITEM_RAW_STEAK, 2 },
    { LOCK_PAST, PAST_THIEF, 3 },
    { LOCK_PACK, PACK_JUNK_HEAP, 3 },
    { LOCK_CLASS, JOB_HEXER, 4 },
    { LOCK_PACK, PACK_TROUBLEMAKERS, 4 },
    { LOCK_ITEM, ITEM_FIREBOMB, 4 },
    { LOCK_CHANT, CHANT_STAGEHANDS, 4 },
    { LOCK_HOUSE, HOUSE_STANDARD_BEARER, 5 },
    { LOCK_ITEM, ITEM_HOPLON_SHIELD, 5 },
    { LOCK_ITEM, ITEM_TALL_PLUME, 5 },
    { LOCK_PAST, PAST_BRAWLER, 6 },
    { LOCK_PACK, PACK_DEATH_WISH, 6 },
    { LOCK_ITEM, ITEM_FIREWATER, 6 },
    { LOCK_CHANT, CHANT_SCARS, 6 },
    { LOCK_ITEM, ITEM_YOKE, 6 },
    { LOCK_PACK, PACK_NO_ESCAPE, 7 },
    { LOCK_ITEM, ITEM_SMOKE_BOMB, 7 },
    { LOCK_CHANT, CHANT_TRAP_GALLERY, 7 },
    { LOCK_CLASS, JOB_ENCHANTER, 8 },
    { LOCK_ITEM, ITEM_POWDER_KEG, 8 },
    { LOCK_HOUSE, HOUSE_CROWDPLEASER, 9 },
    { LOCK_PAST, PAST_SCHOLAR, 10 },
    { LOCK_PACK, PACK_TURNCOATS, 10 },
    { LOCK_ITEM, ITEM_UNFINISHED_BOOK, 10 },
    { LOCK_PAST, PAST_PRIEST, 11 },
    { LOCK_PACK, PACK_GRAVE_GOODS, 11 },

    { LOCK_ITEM, ITEM_LANCE_VIDOFNIR, BY_CHALLENGE(CHALLENGE_THREE_PASTS) },
    { LOCK_ITEM, ITEM_DARK_GLEIPNIR, BY_CHALLENGE(CHALLENGE_TWO_AT_ONCE) },
    { LOCK_ITEM, ITEM_LIGHT_IVALDI, BY_CHALLENGE(CHALLENGE_FULL_ROAR) },
    { LOCK_ITEM, ITEM_STAFF_LATONA, BY_CHALLENGE(CHALLENGE_SAVED_THREE) },
    { LOCK_ITEM, ITEM_SWORD_SIEGLINDE, BY_CHALLENGE(CHALLENGE_AROUND_NOBLE) },
    { LOCK_ITEM, ITEM_DRAGONSTONE, BY_CHALLENGE(CHALLENGE_FOUR_FOODS) },
    { LOCK_CHANT, CHANT_SHIELDS_UP, BY_CHALLENGE(CHALLENGE_NOBODY_FELL) },
    { LOCK_CHANT, CHANT_ARM_ME, BY_CHALLENGE(CHALLENGE_OFF_THE_SAND) },
    { LOCK_CHANT, CHANT_SEASON_TICKETS, BY_CHALLENGE(CHALLENGE_NO_ROAR_SPENT) },
    { LOCK_ITEM, ITEM_BROKEN_CHAIN, BY_CHALLENGE(CHALLENGE_ALL_SPARED) },
    { LOCK_PERSON, PID_DUNMAR, BY_CHALLENGE(CHALLENGE_FREEDOM) },
    { LOCK_PERSON, PID_MARREK, BY_CHALLENGE(CHALLENGE_FIVE_SPARED) },
    { LOCK_PERSON, PID_ASH, BY_CHALLENGE(CHALLENGE_LAST_STANDING) },
    { LOCK_PERSON, PID_LARK, BY_CHALLENGE(CHALLENGE_THREE_DEMANDS) },
    { LOCK_BEAST, BEAST_WINGED, BY_CHALLENGE(CHALLENGE_BEAT_WINGED) },
    { LOCK_BEAST, BEAST_HORNED, BY_CHALLENGE(CHALLENGE_BEAT_HORNED) },
    { LOCK_LEGENDS, 0, BY_CHALLENGE(CHALLENGE_FIGHT_SIX) },
    { LOCK_QUARTERS, 0, BY_CHALLENGE(CHALLENGE_FREEDOM) },
};

const u8 gLockCount = ARRAY_COUNT(gLocks);

typedef char LocksFit[ARRAY_COUNT(gLocks) <= sizeof(gRecord.open) * 8 ? 1 : -1];

/* How many points there have to be in all */
static CONST_DATA u8 sBar[BAR_STEPS] = { 3, 8, 14, 21, 29, 37, 45, 53, 62, 71, 80 };

/* ---------------------------------------------------------------- what is open */

int Unlock_RowOf(int kind, int what)
{
    int i;

    for (i = 0; i < ARRAY_COUNT(gLocks); i++)
        if (gLocks[i].kind == kind && gLocks[i].what == what)
            return i;

    return -1;
}

bool Unlock_HasRow(int row)
{
    return gRecord.open[row >> 5] >> (row & 31) & 1;
}

bool Unlock_IsOpen(int kind, int what)
{
    int row = Unlock_RowOf(kind, what);

    return row < 0 || Unlock_HasRow(row);
}

bool Unlock_HasItem(int item)
{
    const struct Ware * ware;

    for (ware = gWares; ware->item != 0; ware++)
        if (ware->item == ITEM_INDEX(item))
            return Unlock_IsOpen(LOCK_ITEM, ITEM_INDEX(item)) && Pack_IsOpen(ware->pack);

    return Unlock_IsOpen(LOCK_ITEM, ITEM_INDEX(item));
}

/* Nobody needs a row: they come once both of their pasts and their class are open. Whoever has one comes with that. */
bool Unlock_LetsJoin(int person, int job)
{
    int row = Unlock_RowOf(LOCK_PERSON, person);

    if (row >= 0)
        return Unlock_HasRow(row);

    return Unlock_IsOpen(LOCK_CLASS, job) && Unlock_IsOpen(LOCK_PAST, Past_Of(person, 0))
        && Unlock_IsOpen(LOCK_PAST, Past_Of(person, 1));
}

bool Unlock_IsReached(int opener)
{
    return opener <= BAR_STEPS ? opener <= Bar_Step() : gRecord.done >> (opener - BY_CHALLENGE(0)) & 1;
}

bool Unlock_IsFirstRun(void)
{
    return gRecord.ended == 0;
}

/* ---------------------------------------------------------------- opening */

/* What is open is kept for itself, though it follows from the points and challenges. So a later version can ask for
   more, and whoever had it already keeps it. */
void Unlock_CatchUp(void)
{
    int i;

    for (i = 0; i < ARRAY_COUNT(gLocks); i++)
        if (Unlock_IsReached(gLocks[i].opener))
            gRecord.open[i >> 5] |= 1u << (i & 31);
}

void Challenge_IsDone(int challenge)
{
    if (gRecord.done >> challenge & 1)
        return;

    gRecord.done |= 1u << challenge;
    Unlock_CatchUp();
    Record_Save();
}

int Bar_PointsFor(int step)
{
    return sBar[step - 1];
}

int Bar_Step(void)
{
    int step = 0;

    while (step < BAR_STEPS && gRecord.points >= sBar[step])
        step++;

    return step;
}

static bool IsNew(int run, int counts)
{
    if (gRecord.run != run)
    {
        gRecord.run = run;
        gRecord.counted = 0;
    }

    if (gRecord.counted >= counts)
        return FALSE;

    gRecord.counted = counts;
    return TRUE;
}

static void Earn(int points)
{
    gRecord.points = gRecord.points + points < POINTS_MOST ? gRecord.points + points : POINTS_MOST;
    Unlock_CatchUp();
}

bool Bar_CountWin(int run, int won)
{
    if (!IsNew(run, won))
        return FALSE;

    Earn(A_WIN);
    return TRUE;
}

bool Bar_CountEnd(int run, bool isFree)
{
    if (!IsNew(run, RUN_IS_OVER))
        return FALSE;

    gRecord.ended++;

    if (isFree)
    {
        gRecord.won++;
        gRecord.wonWith |= 1 << gRun.house;
    }

    Earn(AN_END);
    return TRUE;
}
