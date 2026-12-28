#ifndef EVENTS_H
#define EVENTS_H

/* Shorthand for the scenes in chapter.c and ladders.c. */

#define TIP(msg) \
    TUTORIALTEXTBOXSTART \
    SVAL(EVT_SLOT_B, 0xffffffff) \
    TEXTSHOW(msg) \
    TEXTEND \
    REMA

#define IF_NOT(func, label) \
    ASMC(func) \
    BEQ(label, EVT_SLOT_C, EVT_SLOT_0)

/* Runs when a check written in C says yes. */
#define WHEN(flag, scene, func) \
    _EvtParams2(EVT_LIST_CMD_E, (flag)), (EventListScr)(scene), (EventListScr)(func),

extern CONST_DATA EventListScr Scene_ThroneLost[];
extern CONST_DATA EventListScr When_Location[];
extern CONST_DATA EventListScr When_Talking[];
extern CONST_DATA EventListScr When_Never[];
extern CONST_DATA EventListScr * NoTutorial[];
extern CONST_DATA u8 Chapter_NoTraps[];

#endif
