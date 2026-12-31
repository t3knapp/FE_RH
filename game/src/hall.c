/* The hall of champions (hall.h): who enters, who comes back, and the laurel they wear. */

#include "hall.h"
#include "houses.h"
#include "beasts.h"
#include "bosses.h"
#include "deeds.h"
#include "road.h"
#include "teams.h"
#include "unlocks.h"
#include "bm.h"
#include "bmitem.h"
#include "bmmap.h"
#include "bmudisp.h"
#include "ctc.h"
#include "hardware.h"
#include "player_interface.h"

/* ---------------------------------------------------------------- who enters */

SCRATCH_DATA static u8 sEntered = 0; /* at the end of the run that was just won */

int Hall_Entered(void)
{
    return sEntered;
}

/* Everyone who lived but the noble */
static bool Enters(int place)
{
    return place != 0 && !(Team_Get(place)->state & US_DEAD);
}

static void Remember(struct Hero * hero, struct Unit * unit)
{
    struct Mate * mate = Team_Mate(unit);
    int i, next = 1;

    CpuFill16(0, hero, sizeof(*hero));
    hero->as.person = unit->pCharacterData->number;
    hero->as.job = unit->pClassData->number;
    hero->as.first = mate->start;
    hero->as.level = unit->level;
    hero->as.stats[0] = unit->maxHP;
    hero->as.stats[1] = unit->pow;
    hero->as.stats[2] = unit->skl;
    hero->as.stats[3] = unit->spd;
    hero->as.stats[4] = unit->def;
    hero->as.stats[5] = unit->res;

    if (Is_Beast(unit)) /* it keeps its forms there, which are no classes */
        hero->as.second = Beast_Claws(unit) >> 8;
    else
    {
        hero->as.second = mate->second;
        hero->as.legend = mate->legend;
    }

    /* The weapon they fought with comes first */
    for (i = 0; i < UNIT_ITEM_COUNT; i++)
        if (unit->items[i] != 0 && hero->as.items[0] == 0 && (GetItemAttributes(unit->items[i]) & (IA_WEAPON | IA_STAFF)))
            hero->as.items[0] = ITEM_INDEX(unit->items[i]);
        else if (unit->items[i] != 0 && next < ARRAY_COUNT(hero->as.items))
            hero->as.items[next++] = ITEM_INDEX(unit->items[i]);

    hero->epithets[0] = Epithet_Of(unit, 0);
    hero->epithets[1] = Epithet_Of(unit, 1);
}

/* The highest level, and then the most rivals brought down (BOSSES.md) */
static int BestPlace(void)
{
    int i, best = 0;

    for (i = 1; i < gRun.size; i++)
    {
        struct Unit * unit = Team_Get(i);
        struct Unit * other = Team_Get(best);

        if (Enters(i) && (best == 0 || unit->level > other->level || (unit->level == other->level
            && Trials_Downs(unit->pCharacterData->number) > Trials_Downs(other->pCharacterData->number))))
            best = i;
    }

    return best;
}

void Hall_Enter(void)
{
    struct Hero * hall = gRecord.hall;
    struct Stop stop;
    int i, j, best = BestPlace();

    Road_Here(&stop);
    sEntered = 0;

    for (i = 0; i < HALL_MOST; i++)
    {
        if (stop.boss == BOSS_OLD_CHAMPION && hall[i].as.person == gChampion.person) /* from every team they won with */
            hall[i].isRetired = TRUE;
        if (best != 0) /* a noble who won alone leaves the last ones as they are */
            hall[i].isBest = FALSE;
    }

    for (i = gRun.size - 1; i > 0; i--)
    {
        if (!Enters(i))
            continue;

        for (j = HALL_MOST - 1; j > 0; j--)
            hall[j] = hall[j - 1];

        Remember(&hall[0], Team_Get(i));
        hall[0].isBest = i == best;
        sEntered++;
    }
}

