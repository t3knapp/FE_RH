/* Patrons and their deals (patrons.h). */

#include "patrons.h"
#include "beasts.h"
#include "builds.h"
#include "classes.h"
#include "consumables.h"
#include "crowd.h"
#include "crowdpleaser.h"
#include "floor.h"
#include "gear.h"
#include "moving.h"
#include "page.h"
#include "powers.h"
#include "quarters.h"
#include "rest.h"
#include "road.h"
#include "unlocks.h"
#include "bm.h"
#include "bmitem.h"
#include "bmmap.h"
#include "bmudisp.h"
#include "bmunit.h"
#include "fontgrp.h"
#include "uimenu.h"

#define COMES_IN 3 /* two times out of so many somebody comes, if they fit */
#define PRIZE_DICE 1 /* the use of ROLL_PATRON that rolls items. 0 and the numbers of bouts are without a rest */
#define LOOSE_TURNS 15 /* as many as the game can count */

RUN_DATA struct Deal gDeal = { 0 };

enum
{
    PAID_NOT,
    PAID,
    PAID_COINS, /* the last three are what the Merchant took */
    PAID_WEAPON,
    PAID_LAST,
    PAID_NOTHING,
};

struct Patron
{
    u16 name, face;
    u16 says;
    u16 goal, goalAbout;
    u16 prize, prizeAbout; /* 0 for an item, and for coins */
    u16 cost, costAbout;
};

static CONST_DATA struct Patron sPatrons[PATRONS] = {
    [PATRON_MERCHANT] = { MSG_PATRON_MERCHANT, FACE_WINE_MERCHANT, MSG_MERCHANT_SAYS, MSG_MERCHANT_GOAL, MSG_MERCHANT_GOAL_ABOUT, 0,
        MSG_MERCHANT_PRIZE_ABOUT, MSG_MERCHANT_COST, MSG_MERCHANT_COST_ABOUT },
    [PATRON_GENERAL] = { MSG_PATRON_GENERAL, FACE_OLD_GENERAL, MSG_GENERAL_SAYS, MSG_GENERAL_GOAL, MSG_GENERAL_GOAL_ABOUT, 0, 0,
        MSG_GENERAL_COST, MSG_GENERAL_COST_ABOUT },
    [PATRON_WIDOW] = { MSG_PATRON_WIDOW, FACE_WIDOW, MSG_WIDOW_SAYS, MSG_WIDOW_GOAL, MSG_WIDOW_GOAL_ABOUT, 0, 0,
        MSG_WIDOW_COST, MSG_WIDOW_COST_ABOUT },
    [PATRON_PHYSICIAN] = { MSG_PATRON_PHYSICIAN, FACE_PHYSICIAN, MSG_PHYSICIAN_SAYS, MSG_PHYSICIAN_GOAL, MSG_PHYSICIAN_GOAL_ABOUT,
        MSG_PHYSICIAN_PRIZE, MSG_PHYSICIAN_PRIZE_ABOUT, MSG_PHYSICIAN_COST, MSG_PHYSICIAN_COST_ABOUT },
    [PATRON_GAMBLER] = { MSG_PATRON_GAMBLER, FACE_GAMBLER, MSG_GAMBLER_SAYS, MSG_GAMBLER_GOAL, MSG_GAMBLER_GOAL_ABOUT,
        MSG_GAMBLER_PRIZE, MSG_GAMBLER_PRIZE_ABOUT, MSG_GAMBLER_COST, MSG_GAMBLER_COST_ABOUT },
    [PATRON_TRADER] = { MSG_PATRON_TRADER, FACE_ANIMAL_TRADER, MSG_TRADER_SAYS, MSG_TRADER_GOAL, MSG_TRADER_GOAL_ABOUT,
        MSG_TRADER_PRIZE, MSG_TRADER_PRIZE_ABOUT, MSG_TRADER_COST, MSG_TRADER_COST_ABOUT },
    [PATRON_CENSOR] = { MSG_PATRON_CENSOR, FACE_CENSOR, MSG_CENSOR_SAYS, MSG_CENSOR_GOAL, MSG_CENSOR_GOAL_ABOUT, 0, 0,
        MSG_CENSOR_COST, MSG_CENSOR_COST_ABOUT },
};

/* ---------------------------------------------------------------- who comes */

