/* Words: message numbers from MSG_FIRST up are ours, and stored plain. The rest is the game's own. Where one
   of ours takes the place of the game's (GAME_ in text/), its number stands in the game's table. */

#include "roar.h"
#include "crowdpleaser.h"
#include "hall.h"
#include "rest.h"
#include "teams.h"
#include "trouble.h"
#include "bmlib.h"

extern struct MsgBuffer sMsgString;
extern int sActiveMsg;
extern const char * const gOurText[];

#define ROM_START 0x08000000

void CallARM_DecompText(const char * src, char * dst);
void SetMsgTerminator(signed char * str);

/* Arenas have one goal in their tables, but the bout decides. And a run's captains have names of their own. */
static int OfBout(int index)
{
    if (gBout.kind == BOUT_CAPTAIN && index == MSG_GOAL)
        return MSG_GOAL_CAPTAIN;
    if (gBout.kind == BOUT_CAPTAIN && index == MSG_GOAL_LONG)
        return MSG_GOAL_CAPTAIN_LONG;

    return Team_Words(index);
}

char * Words_GetInBuffer(int index, char * buffer)
{
    index = Bar_Words(OfBout(index));

    if (index < MSG_FIRST && (u32) gMsgTable[index] < ROM_START)
        index = (int) gMsgTable[index];

    if (index == MSG_BOUT_WON && Pay_Say(buffer))
        return buffer;

    if (index == MSG_ABOUT_TROUBLES)
    {
        Trouble_About(buffer);
        return buffer;
    }

    if (index == MSG_HALL_HELP && Hall_Help(buffer))
        return buffer;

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

char * Words_Get(int index)
{
    index = Bar_Words(OfBout(index));

    if (index != sActiveMsg)
    {
        Words_GetInBuffer(index, sMsgString.buffer1);
        sActiveMsg = index;
    }

    return sMsgString.buffer1;
}
