"""The list of all runs, as struct EndedRun in src/runs.h has it and src/save.c keeps it."""

import struct
from dataclasses import dataclass

from saving import add_up

from game import Game

PLACE = 0x0E004D8C  # where the original kept its second and third game
MOST = 220
LAYOUT = struct.Struct("<H10B 8B 2B 4B 2B")
SIZE = LAYOUT.size + 4
FREE, LOST, GIVEN_UP = 1, 2, 3


@dataclass
class Ended:
    number: int
    house: int = 1  # HOUSE_
    won: int = 0
    how: int = LOST
    type: int = 0  # TEAM_
    boss: int = 0
    spared: int = 0
    level: int = 1
    item: int = 1
    looks: int = 0
    job: int = 1
    mates: tuple[tuple[int, int], ...] = ()  # person and level
    fell: int = 0  # a bit for each of them
    dead: int = 0
    gone: tuple[int, ...] = ()  # who died before the last bout

    def pack(self) -> bytes:
        mates = [*self.mates, *[(0, 0)] * 4][:4]
        run = (self.number, self.house, self.won, self.how, self.type, self.boss, self.spared)
        noble = (self.level, self.item, self.looks, self.job)
        gone = (*self.gone, 0, 0, 0, 0)[:4]
        data = LAYOUT.pack(
            *run, *noble, *(who for who, _ in mates), *(level for _, level in mates), self.fell, self.dead, *gone, 0, 0
        )
        return data + struct.pack("<I", add_up(data, len(data)))


def put(game: Game, *runs: Ended) -> None:
    """Into the save, each at its place"""
    for run in runs:
        game.write(PLACE + (run.number - 1) % MOST * SIZE, run.pack())


def kept(game: Game, number: int) -> Ended | None:
    """What the save knows about this run, or None"""
    data = game.read(PLACE + (number - 1) % MOST * SIZE, SIZE)
    n = LAYOUT.unpack(data[: LAYOUT.size])
    if n[0] != number or int.from_bytes(data[-4:], "little") != add_up(data[:-4], LAYOUT.size):
        return None
    run = Ended(*n[:11])
    run.mates = tuple((who, level) for who, level in zip(n[11:15], n[15:19], strict=True) if who)
    run.fell, run.dead, run.gone = n[19], n[20], tuple(who for who in n[21:25] if who)
    return run
