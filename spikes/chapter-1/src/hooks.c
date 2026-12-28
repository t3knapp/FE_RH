/* New behaviour, and the places where it plugs into the game.
   build.py patches the ROM so that the game calls the Hook_ functions. */

#include "global.h"
#include "proc.h"
#include "bm.h"
#include "bmbattle.h"
#include "bmitem.h"
#include "bmlib.h"
#include "bmmap.h"
#include "bmmind.h"
#include "bmsave.h"
#include "bmtrick.h"
#include "bmunit.h"
#include "chapterdata.h"
#include "event.h"
#include "eventinfo.h"
#include "gamecontrol.h"
#include "hardware.h"
#include "popup.h"
#include "soundwrapper.h"
#include "uimenu.h"
#include "constants/terrains.h"

#include "generated.h"
#include "chapter.h"

/* Text: ids from MSG_FIRST up are ours, stored plain. The rest is the game's own. */

extern struct MsgBuffer sMsgString;
extern int sActiveMsg;
void CallARM_DecompText(const char * src, char * dst);
void SetMsgTerminator(signed char * str);

extern const char * const gOurText[];

char * Hook_GetStringInBuffer(int index, char * buffer)
{
    if (index >= MSG_FIRST)
    {
        const char * src = gOurText[index - MSG_FIRST];
        char * dst = buffer;

        while ((*dst++ = *src++) != 0)
            ;

        return buffer;
    }

    CallARM_DecompText(gMsgTable[index], buffer);
    SetMsgTerminator((signed char *) buffer);
    return buffer;
}

char * Hook_GetString(int index)
{
    if (index != sActiveMsg)
    {
        Hook_GetStringInBuffer(index, sMsgString.buffer1);
        sActiveMsg = index;
    }

    return sMsgString.buffer1;
}

/* Our own pictures go into pieces of the castle tile set that the map leaves unused. */

extern const int gOurPieceCount;
extern const u16 gOurPiecePlaces[];
extern const u32 gOurPieces[];

#define MAP_PIECES (BG_VRAM + 0x8000)
#define PIECE_SIZE 0x20

void Hook_UnpackMapGraphics(int chapterId)
{
    const struct ROMChapterData * chapter = GetROMChapterStruct(chapterId);
    int i;

    Decompress(gChapterDataAssetTable[chapter->map.obj1Id], (void *) MAP_PIECES);

    if (gChapterDataAssetTable[chapter->map.obj2Id])
        Decompress(gChapterDataAssetTable[chapter->map.obj2Id], (void *) (MAP_PIECES + 0x200 * PIECE_SIZE));

    if (chapterId <= 1)
        for (i = 0; i < gOurPieceCount; i++)
            CpuFastSet(gOurPieces + i * (PIECE_SIZE / 4),
                (void *) (MAP_PIECES + gOurPiecePlaces[i] * PIECE_SIZE), PIECE_SIZE / 4);

    CopyToPaletteBuffer(gChapterDataAssetTable[chapter->map.paletteId], 6 * 0x20, 10 * 0x20);
}

/* Quick start: straight into chapter 1. With a suspended game or a later chapter saved, or with
   Select held, the game's own menu opens instead: Resume Chapter goes on, Restart Chapter begins
   the saved chapter again. Holding L goes to chapter 2 after a typical chapter 1. */

void StartSaveMenu(ProcPtr proc);

static bool HasLaterChapter(void)
{
    struct PlaySt saved;
    int i;

    for (i = 0; i < 3; i++)
    {
        if (!IsSaveValid(i))
            continue;

        ReadGameSavePlaySt(i, &saved);

        if (saved.chapterIndex != 0)
            return TRUE;
    }

    return FALSE;
}

void Hook_StartSaveMenu(ProcPtr proc)
{
    gBmSt.lock = 0; /* a lost chapter leaves this set, and the next one would never start */

    if (gKeyStatusPtr->heldKeys & L_BUTTON)
        Start_FromEvening();
    else if ((gKeyStatusPtr->heldKeys & SELECT_BUTTON) || IsValidSuspendSave(SAVE_ID_SUSPEND) || HasLaterChapter())
    {
        StartSaveMenu(proc);
        return;
    }
    else
        WriteNewGameSave(0, FALSE, 1, 1);

    Proc_Goto(proc, LGAMECTRL_EXEC_BM_EXT);
}

/* New Game and Restart Chapter would play the original story and world map first. */

void Hook_SkipOldStory(ProcPtr proc)
{
    gBmSt.lock = 0;
    Proc_Goto(proc, LGAMECTRL_EXEC_BM_EXT);
}

/* What an enemy drops keeps the uses it had. Things from events come without any, as new. */

void ItemGot_GotLeItem(struct GotItemPopupProc * proc);
void HandleNewItemGetFromDrop(struct Unit * unit, int item, ProcPtr parent);

void Hook_GotItem(struct GotItemPopupProc * proc)
{
    HandleNewItemGetFromDrop(proc->unit, GetItemUses(proc->item) != 0 ? proc->item : MakeNewItem(proc->item), proc);
}

