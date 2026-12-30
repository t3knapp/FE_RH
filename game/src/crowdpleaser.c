/* The Crowdpleaser: the roar is the whole team's health. crowdpleaser.h explains how, docs/arena/CROWDPLEASER.md why. */

#include "crowdpleaser.h"
#include "builds.h"
#include "classes.h"
#include "crowd.h"
#include "houses.h"
#include "loot.h"
#include "relics.h"
#include "teams.h"
#include "weapons.h"
#include "bmitem.h"
#include "bmmap.h"
#include "bmtarget.h"
#include "bmudisp.h"
#include "ctc.h"
#include "uiselecttarget.h"
#include "fontgrp.h"
#include "hardware.h"
#include "popup.h"
#include "variables.h"
#include "constants/songs.h"

#define SOLID 3 /* a hit counts from a third of somebody's health on */
#define HIT_COSTS 2
#define CRIT_COSTS 3
#define BERSERKER_ROAR 8
#define LOST_FRAMES 100

struct Bar
{
    u8 on;
    u8 left;              /* after the last bout. 0: there was none, and all of it is there */
    u8 guards;            /* one bit for each place on the team */
    u8 dipped;            /* it has been too low for the crowd's gift in this bout */
    u8 health[TEAM_MOST]; /* the most they really have, while the bar stands in for it */
};

RUN_DATA struct Bar gBar = { 0 };
SCRATCH_DATA static u8 sTurnMatters = 0;

void Old_AddUnitHp(struct Unit * unit, int amount);
void Old_SetUnitHp(struct Unit * unit, int value);
void Old_TryAddUnitToHealTargetList(struct Unit * unit);

bool Bar_IsHouse(void)
{
    return gRun.house == HOUSE_CROWDPLEASER;
}

bool Bar_IsOn(void)
{
    return gBar.on;
}

bool Bar_Covers(struct Unit * unit)
{
    return gBar.on && Build_Place(unit) >= 0;
}

bool Bar_IsEmpty(void)
{
    return gBar.on && gCrowd.roar == 0;
}

bool Bar_GiftIsDue(void)
{
    return !gBar.on || gBar.dipped;
}

int Bar_ShrugsOff(int health)
{
    return (health - 1) / SOLID;
}

int Bar_HealthOf(struct Unit * unit)
{
    return Bar_Covers(unit) ? gBar.health[Build_Place(unit)] * unit->curHP / BAR_FULL : unit->curHP;
}

int Bar_Missing(struct Unit * unit)
{
    if (!Bar_Covers(unit))
        return unit->maxHP - unit->curHP;

    return gBar.health[Build_Place(unit)] * (BAR_FULL - unit->curHP) / BAR_FULL;
}

/* ---------------------------------------------------------------- one bar for everyone */

static void Reaches(int place)
{
    struct Unit * unit = Build_At(place);

    /* whoever fell out of the bout stays at 0, as in the other houses, for that is how everyone counts who is there */
    if (unit != NULL && !((unit->state & US_NOT_DEPLOYED) && unit->curHP == 0))
        unit->curHP = gCrowd.roar;
}

void Bar_SeesRoar(const u8 * roar)
{
    int i;

    if (!gBar.on)
        return;

    if (*roar < ROAR_GIFT)
        gBar.dipped = TRUE;

    for (i = 0; i < TEAM_MOST; i++)
        Reaches(i);
}

void Bar_BoutBegins(void)
{
    int i;

    gBar.on = Bar_IsHouse();

    if (!gBar.on)
        return;

    gBar.guards = 0;
    gCrowd.roar = Bar_Left();

    if (Teams_AreShowmen() && gCrowd.roar > 1) /* the last one can't be taken before anything has happened */
        gCrowd.roar--;

    gBar.dipped = gCrowd.roar < ROAR_GIFT;

    for (i = 0; i < TEAM_MOST; i++)
    {
        if (Build_At(i) == NULL)
            continue;

        gBar.health[i] = Build_At(i)->maxHP;
        Build_At(i)->maxHP = BAR_FULL;
        Reaches(i);
    }
}

/* Before anyone else looks at their health */
void Bar_BoutEnds(void)
{
    int i;

    if (!gBar.on)
        return;

    for (i = 0; i < TEAM_MOST; i++)
        if (Build_At(i) != NULL)
            Build_At(i)->maxHP = Build_At(i)->curHP = gBar.health[i];

    gBar.on = FALSE;
    gBar.guards = 0;
    gBar.left = gCrowd.roar;
}

