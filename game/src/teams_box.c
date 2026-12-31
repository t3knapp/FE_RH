/* The health box of someone with more than one bar (B93). */

#include "teams.h"
#include "fontgrp.h"
#include "hardware.h"
#include "player_interface.h"

#define BOX_NAME_WIDTH 56

void Old_DrawUnitMapUi(struct PlayerInterfaceProc * proc, struct Unit * unit);

/* "Enzo x3": so many bars, with the one that shows */
void Bars_ShowInBox(struct PlayerInterfaceProc * proc, struct Unit * unit)
{
    char words[32];
    char * end = words;

    Old_DrawUnitMapUi(proc, unit);

    if (Teams_BarsBehind(unit) == 0)
        return;

    GetStringFromIndexInBuffer(unit->pCharacterData->nameTextId, words);
    while (*end != 0)
        end++;
    *end++ = ' ';
    *end++ = 'x';
    *end++ = '1' + Teams_BarsBehind(unit);
    *end = 0;

    ClearText(proc->texts);
    Text_SetParams(proc->texts, GetStringTextCenteredPos(BOX_NAME_WIDTH, words), TEXT_COLOR_SYSTEM_BLACK);
    Text_DrawString(proc->texts, words);
    PutText(proc->texts, TILEMAP_LOCATED(gUiTmScratchA, 5, 1)); /* it has two sets of tiles, and clearing changes over */
}
