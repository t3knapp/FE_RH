/* The map of a circuit (PATH.md, "What you know"). Seven stops with the ways between them, and below, what is
   known about the one under the hand. Who waits there is only shown for the next round. */

#include "road.h"
#include "gambler.h"
#include "bosses.h"
#include "classes.h"
#include "deeds.h"
#include "figures.h"
#include "hall.h"
#include "quarters.h"
#include "bm.h"
#include "bmio.h"
#include "chapterdata.h"
#include "bmitem.h"
#include "bmudisp.h"
#include "bmlib.h"
#include "ctc.h"
#include "fontgrp.h"
#include "hardware.h"
#include "icon.h"
#include "soundwrapper.h"
#include "constants/songs.h"
#include "uiutils.h"
#include "functions.h"

#define COLUMN_OF(place) ((place) / 3)
#define NODE_X(place) (40 + COLUMN_OF(place) * 72)
#define NODE_Y(place) ((place) == STOP_BIG ? 40 : 16 + (place) % 3 * 24)

#define BOX_TOP 10 /* in tiles, the box with the words */
#define BOX_HIGH 10
#define DANGER_X 10 /* in tiles, at the top */
#define GOAL_X 17
#define PRIZE_X 18 /* and in the box */
#define TRAIT_X 21
#define FIGHTERS_Y 136
#define FIGHTERS_APART(count) ((count) > 5 ? 4 : 5) /* in tiles, so that MUSTER_MOST fit */

#define DOT_TILE 0x200
#define FAINT_TILE 0x201
#define PIP_TILE 0x202
#define LEAF_TILE 0x203 /* the laurel */
#define GEAR_X 21 /* in tiles, in the box: what the Old Champion carries beside their weapon */
#define OLD_NAME_X 23
#define CHARM_X 23
#define NAMES_WIDE 144 /* dots, for whoever is from the hall */
#define DOTS 7

#define THEIRS 0xD000 /* the palettes of figures on the map */
#define GRAY 0xF000
#define GREEN 0xE000
#define DARKEST 16
#define NO_STOP 0xFF

struct RoadMap
{
    u8 at; /* the stop under the hand */
    u8 circuit;
    struct Stop stops[STOPS];
    struct Muster muster; /* who waits there. count is 0 unless it is next */
    u16 title, below; /* MSG_: the first words of the box, and those below */
    u8 laurel; /* the stop where someone from the hall waits or the Old Champion does, or NO_STOP */
};

/* What is on the screen. Tests read it. */
SCRATCH_DATA struct RoadMap gRoadMap = { 0 };

SCRATCH_DATA u16 gRoadGoal = 0; /* MSG_: what wins the bout under the hand */

struct RoadProc
{
    PROC_HEADER;
    u8 dark;
    u8 asksForTeam; /* Start: the page of the team, and then the map again */
    u8 lessons; /* how many more the old gambler may give */
    u8 listens; /* he is talking, or was until now */
};

/* A look for each type of team, and for each prize */
static CONST_DATA u8 sLooks[] = {
    JOB_SPEAR, JOB_ARCHER, JOB_SHIELD, JOB_TRAPPER, JOB_BLADE, JOB_HEXER, JOB_ENCHANTER, JOB_HOUND, JOB_HERO, JOB_WARRIOR,
    JOB_LORD, JOB_HERO,
};

/* A boss looks as they do on the sand */
static CONST_DATA u8 sBossLooks[] = {
    [BOSS_COLLECTOR] = JOB_GENERAL,
    [BOSS_BEAST_PIT] = JOB_HOUND,
    [BOSS_TWINS] = JOB_SPEAR,
    [BOSS_FAVORITE] = JOB_HERO,
};

static CONST_DATA u8 sPrizes[] = {
    ITEM_GOLDGEM, ITEM_HEROCREST, ITEM_BOOSTER_SKL, ITEM_CHESTKEY, ITEM_REDGEM, ITEM_VULNERARY, ITEM_RED_RIBBON,
};