/* Where nobody falls and the roar is everyone's health, two of them have nothing to ask for. */
static bool FitsTheHouse(int patron)
{
    return !Bar_IsHouse() || (patron != PATRON_PHYSICIAN && patron != PATRON_CENSOR);
}

/* The run's three, in an order that never changes */
static void RunsPatrons(u8 * patrons)
{
    struct Dice dice;
    u8 all[PATRONS - 1];
    int i, count = 0;

    for (i = 0; i < PATRONS - 1; i++)
        all[i] = PATRON_NONE + 1 + i;

    Dice_Start(&dice, ROLL_PATRON, 0);
    Dice_Shuffle(&dice, all, PATRONS - 1);

    for (i = 0; count < PATRONS_A_RUN; i++)
        if (FitsTheHouse(all[i]))
            patrons[count++] = all[i];
}

/* Where a patron stands in gDeal.known */
static int KnownAs(int patron)
{
    u8 patrons[PATRONS_A_RUN];
    int i;

    RunsPatrons(patrons);

    for (i = 0; i < PATRONS_A_RUN - 1 && patrons[i] != patron; i++)
        ;

    return i;
}

/* Nobody can be spared where nobody leads, as at the Beast Pit. */
static bool HasCaptain(void)
{
    struct Muster muster;
    int i;

    Road_Muster(&muster, gRun.won + 1, gRun.stop);

    for (i = 0; i < muster.count; i++)
        if (GetCharacterData(muster.rivals[i].person)->attributes & CA_BOSS)
            return TRUE;

    return FALSE;
}

static bool FitsTheBout(int patron)
{
    switch (patron)
    {
    case PATRON_WIDOW:
        return HasCaptain();

    case PATRON_GENERAL:
        return gRun.size > 1;

    case PATRON_GAMBLER:
    case PATRON_TRADER:
        return !IS_BIG(gRun.won + 1);

    default:
        return TRUE;
    }
}

int Patron_Comes(void)
{
    struct Dice dice;
    u8 patrons[PATRONS_A_RUN];
    u8 order[PATRONS_A_RUN];
    int i;

    if (Unlock_IsFirstRun() || gRun.won == 0 || gRun.won + 1 >= BOUTS)
        return PATRON_NONE;

    Dice_Start(&dice, ROLL_PATRON, gRun.won + 1);

    if (Dice_Roll(&dice, COMES_IN) == 0)
        return PATRON_NONE;

    for (i = 0; i < PATRONS_A_RUN; i++)
        order[i] = i;

    Dice_Shuffle(&dice, order, PATRONS_A_RUN);
    RunsPatrons(patrons);

    for (i = 0; i < PATRONS_A_RUN; i++)
        if (gDeal.known[order[i]] != KNOWN_GONE && FitsTheBout(patrons[order[i]]))
            return patrons[order[i]];

    return PATRON_NONE;
}

/* ---------------------------------------------------------------- the offer */

static bool PaysItem(int patron)
{
    return patron == PATRON_GENERAL || patron == PATRON_WIDOW || patron == PATRON_CENSOR;
}

/* Coins on top of the prize, for an old friend */
static int Extra(void)
{
    int known = gDeal.known[KnownAs(gDeal.patron)];

    /* Once it is over, this promise counts already */
    if (gDeal.state == DEAL_KEPT)
        known--;

    return known >= OLD_FRIENDS && known != KNOWN_GONE ? OLD_FRIENDS_PAY : 0;
}

static void SayBoth(int message)
{
    Say(message);
    SayLine(1);
    SaySecond(message);
}

static void SayCoins(int coins)
{
    SayNumber(coins);
    Say(MSG_PATRON_COINS);
}

static void SayPrize(void)
{
    if (gDeal.patron == PATRON_MERCHANT)
    {
        SayCoins(WINE_PAYS + Extra());
        return;
    }

    if (PaysItem(gDeal.patron))
        Gear_SayInItsColor(gDeal.prize);
    else
        Say(sPatrons[gDeal.patron].prize);

    if (Extra() != 0)
    {
        SayColor(TEXT_COLOR_SYSTEM_WHITE);
        Say(MSG_PATRON_AND);
        SayCoins(Extra());
    }
}

enum
{
    GOAL,
    PRIZE,
    COST,
    TERMS,
    TAKE = TERMS,
    LEAVE,
    ROWS,
};

static void Offer_Title(void)
{
    Say(sPatrons[gDeal.patron].name);
}

static int Offer_Count(void)
{
    return ROWS;
}

