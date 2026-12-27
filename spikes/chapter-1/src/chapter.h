#ifndef CHAPTER_H
#define CHAPTER_H

/* Flags up to 40 are cleared when a chapter starts. */
enum { FLAG_SALVAGE = 20, FLAG_BOW, FLAG_SACKED, FLAG_STORES, FLAG_GUNDA, FLAG_FENN, FLAG_CHARGE };

/* Changes 0 and 1 belong to the two halves of the gate. */
enum { CHANGE_SALVAGE = 2, CHANGE_BOW, CHANGE_STORES, CHANGE_WALL, CHANGE_LADDER_WEST, CHANGE_LADDER_EAST };

/* AI_PLAN_THRONE and AI_PLAN_INFIRMARY are added to the end of the game's table. */
enum {
    AI_STAND = 0x03, /* attacks only what it can reach without moving */
    AI_IGNORE = 0x06,
    AI_FIGHT = 0x07, /* attacks anyone in reach except Mirel */
    AI_PLAN_WAIT = 0x03,
    AI_PLAN_GATE = 0x0E,
    AI_PLAN_THRONE = 0x13,
    AI_PLAN_INFIRMARY = 0x14,
};

/* What one battle leaves for the next. siege.c keeps it in the save file. */
enum {
    SIEGE_GATE_LEFT, SIEGE_GATE_RIGHT, /* health of each half, 0 when broken */
    SIEGE_SALVAGE,
    SIEGE_CACHE_SALVAGE, SIEGE_CACHE_BOW, SIEGE_STORES, /* opened */
    SIEGE_GUNDA_GAVE, SIEGE_FENN_GAVE,
    SIEGE_GUNDA_DEAD, SIEGE_FENN_DEAD, SIEGE_CAPTAIN_DEAD,
    SIEGE_SACKED,
    SIEGE_WALL, /* the west wall is repaired */
    SIEGE_COUNT,
};

int Siege_Get(int what);
void Siege_Set(int what, int value);

/* Each unit's own spare save bytes. The game uses them for supports, which nobody has here. */
enum { UNIT_LEFT_HEALTH = 0 };

struct Trap;
struct Trap * GetGateHalf(int half);

struct EventInfo;

s8 Check_ThroneTaken(struct EventInfo * info);
s8 Check_InfirmaryReached(struct EventInfo * info);
s8 Check_GateFallen(struct EventInfo * info);

void Ask_ThroneTaken(void);
void Ask_GateStands(void);
void Ask_CacheOpened(void);
void Ask_Sacked(void);

void Do_CaptainCharge(void);
void Do_ForgetSuspend(void);
void Do_RememberSiege(void);
void Do_RestoreCastle(void);
void Do_RestorePeople(void);
void Ask_WallRepaired(void);
void Ask_CaptainLives(void);
void Start_FromEvening(void);

#endif
