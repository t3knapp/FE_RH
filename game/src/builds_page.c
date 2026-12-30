/* The pages to read who everyone is: the team, one fighter's deeds, and the pasts. From the map's menu and the shop.
   The first page of a run about pasts is here too. */

#include "hall.h"
#include "builds.h"
#include "beasts.h"
#include "chants.h"
#include "deeds.h"
#include "gear.h"
#include "mastery.h"
#include "page.h"
#include "pasts.h"
#include "road.h"
#include "unlocks.h"
#include "bm.h"
#include "bmio.h"
#include "bmlib.h"
#include "bmitem.h"
#include "bmmap.h"
#include "mu.h"
#include "sysutil.h"
#include "bmudisp.h"
#include "bmunit.h"
#include "fontgrp.h"
#include "hardware.h"
#include "playerphase.h"
#include "uimenu.h"

/* ---------------------------------------------------------------- pasts */

static CONST_DATA u16 sPastNames[PASTS] = {
    0, MSG_PAST_SOLDIER, MSG_PAST_SAILOR, MSG_PAST_DUELIST, MSG_PAST_THIEF, MSG_PAST_BRAWLER, MSG_PAST_PRIEST,
    MSG_PAST_PERFORMER, MSG_PAST_SCHOLAR,
};

/* what two of them do, and three */
static CONST_DATA u16 sPastAbout[PASTS][2] = {
    { 0, 0 },
    { MSG_PAST_SOLDIER_TWO, MSG_PAST_SOLDIER_THREE },
    { MSG_PAST_SAILOR_TWO, MSG_PAST_SAILOR_THREE },
    { MSG_PAST_DUELIST_TWO, MSG_PAST_DUELIST_THREE },
    { MSG_PAST_THIEF_TWO, MSG_PAST_THIEF_THREE },
    { MSG_PAST_BRAWLER_TWO, MSG_PAST_BRAWLER_THREE },
    { MSG_PAST_PRIEST_TWO, MSG_PAST_PRIEST_THREE },
    { MSG_PAST_PERFORMER_TWO, MSG_PAST_PERFORMER_THREE },
    { MSG_PAST_SCHOLAR_TWO, MSG_PAST_SCHOLAR_THREE },
};

static bool IsWithUs(int person)
{
    int i;

    for (i = 0; i < TEAM_MOST; i++)
        if (Build_At(i) != NULL && Build_At(i)->pCharacterData->number == person)
            return TRUE;

    return FALSE;
}

/* Green for those that somebody else on the team has too. */
void SayPast(int person, int which)
{
    int past = Past_Of(person, which);

    if (past == PAST_NONE)
        return;

    SayColor(Past_Count(past) > IsWithUs(person) ? TEXT_COLOR_SYSTEM_GREEN : TEXT_COLOR_SYSTEM_WHITE);
    Say(sPastNames[past]);
    SayColor(TEXT_COLOR_SYSTEM_WHITE);
}

void SayPasts(int person)
{
    int i;

    for (i = 0; i < 2; i++)
    {
        if (i != 0 && Past_Of(person, i) != PAST_NONE)
            Say(MSG_PAST_AND);

        SayPast(person, i);
    }
}

static int Pasts_Count(void)
{
    return PASTS - 1;
}

static void Pasts_Row(int row)
{
    int count = Past_Count(row + 1);

    SayColor(count > 1 ? TEXT_COLOR_SYSTEM_GREEN : TEXT_COLOR_SYSTEM_WHITE);
    Say(sPastNames[row + 1]);

    if (count != 0)
    {
        SayAt(96);
        SayNumber(count);
        Say(MSG_PAST_OF_THREE);
    }
}

static void Pasts_About(int row)
{
    int i, count = Past_Count(row + 1);

    for (i = 0; i < 2; i++)
    {
        SayLine(i);
        SayColor(count >= i + 2 ? TEXT_COLOR_SYSTEM_GREEN : TEXT_COLOR_SYSTEM_WHITE);
        Say(sPastAbout[row + 1][i]);
    }

    SayLine(2);
    SayColor(TEXT_COLOR_SYSTEM_GRAY);
    Say(MSG_PASTS_NUMBERS);
}