static CONST_DATA u16 sDangers[] = { 0, MSG_DANGER_1, MSG_DANGER_2, MSG_DANGER_3 };

/* On a way from or to the stop under the hand, on any other way, and for danger */
static CONST_DATA u32 sDots[3][8] = {
    { 0, 0, 0x00033000, 0x00333300, 0x00333300, 0x00033000, 0, 0 },
    { 0, 0, 0, 0x000FF000, 0x000FF000, 0, 0, 0 },
    { 0, 0x00FFFF00, 0x0F9999F0, 0x0F9999F0, 0x0F9999F0, 0x0F9999F0, 0x00FFFF00, 0 },
};

/* Whether they can still fight there */
static bool IsAhead(int place)
{
    int round = gRun.won % BOUTS_A_CIRCUIT;

    return COLUMN_OF(place) == round ? Road_IsOpen(place) : COLUMN_OF(place) > round;
}

static void Words(int x, int y, int color, const char * text)
{
    int width = (GetStringTextLen(text) + 7) / 8;

    PutDrawText(NULL, TILEMAP_LOCATED(gBG0TilemapBuffer, x, y), color, 0, width, text);
}

static void Say(int x, int y, int color, int message)
{
    Words(x, y, color, GetStringFromIndex(message));
}

/* ---------------------------------------------------------------- the box */

static void AddTo(char * text, int message)
{
    while (*text != 0)
        text++;

    GetStringFromIndexInBuffer(message, text);
}

/* "Vesper, the Ox, the Closer", or only one of them if there is no room */
static void Hero_Draw(int x, int y, const struct Hero * hero)
{
    char text[64];
    int i;

    GetStringFromIndexInBuffer(GetCharacterData(hero->as.person)->nameTextId, text);

    for (i = 0; i < 2 && hero->epithets[i] != 0; i++)
    {
        char * end = text;

        while (*end != 0)
            end++;

        AddTo(text, MSG_ROAD_COMMA);
        AddTo(text, Epithet_Name(hero->epithets[i]));

        if (GetStringTextLen(text) > NAMES_WIDE)
            *end = 0;
    }

    Words(x, y, TEXT_COLOR_SYSTEM_GOLD, text);
}

/* "Enzo, the Ox", or "Enzo and Vance" */
static void Captain_Draw(int x, int y)
{
    const struct Muster * muster = &gRoadMap.muster;
    bool two = muster->stop.type == TEAM_TWO_CAPTAINS;
    char text[48];

    GetStringFromIndexInBuffer(GetCharacterData(PID_ENZO + muster->name)->nameTextId, text);
    AddTo(text, two ? MSG_ROAD_AND : MSG_ROAD_COMMA);
    AddTo(text, two ? GetCharacterData(PID_ENZO + muster->second)->nameTextId : Epithet_Name(muster->epithet));

    Words(x, y, muster->isBack ? TEXT_COLOR_SYSTEM_GREEN : TEXT_COLOR_SYSTEM_GOLD, text);
}

