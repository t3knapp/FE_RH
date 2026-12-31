/* The shop. The basics are there at every rest and never run out. Before a big bout it is bigger, and mends.
   docs/arena/RUN.md, Money */

#include "rest.h"
#include "consumables.h"
#include "builds.h"
#include "chants.h"
#include "gear.h"
#include "page.h"
#include "quarters.h"
#include "run.h"
#include "bmitem.h"
#include "bmusemind.h"
#include "bmmind.h"
#include "fontgrp.h"
#include "spellassoc.h"

#define STOCK ARRAY_COUNT(gRest.stock)

/* The one after the bout that was won */
static int NextBout(void)
{
    return gRest.after + 1;
}

static bool IsBigger(void)
{
    return IS_BIG(NextBout());
}

static void LayOut(void)
{
    int i;

    if (!IsBigger() || gRest.stockFor == NextBout())
        return;

    gRest.stockFor = NextBout();
    Rest_Dice(ROLL_SHOP, 0);

    for (i = 0; i < STOCK - 1; i++)
        gRest.stock[i] = Gear_RollStock(Gear_RollTier(gRest.after), gRest.stock, i);
    gRest.stock[i] = Kit_Roll(Gear_RollTier(gRest.after), NULL, 0);

    Run_Save();
}

/* ---------------------------------------------------------------- buying */

static CONST_DATA u8 sBasics[] = {
    ITEM_VULNERARY, ITEM_SWORD_STEEL, ITEM_LANCE_STEEL, ITEM_AXE_STEEL, ITEM_BOW_STEEL,
    ITEM_ANIMA_FIRE, ITEM_LIGHT_LIGHTNING, ITEM_DARK_FLUX, ITEM_STAFF_HEAL,
};

/* What the row-th thing for sale is. slot is its place in the stock, or -1 for a basic. */
static int ForSale(int row, int * slot)
{
    int i;

    for (i = 0; i < STOCK; i++)
        if (gRest.stock[i] != 0 && row-- == 0)
        {
            *slot = i;
            return gRest.stock[i];
        }

    *slot = -1;
    return MakeNewItem(sBasics[row]);
}

static int Buy_Count(void)
{
    int i, count = ARRAY_COUNT(sBasics);

    for (i = 0; i < STOCK; i++)
        if (gRest.stock[i] != 0)
            count++;

    return count;
}

static bool CanPay(int price)
{
    return price <= gRun.coins;
}

static void Buy_Row(int row)
{
    int slot, item = ForSale(row, &slot);
    int price = Gear_Price(item);

    SayColor(CanPay(price) ? TEXT_COLOR_SYSTEM_WHITE : TEXT_COLOR_SYSTEM_GRAY);
    SayItem(item);
    SayPrice(price);
}

static void Buy_About(int row)
{
    int slot;

    Gear_Describe(ForSale(row, &slot));
}

/* Who can use it. Nobody is worth knowing too. */
static void Buy_Beside(int row)
{
    int slot;

    Gear_SayUsers(ForSale(row, &slot));
}

SCRATCH_DATA static s8 sBuying = 0; /* the slot of the stock, or -1 */

/* What was bought leaves the stock when its page is back. */
static bool Buy_IsOver(void)
{
    if (sBuying >= 0 && Gear_WasBought())
    {
        gRest.stock[sBuying] = 0;
        Run_Save();
    }
    sBuying = -1;

    return FALSE;
}

static int Buy_Pick(ProcPtr proc, int row)
{
    int slot, item = ForSale(row, &slot);

    if (!CanPay(Gear_Price(item)))
        return PAGE_REFUSES;

    sBuying = slot;
    Gear_Buy(item, Gear_Price(item), proc);
    return PAGE_STAYS;
}

static CONST_DATA struct Page sPageBuy = {
    .title = MSG_SHOP_BUY,
    .side = TRUE,
    .count = Buy_Count,
    .row = Buy_Row,
    .about = Buy_About,
    .beside = Buy_Beside,
    .pick = Buy_Pick,
    .back = Page_CloseAlways,
    .isOver = Buy_IsOver,
};

/* ---------------------------------------------------------------- mending */

static int Mend_Count(void)
{
    return Gear_WornCount();
}

/* The first one at each shop is free with a grindstone */
static bool IsFree(void)
{
    return Quarters_Are(QUARTERS_GRINDSTONE) && gQuarters.mendedAt != gRest.after;
}

