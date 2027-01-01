/* Promotions: the picks at levels 4 and 6, the one legend after the second boss, and what they give.
   docs/arena/GROWTH.md and REWARDS.md

   Nothing is kept of a pick that waits: it is due as long as someone has the level and lacks the class, or the run
   has had no legend. So switching off on the page brings the same page back. */

#include "classes.h"
#include "crowdpleaser.h"
#include "beasts.h"
#include "deeds.h"
#include "mastery.h"
#include "page.h"
#include "power_words.h"
#include "rest.h"
#include "unlocks.h"
#include "fontgrp.h"

#define LEGEND_AFTER 6 /* bouts won: the second boss */
#define HEALTH_MOST 63
#define STAT_MOST 31

enum
{
    DUE_NOTHING,
    DUE_FIRST,
    DUE_SECOND,
    DUE_LEGEND,
};

/* What someone has, to show beside what they get */
struct Numbers
{
    u8 stats[6]; /* health, power, skill, speed, defense, resistance */
    u8 movement;
};

struct Promotion
{
    u8 place; /* in the team */
    u8 due;   /* DUE_ */
    u8 job;   /* what was picked */
    u8 count;
    u8 offers[3];
    struct Numbers before;
};

SCRATCH_DATA static struct Promotion sNow = { 0 };

bool Class_IsOpen(int job)
{
    return Unlock_IsOpen(LOCK_CLASS, job);
}

/* ---------------------------------------------------------------- what is due */

int Class_Picks(struct Unit * unit, const struct Mate * mate)
{
    if (Is_Beast(unit))
        return (Beast_Form(mate, 0) != FORM_NONE) + (Beast_Form(mate, 1) != FORM_NONE) + (Beast_Legend(mate) != FORM_NONE);

    return (Class_First(unit) != 0) + (mate->second != 0) + (mate->legend != 0);
}

static int DueFor(struct Unit * unit, const struct Mate * mate)
{
    if (mate->start == 0)
        return DUE_NOTHING;

    switch (Class_Picks(unit, mate))
    {
    case 0:
        return unit->level >= FIRST_LEVEL ? DUE_FIRST : DUE_NOTHING;

    case 1:
        return unit->level >= SECOND_LEVEL ? DUE_SECOND : DUE_NOTHING;
    }

    return DUE_NOTHING;
}

static const struct Path * PathOf(int start)
{
    const struct Path * path = gPaths;

    while (path->from != start && path->from != 0)
        path++;

    return path;
}

int Class_Offers(struct Unit * unit, const struct Mate * mate, u8 * offers)
{
    const struct Path * path = PathOf(Class_Start(unit, mate));
    int i, count = 0;

    if (Is_Beast(unit))
    {
        if (Beast_Form(mate, 1) == FORM_NONE)
            return Beast_Offers(mate, offers);

        offers[0] = Beast_Form(mate, 0);
        offers[1] = Beast_Form(mate, 1);
        return offers[0] == offers[1] ? 1 : 2;
    }

    if (mate->second != 0)
    {
        offers[0] = Class_First(unit);
        offers[1] = mate->second;
        return 2;
    }

    for (i = 0; i < 3; i++)
        if (path->to[i] != Class_First(unit) && Class_IsOpen(path->to[i]))
            offers[count++] = path->to[i];

    return count;
}

void Class_SayOffer(struct Unit * unit, int offer)
{
    if (Is_Beast(unit))
        Form_Name(offer);
    else
        Say(GetClassData(offer)->nameTextId);
}

/* FALSE if nobody has anything to pick */
static bool FindNext(struct Promotion * found)
{
    int i;

    for (i = 0; i < gRun.size; i++)
    {
        struct Unit * unit = Team_Get(i);

        found->place = i;
        found->due = DueFor(unit, Team_Mate(unit));
        found->count = found->due != DUE_NOTHING ? Class_Offers(unit, Team_Mate(unit), found->offers) : 0;

        if (found->count != 0)
            return TRUE;
    }

    return FALSE;
}

/* Only someone with two powers has one to make a legend's */
static bool CanBeLegend(int place)
{
    struct Unit * unit = Team_Get(place);

    return Class_Picks(unit, Team_Mate(unit)) == 2;
}

static bool Legend_IsDue(void)
{
    int i;

    if (gRun.won < LEGEND_AFTER || gRun.hadLegend)
        return FALSE;

    for (i = 0; i < gRun.size; i++)
        if (CanBeLegend(i))
            return TRUE;

    return FALSE;
}

bool Promote_IsDue(void)
{
    struct Promotion found;

    return FindNext(&found) || Legend_IsDue();
}

