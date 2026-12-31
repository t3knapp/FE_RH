/* The pages about what earlier runs opened: the list of everything, and the news. docs/arena/PROGRESSION.md */

#include "unlocks.h"
#include "beasts.h"
#include "chants.h"
#include "houses.h"
#include "packs.h"
#include "page.h"
#include "pasts.h"
#include "run.h"
#include "bmio.h"
#include "bmitem.h"
#include "fontgrp.h"
#include "mu.h"

#define FAR_RIGHT 144 /* where the progress begins */

/* ---------------------------------------------------------------- saying things */

static void SayLocked(const struct Lock * lock)
{
    switch (lock->kind)
    {
    case LOCK_HOUSE:
        House_SayName(lock->what);
        break;

    case LOCK_CLASS:
        Say(GetClassData(lock->what)->nameTextId);
        break;

    case LOCK_PAST:
        Past_SayName(lock->what);
        break;

    case LOCK_PACK:
        Pack_SayName(lock->what);
        break;

    case LOCK_ITEM:
        SayItem(MakeNewItem(lock->what));
        break;

    case LOCK_CHANT:
        SayChant(lock->what);
        break;

    case LOCK_BEAST:
        Say(GetClassData(Beast_Job(lock->what, FALSE))->nameTextId);
        break;

    case LOCK_PERSON:
        Say(GetCharacterData(lock->what)->nameTextId);
        break;

    case LOCK_LEGENDS:
        Say(MSG_UNLOCKS_LEGENDS);
        break;

    case LOCK_QUARTERS:
        Say(MSG_UNLOCKS_QUARTERS);
        break;
    }
}

/* Its name, and what it is where a name doesn't say so: a Thief is a past, and a Hexer a class */
static void SayLockedAndKind(const struct Lock * lock)
{
    static CONST_DATA u16 kinds[LOCK_KINDS] = {
        [LOCK_CLASS] = MSG_UNLOCKS_A_CLASS,
        [LOCK_PAST] = MSG_UNLOCKS_A_PAST,
        [LOCK_PACK] = MSG_UNLOCKS_A_PACK,
        [LOCK_CHANT] = MSG_UNLOCKS_A_CHANT,
        [LOCK_BEAST] = MSG_UNLOCKS_A_BEAST,
    };

    SayLocked(lock);

    if (kinds[lock->kind] != 0)
        Say(kinds[lock->kind]);
}

/* The row-th thing that this opens, or NULL */
static const struct Lock * OpenedBy(int opener, int row)
{
    int i;

    for (i = 0; i < gLockCount; i++)
        if (gLocks[i].opener == opener && row-- == 0)
            return &gLocks[i];

    return NULL;
}

void Unlock_SayOpener(int opener)
{
    if (opener > BAR_STEPS)
    {
        Say(MSG_UNLOCKS_BY_CHALLENGE);
        return;
    }

    Say(MSG_UNLOCKS_AT);
    SayNumber(Bar_PointsFor(opener));
    Say(MSG_UNLOCKS_YOU_HAVE);
    SayNumber(gRecord.points);
    Say(MSG_UNLOCKS_STOP);
}

/* The name of what it opens, or of the first thing, and at the right how far that is */
static void SayOpenerRow(int opener)
{
    int done, of;

    SayColor(Unlock_IsReached(opener) ? TEXT_COLOR_SYSTEM_WHITE : TEXT_COLOR_SYSTEM_GRAY);

    SayLockedAndKind(OpenedBy(opener, 0)); /* everything opens something */

    /* A step of the bar says what else it opens below. A challenge says there what has to be done */
    if (opener > BAR_STEPS && OpenedBy(opener, 1) != NULL)
    {
        Say(MSG_UNLOCKS_AND);
        SayLocked(OpenedBy(opener, 1));
    }

    SayAt(FAR_RIGHT);

    if (Unlock_IsReached(opener))
    {
        SayColor(TEXT_COLOR_SYSTEM_GREEN);
        Say(MSG_UNLOCKS_OPEN);
        return;
    }

    SayColor(TEXT_COLOR_SYSTEM_WHITE);

    if (opener <= BAR_STEPS)
    {
        done = gRecord.points;
        of = Bar_PointsFor(opener);
    }
    else
        done = Challenge_Progress(opener - BY_CHALLENGE(0), &of);

    if (of == 1)
    {
        Say(MSG_UNLOCKS_NOT_YET);
        return;
    }

    SayNumber(done);
    Say(MSG_UNLOCKS_OF);
    SayNumber(of);
}

