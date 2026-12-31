/* Faces for those who have none. */

#include "roar.h"
#include "face.h"
#include "constants/faces.h"

struct FaceProc * Old_StartFace(int slot, int face, int x, int y, int disp);

/* Beasts have only the small card of their class, and that in place of a face is a heap of pieces. The game wants
   something to start and end all the same, so it gets a face that is never drawn. Its eyes and mouth are figures of
   their own, so it is below the screen too. */
#define BELOW 180

struct FaceProc * Face_Start(int slot, int face, int x, int y, int disp)
{
    if (GetPortraitData(face)->img == NULL)
        return Old_StartFace(slot, FID_EIRIKA, x, BELOW, disp | FACE_DISP_HIDDEN);

    return Old_StartFace(slot, face, x, y, disp);
}
