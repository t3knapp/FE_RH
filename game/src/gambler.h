#ifndef GAMBLER_H
#define GAMBLER_H

/* The old gambler, who teaches the game one thing at a time. docs/arena/TUTORIAL.md has every line of his, and when he
   says it. gambler.c has the lessons and their moments, gambler_talk.c his face and his box. */

#include "roar.h"
#include "fontgrp.h"

/* gRecord.gambler. The save keeps the number, so they never change */
enum
{
    GAMBLER_NOT_ASKED,   /* he says nothing until the player was asked, as the next run begins */
    GAMBLER_TEACHES,
    GAMBLER_QUIET,
    GAMBLER_STARTS_OVER, /* he teaches, and nothing was given yet */
};

/* Where a lesson can come up. The page or the map that is on asks for its own */
enum
{
    AT_NOTHING,
    AT_SAND,     /* our turn, with nobody picked */
    AT_CHOOSING, /* someone has gone somewhere, and their menu is next */
    AT_KNEELING,
    AT_WEAPON,
    AT_WARLORD,
    AT_LEVELS,
    AT_CHANT,
    AT_REWARD,
    AT_REST,
    AT_SHOP,
    AT_ROAD,
    AT_CLASS,
    AT_SECOND_CLASS,
    AT_LEGEND,
    AT_RECRUIT,
    AT_PATRON,
    AT_NEWS,
    AT_QUARTERS,
};

#define LESSONS_A_PAGE 2

/* Says the first lesson that is due here, if there is one, and proc waits. TRUE if he does. lines as in Gambler_Says */
bool Gambler_Speaks(int place, struct Text * lines, ProcPtr proc);

/* A talk is over, whichever way: a lesson with these words is never said again */
void Gambler_HasSpoken(int message);

/* For Options */
int Gambler_Mode(void);
void Gambler_SetMode(int mode);

bool Gambler_HasTaught(void); /* any lesson, since the last reset */

/* His hello, before the first choice of a run. page.h */
bool Gambler_IsNew(void); /* the player was never asked */
void Hello_Open(ProcPtr proc);

/* ---------------------------------------------------------------- gambler_talk.c */

/* What of him is on the screen, for tests to read too */
struct GamblerSeen
{
    u16 message; /* MSG_ */
    u8 box;      /* the first is 1. 0: he is silent */
    u8 typing;
    u8 typed;
    u8 ready;    /* waits for a button */
};

extern struct GamblerSeen gGamblerSeen;

/* He says this, box by box, and parent waits. lines: two texts of 27 tiles to write in, or NULL over the map. isSmall: a
   small face on the corner of his box, on the side with fewer fighters */
void Gambler_Says(int message, struct Text * lines, bool isSmall, ProcPtr parent);

/* His large face alone, as long as parent is there */
ProcPtr Gambler_ShowFace(ProcPtr parent);

#endif
