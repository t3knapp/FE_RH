/* A player for measure.py: what a decent person would do next, by the game's own sums. It is never in the hack.

   measure.py puts this behind a copy of src/rivals.c with the two sides swapped, so ours are weighed as rivals are:
   the same practice battles, setting someone up for a friend, finishing whoever is off balance. What it adds is care:
   a person looks at who could hit them back on the other side's turn, and minds losing someone for good. */

#include "crowd.h"
#include "bosses.h"
#include "beasts.h"
#include "loot.h"
#include "classes.h"

#define RISK_PERCENT 45      /* of all that could be done to them there. They won't all go for the same one */
#define LOSING_SOMEONE 1800  /* if all of it together could bring them down */
#define LOSING_THE_NOBLE 12000 /* and with them the run */
#define DRINKING 1500        /* to be ready for more, if they are hurt and have something for it */
#define PATIENCE 6           /* turns of keeping out of reach */
#define A_STEP_AWAY 25       /* for whoever waits: don't lose touch */

enum
{
    PILOT_NOBODY,
    PILOT_ATTACKS,
    PILOT_WAITS,
};

/* What to do next. measure.py reads it and presses the buttons. */
struct Pilot
{
    u8 what, unit, x, y, target, slot, again, spare;
    s32 worth;
};

SCRATCH_DATA struct Pilot gPilot = { 0 };

/* Who of ours fell in this bout, and how high the roar was: the crowd's answer hangs on it. For the questions on how
   often anyone lives. measure.py's build listens to fall with it, behind the crowd. */
struct PilotFall
{
    u8 roar, turn, spared, person;
};

SCRATCH_DATA struct PilotFall gPilotFalls[8] = { 0 };

void Pilot_SeesFall(struct Fall * fall)
{
    int i;

    /* the sides are swapped here: these are ours */
    if (UNIT_FACTION(fall->unit) != FACTION_RED || Is_Risen(fall->unit) || Bar_IsOn())
        return;

    for (i = 0; i < 8; i++)
        if (gPilotFalls[i].person == 0)
        {
            gPilotFalls[i].roar = gCrowd.roar;
            gPilotFalls[i].turn = gPlaySt.chapterTurnNumber;
            gPilotFalls[i].spared = fall->spared;
            gPilotFalls[i].person = fall->unit->pCharacterData->number;
            return;
        }
}

void Pilot_BoutBegins(void)
{
    CpuFill16(0, gPilotFalls, sizeof(gPilotFalls));
}

/* In hundredths: how much a person minds danger now. A last rival can only go for one of us, and running about for
   turns on end wins nothing. */
static int Pilot_Nerves(void)
{
    int i, ours = 0, rivals = 0, minds = 100;

    for (i = 1; i <= OURS; i++)
    {
        rivals += OnTheSand(GetUnit(FACTION_BLUE + i)) ? 1 : 0; /* the sides are swapped here */
        ours += OnTheSand(GetUnit(FACTION_RED + i)) ? 1 : 0;
    }

    if (rivals == 1 && ours > 1)
        minds /= ours;

    if (gPlaySt.chapterTurnNumber > PATIENCE)
        minds = minds * PATIENCE / gPlaySt.chapterTurnNumber / 2;

    return minds;
}

/* In hundredths of a health point: the most that rivals could do to someone here on their turn */
static int Pilot_Risk(struct Unit * unit, int x, int y, bool8 braced)
{
    int i, sum = 0, worst = 0, risk;

    for (i = FACTION_BLUE + 1; i <= FACTION_BLUE + OURS; i++) /* the sides are swapped here: these are rivals */
    {
        struct Unit * rival = GetUnit(i);
        int item, range, damage, hit;

        if (!OnTheSand(rival))
            continue;

        item = GetUnitEquippedWeapon(rival);
        range = item != 0 ? GetItemMaxRange(item) : 0;

        if (range == 0 || RECT_DISTANCE(rival->xPos, rival->yPos, x, y)
                > (Trouble_IsStuck(rival) ? 0 : UNIT_MOV(rival)) + range)
            continue;

        damage = rival->pow + GetItemMight(item) - (GetItemAttributes(item) & IA_MAGIC ? unit->res : unit->def);
        hit = rival->skl * 2 + GetItemHit(item) - unit->spd * 2;

        if (damage <= 0 || hit <= 0)
            continue;

        if (Floor_WillSoak(x, y))
            damage += SOAKED_DAMAGE;

        if (Bar_Covers(unit)) /* the Crowdpleaser's: what it costs the bar, which is both their health and the run */
            damage = Bar_Shows(unit, damage, FALSE);

        if (hit > 100)
            hit = 100;
        if (rival->spd - unit->spd >= 4)
            damage *= 2;

        sum += damage * hit;
        worst += damage;
    }

    if (braced)
    {
        sum = sum * 3 / 4;
        worst = worst * 3 / 4;
    }

    /* what the floor does there next. The lion only bites the weakest, but that is often whoever minds it most */
    if (Floor_Danger(x, y) == DANGER_HURTS)
    {
        int harm = Moving_Kind() == MOVES_FIRE ? FIRE_DAMAGE : BITE_DAMAGE;

        if (Bar_Covers(unit))
            harm = Bar_ShowsHarm(unit, harm, HARM_FLOOR);

        sum += harm * 100;
        worst += harm;
    }

    risk = sum * RISK_PERCENT / 100 * (Bar_Covers(unit) ? BAR_WORTH : 1);

    if (worst >= unit->curHP)
    {
        int dear = unit->pCharacterData->number == PID_LORD || Bar_Covers(unit) ? LOSING_THE_NOBLE
            : gCrowd.roar - 1 >= Crowd_LivesAt() ? LOSING_SOMEONE / 2 : LOSING_SOMEONE;

        /* from just possible to as good as sure, by how much of their health it takes away on average */
        int sure = sum / unit->curHP;

        if (sure < 20)
            sure = 20;
        if (sure > 100)
            sure = 100;

        risk += dear * sure / 100;
    }

    return risk * Pilot_Nerves() / 100;
}

