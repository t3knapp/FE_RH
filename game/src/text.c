/* Words: message numbers from MSG_FIRST up are ours, and stored plain. The rest is the game's own. */

#include "roar.h"
#include "bmlib.h"

extern struct MsgBuffer sMsgString;
extern int sActiveMsg;
extern const char * const gOurText[];

void CallARM_DecompText(const char * src, char * dst);
void SetMsgTerminator(signed char * str);

char * Words_GetInBuffer(int index, char * buffer)
{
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
    if (index != sActiveMsg)
    {
        Words_GetInBuffer(index, sMsgString.buffer1);
        sActiveMsg = index;
    }

    return sMsgString.buffer1;
}
