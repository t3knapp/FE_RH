/* The fighters' quirks (quirks.h). Those of Orsa, Vey, Tully, Ystra, Sen and Lark are asked for where the game decides
   such things: rules.c, weapons.c, pasts.c, power_moves.c and chants.c. */

#include "quirks.h"
#include "builds.h"
#include "classes.h"
#include "crowd.h"
#include "deeds.h"
#include "page.h"
#include "run.h"
#include "trouble.h"
#include "bm.h"

#define KESH_CRIT 10
#define WICK_HIT 15
#define TEVAL_DAMAGE 3
#define MOTH_ROAR 5
#define MOTH_DAMAGE 2
#define CORIN_STEPS 2
#define BERRIN_TAKES 3
#define MIREL_HEALS 5
#define IDRIS_DAMAGE 4
#define NETTLE_DAMAGE 3
#define ROOK_DAMAGE 2
#define QUILL_DAMAGE 2
#define VESPER_TAKES 2
#define MARREK_HIT 10
#define ASH_DAMAGE 2

RUN_DATA static u8 sCaelHealed = 0; /* in this bout */

bool Quirk_Is(struct Unit * unit, int person)
{
    return gRun.step != STEP_NONE && unit->pCharacterData != NULL && unit->pCharacterData->number == person
        && Is_OurPerson(unit);
}

bool Is_OnceCaptain(int person)
{
    return person >= PID_ENZO && person < PID_ENZO + CAPTAINS;
}

void Quirk_Say(int person)
{
    static CONST_DATA struct
    {
        u16 person, message;
    } quirks[] = {
        { PID_ORSA, MSG_QUIRK_ORSA }, { PID_KESH, MSG_QUIRK_KESH }, { PID_WICK, MSG_QUIRK_WICK },
        { PID_TEVAL, MSG_QUIRK_TEVAL }, { PID_YSTRA, MSG_QUIRK_YSTRA }, { PID_CAEL, MSG_QUIRK_CAEL },
        { PID_MOTH, MSG_QUIRK_MOTH }, { PID_SEN, MSG_QUIRK_SEN }, { PID_VEY, MSG_QUIRK_VEY },
        { PID_DUNMAR, MSG_QUIRK_DUNMAR }, { PID_BRAM, MSG_QUIRK_BRAM }, { PID_CORIN, MSG_QUIRK_CORIN },
        { PID_BERRIN, MSG_QUIRK_BERRIN }, { PID_MIREL, MSG_QUIRK_MIREL }, { PID_IDRIS, MSG_QUIRK_IDRIS },
        { PID_NETTLE, MSG_QUIRK_NETTLE }, { PID_SABRA, MSG_QUIRK_SABRA }, { PID_ROOK, MSG_QUIRK_ROOK },
        { PID_TULLY, MSG_QUIRK_TULLY }, { PID_QUILL, MSG_QUIRK_QUILL }, { PID_VESPER, MSG_QUIRK_VESPER },
        { PID_MARREK, MSG_QUIRK_MARREK }, { PID_ASH, MSG_QUIRK_ASH }, { PID_LARK, MSG_QUIRK_LARK },
    };
    int i;

    for (i = 0; i < ARRAY_COUNT(quirks); i++)
        if (quirks[i].person == person)
            Say(quirks[i].message);

    if (Is_OnceCaptain(person))
        Say(MSG_QUIRK_CAPTAIN);
}

/* ---------------------------------------------------------------- who stands where */

/* Where someone stands in this blow. The two who fight may not have walked there yet */
static struct Unit * InBlow(struct Blow * blow, struct Unit * unit)
{
    if (unit->index == blow->from->unit.index)
        return &blow->from->unit;
    if (unit->index == blow->to->unit.index)
        return &blow->to->unit;

    return unit;
}

static bool IsBeside(struct Blow * blow, struct Unit * one, struct Unit * other)
{
    one = InBlow(blow, one);
    other = InBlow(blow, other);

    return RECT_DISTANCE(one->xPos, one->yPos, other->xPos, other->yPos) == 1;
}

/* How many of a side stand beside them, themselves left out */
static int CountBeside(struct Blow * blow, struct Unit * unit, int side)
{
    int i, count = 0;

    for (i = side + 1; i <= side + MOST_FIGHTERS; i++)
        if (i != (u8) unit->index && Build_IsUp(GetUnit(i)) && IsBeside(blow, unit, GetUnit(i)))
            count++;

    return count;
}

