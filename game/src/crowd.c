/* What the crowd likes, whom it saves, and the encore. crowd_crit.c has the sure critical, crowd_look.h
   what is on screen. */

#include "crowd.h"
#include "bosses.h"
#include "crowd_look.h"
#include "crowdpleaser.h"
#include "builds.h"
#include "chants.h"
#include "classes.h"
#include "loot.h"
#include "patrons.h"
#include "relics.h"
#include "trouble.h"
#include "bm.h"
#include "bmmap.h"
#include "bmmind.h"
#include "bmudisp.h"
#include "playerphase.h"
#include "popup.h"
#include "soundwrapper.h"
#include "uimenu.h"
#include "uiselecttarget.h"
#include "bb.h"
#include "constants/songs.h"

extern struct ProcCmd CONST_DATA sProcScr_CombatAction[];

RUN_DATA struct Crowd gCrowd = { 0 };

enum
{
    VERDICT_NONE,
    VERDICT_DIES,
    VERDICT_LIVES,
    VERDICT_OWED, /* a captain held back. CROWD.md, "Your thumb" */
    VERDICT_SAVED, /* Latona. RELICS.md */
};

SCRATCH_DATA static u8 sVerdict = 0;

/* An attack of ours is on, and so much it may still pay. No attack is on after the game was switched off. */
#define ATTACK_PAYS 4

SCRATCH_DATA static bool8 sAttackIsOn = FALSE;
SCRATCH_DATA static u8 sMayPay = 0;
SCRATCH_DATA static u8 sEarned = 0; /* since the last Crowd_CountEarned, and not spent again */

void Crowd_ActionBegins(void)
{
    sAttackIsOn = gPlaySt.faction == FACTION_BLUE && gActionData.unitActionType == UNIT_ACTION_COMBAT;
    sMayPay = ATTACK_PAYS;
}

void Crowd_ActionEnds(ProcPtr proc)
{
    sAttackIsOn = FALSE;
}

int Crowd_Cheer(int change)
{
    if (change > 0 && sAttackIsOn)
    {
        if (change > sMayPay)
            change = sMayPay;

        sMayPay -= change;
    }

    return Crowd_CheerOnTop(change);
}

int Crowd_CheerOnTop(int change)
{
    int before = gCrowd.roar;
    int roar = before + change;

    if (Bar_IsEmpty()) /* the run is over, and no cheer brings it back */
        return 0;

    if (roar < 0)
        roar = 0;
    if (roar > ROAR_MAX)
        roar = ROAR_MAX;

    gCrowd.roar = roar;
    sEarned = sEarned + roar > before ? sEarned + roar - before : 0;
    Tell_cheered(&gCrowd.roar);

    return roar - before;
}

void Crowd_CountEarned(void)
{
    sEarned = 0;
}

int Crowd_Earned(void)
{
    return sEarned;
}

int Crowd_WouldPay(int change)
{
    if (sAttackIsOn && change > sMayPay)
        change = sMayPay;
    if (change > ROAR_MAX - gCrowd.roar)
        change = ROAR_MAX - gCrowd.roar;

    return Bar_IsEmpty() ? 0 : change;
}

void Crowd_Pay(int points)
{
    Crowd_Cheer(-points);
    Tell_roar_paid(&points);
}

int Crowd_Price(int costs)
{
    return Bar_IsOn() ? BAR_PRICE : costs;
}

bool Crowd_Affords(int needs)
{
    return Bar_IsOn() ? gCrowd.roar > BAR_PRICE : gCrowd.roar >= needs;
}

int Crowd_LivesAt(void)
{
    if (Deal_IsOn(PATRON_CENSOR)) /* never */
        return ROAR_MAX + 1;

    return Chant_Has(CHANT_LOYAL_CROWD) ? ROAR_LIVES_LOYAL : ROAR_LIVES;
}

/* On the map nobody is acting, so what follows a payment is shown at once. Then it is saved, or switching off would
   take back what it did. */
static void AfterPaying_Settle(ProcPtr proc)
{
    Trouble_Settle(proc);
}

static CONST_DATA struct ProcCmd sAfterPaying[] = {
    PROC_SLEEP(1),
    PROC_CALL(AfterPaying_Settle),
    PROC_SLEEP(0),
    PROC_CALL(News_Show),
    PROC_SLEEP(0),
    PROC_CALL(Throw_Tells),
    PROC_SLEEP(0),
    PROC_CALL(PlayerPhase_Suspend),
    PROC_END,
};

void Crowd_AfterPaying(void)
{
    Proc_StartBlocking(sAfterPaying, Proc_Find(gProcScr_PlayerPhase));
}

/* ---------------------------------------------------------------- what the crowd likes */

static void PayForDown(struct Unit * unit, struct Unit * by)
{
    if (!Twins_DownPays(unit))
        return;

    Crowd_Cheer(1);
    Tell_down_paid(by);
}

