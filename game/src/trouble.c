/* What troubles do. trouble.h says how to cause them. For now only the names are here, so that others can build. */

#include "trouble.h"

s8 Trouble_Give(struct Unit * unit, int trouble, struct Unit * by) { return FALSE; }
s8 Trouble_Has(struct Unit * unit, int trouble) { return FALSE; }
int Trouble_Count(struct Unit * unit) { return 0; }
s8 Trouble_IsStuck(struct Unit * unit) { return FALSE; }
struct Unit * Trouble_By(struct Unit * unit, int trouble) { return NULL; }
void Trouble_End(struct Unit * unit, int trouble) {}
void Trouble_EndAll(struct Unit * unit) {}
void Trouble_Singe(struct Unit * unit, struct Unit * by) {}
int Trouble_OfElement(int element) { return TROUBLES; }
void Weapon_Enchant(struct Unit * unit, int element, struct Unit * by) {}
int Harm_Now(int damage) { return damage; }
void Harm_Later(struct Unit * unit, struct Unit * by, int damage, int how) {}
void Heal_Later(struct Unit * unit, int amount) {}
s8 Trouble_Settle(ProcPtr proc) { return FALSE; }
s8 Trick_Knows(struct Unit * unit, int job) { return unit->pClassData->number == job; }