/* ---------------------------------------------------------------- what it gives */

static void Raise(struct Unit * unit, const s8 * gains)
{
    s8 * stats[6];
    int i;

    stats[0] = &unit->maxHP;
    stats[1] = &unit->pow;
    stats[2] = &unit->skl;
    stats[3] = &unit->spd;
    stats[4] = &unit->def;
    stats[5] = &unit->res;

    for (i = 0; i < 6; i++)
    {
        int most = i == 0 ? HEALTH_MOST : STAT_MOST;
        int now = *stats[i] + gains[i];

        if (now > most)
            now = most;
        if (i == 0)
            unit->curHP += now - *stats[0];
        *stats[i] = now;
    }
}

static const struct Gains * GainsOf(int job)
{
    const struct Gains * gains = gGains;

    while (gains->job != job && gains->job != 0)
        gains++;

    return gains;
}

/* The same for every kind. docs/arena/HOUSES.md */
static void TakeForm(struct Unit * unit, struct Mate * mate, int due, int form)
{
    static CONST_DATA s8 gains[][6] = {
        [DUE_FIRST] = { 4, 3, 1, 2, 2, 1 },
        [DUE_SECOND] = { 6, 4, 2, 4, 3, 1 },
        [DUE_LEGEND] = { 5, 3, 1, 2, 2, 1 },
    };

    if (due == DUE_LEGEND)
        Beast_SetLegend(mate, form);
    else
        Beast_SetForm(mate, due == DUE_SECOND, form);

    if (due == DUE_SECOND)
        unit->pClassData = GetClassData(Beast_Job(Beast_KindOf(unit), TRUE));

    Raise(unit, gains[due]);
}

/* The first pick is a new class, with its figure and its weapons. The second adds only its power and numbers. */
static void Become(struct Unit * unit, struct Mate * mate, int due, int job)
{
    int i;

    if (Is_Beast(unit))
        TakeForm(unit, mate, due, job);
    else if (due == DUE_FIRST)
    {
        unit->pClassData = GetClassData(job);

        for (i = 0; i < 8; i++)
            if (unit->ranks[i] < unit->pClassData->baseRanks[i])
                unit->ranks[i] = unit->pClassData->baseRanks[i];

        Raise(unit, GainsOf(job)->first);
    }
    else if (due == DUE_SECOND)
    {
        mate->second = job;
        Raise(unit, GainsOf(job)->second);
    }
    else
    {
        mate->legend = job;
        Raise(unit, gLegendGains);
    }
}

void Promote_Recruit(struct Unit * unit, struct Mate * mate, int level, const struct Hero * as)
{
    static CONST_DATA u8 steps[] = { FIRST_LEVEL, SECOND_LEVEL };
    int i, due;
    u8 offers[3];

    for (i = 0; i < ARRAY_COUNT(steps) && level >= steps[i]; i++)
    {
        Level_Reach(unit, steps[i]);
        due = DueFor(unit, mate);
        if (due != DUE_NOTHING && as != NULL)
            Become(unit, mate, due, due == DUE_FIRST ? as->as.job : as->as.second);
        else if (due != DUE_NOTHING)
            Become(unit, mate, due, offers[Rest_Roll(Class_Offers(unit, mate, offers))]);
    }

    Level_Reach(unit, level);
}

static void Look(struct Unit * unit, struct Numbers * numbers)
{
    numbers->stats[0] = unit->maxHP;
    numbers->stats[1] = unit->pow;
    numbers->stats[2] = unit->skl;
    numbers->stats[3] = unit->spd;
    numbers->stats[4] = unit->def;
    numbers->stats[5] = unit->res;
    numbers->movement = UNIT_MOV(unit);
}

/* ---------------------------------------------------------------- the page that asks */

static struct Unit * Who(void)
{
    return Team_Get(sNow.place);
}

static int Pick_Count(void)
{
    return sNow.count;
}

static void Pick_Row(int row)
{
    static CONST_DATA u16 marks[] = { 0, 0, MSG_PICK_ALSO, MSG_PICK_LEGEND };

    if (marks[sNow.due] != 0 && (sNow.due == DUE_LEGEND || !Is_Beast(Who())))
        Say(marks[sNow.due]);

    Class_SayOffer(Who(), sNow.offers[row]);
}

static void Pick_About(int row)
{
    if (Is_Beast(Who()))
        Form_Say(sNow.offers[row], sNow.due == DUE_LEGEND);
    else if (sNow.due == DUE_SECOND)
        Power_SayAsSecond(sNow.offers[row]);
    else
        Power_Say(sNow.offers[row], sNow.due == DUE_LEGEND);
}

