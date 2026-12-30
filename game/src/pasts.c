/* Who everyone was before the chains. docs/arena/PAST_LIVES.md has the rules, pasts.h what others can ask. */

#include "pasts.h"
#include "builds.h"
#include "crowd.h"
#include "extra.h"
#include "loot.h"
#include "trouble.h"
#include "bm.h"
#include "bmitem.h"

#define BIT(past) (1 << ((past) - 1))
#define SCHOLARS_LEARN(won) ((won) == 3 || (won) == 6)
#define A_LEVEL 100 /* exp */

enum
{
    FIRST_CRITICAL = 1,
    FIRST_DOWN = 2,
    FIRST_UNDONE = 4,
    KNOCKED_LOOSE = 8, /* this turn. The others are for the whole bout */
};

/* Tests write the first three. */
struct Pasts
{
    u8 noble;                /* what they were. For the whole run, the rest is for one bout */
    u8 shared;               /* BIT of each past that two have or more */
    u8 big;                  /* and of each that three have */
    u8 used;                 /* what pays or works only once */
    u8 lances;               /* whose lance joined in this turn, one bit a place on the team */
    u8 guarded;              /* until our next turn */
    u8 fresh;                /* who still has the first hit with a weapon off the sand */
    u8 found[TEAM_MOST];     /* the last weapon each took off the sand */
    u8 hitBy[MOST_FIGHTERS]; /* who has hit each rival this turn */
};

RUN_DATA struct Pasts gPasts = { 0 };

/* Two for everyone who can be on a team, in the order of PID_. */
static CONST_DATA u8 sPasts[][3] = {
    { PID_ORSA, PAST_SAILOR, PAST_BRAWLER },
    { PID_KESH, PAST_DUELIST, PAST_SCHOLAR },
    { PID_WICK, PAST_THIEF, PAST_PERFORMER },
    { PID_TEVAL, PAST_SOLDIER, PAST_PRIEST },
    { PID_YSTRA, PAST_SOLDIER, PAST_PERFORMER },
    { PID_CAEL, PAST_PRIEST, PAST_SCHOLAR },
    { PID_MOTH, PAST_PERFORMER, PAST_SCHOLAR },
    { PID_SEN, PAST_THIEF, PAST_SAILOR },
    { PID_VEY, PAST_DUELIST, PAST_THIEF },
    { PID_DUNMAR, PAST_SOLDIER, PAST_BRAWLER },

    /* Beasts have theirs by their kind. */
    { PID_BRAMBLE, PAST_DUELIST, PAST_BRAWLER },
    { PID_RAKE, PAST_DUELIST, PAST_BRAWLER },
    { PID_NEEDLE, PAST_SAILOR, PAST_BRAWLER },
    { PID_VELVET, PAST_SAILOR, PAST_BRAWLER },
    { PID_OLD_TAM, PAST_PRIEST, PAST_THIEF },
    { PID_MOURN, PAST_PRIEST, PAST_THIEF },
    { PID_RATTLE, PAST_SOLDIER, PAST_DUELIST },
    { PID_CROOK, PAST_SOLDIER, PAST_DUELIST },
    { PID_GAZE, PAST_SCHOLAR, PAST_PERFORMER },
    { PID_WISP, PAST_SCHOLAR, PAST_PERFORMER },
    { PID_GALE, PAST_SOLDIER, PAST_PRIEST },
    { PID_SOOT, PAST_SOLDIER, PAST_PRIEST },
    { PID_TUSK, PAST_SAILOR, PAST_PERFORMER },
    { PID_BELLOW, PAST_SAILOR, PAST_PERFORMER },
};

void Past_OfNoble(int past)
{
    gPasts.noble = past;
}

int Past_Of(int person, int which)
{
    int i;

    if (person == PID_LORD)
        return which == 0 ? gPasts.noble : PAST_NONE;

    for (i = 0; i < ARRAY_COUNT(sPasts); i++)
        if (sPasts[i][0] == person)
            return sPasts[i][1 + which];

    return PAST_NONE;
}

static bool Has(struct Unit * unit, int past)
{
    int person = unit->pCharacterData->number;

    return Past_Of(person, 0) == past || Past_Of(person, 1) == past;
}

/* As how many people someone counts for a past */
static int People(struct Unit * unit, int past)
{
    struct PastCounts counts;

    if (!Has(unit, past))
        return 0;

    counts.unit = unit;
    counts.people = 1;
    Tell_past_counts(&counts);
    return counts.people;
}