static void Box_Draw(void)
{
    const struct Stop * stop = &gRoadMap.stops[gRoadMap.at];
    int y = BOX_TOP + 1;
    int i;

    TileMap_FillRect(TILEMAP_LOCATED(gBG0TilemapBuffer, 1, y), 28, BOX_HIGH - 3, 0);

    /* Only the words at the top stay as they are */
    ResetTextFont();
    TileMap_FillRect(TILEMAP_LOCATED(gBG0TilemapBuffer, 1, 0), DANGER_X - 2, 1, 0);

    if (Road_NeedsFriend(gRoadMap.at))
        Say(1, 0, TEXT_COLOR_SYSTEM_GREEN, MSG_ROAD_FRIEND);
    else
    {
        Say(1, 0, TEXT_COLOR_SYSTEM_WHITE, MSG_CIRCUIT);
        Words(8, 0, TEXT_COLOR_SYSTEM_BLUE, gRoadMap.circuit == 1 ? "1" : gRoadMap.circuit == 2 ? "2" : "3");
    }

    gRoadGoal = stop->kind == BOUT_CAPTAIN ? MSG_ROAD_GOAL_CAPTAIN : MSG_ROAD_GOAL_ALL;
    TileMap_FillRect(TILEMAP_LOCATED(gBG0TilemapBuffer, DANGER_X, 0), 29 - DANGER_X, 1, 0);
    Say(GOAL_X, 0, TEXT_COLOR_SYSTEM_WHITE, gRoadGoal);

    /* A big bout says its rule, and that there is none if it has no boss */
    gRoadMap.title = stop->type == TEAM_BOSS ? gRoadWords.bosses[stop->boss] : gRoadWords.types[stop->type];
    if (stop->type == TEAM_GIANT)
        gRoadMap.title = MSG_ROAD_GIANT;
    gRoadMap.below = stop->type == TEAM_BOSS ? gRoadWords.bossRules[stop->boss] : sDangers[stop->danger];

    Say(2, y, TEXT_COLOR_SYSTEM_GOLD, gRoadMap.title);
    Say(12, y, TEXT_COLOR_SYSTEM_WHITE, GetROMChapterStruct(stop->arena)->chapTitleTextId);

    if (stop->type == TEAM_BOSS)
        Say(2, y + 2, TEXT_COLOR_SYSTEM_WHITE, gRoadMap.below);
    else
    {
        Say(DANGER_X, 0, TEXT_COLOR_SYSTEM_GOLD, gRoadMap.below);
        Say(gRoadMap.muster.hero != 0 ? CHARM_X : PRIZE_X, y + 2, TEXT_COLOR_SYSTEM_BLUE, gRoadWords.prizes[stop->prize]);
    }

    /* Who the Old Champion is, and what they carry, can be read from the circuit's first day on (B78) */
    if (stop->boss == BOSS_OLD_CHAMPION)
    {
        Say(OLD_NAME_X, y, TEXT_COLOR_SYSTEM_GOLD, GetCharacterData(gChampion.person)->nameTextId);

        for (i = 0; i < ARRAY_COUNT(gChampion.items); i++)
            if (gChampion.items[i] != 0)
                DrawIcon(TILEMAP_LOCATED(gBG0TilemapBuffer, GEAR_X + i * 2, y + 4), GetItemIconId(gChampion.items[i]), OAM2_PAL(4));
    }

    if (gRoadMap.muster.count != 0)
    {
        if (gRoadMap.muster.hero != 0)
            Hero_Draw(4, y + 2, &gRecord.hall[gRoadMap.muster.hero - 1]);
        else if (stop->type != TEAM_BOSS)
            Captain_Draw(2, y + 2);
        Say(2, y + 4, TEXT_COLOR_SYSTEM_GREEN, gRoadWords.demands[stop->demand]);
        if (gRoadMap.muster.trait != TRAIT_NONE)
            Say(TRAIT_X, y + 4, TEXT_COLOR_SYSTEM_WHITE, gRoadWords.traits[gRoadMap.muster.trait]);
    }
    else if (stop->boss != BOSS_OLD_CHAMPION)
        Say(2, y + 4, TEXT_COLOR_SYSTEM_GRAY, IsAhead(gRoadMap.at) ? MSG_ROAD_LATER : MSG_ROAD_SHUT);

    BG_EnableSyncByMask(BG0_SYNC_BIT);
}

/* The hand comes to a stop */
static void LookAt(int place)
{
    int i, apart;

    gRoadMap.at = place;

    if (Road_IsOpen(place))
        Road_Muster(&gRoadMap.muster, gRun.won + 1, place);
    else
        gRoadMap.muster.count = 0;

    Box_Draw();

    apart = FIGHTERS_APART(gRoadMap.muster.count);

    for (i = 0; i < gRoadMap.muster.count; i++)
        DrawIcon(TILEMAP_LOCATED(gBG0TilemapBuffer, 3 + i * apart, FIGHTERS_Y / 8),
            GetItemIconId(gRoadMap.muster.rivals[i].items[0]), OAM2_PAL(4));
}

