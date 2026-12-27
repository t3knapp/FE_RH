/* The evening between two battles: spend hours on jobs, then everyone trains.
   Nothing is final until the last unit has chosen what to train, so every choice can be undone. */

#include "global.h"
#include "proc.h"
#include "bmitem.h"
#include "bmunit.h"
#include "event.h"
#include "fontgrp.h"
#include "hardware.h"
#include "uimenu.h"
#include "uiutils.h"
#include "constants/items.h"

#include "generated.h"
#include "chapter.h"

extern CONST_DATA struct UnitDefinition Units_Asleep2[];

enum { PAGE_JOBS, PAGE_WAKE, PAGE_TUTOR, PAGE_TRAIN };

/* The jobs page, from the top. The last entry goes on to training. */
enum { JOB_WAKE, JOB_HEAL, JOB_GATE, JOB_WALL, JOB_MEDICINE, JOB_TUTOR, JOB_DONE };

enum { MOST_AWAKE = 8, PANEL_LINES = 8, HEALED = 3 };

struct EveningProc
{
    PROC_HEADER;

    u8 page;
    u8 cursor;            /* where the next menu starts */
    u8 jobs;              /* one bit for each job taken, except waking */
    u8 woken;             /* one bit for each sleeper, in the order of Units_Asleep2 */
    u8 tutored;           /* who, by character number */
    u8 trainee;
    u8 training[MOST_AWAKE]; /* the subject each has chosen */
    bool8 done;
};

struct PanelProc
{
    PROC_HEADER;

    struct Text lines[PANEL_LINES];
};

static CONST_DATA struct ProcCmd ProcScr_Panel[] = {
    PROC_NAME("Evening panel"),
    PROC_BLOCK,
    PROC_END,
};

static void Evening_Open(struct EveningProc * proc);
static void Evening_Show(struct EveningProc * proc);
static void Evening_Next(struct EveningProc * proc);
static void Evening_Finish(struct EveningProc * proc);

static CONST_DATA struct ProcCmd ProcScr_Evening[] = {
    PROC_NAME("Evening"),
    PROC_CALL(Evening_Open),
PROC_LABEL(0),
    PROC_CALL(Evening_Show),
    PROC_YIELD,
    PROC_CALL(Evening_Next),
    PROC_YIELD,
    PROC_CALL(Evening_Finish),
    PROC_YIELD,
    PROC_END,
};

/* Who is there */

static struct Unit * GetSleeper(int i)
{
    return GetUnitFromCharId(Units_Asleep2[i].charIndex);
}

static int CountSleepers(void)
{
    int i;

    for (i = 0; Units_Asleep2[i].charIndex != 0; i++)
        ;

    return i;
}

static bool IsAwake(struct EveningProc * proc, struct Unit * unit)
{
    int i;

    if (unit->state & US_DEAD)
        return FALSE;

    for (i = 0; i < CountSleepers(); i++)
        if (GetSleeper(i) == unit)
            return proc->woken >> i & 1;

    return TRUE;
}

/* The units who are awake, in order, or NULL after the last one. */
static struct Unit * GetAwake(struct EveningProc * proc, int number)
{
    int i;

    for (i = 1; i < 0x40; i++)
    {
        struct Unit * unit = GetUnit(i);

        if (UNIT_IS_VALID(unit) && IsAwake(proc, unit) && number-- == 0)
            return unit;
    }

    return NULL;
}

static int GetWound(struct Unit * unit)
{
    return GetUnitMaxHp(unit) - unit->supports[UNIT_LEFT_HEALTH];
}

/* The most hurt first. Fills list and returns how many there are, at most HEALED. */
static int GetMostHurt(struct EveningProc * proc, struct Unit ** list)
{
    int count = 0, i, j;
    struct Unit * unit;

    for (i = 0; (unit = GetAwake(proc, i)) != NULL; i++)
    {
        if (GetWound(unit) == 0)
            continue;

        for (j = count; j > 0 && GetWound(list[j - 1]) < GetWound(unit); j--)
            if (j < HEALED)
                list[j] = list[j - 1];

        if (j < HEALED)
            list[j] = unit;

        if (count < HEALED)
            count++;
    }

    return count;
}

