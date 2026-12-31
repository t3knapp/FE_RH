/* The player's options outlive a run. The game keeps them with a save, and every new run starts a new save. */

#include "options.h"
#include "gambler.h"
#include "bmio.h"
#include "hardware.h"
#include "uiconfig.h"

typedef char OptionsFit[sizeof(struct PlaySt_OptionBits) == sizeof(u32) * 2 ? 1 : -1];

void Old_SetGameOption(u8 option, u8 value);
void Old_Config_Init(struct ConfigProc * proc);
void Old_PutGameOptionRow(ProcPtr proc, int row, int help);
void Old_DrawOptionValueTexts(int row, int text, int y);

/* The old gambler has the row of an option that the original doesn't show. build.py puts it at the end of the list, and
   says what is in it: on, off, and starting over. */
#define OPTION_GAMBLER GAME_OPTION_CONTROLLER
#define ROWS_SHOWN 14

void Options_Set(u8 option, u8 value)
{
    if (option == OPTION_GAMBLER)
    {
        Gambler_SetMode(GAMBLER_TEACHES + value);
        return;
    }

    Old_SetGameOption(option, value);

    CpuCopy16(&gPlaySt.config, gRecord.options, sizeof(gRecord.options));
    gRecord.optionsKept = TRUE;
    Record_Save();
}

/* The original's, with the old gambler. It can't be wrapped, for it branches at once */
u8 Options_Get(u8 option)
{
    static CONST_DATA u8 animations[] = {
        [PLAY_ANIMCONF_ON] = 0,
        [PLAY_ANIMCONF_ON_UNIQUE_BG] = 1,
        [PLAY_ANIMCONF_OFF] = 2,
        [PLAY_ANIMCONF_SOLO_ANIM] = 3,
    };
    const struct PlaySt_OptionBits * config = &gPlaySt.config;

    switch (option)
    {
    case OPTION_GAMBLER:
        return (Gambler_IsNew() ? GAMBLER_QUIET : Gambler_Mode()) - GAMBLER_TEACHES;
    case GAME_OPTION_ANIMATION:
        return animations[config->animationType];
    case GAME_OPTION_TERRAIN:
        return config->disableTerrainDisplay;
    case GAME_OPTION_UNIT:
        return config->unitDisplayType;
    case GAME_OPTION_AUTOCURSOR:
        return config->autoCursor;
    case GAME_OPTION_TEXT_SPEED:
        return config->textSpeed;
    case GAME_OPTION_GAME_SPEED:
        return config->gameSpeed;
    case GAME_OPTION_MUSIC:
        return config->disableBgm;
    case GAME_OPTION_SOUND_EFFECTS:
        return config->disableSoundEffects;
    case GAME_OPTION_WINDOW_COLOR:
        return config->windowColor;
    case GAME_OPTION_COMBAT:
        return config->battleForecastType;
    case GAME_OPTION_SUBTITLE_HELP:
        return config->noSubtitleHelp;
    case GAME_OPTION_AUTOEND_TURNS:
        return config->disableAutoEndTurns;
    case GAME_OPTION_UNIT_COLOR:
        return config->unitColor;
    case GAME_OPTION_OBJECTIVE:
        return config->disableGoalDisplay;
    case GAME_OPTION_RANK_DISPLAY:
        return config->rankDisplay;
    }

    return 0;
}

/* The row behind the original's last lies across the end of the layer. Its lower half has to come at the top again, and
   the original would draw it on the next layer: that row is emptied before, and gets its own back after. */
static void Empty(u16 * own)
{
    int x;

    for (x = 0; x < 0x20; x++)
    {
        own[x] = gBG2TilemapBuffer[x];
        gBG2TilemapBuffer[x] = 0;
    }
}

static void BringAround(u16 * own)
{
    int x;

    for (x = 0; x < 0x20; x++)
    {
        if (gBG2TilemapBuffer[x] != 0)
            gBG1TilemapBuffer[x] = gBG2TilemapBuffer[x];

        gBG2TilemapBuffer[x] = own[x];
    }
}

void Options_PutRow(ProcPtr proc, int row, int help)
{
    u16 own[0x20];

    Empty(own);
    Old_PutGameOptionRow(proc, row, help);
    BringAround(own);
}

void Options_PutValues(int row, int text, int y)
{
    u16 own[0x20];

    Empty(own);
    Old_DrawOptionValueTexts(row, text, y);
    BringAround(own);
}

void Options_Show(struct ConfigProc * proc)
{
    Old_Config_Init(proc);
    gConfigUiState->maxOption = ROWS_SHOWN;
}

void Options_Bring(void)
{
    if (gRecord.optionsKept)
        CpuCopy16(gRecord.options, &gPlaySt.config, sizeof(gRecord.options));
    else
        gPlaySt.config.disableAutoEndTurns = TRUE; /* with everyone done there may still be roar to spend */
}