/* Experience */

int Hook_BattleExp(struct BattleUnit * actor, struct BattleUnit * target)
{
    int result;

    if (!CanBattleUnitGainLevels(actor) || actor->unit.curHP == 0
        || (UNIT_CATTRIBUTES(&target->unit) & CA_NEGATE_LETHALITY))
        return 0;

    if (!actor->nonZeroDamage)
        return 1;

    result = GetUnitRoundExp(&actor->unit, &target->unit);
    result += GetUnitKillExpBonus(&actor->unit, &target->unit);
    result *= EXP_MULTIPLIER;

    if (result > 100)
        result = 100;

    if (result < 1)
        result = 1;

    return result;
}

/* Patch, for whoever has learned siegecraft */

static bool IsBesideGate(struct Unit * unit)
{
    int dy = ABS(unit->yPos - GATE_Y);
    int dx = unit->xPos < GATE_X ? GATE_X - unit->xPos
           : unit->xPos > GATE_X + 1 ? unit->xPos - GATE_X - 1 : 0;

    return dx + dy == 1;
}

u8 Patch_IsAvailable(const struct MenuItemDef * def, int number)
{
    int i;

    if (!Knows(gActiveUnit, SUBJECT_SIEGE, RANK_D) || (gActiveUnit->state & US_HAS_MOVED)
        || !IsBesideGate(gActiveUnit))
        return MENU_NOTSHOWN;

    for (i = 0; i < 2; i++)
    {
        struct Trap * trap = GetGateHalf(i);

        if (trap != NULL && trap->extra < GATE_HEALTH)
            return MENU_ENABLED;
    }

    return MENU_NOTSHOWN;
}

u8 Patch_OnSelect(struct MenuProc * menu, struct MenuItemProc * item)
{
    int i;

    for (i = 0; i < 2; i++)
    {
        struct Trap * trap = GetGateHalf(i);

        if (trap == NULL)
            continue;

        if (trap->extra + PATCH_AMOUNT > GATE_HEALTH)
            trap->extra = GATE_HEALTH;
        else
            trap->extra += PATCH_AMOUNT;
    }

    gActionData.unitActionType = UNIT_ACTION_WAIT;
    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6A | MENU_ACT_CLEAR;
}

/* build.py puts this right after the game's own Attack command. */
CONST_DATA struct MenuItemDef Patch_MenuItem = {
    " Patch", 0, MSG_PATCH_HELP, 0, 0x6A, Patch_IsAvailable, 0, Patch_OnSelect, 0, 0, 0,
};

/* Checks the chapter's events ask for, after every unit's action */

static bool IsRedAt(int x, int y)
{
    int id = gBmMapUnit[y][x];
    return id != 0 && (id & 0xC0) == FACTION_RED;
}

s8 Check_ThroneTaken(struct EventInfo * info)
{
    return IsRedAt(THRONE_X, THRONE_Y);
}

s8 Check_InfirmaryReached(struct EventInfo * info)
{
    return IsRedAt(INFIRMARY_X, INFIRMARY_Y)
        || IsRedAt(INFIRMARY_X + 1, INFIRMARY_Y) || IsRedAt(INFIRMARY_X, INFIRMARY_Y + 1)
        || IsRedAt(INFIRMARY_X, INFIRMARY_Y - 1);
}

s8 Check_GateFallen(struct EventInfo * info)
{
    return gPlaySt.chapterTurnNumber >= CAPTAIN_TURN && (GetGateHalf(0) == NULL || GetGateHalf(1) == NULL);
}

void Ask_ThroneTaken(void)
{
    gEventSlots[EVT_SLOT_C] = Check_ThroneTaken(NULL);
}

void Ask_GateStands(void)
{
    gEventSlots[EVT_SLOT_C] = GetGateHalf(0) != NULL && GetGateHalf(1) != NULL;
}

void Ask_CacheOpened(void)
{
    gEventSlots[EVT_SLOT_C] = CheckFlag(FLAG_SALVAGE) || CheckFlag(FLAG_BOW);
}

void Ask_Sacked(void)
{
    gEventSlots[EVT_SLOT_C] = CheckFlag(FLAG_SACKED);
}

/* Not a CHAI event: that skips a unit who is in the middle of a move, as he is when the gate falls. */
void Do_CaptainCharge(void)
{
    struct Unit * unit = GetUnitFromCharId(PID_CAPTAIN);

    unit->ai1 = AI_IGNORE;
    unit->ai_a_pc = 0;
    unit->ai2 = AI_PLAN_THRONE;
    unit->ai_b_pc = 0;
}

/* A finished chapter is over: Start should begin a new one, not offer the last move again. */
void Do_ForgetSuspend(void)
{
    InvalidateSuspendSave(SAVE_ID_SUSPEND);
}

void EventCallGameOverExt(ProcPtr proc);

void Hook_GameOver(ProcPtr proc)
{
    Do_ForgetSuspend();
    EventCallGameOverExt(proc);
}
