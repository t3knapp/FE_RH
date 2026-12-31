/* The legend in gold: on the sand, on pages, in the name box and in battle. B143 to B146. The colors of each look in
   battle are in legend_colors.c. */

#include "legend_look.h"
#include "beasts.h"
#include "bmmap.h"
#include "classes.h"
#include "ekrbattle.h"
#include "hardware.h"
#include "uichapterstatus.h"
#include "unitlistscreen.h"
#include "variables.h"

int Old_GetUnitSpritePalette(const struct Unit * unit);
void Old_UnitList_Setup(struct UnitListScreenProc * proc);
void Old_UpdateBanimFrame(void);
void Old_EfxPrepareScreenFx(void);
void Old_NewEkrGauge(void);

#define BLUE_FIGURES 0xC /* the set of colors that the player's others have on the map */
#define COLORS_ON_PAGES 0xB
#define PANEL_COLORS(side) (2 + (side))
#define GAUGE_COLORS(side) (5 + (side))
#define FIGHTER_COLORS(side) (7 + 2 * (side))

SCRATCH_DATA static u8 sSet = 0; /* where the legend's colors are on a page. Every page with figures begins with Gold_Load */

/* The four blues of every figure on the map, and their gold. The next one up is what they gleam in */
#define SHADES 4
static CONST_DATA u16 sBlues[SHADES] = { RGB(7, 7, 18), RGB(7, 10, 28), RGB(5, 20, 31), RGB(3, 30, 31) };
static CONST_DATA u8 sGolds[SHADES + 1][3] = { { 12, 5, 0 }, { 24, 12, 0 }, { 30, 19, 0 }, { 31, 27, 6 }, { 31, 31, 23 } };

/* How far up it is in each part of a gleam, out of 20 */
#define GLEAM_EVERY 128 /* frames */
#define GLEAM_PART 5    /* frames */
#define GLEAM_PARTS 5
#define GLEAM_FULL 20
static CONST_DATA u8 sGleam[GLEAM_PARTS] = { 7, 14, 20, 14, 7 };

static CONST_DATA struct Swap sBox[] = {
    { RGB(31, 31, 31), RGB(31, 29, 21) }, { RGB(29, 31, 30), RGB(31, 29, 18) }, { RGB(28, 30, 29), RGB(31, 28, 14) },
    { RGB(25, 28, 28), RGB(31, 27, 10) }, { RGB(22, 26, 26), RGB(30, 25, 6) },  { RGB(18, 24, 25), RGB(29, 23, 3) },
    { RGB(13, 17, 23), RGB(30, 25, 5) },  { RGB(12, 15, 22), RGB(29, 24, 4) },  { RGB(10, 13, 20), RGB(27, 21, 1) },
    { RGB(9, 11, 19), RGB(26, 20, 0) },   { RGB(8, 9, 18), RGB(25, 19, 0) },    { RGB(7, 7, 16), RGB(22, 16, 0) },
    { 0 },
};

static CONST_DATA struct Swap sPanel[] = {
    { RGB(25, 28, 28), RGB(31, 29, 17) }, { RGB(22, 26, 26), RGB(31, 29, 17) }, { RGB(18, 24, 25), RGB(31, 27, 11) },
    { RGB(13, 17, 21), RGB(29, 24, 4) },  { RGB(12, 15, 20), RGB(28, 23, 3) },  { RGB(10, 13, 19), RGB(27, 21, 1) },
    { RGB(9, 11, 18), RGB(25, 19, 0) },   { RGB(8, 9, 17), RGB(24, 18, 0) },    { RGB(7, 7, 16), RGB(22, 16, 0) },
    { 0 },
};

static CONST_DATA struct Swap sGauge[] = {
    { RGB(12, 24, 31), RGB(31, 27, 11) },
    { RGB(19, 30, 31), RGB(31, 29, 17) },
    { RGB(11, 22, 28), RGB(31, 27, 7) },
    { 0 },
};

bool Is_Legend(struct Unit * unit)
{
    struct Mate * mate;

    if (!Is_OurPerson(unit))
        return FALSE;

    mate = Team_Mate(unit);
    return Is_Beast(unit) ? Beast_Legend(mate) != FORM_NONE : mate->legend != 0;
}

static void SwapColors(u16 * colors, const struct Swap * swaps)
{
    int i;
    const struct Swap * swap;

    for (i = 1; i < 16; i++)
        for (swap = swaps; swap->from != 0; swap++)
            if (colors[i] == swap->from)
            {
                colors[i] = swap->to;
                break;
            }
}

/* ---------------------------------------------------------------- on the map and on pages */

static void PutShades(int set, int up)
{
    u16 * colors = PAL_OBJ(set);
    int i, k, part[3], shade;

    /* the first is what is clear */
    for (i = 1; i < 16; i++)
    {
        colors[i] = PAL_OBJ(BLUE_FIGURES)[i];
        for (shade = 0; shade < SHADES; shade++)
        {
            if (PAL_OBJ(BLUE_FIGURES)[i] != sBlues[shade])
                continue;
            for (k = 0; k < 3; k++)
                part[k] = (sGolds[shade][k] * (GLEAM_FULL - up) + sGolds[shade + 1][k] * up) / GLEAM_FULL;
            colors[i] = RGB(part[0], part[1], part[2]);
        }
    }

    EnablePaletteSync();
}

/* A page may still be running when it brings the map back, and the figures come back before their colors. But the map's
   own drawing is only held up while the page can be seen */
