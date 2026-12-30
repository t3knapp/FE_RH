#!/usr/bin/env python3
"""Plays each type of team in the real game with a bland team, and says how often it wins. TEAMS.md asks for it: every
type must be beatable by any four people without a special item.

FE8_ROM=path/to/game.gba python3 game/tests/bland_team.py [bouts of each type, 8] [bout number, 2] [types, all]

The team has the simulator's numbers for that bout (LORD in devtools/fightsim/warlord.py), steel, no powers of note, no
charms and no roar spent. It waits for the rivals to come, then everyone who can hits whoever has least health left. So
only compare the types with each other: a person plays better than this. Only melees at danger 1 in the Colonnade count,
so that nothing else differs. The noble stays out of the way, for a run is lost with them. Needs a finished build.
"""

import struct
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

from fighting import Fight
from random_fights import GONE, MOVED
from test_teams import BIG, MUSTER, TYPES

from game import TITLE, UNIT, Unit, constant, symbol

BLAND = {  # health, attack with the weapon, speed, defense, skill
    1: (17, 9, 4, 2, 4),
    2: (20, 11, 5, 3, 5),
    4: (26, 16, 9, 6, 7),
    5: (29, 19, 11, 8, 8),
    7: (35, 22, 13, 9, 9),
    8: (36, 24, 14, 10, 10),
}
HARDY = {
    2: (1.2, 0),
    5: (2, 4),
    8: (1.7, 12),
}  # times that health, and more attack: about half of the bouts against the
# four old types are won then
STEEL = ((0x03, 8), (0x20, 11), (0x03, 8), (0x2E, 9))  # what each carries, and what it does by itself
PATIENCE = 14  # turns


