/* What class powers do once a strike is over or someone has fallen of it. docs/arena/classes/classes.md has the rules. */

#include "powers.h"
#include "bosses.h"
#include "crowdpleaser.h"
#include "crowd.h"
#include "deeds.h"
#include "extra.h"
#include "trouble.h"
#include "weapons.h"
#include "bmmap.h"
#include "bmmind.h"
#include "bmudisp.h"
#include "soundwrapper.h"
#include "constants/songs.h"

#define MOST_HEALTH 63 /* that the game can store for ours */
#define BISHOP_HEALS 5
#define BISHOP_REACH 2

SCRATCH_DATA static u8 sDrained = 0; /* what a Druid gets back for the action that is on */
SCRATCH_DATA static u8 sDowned = 0;  /* who of ours downed someone in this action, on our turn */
SCRATCH_DATA static u8 sAgain = 0;   /* an Assassin has earned another go, and the game hasn't ended this one yet */

static CONST_DATA s8 sBeside[4][2] = { { 0, -1 }, { 1, 0 }, { 0, 1 }, { -1, 0 } };

static struct Unit * RivalAt(int x, int y)
{
    struct Unit * unit;

    if (x < 0 || y < 0 || x >= gBmMapSize.x || y >= gBmMapSize.y || gBmMapUnit[y][x] == 0)
        return NULL;

    unit = GetUnit(gBmMapUnit[y][x]);

    return UNIT_FACTION(unit) == FACTION_RED && Is_OnSand(unit) ? unit : NULL;
}

/* ------------------------------------------------------------------------------------------------ the Druid */

/* Health beyond full is gone once it is lost. */
static void ForgetExtra(struct Unit * unit)
{
    struct Feats * feats = FEATS(unit);
    int full = unit->maxHP - feats->extra;

    feats->extra = unit->curHP > full ? unit->curHP - full : 0;
    unit->maxHP = full + feats->extra;
}

static void Drain(struct Unit * unit, int dealt)
{
    bool legend = Power_IsLegend(unit, JOB_DRUID);
    int most;

    if (!Power_Has(unit, JOB_DRUID))
        return;

    if (!legend)
        dealt /= 2;

    if (dealt <= 0)
        return;

    if (Bar_Covers(unit)) /* guarded, for an attack of their own. A legend for hitting back too */
    {
        if (legend || gPlaySt.faction == FACTION_BLUE)
            Bar_Guard(unit);
        return;
    }

    sDrained += dealt;
    most = unit->curHP + sDrained;

    if (most > MOST_HEALTH)
        most = MOST_HEALTH;

    if (legend && unit->curHP != 0 && most > unit->maxHP)
    {
        FEATS(unit)->extra += most - unit->maxHP;
        unit->maxHP = most;
    }

    Heal_Later(unit, dealt);
}

/* --------------------------------------------------------------------------------------------- what a hit leaves */

static void LeaveElement(struct Unit * from, struct Unit * to)
{
    struct Feats * feats = FEATS(from);
    int first = feats->element != ELEMENT_NONE ? feats->element : ELEMENT_FIRE;
    int second = feats->second != ELEMENT_NONE && feats->second != first ? feats->second
        : first == ELEMENT_FROST ? ELEMENT_FIRE : ELEMENT_FROST;
    struct Unit * keeper = Power_Keeper(from, JOB_MAGE_KNIGHT);

    if (keeper == NULL || FEATS(keeper)->stormed)
        return;

    FEATS(keeper)->stormed = TRUE;
    Trouble_Give(to, Trouble_OfElement(first), from);

    if (Power_IsLegend(from, JOB_MAGE_KNIGHT))
        Trouble_Give(to, Trouble_OfElement(second), from);
}

static void Burn(struct Strike * strike, struct Unit * to)
{
    if (Power_Has(strike->from, JOB_MAGE) && Weapon_Trouble(strike->item) < 0)
        Trouble_Singe(to, strike->from);
}

static void Rob(struct Unit * by, struct Unit * rival)
{
    if (!Power_Has(by, JOB_ROGUE) || (FEATS(by)->robbed && !Power_IsLegend(by, JOB_ROGUE)))
        return;

    if (Weapon_KnockLoose(rival))
        FEATS(by)->robbed = TRUE;
}

/* ---------------------------------------------------------------------------------------------- whom else it hits */

/* A plain hit, from as far away as to was. */
static void AlsoHits(struct Unit * from, struct Unit * to, struct Unit * rival)
{
    if (rival == NULL)
        return;

    STRUCK(rival) |= BIT_OF(from) | WAS_HIT;
    Powers_Stays(from);
    Extra_PlainHit(from, rival, from->xPos + rival->xPos - to->xPos, from->yPos + rival->yPos - to->yPos);
    Powers_Stays(NULL);
}

