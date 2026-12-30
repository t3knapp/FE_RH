/* What the playtest of the first circuit asked for (docs/playtests/wave-2.md) and that belongs to no other file: the
   words about pay, the last page of a run, the mark where something lands, and how much the Collector has grown. */

#include "classes.h"
#include "collector.h"
#include "crowdpleaser.h"
#include "hall.h"
#include "loot.h"
#include "page.h"
#include "road.h"
#include "unlocks.h"
#include "bm.h"
#include "bmbattle.h"
#include "bmio.h"
#include "bmlib.h"
#include "ctc.h"
#include "fontgrp.h"
#include "hardware.h"
#include "mu.h"
#include "popup.h"
#include "constants/songs.h"

extern const char * const gOurText[];

/* ---------------------------------------------------------------- pay */

/* Of the last win: the purse, what the roar was worth, and both */
SCRATCH_DATA static u8 sPaid[3] = { 0 };

void Pay_Is(int purse, int roar)
{
    sPaid[0] = purse;
    sPaid[1] = roar;
    sPaid[2] = purse + roar;
}

static char * AddNumber(char * to, int number)
{
    if (number >= 10)
        to = AddNumber(to, number / 10);

    *to++ = '0' + number % 10;
    return to;
}

/* The closing words of a run's bout, with a number for each # in them. FALSE if nothing was paid. */
bool Pay_Say(char * to)
{
    const char * from = gOurText[Bar_Words(MSG_BOUT_PAYS) - MSG_FIRST];
    int i = 0;

    if (gBout.fight != FIGHT_OF_RUN || sPaid[2] == 0)
        return FALSE;

    for (; *from != 0; from++)
        if (*from == '#')
            to = AddNumber(to, sPaid[i++]);
        else
            *to++ = *from;

    *to = 0;
    return TRUE;
}

/* ---------------------------------------------------------------- the end of a run */

void Fate_Say(struct Unit * unit);

/* The team as it stands, and behind them those who fell on the way */
static int End_Count(void)
{
    return gRun.size + Dead_Count();
}

static void End_Title(void)
{
    Say(gRun.won == BOUTS ? MSG_END_FREE : MSG_END_LOST);
}

static void End_Row(int row)
{
    struct Unit * unit;

    if (row >= gRun.size)
    {
        SayColor(TEXT_COLOR_SYSTEM_GRAY);
        Say(GetCharacterData(Dead_At(row - gRun.size))->nameTextId);
        SayAt(168);
        Say(MSG_END_FELL);
        return;
    }

    unit = Team_Get(row);

    SayColor(unit->state & US_DEAD ? TEXT_COLOR_SYSTEM_GRAY : TEXT_COLOR_SYSTEM_WHITE);
    SayName(unit);
    SayAt(48);
    Say(unit->pClassData->nameTextId);
    SayAt(120);
    Say(MSG_LEVEL);
    SayNumber(unit->level);

    if (unit->state & US_DEAD)
    {
        SayAt(168);
        Say(MSG_END_FELL);
    }
}

static void End_About(int row)
{
    Say(MSG_END_WON);
    SayNumber(gRun.won);
    Say(MSG_END_OF_NINE);
    SayLine(1);
    Say(MSG_END_SPARED);
    SayNumber(gSparedCount);
    SayLine(2);
    if (row < gRun.size)
        Fate_Say(Team_Get(row));
    else
        Say(MSG_FATE_FELL);
}

static int End_Pick(ProcPtr proc, int row)
{
    return PAGE_CLOSES;
}

static CONST_DATA struct Page sPageEnd = {
    .sayTitle = End_Title,
    .tall = TRUE,
    .count = End_Count,
    .row = End_Row,
    .about = End_About,
    .pick = End_Pick,
    .back = Page_CloseAlways,
    .slow = TRUE,
};

static void End_Begins(ProcPtr proc)
{
    BMapDispSuspend(); /* the arena is only dark, and would draw everyone over the page */
    EndAllMus();
    Page_Open(&sPageEnd, proc);
}

static CONST_DATA struct ProcCmd sEnd[] = {
    PROC_CALL(End_Begins),
    PROC_YIELD,
    PROC_CALL(Hall_TellEnd),
    PROC_YIELD,
    PROC_CALL(Unlocks_TellEnd),
    PROC_YIELD,
    PROC_CALL(BMapDispResume),
    PROC_END,
};