static void Mend_Row(int row)
{
    int price = IsFree() ? 0 : Gear_MendPrice(*Gear_Worn(row));

    SayColor(CanPay(price) ? TEXT_COLOR_SYSTEM_WHITE : TEXT_COLOR_SYSTEM_GRAY);
    SayItem(*Gear_Worn(row));
    SayAt(96);
    SayNumber(GetItemUses(*Gear_Worn(row)));
    Say(MSG_GEAR_OF);
    SayNumber(GetItemMaxUses(*Gear_Worn(row)));
    SayPrice(price);
}

/* The last line says whose it is. */
static void Mend_About(int row)
{
    struct Unit * unit = Gear_WornBy(row);

    Gear_Describe(*Gear_Worn(row));
    SayLine(2);

    if (unit == NULL)
    {
        Say(MSG_MEND_ON_RACK);
        return;
    }

    SayName(unit);
    Say(MSG_MEND_HAS_IT);
}

static int Mend_Pick(ProcPtr proc, int row)
{
    int price = IsFree() ? 0 : Gear_MendPrice(*Gear_Worn(row));

    if (!CanPay(price))
        return PAGE_REFUSES;

    gRun.coins -= price;
    gQuarters.mendedAt = gRest.after;
    *Gear_Worn(row) = MakeNewItem(ITEM_INDEX(*Gear_Worn(row)));
    Run_Save();
    return PAGE_STAYS;
}

static bool Mend_IsOver(void)
{
    return Gear_WornCount() == 0;
}

static CONST_DATA struct Page sPageMend = {
    .title = MSG_SHOP_MEND,
    .tall = TRUE,
    .count = Mend_Count,
    .row = Mend_Row,
    .about = Mend_About,
    .pick = Mend_Pick,
    .back = Page_CloseAlways,
    .isOver = Mend_IsOver,
};

/* ---------------------------------------------------------------- somebody has nothing to fight with */

static int Bare_Count(void)
{
    return 2;
}

static void Bare_Row(int row)
{
    Say(row == 0 ? MSG_BARE_BACK : MSG_BARE_GO);
}

static void Bare_About(int row)
{
    SayName(Gear_BareHanded());
    Say(MSG_BARE_HELP);
    SayLine(1);
    Say(row == 0 ? MSG_BARE_BACK_HELP : MSG_BARE_GO_HELP);
}

SCRATCH_DATA static u8 sGoesOn = 0;

static int Bare_Pick(ProcPtr proc, int row)
{
    sGoesOn = row == 1;
    return PAGE_CLOSES;
}

static CONST_DATA struct Page sPageBare = {
    .title = MSG_BARE_TITLE,
    .count = Bare_Count,
    .row = Bare_Row,
    .about = Bare_About,
    .pick = Bare_Pick,
    .back = Page_CloseAlways,
};

/* ---------------------------------------------------------------- the shop's own page */

enum
{
    BUY,
    SORT,
    TEAM,
    GO_ON,
    MEND,
    CHANTS_ROW,
};

static int Shop_What(int row)
{
    static CONST_DATA u8 rows[] = { BUY, SORT, TEAM, GO_ON };
    static CONST_DATA u8 bigger[] = { BUY, MEND, CHANTS_ROW, SORT, TEAM, GO_ON };

    return IsBigger() ? bigger[row] : rows[row];
}

static int Shop_Count(void)
{
    return IsBigger() ? 6 : 4;
}

static void Shop_Row(int row)
{
    static CONST_DATA u16 names[] = { MSG_SHOP_BUY, MSG_SORT_TITLE, MSG_TEAM_TITLE, MSG_SHOP_GO_ON, MSG_SHOP_MEND,
        MSG_CHANTS_TITLE };

    if ((Shop_What(row) == MEND && Gear_WornCount() == 0) || (Shop_What(row) == SORT && !Gear_HasAny())
        || (Shop_What(row) == CHANTS_ROW && !Chants_ForSale()))
        SayColor(TEXT_COLOR_SYSTEM_GRAY);

    Say(names[Shop_What(row)]);
}

