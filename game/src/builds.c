/* What pasts, epithets, mastery and Chants share. */

#include "builds.h"
#include "classes.h"
#include "bm.h"
#include "fontgrp.h"
#include "popup.h"
#include "constants/songs.h"

int Build_Place(struct Unit * unit)
{
    int place;

    if (unit == NULL || UNIT_FACTION(unit) != FACTION_BLUE || Is_Risen(unit))
        return -1;

    place = unit->index - 1;
    return place < TEAM_MOST ? place : -1;
}

struct Unit * Build_At(int place)
{
    struct Unit * unit = GetUnit(FACTION_BLUE + 1 + place);

    return UNIT_IS_VALID(unit) && !Is_Risen(unit) ? unit : NULL;
}

bool Build_IsUp(struct Unit * unit)
{
    return UNIT_IS_VALID(unit) && unit->curHP != 0 && !(unit->state & (US_DEAD | US_NOT_DEPLOYED | US_RESCUED));
}

int Build_CountUp(int side)
{
    int i, count = 0;

    for (i = side + 1; i <= side + MOST_FIGHTERS; i++)
        count += Build_IsUp(GetUnit(i));

    return count;
}

int Build_Distance(struct Unit * one, struct Unit * other)
{
    return RECT_DISTANCE(one->xPos, one->yPos, other->xPos, other->yPos);
}

/* ---------------------------------------------------------------- news */

#define MOST_NEWS 6
#define NEWS_FRAMES 100
#define STARTED_BLOCKING 2 /* in proc_flags: the parent waits for it */

struct News
{
    u8 unit;
    u16 message;
    u16 more;
};

/* Never older than one action, so nothing of it is saved. */
SCRATCH_DATA static struct News sNews[MOST_NEWS] = { 0 };
SCRATCH_DATA static u8 sCount = 0;
SCRATCH_DATA static struct PopupInstruction sBox[8] = { 0 }; /* the popup reads it while it is up */

void News_Forget(void)
{
    sCount = 0;
}

void News_Say(struct Unit * unit, int message, int more)
{
    if (sCount == MOST_NEWS)
        return;

    sNews[sCount].unit = unit != NULL ? unit->index : 0;
    sNews[sCount].message = message;
    sNews[sCount].more = more;
    sCount++;
}

static void Put(int * at, int kind, int what)
{
    sBox[*at].opcode = kind;
    sBox[*at].data = what;
    ++*at;
}

static void News_Next(ProcPtr proc)
{
    struct News news;
    int i, at = 0;

    if (sCount == 0)
    {
        Proc_Goto(proc, 1);
        return;
    }

    news = sNews[0];
    sCount--;
    for (i = 0; i < sCount; i++)
        sNews[i] = sNews[i + 1];

    if (news.unit != 0 && !UNIT_IS_VALID(GetUnit(news.unit))) /* a rival who is gone by now has no name any more */
        return;

    Put(&at, POPUP_OP_SOUND, SONG_5A);

    if (news.unit != 0)
    {
        SetPopupUnit(GetUnit(news.unit));
        Put(&at, POPUP_OP_COLOR, TEXT_COLOR_SYSTEM_BLUE);
        Put(&at, POPUP_OP_UNIT_NAME, 0);
    }

    Put(&at, POPUP_OP_COLOR, TEXT_COLOR_SYSTEM_WHITE);
    Put(&at, POPUP_OP_MSG, news.message);

    if (news.more != 0)
    {
        Put(&at, POPUP_OP_COLOR, TEXT_COLOR_SYSTEM_GOLD);
        Put(&at, POPUP_OP_MSG, news.more);
    }

    Put(&at, POPUP_OP_END, 0);
    NewPopup_Simple(sBox, NEWS_FRAMES, 0, proc);
}

/* Others that listen to the same moment may have opened something on the same proc, such as the crowd's gift or a menu.
   All of them run at once, so ours waits until it is the only one. */
static bool News_IsNotAlone(struct Proc * proc)
{
    struct Proc * parent = proc->proc_parent;
    struct Proc * other;

    for (other = parent->proc_child; other != NULL; other = other->proc_prev)
        if (other != proc && other->proc_script != proc->proc_script && (other->proc_flags & STARTED_BLOCKING))
            return TRUE;

    return FALSE;
}

static CONST_DATA struct ProcCmd sNewsProc[] = {
    PROC_SLEEP(1), /* whoever listens behind us opens theirs first */
    PROC_WHILE(News_IsNotAlone),
    PROC_WHILE_EXISTS(ProcScr_Popup), /* someone else's comes first */
PROC_LABEL(0),
    PROC_SLEEP(4),
    PROC_CALL(News_Next),
    PROC_SLEEP(0),
    PROC_GOTO(0),
PROC_LABEL(1),
    PROC_END,
};

void News_Show(ProcPtr proc)
{
    if (sCount != 0)
        Proc_StartBlocking(sNewsProc, proc);
}
