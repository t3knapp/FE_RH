/* What the crowd throws. It blinks where it lands until our next turn begins, so everyone can see it coming. */

#include "crowdpleaser.h"
#include "loot.h"
#include "collector.h"
#include "crowd.h"
#include "floor.h"
#include "bm.h"
#include "bmitem.h"
#include "bmmap.h"
#include "eventinfo.h"
#include "popup.h"
#include "rng.h"
#include "soundwrapper.h"
#include "constants/songs.h"

#define GIFT_FRAMES 100

RUN_DATA struct Thrown gThrown[MOST_THROWN] = { 0 };
RUN_DATA static u8 sGiftGiven = 0; /* once a bout */

void Throw_BoutBegins(void)
{
    CpuFill16(0, gThrown, sizeof(gThrown));
    sGiftGiven = FALSE;
}

s8 Throw_LandsAt(int x, int y)
{
    int i;

    for (i = 0; i < MOST_THROWN; i++)
        if (gThrown[i].item != 0 && gThrown[i].x == x && gThrown[i].y == y)
            return TRUE;

    return FALSE;
}

s8 Throw_CanLand(int x, int y)
{
    if (x < 0 || y < 0 || x >= gBmMapSize.x || y >= gBmMapSize.y || Throw_LandsAt(x, y))
        return FALSE;

    return Floor_IsOpen(x, y) && !IS_MARKED(x, y) && gBmMapUnit[y][x] == 0 && Trap_At(x, y) == TRAP_KIND_NONE
        && Sand_At(x, y) == NULL;
}

s8 Throw_HasRoom(void)
{
    int i;

    for (i = 0; i < MOST_THROWN; i++)
        if (gThrown[i].item == 0)
            return TRUE;

    return FALSE;
}

void Throw_At(int x, int y, int item, int from)
{
    int i;

    for (i = 0; i < MOST_THROWN; i++)
    {
        if (gThrown[i].item != 0)
            continue;

        gThrown[i].item = item;
        gThrown[i].x = x;
        gThrown[i].y = y;
        gThrown[i].from = from;
        gThrown[i].told = FALSE;
        gThrown[i].lands = gPlaySt.chapterTurnNumber + 1;

        if (gPlaySt.faction == FACTION_GREEN) /* our next turn begins at once, and nobody would see it coming */
            gThrown[i].lands++;

        return;
    }
}

/* ------------------------------------------------------------------------------------------------ the gift */

/* A strong weapon that someone of ours can use, or an Elixir. Not much use in either, or it would last for the whole
   run. */
static int PickGift(void)
{
    static CONST_DATA u8 weapons[] = { ITEM_SWORD_SILVER, ITEM_LANCE_SILVER, ITEM_AXE_SILVER, ITEM_BOW_SILVER };
    u8 fitting[ARRAY_COUNT(weapons)];
    int i, id, count = 0;

    for (i = 0; i < ARRAY_COUNT(weapons); i++)
    {
        for (id = FACTION_BLUE + 1; id < FACTION_GREEN; id++)
        {
            struct Unit * unit = GetUnit(id);

            if (!UNIT_IS_VALID(unit) || (unit->state & (US_DEAD | US_NOT_DEPLOYED)))
                continue;

            if (unit->ranks[GetItemType(weapons[i])] >= GetItemRequiredExp(weapons[i]))
            {
                fitting[count++] = weapons[i];
                break;
            }
        }
    }

    if (Bar_IsOn()) /* an Elixir would be health for everyone */
        return (count != 0 ? fitting[NextRN_N(count)] : weapons[0]) | GIFT_WEAPON_USES << 8;

    if (count == 0 || NextRN_N(3) == 0)
        return ITEM_ELIXIR | GIFT_ELIXIR_USES << 8;

    return fitting[NextRN_N(count)] | GIFT_WEAPON_USES << 8;
}

void Throw_SeesRoar(const u8 * roar)
{
    int x, y, count = 0, pick;

    if (*roar < ROAR_GIFT || sGiftGiven || !Throw_HasRoom() || !Bar_GiftIsDue())
        return;

    for (y = 0; y < gBmMapSize.y; y++)
        for (x = 0; x < gBmMapSize.x; x++)
            count += Throw_CanLand(x, y);

    if (count == 0)
        return;

    pick = NextRN_N(count);
    sGiftGiven = TRUE;

    for (y = 0; y < gBmMapSize.y; y++)
        for (x = 0; x < gBmMapSize.x; x++)
            if (Throw_CanLand(x, y) && pick-- == 0)
            {
                Throw_At(x, y, PickGift(), FROM_GIFT);
                return;
            }
}

/* ------------------------------------------------------------------------------------------------- landing */

void Throw_SideBegins(const u8 * side)
{
    int i;

    if (*side != FACTION_BLUE)
        return;

    for (i = 0; i < MOST_THROWN; i++)
    {
        struct Thrown * thrown = &gThrown[i];
        int x = thrown->x, y = thrown->y;
        int item = thrown->item;

        if (item == 0 || thrown->lands > gPlaySt.chapterTurnNumber)
            continue;

        thrown->item = 0;
        Sand_Drop(x, y, item, thrown->from, 0);
        PlaySoundEffect(SONG_B1);
    }
}

static CONST_DATA struct PopupInstruction sPopupGift[] = {
    POPUP_SOUND(SONG_5A),
    POPUP_COLOR(TEXT_COLOR_SYSTEM_WHITE),
    POPUP_MSG(MSG_GIFT_COMES),
    POPUP_COLOR(TEXT_COLOR_SYSTEM_BLUE),
    POPUP_ITEM_STR,
    POPUP_SPACE(1),
    POPUP_ITEM_ICON,
    POPUP_END
};

static CONST_DATA struct PopupInstruction sPopupRain[] = {
    POPUP_SOUND(SONG_5A),
    POPUP_COLOR(TEXT_COLOR_SYSTEM_BLUE),
    POPUP_ITEM_NAME,
    POPUP_SPACE(1),
    POPUP_ITEM_ICON,
    POPUP_COLOR(TEXT_COLOR_SYSTEM_WHITE),
    POPUP_MSG(MSG_RAIN_BEGINS),
    POPUP_END
};

static void Tell_Next(ProcPtr proc)
{
    int i;

    for (i = 0; i < MOST_THROWN; i++)
    {
        if (gThrown[i].item == 0 || gThrown[i].told)
            continue;

        gThrown[i].told = TRUE;

        if (gThrown[i].from != FROM_GIFT && !Collector_IsFirstThrow())
            continue;

        SetPopupItem(gThrown[i].item);
        NewPopup_Simple(gThrown[i].from == FROM_GIFT ? sPopupGift : sPopupRain, GIFT_FRAMES, 0, proc);
        return;
    }
}

static CONST_DATA struct ProcCmd sTell[] = {
    PROC_WHILE_EXISTS(ProcScr_Popup), /* what they picked up comes first */
    PROC_SLEEP(4),
    PROC_CALL(Tell_Next),
    PROC_SLEEP(0),
    PROC_END,
};

s8 Bout_IsWon(struct EventInfo * info);
s8 Bout_IsLost(struct EventInfo * info);

/* Once whoever made the crowd shout is done. What would land after the last blow never does, so nobody hears of it. */
void Throw_Tells(ProcPtr proc)
{
    int i;

    if (Bout_IsLost(NULL) || Bout_IsWon(NULL))
    {
        Throw_BoutBegins();
        return;
    }

    for (i = 0; i < MOST_THROWN; i++)
        if (gThrown[i].item != 0 && !gThrown[i].told)
        {
            Proc_StartBlocking(sTell, proc);
            return;
        }
}