void Crowd_BoutBegins(void)
{
    gCrowd.roar = ROAR_START;
    gCrowd.attacked = FALSE;
    gCrowd.encoreUsed = FALSE;
    gCrowd.sureCrit = FALSE;
    gCrowd.watching = TRUE;
    sAttackIsOn = FALSE;
    sVerdict = VERDICT_NONE;
}

void Crowd_SideBegins(const u8 * side)
{
    gCrowd.sureCrit = FALSE;
    sAttackIsOn = FALSE;

    if (*side != FACTION_BLUE)
        return;

    if (gPlaySt.chapterTurnNumber > 1)
    {
        if (Bar_IsOn())
            Bar_Drains(gCrowd.attacked ? 1 : 2);
        else
            Crowd_Cheer(gCrowd.attacked ? -1 : -2);
    }

    gCrowd.attacked = FALSE;
    gCrowd.encoreUsed = FALSE;
}

void Crowd_SeesStrike(const struct Strike * strike)
{
    if (UNIT_FACTION(strike->from) != FACTION_BLUE || strike->hittingBack)
        return;

    gCrowd.attacked = TRUE;

    if (strike->paidCrit && gCrowd.sureCrit)
        Crowd_Pay(Crowd_Price(ROAR_CRIT_COSTS));
    gCrowd.sureCrit = FALSE;

    if (UNIT_FACTION(strike->to) != FACTION_RED)
        return;
    if (strike->landed && strike->crit && !strike->paidCrit)
        Crowd_Cheer(1);
    if (strike->felled)
        PayForDown(strike->to, strike->from);
}

/* What traps and falling stone do while the rivals move pays only if we attacked, so hiding earns nothing. */
static bool HarmPays(void)
{
    return gPlaySt.faction == FACTION_BLUE || gCrowd.attacked;
}

void Crowd_SeesTrap(const struct Sprung * sprung)
{
    if (UNIT_FACTION(sprung->unit) == FACTION_RED && HarmPays())
    {
        Crowd_Cheer(1);
        Tell_trap_paid(0);
    }
}

void Crowd_SeesUndone(const struct Undone * undone)
{
    if (UNIT_FACTION(undone->unit) == FACTION_RED && HarmPays())
        Crowd_Cheer(2);
}

/* ---------------------------------------------------------------- the verdict */

#define VERDICT_FRAMES 100

static CONST_DATA struct PopupInstruction sPopupLives[] = {
    POPUP_SOUND(SONG_5A),
    POPUP_COLOR(TEXT_COLOR_SYSTEM_BLUE),
    POPUP_UNIT_NAME,
    POPUP_COLOR(TEXT_COLOR_SYSTEM_WHITE),
    POPUP_MSG(MSG_VERDICT_LIVES),
    POPUP_END
};

static CONST_DATA struct PopupInstruction sPopupDies[] = {
    POPUP_SOUND(SONG_5C),
    POPUP_COLOR(TEXT_COLOR_SYSTEM_BLUE),
    POPUP_UNIT_NAME,
    POPUP_COLOR(TEXT_COLOR_SYSTEM_WHITE),
    POPUP_MSG(MSG_VERDICT_DIES),
    POPUP_END
};

static CONST_DATA struct PopupInstruction sPopupOwed[] = {
    POPUP_SOUND(SONG_5A),
    POPUP_COLOR(TEXT_COLOR_SYSTEM_BLUE),
    POPUP_UNIT_NAME,
    POPUP_COLOR(TEXT_COLOR_SYSTEM_WHITE),
    POPUP_MSG(MSG_VERDICT_OWED),
    POPUP_END
};

static CONST_DATA struct PopupInstruction sPopupSaved[] = {
    POPUP_SOUND(SONG_5A),
    POPUP_COLOR(TEXT_COLOR_SYSTEM_BLUE),
    POPUP_UNIT_NAME,
    POPUP_COLOR(TEXT_COLOR_SYSTEM_WHITE),
    POPUP_MSG(MSG_VERDICT_SAVED),
    POPUP_END
};

void Crowd_ShowVerdict(ProcPtr proc)
{
    static const struct PopupInstruction * CONST_DATA popups[] = { 0, sPopupDies, sPopupLives, sPopupOwed, sPopupSaved };

    if (sVerdict == VERDICT_NONE)
        return;

    Thumb_WithWords(NewPopup_Simple(popups[sVerdict], VERDICT_FRAMES, 0, proc), sVerdict != VERDICT_DIES);
    sVerdict = VERDICT_NONE;
}

