#!/usr/bin/env python3
"""How often does a decent team win each big fight, in the real game? For docs/devtools/BOSS_FIGHTS.md. Not a test.

FE8_ROM=path/to/game.gba python3 game/tests/measure_bosses.py TEAMS.json [how many of each, 24] [CIRCUIT BOSS ...]

TEAMS.json holds the teams that get to fights 3, 6 and 9 in the simulator, from devtools/fightsim/bosses.py --save.
They have the simulator's numbers, classes and a steel weapon. A simple player takes the best-looking hit and nothing
else: no tricks, no roar, no traps and nothing that a stage offers. So a person should win more. Needs a finished build.
"""

import json
import random
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from statistics import mean
from typing import Any

from fighting import Fight
from random_fights import GONE, Oddity, Player
from test_boss_road import BIG, BOSSES, SCRATCH
from test_classes import CLASSES, MATE, MATES, START, WEAPONS, job

from game import DEAD, MOVED, TITLE, Unit, constant, symbol

WHERE = {
    1: ("COLLECTOR", "BEAST_PIT"),
    2: ("COLLECTOR", "TWINS", "FAVORITE"),
    3: ("TWINS", "FAVORITE", "OLD_CHAMPION"),
}
MAGIC = ("Anima", "Light", "Dark")
BEATS = {0: 2, 2: 1, 1: 0}  # sword, lance, axe, as the game numbers them
MOST_TURNS = 20
GOES_ON = 0x40  # US_CANTOING
Spot = tuple[int, int]
Member = list[
    Any
]  # as a simulated fighter is: weapon, health, attack, defense, skill, move, speed, resistance, classes, legends


def far(a: Spot, b: Spot) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


