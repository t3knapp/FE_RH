/* Who looks like what on the map. figures.h explains. */

#include "figures.h"
#include "classes.h"
#include "houses.h"
#include "teams.h"

int Old_GetUnitSMSId(struct Unit * unit);
struct MuProc * Old_StartMu(struct Unit * unit);

bool Look_IsWoman(int person)
{
    int i;

    for (i = 0; gWomen[i] != 0; i++)
        if (gWomen[i] == person)
            return TRUE;

    return FALSE;
}

static bool IsWoman(struct Unit * unit)
{
    int person = unit->pCharacterData->number;

    return person == PID_LORD ? Noble_IsWoman() : Look_IsWoman(Team_RealPerson(person));
}

static const struct Look * LookOf(int job)
{
    int i;

    for (i = 0; gLooks[i].job != 0; i++)
        if (gLooks[i].job == job)
            return &gLooks[i];

    return NULL;
}

/* One of the new figures, or 0. Then *job becomes the original's class to look like */
static int FigureOf(int * job, bool isWoman, bool hasSecond)
{
    const struct Look * look = LookOf(*job);

    if (look == NULL)
        return 0;

    if (isWoman && look->her != 0)
        *job = look->her;

    return look->always || hasSecond ? look->figures[isWoman] : 0;
}

static int FigureOfUnit(struct Unit * unit, int * job)
{
    *job = unit->pClassData->number;
    return FigureOf(job, IsWoman(unit), Is_OurPerson(unit) && Team_Mate(unit)->second != 0);
}

static int IconOf(int figure, int job)
{
    return figure != 0 ? gFigureIcons[figure - 1] : GetClassData(job)->SMSId;
}

/* In place of the game's own two: the number of a standing picture */
int Look_UnitIcon(struct Unit * unit)
{
    int job, figure;

    if (unit->state & US_IN_BALLISTA)
        return Old_GetUnitSMSId(unit);

    figure = FigureOfUnit(unit, &job);
    return IconOf(figure, job);
}

int Look_ClassIcon(int class)
{
    int job = class & ~A_WOMAN;
    int figure = FigureOf(&job, (class & A_WOMAN) != 0, FALSE);

    return IconOf(figure, job);
}

/* ---------------------------------------------------------------- walking */

/* The game asks for the pictures of a class before it says whose they are. So this is who, while they set out */
SCRATCH_DATA static struct Unit * sSetsOut = NULL;

struct MuProc * Look_StartWalking(struct Unit * unit)
{
    struct MuProc * mu;

    sSetsOut = unit;
    mu = Old_StartMu(unit);
    sSetsOut = NULL;

    return mu;
}

static const struct MuInfo * WalkOf(int job)
{
    int figure;

    if (sSetsOut != NULL && job == sSetsOut->pClassData->number)
    {
        figure = FigureOfUnit(sSetsOut, &job);
        if (figure != 0)
            return &gFigureWalks[figure - 1];
    }

    return &gMuInfoTable[job - 1];
}

const void * Look_WalkImage(struct MuProc * mu)
{
    return WalkOf(mu->jid)->img;
}

const void * Look_WalkMotion(u16 job)
{
    return WalkOf(job)->anim;
}
