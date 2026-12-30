/* Handing gear over: who takes it, what makes room for it, and moving it around the team. */

#include "gear.h"
#include "beasts.h"
#include "houses.h"
#include "page.h"
#include "rest.h"
#include "run.h"
#include "bmitem.h"
#include "fontgrp.h"
#include "soundwrapper.h"
#include "constants/songs.h"

/* ---------------------------------------------------------------- what something does */

static void SayStat(int message, int number)
{
    Say(message);
    SayColor(TEXT_COLOR_SYSTEM_BLUE);
    SayNumber(number);
    SayColor(TEXT_COLOR_SYSTEM_WHITE);
}

void Gear_SayRule(int item)
{
    int message = GetItemDescId(item);

    Say(message);
    SayLine(1);
    SaySecond(message);
}

static CONST_DATA u8 sTierColors[] = {
    [TIER_NONE] = TEXT_COLOR_SYSTEM_WHITE,
    [TIER_COMMON] = TEXT_COLOR_SYSTEM_WHITE,
    [TIER_UNCOMMON] = TEXT_COLOR_SYSTEM_GREEN,
    [TIER_RARE] = TEXT_COLOR_SYSTEM_BLUE,
    [TIER_LEGENDARY] = TEXT_COLOR_SYSTEM_GOLD,
    [TIER_RELIC] = COLOR_RELIC,
};

void Gear_SayInItsColor(int item)
{
    SayColor(sTierColors[Gear_TierOf(item)]);
    SayItem(item);
    SayColor(TEXT_COLOR_SYSTEM_WHITE);
}

void Gear_SayUsers(int item)
{
    int i, lines = 0;

    Say(MSG_SHOP_FOR);

    if (Gear_KindOf(item) != GEAR_WEAPON)
    {
        SayLine(1);
        if (gRun.house == HOUSE_BEASTMASTER)
            SayName(Team_Get(0)); /* beasts carry nothing */
        else
            Say(MSG_GEAR_ANYONE);
        return;
    }

    for (i = 0; i < Team_Size(); i++)
        if (Gear_CanUse(Team_Get(i), item))
        {
            SayLine(++lines);
            SayName(Team_Get(i));
        }

    if (lines == 0)
    {
        SayLine(1);
        SayColor(TEXT_COLOR_SYSTEM_GRAY);
        Say(MSG_SHOP_NOBODY);
        lines++;
    }

    if (gRun.house == HOUSE_BEASTMASTER)
    {
        SayLine(++lines);
        SayColor(TEXT_COLOR_SYSTEM_WHITE);
        Say(MSG_FOOD_FOR);
        SayLine(++lines);
        SayColor(TEXT_COLOR_SYSTEM_GREEN);
        Form_Name(Food_Of(item));
        SayColor(TEXT_COLOR_SYSTEM_WHITE);
    }
}

static void SayNumbers(int item)
{
    if (GetItemAttributes(item) & IA_WEAPON)
    {
        SayStat(MSG_GEAR_MIGHT, GetItemMight(item));
        SayStat(MSG_GEAR_HIT, GetItemHit(item));
        SayStat(MSG_GEAR_CRIT, GetItemCrit(item));
        SayStat(MSG_GEAR_RANGE, GetItemMinRange(item));
        if (GetItemMaxRange(item) != GetItemMinRange(item))
        {
            Say(MSG_GEAR_TO);
            SayColor(TEXT_COLOR_SYSTEM_BLUE);
            SayNumber(GetItemMaxRange(item));
            SayColor(TEXT_COLOR_SYSTEM_WHITE);
        }
    }
    else if (ITEM_INDEX(item) == ITEM_VULNERARY)
        Say(MSG_GEAR_VULNERARY);
    else
    {
        Say(GetItemUseDescId(item));
        Say(MSG_GEAR_SPACE);
        SaySecond(GetItemUseDescId(item));
    }
}

void Gear_SayUses(int item)
{
    if (GetItemAttributes(item) & IA_UNBREAKABLE)
        Say(MSG_GEAR_ENDLESS);
    else
    {
        SayStat(MSG_GEAR_USES, GetItemUses(item));
        Say(MSG_GEAR_OF);
        SayNumber(GetItemMaxUses(item));
    }
}

#define USES_AT 180

