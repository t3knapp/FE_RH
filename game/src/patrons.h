#ifndef PATRONS_H
#define PATRONS_H

/* Patrons: someone rich who offers a deal before a bout. docs/arena/RUN.md has the table. A run has three of them, and
   one of the three turns up before most bouts. */

#include "run.h"

enum
{
    PATRON_NONE,
    PATRON_MERCHANT,
    PATRON_GENERAL,
    PATRON_WIDOW,
    PATRON_PHYSICIAN,
    PATRON_GAMBLER,
    PATRON_TRADER,
    PATRON_CENSOR,
    PATRONS,
};

enum
{
    DEAL_NONE,
    DEAL_DECLINED,
    DEAL_TAKEN,
    DEAL_KEPT,
    DEAL_BROKEN, /* also while the bout still goes on */
};

#define PATRONS_A_RUN 3
#define KNOWN_GONE 0xFF /* they were let down, and don't come back in this run */

/* What a deal leaves for later */
enum
{
    LATER_COLD_CROWD = 1, /* the next bout starts with 1 roar less */
    LATER_FOUR = 2,       /* the next roll of recruits has a fourth */
};

struct Deal
{
    u8 patron; /* PATRON_ */
    u8 state;  /* DEAL_ */
    u8 slips;  /* whether the beast has come */
    u8 later;  /* LATER_ */
    u8 known[PATRONS_A_RUN]; /* how many promises each of the run's three saw kept, or KNOWN_GONE */
    u8 fourth; /* PID_ of the fourth recruit, as in gRest.recruits */
    u16 prize; /* the item, the Gambler's coins, or the weapon that the Merchant took */
    u8 paid;   /* PAID_, once it was seen to */
    u8 spare;
};

extern struct Deal gDeal;

int Patron_Comes(void); /* PATRON_ who makes an offer before the next bout */

/* The screens of a day */
void Patron_Open(ProcPtr proc); /* the offer, and who sits out */
void Patron_Pays(ProcPtr proc); /* what became of it */
void Patron_Forget(void);       /* a new road lies ahead */

bool Deal_IsOn(int patron); /* in this bout, and nothing is broken yet */
bool Deal_ForbidsPatching(void);
bool Deal_BringsFourth(void);
void Deal_FourthCame(void);

/* For the guide's menu */
struct MenuItemDef;
struct MenuProc;
struct MenuItemProc;
u8 Deal_IsAvailable(const struct MenuItemDef * def, int number);
u8 Deal_Chosen(struct MenuProc * menu, struct MenuItemProc * item);

#endif