/* Two units with room to carry a vulnerary, first those who have none. */
static int GetCarriers(struct EveningProc * proc, struct Unit ** list)
{
    int count = 0, has, i;
    struct Unit * unit;

    for (has = 0; has < 2; has++)
        for (i = 0; (unit = GetAwake(proc, i)) != NULL && count < 2; i++)
            if (UnitHasItem(unit, ITEM_VULNERARY) == has && GetUnitItemCount(unit) < 5)
                list[count++] = unit;

    return count;
}

/* What the evening costs */

static bool IsTaken(struct EveningProc * proc, int job)
{
    return proc->jobs >> job & 1;
}

static bool IsGateWhole(void)
{
    return Siege_Get(SIEGE_GATE_LEFT) != 0 && Siege_Get(SIEGE_GATE_RIGHT) != 0;
}

static int GetHours(struct EveningProc * proc)
{
    int i, hours = EVENING_HOURS;

    if (IsGateWhole())
        hours++;

    if (Siege_Get(SIEGE_CACHE_SALVAGE) || Siege_Get(SIEGE_CACHE_BOW))
        hours++;

    for (i = 0; i < 8; i++)
        hours -= (proc->jobs >> i & 1) + (proc->woken >> i & 1);

    return hours;
}

static int GetSalvage(struct EveningProc * proc)
{
    return Siege_Get(SIEGE_SALVAGE) - REPAIR_SALVAGE * (IsTaken(proc, JOB_GATE) + IsTaken(proc, JOB_WALL));
}

/* Why a job cannot be done tonight, as a message, or 0 if it can. */
static int WhyNot(struct EveningProc * proc, int job)
{
    struct Unit * list[HEALED];

    if (job == JOB_DONE || IsTaken(proc, job))
        return 0;

    if ((job == JOB_WAKE || job == JOB_HEAL) && Siege_Get(SIEGE_SACKED))
        return MSG_EVENING_SACKED;

    if (job == JOB_WAKE && proc->woken != 0)
        return 0; /* there is somebody to let sleep again */

    if (job == JOB_HEAL && GetMostHurt(proc, list) == 0)
        return MSG_EVENING_NOBODY_HURT;

    if (job == JOB_GATE && Siege_Get(SIEGE_GATE_LEFT) == GATE_HEALTH && Siege_Get(SIEGE_GATE_RIGHT) == GATE_HEALTH)
        return MSG_EVENING_GATE_WHOLE;

    if (job == JOB_MEDICINE && Siege_Get(SIEGE_FENN_DEAD))
        return MSG_EVENING_NO_FENN;

    if (GetHours(proc) == 0)
        return MSG_EVENING_NO_HOURS;

    if ((job == JOB_GATE || job == JOB_WALL) && GetSalvage(proc) < REPAIR_SALVAGE)
        return MSG_EVENING_NO_SALVAGE;

    return 0;
}

/* The panel on the right */

static struct PanelProc * GetPanel(void)
{
    return Proc_Find(ProcScr_Panel);
}

static void Write(int line, int x, int color, const char * words)
{
    Text_InsertDrawString(&GetPanel()->lines[line], x, color, words);
}

static void WriteMessage(int line, int color, int message)
{
    const char * words = GetStringFromIndex(message);

    for (; line < PANEL_LINES; line++)
    {
        Write(line, 0, color, words);

        while (*words != 0 && *words != 1)
            words++;

        if (*words++ == 0)
            break;
    }
}

/* Numbers end at x. */
static void WriteNumber(int line, int x, int color, int number)
{
    char digits[4];

    digits[3] = 0;
    digits[2] = '0' + DivRem(number, 10);
    digits[1] = '0' + Div(number, 10);

    if (number >= 10)
        Write(line, x - 12, color, digits + 1);
    else
        Write(line, x - 6, color, digits + 2);
}