class Simple(Player):
    def __init__(self, seed: int, circuit: int, boss: str, team: list[Member], champion: Member | None) -> None:
        self.dice, self.seen, self.seed = random.Random(seed), Counter(), seed
        game = self.game = Fight()
        game.wait(TITLE)
        for run in range(1 + 100 * seed, 100 + 100 * seed):
            game.start_run(run, "ROAD", 3 * circuit - 1)
            game.write(game.place("gRecord"), (9).to_bytes(4, "little"))
            if champion:
                game.write(game.place("gChampion"), self.legend(champion))
            game.call("Road_StopAt", SCRATCH, circuit, BIG)
            found = BOSSES[game.read(SCRATCH, 6)[4]]
            game.write(SCRATCH, bytes(16))
            if found == boss:
                break
            game.power_cycle()
        if len(team) > 3:
            game.call("Team_Add", constant("PID_WICK"), job("Blade"))
        game.wait(60)
        for _ in range(60):
            if not game.day_is_on():
                break
            game.press("A", 20)
        game.wait_for_turn()
        game.animations_off()
        for unit, made in zip(list(game.units("blue")), team, strict=False):
            self.become(unit, made)

    def weapon(self, made: Member) -> tuple[int, int]:
        """And its might"""
        kind = made[0]
        if kind == "magic":
            can = [k for name in made[8] for k in CLASSES[name]["weapons"] if k in MAGIC] or ["Anima"]
            item = constant("ITEM_" + WEAPONS[can[0]])
        else:
            item = constant("ITEM_" + WEAPONS["Bow" if kind.endswith("bow") else kind.capitalize()])
        return item, self.stuff(item)[0]

    def stuff(self, item: int) -> tuple[int, int, int, int, int]:
        """Might, hit, the nearest and the farthest it reaches, and its kind"""
        data = self.game.read(symbol("gItemData") + 36 * item, 36)
        return data[0x15], data[0x16], data[0x19] >> 4, data[0x19] & 15, data[7]

    def become(self, unit: Unit, made: Member) -> None:
        game, address = self.game, self.game.unit_address_of(unit.slot)
        _, health, attack, defense, skill, _, speed, resistance, classes, legends = made
        start, first, *more = classes
        item, might = self.weapon(made)
        game.write(address + 4, (symbol("gClassData") + (job(first) - 1) * 84).to_bytes(4, "little"))
        game.write(address + 0x28, b"\xb5" * 8)
        game.write(address + 0x12, bytes([health, health, attack - might, skill, speed, defense, resistance]))
        game.write(address + 30, bytes([item, 40]).ljust(10, b"\0"))
        mate = game.place("gRun") + MATES + (unit.slot - 1) * MATE
        game.write(mate + START, bytes([job(start), job(more[0]) if more else 0, job(legends[0]) if legends else 0]))

    def legend(self, made: Member) -> bytes:
        """struct Champion"""
        _, health, attack, defense, skill, _, speed, resistance, classes, legends = made
        start, first, *more = classes
        item, might = self.weapon(made)
        who = constant("PID_KESH"), job(first), job(start), job(more[0]) if more else 0
        stats = health, attack - might, skill, speed, defense, resistance
        return bytes([*who, job(legends[0]) if legends else 0, 10, *stats, item, 0, 0, 0])

    def blow(self, a: Unit, b: Unit, away: int) -> tuple[float, int]:
        """Chance and damage of a's strike. The damage is 0 if they can't."""
        if not a.items or not a.items[0][0]:
            return 0, 0
        might, hit, near, most, kind = self.stuff(a.items[0][0])
        if not near <= away <= most:
            return 0, 0
        theirs = self.stuff(b.items[0][0])[4] if b.items and b.items[0][0] else -1
        better = 15 * ((BEATS.get(kind) == theirs) - (BEATS.get(theirs) == kind))
        chance = min(100, max(0, hit + 2 * a.stats[1] - 2 * b.stats[2] + better)) / 100
        return chance, max(0, a.stats[0] + might - b.stats[4 if kind in (5, 6, 7) else 3])

    def worth(self, a: Unit, b: Unit, at: Spot, rivals: list[Unit]) -> float:
        away = far(at, b.at)
        chance, damage = self.blow(a, b, away)
        strikes = 1 + (a.stats[2] >= b.stats[2] + 4)
        if not damage:
            return -99
        falls = damage * strikes >= b.health
        back, hurt = self.blow(b, a, away)
        crowd = sum(
            self.blow(r, a, max(1, self.stuff(r.items[0][0])[2]))[1]
            for r in rivals
            if r is not b and r.items and far(r.at, at) <= 7
        )
        fear = 30 * (hurt >= a.health) * back * (not falls)
        return (
            min(b.health, chance * damage * strikes)
            + 15 * chance * falls
            - 0.6 * back * hurt * (not falls)
            - 0.1 * crowd
            - fear
        )

    def tiles(self, who: Unit) -> list[Spot]:
        """Pick them up, and see where they can go."""
        game = self.game
        game.point(*who.at)
        game.press("A", 40)
        rows, taken = game.u32(symbol("gBmMapMovement")), {u.at for u in game.units() if not u.state & GONE}
        return [
            (x, y)
            for y in range(10)
            for x, cost in enumerate(game.read(game.u32(rows + 4 * y), 15))
            if cost < 120 and ((x, y) == who.at or (x, y) not in taken)
        ]

    def turn(self) -> None:
        game, idle = self.game, set[int]()
        while not self.over():
            ready = [u for u in game.units("blue") if not u.state & (GONE | MOVED) and u.slot not in idle and u.health]
            rivals = [u for u in game.units("red") if not u.state & GONE and u.health]
            if not ready or not rivals:
                return
            best: tuple[float, Unit, Spot, Unit] | None = None
            for who in ready:
                near, most = self.stuff(who.items[0][0])[2:4]
                for at in self.tiles(who):
                    for rival in rivals:
                        if near <= far(at, rival.at) <= most:
                            value = self.worth(who, rival, at, rivals)
                            if best is None or value > best[0]:
                                best = value, who, at, rival
                self.back_to_the_map()
            if best is None or best[0] <= 0:
                for who in ready:  # rather than wait forever, they go to meet them
                    if game.turn % 3 == 0:
                        self.approach(who, rivals)
                return
            _, who, at, rival = best
            idle.add(who.slot)
            self.hit(who, at, rival)

    def approach(self, who: Unit, rivals: list[Unit]) -> None:
        tiles = self.tiles(who)
        if not tiles:
            return self.back_to_the_map()
        self.game.point(*min(tiles, key=lambda at: min(far(at, r.at) for r in rivals)))
        self.game.press("A", 20)
        self.close("Wait")

    def close(self, command: str) -> None:
        for _ in range(30):
            if self.game.find_proc("sProc_Menu"):
                break
            self.game.wait(10)
        if command in self.game.menu():
            self.game.choose(command)
        if command == "Wait":
            self.back_to_the_map()

    def hit(self, who: Unit, at: Spot, rival: Unit) -> None:
        game = self.game
        self.tiles(who)
        game.point(*at)
        game.press("A", 20)
        self.close("Attack")
        game.press("A", 30)
        for _ in range(8):
            if game.read(symbol("gBattleTarget") + 0x0B, 1)[0] == rival.slot:
                break
            game.press("R", 20)
        game.press("A", 30)
        self.seen["attacks"] += 1
        for _ in range(150):
            if self.over():
                return
            if game.is_our_turn():
                break
            game.wait(10)
        rider = next(u for u in game.units("blue") if u.slot == who.slot)
        if rider.state & GOES_ON and not rider.state & (MOVED | DEAD):
            game.point(*rider.at)  # they have steps left, and stay where they are
            game.press("A", 40)
            if game.find_proc("sProc_Menu") and "Wait" in game.menu():
                game.choose("Wait")
        self.back_to_the_map()

    def play(self) -> str:
        game = self.game
        while not self.over() and game.turn <= MOST_TURNS:
            self.back_to_the_map()
            self.turn()
            self.back_to_the_map()
            if not self.over():
                self.end()
        return game.message if self.over() else "SLOW"

    def end(self) -> None:
        game, before = self.game, self.game.turn
        for _ in range(5):  # a press can go astray while something is still moving
            game.point(*game._empty_spot())
            game.press("A", 40)
            if game.find_proc("sProc_Menu") and "End" in game.menu():
                game.choose("End")
                break
            self.back_to_the_map()
        for i in range(600):
            if self.over() or (game.turn != before and game.is_our_turn()):
                return
            asked = game.turn == before and game.side == 0 or i % 4 == 0  # a captain kneels in their own turn, too
            game.press("A" if asked else "B", 10)
        raise Oddity(f"turn {before} never ended")