static void SayWhatComesWithIt(int step)
{
    int i;

    for (i = 1; OpenedBy(step, i) != NULL; i++)
    {
        Say(i == 1 ? MSG_UNLOCKS_WITH : MSG_UNLOCKS_AND);
        SayLocked(OpenedBy(step, i));
    }
}

/* ---------------------------------------------------------------- the list */

static CONST_DATA u16 sChallenges[CHALLENGES] = {
    [CHALLENGE_THREE_PASTS] = MSG_CHALLENGE_THREE_PASTS,
    [CHALLENGE_TWO_AT_ONCE] = MSG_CHALLENGE_TWO_AT_ONCE,
    [CHALLENGE_FULL_ROAR] = MSG_CHALLENGE_FULL_ROAR,
    [CHALLENGE_SAVED_THREE] = MSG_CHALLENGE_SAVED_THREE,
    [CHALLENGE_AROUND_NOBLE] = MSG_CHALLENGE_AROUND_NOBLE,
    [CHALLENGE_FOUR_FOODS] = MSG_CHALLENGE_FOUR_FOODS,
    [CHALLENGE_NOBODY_FELL] = MSG_CHALLENGE_NOBODY_FELL,
    [CHALLENGE_OFF_THE_SAND] = MSG_CHALLENGE_OFF_THE_SAND,
    [CHALLENGE_NO_ROAR_SPENT] = MSG_CHALLENGE_NO_ROAR_SPENT,
    [CHALLENGE_ALL_SPARED] = MSG_CHALLENGE_ALL_SPARED,
    [CHALLENGE_FREEDOM] = MSG_CHALLENGE_FREEDOM,
    [CHALLENGE_FIVE_SPARED] = MSG_CHALLENGE_FIVE_SPARED,
    [CHALLENGE_LAST_STANDING] = MSG_CHALLENGE_LAST_STANDING,
    [CHALLENGE_THREE_DEMANDS] = MSG_CHALLENGE_THREE_DEMANDS,
    [CHALLENGE_BEAT_WINGED] = MSG_CHALLENGE_BEAT_WINGED,
    [CHALLENGE_BEAT_HORNED] = MSG_CHALLENGE_BEAT_HORNED,
    [CHALLENGE_FIGHT_SIX] = MSG_CHALLENGE_FIGHT_SIX,
};

/* What has to be done for it, on this line and the next */
static void SayChallenge(int opener, int line, int color)
{
    SayLine(line);
    SayColor(color);
    Say(sChallenges[opener - BY_CHALLENGE(0)]);
    SayLine(line + 1);
    SayColor(color);
    SaySecond(sChallenges[opener - BY_CHALLENGE(0)]);
}

static int List_Count(void)
{
    return OPENERS;
}

static void List_Row(int row)
{
    SayOpenerRow(row + 1);
}

static void List_About(int row)
{
    int opener = row + 1;

    if (opener > BAR_STEPS)
    {
        SayChallenge(opener, 0, TEXT_COLOR_SYSTEM_WHITE);
        return;
    }

    Unlock_SayOpener(opener);
    SayLine(1);
    SayWhatComesWithIt(opener);
}

static int List_Pick(ProcPtr proc, int row)
{
    return PAGE_REFUSES;
}

static CONST_DATA struct Page sPageList = {
    .title = MSG_UNLOCKS_TITLE,
    .count = List_Count,
    .row = List_Row,
    .about = List_About,
    .pick = List_Pick,
    .back = Page_CloseAlways,
};

void Unlocks_Read(ProcPtr proc)
{
    Page_StartAt(Bar_Step() < BAR_STEPS ? Bar_Step() : 0); /* what the bar opens next */
    Page_Open(&sPageList, proc);
}

/* ---------------------------------------------------------------- the news */

static bool IsNews(int row)
{
    return Unlock_HasRow(row) && !(gRecord.told[row >> 5] >> (row & 31) & 1);
}

