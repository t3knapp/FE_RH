#ifndef TROUBLE_H
#define TROUBLE_H

/* Troubles: what a trap, a class trick, a weapon or an item leaves on someone. docs/arena/LOW_BLOWS.md has the
   rules. Each does the same whatever caused it (B51), so whoever causes one only says which and on whom:

       Trouble_Give(strike->to, TROUBLE_BLINDED, strike->from);      while listening to strike, or any time else

   Everything that follows is trouble.c's: how long it lasts, the spark that jumps, and coming undone at the third
   different one. It is shown once whoever is acting is done, before the moment acted. */

#include "fight.h"

enum
{
    TROUBLE_HELD,    /* can't walk. Can still attack, and is always hit */
    TROUBLE_BURNING, /* loses health as their next two turns begin */
    TROUBLE_FROZEN,  /* the same as held, but another trouble, so the two count as two */
    TROUBLE_SHOCKED, /* hurts one of their own nearby, who is shocked too. That one's doesn't jump on */
    TROUBLE_CRACKED, /* every hit on them does CRACKED_DAMAGE more */
    TROUBLE_BLINDED, /* their hits do half */
    TROUBLE_LURED,   /* goes only for whoever lured them */
    TROUBLES,
};

enum
{
    ELEMENT_NONE,
    ELEMENT_FIRE,
    ELEMENT_FROST,
    ELEMENT_SPARK,
};

/* Held and frozen last for the next turn of whoever has it, the others for two of them. Where it happens in a turn
   of their own, that turn doesn't count. Given again, it starts afresh and counts once. A captain can lose only one
   turn a bout to held and frozen.

   by can be NULL. FALSE if it did nothing: they are down, someone who listens to trouble refused it, or it is a lure
   on one of ours. Someone who was just felled still sends the spark on. */
s8 Trouble_Give(struct Unit * unit, int trouble, struct Unit * by);

s8 Trouble_Has(struct Unit * unit, int trouble);
int Trouble_Count(struct Unit * unit);
s8 Trouble_IsStuck(struct Unit * unit); /* held or frozen */

/* Who burns or lures them, or NULL if that one is gone. Nobody writes down who caused the others. */
struct Unit * Trouble_By(struct Unit * unit, int trouble);

void Trouble_End(struct Unit * unit, int trouble);
void Trouble_EndAll(struct Unit * unit); /* a singe too. Their balance is their own, see struct Fighter */

/* A Mage's own small burn: SINGE_DAMAGE as their next turn begins. It is no trouble, never adds up, and does nothing
   to someone who burns already. A weapon that leaves a trouble takes its place (PACKS.md), so don't do both. */
void Trouble_Singe(struct Unit * unit, struct Unit * by);

/* For rules_show.c, which goes through everyone on the map each frame, and text.c */
s8 Trouble_PutMarks(struct Unit * unit);
void Trouble_PutRest(s8 any);
void Trouble_About(char * to);

/* The trouble that an element leaves, and its word */
int Trouble_OfElement(int element);
int Element_Name(int element); /* MSG_ */

/* An element that lands by any other way is Trouble_Give(unit, Trouble_OfElement(element), by).

   The next ENCHANTED_HITS hits that this one lands do ENCHANTED_DAMAGE more each and leave the element's trouble. A
   new one takes the place of the old. */
void Weapon_Enchant(struct Unit * unit, int element, struct Unit * by);

/* Fixed damage as it is in the circuit that is on (B93). For traps, fire, sparks and coming undone. Whoever deals any
   of those writes the first circuit's number and asks this. */
int Harm_Now(int damage);

/* Harm and healing for someone who isn't in the exchange on the screen, such as a splash. Each is shown on the map with
   its number, one after the other, once whoever is acting is done and before the moment acted. Whoever falls is told
   by Fighter_Falls and the moment fallen. What is asked for meanwhile goes behind the rest.
   Harm of 0 is shown too. how is HARM_, but never HARM_STRIKE: the crowd counts those itself. */
void Harm_Later(struct Unit * unit, struct Unit * by, int damage, int how);
int Harm_Waiting(struct Unit * unit); /* how much of it is still to be shown */
void Heal_Later(struct Unit * unit, int amount);

/* Shows all that is still to be shown, one after the other, and keeps proc waiting. Whoever falls is told as in
   floor.h. Only needed for what happens outside of anyone's action. FALSE if there was nothing. */
s8 Trouble_Settle(ProcPtr proc);

/* Whether someone has the trick of a class: JOB_TRAPPER, JOB_ENCHANTER or JOB_HEXER. The one place that says so.
   3a makes it ask Power_Has. */
s8 Trick_Knows(struct Unit * unit, int job);

/* moment trouble: someone is about to be given one. Set refused and it doesn't happen. */
struct Affliction
{
    struct Unit * unit;
    struct Unit * by;
    u8 trouble; /* TROUBLE_ */
    u8 refused;
};

/* moment undone: the third different trouble. Their troubles are over already, and the damage comes next. */
struct Undone
{
    struct Unit * unit;
    struct Unit * by; /* who caused the third */
};

/* moment trick: an Enchanter or a Hexer did theirs, and its effect is there already. For powers that do more with
   it, such as the Sage's: give the neighbors the same with Trouble_Give or Weapon_Enchant. */
struct Trick
{
    struct Unit * from;
    struct Unit * to; /* NULL if it went on a trap */
    u8 element;       /* an enchantment, or ELEMENT_NONE */
    u8 trouble;       /* a curse, if element is ELEMENT_NONE */
};

/* moment trick_cost: the same trick, right after it was chosen. Set free, and whoever did it can still attack. */
struct TrickCost
{
    struct Unit * from;
    u8 free;
};

/* Whether they have just done a free one, and will go on once everything is told */
s8 Trick_IsFree(struct Unit * unit);

/* The same, only once: charm_moves.c asks as the action ends. */
s8 Trick_WasFree(struct Unit * unit);

/* moment steps: how far someone can walk. Change movement. Whoever can't walk at all is seen to afterwards. */
struct Steps
{
    struct Unit * unit;
    int movement;
};

#endif