static int Nothing_Picked(ProcPtr proc, int row)
{
    return PAGE_REFUSES;
}

static CONST_DATA struct Page sPagePasts = {
    .title = MSG_PASTS_TITLE,
    .tall = TRUE,
    .count = Pasts_Count,
    .row = Pasts_Row,
    .about = Pasts_About,
    .pick = Nothing_Picked,
    .back = Page_CloseAlways,
};

/* At the start of a run: who the noble was */

void Past_SayName(int past)
{
    Say(sPastNames[past]);
}

static void Start_Row(int row)
{
    SayColor(Unlock_IsOpen(LOCK_PAST, row + 1) ? TEXT_COLOR_SYSTEM_WHITE : TEXT_COLOR_SYSTEM_GRAY);
    Past_SayName(row + 1);
}

/* Of one that is locked, what opens it and what two of them do */
static void Start_About(int row)
{
    if (Unlock_IsOpen(LOCK_PAST, row + 1))
    {
        Pasts_About(row);
        return;
    }

    Unlock_SayOpener(gLocks[Unlock_RowOf(LOCK_PAST, row + 1)].opener);
    SayLine(1);
    SayColor(TEXT_COLOR_SYSTEM_GRAY);
    Say(sPastAbout[row + 1][0]);
}

static int Start_Pick(ProcPtr proc, int row)
{
    if (!Unlock_IsOpen(LOCK_PAST, row + 1))
        return PAGE_REFUSES;

    Past_OfNoble(row + 1);
    return PAGE_CLOSES;
}

static CONST_DATA struct Page sPageStart = {
    .title = MSG_PAST_TITLE,
    .tall = TRUE,
    .count = Pasts_Count,
    .row = Start_Row,
    .about = Start_About,
    .pick = Start_Pick,
    .back = Start_Back,
};

void Start_Past(ProcPtr proc)
{
    Page_Open(&sPageStart, proc);
}

/* ---------------------------------------------------------------- one fighter's deeds */

SCRATCH_DATA static struct Unit * sWho = NULL;

static void SayPractice(struct Unit * unit, int line)
{
    static CONST_DATA u8 types[] = { ITYPE_SWORD, ITYPE_LANCE, ITYPE_AXE, ITYPE_BOW, ITYPE_ANIMA };
    static CONST_DATA u16 names[] = {
        MSG_PRACTICE_SWORD, MSG_PRACTICE_LANCE, MSG_PRACTICE_AXE, MSG_PRACTICE_BOW, MSG_PRACTICE_MAGIC,
    };
    int i;

    for (i = 0; i < ARRAY_COUNT(types) && line < 5; i++)
    {
        int fights = Mastery_Fights(unit, types[i]);

        if (fights == 0)
            continue;

        SayLine(line++);
        SayColor(fights >= MASTERY_FIRST ? TEXT_COLOR_SYSTEM_GREEN : TEXT_COLOR_SYSTEM_WHITE);
        Say(names[i]);
        SayAt(40);
        SayNumber(fights);
    }
}

static int Deeds_Count(void)
{
    return EPITHETS - 1;
}

static void Deeds_Row(int row)
{
    int epithet = row + 1;
    int done, of;

    SayColor(Epithet_Has(sWho, epithet) ? TEXT_COLOR_SYSTEM_GOLD
        : Epithet_IsSoon(sWho, epithet) ? TEXT_COLOR_SYSTEM_GREEN : TEXT_COLOR_SYSTEM_WHITE);
    Say(Epithet_Name(epithet));

    done = Epithet_Progress(sWho, epithet, &of);

    if (Epithet_IsSoon(sWho, epithet))
    {
        SayAt(88);
        Say(MSG_DEED_SOON);
    }
    else if (done != 0 && !Epithet_Has(sWho, epithet))
    {
        SayAt(88);
        SayNumber(done);
        Say(MSG_DEED_OF);
        SayNumber(of);
    }
}