static void WriteHealth(int line, struct Unit * unit)
{
    Write(line, 0, TEXT_COLOR_SYSTEM_WHITE, GetStringFromIndex(UNIT_NAME_ID(unit)));
    WriteNumber(line, 64, TEXT_COLOR_SYSTEM_BLUE, unit->supports[UNIT_LEFT_HEALTH]);
    Write(line, 69, TEXT_COLOR_SYSTEM_WHITE, "of");
    WriteNumber(line, 95, TEXT_COLOR_SYSTEM_BLUE, GetUnitMaxHp(unit));
}

static void ClearPanel(void)
{
    int i;

    for (i = 0; i < PANEL_LINES; i++)
        ClearText(&GetPanel()->lines[i]);
}

/* The first line, on every page but training: hours and salvage left. */
static void WriteBudget(struct EveningProc * proc)
{
    Write(0, 0, TEXT_COLOR_SYSTEM_GOLD, "Hours");
    WriteNumber(0, 38, TEXT_COLOR_SYSTEM_BLUE, GetHours(proc));
    Write(0, 52, TEXT_COLOR_SYSTEM_GOLD, "Salvage");
    WriteNumber(0, 98, TEXT_COLOR_SYSTEM_BLUE, GetSalvage(proc));
}

static void WriteGateHalf(int line, const char * name, int health)
{
    Write(line, 0, TEXT_COLOR_SYSTEM_WHITE, name);

    if (health == 0)
    {
        Write(line, 54, TEXT_COLOR_SYSTEM_GOLD, "broken");
        return;
    }

    WriteNumber(line, 64, TEXT_COLOR_SYSTEM_BLUE, health);
    Write(line, 69, TEXT_COLOR_SYSTEM_WHITE, "of");
    WriteNumber(line, 95, TEXT_COLOR_SYSTEM_BLUE, GATE_HEALTH);
}

static void DescribeJob(struct EveningProc * proc, int job)
{
    static const u16 sCosts[] = {
        MSG_COST_WAKE, MSG_COST_HOUR, MSG_COST_REPAIR, MSG_COST_REPAIR, MSG_COST_HOUR, MSG_COST_HOUR, MSG_COST_DONE,
    };
    static const u16 sTexts[] = {
        MSG_JOB_WAKE, MSG_JOB_HEAL, MSG_JOB_GATE, MSG_JOB_WALL, MSG_JOB_MEDICINE, MSG_JOB_TUTOR, MSG_JOB_DONE,
    };
    struct Unit * list[HEALED];
    int why = WhyNot(proc, job);
    int i, count;

    WriteBudget(proc);

    if (IsTaken(proc, job))
        WriteMessage(1, TEXT_COLOR_SYSTEM_GREEN, MSG_COST_TAKEN);
    else if (why != 0)
        WriteMessage(1, TEXT_COLOR_SYSTEM_GRAY, why);
    else
        WriteMessage(1, TEXT_COLOR_SYSTEM_BLUE, sCosts[job]);

    if (why == MSG_EVENING_SACKED)
        return; /* that message is longer than one line */

    WriteMessage(2, TEXT_COLOR_SYSTEM_WHITE, sTexts[job]);

    switch (job)
    {
    case JOB_HEAL:
        count = GetMostHurt(proc, list);
        for (i = 0; i < count; i++)
            WriteHealth(4 + i, list[i]);
        break;

    case JOB_GATE:
        WriteGateHalf(5, "Left half", Siege_Get(SIEGE_GATE_LEFT));
        WriteGateHalf(6, "Right half", Siege_Get(SIEGE_GATE_RIGHT));
        break;

    case JOB_MEDICINE:
        count = GetCarriers(proc, list);
        for (i = 0; i < count; i++)
            Write(5 + i, 0, TEXT_COLOR_SYSTEM_BLUE, GetStringFromIndex(UNIT_NAME_ID(list[i])));
        break;

    case JOB_TUTOR:
        if (IsTaken(proc, job))
            Write(6, 0, TEXT_COLOR_SYSTEM_BLUE,
                GetStringFromIndex(UNIT_NAME_ID(GetUnitFromCharId(proc->tutored))));
        break;
    }
}

