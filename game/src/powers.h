#ifndef POWERS_H
#define POWERS_H

/* Between the files that make the class powers work: power_blows.c has the numbers of a blow, power_strikes.c what
   follows one, power_moves.c how far they move and shoot, and power_commands.c what they pick from a menu.
   Everyone else only needs classes.h. */

#include "classes.h"
#include "fight.h"

/* What the fight remembers of one of ours */
struct Feats
{
    /* since our turn began. The rivals' turn after it still counts to it */
    u8 again : 1;   /* an Assassin went again. For a small one it stays */
    u8 stormed : 1; /* a Mage Knight's element landed */
    u8 held : 1;    /* a legendary Ranger held someone */
    /* since the fight began */
    u8 robbed : 1; /* a Rogue knocked something loose */
    u8 raised : 1; /* a Necromancer raised someone */
    u8 mercy : 1;  /* a legendary Bishop got someone up */
    u8 element : 2; /* ELEMENT_ that a Mage Knight chose */
    u8 extra : 6;   /* health a legendary Druid has beyond full */
    u8 second : 2;  /* ELEMENT_, a legend's other one */
} __attribute__((packed));

struct Powers
{
    struct Feats feats[TEAM_MOST];
    u8 struck[MOST_FIGHTERS]; /* rivals. A bit for each of ours who attacked them this turn, and WAS_HIT */
    u8 risen[2];              /* bits, by the number of our units: rivals who were raised */
    u8 rodeFrom;              /* the rival whom a legendary Paladin attacked before they rode on, or 0 */
};

#define WAS_HIT 0x80
#define BIT_OF(unit) ((unit)->index <= TEAM_MOST ? 1 << ((unit)->index - 1) : 1 << TEAM_MOST) /* the risen share one */
#define STRUCK(rival) (gPowers.struck[((rival)->index & 0x3F) <= MOST_FIGHTERS ? ((rival)->index & 0x3F) - 1 : MOST_FIGHTERS - 1])
#define FEATS(unit) (&gPowers.feats[(unit)->index - 1]) /* only for Is_OurPerson */

extern struct Powers gPowers;

/* What the powers are worth. old_champion.c has them for a rival too */
#define BLADE_CRIT 10
#define CRUSHER_DAMAGE 3
#define SHIELD_TAKES 2
#define SPEAR_DAMAGE 3
#define ARCHER_CRIT 10
#define SWORDMASTER_CRIT 15
#define SWORDMASTER_TIMES 3
#define HERO_ROAR 5 /* a legend hits harder for each point above */
#define BERSERKER_HEALTH 4
#define BERSERKER_ROAR 8
#define WARRIOR_DAMAGE 3
#define GENERAL_TAKES 3
#define BAR_COVERS 2 /* times as much for the Crowdpleaser, where a hit costs the same unless it gets really small */
#define GENERAL_OWN 2
#define ARROWS_HURT 5
#define SNIPER_CRIT 10
#define RANGER_DAMAGE 4
#define VALKYRIE_DAMAGE 3

/* Someone who can still fight, on the sand */
bool Is_OnSand(struct Unit * unit);

/* TRUE if an Assassin's action was not their last. The game has to be done with it. */
bool Power_GoesAgain(void);

#define CHARGE_TILES 2 /* behind the one a legendary Great Knight hits */

/* A legendary Great Knight's charge at one Twin with the other behind: that one keeps their last health */
bool Charge_SparesTwin(struct Unit * from, struct Unit * to, struct Unit * behind);

/* This one only strikes as if from another tile, for the weapon's reach, and stands where they stand. NULL ends it. */
void Powers_Stays(struct Unit * unit);

/* Shown once whoever is acting is done. Tells healed, if it is for someone else. */
void Power_Heals(struct Unit * by, struct Unit * unit, int amount);

#endif
