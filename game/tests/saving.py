"""What outlives a run, as struct Record in src/roar.h has it and src/save.c keeps it.

game = fresh(points=8, done=("FULL_ROAR",))      at the title, with a save that knows this much
known(game).points                               what it remembers now
"""

import struct
from dataclasses import astuple, dataclass

COPIES = (0x0E00691C, 0x0E00691C + 0x438)
HEAD = 16  # mark, size, turn, sum
ALL = 0xFFFFFFFF
LAYOUT = struct.Struct("<4I 4I 4I I 3H 2B H 2B 240s 3I")
HERO = struct.Struct("<6B 6B 4B 2B 2B")  # struct Hero in src/hall.h
NOT_ASKED, TEACHES, QUIET, STARTS_OVER = range(4)  # as in src/gambler.h
LESSONS = (  # the same
    *("COLLECTOR", "TWINS", "FAVORITE", "BEAST_PIT", "OLD_CHAMPION", "GIANT", "HALL_CHAMPION", "BEARER", "BEASTMASTER"),
    *("CROWDPLEASER", "GOAL", "ROAR", "THUMB", "SINKS", "CRITICALS", "OFF_BALANCE", "SURE_CRIT", "ENCORE", "LOOSE"),
    *("GIFT", "STRIPES", "ON_SAND", "TROUBLES", "MEDICINE", "TRAPS", "ENCHANT", "CURSE", "DEMAND", "SETUP"),
    *("TWO_HITS", "PILLAR", "BRACE", "SWAP", "CAPTAIN", "WEAPON", "WARLORD", "LEVEL", "NAME", "CHANT", "REWARD"),
    *("REST", "SHOP", "BIG_SHOP", "ROAD", "PASTS", "DANGER", "BLOOD", "CLASS", "SECOND_CLASS", "LEGEND"),
    *("FULL_TEAM", "PATRONS", "OWN_DEAL", "UNLOCKS", "QUARTERS", "CASE"),
)
CHALLENGES = (  # as in src/unlocks.h
    *("THREE_PASTS", "TWO_AT_ONCE", "FULL_ROAR", "SAVED_THREE", "AROUND_NOBLE", "FOUR_FOODS", "NOBODY_FELL"),
    *("OFF_THE_SAND", "NO_ROAR_SPENT", "ALL_SPARED", "FREEDOM", "FIVE_SPARED", "LAST_STANDING", "THREE_DEMANDS"),
    *("BEAT_WINGED", "BEAT_HORNED", "FIGHT_SIX"),
)


@dataclass
class Hero:
    """One fighter in the hall, as they were when they won"""

    person: int
    job: int  # what they look like
    first: int = 0
    second: int = 0
    legend: int = 0
    level: int = 9
    stats: tuple[int, ...] = (40, 12, 12, 12, 8, 4)  # health, power, skill, speed, defense, resistance
    items: tuple[int, ...] = (3, 0, 0, 0)
    epithets: tuple[int, ...] = (0, 0)
    best: int = 0
    retired: int = 0

    def pack(self) -> bytes:
        who = (self.person, self.job, self.first, self.second, self.legend, self.level)
        return HERO.pack(*who, *self.stats, *self.items, *self.epithets, self.best, self.retired)

    @classmethod
    def unpack(cls, data: bytes) -> "Hero":
        n = HERO.unpack(data)
        return cls(n[0], n[1], n[2], n[3], n[4], n[5], n[6:12], n[12:16], n[16:18], n[18], n[19])


def hall_of(*heroes: Hero) -> bytes:
    """The newest first"""
    return b"".join(hero.pack() for hero in heroes).ljust(240, b"\0")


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
    hall: bytes = bytes(240)
    taught: tuple[int, int] = (0, 0)
    gambler: int = QUIET  # or he would talk into every test

    def pack(self) -> bytes:
        numbers: list[int | bytes] = []
        for value in astuple(self):
            numbers += value if isinstance(value, tuple) else (value,)
        return LAYOUT.pack(*numbers)

    @classmethod
    def unpack(cls, data: bytes) -> "Record":
        n = LAYOUT.unpack(data[: LAYOUT.size])
        fields = (n[0], n[1:4], n[4:8], n[8:12], *n[12:-3], n[-3:-1], n[-1])
        return cls(*fields)

    @property
    def heroes(self) -> list[Hero]:
        everyone = [Hero.unpack(self.hall[i : i + HERO.size]) for i in range(0, len(self.hall), HERO.size)]
        return [hero for hero in everyone if hero.person]

    @property
    def lessons(self) -> set[str]:
        """Those the old gambler has given"""
        return {name for i, name in enumerate(LESSONS) if self.taught[i // 32] >> i % 32 & 1}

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


def all_but(lessons: tuple[str, ...]) -> tuple[int, int]:
    """For Record.taught: every lesson was given, except for these"""
    left = sum(1 << LESSONS.index(name) for name in lessons)
    return ALL & ~left, ALL & ~(left >> 32)