void Gear_Describe(int item)
{
    int rule = GetItemDescId(item);

    /* a charm never breaks, and any item but the Vulnerary is gone after one use */
    if (Gear_KindOf(item) != GEAR_WEAPON && ITEM_INDEX(item) != ITEM_VULNERARY)
    {
        Gear_SayRule(item);
        return;
    }

    SayNumbers(item);
    SayLine(1);

    if (Gear_KindOf(item) != GEAR_WEAPON || rule < MSG_FIRST)
    {
        Gear_SayUses(item);
        return;
    }

    Say(rule);

    if (!(GetItemAttributes(item) & IA_UNBREAKABLE))
    {
        SayAt(USES_AT);
        SayNumber(GetItemUses(item));
        Say(MSG_GEAR_SLASH);
        SayNumber(GetItemMaxUses(item));
    }
}

/* ---------------------------------------------------------------- who takes it */

/* What is changing hands. Only while its pages are open: what is won stays in gRest.pending until then. */
struct Handing
{
    u16 item;
    u8 price;
    u8 won;      /* it comes from gRest.pending */
    u8 moved;    /* it comes from the team, out of fromSlot of from, or off the rack if from is NULL */
    u8 fromSlot;
    u8 toMember; /* whose hands are full */
    u8 done;
    struct Unit * from;
};

SCRATCH_DATA static struct Handing sHanding = { 0 };

static int RackUsed(void)
{
    int i, used = 0;

    for (i = 0; i < RACK_SIZE; i++)
        if (gRun.rack[i] != 0)
            used++;

    return used;
}

/* A Vulnerary that has been drunk from, which a new one fills up again */
static u16 * Refillable(struct Unit * unit)
{
    int i;

    for (i = 0; i < UNIT_ITEM_COUNT; i++)
        if (ITEM_INDEX(unit->items[i]) == ITEM_VULNERARY)
            return &unit->items[i];

    return NULL;
}

/* What is in the new one goes in, as far as it fits */
static void Refill(u16 * held)
{
    int uses = GetItemUses(*held) + GetItemUses(sHanding.item);

    if (uses > GetItemMaxUses(*held))
        uses = GetItemMaxUses(*held);

    *held = ITEM_INDEX(*held) | uses << 8;
}

enum
{
    FITS,
    REFILLS,
    IS_FULL_ALREADY, /* holds a full Vulnerary */
    NEEDS_ROOM,
    CANT_USE,
    HAS_IT,          /* it is theirs already */
    RACK_FULL,
    EATS,            /* a beast. It is gone at once */
};

static int CanTake(struct Unit * unit)
{
    int kind = Gear_KindOf(sHanding.item);
    u16 * held;

    if (sHanding.moved && unit == sHanding.from)
        return HAS_IT;
    if (Is_Beast(unit) && Beast_CanEat(sHanding.item))
        return EATS;
    if (!Gear_CanUse(unit, sHanding.item))
        return CANT_USE;

    held = Refillable(unit);

    if (ITEM_INDEX(sHanding.item) == ITEM_VULNERARY && held != NULL)
    {
        if (sHanding.moved)
            return NEEDS_ROOM;
        return GetItemUses(*held) < GetItemMaxUses(*held) ? REFILLS : IS_FULL_ALREADY;
    }

    return Gear_Held(unit, kind) < Gear_RoomOf(unit, kind) ? FITS : NEEDS_ROOM;
}

static bool IsMember(int row)
{
    return row < Team_Size();
}

static bool IsRack(int row)
{
    return row == Team_Size();
}

static int RackCanTake(void)
{
    if (sHanding.moved && sHanding.from == NULL)
        return HAS_IT;

    return RackUsed() < RACK_SIZE ? FITS : RACK_FULL;
}

/* It leaves where it was, and is paid for. */
static void LeaveOldPlace(void)
{
    if (sHanding.moved)
    {
        if (sHanding.from != NULL)
            UnitRemoveItem(sHanding.from, sHanding.fromSlot);
        else
            Rack_Remove(sHanding.fromSlot);
    }

    gRun.coins -= sHanding.price;

    if (sHanding.price != 0)
        PlaySoundEffect(SONG_SE_MONEY);
}

/* TRUE if another prize is waiting to be handed out */
static bool NextPending(void)
{
    int i;

    for (i = 0; i < ARRAY_COUNT(gRest.pending) && gRest.pending[i] == 0; i++)
        ;

    /* It isn't saved until it is handed over, so switching off leaves it where it was */
    if (i == ARRAY_COUNT(gRest.pending))
        gRest.pending[0] = Gear_TakeSurplus();

    for (i = 0; i < ARRAY_COUNT(gRest.pending); i++)
    {
        if (gRest.pending[i] != 0)
        {
            sHanding.item = gRest.pending[i];
            sHanding.price = 0;
            sHanding.moved = FALSE;
            sHanding.won = TRUE;
            return TRUE;
        }
    }

    return FALSE;
}

