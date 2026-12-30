/* What the crowd names people for, and what the name is good for. deeds.h, and the table in docs/arena/TEAM.md. */

#include "deeds.h"
#include "crowdpleaser.h"
#include "builds.h"
#include "crowd.h"
#include "loot.h"
#include "pasts.h"
#include "bm.h"
#include "bmitem.h"
#include "bmmind.h"

#define SOON 0x80 /* earned in the bout that is on. It counts once that is won */

/* What the deeds ask for */
#define NEARLY_DEAD(unit, health) ((health) * 3 < (unit)->maxHP)
#define GIANT_LEVELS 2
#define ALONE 2 /* tiles */
#define GHOST_ATTACKS 3
#define WALL_HITS 5
#define REAPER_DOWNS 2
#define CLOSER_BOUTS 3
#define KIND_HEALS 2

/* What each has done in this bout */
struct Feats
{
    u8 attacks : 2; /* up to GHOST_ATTACKS */
    u8 hits : 3;    /* taken, up to WALL_HITS */
    u8 hurt : 1;    /* by anything */
    u8 hitNow : 1;  /* since our turn began. So are downs, reaping and guarded */
    u8 reaping : 1;
    u8 downs : 2;
    u8 guarded : 1; /* the Kind healed them */
    u8 endured : 1; /* the Undying used it up */
    u8 cheered : 1; /* the Beloved's first down has paid */
    u8 scavenged : 1;
    u8 healed; /* which teammates, when they were nearly dead. A bit a place */
};

RUN_DATA static struct Feats sFeats[TEAM_MOST] = { 0 };
RUN_DATA static u8 sNoRoom[TEAM_MOST] = { 0 }; /* the rarest deed of this bout that had no room, should a Ghost be spoiled */
RUN_DATA u8 gNamedLast = 0; /* the last bout gave a name, so this one gives none */

SCRATCH_DATA static struct Unit * sUnhurt = NULL; /* the rival who is attacked had all their health */
SCRATCH_DATA static s8 sLastBlow = 0;             /* the place of whoever brought the last rival down */

static CONST_DATA u16 sWords[EPITHETS][3] = {
    { 0, 0, 0 },
    { MSG_EPITHET_UNDYING, MSG_DEED_UNDYING, MSG_SKILL_UNDYING },
    { MSG_EPITHET_OX, MSG_DEED_OX, MSG_SKILL_OX },
    { MSG_EPITHET_GIANTSLAYER, MSG_DEED_GIANTSLAYER, MSG_SKILL_GIANTSLAYER },
    { MSG_EPITHET_PEERLESS, MSG_DEED_PEERLESS, MSG_SKILL_PEERLESS },
    { MSG_EPITHET_GHOST, MSG_DEED_GHOST, MSG_SKILL_GHOST },
    { MSG_EPITHET_WALL, MSG_DEED_WALL, MSG_SKILL_WALL },
    { MSG_EPITHET_REAPER, MSG_DEED_REAPER, MSG_SKILL_REAPER },
    { MSG_EPITHET_EXECUTIONER, MSG_DEED_EXECUTIONER, MSG_SKILL_EXECUTIONER },
    { MSG_EPITHET_SCAVENGER, MSG_DEED_SCAVENGER, MSG_SKILL_SCAVENGER },
    { MSG_EPITHET_KIND, MSG_DEED_KIND, MSG_SKILL_KIND },
    { MSG_EPITHET_CLOSER, MSG_DEED_CLOSER, MSG_SKILL_CLOSER },
    { MSG_EPITHET_BELOVED, MSG_DEED_BELOVED, MSG_SKILL_BELOVED },
};

int Epithet_Name(int epithet)
{
    return sWords[epithet][0];
}

int Epithet_Deed(int epithet)
{
    return sWords[epithet][1];
}

int Epithet_Skill(int epithet)
{
    return sWords[epithet][2];
}

/* ---------------------------------------------------------------- having them */