static void Offer_Row(int row)
{
    const struct Patron * patron = &sPatrons[gDeal.patron];

    switch (row)
    {
    case GOAL:
        Say(patron->goal);
        break;

    case PRIZE:
        Say(MSG_PATRON_PRIZE);
        SayPrize();
        break;

    case COST:
        Say(patron->cost);
        break;

    default:
        SayColor(TEXT_COLOR_SYSTEM_GOLD);
        Say(row == TAKE ? MSG_PATRON_TAKE : MSG_PATRON_LEAVE);
        break;
    }
}

static void Offer_About(int row)
{
    const struct Patron * patron = &sPatrons[gDeal.patron];

    switch (row)
    {
    case GOAL:
        SayBoth(patron->goalAbout);
        break;

    case PRIZE:
        if (PaysItem(gDeal.patron))
            Gear_Describe(gDeal.prize);
        else
            SayBoth(patron->prizeAbout);
        break;

    case COST:
        SayBoth(patron->costAbout);
        break;

    case TAKE:
        SayBoth(MSG_PATRON_LET_DOWN);
        break;

    case LEAVE:
        SayBoth(patron->says);
        break;
    }
}

static int Offer_Face(void)
{
    return sPatrons[gDeal.patron].face;
}

static int Offer_Back(ProcPtr proc)
{
    gDeal.state = DEAL_DECLINED;
    Run_Save();
    return PAGE_CLOSES;
}

static int Offer_Pick(ProcPtr proc, int row)
{
    if (row < TERMS)
        return PAGE_REFUSES;

    if (row == LEAVE)
        return Offer_Back(proc);

    gDeal.state = DEAL_TAKEN;
    Run_Save();
    return PAGE_CLOSES;
}

static CONST_DATA struct Page sPageOffer = {
    .sayTitle = Offer_Title,
    .face = Offer_Face,
    .count = Offer_Count,
    .row = Offer_Row,
    .about = Offer_About,
    .pick = Offer_Pick,
    .back = Offer_Back,
    .lessons = AT_PATRON,
};

/* Nothing is saved before the player answers. So the dice bring the same offer again. */
static void Patron_Offers(ProcPtr proc)
{
    int patron;

    if (gDeal.state != DEAL_NONE)
        return;

    patron = Patron_Comes();

    if (patron == PATRON_NONE)
        return;

    gDeal.patron = patron;
    gDeal.prize = 0;

    Rest_Look();
    Rest_Dice(ROLL_PATRON, PRIZE_DICE);

    if (patron == PATRON_WIDOW)
        gDeal.prize = Gear_RollWeapon(TIER_RARE, NULL, NULL, 0);
    else if (PaysItem(patron))
        gDeal.prize = Kit_RollCharm(NULL, 0);

    if (PaysItem(patron) && gDeal.prize == 0) /* nothing that the team has a use for */
        return;

    Page_StartAt(LEAVE);
    Page_Open(&sPageOffer, proc);
}

static void Patron_AsksWhoSitsOut(ProcPtr proc)
{
    int fighting = gRun.size < FIGHT_MOST ? gRun.size : FIGHT_MOST;

    if (gDeal.state == DEAL_TAKEN && gDeal.patron == PATRON_GENERAL)
        fighting--;

    Bench_Ask(fighting, proc);
}

static CONST_DATA struct ProcCmd sProc_Patron[] = {
    PROC_CALL(Patron_Offers),
    PROC_YIELD,
    PROC_CALL(Patron_AsksWhoSitsOut),
    PROC_YIELD,
    PROC_END,
};

void Patron_Open(ProcPtr proc)
{
    Proc_StartBlocking(sProc_Patron, proc);
}

void Patron_Forget(void)
{
    gDeal.patron = PATRON_NONE;
    gDeal.state = DEAL_NONE;
    gDeal.slips = 0;
    gDeal.prize = 0;
    gDeal.paid = PAID_NOT;
    gQuarters.benched = 0;
}

/* ---------------------------------------------------------------- in the bout */

static bool IsInBout(void)
{
    return gRun.step == STEP_FIGHT && gBout.fight == FIGHT_OF_RUN;
}

bool Deal_IsOn(int patron)
{
    return gDeal.patron == patron && gDeal.state == DEAL_TAKEN && IsInBout();
}

