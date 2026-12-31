#ifndef SCENE_H
#define SCENE_H

/* A picture as large as the screen, behind everything, for the title and the opening menu. pictures/ has them, and
   tools/pictures.py makes a struct Scene of each. It lies on background 3. The other three, their tiles below 0x400
   and colors 0 to 3 are free for whoever shows it. */

#include "pictures.h"

/* On a black screen: puts everything else away and shows it. It moves by itself, one frame each so many frames of the
   screen, until Scene_Close */
void Scene_Open(const struct Scene * scene, int pace, ProcPtr parent);

/* On a black screen: the backgrounds, the hand and its colors are as every other screen expects them */
void Scene_Close(void);

/* A picture of 4 bits a dot, this many tiles wide, among the tiles for figures */
void Scene_PutFigure(const u32 * picture, int tile, int wide, int high);

#endif