int Epithet_Of(struct Unit * unit, int which)
{
    int place = Build_Place(unit);
    int epithet = place >= 0 ? gRun.mates[place].epithets[which] : EPITHET_NONE;

    return epithet & SOON ? EPITHET_NONE : epithet;
}

bool Epithet_Has(struct Unit * unit, int epithet)
{
    return Epithet_Of(unit, 0) == epithet || Epithet_Of(unit, 1) == epithet;
}

int Epithet_Count(struct Unit * unit)
{
    return (Epithet_Of(unit, 0) != EPITHET_NONE) + (Epithet_Of(unit, 1) != EPITHET_NONE);
}

bool Epithet_IsSoon(struct Unit * unit, int epithet)
{
    int place = Build_Place(unit);

    return place >= 0
        && (gRun.mates[place].epithets[0] == (epithet | SOON) || gRun.mates[place].epithets[1] == (epithet | SOON));
}

/* Of the deeds that are done bit by bit */
int Epithet_Progress(struct Unit * unit, int epithet, int * of)
{
    int i, count = 0, place = Build_Place(unit);

    switch (epithet)
    {
    case EPITHET_GHOST:
        *of = GHOST_ATTACKS;
        return sFeats[place].hurt ? 0 : sFeats[place].attacks;
    case EPITHET_WALL:
        *of = WALL_HITS;
        return sFeats[place].hits;
    case EPITHET_REAPER:
        *of = REAPER_DOWNS;
        return sFeats[place].downs;
    case EPITHET_KIND:
        *of = KIND_HEALS;
        for (i = 0; i < TEAM_MOST; i++)
            count += sFeats[place].healed >> i & 1;
        return count;
    case EPITHET_CLOSER:
        *of = CLOSER_BOUTS;
        return gRun.mates[place].lastBlows;
    default:
        return 0;
    }
}

/* The rarest first. TEAM.md, "Epithets" */
static CONST_DATA u8 sByRarity[] = {
    EPITHET_UNDYING, EPITHET_KIND, EPITHET_WALL, EPITHET_SCAVENGER, EPITHET_CLOSER, EPITHET_BELOVED, EPITHET_GHOST,
    EPITHET_REAPER, EPITHET_PEERLESS, EPITHET_EXECUTIONER, EPITHET_GIANTSLAYER, EPITHET_OX, EPITHET_NONE,
};

/* Its place in that row, 0 for the rarest */
static int Rarity(int epithet)
{
    int i;

    for (i = 0; sByRarity[i] != EPITHET_NONE && sByRarity[i] != (epithet & ~SOON); i++)
        ;

    return i;
}

/* Written down until the bout is won. With no room left, it takes the place of a commoner deed of this bout. */
static void Earn(struct Unit * unit, int epithet)
{
    int i, place = Build_Place(unit), worst = -1;
    u8 * have;

    if (place < 0 || gNamedLast)
        return;

    have = gRun.mates[place].epithets;

    for (i = 0; i < EPITHETS_MOST; i++)
        if ((have[i] & ~SOON) == epithet)
            return;

    for (i = 0; i < EPITHETS_MOST; i++)
        if (have[i] == EPITHET_NONE)
        {
            have[i] = epithet | SOON;
            return;
        }

    for (i = 0; i < EPITHETS_MOST; i++)
        if ((have[i] & SOON) && Rarity(have[i]) > Rarity(epithet) && (worst < 0 || Rarity(have[i]) > Rarity(have[worst])))
            worst = i;

    if (worst >= 0)
    {
        int commoner = have[worst] & ~SOON;

        have[worst] = epithet | SOON;
        epithet = commoner;
    }

    if (sNoRoom[place] == EPITHET_NONE || Rarity(epithet) < Rarity(sNoRoom[place]))
        sNoRoom[place] = epithet;
}