/* Only once the deal is taken. So the road showed the team without them. */
void Patron_AddsRival(struct Muster * muster)
{
    if (gDeal.patron != PATRON_GAMBLER || gDeal.state != DEAL_TAKEN || muster->bout != gRun.won + 1
        || muster->place != gRun.stop || muster->count >= MUSTER_MOST)
        return;

    Road_MakeOneMore(&muster->rivals[muster->count], muster->bout, FALSE);
    muster->count++;
}

void Patron_BoutBegins(void)
{
    if (gBout.fight != FIGHT_OF_RUN || !(gDeal.later & LATER_COLD_CROWD))
        return;

    gDeal.later &= ~LATER_COLD_CROWD;

    if (!Bar_IsOn() || gCrowd.roar > 1) /* the last one is their life */
        Crowd_Cheer(-1);
}

void Patron_SeesFall(struct Fall * fall)
{
    if (!Deal_IsOn(PATRON_PHYSICIAN) || UNIT_FACTION(fall->unit) != FACTION_BLUE || Is_Risen(fall->unit))
        return;

    gDeal.state = DEAL_BROKEN;
    News_Say(fall->unit, MSG_NEWS_PHYSICIAN, 0);
}

void Patron_SeesSpared(void)
{
    if (!Deal_IsOn(PATRON_WIDOW))
        return;

    gDeal.state = DEAL_BROKEN;
    News_Say(NULL, MSG_NEWS_WIDOW, 0);
}

/* How far the nearest fighter is from here */
static int Distance(int x, int y)
{
    int i, nearest = 0xFF;

    for (i = 1; i < 0xC0; i++)
    {
        struct Unit * unit = GetUnit(i);
        int far;

        if (!UNIT_IS_VALID(unit) || (unit->state & (US_HIDDEN | US_DEAD | US_NOT_DEPLOYED)))
            continue;

        far = ABS(unit->xPos - x) + ABS(unit->yPos - y);

        if (far < nearest)
            nearest = far;
    }

    return nearest;
}

/* It comes where it is furthest from everyone. */
static void Beast_Comes(ProcPtr proc)
{
    struct Spawn spawn;
    struct Unit * unit;
    int x, y, best = 0;

    Road_MakeOneMore(&spawn, gRun.won + 1, TRUE);

    for (y = 0; y < gBmMapSize.y; y++)
        for (x = 0; x < gBmMapSize.x; x++)
            if (Floor_IsOpen(x, y) && Floor_Danger(x, y) == DANGER_NONE && Trap_At(x, y) == TRAP_KIND_NONE
                && Distance(x, y) > best)
            {
                best = Distance(x, y);
                spawn.x = x;
                spawn.y = y;
            }

    gDeal.slips = TRUE;

    if (best == 0)
        return;

    unit = Bout_Spawn(&spawn);

    if (unit == NULL)
        return;

    /* It may have the place of a rival who fell, and none of their troubles */
    CpuFill16(0, Fighter_Of(unit), sizeof(struct Fighter));
    STRUCK(unit) = 0;

    Beast_Arm(unit, CIRCUIT_OF(gRun.won + 1) == 1 ? TIER_COMMON : TIER_UNCOMMON);
    unit->statusIndex = UNIT_STATUS_BERSERK;
    unit->statusDuration = LOOSE_TURNS;

    RefreshEntityBmMaps();
    RefreshUnitSprites();
    EnsureCameraOntoPosition(proc, spawn.x, spawn.y);
    News_Say(NULL, MSG_NEWS_BEAST, 0);
}

s8 Bout_IsWon(void * info);
s8 Bout_IsLost(void * info);

/* What comes down at the end of a round still counts for it, and may win the bout. */
static void RoundIsOver(ProcPtr proc)
{
    if (Bout_IsWon(NULL) || Bout_IsLost(NULL))
        return;

    if (Deal_IsOn(PATRON_TRADER))
        Beast_Comes(proc);
    else
    {
        gDeal.state = DEAL_BROKEN;
        News_Say(NULL, MSG_NEWS_MERCHANT, 0);
    }
}

static CONST_DATA struct ProcCmd sProc_RoundOver[] = {
    PROC_SLEEP(1),
    PROC_WHILE(Floor_IsFalling), /* or the beast could stand where a hole is next */
    PROC_CALL(RoundIsOver),
    PROC_YIELD,
    PROC_CALL(News_Show),
    PROC_YIELD,
    PROC_END,
};

