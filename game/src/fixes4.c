/* What the playtest of a whole run found: what a charge, the light and Memory
   Lane do next, who lends whom a power, and what a beast has eaten. The other parts are where they belong: twins.c,
   power_strikes.c, rivals.c, road.c, beast_meals.c, gear_hands.c, guide.c and crowdpleaser_words.c. */

#include "beasts.h"
#include "bosses.h"
#include "classes.h"
#include "floor.h"
#include "houses.h"
#include "loot.h"
#include "moving.h"
#include "powers.h"
#include "bm.h"
#include "bmmap.h"
#include "fontgrp.h"
#include "hardware.h"
#include "menu_def.h"
#include "statscreen.h"
#include "uiselecttarget.h"

/* ---------------------------------------------------------------- what comes next, on the sand */

extern struct ProcCmd CONST_DATA gProcScr_TargetSelection[];

/* The rivals behind the one that a legendary Great Knight points at */
static void MarkCharge(void)
{
    struct SelectTargetProc * proc = Proc_Find(gProcScr_TargetSelection);
    struct Unit * to;
    int i, dx, dy;

    if (proc == NULL || proc->currentTarget == NULL || proc->selectRoutines != &gSelectInfo_Attack
        || !Power_IsLegend(gActiveUnit, JOB_GREAT_KNIGHT))
        return;

    to = GetUnit(proc->currentTarget->uid);

    if (to == NULL)
        return;

    dx = to->xPos - gActiveUnit->xPos;
    dy = to->yPos - gActiveUnit->yPos;

    if (ABS(dx) + ABS(dy) != 1)
        return;

    for (i = 1; i <= CHARGE_TILES; i++)
    {
        int x = to->xPos + i * dx;
        int y = to->yPos + i * dy;

        if (x >= 0 && y >= 0 && x < gBmMapSize.x && y < gBmMapSize.y && gBmMapUnit[y][x] != 0
            && UNIT_FACTION(GetUnit(gBmMapUnit[y][x])) == FACTION_RED)
            Mark_Put(x, y);
    }
}

void Fixes4_PutMarks(void)
{
    int left, top, right, bottom;

    MarkCharge();

    if (gPlaySt.faction == FACTION_BLUE && (Light_Next(&left, &top, &right, &bottom) || Memory_Next(&left, &top, &right, &bottom)))
        Frame_Put(left, top, right, bottom);
}

/* ---------------------------------------------------------------- the stat screen */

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
