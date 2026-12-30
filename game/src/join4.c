/* What became of everyone, for the last page of a run (B33). docs/arena/RUN.md, "The way out" */

#include "houses.h"
#include "page.h"
#include "quirks.h"
#include "run.h"

static int FateOfNoble(void)
{
    switch (gRun.house)
    {
    case HOUSE_STANDARD_BEARER:
        return MSG_FATE_STANDARD_BEARER;
    case HOUSE_BEASTMASTER:
        return MSG_FATE_BEASTMASTER;
    case HOUSE_CROWDPLEASER:
        return MSG_FATE_CROWDPLEASER;
    default:
        return MSG_FATE_WARLORD;
    }
}

static int FateInFreedom(int person)
{
    static CONST_DATA struct
    {
        u16 person, message;
    } fates[] = {
        { PID_ORSA, MSG_FATE_ORSA },
        { PID_KESH, MSG_FATE_KESH },
        { PID_WICK, MSG_FATE_WICK },
        { PID_TEVAL, MSG_FATE_TEVAL },
        { PID_YSTRA, MSG_FATE_YSTRA },
        { PID_SEN, MSG_FATE_SEN },
        { PID_VEY, MSG_FATE_VEY },
        { PID_MOTH, MSG_FATE_MOTH },
        { PID_BRAM, MSG_FATE_BRAM },
        { PID_CORIN, MSG_FATE_CORIN },
        { PID_BERRIN, MSG_FATE_BERRIN },
        { PID_MIREL, MSG_FATE_MIREL },
        { PID_IDRIS, MSG_FATE_IDRIS },
        { PID_NETTLE, MSG_FATE_NETTLE },
        { PID_SABRA, MSG_FATE_SABRA },
        { PID_ROOK, MSG_FATE_ROOK },
        { PID_TULLY, MSG_FATE_TULLY },
        { PID_QUILL, MSG_FATE_QUILL },
        { PID_CAEL, MSG_FATE_CAEL },
        { PID_VESPER, MSG_FATE_VESPER },
        { PID_DUNMAR, MSG_FATE_DUNMAR },
        { PID_MARREK, MSG_FATE_MARREK },
        { PID_ASH, MSG_FATE_ASH },
        { PID_LARK, MSG_FATE_LARK },
        { PID_BRAMBLE, MSG_FATE_BRAMBLE },
        { PID_RAKE, MSG_FATE_RAKE },
        { PID_NEEDLE, MSG_FATE_NEEDLE },
        { PID_VELVET, MSG_FATE_VELVET },
        { PID_OLD_TAM, MSG_FATE_OLD_TAM },
        { PID_MOURN, MSG_FATE_MOURN },
        { PID_RATTLE, MSG_FATE_RATTLE },
        { PID_CROOK, MSG_FATE_CROOK },
        { PID_GAZE, MSG_FATE_GAZE },
        { PID_WISP, MSG_FATE_WISP },
        { PID_GALE, MSG_FATE_GALE },
        { PID_SOOT, MSG_FATE_SOOT },
        { PID_TUSK, MSG_FATE_TUSK },
        { PID_BELLOW, MSG_FATE_BELLOW },
    };
    int i;

    if (person == PID_LORD)
        return FateOfNoble();

    for (i = 0; i < ARRAY_COUNT(fates); i++)
        if (fates[i].person == person)
            return fates[i].message;

    return MSG_FATE_CAPTAIN; /* one whom the player spared */
}

/* One line about someone of the team, once the run is over */
void Fate_Say(struct Unit * unit)
{
    bool isFree = gRun.won == BOUTS;
    int person = unit->pCharacterData->number;

    if (unit->state & US_DEAD)
        Say(isFree ? MSG_FATE_FELL_LAST : MSG_FATE_FELL);
    else if (isFree)
        Say(FateInFreedom(person));
    else
        Say(person == PID_LORD ? MSG_FATE_CHAINS : MSG_FATE_SOLD);
}