/* Who it is, and the weapons that come with a first class */
static void Pick_Beside(int row)
{
    static CONST_DATA u16 kinds[] = {
        MSG_WIELDS_SWORD, MSG_WIELDS_LANCE, MSG_WIELDS_AXE, MSG_WIELDS_BOW, MSG_WIELDS_STAFF, MSG_WIELDS_ANIMA, MSG_WIELDS_LIGHT,
        MSG_WIELDS_DARK,
    };
    const struct ClassData * job;
    int i, line = 2;

    SayFace(Who());

    if (sNow.due != DUE_FIRST || Is_Beast(Who()))
    {
        SayName(Who());
        return;
    }

    job = GetClassData(sNow.offers[row]);

    for (i = 0; i < 8 && line < 5; i++)
        if (job->baseRanks[i] != 0)
        {
            SayLine(line++);
            Say(kinds[i]);
        }
}

static int Pick_Picks(ProcPtr proc, int row)
{
    struct Unit * unit = Who();
    const struct ClassData * before = unit->pClassData;

    Look(unit, &sNow.before);
    sNow.job = sNow.offers[row];
    Become(unit, Team_Mate(unit), sNow.due, sNow.job);

    if (unit->pClassData != before)
        Mastery_ClassChanged(unit, before);

    if (sNow.due == DUE_LEGEND)
        gRun.hadLegend = TRUE;

    Run_Save();
    return PAGE_CLOSES;
}

/* From the powers of a legend back to who it is */
static int Pick_Back(ProcPtr proc)
{
    return sNow.due == DUE_LEGEND ? PAGE_CLOSES : PAGE_REFUSES;
}

/* Beside the list are the weapons of a first class, with no room for whose it is */
static void Pick_FirstTitle(void)
{
    Say(MSG_PICK_FIRST_TITLE);
    SayName(Who());
}

#define PICK_PAGE(name, at) \
    { \
        .title = name, .side = TRUE, .count = Pick_Count, .row = Pick_Row, .about = Pick_About, \
        .beside = Pick_Beside, .pick = Pick_Picks, .back = Pick_Back, .lessons = at, \
    }

static CONST_DATA struct Page sPagePick[] = {
    [DUE_FIRST] = {
        .sayTitle = Pick_FirstTitle, .side = TRUE, .count = Pick_Count, .row = Pick_Row, .about = Pick_About,
        .beside = Pick_Beside, .pick = Pick_Picks, .back = Pick_Back, .lessons = AT_CLASS,
    },
    [DUE_SECOND] = PICK_PAGE(MSG_PICK_SECOND_TITLE, AT_SECOND_CLASS),
    [DUE_LEGEND] = PICK_PAGE(MSG_PICK_LEGEND_TITLE, AT_NOTHING),
};

static CONST_DATA struct Page sPageForm[] = {
    [DUE_FIRST] = PICK_PAGE(MSG_PICK_FORM_TITLE, AT_NOTHING),
    [DUE_SECOND] = PICK_PAGE(MSG_PICK_FORM_SECOND_TITLE, AT_NOTHING),
    [DUE_LEGEND] = PICK_PAGE(MSG_PICK_FORM_LEGEND_TITLE, AT_NOTHING),
};

/* ---------------------------------------------------------------- the page that asks who the legend is */

static int Legend_Count(void)
{
    return gRun.size;
}

static void Legend_Row(int row)
{
    if (!CanBeLegend(row))
        SayColor(TEXT_COLOR_SYSTEM_GRAY);

    SayName(Team_Get(row));
}

/* Both powers, one a line */
static void Legend_About(int row)
{
    struct Unit * unit = Team_Get(row);
    u8 offers[3];
    int i, count;

    if (!CanBeLegend(row))
    {
        Say(MSG_LEGEND_NEEDS);
        return;
    }

    count = Class_Offers(unit, Team_Mate(unit), offers);

    for (i = 0; i < count; i++)
    {
        SayLine(i);
        Say(MSG_PICK_LEGEND);
        Class_SayOffer(unit, offers[i]);
    }
}

static void Legend_Beside(int row)
{
    struct Unit * unit = Team_Get(row);

    SayFace(unit);
    Say(MSG_LEVEL);
    SayNumber(unit->level);
    SayLine(3);
    Level_SayHealth(unit);
}