/* Two Twins never go down in one charge, or the fight would be over at once. */
bool Charge_SparesTwin(struct Unit * from, struct Unit * to, struct Unit * behind)
{
    return Power_IsLegend(from, JOB_GREAT_KNIGHT) && Twin_Is(to->pCharacterData->number)
        && Twin_Is(behind->pCharacterData->number);
}

/* A charge that goes on through the line */
static void RunsInto(struct Unit * from, struct Unit * to, struct Unit * rival)
{
    if (rival == NULL)
        return;

    STRUCK(rival) |= BIT_OF(from) | WAS_HIT;
    Powers_Stays(from);
    Extra_HalfHit(from, rival, from->xPos + rival->xPos - to->xPos, from->yPos + rival->yPos - to->yPos,
        Charge_SparesTwin(from, to, rival));
    Powers_Stays(NULL);
}

/* Half the damage, and all that the hit leaves */
static void SplashFrom(struct Strike * strike, struct Unit * rival)
{
    struct Unit * from = strike->from;
    int half = strike->full / 2;

    STRUCK(rival) |= BIT_OF(from) | WAS_HIT;
    Burn(strike, rival);

    if (strike->element != ELEMENT_NONE)
        Trouble_Give(rival, Trouble_OfElement(strike->element), from);

    if (Weapon_Trouble(strike->item) >= 0)
        Trouble_Give(rival, Weapon_Trouble(strike->item), from);

    if (half > 0)
    {
        Harm_Later(rival, from, half, HARM_SPLASH);
        Drain(from, half < rival->curHP ? half : rival->curHP);
    }
}

/* Of side, beside x, y: the one with the least health, or NULL. */
static struct Unit * WeakestBeside(int side, int x, int y, struct Unit * except)
{
    struct Unit * found = NULL;
    int i;

    for (i = side + 1; i < side + 0x40; i++)
    {
        struct Unit * unit = GetUnit(i);

        if (Is_OnSand(unit) && unit != except && RECT_DISTANCE(unit->xPos, unit->yPos, x, y) == 1
            && (found == NULL || unit->curHP < found->curHP))
            found = unit;
    }

    return found;
}

static void Spread(struct Strike * strike)
{
    struct Unit * from = strike->from;
    struct Unit * to = strike->to;
    int i;

    if (strike->crit && Power_IsLegend(from, JOB_SWORDMASTER))
        for (i = 0; i < 4; i++)
            AlsoHits(from, to, RivalAt(to->xPos + sBeside[i][0], to->yPos + sBeside[i][1]));

    if (!strike->hittingBack && Power_IsLegend(from, JOB_WARRIOR))
        for (i = 0; i < 4; i++)
        {
            struct Unit * rival = RivalAt(from->xPos + sBeside[i][0], from->yPos + sBeside[i][1]);

            if (rival != to)
                AlsoHits(from, to, rival);
        }

    if (!strike->hittingBack && Power_IsLegend(from, JOB_GREAT_KNIGHT)
        && RECT_DISTANCE(from->xPos, from->yPos, to->xPos, to->yPos) == 1)
        for (i = 1; i <= CHARGE_TILES; i++)
            RunsInto(from, to,
                RivalAt(to->xPos + i * (to->xPos - from->xPos), to->yPos + i * (to->yPos - from->yPos)));

    if (Power_IsLegend(from, JOB_SAGE))
    {
        for (i = 0; i < 4; i++)
        {
            struct Unit * rival = RivalAt(to->xPos + sBeside[i][0], to->yPos + sBeside[i][1]);

            if (rival != NULL)
                SplashFrom(strike, rival);
        }
    }
    else if (Power_Has(from, JOB_SAGE))
    {
        struct Unit * rival = WeakestBeside(FACTION_RED, to->xPos, to->yPos, to);

        if (rival != NULL)
            SplashFrom(strike, rival);
    }
}

void Powers_SeeStrike(struct Strike * strike)
{
    struct Unit * from = strike->from;
    struct Unit * to = strike->to;

    if (UNIT_FACTION(from) != FACTION_BLUE || UNIT_FACTION(to) != FACTION_RED)
        return;

    STRUCK(to) |= BIT_OF(from);

    if (!strike->landed)
        return;

    STRUCK(to) |= WAS_HIT;

    if (!Is_OurPerson(from))
        return;

    if (strike->crit && !strike->paidCrit && !strike->hittingBack && Power_Has(from, JOB_HERO))
        Crowd_Cheer(1);

    Drain(from, strike->damage);
    Spread(strike);
    Burn(strike, to);
    LeaveElement(from, to);

    if (to->curHP == 0)
        return;

    Rob(from, to);

    if (!FEATS(from)->held && Power_IsLegend(from, JOB_RANGER))
    {
        FEATS(from)->held = TRUE;
        Trouble_Give(to, TROUBLE_HELD, from);
    }
}

void Powers_SeeTrap(struct Sprung * sprung)
{
    if (sprung->by != NULL && Is_OurPerson(sprung->by) && UNIT_FACTION(sprung->unit) == FACTION_RED)
        Rob(sprung->by, sprung->unit);
}

