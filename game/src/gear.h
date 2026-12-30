#ifndef GEAR_H
#define GEAR_H

/* Who may carry what, what it costs, and which weapons rewards and the shop can roll. */

#include "roar.h"

enum
{
    GEAR_WEAPON, /* staves too */
    GEAR_ITEM,
    GEAR_CHARM,
    GEAR_KINDS,
};

enum
{
    TIER_NONE, /* training weapons, which are never sold */
    TIER_COMMON,
    TIER_UNCOMMON,
    TIER_RARE,
    TIER_LEGENDARY,
    TIER_RELIC, /* never sold and never rolled for: only packs.c gives them */
};

extern CONST_DATA u8 gItemLooks[][2]; /* a kind of ours, and whose look in battle it borrows. 0 at the end */

/* Everything that packs and the shop can roll, with 0 for item at the end */
struct Ware
{
    u8 item;
    u8 tier;
    u8 pack; /* PACK_ */
};

extern CONST_DATA struct Ware gWares[];

int Gear_KindOf(int item);
int Gear_RoomOf(struct Unit * unit, int kind); /* how many of a kind this one can carry */
int Gear_Held(struct Unit * unit, int kind);
bool Gear_HasHandsFor(struct Unit * unit, int item); /* on the sand. The rack takes what is too much of the rest */
void Gear_Tidy(void);
int Gear_TakeSurplus(void); /* out of the hands of someone with more than they may carry. 0 if nobody has */
void Gear_Keep(int item);   /* from someone who is gone. Once the bout is won */
bool Gear_CanUse(struct Unit * unit, int item);
bool Gear_TeamCanUse(int item);

int Gear_TierOf(int item);
int Gear_Price(int item);
bool Gear_IsForSale(int item); /* a weapon that has a price: no relic, no training weapon and no claws */
int Gear_MendPrice(int item); /* 0 if nothing is worn */
u16 * Gear_Worn(int row);
struct Unit * Gear_WornBy(int row); /* who carries it, or NULL for the rack */
int Gear_WornCount(void);

/* A tier for a reward from this fight, 1 to 8, by the table in docs/arena/REWARDS.md. */
int Gear_RollTier(int fight);

/* A weapon somebody can use (or that unit can fight with, if not NULL): of that tier, or else the nearest below.
   Not one of the count in taken, unless there is nothing else. Above the tier only if they can use nothing lower. */
int Gear_RollWeapon(int tier, struct Unit * unit, const u16 * taken, int count);

/* For anyone, and never one of those that are taken: rather one above its tier. 0 if this team can use no other. */
int Gear_RollOther(int tier, const u16 * taken, int count);

/* The same for the bigger shop, but nothing above its tier while they can use something: none of the basics, which
   are there anyway. */
int Gear_RollStock(int tier, const u16 * taken, int count);

/* Asks who takes something. It is paid for as it changes hands. B goes back without buying. */
void Gear_Buy(int item, int price, ProcPtr parent);
bool Gear_WasBought(void); /* the last time that was asked */

/* Hands out what gRest.pending holds, one after another, and then what somebody carries too much. Any of it can be left
   behind. Starts nothing if there is nothing. */
void Gear_GivePending(ProcPtr parent);

/* Everything the team has, to move it around. Never open it with nothing to move. */
void Gear_Sort(ProcPtr parent);
bool Gear_HasAny(void);

/* What a weapon or an item does, in up to two lines. */
void Gear_Describe(int item);
void Gear_SayRule(int item); /* only what is written about it, both lines */
void Gear_SayUses(int item);
void Gear_SayInItsColor(int item); /* its name, by its tier */
void Gear_SayUsers(int item);      /* for the box at the side */

/* Whoever has no weapon they can use, and cannot buy one, gets a training weapon. */
void Gear_ArmTheBareHanded(void);

/* Someone who can use none of what they hold, or NULL */
struct Unit * Gear_BareHanded(void);

#endif
