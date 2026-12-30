/* The menus of a fight, less what our rules don't have, and with a way to drop a fight. */

#include "roar.h"
#include "fixes5.h"
#include "event.h"
#include "eventcall.h"
#include "EAstdlib.h"
#include "uimenu.h"
#include "bmmenu.h"

void Bout_Forget(void);
void End_Open(ProcPtr scene);
void WriteSuspendPlayerIdle(void);

/* Carrying, trading, and the original's store of gear, which knows nothing of the rack. */
u8 Menus_NotOurs(const struct MenuItemDef * def, int number)
{
    return MENU_NOTSHOWN;
}

/* Nobody throws away their only weapon by mistake. For something that can be neither used nor held, the menu
   would be empty, and an empty menu can't be left. So there the word stays, grey. */
u8 Menus_Discard(const struct MenuItemDef * def, int number)
{
    if (ItemSubMenu_IsUseAvailable(def, number) == MENU_NOTSHOWN && ItemSubMenu_IsEquipAvailable(def, number) == MENU_NOTSHOWN)
        return MENU_DISABLED;

    return MENU_NOTSHOWN;
}

#define ASK(msg) \
    EVBIT_MODIFY(0x4) \
    TUTORIALTEXTBOXSTART \
    ASMC(Words_FindRoom) \
    TEXTSHOW(msg) \
    TEXTEND

#define TELL(msg) \
    TUTORIALTEXTBOXSTART \
    ASMC(Words_FindRoom) \
    TEXTSHOW(msg) \
    TEXTEND

static CONST_DATA EventListScr Scene_Suspend[] = {
    ASK(MSG_SUSPEND_ASK)
    IfNoSelectedGoto(0x0)
    ASMC(WriteSuspendPlayerIdle)
    TELL(MSG_SUSPENDED)
    REMA
    MUSCMID(0x7fff)
    FADI(4)
    MNTS(0)
LABEL(0x0)
    REMA
    EVBIT_T(7)
    ENDA
};

static CONST_DATA EventListScr Scene_GiveUp[] = {
    ASK(MSG_GIVE_UP_ASK)
    IfNoSelectedGoto(0x0)
    ASMC(Bout_Forget)
    TELL(MSG_BOUT_GIVEN_UP)
    REMA
    MUSCMID(0x7fff)
    FADI(16)
    ASMC(End_Open)
    MNTS(0)
LABEL(0x0)
    REMA
    EVBIT_T(7)
    ENDA
};

u8 Menus_Suspend(struct MenuProc * menu, struct MenuItemProc * item)
{
    CallEvent((u16 *) Scene_Suspend, EV_EXEC_CUTSCENE);
    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6A | MENU_ACT_CLEAR;
}

static u8 GiveUp_Chosen(struct MenuProc * menu, struct MenuItemProc * item)
{
    CallEvent((u16 *) Scene_GiveUp, EV_EXEC_CUTSCENE);
    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6A | MENU_ACT_CLEAR;
}

CONST_DATA struct MenuItemDef gGiveUpCommand = {
    .name = " Give up",
    .helpMsgId = MSG_GIVE_UP_HELP,
    .isAvailable = MenuAlwaysEnabled,
    .onSelected = GiveUp_Chosen,
};