static void DescribeSleeper(struct EveningProc * proc, int number)
{
    WriteBudget(proc);

    if (proc->woken >> number & 1)
        WriteMessage(1, TEXT_COLOR_SYSTEM_GREEN, MSG_COST_TAKEN);
    else if (GetHours(proc) == 0)
        WriteMessage(1, TEXT_COLOR_SYSTEM_GRAY, MSG_EVENING_NO_HOURS);
    else
        WriteMessage(1, TEXT_COLOR_SYSTEM_BLUE, MSG_COST_HOUR);

    WriteHealth(2, GetSleeper(number));
    WriteMessage(3, TEXT_COLOR_SYSTEM_WHITE, MSG_SLEEPER_FIRST + number);
}

static const u16 sSubjectNames[] = {
    MSG_SUBJECT_SWORD, MSG_SUBJECT_LANCE, MSG_SUBJECT_AXE, MSG_SUBJECT_ARMOR, MSG_SUBJECT_SIEGE,
};

/* What each subject teaches at D and at C. */
static const u16 sSkills[SUBJECT_COUNT][2] = {
    { MSG_SKILL_SWORD_D, MSG_SKILL_SWORD_C },
    { MSG_SKILL_LANCE_D, MSG_SKILL_LANCE_C },
    { MSG_SKILL_AXE_D, MSG_SKILL_AXE_C },
    { MSG_SKILL_ARMOR_D, 0 },
    { MSG_SKILL_SIEGE_D, 0 },
};

static const char * const sRankNames[] = { "E", "D", "C" };

static void DescribePupil(struct EveningProc * proc, int number)
{
    struct Unit * unit = GetAwake(proc, number);
    int i;

    WriteBudget(proc);

    if (IsTaken(proc, JOB_TUTOR) && proc->tutored == UNIT_CHAR_ID(unit))
        WriteMessage(1, TEXT_COLOR_SYSTEM_GREEN, MSG_COST_TAKEN);
    else
        WriteMessage(1, TEXT_COLOR_SYSTEM_BLUE, MSG_TUTOR_POINTS);

    for (i = 0; i < SUBJECT_COUNT; i++)
    {
        int points = Training_Points(unit, i);
        int after = points + Training_Gain(unit, i, TRUE);
        bool learns = Training_Rank(after) > Training_Rank(points);

        Write(2 + i, 0, TEXT_COLOR_SYSTEM_WHITE, GetStringFromIndex(sSubjectNames[i]));
        WriteNumber(2 + i, 58, TEXT_COLOR_SYSTEM_BLUE, points);
        Write(2 + i, 62, TEXT_COLOR_SYSTEM_WHITE, "to");
        WriteNumber(2 + i, 88, learns ? TEXT_COLOR_SYSTEM_GREEN : TEXT_COLOR_SYSTEM_BLUE, after);
        Write(2 + i, 96, learns ? TEXT_COLOR_SYSTEM_GREEN : TEXT_COLOR_SYSTEM_WHITE, sRankNames[Training_Rank(after)]);
    }
}