static void Shop_About(int row)
{
    switch (Shop_What(row))
    {
    case BUY:
        Say(IsBigger() ? MSG_SHOP_BUY_BIGGER : MSG_SHOP_BUY_HELP);
        break;
    case SORT:
        Say(Gear_HasAny() ? MSG_SHOP_SORT_HELP : MSG_SHOP_SORT_NONE);
        break;
    case MEND:
        Say(Gear_WornCount() != 0 ? MSG_SHOP_MEND_HELP : MSG_SHOP_MEND_NONE);
        break;
    case TEAM:
        Say(MSG_TEAM_SHOP_HELP);
        break;
    case CHANTS_ROW:
        Say(Chants_ForSale() ? MSG_CHANT_SHOP_HELP : MSG_CHANT_SHOP_NONE);
        break;
    case GO_ON:
        Say(MSG_SHOP_GO_ON_HELP);
        break;
    }
}

static bool Shop_IsOver(void)
{
    if (sGoesOn)
    {
        Gear_ArmTheBareHanded();
        Run_Save();
    }

    return sGoesOn;
}

static int Shop_Pick(ProcPtr proc, int row)
{
    switch (Shop_What(row))
    {
    case BUY:
        sBuying = -1;
        Page_Open(&sPageBuy, proc);
        break;

    case SORT:
        if (!Gear_HasAny())
            return PAGE_REFUSES;
        Gear_Sort(proc);
        break;

    case MEND:
        if (Gear_WornCount() == 0)
            return PAGE_REFUSES;
        Page_Open(&sPageMend, proc);
        break;

    case TEAM:
        Team_Open(proc);
        break;

    case CHANTS_ROW:
        if (!Chants_ForSale())
            return PAGE_REFUSES;
        Chants_Shop(proc);
        break;

    case GO_ON:
        /* With no coins for steel there is nothing to ask: they get a training weapon */
        if (Gear_BareHanded() != NULL && CanPay(PRICE_COMMON))
            Page_Open(&sPageBare, proc);
        else
            sGoesOn = TRUE;
        break;
    }

    return PAGE_STAYS;
}

static int Shop_Back(ProcPtr proc)
{
    return PAGE_REFUSES;
}

static CONST_DATA struct Page sPageShop = {
    .title = MSG_SHOP_TITLE,
    .count = Shop_Count,
    .row = Shop_Row,
    .about = Shop_About,
    .pick = Shop_Pick,
    .back = Shop_Back,
    .isOver = Shop_IsOver,
    .lessons = AT_SHOP,
};

static void OpenShop(ProcPtr parent)
{
    LayOut();
    sGoesOn = FALSE;
    Page_Open(&sPageShop, parent);
}

/* Switched off while someone had a weapon too many, it is asked about first. */
static CONST_DATA struct ProcCmd sProc_Shop[] = {
    PROC_CALL(Gear_GivePending),
    PROC_YIELD,
    PROC_CALL(OpenShop),
    PROC_YIELD,
    PROC_END,
};

void Shop_Open(ProcPtr parent)
{
    Rest_Look();
    Proc_StartBlocking(sProc_Shop, parent);
}

/* ---------------------------------------------------------------- what the items do in a fight */

void Old_ExecVulneraryItem(ProcPtr proc, int amount);
struct SpellAssoc * Old_GetSpellAssocStructPtr(u16 item);
s16 Old_GetSpellAnimId(u16 job, u16 item);

/* A Vulnerary heals a third of whoever drinks it, not a fixed amount. */
void Shop_Vulnerary(ProcPtr proc, int amount)
{
    struct Unit * unit = GetUnit(gActionData.subjectIndex);

    if (ITEM_INDEX(unit->items[gActionData.itemSlotIndex]) == ITEM_VULNERARY)
        amount = A_Third(GetUnitMaxHp(unit));

    Old_ExecVulneraryItem(proc, amount);
}

/* The original knows no look for kinds of our own. They borrow one: look in tables/. */
static int LooksLike(int item)
{
    int i;

    for (i = 0; gItemLooks[i][0] != 0; i++)
        if (ITEM_INDEX(item) == gItemLooks[i][0])
            return gItemLooks[i][1];

    return item;
}

/* on the map */
struct SpellAssoc * Shop_MapLook(u16 item)
{
    return Old_GetSpellAssocStructPtr(LooksLike(item));
}

/* and in a battle scene */
s16 Shop_BattleLook(u16 job, u16 item)
{
    return Old_GetSpellAnimId(job, LooksLike(item));
}
