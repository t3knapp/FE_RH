/* Saving what is ours, beside what the game saves.

   The run goes where the game had room for bonus maps that were never released, in two copies. The game keeps
   two copies of a suspended fight as well, and writes them in turn, so that switching off in the middle of
   saving still leaves the older one. Copy 0 of ours always belongs to copy 0 of the game's.

   The record goes where the game kept link arena teams. */

#include "roar.h"
#include "agb_sram.h"
#include "bmsave.h"

#define RUN_PLACE ((u8 *) gSram + 0x7400)
#define RUN_ROOM 0x600 /* compiler.py takes 12 off for the head */
#define RECORD_PLACE ((u8 *) gSram + 0x691C)

#define RUN_MARK 0x31525552    /* "RUR1" */
#define RECORD_MARK 0x31434552 /* "REC1" */

extern u8 run_start[], run_end[];
extern const u32 gRunShape;

SCRATCH_DATA struct Record gRecord = { 0 };

struct SavedHead
{
    u32 mark;
    u32 shape; /* the run: which build wrote it. The record: how many bytes it has */
    u32 sum;
};

/* Too big would run into what the game keeps behind it. compiler.py keeps the run small enough. */
#define RECORD_ROOM 0x874
typedef char RecordFits[sizeof(struct Record) + sizeof(struct SavedHead) <= RECORD_ROOM ? 1 : -1];

int GetNextSuspendSaveId(void);
void Old_WriteSuspendSave(int slot);
void Old_ReadSuspendSave(int slot);
u8 Old_IsValidSuspendSave(int slot);

static u32 AddUp(const u8 * data, int size)
{
    u32 sum = size;

    while (size-- > 0)
        sum = (sum << 5) + (sum >> 27) + *data++;

    return sum;
}

static int RunSize(void)
{
    return run_end - run_start;
}

void Save_WriteSuspend(int slot)
{
    struct SavedHead head;
    u8 * place = RUN_PLACE + GetNextSuspendSaveId() * RUN_ROOM;

    /* The game doesn't save in its tutorial, or without save memory. Writing ours then does no harm. */
    head.mark = RUN_MARK;
    head.shape = gRunShape;
    head.sum = AddUp(run_start, RunSize());

    WriteAndVerifySramFast(run_start, place + sizeof(head), RunSize());
    WriteAndVerifySramFast(&head, place, sizeof(head));

    Old_WriteSuspendSave(slot);
}

/* Reads one copy back. FALSE if there is none, it is damaged, or another version of the hack wrote it. */
static bool ReadRun(int copy)
{
    struct SavedHead head;
    u8 * place = RUN_PLACE + copy * RUN_ROOM;

    ReadSramFast(place, &head, sizeof(head));

    if (head.mark != RUN_MARK || head.shape != gRunShape)
        return FALSE;

    ReadSramFast(place + sizeof(head), run_start, RunSize());
    return head.sum == AddUp(run_start, RunSize());
}

void Save_ReadSuspend(int slot)
{
    Old_ReadSuspendSave(slot);
    ReadRun(gSuspendSaveIdOffset);
}

/* Only the title asks this before a run is on, so reading over the run in memory is fine there. In a fight
   the game asks too, when it throws a suspended fight away, so the run is kept as it was. */
u8 Save_IsValidSuspend(int slot)
{
    struct SavedHead head;

    if (!Old_IsValidSuspendSave(slot))
        return FALSE;

    ReadSramFast(RUN_PLACE + gSuspendSaveIdOffset * RUN_ROOM, &head, sizeof(head));
    return head.mark == RUN_MARK && head.shape == gRunShape;
}

void Record_Save(void)
{
    struct SavedHead head;

    head.mark = RECORD_MARK;
    head.shape = sizeof(gRecord);
    head.sum = AddUp((u8 *) &gRecord, sizeof(gRecord));

    WriteAndVerifySramFast(&gRecord, RECORD_PLACE + sizeof(head), sizeof(gRecord));
    WriteAndVerifySramFast(&head, RECORD_PLACE, sizeof(head));
}

void Record_Load(void)
{
    struct SavedHead head;

    CpuFill16(0, &gRecord, sizeof(gRecord));
    ReadSramFast(RECORD_PLACE, &head, sizeof(head));

    if (head.mark != RECORD_MARK || head.shape > sizeof(gRecord))
        return;

    ReadSramFast(RECORD_PLACE + sizeof(head), &gRecord, head.shape);

    if (head.sum != AddUp((u8 *) &gRecord, head.shape))
        CpuFill16(0, &gRecord, sizeof(gRecord));
}