static void Deeds_About(int row)
{
    Say(Epithet_Deed(row + 1));
    SayLine(1);
    SayColor(TEXT_COLOR_SYSTEM_GOLD);
    Say(Epithet_Skill(row + 1));
}

static void Deeds_Beside(int row)
{
    SayFace(sWho);
    SayName(sWho);
    SayPractice(sWho, 3);
}

static CONST_DATA struct Page sPageDeeds = {
    .title = MSG_DEEDS_TITLE,
    .side = TRUE,
    .count = Deeds_Count,
    .row = Deeds_Row,
    .about = Deeds_About,
    .beside = Deeds_Beside,
    .pick = Nothing_Picked,
    .back = Page_CloseAlways,
};

void Deeds_Open(ProcPtr proc, struct Unit * unit)
{
    sWho = unit;
    Page_Open(&sPageDeeds, proc);
}

/* ---------------------------------------------------------------- the team */

enum
{
    MORE_CHANTS,
    MORE_PASTS,
    MORE_UNLOCKS,
    MORE_HALL,
    MORE,
};

/* The row-th of the team who is still there, or NULL for the rows behind them */
static struct Unit * Member(int row)
{
    int i;

    for (i = 0; i < TEAM_MOST; i++)
        if (Build_At(i) != NULL && !(Build_At(i)->state & US_DEAD) && row-- == 0)
            return Build_At(i);

    return NULL;
}

static int Members(void)
{
    int count = 0;

    while (Member(count) != NULL)
        count++;

    return count;
}

static int Team_Count(void)
{
    return Members() + MORE;
}

static void Team_Row(int row)
{
    struct Unit * unit = Member(row);

    if (unit != NULL)
    {
        SayName(unit);
        SayAt(48);
        Say(unit->pClassData->nameTextId);
        return;
    }

    SayColor(TEXT_COLOR_SYSTEM_GOLD);
    Say(row - Members() == MORE_CHANTS ? MSG_CHANTS_TITLE
        : row - Members() == MORE_PASTS ? MSG_PASTS_TITLE
        : row - Members() == MORE_UNLOCKS ? MSG_UNLOCKS_TITLE : MSG_HALL_TITLE);
}

static void Team_About(int row)
{
    struct Unit * unit = Member(row);
    int i;

    if (unit == NULL)
    {
        Say(row - Members() == MORE_PASTS ? MSG_TEAM_PASTS_HELP
            : row - Members() == MORE_UNLOCKS ? MSG_TEAM_UNLOCKS_HELP
            : row - Members() == MORE_HALL ? MSG_TEAM_HALL_HELP
            : Chant_Count() != 0 ? MSG_TEAM_CHANTS_HELP : MSG_TEAM_NO_CHANTS);
        return;
    }

    if (Epithet_Count(unit) == 0)
    {
        SayColor(TEXT_COLOR_SYSTEM_GRAY);
        Say(MSG_TEAM_NO_NAME);
    }

    for (i = 0; i < Epithet_Count(unit); i++)
    {
        SayColor(TEXT_COLOR_SYSTEM_GOLD);
        if (i != 0)
            Say(MSG_TEAM_COMMA);
        Say(Epithet_Name(Epithet_Of(unit, i)));
    }

    SayLine(1);
    SayPasts(unit->pCharacterData->number);
}

/* A beast has no practice, but a belly */
static void SayFoods(const struct Mate * mate)
{
    int i;

    SayLine(2);

    if (Beast_Ate(mate, 0) == FORM_NONE)
    {
        SayColor(TEXT_COLOR_SYSTEM_GRAY);
        Say(MSG_STATS_ATE_NOTHING);
        return;
    }

    for (i = 0; i < BELLY; i++)
        if (Beast_Ate(mate, i) != FORM_NONE)
        {
            SayLine(2 + i);
            Form_Name(Beast_Ate(mate, i));
        }
}

