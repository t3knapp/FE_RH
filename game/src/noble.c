/* The noble picks a weapon before the first fight. In a run, that is a step of its own before the first day. */

#include "roar.h"
#include "bb.h"
#include "bmitem.h"
#include "bmio.h"
#include "hardware.h"
#include "variables.h"
#include "fontgrp.h"
#include "uimenu.h"

#define WEAPONS 4

static CONST_DATA u8 sWeapons[WEAPONS] = { ITEM_SWORD_STEEL, ITEM_LANCE_STEEL, ITEM_AXE_STEEL, ITEM_BOW_STEEL };

static int Draw(struct MenuProc * menu, struct MenuItemProc * item)
{
    DrawItemMenuLine(&item->text, MakeNewItem(sWeapons[item->itemNumber]), TRUE, TILEMAP_LOCATED(gBG0TilemapBuffer, item->xTile, item->yTile));
    return 0;
}

static u8 Pick(struct MenuProc * menu, struct MenuItemProc * item)
{
    GetUnitFromCharId(PID_LORD)->items[0] = MakeNewItem(sWeapons[item->itemNumber]);
    EndSubtitleHelp();
    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6A | MENU_ACT_CLEAR;
}

#define WEAPON { .name = "", .isAvailable = MenuAlwaysEnabled, .onDraw = Draw, .onSelected = Pick }

static CONST_DATA struct MenuItemDef sItems[] = { WEAPON, WEAPON, WEAPON, WEAPON, { 0 } };

/* No way back out of it: the fight can't start without a weapon. */
static CONST_DATA struct MenuDef sMenu = {
    .rect = { 8, 5, 14, 0 },
    .menuItems = sItems,
};

void Noble_PicksWeapon(ProcPtr proc)
{
    if (gBout.fight != FIGHT_FIRST)
        return;

    ResetText();
    StartMenu(&sMenu, proc);
    StartSubtitleHelp(proc, GetStringFromIndex(MSG_NOBLE_ASK));
}
