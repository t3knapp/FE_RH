/* What types, traits and captains do in a bout (teams.h). docs/arena/TEAMS.md has the rules. */

#include "teams.h"
#include "beasts.h"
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
    u8 names[2];    /* one more than CAPTAIN numbers. 0: they have none */
    u8 epithets[2]; /* theirs */
    u8 bars : 2;    /* the Giant's, behind the one that is on */
    u8 isBack : 1;
    u8 isGone : 1; /* the one who was back was finished */
    u8 hit : 2;    /* one bit for each captain: since a side's turn began */
};

RUN_DATA static struct TeamHere sTeam = { 0 };

/* 0 or 1 for the captains of a run's team, and -1 for everyone else */
static int WhichCaptain(struct Unit * unit)
{
    if (sTeam.names[0] == 0 || UNIT_FACTION(unit) != FACTION_RED || unit->pCharacterData == NULL)
        return -1;

    return unit->pCharacterData->number == PID_CAPTAIN ? 0 : unit->pCharacterData->number == PID_CAPTAIN_TWO ? 1 : -1;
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
    sTeam.names[0] = muster.name + 1;
    sTeam.epithets[0] = muster.epithet;
    sTeam.isBack = muster.isBack;

    if (sTeam.type == TEAM_TWO_CAPTAINS)
    {
        sTeam.names[1] = muster.second + 1;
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
            Beast_Arm(GetUnit(i), CIRCUIT_OF(muster.bout) == 1 ? TIER_COMMON : TIER_UNCOMMON);
}

/* ---------------------------------------------------------------- who they are */

int Team_RealPerson(int person)
{
    int which = person == PID_CAPTAIN ? 0 : person == PID_CAPTAIN_TWO ? 1 : -1;

    return which >= 0 && sTeam.names[which] != 0 ? PID_ENZO + sTeam.names[which] - 1 : person;
}

int Team_Words(int message)
{
    int which;

    for (which = 0; which < 2; which++)
    {
        const struct CharacterData * person = GetCharacterData(which == 0 ? PID_CAPTAIN : PID_CAPTAIN_TWO);

        if (sTeam.names[which] == 0 || gRun.step != STEP_FIGHT)
            continue;

        if (message == person->nameTextId)
            return GetCharacterData(Team_RealPerson(person->number))->nameTextId;
        if (message == person->descTextId)
            return Epithet_Skill(sTeam.epithets[which]);
    }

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

void Teams_ChangeBlow(struct Blow * blow)
{
    struct Unit * from = &blow->from->unit;
    struct Unit * to = &blow->to->unit;
    int which;

    if (sTeam.names[0] == 0)
        return;

    if (UNIT_FACTION(from) == FACTION_RED && blow->from->weapon != 0)
    {
        which = WhichCaptain(from);

        if (which >= 0 && sTeam.epithets[which] == EPITHET_OX && blow->damage < OX_LEAST)
            blow->damage = OX_LEAST;
        if (which >= 0 && sTeam.epithets[which] == EPITHET_GIANTSLAYER && Bar_HealthOf(to) > from->curHP)
            blow->damage += GIANTSLAYER_DAMAGE;
        if (sTeam.trait == TRAIT_DESPERATE && from->curHP * 2 < from->maxHP)
            blow->damage += DESPERATE_DAMAGE;
        if (IsWild(from))
            blow->damage += WILD_DAMAGE;
    }

    which = WhichCaptain(to);

    if (which < 0 || blow->from->weapon == 0)
        return;

    if (sTeam.epithets[which] == EPITHET_GHOST)
        blow->hit -= GHOST_AVOID;
    if (sTeam.epithets[which] == EPITHET_WALL && (blow->already != 0 || (sTeam.hit >> which & 1)))
        blow->damage -= WALL_GUARDS;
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
}

void Teams_SideBegins(const u8 * side)
{
    sTeam.hit = 0;
}

/* ---------------------------------------------------------------- the Giant */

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