/* A Sage's enchantment or curse */
void Powers_SeeTrick(struct Trick * trick)
{
    struct Unit * weakest;
    int i, side;

    if (trick->to == NULL || !Power_Has(trick->from, JOB_SAGE))
        return;

    side = UNIT_FACTION(trick->to);
    weakest = WeakestBeside(side, trick->to->xPos, trick->to->yPos, trick->to);

    for (i = side + 1; i < side + 0x40; i++)
    {
        struct Unit * unit = GetUnit(i);

        if (!Is_OnSand(unit) || unit == trick->to
            || RECT_DISTANCE(unit->xPos, unit->yPos, trick->to->xPos, trick->to->yPos) != 1
            || (unit != weakest && !Power_IsLegend(trick->from, JOB_SAGE)))
            continue;

        if (trick->element != ELEMENT_NONE)
            Weapon_Enchant(unit, trick->element, trick->from);
        else
            Trouble_Give(unit, trick->trouble, trick->from);
    }
}

/* ------------------------------------------------------------------------------------------------- downing someone */

void Power_Heals(struct Unit * by, struct Unit * unit, int amount)
{
    struct Heal heal;

    if (!Can_BeMended(unit))
        return;

    heal.by = by;
    heal.unit = unit;
    heal.before = unit->curHP;
    Heal_Later(unit, amount);

    if (unit != by)
        Tell_healed(&heal);
}

static void Bless(struct Unit * by)
{
    int i;

    for (i = FACTION_BLUE + 1; i < FACTION_GREEN; i++)
    {
        struct Unit * unit = GetUnit(i);

        if (!Is_OnSand(unit) || RECT_DISTANCE(unit->xPos, unit->yPos, by->xPos, by->yPos) > BISHOP_REACH)
            continue;

        Power_Heals(by, unit, BISHOP_HEALS);
    }
}

/* A Hero's down is worth more */
static bool IsHeros(struct Fall * fall)
{
    return UNIT_FACTION(fall->unit) == FACTION_RED && fall->by != NULL && Is_OurPerson(fall->by)
        && gPlaySt.faction == FACTION_BLUE && Power_Has(fall->by, JOB_HERO) && Twins_DownPays(fall->unit);
}

void Powers_WillPay(struct FallPays * pays)
{
    if (IsHeros(&pays->fall))
        pays->roar++;
}

void Powers_SeeFall(struct Fall * fall)
{
    struct Unit * by = fall->by;

    if (UNIT_FACTION(fall->unit) != FACTION_RED)
        return;

    /* where a Necromancer can find them */
    Fighter_Of(fall->unit)->fellX = fall->unit->xPos + 1;
    Fighter_Of(fall->unit)->fellY = fall->unit->yPos + 1;

    if (by == NULL || !Is_OurPerson(by) || (fall->how != HARM_STRIKE && fall->how != HARM_SPLASH))
        return;

    if (Power_Has(by, JOB_BISHOP))
        Bless(by);

    if (gPlaySt.faction != FACTION_BLUE)
        return;

    if (IsHeros(fall))
        Crowd_Cheer(1);

    sDowned = by->index;
}

void Powers_ActionOver(ProcPtr proc)
{
    struct Unit * unit = gActiveUnit;
    struct Unit * keeper;
    int i;

    sDrained = 0;
    sAgain = FALSE;

    for (i = FACTION_BLUE + 1; i <= TEAM_MOST; i++)
        if (Is_OurPerson(GetUnit(i)))
            ForgetExtra(GetUnit(i));

    if (sDowned != 0 && sDowned == (u8) unit->index && Is_OurPerson(unit) && Is_OnSand(unit))
    {
        keeper = Power_Keeper(unit, JOB_ASSASSIN);

        if (keeper != NULL && (!FEATS(keeper)->again || Power_IsLegend(unit, JOB_ASSASSIN)))
        {
            FEATS(keeper)->again = TRUE;
            sAgain = TRUE;
        }
    }

    sDowned = 0;
}

bool Power_GoesAgain(void)
{
    bool again = sAgain;

    sAgain = FALSE;

    if (again)
    {
        gActiveUnit->state &= ~(US_UNSELECTABLE | US_HAS_MOVED | US_HAS_MOVED_AI);
        PlaySoundEffect(SONG_5A);
    }

    return again;
}

void Powers_Forget(void)
{
    sAgain = FALSE;
    sDrained = 0;
    sDowned = 0;
}

void Powers_BoutEnds(void)
{
    int i;

    for (i = FACTION_BLUE + 1; i <= TEAM_MOST; i++)
    {
        struct Unit * unit = GetUnit(i);

        if (!Is_OurPerson(unit))
            continue;

        unit->maxHP -= FEATS(unit)->extra;
        FEATS(unit)->extra = 0;

        if (unit->curHP > unit->maxHP)
            unit->curHP = unit->maxHP;
    }
}