/* ---------------------------------------------------------------- who comes back */

void Hall_FindChampion(void)
{
    int i;

    CpuFill16(0, &gChampion, sizeof(gChampion));

    for (i = 0; i < HALL_MOST; i++)
        if (gRecord.hall[i].as.person != 0 && gRecord.hall[i].isBest && !gRecord.hall[i].isRetired)
            gChampion = gRecord.hall[i].as;
}

/* Which circuit they are in, and one more than their place in the hall. Both 0 if nobody is on the road */
static int Deal(int * who)
{
    struct Dice dice;
    u8 open[HALL_MOST];
    int i, first, circuit, count = 0;

    *who = 0;

    for (i = 0; i < HALL_MOST; i++)
        if (gRecord.hall[i].as.person != 0 && !gRecord.hall[i].isRetired)
            open[count++] = i;

    if (count == 0 || gRun.step == STEP_NONE || Road_HasOldChampion()) /* the run's one, if they wait at its end */
        return 0;

    Dice_Start(&dice, ROLL_HALL, 0);

    if (Dice_Roll(&dice, HERO_ONE_IN) != 0)
        return 0;

    /* They wait in a blood bout, and the Crowdpleaser's first circuit has none (DealCircuit in road.c) */
    first = gRun.house == HOUSE_CROWDPLEASER ? 2 : 1;
    circuit = first + Dice_Roll(&dice, BOUTS / BOUTS_A_CIRCUIT + 1 - first);
    *who = 1 + open[Dice_Roll(&dice, count)];
    return circuit;
}

int Hall_Circuit(void)
{
    int who;

    return Deal(&who);
}

int Hall_LeadsIn(int circuit)
{
    int who;

    return Deal(&who) == circuit ? who : 0;
}

int Hall_Returns(void)
{
    int who;

    Deal(&who);
    return who != 0 ? gRecord.hall[who - 1].as.person : 0;
}

bool Hall_IsAway(int person)
{
    int i;

    /* Most people aren't in the hall, and the rest takes the dice a while */
    for (i = 0; gRecord.hall[i].as.person != person; i++)
        if (i == HALL_MOST - 1)
            return FALSE;

    return person == Hall_Returns() || (person == gChampion.person && Road_HasOldChampion());
}

/* ---------------------------------------------------------------- how they are shown */

#define SMALL_FACES 0x7F00 /* the game's number for the first of those that are only small */

/* PID_ of who they really are, for the Old Champion and for whoever leads a team from the hall. 0 for all others */
static int PersonOf(struct Unit * unit)
{
    int person;

    if (unit == NULL || unit->pCharacterData == NULL || UNIT_FACTION(unit) != FACTION_RED || gBout.fight != FIGHT_OF_RUN)
        return 0;

    if (unit->pCharacterData->number != PID_OLD_CHAMPION && Team_HeroOf(unit) == NULL)
        return 0;

    person = Team_RealPerson(unit->pCharacterData->number);
    return person != PID_OLD_CHAMPION ? person : 0;
}

bool Hall_Wears(struct Unit * unit)
{
    return PersonOf(unit) != 0;
}

/* Whose face it is: a captain's own, whichever team they lead today */
static int FaceOf(struct Unit * unit)
{
    int person = unit->pCharacterData->number;

    if (person == PID_LORD && Noble_Face() != 0)
        return Noble_Face();

    if (UNIT_FACTION(unit) == FACTION_RED && gBout.fight == FIGHT_OF_RUN)
        person = Team_RealPerson(person);

    return GetCharacterData(person)->portraitId;
}

/* In place of the game's own two. Only whose face it is has changed */
int Hall_Face(struct Unit * unit)
{
    int face = FaceOf(unit);

    return face != 0 ? face : unit->pClassData->defaultPortraitId;
}