static void DescribeSubject(struct EveningProc * proc, int subject)
{
    struct Unit * unit = GetAwake(proc, proc->trainee);
    bool tutored = IsTaken(proc, JOB_TUTOR) && proc->tutored == UNIT_CHAR_ID(unit);
    int points = Training_Points(unit, subject);
    int after = points + Training_Gain(unit, subject, tutored);
    int rank = Training_Rank(after);

    Write(0, 0, TEXT_COLOR_SYSTEM_GOLD, GetStringFromIndex(UNIT_NAME_ID(unit)));
    Write(0, 40, TEXT_COLOR_SYSTEM_GOLD, tutored ? "is tutored" : "trains");

    Write(1, 0, TEXT_COLOR_SYSTEM_WHITE, "Points");
    WriteNumber(1, 58, TEXT_COLOR_SYSTEM_BLUE, points);
    Write(1, 62, TEXT_COLOR_SYSTEM_WHITE, "to");
    WriteNumber(1, 88, TEXT_COLOR_SYSTEM_BLUE, after);
    Write(1, 96, TEXT_COLOR_SYSTEM_WHITE, sRankNames[rank]);

    if (rank > Training_Rank(points))
    {
        WriteMessage(3, TEXT_COLOR_SYSTEM_GREEN, MSG_TRAIN_LEARNS);
        WriteMessage(4, TEXT_COLOR_SYSTEM_WHITE, sSkills[subject][rank - 1]);
    }
    else if (rank < RANK_C && sSkills[subject][rank] != 0)
    {
        WriteMessage(3, TEXT_COLOR_SYSTEM_GRAY, rank == RANK_E ? MSG_TRAIN_NEXT_D : MSG_TRAIN_NEXT_C);
        WriteMessage(4, TEXT_COLOR_SYSTEM_GRAY, sSkills[subject][rank]);
    }
    else
        WriteMessage(3, TEXT_COLOR_SYSTEM_GRAY, MSG_TRAIN_NOTHING);
}

/* The menu on the left. Each page uses the same entries, so the entry's number says what it is. */

static struct EveningProc * GetEvening(void)
{
    return Proc_Find(ProcScr_Evening);
}

static u8 Entry_IsAvailable(const struct MenuItemDef * def, int number)
{
    struct EveningProc * proc = GetEvening();
    bool shown = FALSE;

    switch (proc->page)
    {
    case PAGE_JOBS:
        shown = number <= JOB_DONE;
        break;

    case PAGE_WAKE:
        shown = number < CountSleepers();
        break;

    case PAGE_TUTOR:
        shown = GetAwake(proc, number) != NULL;
        break;

    case PAGE_TRAIN:
        shown = number < SUBJECT_COUNT;
        break;
    }

    return shown ? MENU_ENABLED : MENU_NOTSHOWN;
}

static int Entry_OnDraw(struct MenuProc * menu, struct MenuItemProc * item)
{
    static const u16 sJobNames[] = {
        MSG_NAME_JOB_WAKE, MSG_NAME_JOB_HEAL, MSG_NAME_JOB_GATE, MSG_NAME_JOB_WALL,
        MSG_NAME_JOB_MEDICINE, MSG_NAME_JOB_TUTOR, MSG_NAME_JOB_DONE,
    };
    struct EveningProc * proc = GetEvening();
    int number = item->itemNumber, color = TEXT_COLOR_SYSTEM_WHITE, name = 0;
    struct Unit * unit;

    switch (proc->page)
    {
    case PAGE_JOBS:
        name = sJobNames[number];

        if (IsTaken(proc, number) || (number == JOB_WAKE && proc->woken != 0))
            color = TEXT_COLOR_SYSTEM_GREEN;
        else if (WhyNot(proc, number) != 0)
            color = TEXT_COLOR_SYSTEM_GRAY;
        break;

    case PAGE_WAKE:
        name = UNIT_NAME_ID(GetSleeper(number));

        if (proc->woken >> number & 1)
            color = TEXT_COLOR_SYSTEM_GREEN;
        else if (GetHours(proc) == 0)
            color = TEXT_COLOR_SYSTEM_GRAY;
        break;

    case PAGE_TUTOR:
        unit = GetAwake(proc, number);
        name = UNIT_NAME_ID(unit);

        if (IsTaken(proc, JOB_TUTOR) && proc->tutored == UNIT_CHAR_ID(unit))
            color = TEXT_COLOR_SYSTEM_GREEN;
        break;

    case PAGE_TRAIN:
        unit = GetAwake(proc, proc->trainee);
        name = sSubjectNames[number];
        Text_InsertDrawString(&item->text, 80, TEXT_COLOR_SYSTEM_BLUE,
            sRankNames[Training_Rank(Training_Points(unit, number))]);
        break;
    }

    Text_InsertDrawString(&item->text, 0, color, GetStringFromIndex(name));
    PutText(&item->text, TILEMAP_LOCATED(BG_GetMapBuffer(menu->frontBg), item->xTile, item->yTile));
    return 0;
}

