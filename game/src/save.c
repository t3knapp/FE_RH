/* Saving what is ours, beside what the game saves.

   The run goes where the game had room for bonus maps that were never released, in two copies. The game keeps
   two copies of a suspended fight as well, and writes them in turn, so that switching off in the middle of
   saving still leaves the older one. Copy 0 of ours always belongs to copy 0 of the game's.

   The record goes where the game kept link arena teams, in two copies too. Only the older one is ever written over,
   so whatever happens in the middle of saving, the other is still whole.

   The list of all runs goes where the game kept its second and third game. We only ever write its first (start.c). */

#include "roar.h"
#include "runs.h"
#include "agb_sram.h"
#include "bmsave.h"

#define RUN_PLACE ((u8 *) gSram + 0x7400)
#define RUN_ROOM 0x600 /* compiler.py takes 12 off for the head */
#define RECORD_PLACE ((u8 *) gSram + 0x691C)

#define RUN_MARK 0x31525552    /* "RUR1" */
#define RECORD_MARK 0x32434552 /* "REC2" */
#define FIRST_RECORD_MARK 0x31434552 /* "REC1": how versions up to 0.5 wrote it, one copy with struct SavedHead */

extern u8 run_start[], run_end[];
extern const u32 gRunShape;

SCRATCH_DATA struct Record gRecord = { 0 };

struct SavedHead
{
    u32 mark;
    u32 shape; /* the run: which build wrote it. The record: how many bytes it has */
    u32 sum;
};

/* Before each copy of the record */
struct RecordHead
{
    u32 mark;
    u32 size; /* how many bytes it has. A newer version of the hack has more */
    u32 turn; /* goes up by one with each save. The higher one counts */
    u32 sum;  /* of turn and everything behind the head */
};

/* The game kept 0x874 bytes there. Too big would run into the next copy, or into what the game keeps behind it. */
#define RECORD_COPIES 2
#define RECORD_ROOM 0x438
typedef char RecordFits[sizeof(struct Record) + sizeof(struct RecordHead) <= RECORD_ROOM ? 1 : -1];

int GetNextSuspendSaveId(void);
void Old_WriteSuspendSave(int slot);
void Old_ReadSuspendSave(int slot);
u8 Old_IsValidSuspendSave(int slot);

static u32 AddMore(u32 sum, const u8 * data, int size)
{
    while (size-- > 0)
        sum = (sum << 5) + (sum >> 27) + *data++;

    return sum;
}

