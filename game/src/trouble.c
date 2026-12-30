/* What troubles do, how long they last, and coming undone. trouble.h says how to cause them, and trouble_show.c has
   what is on the screen. */

#include "trouble.h"
#include "builds.h"
#include "crowdpleaser.h"
#include "charms.h"
#include "floor.h"
#include "moving.h"
#include "run.h"
#include "bm.h"
#include "bmmap.h"
#include "bmmind.h"
#include "bmudisp.h"
#include "bmusailment.h"
#include "event.h"
#include "eventinfo.h"
#include "fontgrp.h"
#include "functions.h"
#include "mu.h"
#include "popup.h"
#include "soundwrapper.h"
#include "constants/songs.h"

#define UNDONE_BY 3 /* so many different ones */
#define STUCK_TURNS 1
#define OTHER_TURNS 2
#define UNTIL_THEIRS 3 /* no turns, but gone as their next one begins. More than any count of turns */
#define MOST_COMING 24
#define UNDONE_FRAMES 60

void BeginUnitHealAnim(struct Unit * unit, int healed); /* bmusailment.c */

enum
{
    COMING_HARM,
    COMING_HEALING,
    COMING_SPARK, /* harm, and whoever stands after it is shocked */
    COMING_UNDONE,
};

/* What is still to be shown, in order. Never longer than one action, so nothing of it is saved. */
struct Coming
{
    u8 what;
    u8 unit;
    u8 by;
    u8 amount;
    u8 how;
};

SCRATCH_DATA static struct Coming sComing[MOST_COMING] = { 0 };
SCRATCH_DATA static u8 sComingCount = 0;

void Old_TickActiveFactionTurn(void);

/* ------------------------------------------------------------------------------------------ who has what */

/* So many turns of theirs are left. */
static int Left(struct Fighter * fighter, int trouble)
{
    switch (trouble)
    {
    case TROUBLE_HELD:
        return fighter->held;
    case TROUBLE_BURNING:
        return fighter->burning;
    case TROUBLE_FROZEN:
        return fighter->frozen;
    case TROUBLE_SHOCKED:
        return fighter->shocked;
    case TROUBLE_CRACKED:
        return fighter->cracked;
    case TROUBLE_BLINDED:
        return fighter->blinded;
    case TROUBLE_LURED:
        return fighter->lured;
    default:
        return 0;
    }
}

static void SetLeft(struct Fighter * fighter, int trouble, int turns)
{
    switch (trouble)
    {
    case TROUBLE_HELD:
        fighter->held = turns;
        break;
    case TROUBLE_BURNING:
        fighter->burning = turns;
        break;
    case TROUBLE_FROZEN:
        fighter->frozen = turns;
        break;
    case TROUBLE_SHOCKED:
        fighter->shocked = turns;
        break;
    case TROUBLE_CRACKED:
        fighter->cracked = turns;
        break;
    case TROUBLE_BLINDED:
        fighter->blinded = turns;
        break;
    case TROUBLE_LURED:
        fighter->lured = turns;
        break;
    }
}

s8 Trouble_Has(struct Unit * unit, int trouble)
{
    return Left(Fighter_Of(unit), trouble) != 0;
}

int Trouble_Count(struct Unit * unit)
{
    int trouble, count = 0;

    for (trouble = 0; trouble < TROUBLES; trouble++)
        count += Trouble_Has(unit, trouble);

    return count;
}

s8 Trouble_IsStuck(struct Unit * unit)
{
    struct Fighter * fighter = Fighter_Of(unit);

    return fighter->held != 0 || fighter->frozen != 0;
}

static s8 IsStanding(struct Unit * unit)
{
    return unit != NULL && UNIT_IS_VALID(unit) && unit->curHP != 0 && !(unit->state & (US_DEAD | US_NOT_DEPLOYED | US_RESCUED));
}

struct Unit * Trouble_By(struct Unit * unit, int trouble)
{
    struct Fighter * fighter = Fighter_Of(unit);
    struct Unit * by = NULL;