static int Entry_OnSwitchIn(struct MenuProc * menu, struct MenuItemProc * item)
{
    struct EveningProc * proc = GetEvening();

    ClearPanel();

    switch (proc->page)
    {
    case PAGE_JOBS:
        DescribeJob(proc, item->itemNumber);
        break;

    case PAGE_WAKE:
        DescribeSleeper(proc, item->itemNumber);
        break;

    case PAGE_TUTOR:
        DescribePupil(proc, item->itemNumber);
        break;

    case PAGE_TRAIN:
        DescribeSubject(proc, item->itemNumber);
        break;
    }

    return 0;
}

enum {
    ACT_REDRAW = MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6A,
    ACT_BACK = MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6B,
};

static void Turn(struct EveningProc * proc, int page, int cursor)
{
    proc->page = page;
    proc->cursor = cursor;
}

static bool SelectJob(struct EveningProc * proc, int job)
{
    if (WhyNot(proc, job) != 0)
        return FALSE;

    if (job == JOB_WAKE)
        Turn(proc, PAGE_WAKE, 0);
    else if (job == JOB_TUTOR && !IsTaken(proc, job))
        Turn(proc, PAGE_TUTOR, 0);
    else if (job == JOB_DONE)
    {
        proc->trainee = 0;
        Turn(proc, PAGE_TRAIN, 0);
    }
    else
        proc->jobs ^= 1 << job;

    return TRUE;
}

static bool SelectSleeper(struct EveningProc * proc, int number)
{
    bool awake = proc->woken >> number & 1;

    if (!awake && GetHours(proc) == 0)
        return FALSE;

    if (awake && proc->tutored == UNIT_CHAR_ID(GetSleeper(number)))
        proc->jobs &= ~(1 << JOB_TUTOR);

    proc->woken ^= 1 << number;
    return TRUE;
}

static u8 Entry_OnSelected(struct MenuProc * menu, struct MenuItemProc * item)
{
    struct EveningProc * proc = GetEvening();
    int number = item->itemNumber;
    bool possible = TRUE;

    proc->cursor = number;

    switch (proc->page)
    {
    case PAGE_JOBS:
        possible = SelectJob(proc, number);
        break;

    case PAGE_WAKE:
        possible = SelectSleeper(proc, number);
        break;

    case PAGE_TUTOR:
        proc->tutored = UNIT_CHAR_ID(GetAwake(proc, number));
        proc->jobs |= 1 << JOB_TUTOR;
        Turn(proc, PAGE_JOBS, JOB_TUTOR);
        break;

    case PAGE_TRAIN:
        proc->training[proc->trainee++] = number;
        proc->cursor = 0;
        proc->done = GetAwake(proc, proc->trainee) == NULL;
        break;
    }

    return possible ? ACT_REDRAW : MENU_ACT_SND6B;
}

static u8 Evening_OnBPress(struct MenuProc * menu, struct MenuItemProc * item)
{
    struct EveningProc * proc = GetEvening();

    switch (proc->page)
    {
    case PAGE_JOBS:
        return 0;

    case PAGE_WAKE:
        Turn(proc, PAGE_JOBS, JOB_WAKE);
        break;

    case PAGE_TUTOR:
        Turn(proc, PAGE_JOBS, JOB_TUTOR);
        break;

    case PAGE_TRAIN:
        if (proc->trainee == 0)
            Turn(proc, PAGE_JOBS, JOB_DONE);
        else
        {
            proc->trainee--;
            proc->cursor = proc->training[proc->trainee];
        }
        break;
    }

    return ACT_BACK;
}

#define ENTRY { "", 0, 0, 0, 0, Entry_IsAvailable, Entry_OnDraw, Entry_OnSelected, 0, Entry_OnSwitchIn, 0 }