/* One of ours with this quirk stands beside them */
static bool HasBeside(struct Blow * blow, struct Unit * unit, int person)
{
    int i;

    for (i = 0; i < TEAM_MOST; i++)
    {
        struct Unit * mate = Build_At(i);

        if (mate != NULL && mate->index != unit->index && Build_IsUp(mate) && Quirk_Is(mate, person)
            && IsBeside(blow, unit, mate))
            return TRUE;
    }

    return FALSE;
}

static int CountFallen(void)
{
    int i, count = 0;

    for (i = 0; i < gRun.size && i < FIGHT_MOST; i++)
        if (Build_At(i) != NULL && Fighter_Of(Build_At(i))->fellX != 0)
            count++;

    return count;
}

/* ---------------------------------------------------------------- blows */

static void Strikes(struct Blow * blow, struct Unit * from, struct Unit * to)
{
    switch (from->pCharacterData->number)
    {
    case PID_KESH:
        if (to->curHP == to->maxHP)
            blow->crit += KESH_CRIT;
        break;

    case PID_WICK:
        blow->hit += WICK_HIT;
        break;

    case PID_TEVAL:
        if (CountBeside(blow, from, FACTION_BLUE) == 0)
            blow->damage += TEVAL_DAMAGE;
        break;

    case PID_BRAM:
        blow->damage += CountBeside(blow, from, FACTION_RED);
        break;

    case PID_MOTH:
        if (gCrowd.roar >= MOTH_ROAR)
            blow->damage += MOTH_DAMAGE;
        break;

    case PID_IDRIS:
        if (to->pCharacterData->attributes & CA_BOSS)
            blow->damage += IDRIS_DAMAGE;
        break;

    case PID_NETTLE:
        if (Fighter_Of(to)->offBalance || Trouble_IsStuck(to))
            blow->damage += NETTLE_DAMAGE;
        break;

    case PID_ROOK:
        if (blow->from == &gBattleTarget)
            blow->damage += ROOK_DAMAGE;
        break;

    case PID_QUILL:
        blow->damage += Trouble_Count(to) * QUILL_DAMAGE;
        break;

    case PID_ASH:
        blow->damage += CountFallen() * ASH_DAMAGE;
        break;
    }
}

void Quirks_ChangeBlow(struct Blow * blow)
{
    struct Unit * from = &blow->from->unit;
    struct Unit * to = &blow->to->unit;

    if (gRun.step == STEP_NONE || blow->from->weapon == 0)
        return;

    if (Is_OurPerson(from))
    {
        Strikes(blow, from, to);

        if (HasBeside(blow, from, PID_MARREK))
            blow->hit += MARREK_HIT;
    }
    else if (UNIT_FACTION(from) == FACTION_RED && HasBeside(blow, from, PID_VESPER))
        blow->damage -= VESPER_TAKES;

    if (Quirk_Is(to, PID_BERRIN) && to->curHP == to->maxHP)
        blow->damage -= BERRIN_TAKES;
}

/* Behind everyone who adds a chance */
void Quirks_StopCrit(struct Blow * blow)
{
    if (Quirk_Is(&blow->to->unit, PID_SABRA) && UNIT_FACTION(&blow->from->unit) == FACTION_RED)
        blow->crit = 0;
}

/* ---------------------------------------------------------------- as a bout goes on */

void Quirks_BoutBegins(void)
{
    int i;

    sCaelHealed = FALSE;

    for (i = 0; i < TEAM_MOST; i++)
        if (Build_At(i) != NULL && Quirk_Is(Build_At(i), PID_DUNMAR))
            Build_At(i)->curHP = Build_At(i)->maxHP;
}

void Quirks_SeeSteps(struct Steps * steps)
{
    if (gPlaySt.chapterTurnNumber <= 1 && Quirk_Is(steps->unit, PID_CORIN))
        steps->movement += CORIN_STEPS;
}

void Quirks_SeeHealed(struct Heal * heal)
{
    if (heal->by == heal->unit)
        return;

    if (Quirk_Is(heal->by, PID_CAEL) && !sCaelHealed)
    {
        sCaelHealed = TRUE;
        Crowd_Cheer(1);
    }

    if (Quirk_Is(heal->by, PID_MIREL))
        Heal_Later(heal->by, MIREL_HEALS);
}
