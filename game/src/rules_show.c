/* What the fight rules put on the screen: marks over fighters, and the second strike under the forecast. */

#include "floor.h"
#include "rules.h"
#include "consumables.h"
#include "crowd.h"
#include "loot.h"
#include "teams.h"
#include "trouble.h"
#include "bksel.h"
#include "bmmap.h"
#include "bmudisp.h"
#include "ctc.h"
#include "fontgrp.h"
#include "hardware.h"
#include "uiutils.h"
#include "variables.h"

#define UNDER_FORECAST 16 /* the row below the small forecast. The big one leaves no room */
#define A_LINE_STAYS 90   /* frames */
#define MOST_LINES 4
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

/* Where one of ours fell: a gravestone for the dead, a heart for whoever the crowd let live. 16 rows of eight
   dots, the leftmost lowest */
static CONST_DATA u32 sGrave[16] = {
    0x00000000, 0x00000000, 0x00000000, 0x00FFFF00,
    0x0FEEEEF0, 0xFEEDDEEF, 0xFEEDDEEF, 0xFEDDDDEF,
    0xFEDDDDEF, 0xFEEDDEEF, 0xFEEDDEEF, 0xFEEDDEEF,
    0xFEEEEEEF, 0xFFFFFFFF, 0x00000000, 0x00000000,
};

static CONST_DATA u32 sHeart[16] = {
    0x00000000, 0x00000000, 0x00000000, 0x0FF00FF0,
    0xFCCFFCCF, 0xFCCCCECF, 0xFCCCCECF, 0xFCCCCCCF,
    0xFCCCCCCF, 0x0FCCCCF0, 0x0FCCCCF0, 0x00FCCF00,
    0x00FCCF00, 0x000FF000, 0x00000000, 0x00000000,
};

static CONST_DATA u16 sTallMark[] = { 1, OAM0_SHAPE_8x16, OAM1_SIZE_8x16, 0 };

void Old_PutUnitSpriteIconsOam(void);
void Old_BattleForecast_Init(struct BattleForecastProc * proc);
void Old_BattleForecast_LoopDisplay(struct BattleForecastProc * proc);

extern u16 * CONST_DATA sBerserkIconSprites[];
extern u16 * CONST_DATA sSilenceIconSprites[];

static void PutMarkAt(int x, int y, int dx, int dy, const u16 * sprite, int tile)
{
    x = x * 16 - gBmSt.camera.x;
    y = y * 16 - gBmSt.camera.y;

    if (x < -16 || x > DISPLAY_WIDTH || y < -16 || y > DISPLAY_HEIGHT)
        return;

    CallARM_PushToSecondaryOAM(OAM1_X(0x200 + x + dx), OAM0_Y(0x100 + y + dy), sprite, tile);
}

static void PutMark(struct Unit * unit, int dx, int dy, const u16 * sprite, int tile)
{
    PutMarkAt(unit->xPos, unit->yPos, dx, dy, sprite, tile);
}

/* They stay until the fight is over, and give way to anyone who stands there, and to what they left. */
static void PutFallenMarks(void)
{
    s8 anyone = FALSE;
    int i;

    if (!gCrowd.watching) /* between bouts. The next arena is still black then */
        return;

    for (i = FACTION_BLUE + 1; i <= FACTION_BLUE + MOST_FIGHTERS; i++)
    {
        struct Fighter * fighter = Fighter_Of(GetUnit(i));

        if (fighter->fellX == 0)
            continue;

        anyone = TRUE;

        if (gBmMapUnit[fighter->fellY - 1][fighter->fellX - 1] == 0 && Floor_IsOpen(fighter->fellX - 1, fighter->fellY - 1)
            && Sand_At(fighter->fellX - 1, fighter->fellY - 1) == NULL)
            PutMarkAt(fighter->fellX - 1, fighter->fellY - 1, 4, 0, sTallMark, OAM2_CHR(fighter->wounded ? HEART_TILE : GRAVE_TILE) | OAM2_LAYER(2));
    }

    if (!anyone)
        return;

    /* each frame, because battles draw over it. The second row of tiles is 0x20 further on */
    RegisterDataMove(sGrave, OBJ_CHR_ADDR(GRAVE_TILE), CHR_SIZE);
    RegisterDataMove(sGrave + 8, OBJ_CHR_ADDR(GRAVE_TILE + 0x20), CHR_SIZE);
    RegisterDataMove(sHeart, OBJ_CHR_ADDR(HEART_TILE), CHR_SIZE);
    RegisterDataMove(sHeart + 8, OBJ_CHR_ADDR(HEART_TILE + 0x20), CHR_SIZE);
}

