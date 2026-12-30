/* What is on the screen about troubles: marks over fighters and traps, and the words for them. */

#include "trouble.h"
#include "floor.h"
#include "bmmap.h"
#include "ctc.h"
#include "bm.h"
#include "hardware.h"
#include "helpbox.h"
#include "statscreen.h"
#include "variables.h"

/* Eight rows of eight dots each, the leftmost lowest */
static CONST_DATA u32 sPictures[][8] = {
    { 0x0000F000, 0x000FCF00, 0x00F3CF00, 0x0FC33CF0,
      0xFC323CCF, 0xFC3223CF, 0xFCC22CCF, 0x0FFFFFF0 }, /* fire */
    { 0x000FF000, 0x0F0660F0, 0xF6F66F6F, 0x0F6EE6F0,
      0x0F6EE6F0, 0xF6F66F6F, 0x0F0660F0, 0x000FF000 }, /* frost */
    { 0x0FFF0000, 0x00F7F000, 0x000F7F00, 0x0FF777F0,
      0x0F77FF00, 0x00F7F000, 0x000F7F00, 0x0000FF00 }, /* spark */
    { 0xFFFFFFFF, 0xF88FF88F, 0xF88F888F, 0xF888F88F,
      0xFF8FF8FF, 0x0F8F88F0, 0x00F88F00, 0x000FF000 }, /* crack */
    { 0xFCF00000, 0xFCCFFF00, 0xFECCEEF0, 0xFEFCFEEF,
      0xFEEFCEEF, 0x0FEECCF0, 0x00FFFCCF, 0x00000FF0 }, /* blind */
    { 0x0FF00FF0, 0xFCCFFCCF, 0xFCCCCECF, 0xFCCCCCCF,
      0x0FCCCCF0, 0x00FCCF00, 0x000FF000, 0x00000000 }, /* lure */
};

enum
{
    PICTURE_FIRE,
    PICTURE_FROST,
    PICTURE_SPARK,
    PICTURE_CRACK,
    PICTURE_BLIND,
    PICTURE_LURE,
};

#define IN_FIRST_ROW 4

/* In the order of TROUBLE_. Held has its rope, in rules_show.c */
static CONST_DATA u8 sPictureOf[TROUBLES] = {
    0, PICTURE_FIRE, PICTURE_FROST, PICTURE_SPARK, PICTURE_CRACK, PICTURE_BLIND, PICTURE_LURE,
};

static CONST_DATA u16 sNames[TROUBLES] = {
    MSG_HELD, MSG_BURNING, MSG_FROZEN, MSG_SHOCKED, MSG_CRACKED, MSG_BLINDED, MSG_LURED,
};

static CONST_DATA u16 sAbout[TROUBLES] = {
    MSG_ABOUT_HELD, MSG_ABOUT_BURNING, MSG_ABOUT_FROZEN, MSG_ABOUT_SHOCKED, MSG_ABOUT_CRACKED, MSG_ABOUT_BLINDED,
    MSG_ABOUT_LURED,
};

static CONST_DATA u16 sAboutElement[] = { 0, MSG_ABOUT_FIRE, MSG_ABOUT_FROST, MSG_ABOUT_SPARK };

extern const char * const gOurText[];
extern int sActiveMsg;

char * Old_GetUnitStatusName(struct Unit * unit);
void Old_HbPopulate_SSStatus(struct HelpBoxProc * proc);

/* ------------------------------------------------------------------------------------------------ marks */

static void PutPicture(int x, int y, int dx, int dy, int picture)
{
    int tile = picture < IN_FIRST_ROW ? TROUBLE_TILE + picture : TROUBLE_TILE + 0x20 + picture - IN_FIRST_ROW;

    x = x * 16 - gBmSt.camera.x;
    y = y * 16 - gBmSt.camera.y;

    if (x < -16 || x > DISPLAY_WIDTH || y < -16 || y > DISPLAY_HEIGHT)
        return;

    CallARM_PushToSecondaryOAM(OAM1_X(0x200 + x + dx), OAM0_Y(0x100 + y + dy), gObject_8x8, OAM2_CHR(tile) | OAM2_LAYER(2));
}