/* What our beast gets out of ending its move here: a meal, off the sand. In hundredths of a health point */
#define A_MEAL 300

int Pilot_Meal(struct Unit * unit, int x, int y)
{
    struct OnSand * thing = Sand_At(x, y);
    int third = (unit->maxHP + 2) / 3, missing = unit->maxHP - unit->curHP;

    if (thing == NULL || !Is_OurBeast(unit) || !Beast_CanEat(thing->item) || thing->owner == FACTION_BLUE + 1)
        return 0;

    return A_MEAL + (missing < third ? missing : third) * 100;
}

/* The best place to wait, with gBmMapMovement as ShowReach left it. Says what it is worth, which is never above 0. */
static int Pilot_Hold(struct Unit * unit, struct Plan * plan)
{
    int x, y, i, best = -0x7FFFFFFF;

    plan->x = unit->xPos;
    plan->y = unit->yPos;

    for (y = 0; y < gBmMapSize.y; y++)
        for (x = 0; x < gBmMapSize.x; x++)
        {
            int worth, nearest = 0xFF;

            if (!Rival_CanStopAt(unit, x, y))
                continue;

            for (i = FACTION_BLUE + 1; i <= FACTION_BLUE + OURS; i++)
                if (OnTheSand(GetUnit(i)) && RECT_DISTANCE(GetUnit(i)->xPos, GetUnit(i)->yPos, x, y) < nearest)
                    nearest = RECT_DISTANCE(GetUnit(i)->xPos, GetUnit(i)->yPos, x, y);

            worth = Pilot_Meal(unit, x, y) - Pilot_Risk(unit, x, y, TRUE) - nearest * A_STEP_AWAY;
            if (IS_MARKED(x, y)) /* only if there is nowhere else */
                worth -= 4 * LOSING_THE_NOBLE;

            if (worth > best)
            {
                best = worth;
                plan->x = x;
                plan->y = y;
            }
        }

    return best;
}

/* The road says it before anyone fights them: a Twin gets up again unless both are down. So whoever is worn down waits
   until the other one is, too. */
bool8 Pilot_Leaves(struct Unit * target)
{
    int i;

    if (!Twin_Is(target->pCharacterData->number) || target->curHP * 3 > target->maxHP)
        return FALSE;

    for (i = FACTION_BLUE + 1; i <= FACTION_BLUE + OURS; i++)
    {
        struct Unit * other = GetUnit(i);

        if (OnTheSand(other) && other->index != target->index && Twin_Is(other->pCharacterData->number)
            && other->curHP * 3 > other->maxHP)
            return TRUE;
    }

    return FALSE;
}

/* measure.py's drink() asks the same */
static bool8 CanDrink(struct Unit * unit)
{
    int i;

    for (i = 0; i < UNIT_ITEM_COUNT; i++)
        if (ITEM_INDEX(unit->items[i]) == ITEM_VULNERARY && unit->curHP * 100 <= unit->maxHP * 55 && !Bar_Covers(unit))
            return TRUE;

    return FALSE;
}

static bool8 HasGone(struct Unit * unit)
{
    return (unit->state & US_UNSELECTABLE) != 0;
}

/* again: weigh those who have gone, for an encore. */
void Pilot_Think(int again)
{
    int id, most = -0x7FFFFFFF, soonest = -1;
    struct Unit * active = gActiveUnit;

    CpuFill16(0, &gPilot, sizeof(gPilot));
    CpuFill16(0, GAINS, OURS * sizeof(GAINS[0]));

    for (id = FACTION_RED + 1; id <= FACTION_RED + OURS; id++)
        if (OnTheSand(GetUnit(id)) && HasGone(GetUnit(id)) == again)
        {
            gActiveUnit = GetUnit(id);
            ShowReach(gActiveUnit);
            FillGains(gActiveUnit);
        }

    for (id = FACTION_RED + 1; id <= FACTION_RED + OURS; id++)
    {
        struct Unit * unit = GetUnit(id);
        struct Plan attack, hold;
        int waits, gain;

        if (!OnTheSand(unit) || HasGone(unit) != again)
            continue;

        gActiveUnit = unit;
        ShowReach(unit);
        waits = Pilot_Hold(unit, &hold) + (CanDrink(unit) ? DRINKING : 0);

        if (Bar_Covers(unit)) /* a turn without an attack costs one more, and at 2 it is the last one */
            waits -= gCrowd.roar <= 2 ? LOSING_THE_NOBLE : 100 * BAR_WORTH;

        BestAttack(unit, &attack);
        gain = attack.target != 0 ? attack.worth - ATTACKING - waits : -1;

        if (gain > 0 ? attack.soon > soonest || (attack.soon == soonest && gain > most)
                     : soonest < 0 && gPilot.what != PILOT_ATTACKS && (gPilot.what == PILOT_NOBODY || waits > most))
        {
            struct Plan * plan = gain > 0 ? &attack : &hold;

            gPilot.what = gain > 0 ? PILOT_ATTACKS : PILOT_WAITS;
            gPilot.unit = id;
            gPilot.x = plan->x;
            gPilot.y = plan->y;
            gPilot.target = gain > 0 ? attack.target : 0;
            gPilot.slot = attack.slot;
            gPilot.worth = most = gain > 0 ? gain : waits;
            soonest = gain > 0 ? attack.soon : -1;
        }
    }

    gActiveUnit = active;
}