static u32 AddUp(const u8 * data, int size)
{
    return AddMore(size, data, size);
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

/* Whether a copy is whole and of this version, without bringing it back: it is added up in pieces. */
static bool RunIsWhole(int copy)
{
    struct SavedHead head;
    u8 piece[32];
    u8 * place = RUN_PLACE + copy * RUN_ROOM;
    u32 sum = RunSize();
    int at, size;

    ReadSramFast(place, &head, sizeof(head));

    if (head.mark != RUN_MARK || head.shape != gRunShape)
        return FALSE;

    for (at = 0; at < RunSize(); at += size)
    {
        size = RunSize() - at < (int) sizeof(piece) ? RunSize() - at : (int) sizeof(piece);
        ReadSramFast(place + sizeof(head) + at, piece, size);
        sum = AddMore(sum, piece, size);
    }

    return head.sum == sum;
}

/* The title asks this before a run is on. In a fight the game asks too, when it throws a suspended fight away, so
   the run in memory is left as it is. A damaged run is no run: nobody goes on with it (B40). */
u8 Save_IsValidSuspend(int slot)
{
    return Old_IsValidSuspendSave(slot) && RunIsWhole(gSuspendSaveIdOffset);
}

/* Only at the title: brings back what is ours of the suspended fight, and nothing of the game's. */
bool Save_LookAtRun(void)
{
    return IsValidSuspendSave(SAVE_ID_SUSPEND) && ReadRun(gSuspendSaveIdOffset);
}

/* ---------------------------------------------------------------- the record */

static u8 * RecordAt(int copy)
{
    return RECORD_PLACE + copy * RECORD_ROOM;
}

/* FALSE if there is none, or saving it was cut short. It may be longer than ours, so it is read in pieces. */
static bool RecordIsWhole(int copy, struct RecordHead * head)
{
    u8 piece[32];
    u32 sum, at, size;

    ReadSramFast(RecordAt(copy), head, sizeof(*head));

    if (head->mark != RECORD_MARK || head->size > RECORD_ROOM - sizeof(*head))
        return FALSE;

    sum = AddMore(head->size, (u8 *) &head->turn, sizeof(head->turn));

    for (at = 0; at < head->size; at += size)
    {
        size = head->size - at < sizeof(piece) ? head->size - at : sizeof(piece);
        ReadSramFast(RecordAt(copy) + sizeof(*head) + at, piece, size);
        sum = AddMore(sum, piece, size);
    }

    return head->sum == sum;
}

/* The copy that counts, or -1 */
static int NewestRecord(struct RecordHead * head)
{
    struct RecordHead other;
    bool isWhole = RecordIsWhole(0, head);

    if (RecordIsWhole(1, &other) && (!isWhole || other.turn > head->turn))
    {
        *head = other;
        return 1;
    }

    return isWhole ? 0 : -1;
}

/* One that a version up to 0.5 left */
static void LoadFirstRecord(void)
{
    struct SavedHead head;

    ReadSramFast(RECORD_PLACE, &head, sizeof(head));

    if (head.mark != FIRST_RECORD_MARK || head.shape > sizeof(gRecord))
        return;

    ReadSramFast(RECORD_PLACE + sizeof(head), &gRecord, head.shape);

    if (head.sum != AddUp((u8 *) &gRecord, head.shape))
        CpuFill16(0, &gRecord, sizeof(gRecord));
}

void Record_Save(void)
{
    struct RecordHead head;
    int newest = NewestRecord(&head);
    int copy = newest == 1 ? 0 : 1; /* with none, the second, for the first may hold one from version 0.5 */

    head.turn = newest >= 0 ? head.turn + 1 : 1;
    head.mark = RECORD_MARK;
    head.size = sizeof(gRecord);
    head.sum = AddMore(AddMore(head.size, (u8 *) &head.turn, sizeof(head.turn)), (u8 *) &gRecord, sizeof(gRecord));

    WriteAndVerifySramFast(&gRecord, RecordAt(copy) + sizeof(head), sizeof(gRecord));
    WriteAndVerifySramFast(&head, RecordAt(copy), sizeof(head));
}

void Record_Load(void)
{
    struct RecordHead head;
    int copy = NewestRecord(&head);

    CpuFill16(0, &gRecord, sizeof(gRecord));

    if (copy < 0)
        LoadFirstRecord();
    else
        ReadSramFast(RecordAt(copy) + sizeof(head), &gRecord, head.size < sizeof(gRecord) ? head.size : sizeof(gRecord));
}

/* ---------------------------------------------------------------- the list of all runs */

#define RUNS_PLACE ((u8 *) gSram + 0x4D8C)
#define RUNS_ROOM (0x691C - 0x4D8C) /* up to the record */
typedef char RunsFit[RUNS_MOST * sizeof(struct EndedRun) <= RUNS_ROOM ? 1 : -1];
typedef char EndedRunStays[sizeof(struct EndedRun) == 32 ? 1 : -1];

/* Each has one place by its number, so a new one is written over the oldest and touches no other */
static u8 * PlaceOfRun(int number)
{
    return RUNS_PLACE + (number - 1) % RUNS_MOST * sizeof(struct EndedRun);
}

static u32 SumOf(const struct EndedRun * run)
{
    return AddUp((const u8 *) run, sizeof(*run) - sizeof(run->sum));
}

void Save_KeepRun(struct EndedRun * run)
{
    run->sum = SumOf(run);
    WriteAndVerifySramFast(run, PlaceOfRun(run->number), sizeof(*run));
}

bool Save_ReadRun(struct EndedRun * run, int number)
{
    ReadSramFast(PlaceOfRun(number), run, sizeof(*run));
    return run->number == number && run->how != ENDED_NONE && run->sum == SumOf(run);
}
