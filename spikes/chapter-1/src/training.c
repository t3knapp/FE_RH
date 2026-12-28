/* What units learn, and what it does in a fight. docs/TRAINING.md has the full tables. */

#include "global.h"
#include "bmbattle.h"
#include "bmitem.h"
#include "bmunit.h"

#include "generated.h"
#include "chapter.h"

#include "people.inc"

static const struct Person * GetPerson(struct Unit * unit)
{
    int i;

    for (i = 0; i < ARRAY_COUNT(sPeople); i++)
        if (sPeople[i].pid == UNIT_CHAR_ID(unit))
            return &sPeople[i];

    return NULL;
}

int Training_Points(struct Unit * unit, int subject)
{
    return unit->supports[UNIT_TRAINING + subject];
}

int Training_Rank(int points)
{
    return points >= POINTS_FOR_C ? RANK_C : points >= POINTS_FOR_D ? RANK_D : RANK_E;
}

int Training_Gain(struct Unit * unit, int subject, bool tutored)
{
    const struct Person * person = GetPerson(unit);
    int gain = 2;

    if (person != NULL && (person->strong >> subject & 1))
        gain = 3;

    if (person != NULL && (person->weak >> subject & 1))
        gain = 1;

    return tutored ? gain * 2 : gain;
}

void Training_Learn(struct Unit * unit, int subject, int points)
{
    int before = Training_Rank(Training_Points(unit, subject));
    int after = Training_Rank(Training_Points(unit, subject) + points);

    unit->supports[UNIT_TRAINING + subject] += points;

    if (after == before)
        return;

    if (subject == SUBJECT_AXE && before == RANK_E)
    {
        unit->maxHP += AXE_D_HEALTH;
        unit->curHP += AXE_D_HEALTH;
        unit->supports[UNIT_LEFT_HEALTH] += AXE_D_HEALTH;
    }

    /* The first three subjects are numbered like the game's weapon types.
       Weapon ranks follow training, so better weapons need it. */
    if (subject <= SUBJECT_AXE && unit->pClassData->baseRanks[subject] != 0)
    {
        int needed = after == RANK_C ? WPN_EXP_C : WPN_EXP_D;

        if (unit->ranks[subject] < needed)
            unit->ranks[subject] = needed;
    }
}

/* What somebody already knew before the siege. */
void Training_Begin(struct Unit * unit)
{
    const struct Person * person = GetPerson(unit);
    int i;

    if (person != NULL)
        for (i = 0; i < SUBJECT_COUNT; i++)
            Training_Learn(unit, i, person->start[i]);
}

void Do_BeginTraining(void)
{
    int i;

    for (i = 1; i < 0x40; i++)
    {
        struct Unit * unit = GetUnit(i);

        if (UNIT_IS_VALID(unit))
            Training_Begin(unit);
    }
}

bool Knows(struct Unit * unit, int subject, int rank)
{
    return UNIT_FACTION(unit) == FACTION_BLUE && Training_Rank(Training_Points(unit, subject)) >= rank;
}

/* Takes the place of the game's support bonuses, which nobody has here. Runs last but one, after
   attack, defense, hit and avoid are known, and before the two sides are compared. */
void Hook_BattleSkills(struct BattleUnit * self, struct BattleUnit * foe)
{
    struct Unit * unit = &self->unit;
    bool attacked = self == &gBattleTarget;

    if (UNIT_FACTION(unit) != FACTION_BLUE)
        return;

    if (Knows(unit, SUBJECT_ARMOR, RANK_D) && unit->curHP == unit->maxHP)
        self->battleDefense += ARMOR_D_DEFENSE;

    if (self->weaponBefore == 0)
        return;

    if (ITEM_INDEX(self->weaponBefore) == unit->supports[UNIT_FITTED])
        self->battleAttack += FIT_DAMAGE;

    if (self->weaponType == ITYPE_SWORD && attacked)
    {
        if (Knows(unit, SUBJECT_SWORD, RANK_D))
            self->battleAvoidRate += SWORD_D_AVOID;

        if (Knows(unit, SUBJECT_SWORD, RANK_C))
        {
            self->battleSpeed += SWORD_C_SPEED;
            self->battleAvoidRate += SWORD_C_SPEED * 2;
        }
    }

    if (self->weaponType == ITYPE_LANCE && attacked)
    {
        if (Knows(unit, SUBJECT_LANCE, RANK_D))
            self->battleAttack += LANCE_D_ATTACK;

        if (Knows(unit, SUBJECT_LANCE, RANK_C))
            self->battleDefense += LANCE_C_DEFENSE;
    }

    if (self->weaponType == ITYPE_AXE && foe != NULL && foe->weaponBefore != 0
        && foe->weaponType == ITYPE_LANCE && Knows(unit, SUBJECT_AXE, RANK_C))
    {
        self->battleHitRate += AXE_C_HIT;
        self->battleAvoidRate += AXE_C_HIT;
    }
}