static bool Give_IsOver(void)
{
    return sHanding.done;
}

static int HandedOver(void)
{
    int i;

    if (sHanding.won)
    {
        for (i = 0; gRest.pending[i] != sHanding.item; i++)
            ;
        gRest.pending[i] = 0;
    }

    Gear_Tidy(); /* without the Big Belt, the third weapon leaves too */
    Run_Save();

    sHanding.done = (!sHanding.won && !sHanding.moved) || !NextPending();
    return PAGE_STAYS;
}

static int Give_Count(void)
{
    return Team_Size() + 1 + (sHanding.won ? 1 : 0);
}

static void Give_Row(int row)
{
    if (IsMember(row))
    {
        int answer = CanTake(Team_Get(row));

        SayColor(answer == CANT_USE || answer == IS_FULL_ALREADY || answer == HAS_IT
            ? TEXT_COLOR_SYSTEM_GRAY : TEXT_COLOR_SYSTEM_WHITE);
        SayName(Team_Get(row));
    }
    else if (IsRack(row))
    {
        SayColor(RackCanTake() == FITS ? TEXT_COLOR_SYSTEM_WHITE : TEXT_COLOR_SYSTEM_GRAY);
        Say(MSG_GIVE_RACK);
        SayNumber(RackUsed());
        Say(MSG_GEAR_OF);
        SayNumber(RACK_SIZE);
    }
    else
        Say(MSG_GIVE_LEAVE);
}

static CONST_DATA u16 sAnswers[] = {
    [FITS] = MSG_GIVE_FITS,
    [REFILLS] = MSG_GIVE_REFILLS,
    [IS_FULL_ALREADY] = MSG_GIVE_IS_FULL,
    [NEEDS_ROOM] = MSG_GIVE_NEEDS_ROOM,
    [CANT_USE] = MSG_GIVE_CANT_USE,
    [HAS_IT] = MSG_GIVE_HAS_IT,
    [RACK_FULL] = MSG_GIVE_RACK_FULL,
};

static void SayMeal(void)
{
    if (Food_Of(sHanding.item) == FORM_NONE)
    {
        Say(MSG_GIVE_EATS_STONE);
        return;
    }

    SayColor(TEXT_COLOR_SYSTEM_GREEN);
    Form_SayShort(Food_Of(sHanding.item));
    SayColor(TEXT_COLOR_SYSTEM_WHITE);
}

/* What its claws do now, and after this meal */
static void SayClaws(struct Unit * unit)
{
    int claws = Beast_Claws(unit);
    int tier = Food_Tier(sHanding.item);

    SayLine(2);
    Say(MSG_GIVE_CLAWS);
    SayNumber(Claws_Might(claws));

    if (tier <= claws >> 8 || Claws_Might(ITEM_INDEX(claws) | tier << 8) == Claws_Might(claws))
        return;

    Say(MSG_GIVE_CLAWS_TO);
    SayColor(TEXT_COLOR_SYSTEM_GREEN);
    SayNumber(Claws_Might(ITEM_INDEX(claws) | tier << 8));
    SayColor(TEXT_COLOR_SYSTEM_WHITE);
}

static void SayBeast(struct Unit * unit)
{
    int i;

    SayFace(unit);
    SayClaws(unit);

    for (i = 0; i < 2; i++)
        if (Beast_Ate(Team_Mate(unit), i) != FORM_NONE)
        {
            SayLine(3 + i);
            if (i == 0)
                Say(MSG_BELLY);
            Form_Name(Beast_Ate(Team_Mate(unit), i));
        }
}

static void Give_About(int row)
{
    SayItem(sHanding.item);
    if (sHanding.price != 0)
    {
        Say(MSG_GIVE_FOR);
        SayNumber(sHanding.price);
        Say(MSG_COINS);
    }

    if (IsMember(row) && CanTake(Team_Get(row)) == EATS)
        Say(MSG_GIVE_GONE);

    SayLine(1);
    if (IsMember(row) && CanTake(Team_Get(row)) == EATS)
        SayMeal();
    else if (IsMember(row))
        Say(sAnswers[CanTake(Team_Get(row))]);
    else if (IsRack(row))
        Say(sAnswers[RackCanTake()]);
    else
        Say(MSG_GIVE_LEAVE_HELP);
}

static void SayWhatTheyHold(struct Unit * unit)
{
    int i;

    for (i = 0; i < UNIT_ITEM_COUNT && i < 3; i++)
    {
        SayLine(2 + i);
        if (unit->items[i] != 0)
        {
            SayColor(Gear_CanUse(unit, unit->items[i]) ? TEXT_COLOR_SYSTEM_WHITE : TEXT_COLOR_SYSTEM_GRAY);
            SayItem(unit->items[i]);
        }
    }
}