class Bland(Fight):
    def dress(self, bout: int) -> None:
        """Four of them from the second circuit on, and three before"""
        if bout > 3:
            third = self.unit("kesh")
            spot = next(at for at in around(third.at) if self.terrain(*at) == self.terrain(*third.at) and self.free(at))
            data = bytearray(self.read(self.unit_address("kesh"), UNIT))
            data[:4] = struct.pack("<I", symbol("gCharacterData") + (constant("PID_TULLY") - 1) * 0x34)
            data[4:8] = struct.pack("<I", symbol("gClassData") + (constant("JOB_ARCHER") - 1) * 0x54)
            data[11] = 4
            data[16:18] = bytes(spot)
            self.write(symbol("gUnitArrayBlue") + 3 * UNIT, bytes(data))
            self.write(self.place("gRun") + 8, b"\4")
            self.write(self.u32(self.u32(symbol("gBmMapUnit")) + 4 * spot[1]) + spot[0], b"\4")
        health, attack, speed, defense, skill = BLAND[bout]
        times, more = HARDY.get(bout, (1, 0))
        health, attack = min(60, int(health * times)), attack + more
        for unit, (weapon, might) in zip(list(self.units("blue")), STEEL, strict=False):
            at = self.unit_address_of(unit.slot)
            stats = bytes([health, health, max(0, attack - might), skill, speed, defense, defense // 3])
            self.write(at + 0x12, stats)
            self.write(at + 0x28, b"\x1f" * 4)  # any of them can hold any of these
            self.write(at + 0x1E, struct.pack("<5H", weapon | 30 << 8, 0, 0, 0, 0))

    def free(self, at: tuple[int, int]) -> bool:
        return at not in {u.at for u in self.units() if not u.state & GONE}

    def ours(self) -> list[Unit]:
        return [u for u in self.units("blue") if not u.state & GONE]

    def theirs(self) -> list[Unit]:
        return [u for u in self.units("red") if not u.state & GONE]

    def over(self) -> bool:
        return self.message in ("BOUT_WON", "BOUT_LOST") or not self.ours()

    def calm(self) -> None:
        """Until it is our turn, or over"""
        for i in range(200):
            if self.over() or (self.is_our_turn() and not self.find_proc("sProc_Menu")):
                return
            self.press("B" if i % 5 == 4 else "A", 12)

    def moves(self, unit: Unit) -> list[tuple[int, int]]:
        self.point(*unit.at)
        self.press("A", 40)
        rows, found = self.u32(symbol("gBmMapMovement")), []
        for y in range(10):
            for x, cost in enumerate(self.read(self.u32(rows + 4 * y), 15)):
                if cost < 120 and ((x, y) == unit.at or self.free((x, y))):
                    found.append((x, y))
        return found

    def go(self, unit: Unit, waits: bool) -> None:
        moves = self.moves(unit)
        reach = 2 if unit.items and unit.items[0][0] == 0x2E else 1
        rivals = self.theirs()
        ways = [
            (r.health, sum(distance(at, o.at) <= 2 for o in rivals), at, r)
            for at in moves
            for r in rivals
            if distance(at, r.at) == reach
        ]
        if unit.person == constant("PID_LORD"):  # if they fall it is lost. So never in reach of two rivals
            ways = [way for way in ways if way[1] < 2 or len(rivals) == 1]
        if ways:
            _, _, to, target = min(ways, key=lambda way: way[:3])
        elif unit.person == constant("PID_LORD"):
            to, target = max(moves, key=lambda at: min(distance(at, r.at) for r in rivals)), None
        elif waits:
            to, target = unit.at, None
        else:
            near = min(rivals, key=lambda r: distance(r.at, unit.at))
            to, target = min(moves, key=lambda at: distance(at, near.at)), None
        self.point(*to)
        self.press("A", 20)
        for _ in range(20):
            if self.find_proc("sProc_Menu"):
                break
            self.wait(5)
        else:
            return
        if target is None or "Attack" not in self.menu():
            self.choose("Wait" if "Wait" in self.menu() else self.menu()[-1])
            return
        self.choose("Attack")
        self.press("A", 30)
        for _ in range(8):
            if self.read(symbol("gBattleTarget") + 0x0B, 1)[0] == target.slot:
                break
            self.press("R", 20)
        self.press("A", 60)

    def play(self) -> bool:
        met = False
        for _ in range(PATIENCE):
            if self.over():
                break
            for _ in range(8):
                ready = [u for u in self.ours() if not u.state & MOVED]
                if not ready or not self.theirs() or self.over():
                    break
                met = met or any(distance(u.at, r.at) <= 5 for u in ready for r in self.theirs()) or self.turn > 3
                self.go(ready[-1], waits=not met)
                self.calm()
            self.end()
        return self.message == "BOUT_WON"

    def end(self) -> None:
        turn = self.turn
        for _ in range(10):
            self.calm()
            if self.over() or self.turn != turn:
                return
            self.point(*self._empty_spot())
            self.press("A", 40)
            if self.find_proc("sProc_Menu") and "End" in self.menu():
                self.choose("End")
                self.wait(60)


def around(at: tuple[int, int]) -> list[tuple[int, int]]:
    return [(at[0] + dx, at[1] + dy) for dx in range(-2, 3) for dy in range(-2, 3)]


def distance(a: tuple[int, int], b: tuple[int, int]) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def find(bout: int, kinds: set[str], many: int) -> list[tuple[str, int, int]]:
    """So many runs for each type that have it at this bout: the type, the seed and the stop"""
    game = Fight()
    found: dict[str, list[tuple[str, int, int]]] = defaultdict(list)
    game.wait(TITLE)
    game.start_run(1, "ROAD")
    game.wait(60)
    first = 0 if bout % 3 == 1 else 3
    for seed in range(1, 2000):
        if all(len(found[kind]) >= many for kind in kinds):
            break
        game.write(game.place("gRun"), struct.pack("<I", seed))
        for place in range(first, first + BIG // 2):
            at = game.place("gRoadMap") + MUSTER
            game.call("Road_StopAt", at, (bout + 2) // 3, place)
            arena, kind, danger, _, _, _, goal = game.read(at, 7)
            name = TYPES[kind]
            if arena == constant("ARENA_COLONNADE") and danger == 1 and goal == 0 and name in kinds:
                if len(found[name]) < many:
                    found[name].append((name, seed, place))
    game.close()
    return [one for some in found.values() for one in some]


def fight(name: str, seed: int, place: int, bout: int) -> tuple[str, str, int, int, int]:
    with Bland() as game:
        game.wait(TITLE)
        game.start_run(seed, "READY", bout - 1, place)
        Fight.wait_for_turn(game)
        game.animations_off()
        game.dress(bout)
        try:
            ending = "won" if game.play() else "lost" if game.over() else "still going"
        except AssertionError as problem:
            ending = f"stuck: {problem}"
        if ending not in ("won", "lost"):
            game.screenshot(f"bland_{bout}_{name}_{seed}_{place}")
            ending += f" (seed {seed}, stop {place})"
        return name, ending, len(game.ours()), sum(u.health for u in game.theirs()), game.turn


def main() -> None:
    many = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    bout = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    kinds = set(sys.argv[3:]) or set(TYPES) - {"BOSS"}
    games = find(bout, kinds, many)
    results: dict[str, list[tuple[str, int, int, int]]] = defaultdict(list)
    with ProcessPoolExecutor() as pool:
        for name, *rest in pool.map(fight, *zip(*((*one, bout) for one in games), strict=True)):
            ending, standing, left, turns = rest
            results[name].append((str(ending), int(standing), int(left), int(turns)))
    print(f"bout {bout}: won, ours standing at the end, health the rivals had left, turns")
    for name in sorted(results, key=TYPES.index):
        some = results[name]
        endings = [one[0] for one in some]
        means = [sum(column) / len(some) for column in list(zip(*(one[1:] for one in some), strict=True))]
        odd = sorted({e for e in endings if e not in ("won", "lost")})
        print(
            f"{name:13} {endings.count('won'):2} of {len(some)}  {means[0]:.1f} {means[1]:5.1f} {means[2]:4.1f}  {odd}"
        )


if __name__ == "__main__":
    main()