/* Not so after all */
static void Spoil(struct Unit * unit, int epithet)
{
    int place = Build_Place(unit), waiting = sNoRoom[place];
    u8 * have = gRun.mates[place].epithets;

    if (!Epithet_IsSoon(unit, epithet))
        return;

    if (have[0] == (epithet | SOON))
        have[0] = have[1];

    have[1] = EPITHET_NONE;
    sNoRoom[place] = EPITHET_NONE;

    if (waiting != EPITHET_NONE)
        Earn(unit, waiting);
}

/* ---------------------------------------------------------------- the deeds */

void Deeds_BoutBegins(void)
{
    int i;

    CpuFill16(0, sFeats, sizeof(sFeats));
    for (i = 0; i < TEAM_MOST; i++)
        sNoRoom[i] = EPITHET_NONE;

    sUnhurt = NULL;
    sLastBlow = -1;
}

void Deeds_SideBegins(const u8 * side)
{
    int i;

    if (*side != FACTION_BLUE)
        return;

    for (i = 0; i < TEAM_MOST; i++)
    {
        sFeats[i].hitNow = FALSE;
        sFeats[i].reaping = FALSE;
        sFeats[i].downs = 0;
        sFeats[i].guarded = FALSE;
    }
}

/* Anything at all that costs them health */
void Deeds_SeeHarm(struct Unit * unit)
{
    int place = Build_Place(unit);

    if (place < 0)
        return;

    sFeats[place].hurt = TRUE;
    Spoil(unit, EPITHET_GHOST);
}

static void TakesOne(struct Strike * strike, struct Feats * feats)
{
    if (!strike->landed)
        return;

    if (strike->endured && Epithet_Has(strike->to, EPITHET_UNDYING))
        feats->endured = TRUE;

    feats->hitNow = TRUE;

    if (feats->hits < WALL_HITS)
        feats->hits++;
    if (feats->hits == WALL_HITS && strike->to->curHP != 0)
        Earn(strike->to, EPITHET_WALL);

    if (strike->damage != 0)
        Deeds_SeeHarm(strike->to);
}

void Deeds_SeeStrike(struct Strike * strike)
{
    int place = Build_Place(strike->from);

    if (Build_Place(strike->to) >= 0)
        TakesOne(strike, &sFeats[Build_Place(strike->to)]);

    if (place < 0)
        return;

    if (strike->felled && Past_FoundIt(strike->from, strike->item))
        sFeats[place].scavenged = TRUE;

    if (strike->hittingBack)
    {
        if (sFeats[place].reaping) /* so they hit back at the next one too */
            Fighter_Of(strike->from)->hasHitBack = FALSE;
        return;
    }

    if (strike->first)
    {
        sUnhurt = strike->toHealth == strike->to->maxHP ? strike->to : NULL;

        if (sFeats[place].attacks < GHOST_ATTACKS)
            sFeats[place].attacks++;
    }
}

/* The exchange is over, with whatever it cost them. */
void Deeds_Acted(ProcPtr proc)
{
    int i;

    sUnhurt = NULL;

    for (i = 0; i < TEAM_MOST; i++)
        if (sFeats[i].attacks == GHOST_ATTACKS && !sFeats[i].hurt)
            Earn(Build_At(i), EPITHET_GHOST);
}

/* Nobody else of either side is close to them. */
static bool IsDuel(struct Unit * by, struct Unit * other)
{
    int i;

    for (i = 1; i < 0xC0; i++)
    {
        struct Unit * unit = GetUnit(i);

        if (unit != by && unit != other && Build_IsUp(unit) && Build_Distance(by, unit) <= ALONE)
            return FALSE;
    }

    return TRUE;
}

static void BringsDown(struct Unit * by, struct Fall * fall, struct Feats * feats)
{
    if (by->curHP != 0 && NEARLY_DEAD(by, by->curHP))
        Earn(by, EPITHET_UNDYING);

    if (fall->unit->level >= by->level + GIANT_LEVELS)
        Earn(by, EPITHET_GIANTSLAYER);

    if (fall->how == HARM_STRIKE)
    {
        if (sUnhurt == fall->unit)
            Earn(by, EPITHET_OX);
        if (IsDuel(by, fall->unit))
            Earn(by, EPITHET_PEERLESS);
    }

    if (feats->downs < REAPER_DOWNS)
        feats->downs++;
    if (feats->downs == REAPER_DOWNS)
        Earn(by, EPITHET_REAPER);

    if (gPlaySt.faction == FACTION_BLUE && Epithet_Has(by, EPITHET_REAPER))
        feats->reaping = TRUE;
}