    if (trouble == TROUBLE_BURNING && (fighter->burning || fighter->singed))
        by = Floor_Whose(fighter->burnedBy);
    else if (trouble == TROUBLE_LURED && fighter->lured)
        by = Floor_Whose(fighter->luredBy);

    return IsStanding(by) ? by : NULL;
}

void Trouble_End(struct Unit * unit, int trouble)
{
    SetLeft(Fighter_Of(unit), trouble, 0);
}

void Trouble_EndAll(struct Unit * unit)
{
    int trouble;

    for (trouble = 0; trouble < TROUBLES; trouble++)
        Trouble_End(unit, trouble);

    Fighter_Of(unit)->singed = FALSE;
}

/* ----------------------------------------------------------------------------------------------- causing */

static int IndexOf(struct Unit * unit)
{
    return unit != NULL ? (u8) unit->index : 0;
}

static void Queue(int what, struct Unit * unit, struct Unit * by, int amount, int how)
{
    struct Coming * coming = &sComing[sComingCount];

    if (sComingCount == MOST_COMING || unit == NULL)
        return;

    sComingCount++;
    coming->what = what;
    coming->unit = unit->index;
    coming->by = IndexOf(by);
    coming->amount = amount > 0xFF ? 0xFF : amount;
    coming->how = how;
}

void Harm_Later(struct Unit * unit, struct Unit * by, int damage, int how)
{
    Queue(COMING_HARM, unit, by, damage > 0 ? damage : 0, how);
}

int Harm_Waiting(struct Unit * unit)
{
    int i, sum = 0;

    for (i = 0; i < sComingCount; i++)
        if (sComing[i].what == COMING_HARM && sComing[i].unit == IndexOf(unit))
            sum += sComing[i].amount;

    return sum;
}

void Heal_Later(struct Unit * unit, int amount)
{
    if (amount > 0)
        Queue(COMING_HEALING, unit, NULL, amount, 0);
}

int Harm_Now(int damage)
{
    int circuit = gBout.fight == FIGHT_OF_RUN ? CIRCUIT_OF(gRun.won + 1) : 1;

    if (circuit < 2)
        return damage;

    return (damage * (circuit == 2 ? HARM_CIRCUIT_2 : HARM_CIRCUIT_3) + 50) / 100;
}

/* Water carries it to everyone else who stands in it, on both sides. Only their own are shocked too. */
static void SparkThroughWater(struct Unit * unit, struct Unit * by)
{
    int i;

    for (i = 1; i < 0xC0; i++)
    {
        struct Unit * other = GetUnit(i);

        if (IsStanding(other) && other != unit && Floor_IsSoaked(other))
            Queue(UNIT_FACTION(other) == UNIT_FACTION(unit) ? COMING_SPARK : COMING_HARM, other, by,
                Harm_Now(SHOCKED_DAMAGE), HARM_TROUBLE);
    }
}

/* The nearest of their own, and of several the weakest. */
static void SparkFrom(struct Unit * unit, struct Unit * by)
{
    struct Unit * found = NULL;
    int nearest = SHOCKED_REACH + 1;
    int i, side = UNIT_FACTION(unit);

    if (Floor_IsSoaked(unit))
    {
        SparkThroughWater(unit, by);
        return;
    }

    for (i = side + 1; i < side + 0x40; i++)
    {
        struct Unit * other = GetUnit(i);
        int distance;

        if (!IsStanding(other) || other == unit)
            continue;

        distance = RECT_DISTANCE(unit->xPos, unit->yPos, other->xPos, other->yPos);

        if (distance < nearest || (found != NULL && distance == nearest && other->curHP < found->curHP))
        {
            found = other;
            nearest = distance;
        }
    }

    if (found != NULL)
        Queue(COMING_SPARK, found, by, Harm_Now(SHOCKED_DAMAGE), HARM_TROUBLE);
}

