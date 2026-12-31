/* The forecast before an attack: the "x2" where there is room for it, and names that fit. */

#include "roar.h"
#include "bksel.h"
#include "ctc.h"
#include "fontgrp.h"
#include "hardware.h"

#define TIMES_LOWER 6

/* The "x2" for someone who strikes twice. The original swings it from side to side, and over the damage. Beside the
   left box there is room for it. The right one ends with the screen, so there it stands between damage and chance. */
void Forecast_PutTimes(struct BattleForecastProc * proc)
{
    int x = proc->x * 8, y = proc->y * 8 + 40;

    if (proc->hitCountA > 1)
        PutSprite(4, x + (x == 0 ? 71 : 67), y + (x == 0 ? 0 : TIMES_LOWER), gObject_16x16, proc->hitCountA + 0x22E6);
    if (proc->hitCountB > 1)
        PutSprite(4, x + 23, y, gObject_16x16, proc->hitCountB + 0x22E6);
}

#define NAME_WIDTH 48

/* "The Favorite" is too wide for the box, and "Favorite" says as much */
const char * Forecast_NameOf(struct Unit * unit)
{
    const char * name = GetStringFromIndex(unit->pCharacterData->nameTextId);

    if (GetStringTextLen(name) > NAME_WIDTH && name[0] == 'T' && name[1] == 'h' && name[2] == 'e' && name[3] == ' ')
        return name + 4;

    return name;
}

void Forecast_PutName(u16 * to, struct Text * text, struct Unit * unit)
{
    const char * name = Forecast_NameOf(unit);

    ClearText(text);
    PutDrawText(text, to, TEXT_COLOR_SYSTEM_WHITE, GetStringTextCenteredPos(NAME_WIDTH, name), 0, name);
}
