/* What types, traits and captains do in a bout (teams.h). docs/arena/TEAMS.md has the rules. */

#include "teams.h"
#include "beasts.h"
#include "bosses.h"
#include "builds.h"
#include "captains.h"
#include "crowd.h"
#include "crowdpleaser.h"
#include "deeds.h"
#include "gear.h"
#include "quirks.h"
#include "road.h"
#include "bmbattle.h"
#include "bm.h"

/* The captains' epithets do for them what they do for ours: deeds.c */
#define OX_LEAST 5
#define GIANTSLAYER_DAMAGE 4
#define GHOST_AVOID 15
#define WALL_GUARDS 3

#define DESPERATE_DAMAGE 3
#define WILD_DAMAGE 4
#define WILD_TAKES 3
#define BERSERK_TURNS 15 /* as many as the game can count */

struct TeamHere
{
    u8 type;    /* TEAM_. All of it is 0 in a fixed fight */
    u8 trait;   /* TRAIT_ */
    u8 people[2];   /* PID_ of who the captains really are. 0: they have no name */
    u8 epithets[2]; /* theirs */
    u8 bars : 2;    /* the Giant's, behind the one that is on */
    u8 isBack : 1;
    u8 isGone : 1; /* the one who was back was finished */
    u8 hit : 2;    /* one bit for each captain: since a side's turn began */
    u8 endured : 1; /* the Undying from the hall has lived through a blow */
    u8 hero;        /* whoever leads them is from the hall (hall.h). One more than their place there, or 0 */
};

RUN_DATA static struct TeamHere sTeam = { 0 };

/* 0 or 1 for the captains of a run's team, and -1 for everyone else */
static int WhichCaptain(struct Unit * unit)
{
    if (sTeam.people[0] == 0 || UNIT_FACTION(unit) != FACTION_RED || unit->pCharacterData == NULL)
        return -1;

    return unit->pCharacterData->number == PID_CAPTAIN ? 0 : unit->pCharacterData->number == PID_CAPTAIN_TWO ? 1 : -1;
}

/* Someone from the hall has two epithets, and any other captain one */
static bool Has(int which, int epithet)
{
    return which >= 0 && (sTeam.epithets[which] == epithet || (sTeam.hero != 0 && sTeam.epithets[1] == epithet));
}

static struct Unit * FindCaptain(int which)
{
    int i;

    for (i = FACTION_RED + 1; i <= FACTION_RED + MOST_FIGHTERS; i++)
        if (Build_IsUp(GetUnit(i)) && WhichCaptain(GetUnit(i)) == which)
            return GetUnit(i);

    return NULL;
}

bool Teams_AreShowmen(void)
{
    return sTeam.trait == TRAIT_SHOWMEN;
}

void Teams_BoutBegins(void)
{
    struct Muster muster;
    int i;

    CpuFill16(0, &sTeam, sizeof(sTeam));

    if (gBout.fight != FIGHT_OF_RUN || gRun.stop == STOP_BIG)
        return;

    Road_Muster(&muster, gRun.won + 1, gRun.stop);
    sTeam.type = muster.stop.type;
    sTeam.trait = muster.trait;
    sTeam.people[0] = PID_ENZO + muster.name;
    sTeam.epithets[0] = muster.epithet;
    sTeam.isBack = muster.isBack;

    if (muster.hero != 0)
    {
        sTeam.hero = muster.hero;
        sTeam.people[0] = gRecord.hall[muster.hero - 1].as.person;
        sTeam.epithets[1] = gRecord.hall[muster.hero - 1].epithets[1];
    }

    if (sTeam.type == TEAM_TWO_CAPTAINS)
    {
        sTeam.people[1] = PID_ENZO + muster.second;
        sTeam.epithets[1] = Captain_Epithet(muster.second);
    }

    if (sTeam.type == TEAM_GIANT)
        sTeam.bars = GIANT_BARS - 1;

    if (sTeam.trait == TRAIT_SHOWMEN)
        Crowd_Cheer(-1);

    if (sTeam.isBack && FindCaptain(0) != NULL)
        Captain_Owes(FindCaptain(0));

    for (i = FACTION_RED + 1; i <= FACTION_RED + MOST_FIGHTERS; i++)
        if (Build_IsUp(GetUnit(i)) && Is_Beast(GetUnit(i)))
            Beast_Arm(GetUnit(i), (CIRCUIT_OF(muster.bout) == 1 ? TIER_COMMON : TIER_UNCOMMON)
                + (Team_HeroOf(GetUnit(i)) != NULL)); /* one grade better */
}

/* ---------------------------------------------------------------- who they are */

const struct Hero * Team_HeroOf(struct Unit * unit)
{
    return sTeam.hero != 0 && WhichCaptain(unit) == 0 ? &gRecord.hall[sTeam.hero - 1] : NULL;
}

int Team_RealPerson(int person)
{
    int which = person == PID_CAPTAIN ? 0 : person == PID_CAPTAIN_TWO ? 1 : -1;

    if (person == PID_OLD_CHAMPION && gBout.fight == FIGHT_OF_RUN && gChampion.person != 0)
        return gChampion.person;

    return which >= 0 && sTeam.people[which] != 0 ? sTeam.people[which] : person;
}

int Team_Words(int message)
{
    int which;

    for (which = 0; which < 2; which++)
    {
        const struct CharacterData * person = GetCharacterData(which == 0 ? PID_CAPTAIN : PID_CAPTAIN_TWO);

        if (sTeam.people[which] == 0 || gRun.step != STEP_FIGHT)
            continue;

        if (message == person->nameTextId)
            return GetCharacterData(Team_RealPerson(person->number))->nameTextId;
        if (message == person->descTextId)
            return sTeam.hero != 0 ? MSG_HALL_HELP : Epithet_Skill(sTeam.epithets[which]);
    }

    if (gRun.step == STEP_FIGHT && message == GetCharacterData(PID_OLD_CHAMPION)->nameTextId)
        return GetCharacterData(Team_RealPerson(PID_OLD_CHAMPION))->nameTextId;

    return message;
}