static int TurnsFor(struct Unit * unit, int trouble)
{
    struct Fighter * fighter = Fighter_Of(unit);
    s8 now = gPlaySt.faction == UNIT_FACTION(unit); /* the turn they are in doesn't count */

    if (trouble == TROUBLE_BURNING) /* it counts when it hurts */
        return OTHER_TURNS;

    if (trouble != TROUBLE_HELD && trouble != TROUBLE_FROZEN)
        return now ? OTHER_TURNS + 1 : OTHER_TURNS;

    /* a captain tears through every one but the first, or one Trapper could hold them for the whole fight. It only
       ends the walk they are on, or is there for the rest of our turn. What still holds them isn't cut short. */
    if (fighter->snares != 0 && (unit->pCharacterData->attributes & CA_BOSS))
        return Left(fighter, trouble) != 0 ? Left(fighter, trouble) : now ? STUCK_TURNS : UNTIL_THEIRS;

    if (fighter->snares != 0xFF)
        fighter->snares++;

    return now ? STUCK_TURNS + 1 : STUCK_TURNS;
}

static s8 Give(struct Unit * unit, int trouble, struct Unit * by, s8 jumps)
{
    struct Affliction affliction;
    struct Fighter * fighter;

    if (unit == NULL || (unit->index & 0x3F) == 0 || (trouble == TROUBLE_LURED && UNIT_FACTION(unit) != FACTION_RED))
        return FALSE;

    if (trouble == TROUBLE_SHOCKED && jumps && unit->curHP == 0)
        SparkFrom(unit, by);

    if (!IsStanding(unit))
        return FALSE;

    affliction.unit = unit;
    affliction.by = by;
    affliction.trouble = trouble;
    affliction.refused = FALSE;
    Tell_trouble(&affliction);

    if (affliction.refused)
        return FALSE;

    if (trouble == TROUBLE_SHOCKED && jumps)
        SparkFrom(unit, by);

    fighter = Fighter_Of(unit);
    SetLeft(fighter, trouble, TurnsFor(unit, trouble));

    if (trouble == TROUBLE_BURNING)
    {
        fighter->burnedBy = IndexOf(by);
        fighter->singed = FALSE;
    }

    if (trouble == TROUBLE_LURED)
        fighter->luredBy = IndexOf(by);

    /* ours never come undone, until there are rivals with tricks (B92) */
    if (UNIT_FACTION(unit) == FACTION_RED && Trouble_Count(unit) >= UNDONE_BY)
    {
        struct Undone undone;

        Trouble_EndAll(unit);
        Queue(COMING_UNDONE, unit, by, Harm_Now(UNDONE_DAMAGE), HARM_TROUBLE);
        undone.unit = unit;
        undone.by = by;
        Tell_undone(&undone);
    }

    return TRUE;
}

s8 Trouble_Give(struct Unit * unit, int trouble, struct Unit * by)
{
    return Give(unit, trouble, by, TRUE);
}

void Trouble_Singe(struct Unit * unit, struct Unit * by)
{
    struct Fighter * fighter;

    if (!IsStanding(unit) || Trouble_Has(unit, TROUBLE_BURNING) || Floor_IsSoaked(unit))
        return;

    fighter = Fighter_Of(unit);
    fighter->singed = TRUE;
    fighter->burnedBy = IndexOf(by);
}

int Trouble_OfElement(int element)
{
    return element == ELEMENT_FIRE ? TROUBLE_BURNING : element == ELEMENT_FROST ? TROUBLE_FROZEN : TROUBLE_SHOCKED;
}

void Weapon_Enchant(struct Unit * unit, int element, struct Unit * by)
{
    struct Fighter * fighter = Fighter_Of(unit);

    fighter->element = element;
    fighter->elementHits = element != ELEMENT_NONE ? ENCHANTED_HITS : 0;
    fighter->elementBy = IndexOf(by);
}

/* ---------------------------------------------------------------------------------------------- in a blow */

void Trouble_ChangesBlow(struct Blow * blow)
{
    if (Trouble_Has(&blow->to->unit, TROUBLE_CRACKED))
        blow->damage += CRACKED_DAMAGE;

    if (Fighter_Of(&blow->from->unit)->elementHits != 0)
        blow->damage += ENCHANTED_DAMAGE;

    if (Trouble_Has(&blow->from->unit, TROUBLE_BLINDED))
        blow->halved = TRUE;
}