/* The last scene calls this on a black screen, and waits. */
void End_Open(ProcPtr scene)
{
    if (gBout.fight == FIGHT_OF_RUN)
        Proc_StartBlocking(sEnd, scene);
}

/* ---------------------------------------------------------------- where something lands next */

/* One corner, eight rows of eight dots with the leftmost lowest. The others are its mirror. */
static CONST_DATA u32 sCorner[8] = {
    0x0FFFFFFF, 0x0FCCCCCF, 0x0FFFFECF, 0x00000FCF, 0x00000FCF, 0x00000FFF, 0x00000000, 0x00000000,
};

void Mark_Put(int x, int y)
{
    int i;

    x = x * 16 - gBmSt.camera.x;
    y = y * 16 - gBmSt.camera.y;

    if (x < -16 || x > DISPLAY_WIDTH || y < -16 || y > DISPLAY_HEIGHT)
        return;

    for (i = 0; i < 4; i++)
        CallARM_PushToSecondaryOAM(OAM1_X(0x200 + x + i % 2 * 8) | (i % 2 ? OAM1_HFLIP : 0) | (i / 2 ? OAM1_VFLIP : 0),
            OAM0_Y(0x100 + y + i / 2 * 8), gObject_8x8, OAM2_CHR(MARK_TILE) | OAM2_LAYER(2));

    RegisterDataMove(sCorner, OBJ_CHR_ADDR(MARK_TILE), CHR_SIZE); /* each frame, because battles draw over it */
}

static void PutCorner(int x, int y, int flips)
{
    CallARM_PushToSecondaryOAM(OAM1_X(0x200 + x - gBmSt.camera.x) | flips, OAM0_Y(0x100 + y - gBmSt.camera.y), gObject_8x8,
        OAM2_CHR(MARK_TILE) | OAM2_LAYER(2));
}

void Frame_Put(int left, int top, int right, int bottom)
{
    int x1 = left * 16, y1 = top * 16, x2 = right * 16 + 8, y2 = bottom * 16 + 8;

    PutCorner(x1, y1, 0);
    PutCorner(x2, y1, OAM1_HFLIP);
    PutCorner(x1, y2, OAM1_VFLIP);
    PutCorner(x2, y2, OAM1_HFLIP | OAM1_VFLIP);
    RegisterDataMove(sCorner, OBJ_CHR_ADDR(MARK_TILE), CHR_SIZE);
}

/* ---------------------------------------------------------------- the Collector */

static CONST_DATA struct PopupInstruction sPopupGrows[] = {
    POPUP_SOUND(SONG_5C),
    POPUP_COLOR(TEXT_COLOR_SYSTEM_BLUE),
    POPUP_UNIT_NAME,
    POPUP_COLOR(TEXT_COLOR_SYSTEM_WHITE),
    POPUP_MSG(MSG_RIVAL_TAKES),
    POPUP_COLOR(TEXT_COLOR_SYSTEM_BLUE),
    POPUP_ITEM_NAME,
    POPUP_SPACE(1),
    POPUP_ITEM_ICON,
    POPUP_COLOR(TEXT_COLOR_SYSTEM_GOLD),
    POPUP_STR("  +"),
    POPUP_NUM,
    POPUP_MSG(MSG_COLLECTOR_GROWS),
    POPUP_END
};

#define GROWS_FRAMES 120

void Collector_SaysTaken(ProcPtr proc, struct Unit * unit, int item)
{
    SetPopupUnit(unit);
    SetPopupItem(item);
    SetPopupNumber(Collector_Adds());
    NewPopup_Simple(sPopupGrows, GROWS_FRAMES, 0, proc);
}

void Old_BattleGenerateUiStats(struct Unit * unit, s8 slot);

/* The stat screen's numbers. In a fight the same comes with every blow. */
void Collector_ShowsStrength(struct Unit * unit, s8 slot)
{
    Old_BattleGenerateUiStats(unit, slot);

    if (gCollector.unit != 0 && (u8) unit->index == gCollector.unit)
        gBattleActor.battleAttack += Collector_Adds();
}