/* Down their right side, then the left. What is on their weapon is low on the left. */
s8 Trouble_PutMarks(struct Unit * unit)
{
    struct Fighter * fighter = Fighter_Of(unit);
    int trouble, count = 0;

    for (trouble = TROUBLE_HELD + 1; trouble < TROUBLES; trouble++)
    {
        if (!Trouble_Has(unit, trouble))
            continue;

        PutPicture(unit->xPos, unit->yPos, 9 - count / 2 * 8, count % 2 * 8 - 2, sPictureOf[trouble]);
        count++;
    }

    /* A Mage's own burn is no trouble, but it is a small fire all the same. Someone who burns has that mark already */
    if (fighter->singed && !fighter->burning)
    {
        PutPicture(unit->xPos, unit->yPos, 9 - count / 2 * 8, count % 2 * 8 - 2, PICTURE_FIRE);
        count++;
    }

    if (fighter->elementHits != 0)
    {
        PutPicture(unit->xPos, unit->yPos, -2, 7, PICTURE_FIRE + fighter->element - ELEMENT_FIRE);
        count++;
    }

    return count != 0;
}

/* Once a frame, behind everyone's own. any: someone had a mark. */
void Trouble_PutRest(s8 any)
{
    int i, x, y;

    for (i = 0; i < MOST_TRAPS; i++)
        if (Trap_Enchanted(i, &x, &y))
        {
            PutPicture(x, y, 4, 4, PICTURE_FIRE + Trap_ElementAt(x, y) - ELEMENT_FIRE);
            any = TRUE;
        }

    if (!any)
        return;

    /* each frame, because battles draw over it. The second row of tiles is 0x20 further on */
    RegisterDataMove(sPictures[0], OBJ_CHR_ADDR(TROUBLE_TILE), IN_FIRST_ROW * CHR_SIZE);
    RegisterDataMove(sPictures[IN_FIRST_ROW], OBJ_CHR_ADDR(TROUBLE_TILE + 0x20), sizeof(sPictures) - IN_FIRST_ROW * CHR_SIZE);
}

/* ------------------------------------------------------------------------------------------------ words */

int Element_Name(int element)
{
    return element == ELEMENT_FIRE ? MSG_FIRE : element == ELEMENT_FROST ? MSG_FROST : MSG_SPARK;
}

/* The stat screen's line, and the small window's while choosing someone. */
char * Trouble_Name(struct Unit * unit)
{
    int trouble, found = 0, count = 0;

    for (trouble = 0; trouble < TROUBLES; trouble++)
    {
        if (Trouble_Has(unit, trouble))
        {
            found = trouble;
            count++;
        }
    }

    if (count == 0)
        return Old_GetUnitStatusName(unit);

    return GetStringFromIndex(count == 1 ? sNames[found] : MSG_SEVERAL);
}

static char * AddLine(char * to, int message)
{
    const char * from = gOurText[message - MSG_FIRST];

    while (*from != 0)
        *to++ = *from++;

    *to++ = 1; /* a new line */
    return to;
}

/* A line for each thing. For text.c, which asks for MSG_ABOUT_TROUBLES. */
void Trouble_About(char * to)
{
    struct Unit * unit = gStatScreen.unit;
    struct Fighter * fighter = Fighter_Of(unit);
    int trouble;

    for (trouble = 0; trouble < TROUBLES; trouble++)
        if (Trouble_Has(unit, trouble))
            to = AddLine(to, sAbout[trouble]);

    if (fighter->elementHits != 0)
        to = AddLine(to, sAboutElement[fighter->element]);

    to[-1] = 0;
}

void Trouble_Help(struct HelpBoxProc * proc)
{
    struct Unit * unit = gStatScreen.unit;

    if (Trouble_Count(unit) != 0 || Fighter_Of(unit)->elementHits != 0)
    {
        proc->msgId = MSG_ABOUT_TROUBLES;
        sActiveMsg = 0; /* the same number says something else each time */
        return;
    }

    Old_HbPopulate_SSStatus(proc);
}