void Deeds_SeeFall(struct Fall * fall)
{
    int place = Build_Place(fall->by);

    if (UNIT_FACTION(fall->unit) == FACTION_BLUE)
    {
        if (fall->spared && gCrowd.roar >= Crowd_LivesAt()) /* and not only by a captain who owed them */
            Earn(fall->unit, EPITHET_BELOVED);
        return;
    }

    sLastBlow = place;

    if (place >= 0)
        BringsDown(fall->by, fall, &sFeats[place]);
}

void Deeds_SeeCaptainFinished(struct Unit * by)
{
    Earn(by, EPITHET_EXECUTIONER);
}

void Deeds_SeeDownPaid(struct Unit * by)
{
    int place = Build_Place(by);

    if (place < 0 || sFeats[place].cheered || !Epithet_Has(by, EPITHET_BELOVED))
        return;

    sFeats[place].cheered = TRUE;
    Crowd_Cheer(1);
}

/* ---------------------------------------------------------------- healing */

void Old_ExecStandardHeal(ProcPtr proc);

void Deeds_StaffHeals(ProcPtr proc)
{
    struct Heal heal;

    heal.by = GetUnit(gActionData.subjectIndex);
    heal.unit = GetUnit(gActionData.targetIndex);
    heal.before = heal.unit->curHP;
    Old_ExecStandardHeal(proc);
    Tell_healed(&heal);
}

void Deeds_SeeHealed(struct Heal * heal)
{
    int by = Build_Place(heal->by);
    int to = Build_Place(heal->unit);

    if (by < 0 || to < 0 || by == to)
        return;

    if (NEARLY_DEAD(heal->unit, heal->before))
    {
        sFeats[by].healed |= 1 << to;

        if (sFeats[by].healed & ~(1 << to))
            Earn(heal->by, EPITHET_KIND);
    }

    if (Epithet_Has(heal->by, EPITHET_KIND))
        sFeats[to].guarded = TRUE;
}

/* ---------------------------------------------------------------- what the names are good for */

static bool HasCompany(struct Unit * unit)
{
    int i;

    for (i = 0; i < TEAM_MOST; i++)
        if (i != Build_Place(unit) && Build_IsUp(Build_At(i)) && Build_Distance(unit, Build_At(i)) <= PEERLESS_ALONE)
            return TRUE;

    return FALSE;
}

static void ChangeOurs(struct Blow * blow, struct Unit * from, struct Unit * to)
{
    if (Epithet_Has(from, EPITHET_OX) && blow->damage < OX_LEAST) /* the armor. What comes after may still add */
        blow->damage = OX_LEAST;

    if (Epithet_Has(from, EPITHET_GIANTSLAYER) && to->curHP > Bar_HealthOf(from))
        blow->damage += GIANTSLAYER_DAMAGE;

    if (Epithet_Has(from, EPITHET_PEERLESS) && !HasCompany(from))
        blow->crit += PEERLESS_CRIT;

    if (Epithet_Has(from, EPITHET_SCAVENGER) && Past_FoundIt(from, blow->from->weapon))
        blow->damage += SCAVENGER_DAMAGE;

    if (Epithet_Has(from, EPITHET_CLOSER) && Build_CountUp(FACTION_RED) <= CLOSER_RIVALS)
        blow->damage += CLOSER_DAMAGE;
}

