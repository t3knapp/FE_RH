/* The first screens of a run (HOUSES.md): the house, the noble's weapon, and who comes along. */

#include "hall.h"
#include "houses.h"
#include "beasts.h"
#include "page.h"
#include "pasts.h"
#include "power_words.h"
#include "quirks.h"
#include "rest.h"
#include "road.h"
#include "unlocks.h"
#include "bmitem.h"

/* ---------------------------------------------------------------- the house */

static CONST_DATA struct
{
    u16 name, power, burden;
} sHouses[] = {
    [HOUSE_WARLORD - 1] = { MSG_HOUSE_WARLORD, MSG_HOUSE_WARLORD_POWER, MSG_HOUSE_WARLORD_BURDEN },
    [HOUSE_BEASTMASTER - 1] = { MSG_HOUSE_BEASTS, MSG_HOUSE_BEASTS_POWER, MSG_HOUSE_BEASTS_BURDEN },
    [HOUSE_STANDARD_BEARER - 1] = { MSG_HOUSE_BEARER, MSG_HOUSE_BEARER_POWER, MSG_HOUSE_BEARER_BURDEN },
    [HOUSE_CROWDPLEASER - 1] = { MSG_HOUSE_CROWD, MSG_HOUSE_CROWD_POWER, MSG_HOUSE_CROWD_BURDEN },
};

static int House_Count(void)
{
    return ARRAY_COUNT(sHouses);
}

void House_SayName(int house)
{
    Say(sHouses[house - 1].name);
}

static bool House_IsOpen(int row)
{
    return Unlock_IsOpen(LOCK_HOUSE, row + 1);
}

static void House_Row(int row)
{
    SayColor(House_IsOpen(row) ? TEXT_COLOR_SYSTEM_WHITE : TEXT_COLOR_SYSTEM_GRAY);
    Say(sHouses[row].name);
}

static void House_About(int row)
{
    Say(sHouses[row].power);
    SayLine(1);
    if (!House_IsOpen(row))
    {
        Unlock_SayOpener(gLocks[Unlock_RowOf(LOCK_HOUSE, row + 1)].opener);
        return;
    }
    SayColor(TEXT_COLOR_SYSTEM_GRAY);
    Say(sHouses[row].burden);
}

static int House_Pick(ProcPtr proc, int row)
{
    if (!House_IsOpen(row))
        return PAGE_REFUSES;

    gRun.house = row + 1;
    return PAGE_CLOSES;
}

static CONST_DATA struct Page sPageHouse = {
    .title = MSG_HOUSE_TITLE,
    .count = House_Count,
    .row = House_Row,
    .about = House_About,
    .pick = House_Pick,
};

void Start_House(ProcPtr proc)
{
    Page_Open(&sPageHouse, proc);
}

/* ---------------------------------------------------------------- the noble */

enum
{
    NOBLE_WOMAN,
    NOBLE_MAN,
    NOBLES,
};

RUN_DATA static u8 sNoble = 0; /* NOBLE_. Only their looks */

static CONST_DATA u16 sNobleFaces[][NOBLES] = {
    [HOUSE_WARLORD - 1] = { FACE_WARLORD_WOMAN, FACE_WARLORD_MAN },
    [HOUSE_BEASTMASTER - 1] = { FACE_BEASTMASTER_WOMAN, FACE_BEASTMASTER_MAN },
    [HOUSE_STANDARD_BEARER - 1] = { FACE_BEARER_WOMAN, FACE_BEARER_MAN },
    [HOUSE_CROWDPLEASER - 1] = { FACE_CROWDPLEASER_WOMAN, FACE_CROWDPLEASER_MAN },
};

int Noble_FaceIn(int house, int looks)
{
    return house != HOUSE_NONE ? sNobleFaces[house - 1][looks] : 0;
}

int Noble_Looks(void)
{
    return sNoble;
}

int Noble_Face(void)
{
    return Noble_FaceIn(gRun.house, sNoble);
}