/* ---------------------------------------------------------------- every frame */

/* Whether the team can still come this way */
static bool IsWay(int from, int to)
{
    int round = gRun.won % BOUTS_A_CIRCUIT;

    if (to != STOP_BIG && !ROAD_LEADS(from, to)) /* unless a friend helps, or did */
        return from == gRun.round1 && (Road_NeedsFriend(to) || (round == 2 && to == gRun.round2));

    if (COLUMN_OF(from) == 0)
        return round == 0 || (from == gRun.round1 && (round == 1 || to == gRun.round2));

    return round == 0 || (round == 1 ? ROAD_LEADS(gRun.round1, from) : from == gRun.round2);
}

static void PutWay(int from, int to)
{
    int x = NODE_X(from) + 42;
    int y = NODE_Y(from) + 4;
    int wide = NODE_X(to) - 10 - x;
    int high = NODE_Y(to) + 4 - y;
    int tile = from == gRoadMap.at || to == gRoadMap.at ? DOT_TILE : FAINT_TILE;
    int i;

    for (i = 0; i < DOTS; i++)
        PutSprite(6, x + wide * i / DOTS, y + high * i / DOTS, gObject_8x8, OAM2_CHR(tile) | OAM2_LAYER(2));
}

static void PutLaurel(int x, int y, int apart)
{
    int i;

    for (i = 0; i < 2; i++)
        PutSprite(3, x + i * apart, y, i != 0 ? gObject_8x8_HFlipped : gObject_8x8, OAM2_CHR(LEAF_TILE) | OAM2_LAYER(0) | GREEN);
}

/* Around whoever is back from the hall, and by their name in the box */
SCRATCH_DATA static u8 sBoxIsHis = 0; /* the old gambler talks where the box was */

static void PutLaurels(void)
{
    int at = gRoadMap.laurel;

    if (at == NO_STOP)
        return;

    PutLaurel(NODE_X(at) - 2, NODE_Y(at) + 9, 12);

    if (gRoadMap.at != at || sBoxIsHis)
        return;

    if (at == STOP_BIG)
        PutLaurel(OLD_NAME_X * 8 - 17, (BOX_TOP + 1) * 8 + 4, 8);
    else if (gRoadMap.muster.hero != 0)
        PutLaurel(15, (BOX_TOP + 3) * 8 + 4, 8);
}

/* The real person behind someone who waits there */
static int WhoIs(const struct Muster * muster, int i)
{
    int person = muster->rivals[i].person;

    if (person == PID_OLD_CHAMPION)
        return gChampion.person;

    if (muster->hero != 0 && person == PID_CAPTAIN)
        return gRecord.hall[muster->hero - 1].as.person;

    return person == PID_CAPTAIN ? PID_ENZO + muster->name : person == PID_CAPTAIN_TWO ? PID_ENZO + muster->second : person;
}

static int WithTheirFigure(int job, int person)
{
    return job | (Look_IsWoman(person) ? A_WOMAN : 0);
}

/* About 90 sprites. The game has room for 128 and hangs past that, so only once a frame. */
static void Road_Show(void)
{
    int i, j;
    const struct Muster * muster = &gRoadMap.muster;

    DisplayUiHand(NODE_X(gRoadMap.at) - 2, NODE_Y(gRoadMap.at));

    for (i = 0; i < STOPS; i++)
    {
        const struct Stop * stop = &gRoadMap.stops[i];

        if (i != STOP_BIG || !sBoxIsHis) /* behind his head, and would stick out of it */
            PutUnitSpriteForClassId(4, NODE_X(i), NODE_Y(i), (IsAhead(i) ? THEIRS : GRAY) | OAM2_LAYER(2),
                stop->boss == BOSS_OLD_CHAMPION ? WithTheirFigure(gChampion.job, gChampion.person) : stop->boss ? sBossLooks[stop->boss]
                : sLooks[stop->type]);

        for (j = 0; j < stop->danger && stop->type != TEAM_BOSS; j++)
            PutSprite(5, NODE_X(i) + 34, NODE_Y(i) + 9 - j * 6, gObject_8x8, OAM2_CHR(PIP_TILE) | OAM2_LAYER(2) | THEIRS);

        for (j = i + 1; i < STOP_BIG && j < STOPS; j++)
            if (COLUMN_OF(j) == COLUMN_OF(i) + 1 && IsWay(i, j))
                PutWay(i, j);
    }

    for (i = 0; i < muster->count && !sBoxIsHis; i++)
        PutUnitSpriteForClassId(4, 8 + i * 8 * FIGHTERS_APART(muster->count), FIGHTERS_Y, THEIRS | OAM2_LAYER(1),
            WithTheirFigure(muster->rivals[i].job, WhoIs(muster, i)));

    PutLaurels();
    SyncUnitSpriteSheet();
}