/* The number of the row-th thing that is open and wasn't told, or -1 */
static int NewsAt(int row)
{
    int i;

    for (i = 0; i < gLockCount; i++)
        if (IsNews(i) && row-- == 0)
            return i;

    return -1;
}

static int NewsCount(void)
{
    int count = 0;

    while (NewsAt(count) >= 0)
        count++;

    return count;
}

static bool IsBarFull(void)
{
    return Bar_Step() == BAR_STEPS;
}

/* Behind the news: the next step of the bar, if there is one, and the way to the list */
static bool IsNextStep(int row)
{
    return row == NewsCount() && !IsBarFull();
}

static int News_Count(void)
{
    return NewsCount() + !IsBarFull() + 1;
}

static void News_Title(void)
{
    Say(NewsCount() != 0 ? MSG_UNLOCKS_NEWS : MSG_UNLOCKS_NEXT);
}

static void News_Row(int row)
{
    if (NewsAt(row) >= 0)
        SayLockedAndKind(&gLocks[NewsAt(row)]);
    else if (IsNextStep(row))
        SayOpenerRow(Bar_Step() + 1);
    else
    {
        SayColor(TEXT_COLOR_SYSTEM_GOLD);
        Say(MSG_UNLOCKS_ALL);
    }
}

static void News_About(int row)
{
    static CONST_DATA u16 what[LOCK_KINDS] = {
        [LOCK_HOUSE] = MSG_UNLOCKED_HOUSE,
        [LOCK_CLASS] = MSG_UNLOCKED_CLASS,
        [LOCK_PAST] = MSG_UNLOCKED_PAST,
        [LOCK_PACK] = MSG_UNLOCKED_PACK,
        [LOCK_ITEM] = MSG_UNLOCKED_ITEM,
        [LOCK_CHANT] = MSG_UNLOCKED_CHANT,
        [LOCK_BEAST] = MSG_UNLOCKED_BEAST,
        [LOCK_PERSON] = MSG_UNLOCKED_PERSON,
        [LOCK_LEGENDS] = MSG_UNLOCKED_LEGENDS,
        [LOCK_QUARTERS] = MSG_UNLOCKED_QUARTERS,
    };
    const struct Lock * lock;

    if (NewsAt(row) >= 0)
    {
        lock = &gLocks[NewsAt(row)];
        Say(what[lock->kind]);

        if (lock->opener > BAR_STEPS)
        {
            SayChallenge(lock->opener, 1, TEXT_COLOR_SYSTEM_GRAY);
            return;
        }

        SayLine(1);
        SayColor(TEXT_COLOR_SYSTEM_GRAY);
        Say(MSG_UNLOCKED_BY_BAR);
        SayNumber(Bar_PointsFor(lock->opener));
        Say(MSG_UNLOCKED_POINTS);
    }
    else if (IsNextStep(row))
    {
        Say(MSG_UNLOCKS_HOW);
        SayLine(1);
        SayWhatComesWithIt(Bar_Step() + 1);
    }
    else
        Say(MSG_TEAM_UNLOCKS_HELP);
}

static int News_Back(ProcPtr proc)
{
    int i;

    for (i = 0; i < ARRAY_COUNT(gRecord.told); i++)
        gRecord.told[i] = gRecord.open[i];

    Record_Save();
    return PAGE_CLOSES;
}

static int News_Pick(ProcPtr proc, int row)
{
    if (NewsAt(row) >= 0 || IsNextStep(row))
        return News_Back(proc);

    Unlocks_Read(proc);
    return PAGE_STAYS;
}

static CONST_DATA struct Page sPageNews = {
    .tall = TRUE,
    .sayTitle = News_Title,
    .count = News_Count,
    .row = News_Row,
    .about = News_About,
    .pick = News_Pick,
    .back = News_Back,
    .slow = TRUE,
    .lessons = AT_NEWS,
};

bool Unlocks_HasNews(void)
{
    return NewsCount() != 0;
}

void Unlocks_TellNews(ProcPtr proc)
{
    if (NewsCount() != 0)
        Page_Open(&sPageNews, proc);
}

void Unlocks_TellEnd(ProcPtr proc)
{
    if (NewsCount() != 0 || !IsBarFull())
        Page_Open(&sPageNews, proc);
}
