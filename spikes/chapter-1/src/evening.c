/* The evening between two battles. Mirel, Gunda and Fenn each spend their own hours on jobs, and
   share the salvage. Then everyone trains. Nothing is final until the last unit has chosen what to
   train, so every choice can be undone. */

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

/* The first page lists the three workers, then the tutor and the way to training. */
enum { MIREL, GUNDA, FENN, WORKERS, HOME_TUTOR = WORKERS, HOME_TRAIN, HOME_COUNT };

enum { PAGE_HOME, PAGE_JOBS, PAGE_KIND, PAGE_UNIT, PAGE_TRAIN };

enum {
    JOB_WAKE, /* four, in the order of Units_Asleep2 */
    JOB_HEAL = JOB_WAKE + 4, JOB_STRENGTHEN,
    JOB_GATE, JOB_WALL, JOB_BARRICADE_WEST, JOB_BARRICADE_STAIRS, JOB_MEND, JOB_FIT, JOB_FORGE,
    JOB_RUBBLE, JOB_BATTLEFIELD, JOB_MEDICINE, JOB_VILLAGE, JOB_CAMP,
    JOB_TUTOR,
    JOB_COUNT,
};

enum { FOR_UNIT = 1, GIVES_ITEM = 2, HAS_KINDS = 4 };

static const struct Job
{
    u8 worker, hours;
    s8 salvage; /* what it uses up; Fenn's search brings some instead */
    u8 traits;
    u16 name, text;
} sJobs[JOB_COUNT] = {
    [JOB_WAKE + 0] = { MIREL, 1, 0, 0, MSG_NAME_WREN, MSG_SLEEPER_WREN },
    [JOB_WAKE + 1] = { MIREL, 1, 0, 0, MSG_NAME_PELL, MSG_SLEEPER_PELL },
    [JOB_WAKE + 2] = { MIREL, 1, 0, 0, MSG_NAME_BRAM, MSG_SLEEPER_BRAM },
    [JOB_WAKE + 3] = { MIREL, 1, 0, 0, MSG_NAME_KESH, MSG_SLEEPER_KESH },
    [JOB_HEAL] = { MIREL, 1, 0, 0, MSG_NAME_JOB_HEAL, MSG_JOB_HEAL },
    [JOB_STRENGTHEN] = { MIREL, 1, 0, FOR_UNIT, MSG_NAME_JOB_STRENGTHEN, MSG_JOB_STRENGTHEN },
    [JOB_GATE] = { GUNDA, 1, REPAIR_SALVAGE, 0, MSG_NAME_JOB_GATE, MSG_JOB_GATE },
    [JOB_WALL] = { GUNDA, 1, REPAIR_SALVAGE, 0, MSG_NAME_JOB_WALL, MSG_JOB_WALL },
    [JOB_BARRICADE_WEST] = { GUNDA, 1, BARRICADE_SALVAGE, 0, MSG_NAME_JOB_BARRICADE_WEST, MSG_JOB_BARRICADE_WEST },
    [JOB_BARRICADE_STAIRS] = {
        GUNDA, 1, BARRICADE_SALVAGE, 0, MSG_NAME_JOB_BARRICADE_STAIRS, MSG_JOB_BARRICADE_STAIRS },
    [JOB_MEND] = { GUNDA, 1, MEND_SALVAGE, FOR_UNIT, MSG_NAME_JOB_MEND, MSG_JOB_MEND },
    [JOB_FIT] = { GUNDA, 2, FIT_SALVAGE, FOR_UNIT, MSG_NAME_JOB_FIT, MSG_JOB_FIT },
    [JOB_FORGE] = {
        GUNDA, 1, FORGE_SALVAGE, FOR_UNIT | GIVES_ITEM | HAS_KINDS, MSG_NAME_JOB_FORGE, MSG_JOB_FORGE },
    [JOB_RUBBLE] = { FENN, 1, -RUBBLE_SALVAGE, 0, MSG_NAME_JOB_RUBBLE, MSG_JOB_RUBBLE },
    [JOB_BATTLEFIELD] = {
        FENN, 1, 0, FOR_UNIT | GIVES_ITEM | HAS_KINDS, MSG_NAME_JOB_BATTLEFIELD, MSG_JOB_BATTLEFIELD },
    [JOB_MEDICINE] = { FENN, 1, 0, 0, MSG_NAME_JOB_MEDICINE, MSG_JOB_MEDICINE },
    [JOB_VILLAGE] = { FENN, 2, 0, FOR_UNIT | GIVES_ITEM, MSG_NAME_JOB_VILLAGE, MSG_JOB_VILLAGE },
    [JOB_CAMP] = { FENN, 2, 0, FOR_UNIT | GIVES_ITEM, MSG_NAME_JOB_CAMP, MSG_JOB_CAMP },
    [JOB_TUTOR] = { WORKERS, 0, 0, FOR_UNIT, MSG_NAME_MENU_TUTOR, MSG_MENU_TUTOR },
};

