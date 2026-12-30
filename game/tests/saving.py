"""What outlives a run, as struct Record in src/roar.h has it and src/save.c keeps it.

game = fresh(points=8, done=("FULL_ROAR",))      at the title, with a save that knows this much
known(game).points                               what it remembers now
"""

import struct
from dataclasses import astuple, dataclass

COPIES = (0x0E00691C, 0x0E00691C + 0x438)
HEAD = 16  # mark, size, turn, sum
ALL = 0xFFFFFFFF
LAYOUT = struct.Struct("<4I 4I 4I I 3H 2B H 2B")
CHALLENGES = (  # as in src/unlocks.h
    *("THREE_PASTS", "TWO_AT_ONCE", "FULL_ROAR", "SAVED_THREE", "AROUND_NOBLE", "FOUR_FOODS", "NOBODY_FELL"),
    *("OFF_THE_SAND", "NO_ROAR_SPENT", "ALL_SPARED", "FREEDOM", "FIVE_SPARED", "LAST_STANDING", "THREE_DEMANDS"),
    *("BEAT_WINGED", "BEAT_HORNED", "FIGHT_SIX"),
)


@dataclass
class Record:
    runs: int = 0
    options: tuple[int, int, int] = (0, 0, 0)
    open: tuple[int, int, int, int] = (0, 0, 0, 0)
    told: tuple[int, int, int, int] = (0, 0, 0, 0)
    done: int = 0
    points: int = 0
    ended: int = 0
    won: int = 0
    won_with: int = 0
    spared: int = 0
    run: int = 0
    counted: int = 0
    spare: int = 0

    def pack(self) -> bytes:
        numbers: list[int] = []
        for value in astuple(self):
            numbers += value if isinstance(value, tuple) else (value,)
        return LAYOUT.pack(*numbers)

    @classmethod
    def unpack(cls, data: bytes) -> "Record":
        n = LAYOUT.unpack(data[: LAYOUT.size])
        return cls(n[0], n[1:4], n[4:8], n[8:12], *n[12:])

    @property
    def challenges(self) -> set[str]:
        return {name for i, name in enumerate(CHALLENGES) if self.done >> i & 1}


EVERYTHING = Record(open=(ALL,) * 4, told=(ALL,) * 4, done=ALL, points=80, ended=1)


def add_up(data: bytes, start: int) -> int:
    total = start
    for byte in data:
        total = (((total << 5) & ALL) + (total >> 27) + byte) & ALL
    return total


def in_save(record: bytes, turn: int = 1) -> bytes:
    """One copy, as it lies in the save memory"""
    turned = struct.pack("<I", turn)
    return (
        b"REC2"
        + struct.pack("<I", len(record))
        + turned
        + struct.pack("<I", add_up(turned + record, len(record)))
        + record
    )


def bits(challenges: tuple[str, ...]) -> int:
    return sum(1 << CHALLENGES.index(name) for name in challenges)