void Rules_PutMarks(void)
{
    s8 anyoneHeld = FALSE;
    s8 anyTrouble = FALSE;
    int i;

    Old_PutUnitSpriteIconsOam();
    PutFallenMarks();

    for (i = 1; i < 0xC0; i++)
    {
        struct Unit * unit = GetUnit(i);
        struct Fighter * fighter;

        if (!UNIT_IS_VALID(unit) || (unit->state & US_HIDDEN) || GetUnitSpriteHideFlag(unit) != 0)
            continue;

        fighter = Fighter_Of(unit);
        anyTrouble |= Trouble_PutMarks(unit);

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

    if (gCrowd.watching)
    {
        Trouble_PutRest(anyTrouble);
        Smoke_Show();
    }

    Tell_marks(0);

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

static void PutSecondStrike(void)
{
    Text_InsertDrawString(&sSecondText, 0, TEXT_COLOR_SYSTEM_GOLD, "2nd");
    Text_InsertDrawNumberOrBlank(&sSecondText, 32, TEXT_COLOR_SYSTEM_BLUE, gSecondStrike.damage);
    Text_InsertDrawNumberOrBlank(&sSecondText, 60, TEXT_COLOR_SYSTEM_BLUE, gSecondStrike.hit);
    Text_InsertDrawString(&sSecondText, 68, TEXT_COLOR_SYSTEM_GOLD, "%");
    Text_InsertDrawString(&sSecondText, 80, TEXT_COLOR_SYSTEM_GOLD, "Crit");
    Text_InsertDrawNumberOrBlank(&sSecondText, 104, TEXT_COLOR_SYSTEM_BLUE, gSecondStrike.crit);
}

/* A halved hit looks like a weak one, so say why. */
static void PutBraced(void)
{
    s8 twice = gSecondStrike.count >= 2;

    Text_InsertDrawString(&sSecondText, 0, TEXT_COLOR_SYSTEM_GOLD, GetStringFromIndex(twice ? MSG_BRACED_HALF_THEN : MSG_BRACED_HALF));

    if (twice)
        Text_InsertDrawNumberOrBlank(&sSecondText, 104, TEXT_COLOR_SYSTEM_BLUE, gSecondStrike.damage);
}

/* The forecast shows two dashes for them. */
static void PutOffBalance(void)
{
    Text_InsertDrawString(&sSecondText, 0, TEXT_COLOR_SYSTEM_GOLD, GetStringFromIndex(MSG_OFF_BALANCE_FORECAST));
}

/* In our turn they hit back once, and that is all the numbers above say */
static void PutTheirTurn(void)
{
    Text_InsertDrawString(&sSecondText, 0, TEXT_COLOR_SYSTEM_GOLD,
        GetStringFromIndex(Rules_TheirStrikes() > 2 ? MSG_THEIR_TURN_4 : MSG_THEIR_TURN_2));
}

static void PutBars(void)
{
    Text_InsertDrawString(&sSecondText, 0, TEXT_COLOR_SYSTEM_GOLD,
        GetStringFromIndex(Teams_BarsBehind(&gBattleTarget.unit) > 1 ? MSG_BARS_LEFT_2 : MSG_BARS_LEFT_1));
}

static bool AimsAtSomeone(void)
{
    return gBattleActor.weapon != 0 && gBattleTarget.unit.index != 0;
}

/* Everything there is to say under the forecast. How many lines */
static int FindLines(void (**lines)(void))
{
    int count = 0;

    if (AimsAtSomeone() && Fighter_Of(&gBattleTarget.unit)->braced)
        lines[count++] = PutBraced;
    else
    {
        if (SecondStrikeDiffers())
            lines[count++] = PutSecondStrike;
        if (AimsAtSomeone() && Fighter_Of(&gBattleTarget.unit)->offBalance)
            lines[count++] = PutOffBalance;
    }

    if (AimsAtSomeone() && UNIT_FACTION(&gBattleTarget.unit) == FACTION_RED && Rules_TheirStrikes() > 1)
        lines[count++] = PutTheirTurn;
    if (AimsAtSomeone() && Teams_BarsBehind(&gBattleTarget.unit) != 0)
        lines[count++] = PutBars;

    return count;
}

void Rules_ForecastShows(struct BattleForecastProc * proc)
{
    int column = proc->side < 0 ? 0 : 30 - SECOND_WIDTH;
    void (*lines[MOST_LINES])(void);
    int count;

    Old_BattleForecast_LoopDisplay(proc);

    if (proc->frameKind != 1)
        return;

    count = FindLines(lines);

    /* it counts from 0 each time it draws new numbers. Several things to say take turns on the one line */
    if (proc->unk_2C > 1 && !(count > 1 && proc->unk_2C % A_LINE_STAYS == 0))
        return;

    TileMap_FillRect(TILEMAP_LOCATED(gBG0TilemapBuffer, column, UNDER_FORECAST), SECOND_WIDTH - 1, 3, 0);
    TileMap_FillRect(TILEMAP_LOCATED(gBG1TilemapBuffer, column, UNDER_FORECAST), SECOND_WIDTH - 1, 3, 0);

    if (count != 0)
    {
        DrawUiFrame2(column, UNDER_FORECAST, SECOND_WIDTH, 4, 0);
        ClearText(&sSecondText);
        lines[proc->unk_2C / A_LINE_STAYS % count]();
        PutText(&sSecondText, TILEMAP_LOCATED(gBG0TilemapBuffer, column + 1, UNDER_FORECAST + 1));
    }

    BG_EnableSyncByMask(BG0_SYNC_BIT | BG1_SYNC_BIT);
}