int Bar_Left(void)
{
    return gBar.left != 0 ? gBar.left : BAR_FULL;
}

void Bar_PatchUp(void)
{
    gBar.left = Bar_Left() + BAR_PATCHED < BAR_FULL ? Bar_Left() + BAR_PATCHED : BAR_FULL;
}

void Bar_Follows(struct Unit * unit)
{
    if (Bar_Covers(unit) && unit->curHP != gCrowd.roar)
        Crowd_Cheer(unit->curHP - gCrowd.roar);
}

/* ---------------------------------------------------------------- what harm costs */

static int Costs(struct Unit * unit, int damage, bool crit)
{
    int costs;

    if (damage <= 0 || damage * SOLID < gBar.health[Build_Place(unit)])
        return 0;

    costs = crit ? CRIT_COSTS : HIT_COSTS;

    if (gCrowd.roar >= BERSERKER_ROAR && Power_IsLegend(unit, JOB_BERSERKER))
        costs--;

    return costs;
}

int Bar_Shows(struct Unit * unit, int damage, bool crit)
{
    return Bar_IsGuarded(unit) ? 0 : Costs(unit, damage, crit);
}

int Bar_Takes(struct Unit * unit, int damage, bool crit)
{
    int costs = Costs(unit, damage, crit);

    if (costs == 0 || !Bar_IsGuarded(unit))
        return costs;

    gBar.guards &= ~(1 << Build_Place(unit));
    return 0;
}

void Bar_FallsOut(struct Unit * unit)
{
    int costs = Bar_TakesHarm(unit, ALL_OF_IT, HARM_FLOOR);

    unit->curHP = 0;
    unit->state |= US_HIDDEN | US_NOT_DEPLOYED;
    News_Say(unit, MSG_BAR_FELL_OUT, 0);
    Crowd_Cheer(-costs);
}

static int Price(int points)
{
    return points < gCrowd.roar ? points : gCrowd.roar - 1;
}

int Bar_ShowsHarm(struct Unit * unit, int damage, int how)
{
    if (!Bar_Covers(unit))
        return damage;

    return how == HARM_PRICE ? Price(damage) : Bar_Shows(unit, damage, FALSE);
}

int Bar_TakesHarm(struct Unit * unit, int damage, int how)
{
    int costs;

    if (how == HARM_PRICE)
        return Price(damage);

    costs = Bar_Takes(unit, damage, FALSE);

    if (costs < gCrowd.roar || !Relic_SavesTeam(TRUE))
        return costs;

    News_Say(unit, MSG_VERDICT_SAVED, 0);
    return 0;
}

void Bar_Drains(int points)
{
    sTurnMatters = FALSE;

    if (points >= gCrowd.roar)
    {
        sTurnMatters = TRUE;

        if (Relic_SavesTeam(TRUE))
        {
            News_Say(NULL, MSG_BAR_TURN_SAVED, 0);
            return;
        }
    }

    Crowd_Cheer(-points);
}

bool Bar_TurnMatters(void)
{
    bool matters = sTurnMatters;

    sTurnMatters = FALSE;
    return matters;
}

/* Behind everyone else who keeps somebody up. The blow costs nothing then, for 1 left would only last until the next
   turn. */
void Bar_LastChance(struct Blow * blow)
{
    if (!Bar_Covers(&blow->to->unit) || (blow->endures && !Rules_HasEndured(blow->to, blow->endures)))
        return;

    if (Fighter_Of(&blow->from->unit)->owes && !Rules_HasEndured(blow->to, ENDURES_OWED))
        blow->endures = ENDURES_OWED;
    else if (Relic_SavesTeam(FALSE))
        blow->endures = ENDURES_SAVED;
}

void Bar_SeesStrike(struct Strike * strike)
{
    if (strike->endured == ENDURES_OWED)
    {
        Fighter_Of(strike->from)->owes = FALSE;
        News_Say(strike->from, MSG_BAR_OWED, 0);
    }

    if (strike->endured == ENDURES_SAVED && Relic_SavesTeam(TRUE))
        News_Say(strike->to, MSG_VERDICT_SAVED, 0);

    /* a weapon that drinks */
    if (strike->damage != 0 && GetItemWeaponEffect(strike->item) == WPN_EFFECT_HPDRAIN)
        Bar_Guard(strike->from);
}