static void Road_Draw(ProcPtr proc)
{
    int i;
    struct RoadProc * road = proc;

    SetupBackgrounds(NULL);
    SetBlendDarken(DARKEST);
    SetBlendTargetA(1, 1, 1, 1, 1);
    SetBlendBackdropA(1);
    road->dark = DARKEST;

    ApplySystemGraphics();
    LoadUiFrameGraphics();
    StartMuralBackground(proc, NULL, -1);
    ResetUnitSprites();
    ApplyUnitSpritePalettes();
    RegisterDataMove(sDots, OBJ_CHR_ADDR(DOT_TILE), sizeof(sDots));
    RegisterDataMove(gLaurel, OBJ_CHR_ADDR(LEAF_TILE), CHR_SIZE);

    gRoadMap.circuit = CIRCUIT_OF(gRun.won + 1);

    gRoadMap.laurel = Hall_LeadsIn(gRoadMap.circuit) != 0 ? Road_BloodAt(gRoadMap.circuit) : NO_STOP;
    if (gRoadMap.circuit == 3 && Road_HasOldChampion())
        gRoadMap.laurel = STOP_BIG;

    for (i = 0; i < STOPS; i++)
    {
        Road_StopAt(&gRoadMap.stops[i], gRoadMap.circuit, i);
        DrawIcon(TILEMAP_LOCATED(gBG0TilemapBuffer, NODE_X(i) / 8 + 2, NODE_Y(i) / 8),
            GetItemIconId(sPrizes[gRoadMap.stops[i].prize]), OAM2_PAL(4));
    }

    DrawUiFrame2(0, BOX_TOP, 30, BOX_HIGH, 0);

    for (i = 0; !Road_IsOpen(i) || Road_NeedsFriend(i); i++)
        ;

    LookAt(i);
    SetDispEnable(1, 1, 1, 1, 1);
    BG_EnableSyncByMask(BG0_SYNC_BIT | BG1_SYNC_BIT | BG3_SYNC_BIT);
}

static void Road_Lighten(struct RoadProc * proc)
{
    Road_Show();
    SetBlendDarken(--proc->dark);

    if (proc->dark == 0)
        Proc_Break(proc);
}

static void Road_Darken(struct RoadProc * proc)
{
    Road_Show();
    SetBlendDarken(++proc->dark);

    if (proc->dark == DARKEST)
        Proc_Break(proc);
}

static int Neighbor(int place, int keys)
{
    if (keys & DPAD_LEFT)
        return place == STOP_BIG ? 4 : place >= 3 ? place - 3 : place;
    if (keys & DPAD_RIGHT)
        return place == STOP_BIG ? place : place >= 3 ? STOP_BIG : place + 3;
    if (place == STOP_BIG)
        return place;
    if (keys & DPAD_UP)
        return place % 3 == 0 ? place + 2 : place - 1;
    if (keys & DPAD_DOWN)
        return place % 3 == 2 ? place - 2 : place + 1;
    return place;
}

/* While he talks the map goes on above him */
static CONST_DATA struct ProcCmd sProc_RoadBehind[] = {
    PROC_REPEAT(Road_Show),
    PROC_END
};

