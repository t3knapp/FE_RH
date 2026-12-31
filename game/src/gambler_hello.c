/* The old gambler's hello: the first page of all, where he asks whether the player is new. */

#include "gambler.h"
#include "page.h"

/* How far it is */
enum
{
    HELLO_BEGINS,
    HELLO_ASKS,
    HELLO_IS_OVER,
};

SCRATCH_DATA static u8 sHello = 0;

bool Gambler_IsNew(void)
{
    return gRecord.gambler == GAMBLER_NOT_ASKED;
}

static int Hello_Count(void)
{
    return 2;
}

static void Hello_Row(int row)
{
    if (sHello != HELLO_BEGINS) /* nothing to read past him */
        Say(row == 0 ? MSG_OLDMAN_ANSWER_TEACH : MSG_OLDMAN_ANSWER_KNOWS);
}

static void Hello_About(int row)
{
    if (sHello != HELLO_BEGINS)
        Say(MSG_OLDMAN_ASKS);
}

static bool Hello_First(ProcPtr proc)
{
    if (sHello != HELLO_BEGINS)
        return FALSE;

    sHello = HELLO_ASKS;
    Gambler_ShowFace(proc); /* he stays while he waits for the answer */
    Page_LetSpeak(proc, MSG_OLDMAN_HELLO);
    return TRUE;
}

static int Hello_Pick(ProcPtr proc, int row)
{
    sHello = HELLO_IS_OVER;
    Gambler_SetMode(row == 0 ? GAMBLER_TEACHES : GAMBLER_QUIET);
    Page_LetSpeak(proc, row == 0 ? MSG_OLDMAN_TEACH : MSG_OLDMAN_KNOWS);
    return PAGE_STAYS;
}

static bool Hello_IsOver(void)
{
    return sHello == HELLO_IS_OVER;
}

static CONST_DATA struct Page sPageHello = {
    .title = MSG_OLDMAN_OPTION,
    .count = Hello_Count,
    .row = Hello_Row,
    .about = Hello_About,
    .first = Hello_First,
    .pick = Hello_Pick,
    .isOver = Hello_IsOver,
    .slow = TRUE,
};

void Hello_Open(ProcPtr proc)
{
    sHello = HELLO_BEGINS;
    Page_Open(&sPageHello, proc);
}