/* ---------------------------------------------------------------- what is paid */

/* Whoever puts all but one on one spell would lose the run to any answer. So there is none. */
void Bar_Answer(struct Answer * answer)
{
    if (gArms.allIn && Bar_Covers(&answer->by->unit) && ITEM_INDEX(answer->by->weaponBefore) == ITEM_LIGHT_IVALDI)
        answer->no = TRUE;
}

/* ---------------------------------------------------------------- guards */

void Bar_Guard(struct Unit * unit)
{
    if (Bar_Covers(unit))
        gBar.guards |= 1 << Build_Place(unit);
}

bool Bar_IsGuarded(struct Unit * unit)
{
    return Bar_Covers(unit) && (gBar.guards >> Build_Place(unit) & 1);
}

u8 Bar_Guards(void)
{
    return gBar.guards;
}

void Bar_SetGuards(u8 guards)
{
    gBar.guards = guards;
}

bool Can_BeMended(struct Unit * unit)
{
    return Bar_Covers(unit) ? !Bar_IsGuarded(unit) : unit->curHP < unit->maxHP;
}

/* All the game's healing comes through these two: staves, items, and what our own rules give. */
void Bar_AddHealth(struct Unit * unit, int amount)
{
    if (amount > 0 && Bar_Covers(unit))
        Bar_Guard(unit);
    else
        Old_AddUnitHp(unit, amount);
}

/* Whom a staff can heal, near or far */
void Bar_ListHeal(struct Unit * unit)
{
    if (!Bar_Covers(unit) || UNIT_FACTION(gSubjectUnit) != FACTION_BLUE)
        Old_TryAddUnitToHealTargetList(unit);
    else if (!(unit->state & US_RESCUED) && Can_BeMended(unit))
        AddTarget(unit->xPos, unit->yPos, unit->index, 0);
}

/* Only the Elixir does this in a bout. It is worth more than a Vulnerary, so there is a sip for everyone. */
void Bar_SetHealth(struct Unit * unit, int value)
{
    int i;

    if (!Bar_Covers(unit) || value < unit->curHP)
    {
        Old_SetUnitHp(unit, value);
        return;
    }

    for (i = 0; i < TEAM_MOST; i++)
        if (Build_IsUp(Build_At(i)))
            Bar_Guard(Build_At(i));
}

/* ---------------------------------------------------------------- on the screen */

/* A small shield, eight dots a row with the leftmost lowest. It stands where the graves do in the other houses, and in
   this one there are none. */
static CONST_DATA u32 sShield[8] = {
    0xFFFFFFFF, 0xFEE77EEF, 0xFEE77EEF, 0xF777777F,
    0xF777777F, 0xFEE77EEF, 0x0FE77EF0, 0x00FFFF00,
};

void Bar_PutMarks(void)
{
    bool any = FALSE;
    int i;

    if (!gBar.on || !gCrowd.watching)
        return;

    for (i = 0; i < TEAM_MOST; i++)
    {
        struct Unit * unit = Build_At(i);
        int x, y;

        if (unit == NULL || !Bar_IsGuarded(unit) || !Build_IsUp(unit) || (unit->state & US_HIDDEN)
            || GetUnitSpriteHideFlag(unit) != 0)
            continue;

        x = unit->xPos * 16 - gBmSt.camera.x;
        y = unit->yPos * 16 - gBmSt.camera.y;

        if (x < -16 || x > DISPLAY_WIDTH || y < -16 || y > DISPLAY_HEIGHT)
            continue;

        CallARM_PushToSecondaryOAM(OAM1_X(0x200 + x + 8), OAM0_Y(0x100 + y + 8), gObject_8x8,
            OAM2_CHR(GRAVE_TILE) | OAM2_LAYER(2));
        any = TRUE;
    }

    if (any) /* each frame, because battles draw over it */
        RegisterDataMove(sShield, OBJ_CHR_ADDR(GRAVE_TILE), CHR_SIZE);
}

static CONST_DATA struct PopupInstruction sPopupLost[] = {
    POPUP_SOUND(SONG_5C),
    POPUP_COLOR(TEXT_COLOR_SYSTEM_WHITE),
    POPUP_MSG(MSG_BAR_LOST),
    POPUP_END
};

void Bar_SaysLost(ProcPtr proc)
{
    if (Bar_IsEmpty())
        NewPopup_Simple(sPopupLost, LOST_FRAMES, 0, proc);
}
