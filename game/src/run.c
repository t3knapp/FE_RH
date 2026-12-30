/* The run and its dice. */

#include "run.h"
#include "quarters.h"
#include "bosses.h"
#include "bmsave.h"
#include "bm.h"

void Old_UndeployEveryone(void);

RUN_DATA struct Run gRun = { 0 };

void Run_Save(void)
{
    WriteSuspendSave(SAVE_ID_SUSPEND);
}

/* Mixes so that neighbors have nothing in common */
static u32 Stir(u32 n)
{
    n = (n ^ (n >> 16)) * 0x45D9F3B;
    n = (n ^ (n >> 16)) * 0x45D9F3B;
    return n ^ (n >> 16);
}

void Dice_Start(struct Dice * dice, int purpose, int which)
{
    dice->state = Stir(Stir(gRun.seed + purpose * 0x9E3779B9) + which);
}

int Dice_Roll(struct Dice * dice, int below)
{
    dice->state += 0x9E3779B9;
    return (Stir(dice->state) >> 8) % below;
}

void Dice_Shuffle(struct Dice * dice, u8 * list, int size)
{
    int i;

    for (i = size - 1; i > 0; i--)
    {
        int j = Dice_Roll(dice, i + 1);
        u8 kept = list[i];

        list[i] = list[j];
        list[j] = kept;
    }
}

/* ---------------------------------------------------------------- in and out of a bout */

/* Everyone on the sand, ours at the starts of this arena in the order of the team */
void Run_FillArena(void)
{
    struct Muster muster;
    const struct Starts * starts = gStarts;
    int i, placed = 0;

    gRun.step = STEP_FIGHT;

    while (starts->arena != gPlaySt.chapterIndex)
        starts++;

    for (i = 0; i < gRun.size; i++)
    {
        struct Unit * unit = Team_Get(i);
        struct Mate * mate = Team_Mate(unit);

        if (!Bench_Stands(i))
            continue;

        if (mate->hurt)
        {
            unit->curHP = Quarters_Are(QUARTERS_COT) ? unit->maxHP : (unit->maxHP + 1) / 2;
            mate->hurt = FALSE; /* for this bout only, unless they fall in it (B10) */
        }

        unit->state = 0;
        unit->xPos = starts->blue[placed][0];
        unit->yPos = starts->blue[placed][1];
        placed++;
    }

    Road_Muster(&muster, gRun.won + 1, gRun.stop);

    for (i = 0; i < muster.count; i++)
    {
        /* The last of them stands in front, however many there are. The others wait further back */
        const u8 * at = starts->red[i == muster.count - 1 ? START_IN_FRONT : i < START_IN_FRONT ? i : i + 1];

        if (Pit_Waits(i))
            continue;

        muster.rivals[i].x = at[0];
        muster.rivals[i].y = at[1];
        Bout_Spawn(&muster.rivals[i]);
    }
}

/* The original puts everybody on the sand once a bout has opened. Whoever sits out watches, or they would count
   as someone who can still fight. */
void Run_BenchTheRest(void)
{
    int i;

    Old_UndeployEveryone();

    if (gBout.fight == FIGHT_OF_RUN)
        for (i = 0; i < gRun.size; i++)
            if (!Bench_Stands(i))
                Team_Get(i)->state |= US_HIDDEN | US_NOT_DEPLOYED;
}

bool Run_IsLast(void)
{
    return gRun.won >= BOUTS - 1;
}

void Run_Won(void)
{
    gRun.won++;
    gRun.step = STEP_WON;
    Tell_bout_won(0);
    Run_Save();
}
