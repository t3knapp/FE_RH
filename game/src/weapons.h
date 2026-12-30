#ifndef WEAPONS_H
#define WEAPONS_H

/* What weapons do beyond their numbers. The lists are in docs/arena/PACKS.md, the numbers in tables/weapons.toml. */

#include "fight.h"

/* What the fight remembers for weapons and relics. The first three are for this turn of ours, the rest for the bout. */
struct Arms
{
    u8 showedOff : 1; /* a Show-Offs weapon has paid */
    u8 froze : 1;     /* Audhulma has frozen someone */
    u8 allIn : 1;     /* our active fighter's next spell with Ivaldi takes all the roar. Paid when it lands */
    u8 gaveAll : 1;   /* Ivaldi has done so, this bout */
    u8 fallen : 2;    /* on either side, 3 at most */
    u8 savedIn : 2;   /* the circuit in which Latona saved someone last. For the run */
    u8 chained[2];    /* unit numbers. Gleipnir ties them together until our next turn. 0 for nobody */
};

extern struct Arms gArms;

/* The TROUBLE_ that a hit with this leaves, or -1. */
int Weapon_Trouble(int item);

/* Whether this strike is about to pay for a Show-Off. True only until weapons.c has seen the strike. */
s8 Weapon_ShowsOff(struct Strike * strike);

/* Knocks the weapon out of a rival's hand. It lies on the sand beside them, and they are disarmed: 4 less attack, and no
   shooting or casting, until they pick a weapon up. FALSE if it stays where it is: a captain's, a relic, nothing in
   hand, or loose already. Ours always hold on to theirs. */
s8 Weapon_KnockLoose(struct Unit * unit);

/* Whoever is disarmed only has a stand-in for the weapon that lies on the sand. This takes it away. */
void Weapon_LoseStandIn(struct Unit * unit);

/* What is left of a weapon that rivals used. Iron would outlast steel, so little of it is. */
int Weapon_AsLoot(int item);

/* An attack that only one weapon can make: which, or 0. Its lists show no other. */
int Weapon_Only(void);

#endif