static int LegendsSet(void)
{
    return gBmSt.gameGfxSemaphore != 0 ? sSet : COLORS_OF_LEGEND;
}

/* Two pages have something else in the legend's set, and leave that of a fourth army free. This one, about the fight,
   has it there already, and loads everyone's colors again for each side. The last time is for the map: a battle holds up
   its drawing too, and must not find the page's set here */
void Gold_Load(void)
{
    bool isPageUp = gBmSt.gameGfxSemaphore != 0 && Proc_Find(gProcScr_ChapterStatusScreen) != NULL;

    sSet = isPageUp ? COLORS_ON_PAGES : COLORS_OF_LEGEND;
    PutShades(LegendsSet(), 0);
}

struct GleamProc
{
    PROC_HEADER;
    int time;
};

static void Gleam_Init(struct GleamProc * proc)
{
    proc->time = 0;
}

static void Gleam_Loop(struct GleamProc * proc)
{
    int time = ++proc->time % GLEAM_EVERY;

    if (time % GLEAM_PART == 0 && time / GLEAM_PART <= GLEAM_PARTS)
        PutShades(COLORS_OF_LEGEND, time / GLEAM_PART == GLEAM_PARTS ? 0 : sGleam[time / GLEAM_PART]);
}

static CONST_DATA struct ProcCmd sProc_Gleam[] = {
    PROC_END_DUPLICATES,
    PROC_MARK(PROC_MARK_DISP), /* the game stops these while another screen is up */
    PROC_SLEEP(0),
    PROC_CALL(Gleam_Init),
    PROC_REPEAT(Gleam_Loop),
    PROC_END
};

void Gold_StartsToGleam(void)
{
    Proc_Start(sProc_Gleam, PROC_TREE_3);
}

/* The list of the team only loads its headings' colors now, into the legend's set and the next */
void Gold_OnList(struct UnitListScreenProc * proc)
{
    Old_UnitList_Setup(proc);
    sSet = COLORS_ON_PAGES;
    PutShades(sSet, 0);
}

int Gold_OnSand(const struct Unit * unit)
{
    if (Is_Legend((struct Unit *) unit))
        return LegendsSet();

    return Old_GetUnitSpritePalette(unit);
}

/* It is only told the side. The box is always about whoever is under the cursor */
void Gold_NameBox(int faction, int palette)
{
    int there = gBmMapUnit[gBmSt.playerCursor.y][gBmSt.playerCursor.x];

    if (faction == FACTION_BLUE)
        ApplyPalette(gPal_PlayerInterface_Blue, palette);
    if (faction == FACTION_RED)
        ApplyPalette(gPal_PlayerInterface_Red, palette);
    if (faction == FACTION_GREEN)
        ApplyPalette(gPal_PlayerInterface_Green, palette);

    if (faction == FACTION_BLUE && there != 0 && Is_Legend(GetUnit(there)))
        SwapColors(PAL_BG(palette), sBox);
}

/* ---------------------------------------------------------------- in battle */

static bool IsLegendOn(int side)
{
    struct BattleUnit * fighter = side == EKR_POS_L ? gpEkrBattleUnitLeft : gpEkrBattleUnitRight;

    return gBanimValid[side] == TRUE && Is_Legend(&fighter->unit);
}

/* How many colors a look changes, or 0 if one of them isn't there */
static int CountIfAll(const u16 * colors, const struct Swap * swaps)
{
    int i, count;

    for (count = 0; swaps[count].from != 0; count++)
    {
        for (i = 1; i < 16 && colors[i] != swaps[count].from; i++)
            ;
        if (i == 16)
            return 0;
    }

    return count;
}

static const struct GoldLook * FindLook(int job, const u16 * colors)
{
    const struct GoldLook * look;
    const struct GoldLook * best = NULL;
    int count, most = 0;

    for (look = gGoldLooks; look->job != 0; look++)
    {
        count = look->job == job ? CountIfAll(colors, look->swaps) : 0;
        if (count > most)
        {
            most = count;
            best = look;
        }
    }

    return best;
}

void Gold_InBattle(void)
{
    int side;

    Old_UpdateBanimFrame();

    for (side = EKR_POS_L; side <= EKR_POS_R; side++)
    {
        struct BattleUnit * fighter = side == EKR_POS_L ? gpEkrBattleUnitLeft : gpEkrBattleUnitRight;
        const struct GoldLook * look;

        if (!IsLegendOn(side))
            continue;

        look = FindLook(UNIT_CLASS_ID(&fighter->unit), gpEfxUnitPaletteBackup[side]);
        if (look != NULL)
        {
            /* the game copies from there again after each flash */
            SwapColors(gpEfxUnitPaletteBackup[side], look->swaps);
            SwapColors(PAL_OBJ(FIGHTER_COLORS(side)), look->swaps);
        }
    }

    EnablePaletteSync();
}

void Gold_Panels(void)
{
    int side;

    Old_EfxPrepareScreenFx();

    for (side = EKR_POS_L; side <= EKR_POS_R; side++)
        if (IsLegendOn(side))
            SwapColors(PAL_BG(PANEL_COLORS(side)), sPanel);
}

void Gold_Gauge(void)
{
    int side;

    Old_NewEkrGauge();

    for (side = EKR_POS_L; side <= EKR_POS_R; side++)
        if (IsLegendOn(side))
            SwapColors(PAL_OBJ(GAUGE_COLORS(side)), sGauge);
}