def one(job: tuple[int, int, str, list[Member], Member | None]) -> tuple[str, int, int]:
    player = None
    try:
        player = Simple(*job)
        ending = player.play()
        fallen = sum(not u.health or bool(u.state & 4) for u in player.game.units("blue"))
        return ending, player.game.turn, fallen
    except (Oddity, AssertionError, StopIteration) as wrong:
        if player:
            player.game.screenshot(f"measure_{job[2]}_{job[0]}")
        return f"broken: {wrong!r}", 0, 0
    finally:
        if player:
            player.game.close()


def main() -> None:
    teams = json.loads(Path(sys.argv[1]).read_text())
    count = int(sys.argv[2]) if len(sys.argv) > 2 else 24
    wanted = [(int(sys.argv[3]), name) for name in sys.argv[4:]] or [(c, name) for c in WHERE for name in WHERE[c]]
    with ProcessPoolExecutor(4) as pool:
        for circuit, boss in wanted:
            there, last = teams[str(3 * circuit)], teams.get("9", [])
            jobs = [
                (
                    i,
                    circuit,
                    boss,
                    there[i % len(there)],
                    max(last[(i + 1) % len(last)], key=lambda m: m[1] + 2 * m[2]) if boss == "OLD_CHAMPION" else None,
                )
                for i in range(count)
            ]
            rows = list(pool.map(one, jobs))
            whole = [row for row in rows if not row[0].startswith("broken")]
            won = sum(row[0] in ("BOUT_WON", "FREE") for row in whole)
            print(
                f"circuit {circuit} {boss:13} won {won} of {len(whole)} ({won / max(1, len(whole)):.0%}), "
                f"{mean([r[1] for r in whole] or [0]):.1f} turns, {mean([r[2] for r in whole] or [0]):.1f} fell; "
                + ", ".join(
                    f"{n} {what}"
                    for what, n in Counter(r[0] for r in rows).items()
                    if what not in ("BOUT_WON", "BOUT_LOST", "FREE")
                ),
                flush=True,
            )


if __name__ == "__main__":
    main()
