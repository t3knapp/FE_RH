/* What the fight rules put on the screen: marks over fighters, and the second strike under the forecast. */

#include "rules.h"
#include "bksel.h"
#include "bmudisp.h"
#include "ctc.h"
#include "fontgrp.h"
#include "hardware.h"
#include "uiutils.h"
#include "variables.h"

#define UNDER_FORECAST 16 /* the row below the small forecast. The big one leaves no room */
#define SECOND_WIDTH 16 /* as far as it can go without lying over whoever is aimed at */

/* The game's own pictures stand in for ours. docs/ART.md */
#define DIZZY_FRAMES 9
#define BLUE_GEM 0x811

SCRATCH_DATA static struct Text sSecondText = { 0 };

/* A rope around the feet: two tiles of 8 rows, eight dots a row with the leftmost lowest */
static CONST_DATA u32 sRope[16] = {
    0x00000000, 0xFFFFFF00, 0x444444F0, 0x000FF44F,
    0x000FF44F, 0x444444F0, 0x4FFFFF00, 0x4F000000,
    0x00000000, 0x00FFFFFF, 0x0F444444, 0xF44FF000,
    0xF44FF000, 0x0F444444, 0x00FFFFF4, 0x000000F4,
};

void Old_PutUnitSpriteIconsOam(void);
void Old_BattleForecast_Init(struct BattleForecastProc * proc);
void Old_BattleForecast_LoopDisplay(struct BattleForecastProc * proc);

extern u16 * CONST_DATA sBerserkIconSprites[];
extern u16 * CONST_DATA sSilenceIconSprites[];

static void PutMark(struct Unit * unit, int dx, int dy, const u16 * sprite, int tile)
{
    int x = unit->xPos * 16 - gBmSt.camera.x;
    int y = unit->yPos * 16 - gBmSt.camera.y;

    if (x < -16 || x > DISPLAY_WIDTH || y < -16 || y > DISPLAY_HEIGHT)
        return;

    CallARM_PushToSecondaryOAM(OAM1_X(0x200 + x + dx), OAM0_Y(0x100 + y + dy), sprite, tile);
}

void Rules_PutMarks(void)
{
    s8 anyoneHeld = FALSE;
    int i;

    Old_PutUnitSpriteIconsOam();

    for (i = 1; i < 0xC0; i++)
    {
        struct Unit * unit = GetUnit(i);
        struct Fighter * fighter;

        if (!UNIT_IS_VALID(unit) || (unit->state & US_HIDDEN) || GetUnitSpriteHideFlag(unit) != 0)
            continue;

        fighter = Fighter_Of(unit);

        if (fighter->offBalance)
            PutMark(unit, 1, -5, sBerserkIconSprites[GetGameClock() / 8 % DIZZY_FRAMES], 0);
        else if (fighter->braced)
            PutMark(unit, 4, -5, gObject_8x8, BLUE_GEM);

        if (fighter->disarmed)
            PutMark(unit, 8, -4, sSilenceIconSprites[4], 0);

        if (fighter->held)
        {
            PutMark(unit, 0, 9, gObject_16x8, OAM2_CHR(HELD_TILE) | OAM2_LAYER(2));
            anyoneHeld = TRUE;
        }
    }

    if (anyoneHeld) /* each frame, because battles draw over it */
        RegisterDataMove(sRope, OBJ_CHR_ADDR(HELD_TILE), sizeof(sRope));
}

void Rules_ForecastStarts(struct BattleForecastProc * proc)
{
    Old_BattleForecast_Init(proc);
    InitText(&sSecondText, SECOND_WIDTH - 2);
}

static s8 SecondStrikeDiffers(void)
{
    return gSecondStrike.count >= 2
        && (gSecondStrike.damage != gBattleActor.battleAttack - gBattleTarget.battleDefense
            || gSecondStrike.hit != gBattleActor.battleEffectiveHitRate
            || gSecondStrike.crit != gBattleActor.battleEffectiveCritRate);
}

static void PutSecondStrike(int column)
{
    DrawUiFrame2(column, UNDER_FORECAST, SECOND_WIDTH, 4, 0);

    ClearText(&sSecondText);
    Text_InsertDrawString(&sSecondText, 0, TEXT_COLOR_SYSTEM_GOLD, "2nd");
    Text_InsertDrawNumberOrBlank(&sSecondText, 32, TEXT_COLOR_SYSTEM_BLUE, gSecondStrike.damage);
    Text_InsertDrawNumberOrBlank(&sSecondText, 60, TEXT_COLOR_SYSTEM_BLUE, gSecondStrike.hit);
    Text_InsertDrawString(&sSecondText, 68, TEXT_COLOR_SYSTEM_GOLD, "%");
    Text_InsertDrawString(&sSecondText, 80, TEXT_COLOR_SYSTEM_GOLD, "Crit");
    Text_InsertDrawNumberOrBlank(&sSecondText, 104, TEXT_COLOR_SYSTEM_BLUE, gSecondStrike.crit);
    PutText(&sSecondText, TILEMAP_LOCATED(gBG0TilemapBuffer, column + 1, UNDER_FORECAST + 1));
}

void Rules_ForecastShows(struct BattleForecastProc * proc)
{
    int column = proc->side < 0 ? 0 : 30 - SECOND_WIDTH;

    Old_BattleForecast_LoopDisplay(proc);

    /* it counts from 0 each time it draws new numbers */
    if (proc->frameKind != 1 || proc->unk_2C > 1)
        return;

    TileMap_FillRect(TILEMAP_LOCATED(gBG0TilemapBuffer, column, UNDER_FORECAST), SECOND_WIDTH - 1, 3, 0);
    TileMap_FillRect(TILEMAP_LOCATED(gBG1TilemapBuffer, column, UNDER_FORECAST), SECOND_WIDTH - 1, 3, 0);

    if (SecondStrikeDiffers())
        PutSecondStrike(column);

    BG_EnableSyncByMask(BG0_SYNC_BIT | BG1_SYNC_BIT);
}