bool Noble_IsWoman(void)
{
    return gRun.house != HOUSE_NONE && sNoble == NOBLE_WOMAN;
}

static int Noble_Count(void)
{
    return NOBLES;
}

static void Noble_Row(int row)
{
    Say(row == NOBLE_WOMAN ? MSG_NOBLE_WOMAN : MSG_NOBLE_MAN);
}

static void Noble_About(int row)
{
    House_SayName(gRun.house);
    SayLine(1);
    SayColor(TEXT_COLOR_SYSTEM_GRAY);
    Say(MSG_NOBLE_LOOKS);
}

static int Noble_Large(int row)
{
    return sNobleFaces[gRun.house - 1][row];
}

static int Noble_Pick(ProcPtr proc, int row)
{
    sNoble = row;
    return PAGE_CLOSES;
}

static CONST_DATA struct Page sPageNoble = {
    .title = MSG_NOBLE_TITLE,
    .count = Noble_Count,
    .row = Noble_Row,
    .about = Noble_About,
    .large = Noble_Large,
    .pick = Noble_Pick,
    .back = Start_Back,
};

void Start_Noble(ProcPtr proc)
{
    Page_StartAt(sNoble);
    Page_Open(&sPageNoble, proc);
}

/* ---------------------------------------------------------------- the weapon */

/* The noble is an ordinary Lord with any weapon. But the original can only draw a Lord with a sword, so with
   another one they look like the class that carries it. */
static CONST_DATA struct
{
    u8 item;
    u8 job;
    u16 about;
} sWeapons[] = {
    { ITEM_SWORD_STEEL, JOB_LORD, MSG_WEAPON_SWORD },
    { ITEM_LANCE_STEEL, JOB_SPEAR, MSG_WEAPON_LANCE },
    { ITEM_AXE_STEEL, JOB_CRUSHER, MSG_WEAPON_AXE },
    { ITEM_BOW_STEEL, JOB_ARCHER, MSG_WEAPON_BOW },
};

static int Weapon_Count(void)
{
    return ARRAY_COUNT(sWeapons);
}

static void Weapon_Row(int row)
{
    SayItem(MakeNewItem(sWeapons[row].item));
}

static void SayNumbers(int item)
{
    Say(MSG_WEAPON_MIGHT);
    SayNumber(GetItemMight(item));
    SayAt(56);
    Say(MSG_WEAPON_HIT);
    SayNumber(GetItemHit(item));
    SayAt(104);
    Say(MSG_WEAPON_USES);
    SayNumber(GetItemUses(item));
}

static void Weapon_About(int row)
{
    SayNumbers(MakeNewItem(sWeapons[row].item));
    SayLine(1);
    Say(sWeapons[row].about);
}

static int Weapon_Pick(ProcPtr proc, int row)
{
    const struct ClassData * lord = GetClassData(JOB_LORD);
    struct Unit * unit = Team_Add(PID_LORD, sWeapons[row].job);

    unit->maxHP = unit->curHP = lord->baseHP;
    unit->pow = lord->basePow;
    unit->skl = lord->baseSkl;
    unit->spd = lord->baseSpd;
    unit->def = lord->baseDef;
    unit->res = lord->baseRes;
    UnitAddItem(unit, MakeNewItem(sWeapons[row].item));

    return PAGE_CLOSES;
}

/* To the screen before. The day goes one on from here, so two back. A noble who has a weapon goes with it. */
int Start_Back(ProcPtr proc)
{
    if (gRun.step == STEP_PAST)
    {
        ClearUnit(Team_Get(0));
        gRun.size = 0;
    }

    gRun.step -= 2;
    return PAGE_CLOSES;
}

static CONST_DATA struct Page sPageWeapon = {
    .title = MSG_WEAPON_TITLE,
    .count = Weapon_Count,
    .row = Weapon_Row,
    .about = Weapon_About,
    .pick = Weapon_Pick,
    .back = Start_Back,
    .lessons = AT_WEAPON,
};

