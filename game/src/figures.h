#ifndef FIGURES_H
#define FIGURES_H

/* Who looks like what, on the map and in battle. tables/looks.toml says which class has which figures, tools/figures.py
   and tools/animations.py put them into the game. Only pictures: a class and its number stay as they are (B132). */

#include "run.h"
#include "mu.h"

struct Look
{
    u8 job;
    u8 her;        /* the original's class with the woman's figure, or 0 */
    u8 figures[2][2]; /* a man's and a woman's: anyone's, and one of ours with a second class (B131). Counted from 1.
                         0: the original's */
};

/* Written by the build. Each list ends with an empty one */
extern CONST_DATA struct Look gLooks[];
extern CONST_DATA u8 gFigureIcons[];         /* the numbers of the standing pictures, from figure 1 on */
extern CONST_DATA struct MuInfo gFigureWalks[]; /* the same for the walking ones */
extern CONST_DATA u8 gWomen[];

/* The ways to fight that a look can have a battle animation for, as in tools/animations.py */
enum { POSE_SWORD, POSE_LANCE, POSE_AXE, POSE_THROWN_AXE, POSE_BOW, POSE_MAGIC, POSE_STAFF, POSE_UNARMED, POSES };

extern CONST_DATA u16 gPoses[][2][2][POSES]; /* beside gLooks, in the same order as its figures. 0: the original's */

/* With a class, for GetClassSMSId: the figure of a woman */
#define A_WOMAN 0x80

bool Look_IsWoman(int person); /* a PID_. Not the noble's, see Noble_IsWoman */

#endif
