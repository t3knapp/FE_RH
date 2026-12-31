/* The stat screen: what no rule of ours asks for is left out, and in its place stands what a beast has eaten, or
   what the Standard Bearer lends. */

#include "houses.h"
#include "beasts.h"
#include "classes.h"
#include "powers.h"
#include "fontgrp.h"
#include "hardware.h"
#include "statscreen.h"
#include "uiutils.h"

/* Where luck, build and aid were in the original. sPlaces has room for the widest names in the first two. */
#define COLUMN 9
#define ROW 3

static CONST_DATA u8 sPlaces[] = {
    STATSCREEN_TEXT_RESCUENAME, STATSCREEN_TEXT_BWL, STATSCREEN_TEXT_SUPPORT3,
};

static void PutLine(int text, int line, int color, int message)
{
    ClearText(&gStatScreen.text[text]); /* the original's words for this place are in it */
    PutDrawText(&gStatScreen.text[text], gUiTmScratchA + TILEMAP_INDEX(COLUMN, ROW + 2 * line), color, 0, 0,
        GetStringFromIndex(message));
}

static void Stats_PutBelly(const struct Mate * mate)
{
    int i;

    PutLine(STATSCREEN_TEXT_AFFINLABEL, 0, TEXT_COLOR_SYSTEM_GOLD, MSG_STATS_ATE);

    if (Beast_Ate(mate, 0) == FORM_NONE)
        PutLine(sPlaces[0], 1, TEXT_COLOR_SYSTEM_GRAY, MSG_BELLY_EMPTY);

    for (i = 0; i < BELLY; i++)
        if (Beast_Ate(mate, i) != FORM_NONE)
            PutLine(sPlaces[i], 1 + i,
                Beast_Ate(mate, i) == Beast_Form(mate, 0) || Beast_Ate(mate, i) == Beast_Form(mate, 1)
                    ? TEXT_COLOR_SYSTEM_GREEN : TEXT_COLOR_SYSTEM_BLUE,
                Form_Message(Beast_Ate(mate, i)));
}

/* What stands at the noble's side gives them, and only what isn't theirs anyway */
static void Stats_PutLent(struct Unit * unit)
{
    int i, count = 0;

    for (i = 0; i < LENT_MOST; i++)
    {
        int job = Bearer_Lends(i);

        if (job == 0 || Power_Own(unit, job) || !Power_Has(unit, job))
            continue;

        if (count == 0)
            PutLine(STATSCREEN_TEXT_AFFINLABEL, 0, TEXT_COLOR_SYSTEM_GOLD, MSG_STATS_LENT);

        PutLine(sPlaces[count], 1 + count, TEXT_COLOR_SYSTEM_GREEN, GetClassData(job)->nameTextId);
        count++;
    }
}

void Stats_PutOurs(struct Unit * unit)
{
    if (!Is_OurPerson(unit))
        return;

    if (Is_Beast(unit))
        Stats_PutBelly(Team_Mate(unit));
    else
        Stats_PutLent(unit);
}

void Old_DisplayPage0(void);

/* What no rule of ours asks for is not shown: luck, build, aid, who is carried, affinity. */
void Stats_LeaveOut(void)
{
    static CONST_DATA u8 rows[][2] = { { 1, 7 }, { 9, 3 }, { 9, 5 }, { 9, 7 }, { 9, 9 } }; /* left and top, in tiles */
    int i, x, y;

    Old_DisplayPage0();

    for (i = 0; i < ARRAY_COUNT(rows); i++)
        for (y = rows[i][1]; y < rows[i][1] + 2; y++)
            for (x = rows[i][0]; x < rows[i][0] + 8; x++)
                gUiTmScratchA[TILEMAP_INDEX(x, y)] = gUiTmScratchC[TILEMAP_INDEX(x, y)] = 0;

    Stats_PutOurs(gStatScreen.unit);
}