static void Team_Beside(int row)
{
    struct Unit * unit = Member(row);

    if (unit == NULL)
        return;

    SayFace(unit);

    if (Is_Beast(unit))
        SayFoods(Team_Mate(unit));
    else
        SayPractice(unit, 2);
}

static int Team_Pick(ProcPtr proc, int row)
{
    struct Unit * unit = Member(row);

    if (unit != NULL)
        Deeds_Open(proc, unit);
    else if (row - Members() == MORE_PASTS)
        Page_Open(&sPagePasts, proc);
    else if (row - Members() == MORE_UNLOCKS)
        Unlocks_Read(proc);
    else if (row - Members() == MORE_HALL)
        Hall_Read(proc);
    else if (Chant_Count() == 0)
        return PAGE_REFUSES;
    else
        Chants_Read(proc);

    return PAGE_STAYS;
}

static CONST_DATA struct Page sPageTeam = {
    .title = MSG_TEAM_TITLE,
    .side = TRUE,
    .count = Team_Count,
    .row = Team_Row,
    .about = Team_About,
    .beside = Team_Beside,
    .pick = Team_Pick,
    .back = Page_CloseAlways,
};

void Team_Open(ProcPtr proc)
{
    Page_Open(&sPageTeam, proc);
}

/* ---------------------------------------------------------------- from the map: the arena goes dark, and comes back */

static void Map_Darkens(ProcPtr proc)
{
    NewFadeOut(16, proc);
}

static bool Map_IsDarkening(ProcPtr proc)
{
    return FadeOutExists();
}

static void Map_Goes(ProcPtr proc)
{
    BMapDispSuspend();
    EndAllMus();
}

static void Map_IsBack(ProcPtr proc)
{
    BMapDispResume();
    RefreshBMapGraphics();
    RefreshEntityBmMaps();
    RefreshUnitSprites();
    StartFastFadeFromBlack();
}

SCRATCH_DATA static void (*sOpens)(ProcPtr proc) = NULL;

static void Map_Opens(ProcPtr proc)
{
    sOpens(proc);
}

static CONST_DATA struct ProcCmd sFromMap[] = {
    PROC_CALL(LockGame),
    PROC_CALL(Map_Darkens),
    PROC_WHILE(Map_IsDarkening),
    PROC_CALL(Map_Goes),
    PROC_CALL(Map_Opens),
    PROC_YIELD,
    PROC_CALL(Map_IsBack),
    PROC_CALL(WaitForFade),
    PROC_CALL(UnlockGame),
    PROC_END,
};

u8 Page_FromMap(void (*open)(ProcPtr proc))
{
    sOpens = open;
    Proc_Start(sFromMap, PROC_TREE_3); /* the lock stops everything that is under the map */
    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6A | MENU_ACT_CLEAR;
}

u8 Team_Chosen(struct MenuProc * menu, struct MenuItemProc * item)
{
    return Page_FromMap(Team_Open);
}

#define MOST_ROWS 8 /* that fit under the two empty rows above the map's menu */

/* With everything we put in it, the map's menu is taller than the room it has. Then it begins at the top. */
struct MenuProc * Pages_OpenMenu(const struct MenuDef * def, int subject, int left, int right)
{
    struct MenuRect rect = def->rect;
    int i, rows = 0;

    rect.x = subject < DISPLAY_WIDTH / 2 ? right : left;

    if (def == &gMapMenuDef)
        for (i = 0; def->menuItems[i].isAvailable != NULL; i++)
            rows += def->menuItems[i].isAvailable(&def->menuItems[i], i) != MENU_NOTSHOWN;

    if (rows > MOST_ROWS)
        rect.y = 0;

    return StartMenuAt(def, rect, NULL);
}