static const u8 sFirstJob[WORKERS + 1] = { JOB_WAKE, JOB_GATE, JOB_RUBBLE, JOB_TUTOR };

static const u8 sForged[] = { ITEM_SWORD_IRON, ITEM_LANCE_IRON, ITEM_AXE_IRON, ITEM_BOW_IRON };
static const u8 sLeftBehind[] = { ITEM_LANCE_STEEL, ITEM_AXE_STEEL }; /* what chapter 1's enemies fought with */

enum { MOST_AWAKE = 8, PANEL_LINES = 8, HEALED = 3 };

struct EveningProc
{
    PROC_HEADER;

    u32 jobs;             /* one bit for each job taken */
    u8 page;
    u8 cursor;            /* where the next menu starts */
    u8 worker;            /* whose jobs are shown */
    u8 job;               /* the job somebody is being picked for */
    u8 kind;              /* the kind of weapon picked for it */
    u8 trainee;
    bool8 done;
    u8 training[MOST_AWAKE]; /* the subject each has chosen */
    u8 target[JOB_COUNT]; /* who each job is for, by character number */
    u8 item[JOB_COUNT];   /* what they were given */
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
            return proc->jobs >> (JOB_WAKE + i) & 1;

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

/* What is left of somebody's wounds once Mirel has done her work. */
static int GetWoundAfter(struct EveningProc * proc, struct Unit * unit)
{
    struct Unit * list[HEALED];
    int i, count = proc->jobs >> JOB_HEAL & 1 ? GetMostHurt(proc, list) : 0;

    for (i = 0; i < count; i++)
        if (list[i] == unit)
            return 0;

    return GetWound(unit);
}

/* Two units with room to carry a vulnerary: the most hurt first, but those who have none before others. */
static int GetCarriers(struct EveningProc * proc, struct Unit ** list)
{
    int count = 0, i;
    struct Unit * unit;

    while (count < 2)
    {
        struct Unit * best = NULL;

        for (i = 0; (unit = GetAwake(proc, i)) != NULL; i++)
        {
            if (GetUnitItemCount(unit) == 5 || (count == 1 && unit == list[0]))
                continue;

            if (best == NULL || UnitHasItem(unit, ITEM_VULNERARY) < UnitHasItem(best, ITEM_VULNERARY)
                || (UnitHasItem(unit, ITEM_VULNERARY) == UnitHasItem(best, ITEM_VULNERARY)
                    && GetWoundAfter(proc, unit) > GetWoundAfter(proc, best)))
                best = unit;
        }

        if (best == NULL)
            break;

        list[count++] = best;
    }

    return count;
}

/* Weapons */

static int GetFullUses(int item)
{
    return GetItemData(ITEM_INDEX(item))->maxUses;
}

/* The place of the weapon that has lost the largest share of its uses, or -1. */
static int GetMostWorn(struct Unit * unit)
{
    int i, worst = -1;

    for (i = 0; i < GetUnitItemCount(unit); i++)
    {
        int item = unit->items[i];

        if (!(GetItemAttributes(item) & IA_WEAPON) || GetItemUses(item) >= GetFullUses(item))
            continue;

        if (worst < 0 || GetItemUses(item) * GetFullUses(unit->items[worst])
                < GetItemUses(unit->items[worst]) * GetFullUses(item))
            worst = i;
    }

    return worst;
}

/* What a job would give, whole or nearly broken. */
static int GetGift(int job, int kind)
{
    switch (job)
    {
    case JOB_FORGE:
        return MakeNewItem(sForged[kind]);

    case JOB_BATTLEFIELD:
        return BATTERED(sLeftBehind[kind]);

    case JOB_VILLAGE:
        return MakeNewItem(ITEM_BOOSTER_HP);

    case JOB_CAMP:
        return BATTERED(ITEM_SWORD_KILLER);
    }

    return 0;
}

static int CountKinds(int job)
{
    return job == JOB_FORGE ? ARRAY_COUNT(sForged) : ARRAY_COUNT(sLeftBehind);
}

/* What the evening costs */

static bool IsTaken(struct EveningProc * proc, int job)
{
    return proc->jobs >> job & 1;
}

static bool IsFor(struct EveningProc * proc, int job, struct Unit * unit)
{
    return IsTaken(proc, job) && proc->target[job] == UNIT_CHAR_ID(unit);
}

static bool IsGateWhole(void)
{
    return Siege_Get(SIEGE_GATE_LEFT) != 0 && Siege_Get(SIEGE_GATE_RIGHT) != 0;
}

static bool HasNobodyDied(void)
{
    int i;

    for (i = 1; i < 0x40; i++)
        if (UNIT_IS_VALID(GetUnit(i)) && (GetUnit(i)->state & US_DEAD))
            return FALSE;

    return TRUE;
}

static int GetHours(struct EveningProc * proc, int worker)
{
    int i, hours = HOURS_EACH;

    if (worker == MIREL && HasNobodyDied())
        hours++;

    if (worker == GUNDA && IsGateWhole())
        hours++;

    if (worker == FENN && (Siege_Get(SIEGE_CACHE_SALVAGE) || Siege_Get(SIEGE_CACHE_BOW)))
        hours++;

    if (worker == GUNDA && Siege_Get(SIEGE_GUNDA_DEAD))
        hours = 1;

    if ((worker == FENN && Siege_Get(SIEGE_FENN_DEAD)) || (worker == MIREL && Siege_Get(SIEGE_SACKED)))
        hours = 0;

    for (i = sFirstJob[worker]; i < sFirstJob[worker + 1]; i++)
        if (IsTaken(proc, i))
            hours -= sJobs[i].hours;

    return hours;
}

static int GetSalvage(struct EveningProc * proc)
{
    int i, salvage = Siege_Get(SIEGE_SALVAGE);

    for (i = 0; i < JOB_COUNT; i++)
        if (IsTaken(proc, i))
            salvage -= sJobs[i].salvage;

    return salvage;
}

/* Why a whole page of jobs is no use tonight, as a message, or 0. */
static int WhyIdle(int worker)
{
    if (worker == MIREL && Siege_Get(SIEGE_SACKED))
        return MSG_EVENING_SACKED;

    if (worker == GUNDA && Siege_Get(SIEGE_GUNDA_DEAD))
        return MSG_EVENING_NO_GUNDA;

    if (worker == FENN && Siege_Get(SIEGE_FENN_DEAD))
        return MSG_EVENING_NO_FENN;

    return 0;
}

/* Why a job cannot be done tonight, or undone, as a message, or 0 if it can. */
static int WhyNot(struct EveningProc * proc, int job)
{
    struct Unit * list[HEALED];

    if (IsTaken(proc, job))
        return GetSalvage(proc) + sJobs[job].salvage < 0 ? MSG_EVENING_SALVAGE_USED : 0;

    if (job == JOB_TUTOR)
        return 0;

    if (WhyIdle(sJobs[job].worker) != 0 && job != JOB_GATE && job != JOB_WALL)
        return WhyIdle(sJobs[job].worker);

    if (job == JOB_HEAL && GetMostHurt(proc, list) == 0)
        return MSG_EVENING_NOBODY_HURT;

    if (job == JOB_GATE && Siege_Get(SIEGE_GATE_LEFT) == GATE_HEALTH && Siege_Get(SIEGE_GATE_RIGHT) == GATE_HEALTH)
        return MSG_EVENING_GATE_WHOLE;

    if (job == JOB_BARRICADE_WEST && IsTaken(proc, JOB_WALL))
        return MSG_EVENING_WALL_DONE;

    if (job == JOB_WALL && IsTaken(proc, JOB_BARRICADE_WEST))
        return MSG_EVENING_BARRICADED;

    if (GetHours(proc, sJobs[job].worker) < sJobs[job].hours)
        return MSG_EVENING_NO_HOURS;

    if (GetSalvage(proc) < sJobs[job].salvage)
        return MSG_EVENING_NO_SALVAGE;

    return 0;
}

/* Why a job cannot be for this unit, or 0. */
static int WhyNotFor(int job, struct Unit * unit)
{
    if (job == JOB_MEND && GetMostWorn(unit) < 0)
        return MSG_EVENING_NOT_WORN;

    if (job == JOB_FIT && GetUnitEquippedWeapon(unit) == 0)
        return MSG_EVENING_NO_WEAPON;

    if ((sJobs[job].traits & GIVES_ITEM) && GetUnitItemCount(unit) == 5)
        return MSG_EVENING_FULL;

    return 0;
}

/* Taking a job and undoing it. Things given are handed over at once, so that Gunda can work on them. */

static void Undo(struct EveningProc * proc, int job)
{
    struct Unit * unit;
    int i;

    if (!IsTaken(proc, job))
        return;

    proc->jobs &= ~(1 << job);

    if (sJobs[job].traits & GIVES_ITEM)
    {
        unit = GetUnitFromCharId(proc->target[job]);

        for (i = GetUnitItemCount(unit) - 1; i >= 0; i--)
        {
            if (ITEM_INDEX(unit->items[i]) != proc->item[job])
                continue;

            UnitRemoveItem(unit, i);
            break;
        }

        /* Gunda may have been working on it. */
        if (IsFor(proc, JOB_MEND, unit))
            Undo(proc, JOB_MEND);

        if (IsFor(proc, JOB_FIT, unit))
            Undo(proc, JOB_FIT);
    }

    if (job < JOB_HEAL) /* back to sleep, so nothing can be for them */
    {
        unit = GetSleeper(job - JOB_WAKE);

        for (i = 0; i < JOB_COUNT; i++)
            if ((sJobs[i].traits & FOR_UNIT) && IsFor(proc, i, unit))
                Undo(proc, i);
    }
}

static void TakeFor(struct EveningProc * proc, int job, struct Unit * unit)
{
    proc->jobs |= 1 << job;
    proc->target[job] = UNIT_CHAR_ID(unit);

    if (sJobs[job].traits & GIVES_ITEM)
    {
        proc->item[job] = ITEM_INDEX(GetGift(job, proc->kind));
        UnitAddItem(unit, GetGift(job, proc->kind));
    }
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

/* The first line, on most pages: one worker's hours, and the salvage they all share. */
static void WriteBudget(struct EveningProc * proc, int worker)
{
    if (worker < WORKERS)
    {
        Write(0, 0, TEXT_COLOR_SYSTEM_GOLD, "Hours");
        WriteNumber(0, 38, TEXT_COLOR_SYSTEM_BLUE, GetHours(proc, worker));
    }

    Write(0, 52, TEXT_COLOR_SYSTEM_GOLD, "Salvage");
    WriteNumber(0, 98, TEXT_COLOR_SYSTEM_BLUE, GetSalvage(proc));
}

static void WriteItem(int line, int item)
{
    Write(line, 0, TEXT_COLOR_SYSTEM_WHITE, GetItemName(item));

    if (!(GetItemAttributes(item) & IA_WEAPON))
        return;

    WriteNumber(line + 1, 12, TEXT_COLOR_SYSTEM_BLUE, GetItemUses(item));
    Write(line + 1, 18, TEXT_COLOR_SYSTEM_WHITE, "of");
    WriteNumber(line + 1, 44, TEXT_COLOR_SYSTEM_BLUE, GetFullUses(item));
    Write(line + 1, 50, TEXT_COLOR_SYSTEM_WHITE, "uses left");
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

/* "2 hours, 1 salvage", or why not, or that it is taken. */
static void WriteCost(struct EveningProc * proc, int line, int job, int why)
{
    int salvage = sJobs[job].salvage;

    if (why != 0)
        WriteMessage(line, TEXT_COLOR_SYSTEM_GRAY, why);
    else if (IsTaken(proc, job))
        WriteMessage(line, TEXT_COLOR_SYSTEM_GREEN, MSG_COST_TAKEN);
    else if (sJobs[job].hours != 0)
    {
        WriteNumber(line, 6, TEXT_COLOR_SYSTEM_BLUE, sJobs[job].hours);
        Write(line, 10, TEXT_COLOR_SYSTEM_BLUE, sJobs[job].hours == 1 ? "hour" : "hours");

        if (salvage > 0)
        {
            WriteNumber(line, 50, TEXT_COLOR_SYSTEM_BLUE, salvage);
            Write(line, 54, TEXT_COLOR_SYSTEM_BLUE, "salvage");
        }
    }
    else
        WriteMessage(line, TEXT_COLOR_SYSTEM_BLUE, MSG_COST_DONE);
}

static const u16 sHomeNames[HOME_COUNT] = {
    MSG_NAME_MIREL, MSG_NAME_GUNDA, MSG_NAME_FENN, MSG_NAME_MENU_TUTOR, MSG_NAME_MENU_TRAIN,
};

static void DescribeHome(struct EveningProc * proc, int entry)
{
    static const u16 sTexts[] = { MSG_MENU_MIREL, MSG_MENU_GUNDA, MSG_MENU_FENN, MSG_MENU_TUTOR, MSG_MENU_TRAIN };
    int i, why = entry < WORKERS ? WhyIdle(entry) : 0;

    WriteBudget(proc, entry);

    if (why != 0)
    {
        WriteMessage(2, TEXT_COLOR_SYSTEM_GRAY, why);
        return;
    }

    WriteMessage(1, TEXT_COLOR_SYSTEM_WHITE, sTexts[entry]);

    if (entry == HOME_TUTOR && IsTaken(proc, JOB_TUTOR))
        Write(5, 0, TEXT_COLOR_SYSTEM_BLUE, GetStringFromIndex(UNIT_NAME_ID(GetUnitFromCharId(proc->target[JOB_TUTOR]))));

    if (entry == HOME_TRAIN)
    {
        for (i = 0; i < WORKERS; i++)
        {
            Write(5 + i, 0, TEXT_COLOR_SYSTEM_WHITE, GetStringFromIndex(sHomeNames[i]));
            WriteNumber(5 + i, 46, TEXT_COLOR_SYSTEM_BLUE, GetHours(proc, i));
            Write(5 + i, 52, TEXT_COLOR_SYSTEM_WHITE, "left");
        }
    }
}

static void DescribeJob(struct EveningProc * proc, int job)
{
    struct Unit * list[HEALED];
    int why = WhyNot(proc, job);
    int i, count;

    WriteBudget(proc, sJobs[job].worker);

    if (why == MSG_EVENING_SACKED || why == MSG_EVENING_NO_GUNDA)
    {
        WriteMessage(1, TEXT_COLOR_SYSTEM_GRAY, why); /* longer than one line */
        return;
    }

    WriteCost(proc, 1, job, why);

    if (job < JOB_HEAL)
    {
        WriteHealth(2, GetSleeper(job - JOB_WAKE));
        WriteMessage(3, TEXT_COLOR_SYSTEM_WHITE, sJobs[job].text);
        return;
    }

    WriteMessage(2, TEXT_COLOR_SYSTEM_WHITE, sJobs[job].text);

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

    default:
        if ((sJobs[job].traits & FOR_UNIT) && IsTaken(proc, job))
            Write(7, 0, TEXT_COLOR_SYSTEM_BLUE,
                GetStringFromIndex(UNIT_NAME_ID(GetUnitFromCharId(proc->target[job]))));
        break;
    }
}

static void DescribeKind(struct EveningProc * proc, int kind)
{
    WriteBudget(proc, sJobs[proc->job].worker);
    WriteCost(proc, 1, proc->job, 0);
    WriteItem(3, GetGift(proc->job, kind));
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

/* Somebody the job could be for. */
static void DescribeUnit(struct EveningProc * proc, int number)
{
    struct Unit * unit = GetAwake(proc, number);
    int job = proc->job, why = WhyNotFor(job, unit), i, item;

    WriteBudget(proc, sJobs[job].worker);

    if (job != JOB_TUTOR)
        WriteCost(proc, 1, job, why);

    if (why != 0)
        return;

    switch (job)
    {
    case JOB_TUTOR:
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
            Write(2 + i, 96, learns ? TEXT_COLOR_SYSTEM_GREEN : TEXT_COLOR_SYSTEM_WHITE,
                sRankNames[Training_Rank(after)]);
        }
        break;

    case JOB_STRENGTHEN:
        WriteHealth(3, unit);
        break;

    case JOB_MEND:
        WriteItem(3, unit->items[GetMostWorn(unit)]);
        break;

    case JOB_FIT:
        WriteItem(3, GetUnitEquippedWeapon(unit));
        break;

    default:
        item = GetGift(job, proc->kind);
        WriteItem(3, item);

        if (GetItemAttributes(item) & IA_WEAPON)
            WriteMessage(6, CanUnitUseWeapon(unit, item) ? TEXT_COLOR_SYSTEM_GREEN : TEXT_COLOR_SYSTEM_GRAY,
                CanUnitUseWeapon(unit, item) ? MSG_EVENING_CAN_USE : MSG_EVENING_CANNOT_USE);
        break;
    }
}

static void DescribeSubject(struct EveningProc * proc, int subject)
{
    struct Unit * unit = GetAwake(proc, proc->trainee);
    bool tutored = IsFor(proc, JOB_TUTOR, unit);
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
    case PAGE_HOME:
        shown = number < HOME_COUNT;
        break;

    case PAGE_JOBS:
        shown = sFirstJob[proc->worker] + number < sFirstJob[proc->worker + 1];
        break;

    case PAGE_KIND:
        shown = number < CountKinds(proc->job);
        break;

    case PAGE_UNIT:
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
    struct EveningProc * proc = GetEvening();
    int number = item->itemNumber, color = TEXT_COLOR_SYSTEM_WHITE, job;
    const char * name = NULL;
    struct Unit * unit;

    switch (proc->page)
    {
    case PAGE_HOME:
        name = GetStringFromIndex(sHomeNames[number]);

        if (number == HOME_TUTOR && IsTaken(proc, JOB_TUTOR))
            color = TEXT_COLOR_SYSTEM_GREEN;
        else if (number < WORKERS && GetHours(proc, number) == 0)
            color = TEXT_COLOR_SYSTEM_GRAY;
        break;

    case PAGE_JOBS:
        job = sFirstJob[proc->worker] + number;

        if (IsTaken(proc, job))
            color = TEXT_COLOR_SYSTEM_GREEN;
        else if (WhyNot(proc, job) != 0)
            color = TEXT_COLOR_SYSTEM_GRAY;

        if (job < JOB_HEAL)
        {
            Text_InsertDrawString(&item->text, 0, color, "Wake");
            Text_InsertDrawString(&item->text, 30, color, GetStringFromIndex(sJobs[job].name));
        }
        else
            name = GetStringFromIndex(sJobs[job].name);
        break;

    case PAGE_KIND:
        name = GetItemName(GetGift(proc->job, number));
        break;

    case PAGE_UNIT:
        unit = GetAwake(proc, number);

        if (WhyNotFor(proc->job, unit) != 0)
            color = TEXT_COLOR_SYSTEM_GRAY;

        name = GetStringFromIndex(UNIT_NAME_ID(unit));
        break;

    case PAGE_TRAIN:
        unit = GetAwake(proc, proc->trainee);
        Text_InsertDrawString(&item->text, 80, TEXT_COLOR_SYSTEM_BLUE,
            sRankNames[Training_Rank(Training_Points(unit, number))]);
        name = GetStringFromIndex(sSubjectNames[number]);
        break;
    }

    if (name != NULL)
        Text_InsertDrawString(&item->text, 0, color, name);

    PutText(&item->text, TILEMAP_LOCATED(BG_GetMapBuffer(menu->frontBg), item->xTile, item->yTile));
    return 0;
}

static int Entry_OnSwitchIn(struct MenuProc * menu, struct MenuItemProc * item)
{
    struct EveningProc * proc = GetEvening();

    ClearPanel();

    switch (proc->page)
    {
    case PAGE_HOME:
        DescribeHome(proc, item->itemNumber);
        break;

    case PAGE_JOBS:
        DescribeJob(proc, sFirstJob[proc->worker] + item->itemNumber);
        break;

    case PAGE_KIND:
        DescribeKind(proc, item->itemNumber);
        break;

    case PAGE_UNIT:
        DescribeUnit(proc, item->itemNumber);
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

/* Back to where the job was picked. */
static void TurnToJob(struct EveningProc * proc, int job)
{
    if (job == JOB_TUTOR)
        Turn(proc, PAGE_HOME, HOME_TUTOR);
    else
        Turn(proc, PAGE_JOBS, job - sFirstJob[proc->worker]);
}

static bool SelectJob(struct EveningProc * proc, int job)
{
    if (WhyNot(proc, job) != 0)
        return FALSE;

    if (IsTaken(proc, job))
        Undo(proc, job);
    else if (sJobs[job].traits & FOR_UNIT)
    {
        proc->job = job;
        proc->kind = 0;
        Turn(proc, sJobs[job].traits & HAS_KINDS ? PAGE_KIND : PAGE_UNIT, 0);
    }
    else
        proc->jobs |= 1 << job;

    return TRUE;
}

static bool SelectHome(struct EveningProc * proc, int entry)
{
    if (entry == HOME_TUTOR)
        return SelectJob(proc, JOB_TUTOR);

    if (entry == HOME_TRAIN)
    {
        proc->trainee = 0;
        Turn(proc, PAGE_TRAIN, 0);
        return TRUE;
    }

    if (WhyIdle(entry) != 0 && entry != GUNDA)
        return FALSE;

    proc->worker = entry;
    Turn(proc, PAGE_JOBS, 0);
    return TRUE;
}

static bool SelectUnit(struct EveningProc * proc, struct Unit * unit)
{
    if (WhyNotFor(proc->job, unit) != 0)
        return FALSE;

    TakeFor(proc, proc->job, unit);
    TurnToJob(proc, proc->job);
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
    case PAGE_HOME:
        possible = SelectHome(proc, number);
        break;

    case PAGE_JOBS:
        possible = SelectJob(proc, sFirstJob[proc->worker] + number);
        break;

    case PAGE_KIND:
        proc->kind = number;
        Turn(proc, PAGE_UNIT, 0);
        break;

    case PAGE_UNIT:
        possible = SelectUnit(proc, GetAwake(proc, number));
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
    case PAGE_HOME:
        return 0;

    case PAGE_JOBS:
        Turn(proc, PAGE_HOME, proc->worker);
        break;

    case PAGE_KIND:
        TurnToJob(proc, proc->job);
        break;

    case PAGE_UNIT:
        if (sJobs[proc->job].traits & HAS_KINDS)
            Turn(proc, PAGE_KIND, proc->kind);
        else
            TurnToJob(proc, proc->job);
        break;

    case PAGE_TRAIN:
        if (proc->trainee == 0)
            Turn(proc, PAGE_HOME, HOME_TRAIN);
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

    proc->page = PAGE_HOME;
    proc->cursor = 0;
    proc->jobs = 0;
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

    if (IsTaken(proc, JOB_MEDICINE))
    {
        count = GetCarriers(proc, list);

        for (i = 0; i < count; i++)
            UnitAddItem(list[i], MakeNewItem(ITEM_VULNERARY));
    }

    if (IsTaken(proc, JOB_STRENGTHEN)) /* a chapter 3 will have to take this back */
    {
        unit = GetUnitFromCharId(proc->target[JOB_STRENGTHEN]);
        unit->maxHP += STRENGTHEN_HEALTH;
        unit->supports[UNIT_LEFT_HEALTH] += STRENGTHEN_HEALTH;
    }

    if (IsTaken(proc, JOB_HEAL))
    {
        count = GetMostHurt(proc, list);

        for (i = 0; i < count; i++)
            list[i]->supports[UNIT_LEFT_HEALTH] = GetUnitMaxHp(list[i]);
    }

    if (IsTaken(proc, JOB_MEND))
    {
        unit = GetUnitFromCharId(proc->target[JOB_MEND]);
        i = GetMostWorn(unit);
        unit->items[i] = MakeNewItem(ITEM_INDEX(unit->items[i]));
    }

    if (IsTaken(proc, JOB_FIT))
    {
        unit = GetUnitFromCharId(proc->target[JOB_FIT]);
        unit->supports[UNIT_FITTED] = ITEM_INDEX(GetUnitEquippedWeapon(unit));
    }

    Siege_Set(SIEGE_SALVAGE, GetSalvage(proc));

    if (IsTaken(proc, JOB_GATE))
    {
        Siege_Set(SIEGE_GATE_LEFT, GATE_HEALTH);
        Siege_Set(SIEGE_GATE_RIGHT, GATE_HEALTH);
    }

    Siege_Set(SIEGE_WALL, IsTaken(proc, JOB_WALL));
    Siege_Set(SIEGE_BARRICADE_WEST, IsTaken(proc, JOB_BARRICADE_WEST));
    Siege_Set(SIEGE_BARRICADE_STAIRS, IsTaken(proc, JOB_BARRICADE_STAIRS));

    for (i = 0; (unit = GetAwake(proc, i)) != NULL; i++)
        Training_Learn(unit, proc->training[i],
            Training_Gain(unit, proc->training[i], IsFor(proc, JOB_TUTOR, unit)));

    for (i = CountSleepers() - 1; i >= 0; i--)
        if (!IsTaken(proc, JOB_WAKE + i))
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
