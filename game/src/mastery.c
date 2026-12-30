/* Practice with a kind of weapon. mastery.h, and docs/arena/TEAM.md. */

#include "mastery.h"
#include "powers.h"
#include "beasts.h"
#include "builds.h"
#include "extra.h"
#include "bmitem.h"
#include "bmmap.h"

enum
{
    SWORD,
    LANCE,
    AXE,
    BOW,
    MAGIC,
    KINDS,
};

/* The kinds each has attacked with in this bout, a bit each. One more than are needed, for an even size to clear. */
RUN_DATA static u8 sFought[TEAM_MOST + 1] = { 0 };

static int KindOf(int type)
{
    if (type <= ITYPE_BOW)
        return type;

    return type == ITYPE_ANIMA || type == ITYPE_LIGHT || type == ITYPE_DARK ? MAGIC : KINDS;
}

/* Two kinds share a byte. */
static int Read(int place, int kind)
{
    return gRun.mates[place].practice[kind / 2] >> (kind % 2 * 4) & 15;
}

static void Write(int place, int kind, int fights)
{
    u8 * at = &gRun.mates[place].practice[kind / 2];

    *at = (*at & ~(15 << (kind % 2 * 4))) | fights << (kind % 2 * 4);
}

int Mastery_Fights(struct Unit * unit, int type)
{
    int place = Build_Place(unit);
    int kind = KindOf(type);

    /* beasts keep something else there */
    return place < 0 || kind == KINDS || Is_Beast(unit) ? 0 : Read(place, kind);
}

int Mastery_Step(struct Unit * unit, int type)
{
    int fights = Mastery_Fights(unit, type);

    return fights >= MASTERY_SECOND ? 2 : fights >= MASTERY_FIRST ? 1 : 0;
}

void Mastery_ClassChanged(struct Unit * unit, const struct ClassData * before)
{
    int type, place = Build_Place(unit);

    if (place < 0 || Is_Beast(unit))
        return;

    for (type = 0; type < 8; type++)
    {
        int kind = KindOf(type);

        if (kind == KINDS || unit->ranks[type] == 0 || before->baseRanks[type] != 0)
            continue;

        /* a mage who learns another school of magic knows magic already */
        if (Read(place, kind) < MASTERY_HEAD)
            Write(place, kind, MASTERY_HEAD);
    }
}

void Mastery_BoutBegins(void)
{
    CpuFill16(0, sFought, sizeof(sFought));
}

void Mastery_ChangesBlow(struct Blow * blow)
{
    int type = blow->from->weaponType;
    int step = blow->from->weapon != 0 ? Mastery_Step(&blow->from->unit, type) : 0;

    if (step == 0)
        return;

    blow->damage += MASTERY_DAMAGE;

    if (step < 2)
        return;

    if (type == ITYPE_SWORD)
        blow->crit += MASTERY_CRIT;
    else if (type == ITYPE_AXE)
        blow->hit += MASTERY_HIT;
    else if (type == ITYPE_BOW)
        blow->damage += blow->to->battleDefense < MASTERY_PIERCE ? blow->to->battleDefense : MASTERY_PIERCE;
}

/* The first hit of an attack on someone beside them runs on into whoever stands right behind. */
static void RunsThrough(struct Strike * strike)
{
    struct Unit * from = strike->from;
    struct Unit * to = strike->to;
    struct Unit * behind;
    int x = 2 * to->xPos - from->xPos;
    int y = 2 * to->yPos - from->yPos;

    if (Build_Distance(from, to) != 1 || x < 0 || y < 0 || x >= gBmMapSize.x || y >= gBmMapSize.y)
        return;

    behind = GetUnit(gBmMapUnit[y][x]);

    if (behind == NULL)
        return;

    if (Charge_SparesTwin(from, to, behind))
        Extra_HalfHit(from, behind, to->xPos, to->yPos, TRUE);
    else
        Extra_PlainHit(from, behind, to->xPos, to->yPos);
}

void Mastery_SeesStrike(struct Strike * strike)
{
    int place = Build_Place(strike->from);
    int type = GetItemType(strike->item);

    if (place < 0 || strike->hittingBack)
        return;

    if (KindOf(type) != KINDS)
        sFought[place] |= 1 << KindOf(type);

    if (type == ITYPE_LANCE && strike->landed && strike->already == 0 && Mastery_Step(strike->from, type) == 2)
        RunsThrough(strike);
}

void Mastery_BoutWon(void)
{
    int i, kind;

    for (i = 0; i < gRun.size && i < TEAM_MOST; i++)
        for (kind = 0; kind < KINDS; kind++)
            if ((sFought[i] >> kind & 1) && !Is_Beast(Team_Get(i)) && Read(i, kind) < MASTERY_SECOND)
                Write(i, kind, Read(i, kind) + 1);
}