void Trouble_SeesStrike(struct Strike * strike)
{
    if (strike->landed && strike->element != ELEMENT_NONE)
        Trouble_Give(strike->to, Trouble_OfElement(strike->element), Floor_Whose(Fighter_Of(strike->from)->elementBy));
}

/* The next rival to come may get their place. */
void Trouble_SeesFall(struct Fall * fall)
{
    Trouble_EndAll(fall->unit);
    Weapon_Enchant(fall->unit, ELEMENT_NONE, NULL);
}

void Trouble_Forget(void)
{
    sComingCount = 0;
}

/* Nothing follows ours out of the arena. */
void Trouble_BoutEnds(void)
{
    int i;

    for (i = FACTION_BLUE + 1; i <= FACTION_BLUE + MOST_FIGHTERS; i++)
    {
        Trouble_EndAll(GetUnit(i));
        Weapon_Enchant(GetUnit(i), ELEMENT_NONE, NULL);
    }
}

/* ------------------------------------------------------------------------------------------- as turns go by */

static void EndUntilTheirs(int side)
{
    int i;

    for (i = side + 1; i < side + 0x40; i++)
    {
        struct Unit * unit = GetUnit(i);

        if (unit == NULL || !UNIT_IS_VALID(unit))
            continue;

        if (Left(Fighter_Of(unit), TROUBLE_HELD) == UNTIL_THEIRS)
            Trouble_End(unit, TROUBLE_HELD);

        if (Left(Fighter_Of(unit), TROUBLE_FROZEN) == UNTIL_THEIRS)
            Trouble_End(unit, TROUBLE_FROZEN);
    }
}

/* The other side's turn is over. */
void Trouble_NextSide(u8 * side)
{
    int over = *side == FACTION_BLUE ? FACTION_RED : FACTION_BLUE;
    int i, trouble;

    EndUntilTheirs(*side);

    for (i = over + 1; i < over + 0x40; i++)
    {
        struct Unit * unit = GetUnit(i);

        if (unit == NULL || !UNIT_IS_VALID(unit))
            continue;

        for (trouble = 0; trouble < TROUBLES; trouble++)
        {
            int left = Left(Fighter_Of(unit), trouble);

            if (left != 0 && trouble != TROUBLE_BURNING)
                SetLeft(Fighter_Of(unit), trouble, left - 1);
        }
    }
}

/* The burnt may have been the last. */
static void Burns_AreOver(ProcPtr proc)
{
    if (CheckForWaitEvents())
        RunWaitEvents();
}

static CONST_DATA struct ProcCmd sBurns[] = {
    PROC_CALL(Trouble_Settle),
    PROC_SLEEP(0),
    PROC_CALL(News_Show),
    PROC_SLEEP(0),
    PROC_CALL(Burns_AreOver),
    PROC_WHILE(EventEngineExists),
    PROC_END,
};

/* The game counts down its own conditions here, once it has said whose turn it is. It passes the proc too. */
void Trouble_TurnBegins(ProcPtr proc)
{
    int i;

    Old_TickActiveFactionTurn();

    for (i = gPlaySt.faction + 1; i < gPlaySt.faction + 0x40; i++)
    {
        struct Unit * unit = GetUnit(i);
        struct Fighter * fighter;
        struct Unit * by;
        int fire;

        if (!IsStanding(unit))
            continue;

        fighter = Fighter_Of(unit);
        by = Floor_Whose(fighter->burnedBy);

        fire = fighter->burning ? Harm_Now(BURNING_DAMAGE) : fighter->singed ? SINGE_DAMAGE : 0;

        if (fire != 0 && Charm_DrinksFire(unit))
            Heal_Later(unit, fire);
        else if (fire != 0)
            Harm_Later(unit, by, fire, HARM_TROUBLE);

        if (fighter->burning)
            fighter->burning--;

        fighter->singed = FALSE;
    }

    if (sComingCount != 0 || Bar_TurnMatters())
    {
        gActiveUnit = GetUnit(sComingCount != 0 ? sComing[0].unit : FACTION_BLUE + 1); /* the checks want somewhere to look */
        Proc_StartBlocking(sBurns, proc);
    }
}