/* The rivals have gone, and our next turn is still to be counted. */
void Patron_RoundOver(ProcPtr proc)
{
    int turn = gPlaySt.chapterTurnNumber;

    if ((Deal_IsOn(PATRON_TRADER) && !gDeal.slips && turn == BEAST_COMES - 1)
        || (Deal_IsOn(PATRON_MERCHANT) && turn == WINE_TURNS))
        Proc_StartBlocking(sProc_RoundOver, proc);
}

/* ---------------------------------------------------------------- the end of it */

/* The bout just won. What was promised holds until its last moment. */
static bool WasKept(void)
{
    switch (gDeal.patron)
    {
    case PATRON_MERCHANT:
        return gPlaySt.chapterTurnNumber <= WINE_TURNS;

    case PATRON_CENSOR:
        return gCrowd.roar < QUIET_ROAR;

    default:
        return TRUE;
    }
}

void Patron_BoutWon(void)
{
    u8 * known = &gDeal.known[KnownAs(gDeal.patron)];

    if (gDeal.state != DEAL_TAKEN && gDeal.state != DEAL_BROKEN)
        return;

    if (gDeal.state == DEAL_TAKEN)
        gDeal.state = WasKept() ? DEAL_KEPT : DEAL_BROKEN;

    if (gDeal.state == DEAL_BROKEN)
        *known = KNOWN_GONE;
    else
        ++*known;

    if (gDeal.patron == PATRON_GAMBLER)
        gDeal.prize = Rest_WinPays();
}

/* Out of the team's hands or off the rack, or 0. No relic, and nothing that costs nothing */
static int TakeDearestWeapon(void)
{
    struct Unit * from = NULL;
    int i, j, slot = -1, best = 0, item = 0;

    for (i = 0; i < Team_Size(); i++)
        for (j = 0; j < UNIT_ITEM_COUNT; j++)
            if (Gear_IsForSale(Team_Get(i)->items[j]) && Gear_Price(Team_Get(i)->items[j]) > best)
            {
                from = Team_Get(i);
                slot = j;
                item = from->items[j];
                best = Gear_Price(item);
            }

    for (i = 0; i < RACK_SIZE; i++)
        if (Gear_IsForSale(gRun.rack[i]) && Gear_Price(gRun.rack[i]) > best)
        {
            from = NULL;
            slot = i;
            item = gRun.rack[i];
            best = Gear_Price(item);
        }

    if (item == 0)
        return 0;

    if (from != NULL)
        UnitRemoveItem(from, slot);
    else
        Rack_Remove(slot);

    return item;
}

static int Merchant_Takes(void)
{
    if (gRun.coins >= WINE_COSTS)
    {
        gRun.coins -= WINE_COSTS;
        return PAID_COINS;
    }

    gDeal.prize = TakeDearestWeapon();

    if (gDeal.prize != 0)
        return PAID_WEAPON;

    if (gRun.coins == 0)
        return PAID_NOTHING;

    gRun.coins = 0;
    return PAID_LAST;
}

/* It waits with whatever else was won. */
static void Hand(int item)
{
    int i;

    for (i = 0; i < ARRAY_COUNT(gRest.pending); i++)
        if (gRest.pending[i] == 0)
        {
            gRest.pending[i] = item;
            return;
        }

    Gear_Keep(item);
}

static int Settle(void)
{
    if (gDeal.state == DEAL_BROKEN)
    {
        if (gDeal.patron == PATRON_MERCHANT)
            return Merchant_Takes();
        if (gDeal.patron == PATRON_WIDOW)
            gDeal.later |= LATER_COLD_CROWD;
        return PAID;
    }

    gRun.coins += Extra();

    switch (gDeal.patron)
    {
    case PATRON_MERCHANT:
        gRun.coins += WINE_PAYS;
        break;

    case PATRON_PHYSICIAN:
        Rest_PatchUp();
        break;

    case PATRON_GAMBLER:
        gRun.coins += gDeal.prize;
        break;

    case PATRON_TRADER:
        gDeal.later |= LATER_FOUR;
        break;

    default:
        Hand(gDeal.prize);
        break;
    }

    return PAID;
}

static int Outcome_Count(void)
{
    return 3;
}