static void Give_Beside(int row)
{
    int i;

    if (IsMember(row) && CanTake(Team_Get(row)) == EATS)
        SayBeast(Team_Get(row));
    else if (IsMember(row))
    {
        SayFace(Team_Get(row));
        SayWhatTheyHold(Team_Get(row));
    }
    else if (IsRack(row))
    {
        for (i = 0; i < RACK_SIZE; i++)
        {
            SayLine(i);
            if (gRun.rack[i] != 0)
                SayItem(gRun.rack[i]);
        }
    }
}

static CONST_DATA struct Page sPageRoom; /* below */

static int Give_Pick(ProcPtr proc, int row)
{
    struct Unit * unit;

    if (IsRack(row))
    {
        if (RackCanTake() != FITS)
            return PAGE_REFUSES;

        LeaveOldPlace();
        Rack_Add(sHanding.item);
        return HandedOver();
    }

    if (!IsMember(row))
        return HandedOver();

    unit = Team_Get(row);

    switch (CanTake(unit))
    {
    case FITS:
        LeaveOldPlace();
        UnitAddItem(unit, sHanding.item);
        return HandedOver();

    case EATS:
        LeaveOldPlace();
        Beast_Eats(unit, sHanding.item);
        PlaySoundEffect(SONG_5C);
        return HandedOver();

    case REFILLS:
        LeaveOldPlace();
        Refill(Refillable(unit));
        return HandedOver();

    case NEEDS_ROOM:
        sHanding.toMember = row;
        Page_Open(&sPageRoom, proc);
        return PAGE_STAYS;
    }

    return PAGE_REFUSES;
}

static int Give_Back(ProcPtr proc)
{
    return sHanding.won ? PAGE_REFUSES : PAGE_CLOSES;
}

static CONST_DATA struct Page sPageGive = {
    .title = MSG_GIVE_TITLE,
    .side = TRUE,
    .count = Give_Count,
    .row = Give_Row,
    .about = Give_About,
    .beside = Give_Beside,
    .pick = Give_Pick,
    .back = Give_Back,
    .isOver = Give_IsOver,
};

/* ---------------------------------------------------------------- what makes room for it */

/* The slot of the row-th thing of the same kind that they hold */
static int Room_Slot(int row)
{
    struct Unit * unit = Team_Get(sHanding.toMember);
    int i;

    for (i = 0; i < UNIT_ITEM_COUNT; i++)
        if (unit->items[i] != 0 && Gear_KindOf(unit->items[i]) == Gear_KindOf(sHanding.item) && row-- == 0)
            break;

    return i;
}

static int Room_Count(void)
{
    return Gear_Held(Team_Get(sHanding.toMember), Gear_KindOf(sHanding.item));
}

static void Room_Row(int row)
{
    SayItem(Team_Get(sHanding.toMember)->items[Room_Slot(row)]);
}

enum
{
    TO_OWNER, /* they swap */
    TO_RACK,
    TO_NOBODY,
};

/* Where whatever makes room goes */
static int Room_Goes(int item)
{
    if (sHanding.moved && sHanding.from != NULL && Gear_CanUse(sHanding.from, item))
        return TO_OWNER;
    if ((sHanding.moved && sHanding.from == NULL) || RackUsed() < RACK_SIZE)
        return TO_RACK;

    return TO_NOBODY;
}

static CONST_DATA u16 sGoesTo[] = {
    [TO_OWNER] = MSG_ROOM_TO_OWNER,
    [TO_RACK] = MSG_ROOM_TO_RACK,
    [TO_NOBODY] = MSG_ROOM_TO_NOBODY,
};

static CONST_DATA u16 sGoesToShort[] = {
    [TO_OWNER] = MSG_ROOM_TO_OWNER,
    [TO_RACK] = MSG_THEN_TO_RACK,
    [TO_NOBODY] = MSG_THEN_IT_IS_LOST,
};

/* What a charm or an item does takes both lines, so where it goes is said beside the list */
static bool Room_TakesBothLines(int item)
{
    return Gear_KindOf(item) != GEAR_WEAPON && ITEM_INDEX(item) != ITEM_VULNERARY;
}

static void Room_About(int row)
{
    int item = Team_Get(sHanding.toMember)->items[Room_Slot(row)];

    if (Room_TakesBothLines(item))
    {
        Gear_SayRule(item);
        return;
    }

    SayNumbers(item);
    SayLine(1);
    Gear_SayUses(item);
    SayAt(100);
    SayColor(Room_Goes(item) == TO_NOBODY ? COLOR_RELIC : TEXT_COLOR_SYSTEM_WHITE); /* the red one */
    Say(sGoesTo[Room_Goes(item)]);
}