/* ----------------------------------------------------------------------------------- showing what is to come */

struct SettleProc
{
    PROC_HEADER;
    struct Coming now;
    u8 fell;
    u8 subject;
};

static CONST_DATA struct PopupInstruction sPopupUndone[] = {
    POPUP_SOUND(SONG_5A),
    POPUP_COLOR(TEXT_COLOR_SYSTEM_BLUE),
    POPUP_UNIT_NAME,
    POPUP_COLOR(TEXT_COLOR_SYSTEM_WHITE),
    POPUP_MSG(MSG_COMES_UNDONE),
    POPUP_END
};

/* Whoever has just acted is still drawn as someone who moves. */
static void Settle_Begin(struct SettleProc * proc)
{
    proc->subject = gActionData.subjectIndex;
    EndAllMus();

    if (IsStanding(gActiveUnit))
        gActiveUnit->state &= ~US_HIDDEN;

    RefreshEntityBmMaps();
    RefreshUnitSprites();
}

static void Settle_Next(struct SettleProc * proc)
{
    struct Unit * unit;
    int i;

    do
    {
        if (sComingCount == 0)
        {
            Proc_Goto(proc, 1);
            return;
        }

        proc->now = sComing[0];
        sComingCount--;

        for (i = 0; i < sComingCount; i++)
            sComing[i] = sComing[i + 1];

        unit = GetUnit(proc->now.unit);
    } while (!IsStanding(unit) || (proc->now.what == COMING_HEALING && !Can_BeMended(unit)));

    EnsureCameraOntoPosition(proc, unit->xPos, unit->yPos);

    if (proc->now.what == COMING_UNDONE)
    {
        SetPopupUnit(unit);
        NewPopup_Simple(sPopupUndone, UNDONE_FRAMES, 0, proc);
    }
}

static void Settle_Show(struct SettleProc * proc)
{
    struct Unit * unit = GetUnit(proc->now.unit);

    if (proc->now.what != COMING_HEALING)
    {
        Floor_ShowHurt(unit, proc->now.amount, proc->now.how);
        return;
    }

    gActionData.subjectIndex = unit->index;
    HideUnitSprite(unit);
    BeginUnitHealAnim(unit, Bar_Covers(unit) ? 0 : proc->now.amount);
}

static void Settle_Do(struct SettleProc * proc)
{
    struct Unit * unit = GetUnit(proc->now.unit);
    struct Unit * by = Floor_Whose(proc->now.by);

    proc->fell = FALSE;

    if (proc->now.what == COMING_HEALING)
    {
        AddUnitHp(unit, proc->now.amount);
        return;
    }

    proc->fell = Floor_Hurts(proc, unit, by, proc->now.amount, proc->now.how);

    if (proc->now.what == COMING_SPARK)
        Give(unit, TROUBLE_SHOCKED, by, FALSE);
}

static void Settle_Told(struct SettleProc * proc)
{
    if (proc->fell)
        Tell_fallen(proc);
}

static void Settle_End(struct SettleProc * proc)
{
    gActionData.subjectIndex = proc->subject;
}

static CONST_DATA struct ProcCmd sSettle[] = {
    PROC_CALL(Settle_Begin),
    PROC_SLEEP(1),

PROC_LABEL(0),
    PROC_CALL(Settle_Next),
    PROC_SLEEP(0),
    PROC_CALL(Settle_Show),
    PROC_SLEEP(0),
    PROC_CALL(Floor_HurtShown),
    PROC_CALL(Settle_Do),
    PROC_SLEEP(0),
    PROC_CALL(Settle_Told),
    PROC_SLEEP(0),
    PROC_GOTO(0),

PROC_LABEL(1),
    PROC_CALL(Settle_End),
    PROC_END,
};

s8 Trouble_Settle(ProcPtr proc)
{
    if (sComingCount == 0)
        return FALSE;

    Proc_StartBlocking(sSettle, proc);
    return TRUE;
}