void Crowd_SeesFall(struct Fall * fall)
{
    if (Is_Risen(fall->unit)) /* they are dead already, and the crowd knows it */
        return;

    if (UNIT_FACTION(fall->unit) == FACTION_BLUE && Bar_IsOn()) /* there is nothing left to judge */
        return;

    if (UNIT_FACTION(fall->unit) == FACTION_BLUE)
    {
        sVerdict = Deal_IsOn(PATRON_CENSOR) ? VERDICT_DIES : gCrowd.roar >= Crowd_LivesAt() ? VERDICT_LIVES : fall->spared ? VERDICT_OWED
            : Relic_Saves(fall->unit) ? VERDICT_SAVED : VERDICT_DIES;
        fall->spared = sVerdict != VERDICT_DIES;
        Fighter_Of(fall->unit)->wounded = sVerdict == VERDICT_SAVED ? WOUNDED_BUT_SAVED : fall->spared;
        Fighter_Of(fall->unit)->fellX = fall->unit->xPos + 1;
        Fighter_Of(fall->unit)->fellY = fall->unit->yPos + 1;
        SetPopupUnit(fall->unit);

        if (fall->how == HARM_STRIKE)
            Crowd_ShowVerdict(Proc_Find(sProcScr_CombatAction));
    }
    else if (fall->how != HARM_STRIKE && HarmPays())
        PayForDown(fall->unit, fall->by); /* Crowd_SeesStrike pays for the others */
}

/* ---------------------------------------------------------------- the encore */

static bool HasGone(struct Unit * unit)
{
    return UNIT_IS_VALID(unit) && (unit->state & US_UNSELECTABLE)
        && !(unit->state & (US_HIDDEN | US_DEAD | US_NOT_DEPLOYED));
}

static void ListWhoHasGone(void)
{
    int i;

    InitTargets(gBmSt.playerCursor.x, gBmSt.playerCursor.y);

    for (i = FACTION_BLUE + 1; i < FACTION_GREEN; i++)
    {
        struct Unit * unit = GetUnit(i);

        if (HasGone(unit))
            AddTarget(unit->xPos, unit->yPos, unit->index, 0);
    }
}

static void GoAgain(struct Unit * unit)
{
    int costs = Chants_EncoreCosts(unit);

    gCrowd.encoreUsed = TRUE;

    unit->state &= ~(US_UNSELECTABLE | US_HAS_MOVED | US_HAS_MOVED_AI);
    RefreshUnitSprites();
    SetCursorMapPosition(unit->xPos, unit->yPos);
    PlaySoundEffect(SONG_5A);

    Crowd_Pay(costs);
    Tell_encore(unit);
    Crowd_AfterPaying();
}

static u8 Encore_Picked(ProcPtr proc, struct SelectTarget * target)
{
    GoAgain(GetUnit(target->uid));
    return TARGETSELECTION_ACTION_END | TARGETSELECTION_ACTION_CLEARBGS;
}

static u8 Encore_LetGo(ProcPtr proc, struct SelectTarget * target)
{
    return TARGETSELECTION_ACTION_END | TARGETSELECTION_ACTION_SE_6B | TARGETSELECTION_ACTION_CLEARBGS;
}

static void Encore_Ask(ProcPtr proc)
{
    StartSubtitleHelp(proc, GetStringFromIndex(MSG_ENCORE_WHO));
}

static u8 Encore_LookAt(ProcPtr proc, struct SelectTarget * target)
{
    return 0;
}

extern void SubtitleMapSelect_End(ProcPtr proc);

static CONST_DATA struct SelectInfo sEncorePick = {
    .onInit = Encore_Ask,
    .onEnd = SubtitleMapSelect_End,
    .onSwitchIn = Encore_LookAt,
    .onSelect = Encore_Picked,
    .onCancel = Encore_LetGo,
};

bool Crowd_SellsEncore(void)
{
    if (Chant_Has(CHANT_SEASON_TICKETS))
        return FALSE;

    ListWhoHasGone();

    return GetSelectTargetCount() != 0 && Crowd_Affords(ROAR_ENCORE_NEEDS) && !gCrowd.encoreUsed;
}

static u8 Encore_IsAvailable(const struct MenuItemDef * def, int number)
{
    if (Chant_Has(CHANT_SEASON_TICKETS))
        return MENU_NOTSHOWN;

    if (Crowd_SellsEncore())
        return MENU_ENABLED;

    return GetSelectTargetCount() != 0 ? MENU_DISABLED : MENU_NOTSHOWN;
}

static u8 Encore_Chosen(struct MenuProc * menu, struct MenuItemProc * item)
{
    struct Unit * here;

    if (item->availability == MENU_DISABLED)
    {
        MenuFrozenHelpBox(menu, gCrowd.encoreUsed ? MSG_ENCORE_USED : MSG_ENCORE_POOR);
        return MENU_ACT_SND6B;
    }

    here = GetUnit(gBmMapUnit[gBmSt.playerCursor.y][gBmSt.playerCursor.x]);

    if (here != NULL && UNIT_FACTION(here) == FACTION_BLUE && HasGone(here))
        GoAgain(here);
    else
    {
        ListWhoHasGone();
        NewTargetSelection(&sEncorePick);
    }

    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6A | MENU_ACT_CLEAR;
}

CONST_DATA struct MenuItemDef gEncoreCommand = {
    .name = " Encore",
    .helpMsgId = MSG_ENCORE_HELP,
    .isAvailable = Encore_IsAvailable,
    .onSelected = Encore_Chosen,
};
