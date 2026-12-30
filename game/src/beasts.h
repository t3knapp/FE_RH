#ifndef BEASTS_H
#define BEASTS_H

/* Beasts eat gear and become it. docs/arena/HOUSES.md has the rules, tables/beasts.toml the numbers.

   beasts.c has what they are and what they ate, beast_blows.c what tricks and forms do in a fight, beast_meals.c eating
   and feeding there, and beast_words.c what the pages say.

   A beast's claws are a weapon like any other. How good they are, the TIER_ of the best thing they ate, stands where
   other weapons keep their uses. Everything else that it ate stands in its struct Mate, where people keep their practice:

       practice[0]   the last thing it ate, and the one before
       practice[1]   the one before that, and its first form
       practice[2]   its second form, which of the two is a legend's, and whether it ate the Dragonstone
       spare         the form of its last meal, for one bout, and the trouble it ate */

#include "run.h"
#include "fight.h"

enum
{
    BEAST_NONE,
    BEAST_HOUND,
    BEAST_SPIDER,
    BEAST_DEAD_ONE,
    BEAST_BONES,
    BEAST_EYE,
    BEAST_WINGED,
    BEAST_HORNED,
    BEAST_KINDS,
};

/* What each kind of food becomes. The food and the form share a number. */
enum
{
    FORM_NONE,
    FORM_BRUTE,
    FORM_SHELLCRACKER,
    FORM_PINNER,
    FORM_FRENZIED,
    FORM_SPITTER,
    FORM_TURNCOAT,
    FORM_NASTY,
    FORM_RUNED,
    FORM_LEECH,
    FORM_END,
};

#define BELLY 3 /* it remembers so many different foods */

/* ---------------------------------------------------------------- what it is */

int Beast_KindOf(struct Unit * unit); /* BEAST_, on either side. By their class */
bool Is_Beast(struct Unit * unit);
bool Is_OurBeast(struct Unit * unit); /* one of our people, as Is_OurPerson has it */
int Beast_Job(int kind, bool isBig);
bool Beast_IsOpen(int kind); /* whether recruits can be of this kind */

/* Its trick, as Power_Say knows it: the class of the small one. 0 for people */
int Beast_Trick(struct Unit * unit);

/* TRUE if a form or a trick of theirs is a class's power, for Power_Own. The same for Power_IsLegend */
bool Beast_HasPower(struct Unit * unit, int job);
bool Beast_IsLegendPower(struct Unit * unit, int job);

/* ---------------------------------------------------------------- claws */

bool Is_Claw(int item);
int Claws_Of(int job);                         /* the item of a class, without its tier. 0 for people */
int Beast_Claws(struct Unit * unit);           /* the item. 0 for people */
void Beast_Arm(struct Unit * unit, int tier); /* gives it claws of a TIER_, and nothing else */

/* ---------------------------------------------------------------- food and forms */

int Food_Of(int item);         /* FORM_, or FORM_NONE if nobody eats it. The Dragonstone is no food of any kind */
bool Beast_CanEat(int item);   /* the Dragonstone too */
int Food_Tier(int item);       /* TIER_ that the claws get from it */
int Claws_Might(int item);    /* what claws add to an attack. Any other weapon's too */

/* Both take a struct Mate, for recruits have one before they are on a team. */
int Beast_Ate(const struct Mate * mate, int which); /* FORM_, the last thing first */
int Beast_Form(const struct Mate * mate, int which); /* 0 or 1 */
void Beast_SetForm(struct Mate * mate, int which, int form);
int Beast_Legend(const struct Mate * mate); /* FORM_ that is a legend's */
void Beast_SetLegend(struct Mate * mate, int form);

bool Beast_HasForm(struct Unit * unit, int form); /* one of ours, borrowed forms too */
bool Beast_IsLegendForm(struct Unit * unit, int form);

/* moment ate: one of our beasts has eaten something that it can become. Not the Dragonstone */
struct Meal
{
    struct Unit * unit;
    u8 food; /* FORM_ */
};

/* It eats this: its claws and its belly change at once. Beast_Eats heals a third of its health too. */
void Beast_Digests(struct Unit * unit, struct Mate * mate, int item);
void Beast_Eats(struct Unit * unit, int item);

/* Fills the belly of one that joins later, by the dice of Rest_Dice, which must have been started */
void Beast_Fatten(struct Mate * mate);

/* The forms it can grow into, as many as BELLY. picked: FORM_ it has already */
int Beast_Offers(const struct Mate * mate, u8 * offers);

/* ---------------------------------------------------------------- in a fight */

int Beast_Further(struct Unit * unit, int item); /* tiles more reach that a form gives */
bool Beast_Floats(struct Unit * unit);
bool Beast_GetsUp(struct Unit * unit); /* fell, and doesn't stay down. Its health is back then */
bool Beast_IsNotHitBack(struct BattleUnit * from, struct BattleUnit * to);
void Beast_Leaves(struct Unit * unit, struct Strike * strike);

/* ---------------------------------------------------------------- on pages */

void Form_Name(int form);                     /* says it */
int Form_Message(int form);                   /* its name, MSG_ */
void Form_SayShort(int form);                 /* its name and what it does, on one line */
void Form_Say(int form, bool asLegend);       /* what it does, in two lines */
void Beast_SayBelly(const struct Mate * mate); /* everything in it, on one line. What became a form is green */

#endif