int Hall_SmallFace(struct Unit * unit)
{
    if (unit->pCharacterData->miniPortrait != 0 && FaceOf(unit) == 0)
        return SMALL_FACES + unit->pCharacterData->miniPortrait;

    return Hall_Face(unit);
}

static char * Add(char * to, int message)
{
    GetStringFromIndexInBuffer(message, to);

    while (*to != 0)
        to++;

    return to;
}

/* FALSE if they have no epithets */
bool Hall_Help(char * to)
{
    const struct Hero * hero = Hall_LeadsIn(CIRCUIT_OF(gRun.won + 1)) != 0
        ? &gRecord.hall[Hall_LeadsIn(CIRCUIT_OF(gRun.won + 1)) - 1] : NULL;

    if (hero == NULL || hero->epithets[0] == 0)
        return FALSE;

    to = Add(to, Epithet_Skill(hero->epithets[0]));

    if (hero->epithets[1] != 0)
    {
        *to++ = 1; /* the next line */
        Add(to, Epithet_Skill(hero->epithets[1]));
    }

    return TRUE;
}

/* The left half, eight dots a row with the leftmost lowest. The right one is its mirror. docs/ART.md */
CONST_DATA u32 gLaurel[8] = {
    0x000000FF, 0x00000F9F, 0x0000F9CF, 0x000FFF9F, 0x00F9CF9F, 0x0FFF9CF0, 0xF9C99F00, 0xFFFFF000,
};

#define GREEN 14 /* the palette of figures that are neither ours nor theirs */

static void PutLaurel(int x, int y, int apart, int layer)
{
    int i;

    for (i = 0; i < 2; i++)
        CallARM_PushToSecondaryOAM(OAM1_X(0x200 + x + i * apart) | (i != 0 ? OAM1_HFLIP : 0), OAM0_Y(0x100 + y), gObject_8x8,
            OAM2_CHR(LAUREL_TILE) | OAM2_LAYER(layer) | OAM2_PAL(GREEN));
}

#define CARD_WIDE 13 /* in tiles */
#define CARD_LOW 14
#define CARD_LEFT_HP 5 /* where the card at the left has the health, and the one at the top */
#define CARD_TOP_HP 3

/* At the foot of the face on the card, if it is up and shows somebody with a laurel */
static bool PutOnCard(void)
{
    struct PlayerInterfaceProc * card = Proc_Find(gProcScr_UnitDisplay_MinimugBox);
    int x, y;

    if (card == NULL || card->hideContents || card->windowQuadrant < 0
        || !Hall_Wears(GetUnit(gBmMapUnit[gBmSt.playerCursor.y][gBmSt.playerCursor.x])))
        return FALSE;

    x = card->xHp == CARD_LEFT_HP ? 0 : DISPLAY_WIDTH - CARD_WIDE * 8;
    y = card->yHp == CARD_TOP_HP ? 0 : CARD_LOW * 8;
    PutLaurel(x + 6, y + 33, 28, 0);
    return TRUE;
}

/* Two sprites around the feet, and two on the card */
void Hall_PutMarks(void)
{
    bool any = FALSE;
    int i, x, y;

    for (i = FACTION_RED + 1; i <= FACTION_RED + MOST_FIGHTERS; i++)
    {
        struct Unit * unit = GetUnit(i);

        if (!Hall_Wears(unit) || (unit->state & (US_HIDDEN | US_DEAD)) || GetUnitSpriteHideFlag(unit) != 0)
            continue;

        any = TRUE;
        x = unit->xPos * 16 - gBmSt.camera.x;
        y = unit->yPos * 16 - gBmSt.camera.y;

        if (x >= -16 && x <= DISPLAY_WIDTH && y >= -16 && y <= DISPLAY_HEIGHT)
            PutLaurel(x - 2, y + 9, 12, 2);
    }

    if (PutOnCard() || any) /* each frame, because battles draw over it */
        RegisterDataMove(gLaurel, OBJ_CHR_ADDR(LAUREL_TILE), CHR_SIZE);
}