void Start_Weapon(ProcPtr proc)
{
    Page_Open(&sPageWeapon, proc);
}

/* ---------------------------------------------------------------- the fighters */

#define OFFERS 5
#define TAKES 2

struct Offers
{
    u8 people[OFFERS]; /* PID_ */
    u8 taken[TAKES];   /* rows, in the order they were taken */
    u8 count;          /* of taken */
};

/* Tests read it. */
SCRATCH_DATA struct Offers gOffers = { 0 };

static const struct Recruit * Offered(int row)
{
    int size;
    const struct Recruit * one = Team_Roster(&size);

    while (one->person != gOffers.people[row])
        one++;

    return one;
}

static bool IsTaken(int row)
{
    int i;

    for (i = 0; i < gOffers.count; i++)
        if (gOffers.taken[i] == row)
            return TRUE;

    return FALSE;
}

static int Fighters_Count(void)
{
    return OFFERS + 1;
}

/* Only a Warlord may start with fewer. */
static bool AreEnough(void)
{
    return gOffers.count == TAKES || gRun.house == HOUSE_WARLORD;
}

static void Fighters_Row(int row)
{
    if (row == OFFERS)
    {
        SayColor(AreEnough() ? TEXT_COLOR_SYSTEM_GOLD : TEXT_COLOR_SYSTEM_GRAY);
        Say(gOffers.count == 0 && AreEnough() ? MSG_FIGHTERS_ALONE : MSG_FIGHTERS_GO);
        return;
    }

    SayColor(IsTaken(row) ? TEXT_COLOR_SYSTEM_GREEN : gOffers.count == TAKES ? TEXT_COLOR_SYSTEM_GRAY : TEXT_COLOR_SYSTEM_WHITE);
    Say(GetCharacterData(gOffers.people[row])->nameTextId);
    SayAt(48);
    Say(GetClassData(Offered(row)->job)->nameTextId);
}

/* As they would join. They are on no team. */
static struct Unit * Meet(int row)
{
    SCRATCH_DATA static struct Unit sGuest = { 0 };
    const struct ClassData * job = GetClassData(Offered(row)->job);

    ClearUnit(&sGuest);
    sGuest.pCharacterData = GetCharacterData(gOffers.people[row]);
    sGuest.pClassData = job;
    sGuest.pow = job->basePow;
    sGuest.skl = job->baseSkl;
    sGuest.spd = job->baseSpd;
    sGuest.def = job->baseDef;
    sGuest.res = job->baseRes;
    sGuest.maxHP = sGuest.curHP = job->baseHP;

    return &sGuest;
}

static void Fighters_About(int row)
{
    if (row == OFFERS)
    {
        Say(MSG_FIGHTERS_BACK_HELP);
        SayLine(1);
        if (gRun.house == HOUSE_WARLORD)
            Warlord_Say(1 + gOffers.count);
        else
            Say(AreEnough() ? MSG_FIGHTERS_GO_HELP : MSG_FIGHTERS_TOO_FEW);
        return;
    }

    if (gRun.house == HOUSE_BEASTMASTER)
    {
        Power_Say(Offered(row)->job, FALSE);
        return;
    }

    Level_SayStats(Meet(row));
    SayLine(1);
    SayPasts(gOffers.people[row]);
    SayLine(2);
    Quirk_Say(gOffers.people[row]);
}

static void Fighters_Beside(int row)
{
    int i;

    if (row == OFFERS)
        return;

    SayFace(Meet(row));
    Level_SayHealth(Meet(row));

    if (gRun.house == HOUSE_BEASTMASTER)
    {
        for (i = 0; i < 2; i++)
        {
            SayLine(3 + i);
            SayPast(gOffers.people[row], i);
        }

        return;
    }

    SayLine(3);
    SayItem(MakeNewItem(Offered(row)->items[0]));
}