SCRATCH_DATA static struct Text sHisLines[2] = { 0 };

static bool Road_Listens(struct RoadProc * proc)
{
    int i;

    if (proc->listens)
    {
        proc->listens = FALSE;
        sBoxIsHis = FALSE;
        Proc_EndEach(sProc_RoadBehind);
        DrawUiFrame2(0, BOX_TOP, 30, BOX_HIGH, 0);
        LookAt(gRoadMap.at);
        BG_EnableSyncByMask(BG1_SYNC_BIT);
    }

    if (proc->lessons == 0)
        return FALSE;

    if (!Gambler_Speaks(AT_ROAD, sHisLines, proc))
    {
        proc->lessons = 0;
        return FALSE;
    }

    proc->lessons--;
    proc->listens = TRUE;
    sBoxIsHis = TRUE;
    TileMap_FillRect(TILEMAP_LOCATED(gBG0TilemapBuffer, 0, BOX_TOP), 29, BOX_HIGH - 1, 0);
    TileMap_FillRect(TILEMAP_LOCATED(gBG1TilemapBuffer, 0, BOX_TOP), 29, BOX_HIGH - 1, 0);
    for (i = 0; i < 2; i++) /* behind the words at the top, which stay */
        InitText(&sHisLines[i], 27);
    Proc_Start(sProc_RoadBehind, proc); /* from this frame on */
    return TRUE;
}

static void Road_Choose(struct RoadProc * proc)
{
    int to;

    if (Road_Listens(proc))
        return;

    to = Neighbor(gRoadMap.at, gKeyStatusPtr->repeatedKeys);

    if (to != gRoadMap.at)
    {
        PlaySoundEffect(SONG_SE_SYS_CURSOR_UD1);
        LookAt(to);
    }
    else if (gKeyStatusPtr->newKeys & A_BUTTON)
    {
        if (Road_IsOpen(to))
        {
            int round = gRun.won % BOUTS_A_CIRCUIT;

            PlaySoundEffect(SONG_SE_SYS_WINDOW_SELECT1);
            if (Road_NeedsFriend(to))
                gQuarters.used = TRUE;
            gRun.stop = to;
            if (round == 0)
                gRun.round1 = to;
            if (round == 1)
                gRun.round2 = to;
            Proc_Break(proc);
        }
        else
            PlaySoundEffect(SONG_6C);
    }
    else if (gKeyStatusPtr->newKeys & START_BUTTON)
    {
        PlaySoundEffect(SONG_SE_SYS_WINDOW_SELECT1);
        proc->asksForTeam = TRUE;
        Proc_Break(proc);
    }

    Road_Show();
}

static void Road_Leave(ProcPtr proc)
{
    EndMuralBackground();
    SetDispEnable(0, 0, 0, 0, 0);
    ResetUnitSprites();
}

static void Road_Begin(struct RoadProc * proc)
{
    proc->asksForTeam = FALSE;
    proc->lessons = LESSONS_A_PAGE;
    proc->listens = FALSE;
    sBoxIsHis = FALSE;
}

static void Road_OpensTeam(struct RoadProc * proc)
{
    if (!proc->asksForTeam)
    {
        Proc_End(proc);
        return;
    }

    Ahead_Open(proc);
}

static CONST_DATA struct ProcCmd sProc_Road[] = {
    PROC_LABEL(0),
    PROC_CALL(Road_Begin),
    PROC_CALL(Road_Draw),
    PROC_REPEAT(Road_Lighten),
    PROC_REPEAT(Road_Choose),
    PROC_REPEAT(Road_Darken),
    PROC_CALL(Road_Leave),
    PROC_SLEEP(1),
    PROC_CALL(Road_OpensTeam),
    PROC_SLEEP(1),
    PROC_GOTO(0),
    PROC_END
};

void Road_Open(ProcPtr proc)
{
    Proc_StartBlocking(sProc_Road, proc);
}