static void SayLoss(void)
{
    static CONST_DATA u16 losses[] = {
        [PAID_COINS] = MSG_MERCHANT_TOOK_COINS,
        [PAID_WEAPON] = MSG_MERCHANT_TOOK,
        [PAID_LAST] = MSG_MERCHANT_TOOK_LAST,
        [PAID_NOTHING] = MSG_MERCHANT_TOOK_NOTHING,
    };

    switch (gDeal.patron)
    {
    case PATRON_MERCHANT:
        Say(losses[gDeal.paid]);
        if (gDeal.paid == PAID_WEAPON)
            Gear_SayInItsColor(gDeal.prize);
        break;

    case PATRON_WIDOW:
        Say(MSG_WIDOW_TOOK);
        break;

    case PATRON_PHYSICIAN:
        Say(MSG_PHYSICIAN_TOOK);
        break;

    default:
        Say(MSG_CENSOR_TOOK);
        break;
    }
}

static void Outcome_Row(int row)
{
    switch (row)
    {
    case 0:
        SayColor(gDeal.state == DEAL_KEPT ? TEXT_COLOR_SYSTEM_GREEN : TEXT_COLOR_SYSTEM_GRAY);
        Say(gDeal.state == DEAL_KEPT ? MSG_PATRON_KEPT : MSG_PATRON_BROKE);
        break;

    case 1:
        if (gDeal.state == DEAL_KEPT)
        {
            Say(MSG_PATRON_PRIZE);
            if (gDeal.patron == PATRON_GAMBLER)
                SayCoins(gDeal.prize + Extra());
            else
                SayPrize();
        }
        else
            SayLoss();
        break;

    default:
        SayColor(TEXT_COLOR_SYSTEM_GOLD);
        Say(MSG_PATRON_GO_ON);
        break;
    }
}

static void Outcome_About(int row)
{
    Say(gDeal.state == DEAL_KEPT ? MSG_PATRON_REMEMBERS : MSG_PATRON_GONE);
}

static int Outcome_Back(ProcPtr proc)
{
    Gear_GivePending(proc);
    return PAGE_CLOSES;
}

static int Outcome_Pick(ProcPtr proc, int row)
{
    return row == Outcome_Count() - 1 ? Outcome_Back(proc) : PAGE_REFUSES;
}

static CONST_DATA struct Page sPageOutcome = {
    .sayTitle = Offer_Title,
    .face = Offer_Face,
    .count = Outcome_Count,
    .row = Outcome_Row,
    .about = Outcome_About,
    .pick = Outcome_Pick,
    .back = Outcome_Back,
};

void Patron_Pays(ProcPtr proc)
{
    if (gDeal.state != DEAL_KEPT && gDeal.state != DEAL_BROKEN)
        return;

    Rest_Look();

    if (gDeal.paid == PAID_NOT)
    {
        gDeal.paid = Settle();
        Run_Save();
    }

    Page_StartAt(Outcome_Count() - 1);
    Page_Open(&sPageOutcome, proc);
}

bool Deal_ForbidsPatching(void)
{
    return gDeal.patron == PATRON_PHYSICIAN && gDeal.state == DEAL_BROKEN;
}

bool Deal_BringsFourth(void)
{
    return (gDeal.later & LATER_FOUR) != 0;
}

void Deal_FourthCame(void)
{
    gDeal.later &= ~LATER_FOUR;
}

/* ---------------------------------------------------------------- to read it again in the bout */

static int Terms_Count(void)
{
    return TERMS;
}

static void Terms_About(int row)
{
    if (gDeal.state == DEAL_BROKEN)
        Say(MSG_DEAL_BROKEN);
    else
        Offer_About(row);
}

static int Terms_Pick(ProcPtr proc, int row)
{
    return PAGE_REFUSES;
}

static CONST_DATA struct Page sPageTerms = {
    .sayTitle = Offer_Title,
    .face = Offer_Face,
    .count = Terms_Count,
    .row = Offer_Row,
    .about = Terms_About,
    .pick = Terms_Pick,
    .back = Page_CloseAlways,
};

static void Terms_Open(ProcPtr proc)
{
    Page_Open(&sPageTerms, proc);
}

u8 Deal_IsAvailable(const struct MenuItemDef * def, int number)
{
    return IsInBout() && (gDeal.state == DEAL_TAKEN || gDeal.state == DEAL_BROKEN) ? MENU_ENABLED : MENU_NOTSHOWN;
}

u8 Deal_Chosen(struct MenuProc * menu, struct MenuItemProc * item)
{
    return Page_FromMap(Terms_Open);
}