static void GiveBack(int row)
{
    if (gOffers.taken[0] == row)
        gOffers.taken[0] = gOffers.taken[1];

    gOffers.count--;
}

static int Fighters_Pick(ProcPtr proc, int row)
{
    if (row == OFFERS)
        return AreEnough() ? PAGE_CLOSES : PAGE_REFUSES;

    if (IsTaken(row))
    {
        GiveBack(row);
        return PAGE_STAYS;
    }

    if (gOffers.count == TAKES)
        return PAGE_REFUSES;

    gOffers.taken[gOffers.count++] = row;

    while (row < OFFERS && (IsTaken(row) || gOffers.count == TAKES))
        row++;

    Page_GoTo(row);

    return PAGE_STAYS;
}

static int Fighters_Back(ProcPtr proc)
{
    gOffers.count = 0;
    return Start_Back(proc);
}

#define PAGE_OF_FIGHTERS(words, isTall, at) { \
    .title = words, \
    .side = TRUE, \
    .tall = isTall, \
    .count = Fighters_Count, \
    .row = Fighters_Row, \
    .about = Fighters_About, \
    .beside = Fighters_Beside, \
    .pick = Fighters_Pick, \
    .back = Fighters_Back, \
    .lessons = at, \
}

static CONST_DATA struct Page sPageFighters = PAGE_OF_FIGHTERS(MSG_FIGHTERS_TITLE, TRUE, AT_NOTHING);
static CONST_DATA struct Page sPageBeasts = PAGE_OF_FIGHTERS(MSG_FIGHTERS_TITLE, FALSE, AT_NOTHING);
static CONST_DATA struct Page sPageUpToTwo = PAGE_OF_FIGHTERS(MSG_FIGHTERS_UP_TO_TWO, TRUE, AT_WARLORD);

static void Fighters_Meet(ProcPtr proc)
{
    struct Dice dice;
    u8 left[ROSTER_MOST];
    int i, which, size, count = 0;
    const struct Recruit * roster = Team_Roster(&size);

    CpuFill16(0, &gOffers, sizeof(gOffers));
    Dice_Start(&dice, ROLL_FIGHTERS, 0);

    for (i = 0; i < size; i++)
        if (gRun.house == HOUSE_BEASTMASTER || (!Hall_IsAway(roster[i].person) && Unlock_LetsJoin(roster[i].person, roster[i].job)))
            left[count++] = roster[i].person;

    for (i = 0; i < OFFERS; i++)
    {
        /* One of each of the first five kinds, which are all that a new pack can have */
        if (gRun.house == HOUSE_BEASTMASTER)
        {
            which = i * 2 + Dice_Roll(&dice, 2);
            gOffers.people[i] = left[Hall_IsAway(left[which]) ? which ^ 1 : which];
            continue;
        }

        which = Dice_Roll(&dice, count);
        gOffers.people[i] = left[which];
        left[which] = left[--count];
    }

    Page_Open(gRun.house == HOUSE_WARLORD ? &sPageUpToTwo
        : gRun.house == HOUSE_BEASTMASTER ? &sPageBeasts : &sPageFighters, proc);
}

static void Fighters_Join(ProcPtr proc)
{
    int i, j;

    for (i = 0; i < gOffers.count; i++)
    {
        const struct Recruit * recruit = Offered(gOffers.taken[i]);
        struct Unit * unit = Team_Add(recruit->person, recruit->job);

        for (j = 0; j < 2; j++)
            if (recruit->items[j] != 0)
                UnitAddItem(unit, MakeNewItem(recruit->items[j]));
    }
}

static CONST_DATA struct ProcCmd sProc_Fighters[] = {
    PROC_CALL(Fighters_Meet),
    PROC_YIELD,
    PROC_CALL(Fighters_Join),
    PROC_END
};

void Start_Fighters(ProcPtr proc)
{
    Proc_StartBlocking(sProc_Fighters, proc);
}