static CONST_DATA struct MenuItemDef sEntries[] = {
    ENTRY, ENTRY, ENTRY, ENTRY, ENTRY, ENTRY, ENTRY, ENTRY, { 0 },
};

static CONST_DATA struct MenuDef sMenu = {
    { 0, 1, 14, 0 }, 0, sEntries, 0, 0, 0, Evening_OnBPress, 0, 0,
};

/* From start to end */

static void Evening_Open(struct EveningProc * proc)
{
    int i;

    proc->page = PAGE_JOBS;
    proc->cursor = 0;
    proc->jobs = 0;
    proc->woken = 0;
    proc->tutored = 0;
    proc->trainee = 0;
    proc->done = FALSE;

    LoadUnits(Units_Asleep2);

    for (i = 0; i < CountSleepers(); i++)
    {
        struct Unit * unit = GetSleeper(i);

        unit->state |= US_HIDDEN | US_NOT_DEPLOYED;
        Training_Begin(unit);
        unit->supports[UNIT_LEFT_HEALTH] = (GetUnitMaxHp(unit) + 1) / 2;
    }

    ResetText();
    LoadUiFrameGraphics();
    Proc_Start(ProcScr_Panel, proc);
}

static void Evening_Show(struct EveningProc * proc)
{
    struct MenuProc * menu;
    int i;

    BG_Fill(gBG0TilemapBuffer, 0);
    BG_Fill(gBG1TilemapBuffer, 0);
    ResetTextFont();

    DrawUiFrame2(14, 1, 16, 18, 0);

    for (i = 0; i < PANEL_LINES; i++)
    {
        InitText(&GetPanel()->lines[i], 14);
        PutText(&GetPanel()->lines[i], TILEMAP_LOCATED(gBG0TilemapBuffer, 15, 2 + i * 2));
    }

    menu = StartMenu(&sMenu, proc);
    menu->itemCurrent = proc->cursor;
    BG_EnableSyncByMask(BG0_SYNC_BIT | BG1_SYNC_BIT);
}

static void Evening_Next(struct EveningProc * proc)
{
    if (!proc->done)
        Proc_Goto(proc, 0);
}

static void Evening_Finish(struct EveningProc * proc)
{
    struct Unit * list[HEALED];
    struct Unit * unit;
    int i, count;

    if (IsTaken(proc, JOB_HEAL))
    {
        count = GetMostHurt(proc, list);

        for (i = 0; i < count; i++)
            list[i]->supports[UNIT_LEFT_HEALTH] = GetUnitMaxHp(list[i]);
    }

    if (IsTaken(proc, JOB_MEDICINE))
    {
        count = GetCarriers(proc, list);

        for (i = 0; i < count; i++)
            UnitAddItem(list[i], MakeNewItem(ITEM_VULNERARY));
    }

    Siege_Set(SIEGE_SALVAGE, GetSalvage(proc));

    if (IsTaken(proc, JOB_GATE))
    {
        Siege_Set(SIEGE_GATE_LEFT, GATE_HEALTH);
        Siege_Set(SIEGE_GATE_RIGHT, GATE_HEALTH);
    }

    if (IsTaken(proc, JOB_WALL))
        Siege_Set(SIEGE_WALL, TRUE);

    for (i = 0; (unit = GetAwake(proc, i)) != NULL; i++)
        Training_Learn(unit, proc->training[i],
            Training_Gain(unit, proc->training[i], IsTaken(proc, JOB_TUTOR) && proc->tutored == UNIT_CHAR_ID(unit)));

    for (i = CountSleepers() - 1; i >= 0; i--)
        if (!(proc->woken >> i & 1))
            ClearUnit(GetSleeper(i));

    BG_Fill(gBG0TilemapBuffer, 0);
    BG_Fill(gBG1TilemapBuffer, 0);
    BG_EnableSyncByMask(BG0_SYNC_BIT | BG1_SYNC_BIT);
}

/* An event calls this and waits until the evening is over. */
void Do_Evening(ProcPtr event)
{
    Proc_StartBlocking(ProcScr_Evening, event);
}
