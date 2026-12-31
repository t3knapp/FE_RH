/* "Is that what you want?": a small page over another one, for a choice that lasts the whole run. */

#include "page.h"

struct Asking
{
    void (*about)(int row);
    void (*yes)(int row);
    int row;
};

SCRATCH_DATA static struct Asking sAsking = { 0 };

static int Ask_Count(void)
{
    return 2;
}

static void Ask_Row(int row)
{
    Say(row == 0 ? MSG_ASK_YES : MSG_ASK_NO);
}

static void Ask_About(int row)
{
    sAsking.about(sAsking.row);
}

static int Ask_Pick(ProcPtr proc, int row)
{
    if (row == 0)
        sAsking.yes(sAsking.row);

    return PAGE_CLOSES;
}

static CONST_DATA struct Page sPageAsk = {
    .title = MSG_ASK_TITLE,
    .count = Ask_Count,
    .row = Ask_Row,
    .about = Ask_About,
    .pick = Ask_Pick,
    .back = Page_CloseAlways,
};

void Page_AskAgain(ProcPtr proc, void (*about)(int row), void (*yes)(int row), int row)
{
    sAsking.about = about;
    sAsking.yes = yes;
    sAsking.row = row;
    Page_Open(&sPageAsk, proc);
}
