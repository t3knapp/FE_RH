/* The Warlord: the noble is stronger for each empty place on the team, from the first step to the end of the bout. */

#include "houses.h"
#include "fight.h"
#include "page.h"

#define MOST_HEALTH 63 /* that the game can store for ours */
#define MOST_STAT 31

struct Alone
{
    u8 health, power, speed, defense;
};

/* From HOUSES.md. By the size of the team, and whether the noble is a champion */
static CONST_DATA struct Alone sBonus[2][FIGHT_MOST] = {
    { { 7, 5, 2, 2 }, { 6, 4, 2, 2 }, { 3, 2, 1, 1 }, { 0, 0, 0, 0 } },
    { { 15, 10, 5, 5 }, { 12, 8, 4, 4 }, { 6, 4, 2, 2 }, { 0, 0, 0, 0 } },
};

/* What this bout really added, for some of it can be more than the game can count */
RUN_DATA static struct Alone sAdded = { 0 };
RUN_DATA static u8 sCameWith = 0; /* health, before that */

static const struct Alone * BonusWith(int size)
{
    return &sBonus[Team_Mate(Team_Get(0))->second != 0][(size > FIGHT_MOST ? FIGHT_MOST : size) - 1];
}

static int Upto(int most, int now, int more)
{
    return now + more <= most ? more : most > now ? most - now : 0;
}

void Warlord_Begins(void)
{
    struct Unit * noble = Team_Get(0);
    const struct Alone * bonus;

    CpuFill16(0, &sAdded, sizeof(sAdded));

    if (gRun.house != HOUSE_WARLORD || noble == NULL)
        return;

    bonus = BonusWith(gRun.size);
    sCameWith = noble->curHP;
    sAdded.health = Upto(MOST_HEALTH, noble->maxHP, bonus->health);
    sAdded.power = Upto(MOST_STAT, noble->pow, bonus->power);
    sAdded.speed = Upto(MOST_STAT, noble->spd, bonus->speed);
    sAdded.defense = Upto(MOST_STAT, noble->def, bonus->defense);

    noble->maxHP += sAdded.health;
    noble->curHP += sAdded.health;
    noble->pow += sAdded.power;
    noble->spd += sAdded.speed;
    noble->def += sAdded.defense;
}

/* What was lost in the bout comes out of the extra health first, and what is left of that goes. Nobody is worse off for
   having had it, so whoever was healed keeps all but the extra. */
void Warlord_Ends(void)
{
    struct Unit * noble = Team_Get(0);
    int without;

    if (noble == NULL)
        return;

    without = noble->curHP - sAdded.health;

    noble->maxHP -= sAdded.health;
    noble->pow -= sAdded.power;
    noble->spd -= sAdded.speed;
    noble->def -= sAdded.defense;

    if (sAdded.health != 0 && noble->curHP > sCameWith)
        noble->curHP = without > sCameWith ? without : sCameWith;

    CpuFill16(0, &sAdded, sizeof(sAdded));
}

void Warlord_Say(int size)
{
    const struct Alone * bonus = BonusWith(size);

    if (gRun.house != HOUSE_WARLORD)
        return;

    if (bonus->health == 0)
    {
        Say(MSG_WARLORD_NOTHING);
        return;
    }

    Say(MSG_WARLORD_PLUS);
    SayNumber(bonus->health);
    Say(MSG_WARLORD_HEALTH);
    SayNumber(bonus->power);
    Say(MSG_WARLORD_ATTACK);
    SayNumber(bonus->speed); /* defense is always the same */
    Say(MSG_WARLORD_SPEED);
}
