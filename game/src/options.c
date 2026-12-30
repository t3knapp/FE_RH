/* The player's options outlive a run. The game keeps them with a save, and every new run starts a new save. */

#include "options.h"

typedef char OptionsFit[sizeof(struct PlaySt_OptionBits) == sizeof(u32) * 2 ? 1 : -1];

void Old_SetGameOption(u8 option, u8 value);

void Options_Set(u8 option, u8 value)
{
    Old_SetGameOption(option, value);

    CpuCopy16(&gPlaySt.config, gRecord.options, sizeof(gRecord.options));
    gRecord.optionsKept = TRUE;
    Record_Save();
}

void Options_Bring(void)
{
    if (gRecord.optionsKept)
        CpuCopy16(gRecord.options, &gPlaySt.config, sizeof(gRecord.options));
    else
        gPlaySt.config.disableAutoEndTurns = TRUE; /* with everyone done there may still be roar to spend */
}