static void ChangeTheirs(struct Blow * blow, struct Unit * from, struct Unit * to, struct Feats * feats)
{
    if (Epithet_Has(to, EPITHET_UNDYING) && !feats->endured)
        blow->endures = TRUE;

    if (Epithet_Has(to, EPITHET_GHOST))
        blow->hit -= GHOST_AVOID;

    if (Epithet_Has(to, EPITHET_WALL) && (feats->hitNow || blow->already != 0))
        blow->damage -= WALL_GUARDS;

    if (Epithet_Has(to, EPITHET_EXECUTIONER) && Captain_Is(from))
        blow->hit -= EXECUTIONER_AVOID;

    if (feats->guarded)
        blow->damage -= KIND_GUARDS;
}

void Deeds_ChangeBlow(struct Blow * blow)
{
    struct Unit * from = &blow->from->unit;
    struct Unit * to = &blow->to->unit;

    if (blow->from->weapon == 0)
        return;

    if (Build_Place(from) >= 0)
        ChangeOurs(blow, from, to);

    if (Build_Place(to) >= 0)
        ChangeTheirs(blow, from, to, &sFeats[Build_Place(to)]);
}

/* ---------------------------------------------------------------- the end of a bout */

/* The crowd says one name a bout: that for the rarest deed, and none in the bout after one. Of two who did the same,
   whoever has fewer names. What nobody is named for is forgotten. */
static void KeepTheRarest(void)
{
    int i, j, who = -1, which = 0;

    for (i = 0; i < TEAM_MOST && !gNamedLast; i++)
        for (j = 0; j < EPITHETS_MOST; j++)
        {
            u8 epithet = gRun.mates[i].epithets[j];
            int better;

            if (!(epithet & SOON) || Build_At(i) == NULL || (Build_At(i)->state & US_DEAD))
                continue;

            better = who < 0 ? 1 : Rarity(gRun.mates[who].epithets[which]) - Rarity(epithet);

            if (better > 0 || (better == 0 && Epithet_Count(Build_At(i)) < Epithet_Count(Build_At(who))))
            {
                who = i;
                which = j;
            }
        }

    for (i = 0; i < TEAM_MOST; i++)
    {
        u8 * have = gRun.mates[i].epithets;

        for (j = EPITHETS_MOST - 1; j >= 0; j--)
            if ((have[j] & SOON) && (i != who || j != which))
                have[j] = EPITHET_NONE;

        if (have[0] == EPITHET_NONE)
        {
            have[0] = have[1];
            have[1] = EPITHET_NONE;
        }
    }
}

/* Won, and the map is still up: the last deeds, and then the crowd says the name. */
void Deeds_Names(ProcPtr proc)
{
    int i, j;

    for (i = 0; i < TEAM_MOST; i++)
    {
        struct Unit * unit = Build_At(i);
        struct Mate * mate = &gRun.mates[i];

        if (unit == NULL || (unit->state & US_DEAD))
            continue;

        if (i != sLastBlow)
            mate->lastBlows = 0;
        else
        {
            if (mate->lastBlows < CLOSER_BOUTS)
                mate->lastBlows++;
            if (mate->lastBlows == CLOSER_BOUTS) /* and once more after a bout that gave them no name */
                Earn(unit, EPITHET_CLOSER);
        }

        if (sFeats[i].scavenged)
            Earn(unit, EPITHET_SCAVENGER);
    }

    KeepTheRarest();

    for (i = 0; i < TEAM_MOST; i++)
        for (j = 0; j < EPITHETS_MOST; j++)
            if (gRun.mates[i].epithets[j] & SOON)
                News_Say(Build_At(i), MSG_EPITHET_EARNED, Epithet_Name(gRun.mates[i].epithets[j] & ~SOON));

    News_Show(proc);
}

void Deeds_BoutWon(void)
{
    int i, j;
    bool named = FALSE;

    for (i = 0; i < TEAM_MOST; i++)
        for (j = 0; j < EPITHETS_MOST; j++)
        {
            named |= (gRun.mates[i].epithets[j] & SOON) != 0;
            gRun.mates[i].epithets[j] &= ~SOON;
        }

    gNamedLast = named;
}
