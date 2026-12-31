#ifndef PAGE_H
#define PAGE_H

/* A full screen with a list to pick from: a title, up to five rows at once that scroll, two lines about the
   row the hand is on, and a box at the side. A tall one has a third line, and room for one row less. Everything between two fights is made of these.

   A page is a table of functions. They say what is on it with the Say functions, and what a pick does. */

#include "gambler.h"
#include "roar.h"

struct Page
{
    u16 title; /* MSG_ */
    void (*sayTitle)(void); /* instead, if it isn't always the same. May be NULL */
    u8 side;   /* TRUE if the box at the side is wanted. The list is narrower then */
    u8 tall;   /* TRUE for three lines about the row. Four rows and four lines at the side are left then */
    int (*count)(void);
    void (*row)(int row);   /* says one row */
    void (*about)(int row); /* says two lines about it, with SayLine(1) between them */
    void (*beside)(int row); /* says up to five lines of the box at the side */
    int (*face)(void);      /* the FACE_ that is small in the corner of the list, or 0. May be NULL */
    int (*large)(int row);  /* the FACE_ that is at the right of the list, only on a page without a side. May be NULL */
    int (*pick)(ProcPtr proc, int row); /* A. May open another page on proc, and this one waits for it */
    int (*back)(ProcPtr proc); /* B. NULL if there is no way back */
    bool (*isOver)(void);      /* asked after each pick: TRUE closes it. May be NULL */
    u8 slow;   /* TRUE to be read first: for a while it takes no button */
    u8 lessons; /* AT_ of what the old gambler has to say here, gambler.h */
    const struct Page * turn; /* its other side: Left and Right go there, and it has a longer title. May be NULL */
    bool (*first)(ProcPtr proc); /* called again until it says FALSE, before any button. May be NULL */
};

/* What pick and back answer */
enum
{
    PAGE_STAYS,
    PAGE_CLOSES,
    PAGE_REFUSES, /* it stays, with the sound for no */
};

/* Shows a page, and keeps parent waiting until it closes. The first page of several fades in, and the last
   fades out and leaves a black screen. */
void Page_Open(const struct Page * page, ProcPtr parent);

/* The hand of the page opened next starts on this row. */
void Page_StartAt(int row);

/* Call it in pick: the hand of this page goes to this row. */
void Page_GoTo(int row);

int Page_CloseAlways(ProcPtr proc);

/* Call it in pick, and answer PAGE_STAYS: "Is that what you want?" on a small page over this one, with about(row) under it.
   yes(row) is called if so. The page below closes with its own isOver. */
void Page_AskAgain(ProcPtr proc, void (*about)(int row), void (*yes)(int row), int row);

/* In first and pick: the old gambler says this over the lower box, and proc, the page, waits */
void Page_LetSpeak(ProcPtr proc, int message);

/* From a menu over the map: the arena goes dark, open opens a page on proc, and once it is closed the map is back.
   Answer the menu with what this answers. */
u8 Page_FromMap(void (*open)(ProcPtr proc));

void SayLine(int line);
/* TEXT_COLOR_SYSTEM_, or red for relics. A line with red can't have green in it too: they share their place. */
#define COLOR_RELIC 0x80
void SayColor(int color);
void SayAt(int x);        /* go on this many dots from the left */
void Say(int message);    /* its first line */
void SaySecond(int message); /* its second line, if it has one */
void SayNumber(int number);
void SayItem(int item);  /* its picture, if at the start of a row, and its name */
void SayPrice(int coins); /* at the end of a row */
void SayName(struct Unit * unit);
void SayFace(struct Unit * unit); /* at the top of the box at the side. Takes the room of its first two lines */
void SayFaceOf(int face); /* the same by its FACE_ */

#endif
