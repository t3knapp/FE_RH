/* Harm beside a blow. extra.h says what each is for. */

#include "extra.h"
#include "trouble.h"
#include "bmmap.h"
#include "bmitem.h"
#include "rng.h"
#include "bmphase.h"

static bool CanBeHurt(struct Unit * unit, struct Unit * by)
{
    return UNIT_IS_VALID(unit) && unit->curHP != 0 && !(unit->state & (US_HIDDEN | US_DEAD | US_NOT_DEPLOYED))
        && !AreUnitsAllied(unit->index, by->index);
}

void Extra_Splash(struct Unit * by, int x, int y, int damage)
{
    static CONST_DATA s8 beside[4][2] = { { 0, -1 }, { 1, 0 }, { 0, 1 }, { -1, 0 } };
    struct Unit * weakest = NULL;
    int i;

    if (damage <= 0)
        return;

    for (i = 0; i < 4; i++)
    {
        struct Unit * unit;
        int atX = x + beside[i][0];
        int atY = y + beside[i][1];

        if (atX < 0 || atY < 0 || atX >= gBmMapSize.x || atY >= gBmMapSize.y)
            continue;

        unit = GetUnit(gBmMapUnit[atY][atX]);

        if (unit != NULL && CanBeHurt(unit, by) && (weakest == NULL || unit->curHP < weakest->curHP))
            weakest = unit;
    }

    if (weakest != NULL)
        Harm_Later(weakest, by, damage, HARM_SPLASH);
}

/* What the forecast would say, without losing the exchange that is only just over: the game still has to show who
   broke a weapon. */
struct Forecast
{
    int hit, damage;
};

static void Foresee(struct Forecast * forecast, struct Unit * by, struct Unit * unit, int x, int y)
{
    struct BattleUnit actor = gBattleActor;
    struct BattleUnit target = gBattleTarget;
    struct BattleStats stats = gBattleStats;

    BattleGenerateSimulation(by, unit, x, y, -1);
    forecast->hit = gBattleActor.battleEffectiveHitRate;
    forecast->damage = gBattleActor.battleAttack - gBattleTarget.battleDefense;

    gBattleActor = actor;
    gBattleTarget = target;
    gBattleStats = stats;
}

static void PlainHit(struct Unit * by, struct Unit * unit, int fromX, int fromY, int parts, int most)
{
    struct Forecast forecast;

    if (!CanBeHurt(unit, by) || GetUnitEquippedWeapon(by) == 0)
        return;

    Foresee(&forecast, by, unit, fromX, fromY);

    forecast.damage /= parts;

    if (forecast.damage > most)
        forecast.damage = most;

    if (forecast.damage > 0)
        Harm_Later(unit, by, forecast.damage, HARM_SPLASH);
}

void Extra_PlainHit(struct Unit * by, struct Unit * unit, int fromX, int fromY)
{
    PlainHit(by, unit, fromX, fromY, 1, unit->maxHP);
}

void Extra_HalfHit(struct Unit * by, struct Unit * unit, int fromX, int fromY, bool lives)
{
    PlainHit(by, unit, fromX, fromY, 2, lives ? unit->curHP - 1 - Harm_Waiting(unit) : unit->maxHP);
}

void Extra_Strike(struct Unit * by, struct Unit * unit)
{
    struct Forecast forecast;

    if (!CanBeHurt(unit, by) || GetUnitEquippedWeapon(by) == 0)
        return;

    Foresee(&forecast, by, unit, by->xPos, by->yPos);

    if (!Roll2RN(forecast.hit) || forecast.damage <= 0)
        return;

    Harm_Later(unit, by, forecast.damage, HARM_SPLASH);
}
