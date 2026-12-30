/* The battle screen, right after the blows: the meter drops in with what the attack earned, for about a second. */

#include "crowd_look.h"
#include "rules.h"
#include "anime.h"
#include "bmlib.h"
#include "ctc.h"
#include "ekrbattle.h"
#include "hardware.h"
#include "pictures.h"

void Old_ekrNewEkrPopup(struct ProcEkrBattle * proc);

#define LEFT 96
#define TOP 0
#define HIGH 32 /* the plate, and under it what was earned */
#define LAYER 0

#define PLUS_LEFT 15
#define PLUS_TOP 16
#define PLUS_WIDE 3 /* tiles */

#define FRAMES 64
#define SLIDES 4 /* frames, in and out */
#define COUNTS 16 /* so many frames in, the total changes */

SCRATCH_DATA static u8 sFrame = 0; /* 0: it isn't on */
SCRATCH_DATA static u8 sEarned = 0;
SCRATCH_DATA static u8 sTotal = 0;

static CONST_DATA u16 sWide[] = { 1, OAM0_SHAPE_32x16, OAM1_SIZE_32x16, 0 };

static const u32 * CONST_DATA sPlus[] = {
    gPicture_PLUS_1, gPicture_PLUS_2, gPicture_PLUS_3, gPicture_PLUS_4, gPicture_PLUS_5,
    gPicture_PLUS_6, gPicture_PLUS_7, gPicture_PLUS_8, gPicture_PLUS_9,
};

/* What will be paid for whoever is down. They only fall once the map is back. */
static int StillToCome(struct Unit * unit, struct Unit * by)
{
    struct FallPays pays;

    if (unit == NULL || unit->curHP != 0)
        return 0;

    pays.fall.unit = unit;
    pays.fall.by = by;
    pays.fall.how = HARM_STRIKE;
    pays.fall.spared = FALSE;
    pays.roar = 0;
    Tell_fall_pays(&pays);

    return pays.roar;
}

static void Put(void)
{
    int y = TOP;

    if (sFrame <= SLIDES)
        y -= (SLIDES + 1 - sFrame) * HIGH / (SLIDES + 1);
    else if (sFrame > FRAMES - SLIDES)
        y -= (sFrame - (FRAMES - SLIDES)) * HIGH / (SLIDES + 1);

    if (sFrame == COUNTS)
        Meter_Draw(sTotal, sEarned, FALSE);

    Meter_Upload();
    Meter_Put(LEFT, OAM0_Y(y), COLORS_IN_BATTLE, LAYER, FALSE);

    if (sFrame >= COUNTS)
    {
        Picture_Upload(sPlus[sEarned - 1], TILE_EARNED, PLUS_WIDE);
        RegisterFillTile(0, OBJ_CHR_ADDR(TILE_EARNED + PLUS_WIDE), CHR_SIZE); /* the figure is one tile wider */
        RegisterFillTile(0, OBJ_CHR_ADDR(TILE_EARNED + PLUS_WIDE + 0x20), CHR_SIZE);
        CallARM_PushToSecondaryOAM(LEFT + PLUS_LEFT, OAM0_Y(y + PLUS_TOP), sWide,
            OAM2_CHR(TILE_EARNED) | OAM2_PAL(COLORS_IN_BATTLE) | OAM2_LAYER(LAYER));
    }
}

/* The next step of the battle screen once the last blow is done, and called again until it goes on */
void Battle_ShowsEarned(struct ProcEkrBattle * proc)
{
    int before = Crowd_EarnedSoFar();

    if (Rules_ExchangeEnds())
    {
        struct Unit * actor = GetUnit(gBattleActor.unit.index);
        struct Unit * target = GetUnit(gBattleTarget.unit.index);
        int more = Crowd_WouldPay(StillToCome(actor, target) + StillToCome(target, actor));

        sTotal = gCrowd.roar + more;
        sEarned = Crowd_EarnedSoFar() - before + more;
        sFrame = 0;

        if (sEarned > ARRAY_COUNT(sPlus))
            sEarned = ARRAY_COUNT(sPlus);

        if (sEarned != 0)
        {
            sFrame = 1;
            ApplyPalette(gColors_crowd, 0x10 + COLORS_IN_BATTLE);
            Meter_Draw(sTotal - sEarned, 0, FALSE);
        }
    }

    if (sFrame == 0)
    {
        Old_ekrNewEkrPopup(proc);
        return;
    }

    Put();
    sFrame = sFrame == FRAMES ? 0 : sFrame + 1;
}