static int Legend_Picks(ProcPtr proc, int row)
{
    struct Unit * unit = Team_Get(row);

    if (!CanBeLegend(row))
        return PAGE_REFUSES;

    sNow.place = row;
    sNow.due = DUE_LEGEND;
    sNow.count = Class_Offers(unit, Team_Mate(unit), sNow.offers);
    Page_Open(Is_Beast(unit) ? &sPageForm[DUE_LEGEND] : &sPagePick[DUE_LEGEND], proc);
    return PAGE_STAYS;
}

static int Legend_Back(ProcPtr proc)
{
    return PAGE_REFUSES;
}

static bool Legend_IsMade(void)
{
    return gRun.hadLegend;
}

static CONST_DATA struct Page sPageLegend = {
    .title = MSG_LEGEND_TITLE,
    .side = TRUE,
    .count = Legend_Count,
    .row = Legend_Row,
    .about = Legend_About,
    .beside = Legend_Beside,
    .pick = Legend_Picks,
    .back = Legend_Back,
    .isOver = Legend_IsMade,
    .lessons = AT_LEGEND,
};

/* ---------------------------------------------------------------- old and new, side by side */

static int New_Count(void)
{
    return 4;
}

static void SayChange(int name, int before, int now)
{
    Say(name);
    SayNumber(before);

    if (now == before)
        return;

    Say(MSG_NEW_TO);
    SayColor(now > before ? TEXT_COLOR_SYSTEM_GREEN : TEXT_COLOR_SYSTEM_WHITE);
    SayNumber(now);
    SayColor(TEXT_COLOR_SYSTEM_WHITE);
}

static void New_Row(int row)
{
    static CONST_DATA u16 names[] = {
        MSG_NEW_HEALTH, MSG_NEW_POWER, MSG_NEW_SKILL, MSG_NEW_SPEED, MSG_NEW_DEFENSE, MSG_NEW_RESISTANCE,
    };
    struct Numbers now;

    Look(Who(), &now);

    if (row == 3)
    {
        SayChange(MSG_NEW_MOVEMENT, sNow.before.movement, now.movement);
        return;
    }

    if (row == 0 && Bar_IsHouse())
        SayChange(MSG_LEVEL_SHRUGS, Bar_ShrugsOff(sNow.before.stats[0]), Bar_ShrugsOff(now.stats[0]));
    else
        SayChange(names[row * 2], sNow.before.stats[row * 2], now.stats[row * 2]);
    SayAt(104);
    SayChange(names[row * 2 + 1], sNow.before.stats[row * 2 + 1], now.stats[row * 2 + 1]);
}

static bool StartsWithVowel(int message)
{
    const char * letters = "AEIOU";
    char first = *GetStringFromIndex(message);

    while (*letters != 0 && *letters != first)
        letters++;

    return *letters != 0;
}

static void New_About(int row)
{
    static CONST_DATA u16 words[] = { 0, MSG_NEW_IS, MSG_NEW_IS_ALSO, MSG_NEW_IS_LEGEND };

    SayName(Who());
    if (Is_Beast(Who()))
        Say(sNow.due == DUE_LEGEND ? MSG_NEW_FORM_LEGEND : MSG_NEW_FORM);
    else
    {
        Say(words[sNow.due]);
        if (sNow.due != DUE_LEGEND)
            Say(StartsWithVowel(GetClassData(sNow.job)->nameTextId) ? MSG_NEW_AN : MSG_NEW_A);
    }
    Class_SayOffer(Who(), sNow.job);
    Say(MSG_NEW_STOP);
}

static int New_Pick(ProcPtr proc, int row)
{
    return PAGE_CLOSES;
}

static CONST_DATA struct Page sPageNew = {
    .title = MSG_NEW_TITLE,
    .count = New_Count,
    .row = New_Row,
    .about = New_About,
    .pick = New_Pick,
    .back = Page_CloseAlways,
};

/* ---------------------------------------------------------------- one after the other */

static void Promote_Next(ProcPtr proc)
{
    if (FindNext(&sNow))
        Page_Open(Is_Beast(Who()) ? &sPageForm[sNow.due] : &sPagePick[sNow.due], proc);
    else if (Legend_IsDue())
        Page_Open(&sPageLegend, proc);
    else
        Proc_End(proc);
}

static void Promote_Show(ProcPtr proc)
{
    Page_Open(&sPageNew, proc);
}

static CONST_DATA struct ProcCmd sProc_Promote[] = {
PROC_LABEL(0),
    PROC_CALL(Promote_Next),
    PROC_YIELD,
    PROC_CALL(Promote_Show),
    PROC_YIELD,
    PROC_GOTO(0),
    PROC_END
};

void Promote_Open(ProcPtr parent)
{
    if (Promote_IsDue())
        Proc_StartBlocking(sProc_Promote, parent);
}