int Past_Count(int past)
{
    int i, count = 0;

    for (i = 0; i < TEAM_MOST; i++)
        if (Build_At(i) != NULL && !(Build_At(i)->state & US_DEAD))
            count += People(Build_At(i), past);

    return count;
}

int Past_ExtraExp(struct Unit * unit)
{
    int count = Past_Count(PAST_SCHOLAR);

    if (!SCHOLARS_LEARN(gRun.won))
        return 0;

    return count >= 3 || (count == 2 && Has(unit, PAST_SCHOLAR)) ? A_LEVEL : 0;
}

/* ---------------------------------------------------------------- in a bout */

bool Past_IsBig(int past)
{
    return (gPasts.big & BIT(past)) != 0;
}

bool Past_IsShared(struct Unit * unit, int past)
{
    return (gPasts.shared & BIT(past)) && Build_Place(unit) >= 0 && Has(unit, past);
}

/* Those who share it, or everyone with three */
static bool IsFor(struct Unit * unit, int past)
{
    return Build_Place(unit) >= 0 && (Past_IsBig(past) || Past_IsShared(unit, past));
}

bool Past_UsesAnyWeapon(struct Unit * unit)
{
    return IsFor(unit, PAST_THIEF);
}

int Past_Reach(struct Unit * unit)
{
    return Build_Place(unit) >= 0 && Past_IsBig(PAST_THIEF) ? THIEF_REACH : 0;
}

bool Past_FoundIt(struct Unit * unit, int item)
{
    int place = Build_Place(unit);

    return place >= 0 && item != 0 && gPasts.found[place] == ITEM_INDEX(item);
}

void Pasts_BoutBegins(void)
{
    int i, past, noble = gPasts.noble;

    CpuFill16(0, &gPasts, sizeof(gPasts));
    gPasts.noble = noble;

    for (past = PAST_NONE + 1; past < PASTS; past++)
    {
        int count = 0;

        for (i = 0; i < TEAM_MOST; i++)
            if (Build_At(i) != NULL && Build_IsUp(Build_At(i)))
                count += People(Build_At(i), past);

        if (count >= 2)
            gPasts.shared |= BIT(past);
        if (count >= 3)
            gPasts.big |= BIT(past);
    }
}

/* Between bouts there are no loose weapons, so nobody fights with just any. */
void Pasts_BoutEnds(void)
{
    gPasts.shared = gPasts.big = 0;
}

void Pasts_SideBegins(const u8 * side)
{
    if (*side != FACTION_BLUE)
        return;

    gPasts.used &= ~KNOCKED_LOOSE;
    gPasts.lances = 0;
    gPasts.guarded = FALSE;
    CpuFill16(0, gPasts.hitBy, sizeof(gPasts.hitBy));
}

static bool IsUnder(struct Unit * unit, int part, int of)
{
    return unit->curHP * of < unit->maxHP * part;
}

void Pasts_ChangeBlow(struct Blow * blow)
{
    struct Unit * from = &blow->from->unit;
    struct Unit * to = &blow->to->unit;
    int place = Build_Place(from);
    int kind = blow->from->weaponType;

    if (gPasts.guarded && Build_Place(to) >= 0)
        blow->damage -= PRIEST_GUARDS;

    if (place < 0 || blow->from->weapon == 0)
        return;

    if (kind == ITYPE_LANCE && Past_IsShared(from, PAST_SOLDIER) && UNIT_FACTION(to) == FACTION_RED
        && (to->index & 0x3F) <= MOST_FIGHTERS && (gPasts.hitBy[(to->index & 0x3F) - 1] & ~(1 << place)))
        blow->damage += SOLDIER_DAMAGE;

    if (kind == ITYPE_SWORD)
    {
        if (Past_IsShared(from, PAST_DUELIST))
            blow->crit += DUELIST_CRIT;
        if (Past_IsBig(PAST_DUELIST))
            blow->crit += DUELIST_CRIT;
    }

    if ((gPasts.fresh >> place & 1) && blow->already == 0 && IsFor(from, PAST_THIEF)
        && Past_FoundIt(from, blow->from->weapon))
    {
        blow->damage += THIEF_DAMAGE;
        blow->crit += THIEF_CRIT;
    }

    if (Past_IsBig(PAST_BRAWLER) ? IsUnder(from, 3, 4) : Past_IsShared(from, PAST_BRAWLER) && IsUnder(from, 1, 2))
        blow->damage += BRAWLER_DAMAGE;
}

