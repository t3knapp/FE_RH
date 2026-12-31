/* Who looks like what, on the map and in battle. figures.h explains. */

#include "figures.h"
#include "classes.h"
#include "houses.h"
#include "teams.h"
#include "anime.h"
#include "bmitem.h"
#include "ekrbattle.h"

int Old_GetUnitSMSId(struct Unit * unit);
struct MuProc * Old_StartMu(struct Unit * unit);
u16 Old_GetBattleAnimationId(struct Unit * unit, const struct BattleAnimDef * moves, u16 weapon, u32 * place);
void Old_EfxPlaySEwithCmdCtrl(struct Anim * anim, int order);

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

    return look->figures[isWoman][hasSecond];
}

static bool HasSecond(struct Unit * unit)
{
    return Is_OurPerson(unit) && Team_Mate(unit)->second != 0;
}

static int FigureOfUnit(struct Unit * unit, int * job)
{
    *job = unit->pClassData->number;
    return FigureOf(job, IsWoman(unit), HasSecond(unit));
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

/* -------------------------------------------------------------- in battle */

#define NO_POSE 0xFFFF
#define SOUND 0x48 /* an order in an animation */

static int PoseWith(u16 weapon)
{
    static const s8 poses[] = {
        POSE_SWORD, POSE_LANCE, POSE_AXE, POSE_BOW, POSE_STAFF, POSE_MAGIC, POSE_MAGIC, POSE_MAGIC,
    };
    int kind;

    if (weapon == 0)
        return POSE_UNARMED;

    kind = GetItemType(weapon);
    if (kind == ITYPE_AXE && GetItemMaxRange(weapon) > 1)
        return POSE_THROWN_AXE;

    return kind <= ITYPE_DARK ? poses[kind] : -1;
}

/* The number of the battle animation */
u16 Look_Pose(struct Unit * unit, const struct BattleAnimDef * moves, u16 weapon, u32 * place)
{
    const struct Look * look = LookOf(unit->pClassData->number);
    int pose = PoseWith(weapon);

    if (look != NULL && pose >= 0)
    {
        int number = gPoses[look - gLooks][IsWoman(unit)][HasSecond(unit)][pose];

        if (number != 0)
        {
            *place = 0;
            return number;
        }
    }

    if (look != NULL && look->her != 0 && IsWoman(unit))
    {
        u16 number = Old_GetBattleAnimationId(unit, GetClassData(look->her)->pBattleAnimDef, weapon, place);

        if (number != NO_POSE)
            return number;
    }

    return Old_GetBattleAnimationId(unit, moves, weapon, place);
}

/* In place of the game's own: whose colors. That goes by the class for archers and snipers, so a new figure would get the
 * colors of the original's. All of the original's for one class have the same colors, so nothing else changes */
int Look_PoseColors(int number, enum ekr_battle_unit_position side)
{
    return number;
}

/* The original has an order for each sound in its animations. The community's name others by their number */
void Look_Sound(struct Anim * anim, int order)
{
    int sound = order == SOUND ? (anim->pScrCurrent[-1] & 0xFFFF00) >> 8 : 0;

    if (sound == 0)
        Old_EfxPlaySEwithCmdCtrl(anim, order);
    else if (GetAISLayerId(anim) == 0)
    {
        EfxPlaySE(sound, 0x100);
        M4aPlayWithPostionCtrl(sound, anim->xPosition, 1);
    }
}