static void Room_Beside(int row)
{
    int item = Team_Get(sHanding.toMember)->items[Room_Slot(row)];

    SayFace(Team_Get(sHanding.toMember));
    SayLine(2);
    SayName(Team_Get(sHanding.toMember));

    if (Room_TakesBothLines(item))
    {
        SayLine(3);
        Say(sGoesToShort[Room_Goes(item)]);
        SayLine(4);
        SaySecond(sGoesToShort[Room_Goes(item)]);
    }
}

static int Room_Pick(ProcPtr proc, int row)
{
    struct Unit * unit = Team_Get(sHanding.toMember);
    int slot = Room_Slot(row);
    int old = unit->items[slot];
    int goes = Room_Goes(old);

    LeaveOldPlace();
    UnitRemoveItem(unit, slot);
    UnitAddItem(unit, sHanding.item);

    if (goes == TO_OWNER)
        UnitAddItem(sHanding.from, old);
    else if (goes == TO_RACK)
        Rack_Add(old);

    HandedOver();
    return PAGE_CLOSES;
}

static CONST_DATA struct Page sPageRoom = {
    .title = MSG_ROOM_TITLE,
    .side = TRUE,
    .count = Room_Count,
    .row = Room_Row,
    .about = Room_About,
    .beside = Room_Beside,
    .pick = Room_Pick,
    .back = Page_CloseAlways,
};

/* ---------------------------------------------------------------- ways to start */

static void Hand(int item, int price, ProcPtr parent)
{
    CpuFill16(0, &sHanding, sizeof(sHanding));
    sHanding.item = item;
    sHanding.price = price;
    Page_Open(&sPageGive, parent);
}

void Gear_Buy(int item, int price, ProcPtr parent)
{
    Hand(item, price, parent);
}

bool Gear_WasBought(void)
{
    return sHanding.done;
}

void Gear_GivePending(ProcPtr parent)
{
    CpuFill16(0, &sHanding, sizeof(sHanding));

    if (NextPending())
        Page_Open(&sPageGive, parent);
}

/* ---------------------------------------------------------------- moving it around the team */

/* Finds the row-th thing that the team has, first in hands and then on the rack. */
static int Sort_Find(int row, struct Unit ** from, int * slot)
{
    int i, j;

    for (i = 0; i < Team_Size(); i++)
        for (j = 0; j < UNIT_ITEM_COUNT; j++)
            if (Team_Get(i)->items[j] != 0 && !Is_Claw(Team_Get(i)->items[j]) && row-- == 0)
            {
                *from = Team_Get(i);
                *slot = j;
                return (*from)->items[j];
            }

    for (i = 0; i < RACK_SIZE; i++)
        if (gRun.rack[i] != 0 && row-- == 0)
        {
            *from = NULL;
            *slot = i;
            return gRun.rack[i];
        }

    return 0;
}

static int Sort_Count(void)
{
    struct Unit * from;
    int slot, count = 0;

    while (Sort_Find(count, &from, &slot) != 0)
        count++;

    return count;
}

static void Sort_Row(int row)
{
    struct Unit * from;
    int slot;

    SayItem(Sort_Find(row, &from, &slot));
    SayAt(112);
    if (from != NULL)
        SayName(from);
    else
        Say(MSG_SORT_RACK);
}

static void Sort_About(int row)
{
    struct Unit * from;
    int slot;

    Gear_Describe(Sort_Find(row, &from, &slot));
}

static int Sort_Pick(ProcPtr proc, int row)
{
    struct Unit * from;
    int slot, item = Sort_Find(row, &from, &slot);

    Hand(item, 0, proc);
    sHanding.moved = TRUE;
    sHanding.from = from;
    sHanding.fromSlot = slot;

    return PAGE_STAYS;
}

/* A beast can eat the last thing there was. */
static bool Sort_IsOver(void)
{
    return !Gear_HasAny();
}

static CONST_DATA struct Page sPageSort = {
    .title = MSG_SORT_TITLE,
    .count = Sort_Count,
    .row = Sort_Row,
    .about = Sort_About,
    .pick = Sort_Pick,
    .back = Page_CloseAlways,
    .isOver = Sort_IsOver,
};

bool Gear_HasAny(void)
{
    return Sort_Count() != 0;
}

void Gear_Sort(ProcPtr parent)
{
    Page_Open(&sPageSort, parent);
}
