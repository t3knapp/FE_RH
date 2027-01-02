/* The Favorite has a roar of their own, and it buys them a second turn. And the Big Stage, with a light that wanders and
   golden statues. bosses.h */

#include "bosses.h"
#include "builds.h"
#include "classes.h"
#include "crowd.h"
#include "floor.h"
#include "powers.h"
#include "road.h"
#include "bm.h"
#include "bmmap.h"
#include "bmunit.h"

RUN_DATA struct Favorite gFavorite = { 0 };

static struct Unit * Here(void)
{
    struct Unit * unit = gFavorite.unit != 0 ? GetUnit(gFavorite.unit) : NULL;

    return Is_OnSand(unit) ? unit : NULL;
}

static void Cheer(int change)
{
    int meter = gFavorite.meter + change;

    if (gFavorite.unit != 0)
        gFavorite.meter = meter < 0 ? 0 : meter > FAVORITE_MOST ? FAVORITE_MOST : meter;
}

/* ---------------------------------------------------------------- their roar */

void Favorite_BoutBegins(void * nothing)
{
    int id;

    CpuFill16(0, &gFavorite, sizeof(gFavorite));

    for (id = FACTION_RED + 1; id <= FACTION_RED + MOST_FIGHTERS; id++)
        if (UNIT_IS_VALID(GetUnit(id)) && GetUnit(id)->pCharacterData->number == PID_FAVORITE)
            gFavorite.unit = id;

    if (gFavorite.unit != 0)
        gFavorite.meter = FAVORITE_START;
}

void Favorite_SideBegins(u8 * side)
{
    if (*side == FACTION_BLUE)
    {
        gFavorite.twice = FALSE;

        if (gPlaySt.chapterTurnNumber > 1)
            Cheer(1);
    }
    else if (gFavorite.meter >= FAVORITE_LIT && Here() != NULL)
    {
        Cheer(-FAVORITE_COSTS);
        gFavorite.twice = TRUE;
        News_Say(Here(), MSG_FAVORITE_AGAIN, 0);
    }

    if (gPlaySt.chapterIndex == ARENA_BIG_STAGE) /* the light has moved */
    {
        Floor_DrawAll();
        RenderBmMap();
    }
}

void Favorite_SeesFall(struct Fall * fall)
{
    if (!Is_Risen(fall->unit)) /* the dead are nobody's */
        Cheer(UNIT_FACTION(fall->unit) == FACTION_BLUE ? 1 : -1);
}

void Favorite_SeesStrike(struct Strike * strike)
{
    if (UNIT_FACTION(strike->from) == FACTION_RED && strike->landed && strike->crit)
        Cheer(1);
}

void Favorite_LosesStatue(void)
{
    Cheer(-1);
}

/* They have acted once. Not if they only picked something up, and go on anyway */
void Favorite_Acted(ProcPtr proc)
{
    if (gPlaySt.faction != FACTION_RED || !gFavorite.twice || gActiveUnit != Here() || Rival_IsToGoOn())
        return;

    gFavorite.twice = FALSE;
    Rival_GoesAgain(GOES_ANEW);
}

/* ---------------------------------------------------------------- the light */

static CONST_DATA u8 sMiddles[][2] = { { 7, 4 }, { 9, 6 }, { 5, 6 }, { 4, 3 }, { 9, 2 }, { 10, 4 } };

s8 Light_IsOn(int x, int y)
{
    int turn = gPlaySt.chapterTurnNumber;
    const u8 * middle = sMiddles[turn > 0 ? (turn - 1) % ARRAY_COUNT(sMiddles) : 0];

    return gPlaySt.chapterIndex == ARENA_BIG_STAGE && ABS(x - middle[0]) <= 1 && ABS(y - middle[1]) <= 1;
}

/* Where it goes once this turn is over */
bool Light_Next(int * left, int * top, int * right, int * bottom)
{
    const u8 * middle = sMiddles[gPlaySt.chapterTurnNumber % ARRAY_COUNT(sMiddles)];

    if (gPlaySt.chapterIndex != ARENA_BIG_STAGE)
        return FALSE;

    *left = middle[0] - 1;
    *top = middle[1] - 1;
    *right = middle[0] + 1;
    *bottom = middle[1] + 1;
    return TRUE;
}

static bool AnyoneInLight(int side)
{
    int i;

    for (i = side + 1; i < side + 0x40; i++)
        if (Is_OnSand(GetUnit(i)) && Light_IsOn(GetUnit(i)->xPos, GetUnit(i)->yPos))
            return TRUE;

    return FALSE;
}

/* Whoever holds it alone once both sides have moved gets 1 roar. Not ours if they only hide: then nobody watches. */
void Light_RivalsDone(ProcPtr proc)
{
    bool ours, theirs;

    if (gPlaySt.chapterIndex != ARENA_BIG_STAGE)
        return;

    ours = AnyoneInLight(FACTION_BLUE);
    theirs = AnyoneInLight(FACTION_RED);

    if (theirs && !ours)
    {
        Cheer(1);
        News_Say(NULL, MSG_LIGHT_PAYS_THEM, 0);
    }
    else if (ours && !theirs && gCrowd.attacked)
    {
        Crowd_Cheer(1);
        News_Say(NULL, MSG_LIGHT_PAYS_US, 0);
    }
    else if (ours && !theirs)
        News_Say(NULL, MSG_LIGHT_PAYS_NOT, 0);
}

void Favorite_Musters(struct Muster * muster)
{
    if (muster->stop.boss == BOSS_FAVORITE)
        Road_FillBoss(muster, 0, PID_FAVORITE, JOB_HERO, ITEM_SWORD_STEEL, 8);
}