void Team_CaptainFinished(int person)
{
    if (sTeam.isBack && person == Team_RealPerson(PID_CAPTAIN))
        sTeam.isGone = TRUE;
}

/* Not before it is won: who waits at a stop must not change while the bout there is on */
void Teams_BoutWon(void)
{
    struct Spared * spared = sTeam.isGone ? Spared_Of(Team_RealPerson(PID_CAPTAIN)) : NULL;

    if (spared != NULL)
        spared->job |= SPARED_GONE;
}

/* ---------------------------------------------------------------- blows */

/* The first of Two Captains is down */
static bool IsWild(struct Unit * unit)
{
    int which = WhichCaptain(unit);

    return sTeam.type == TEAM_TWO_CAPTAINS && which >= 0 && FindCaptain(1 - which) == NULL;
}

static bool HasCompany(struct Unit * unit)
{
    int i;

    for (i = FACTION_RED + 1; i <= FACTION_RED + MOST_FIGHTERS; i++)
        if (GetUnit(i)->index != unit->index && Build_IsUp(GetUnit(i)) && Build_Distance(unit, GetUnit(i)) <= PEERLESS_ALONE)
            return TRUE;

    return FALSE;
}

void Teams_ChangeBlow(struct Blow * blow)
{
    struct Unit * from = &blow->from->unit;
    struct Unit * to = &blow->to->unit;
    int which;

    if (sTeam.people[0] == 0)
        return;

    if (UNIT_FACTION(from) == FACTION_RED && blow->from->weapon != 0)
    {
        which = WhichCaptain(from);

        if (Has(which, EPITHET_OX) && blow->damage < OX_LEAST)
            blow->damage = OX_LEAST;
        if (Has(which, EPITHET_GIANTSLAYER) && Bar_HealthOf(to) > from->curHP)
            blow->damage += GIANTSLAYER_DAMAGE;
        if (Has(which, EPITHET_PEERLESS) && !HasCompany(from))
            blow->crit += PEERLESS_CRIT;
        if (Has(which, EPITHET_CLOSER) && Build_CountUp(FACTION_BLUE) <= CLOSER_RIVALS)
            blow->damage += CLOSER_DAMAGE;
        if (sTeam.trait == TRAIT_DESPERATE && from->curHP * 2 < from->maxHP)
            blow->damage += DESPERATE_DAMAGE;
        if (IsWild(from))
            blow->damage += WILD_DAMAGE;
    }

    which = WhichCaptain(to);

    if (which < 0 || blow->from->weapon == 0)
        return;

    if (Has(which, EPITHET_GHOST))
        blow->hit -= GHOST_AVOID;
    if (Has(which, EPITHET_WALL) && (blow->already != 0 || (sTeam.hit >> which & 1)))
        blow->damage -= WALL_GUARDS;
    if (Has(which, EPITHET_UNDYING) && !sTeam.endured)
        blow->endures = TRUE;
    if (IsWild(to))
        blow->damage += WILD_TAKES;
    if (sTeam.bars != 0)
        blow->endures = ENDURES_ALWAYS;
}

void Teams_SeeStrike(struct Strike * strike)
{
    int which = WhichCaptain(strike->to);

    if (which >= 0 && strike->landed)
        sTeam.hit |= 1 << which;

    if (strike->endured && Has(which, EPITHET_UNDYING))
        sTeam.endured = TRUE;
}

void Teams_SideBegins(const u8 * side)
{
    sTeam.hit = 0;
}

/* ---------------------------------------------------------------- the Giant */

int Teams_BarsBehind(struct Unit * unit)
{
    return WhichCaptain(unit) == 0 ? sTeam.bars : 0;
}

/* Before our first turn. A scene calls it, and waits */
void Teams_GiantBegins(ProcPtr proc)
{
    if (sTeam.bars == 0)
        return;

    News_Say(FindCaptain(0), MSG_GIANT_BEGINS, 0);
    News_Show(proc);
}

void Teams_StopHarm(struct Harm * harm)
{
    if (sTeam.bars != 0 && WhichCaptain(harm->unit) == 0 && harm->damage >= harm->unit->curHP)
        harm->damage = harm->unit->curHP - 1;
}

/* A bar is gone: the next one is full. Once everything that hit them at the same time is over. */
void Teams_GiantStands(ProcPtr proc)
{
    static CONST_DATA u16 left[] = { MSG_GIANT_LAST_BAR, MSG_GIANT_ONE_MORE };
    struct Unit * giant = sTeam.bars != 0 ? FindCaptain(0) : NULL;

    if (giant == NULL || giant->curHP > 1)
        return;

    sTeam.bars--;
    giant->curHP = giant->maxHP;
    News_Say(giant, left[sTeam.bars], 0);
    News_Show(proc);
}

/* ---------------------------------------------------------------- the Menagerie */

void Teams_SeeFall(struct Fall * fall)
{
    int i;

    if (sTeam.type != TEAM_MENAGERIE || WhichCaptain(fall->unit) != 0)
        return;

    for (i = FACTION_RED + 1; i <= FACTION_RED + MOST_FIGHTERS; i++)
        if (Build_IsUp(GetUnit(i)) && Is_Beast(GetUnit(i)))
        {
            GetUnit(i)->statusIndex = UNIT_STATUS_BERSERK;
            GetUnit(i)->statusDuration = BERSERK_TURNS;
        }

    News_Say(NULL, MSG_BEASTS_LOOSE, 0);
}