/* A teammate with a lance beside whoever was attacked joins in, once a turn each. */
static void LancesJoin(struct Strike * strike, int place)
{
    int i;

    for (i = 0; i < TEAM_MOST; i++)
    {
        struct Unit * unit = Build_At(i);

        if (i == place || (gPasts.lances >> i & 1) || !Build_IsUp(unit) || !Build_IsUp(strike->to)
            || GetItemType(GetUnitEquippedWeapon(unit)) != ITYPE_LANCE || Build_Distance(unit, strike->to) != 1)
            continue;

        gPasts.lances |= 1 << i;
        Extra_Strike(unit, strike->to);
    }
}

/* With three Sailors every axe hits someone beside for half. What a down has left over may be more. */
static void AxeGoesOn(struct Strike * strike)
{
    int half = Past_IsBig(PAST_SAILOR) ? strike->full / 2 : 0;
    int left = strike->felled && IsFor(strike->from, PAST_SAILOR) ? strike->full - strike->toHealth : 0;

    Extra_Splash(strike->from, strike->to->xPos, strike->to->yPos, half > left ? half : left);
}

/* Not a captain's, nor what can't be taken away. */
static bool KnockLoose(struct Unit * unit)
{
    int item = GetUnitEquippedWeapon(unit);

    if (!Build_IsUp(unit) || item == 0 || (GetItemAttributes(item) & IA_UNBREAKABLE) || Captain_Is(unit)
        || !Sand_DropBeside(unit->xPos, unit->yPos, item, FROM_FALLEN, 0))
        return FALSE;

    UnitRemoveItem(unit, GetUnitEquippedWeaponSlot(unit));
    Fighter_Of(unit)->disarmed = TRUE;
    return TRUE;
}

/* For a Performer, on our own turn, each once a bout for the whole team */
static void Applaud(struct Unit * unit, int first)
{
    if (gPlaySt.faction != FACTION_BLUE || (gPasts.used & first) || !Past_IsShared(unit, PAST_PERFORMER))
        return;

    gPasts.used |= first;
    Crowd_Cheer(1);
}

void Pasts_SeeStrike(struct Strike * strike)
{
    int place = Build_Place(strike->from);
    int kind = GetItemType(strike->item);

    if (place < 0 || UNIT_FACTION(strike->to) != FACTION_RED)
        return;

    if (strike->first && Past_IsBig(PAST_SOLDIER))
        LancesJoin(strike, place);

    if (!strike->landed)
        return;

    if ((strike->to->index & 0x3F) <= MOST_FIGHTERS)
        gPasts.hitBy[(strike->to->index & 0x3F) - 1] |= 1 << place;

    if (Past_FoundIt(strike->from, strike->item))
        gPasts.fresh &= ~(1 << place);

    if (strike->hittingBack)
        return;

    if (kind == ITYPE_AXE)
        AxeGoesOn(strike);

    if (strike->crit && !strike->paidCrit)
        Applaud(strike->from, FIRST_CRITICAL);

    if (strike->crit && kind == ITYPE_SWORD && Past_IsBig(PAST_DUELIST) && !(gPasts.used & KNOCKED_LOOSE)
        && KnockLoose(strike->to))
        gPasts.used |= KNOCKED_LOOSE;
}

void Pasts_SeeTaken(struct Taken * taken)
{
    int place = Build_Place(taken->unit);

    if (place < 0 || !(GetItemAttributes(taken->item) & IA_WEAPON))
        return;

    gPasts.found[place] = ITEM_INDEX(taken->item);
    gPasts.fresh |= 1 << place;
}

void Pasts_SeeDownPaid(struct Unit * by)
{
    Applaud(by, FIRST_DOWN);
}

void Pasts_SeeUndone(struct Undone * undone)
{
    Applaud(undone->by, FIRST_UNDONE);
}

/* Roar that the player chose to spend */
void Pasts_SeePaid(const int * points)
{
    int i;

    for (i = 0; i < TEAM_MOST; i++)
        if (Build_IsUp(Build_At(i)) && IsFor(Build_At(i), PAST_PRIEST))
            Heal_Later(Build_At(i), *points * PRIEST_HEALS);

    if (Past_IsBig(PAST_PRIEST))
        gPasts.guarded = TRUE;
}
