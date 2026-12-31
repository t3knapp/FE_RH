#!/usr/bin/env python3
"""Runs in a row on one save that begins empty: the first is lost, the second won, and the third meets what the second
left behind. Switches off at every screen between bouts, on every last page, and in the middle of bouts.

FE8_ROM=path/to/game.gba python3 game/tests/runs_in_a_row.py [how many saves, 4] [the first seed, 0]

Along the way there have to be: what the first run opened, a deal with a patron that is kept, everyone of the second
run in the hall, quarters at the start of the third, and one of the winners as the captain of a blood bout. Rivals are
all but harmless, for this is about what is kept, and not about how hard it is. Needs a finished build.
"""

import random
import struct
import sys
import tempfile
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from random_circuits import Journey, Oddity, Traveller
from resting import page, too_long

from game import DEAD, TITLE, UNIT, symbol

ROAD_STOP, BLOOD = 8, 3  # struct Stop's size, and the danger of a blood bout


class FreshSave(Journey):
    record = None

    def choose(self, command: str) -> None:
        """Anything but to give up, for then the run is over"""
        if command == "Give up":
            self.press("B", 20)
            return
        if command == "End":
            self.spare_ours()
        super().choose(command)

    def spare_ours(self) -> None:
        """They walk at random, onto what falls next too. Whoever stands there steps to the nearest floor that stays"""
        rows = struct.unpack("<16I", self.read(self.place("gMarkedRows"), 64))
        for unit in self.units("blue"):
            if not unit.alive or not self.stripes(rows, unit.at):
                continue
            taken = {other.at for color in ("blue", "red") for other in self.units(color)}
            free = [
                (x, y)
                for x in range(1, 14)
                for y in range(1, 9)
                if (x, y) not in taken and not self.stripes(rows, (x, y)) and self.call("Floor_IsOpen", x, y) & 0xFF
            ]
            if free:
                at = min(free, key=lambda spot: abs(spot[0] - unit.at[0]) + abs(spot[1] - unit.at[1]))
                self.write(self.unit_address_of(unit.slot) + 0x10, bytes(at))
                self.call("RefreshEntityBmMaps")
                self.call("RefreshUnitSprites")

    @staticmethod
    def stripes(rows: tuple[int, ...], at: tuple[int, int]) -> bool:
        return bool(rows[at[1]] >> at[0] & 1)


class Runs(Traveller):
    agrees = 1.0

    def __init__(self, seed: int) -> None:
        self.seed, self.house, self.start, self.left = seed, "WARLORD", 0, 0
        self.dice = random.Random(seed)
        self.seen: Counter[str] = Counter()
        self.game = FreshSave()
        self.runs = 1
        self.been: set[tuple[int, int, str, str]] = set()  # screens that were switched off at
        self.last = ""
        self.hero = 0  # PID_ of the one from the hall who waits on the road
        self.game.wait(TITLE)
        self.game.start_run(seed + 1)

    # ------------------------------------------------------------ between bouts

    def switches_off(self, title: str) -> bool:
        """At each screen, the first time it is seen after a bout"""
        here = self.runs, self.game.won, self.game.step, title
        if here in self.been:
            return False
        self.been.add(here)
        self.last = title
        return True

    def day(self) -> None:
        game = self.game
        while game.day_is_on():
            if game.step != "ROAD" or page(game) or not game.find_proc("sProc_Road"):
                self.one_screen()
                continue
            if self.switches_off("road"):
                self.switch_off()
                game.wait(60)
            if self.hero:
                self.to_the_hero()
            else:
                game.press(self.dice.choice("UDLRAAA"), 8)

    def one_screen(self) -> None:
        """Until the road is up, or the day is over"""
        real = self.game.day_is_on

        def goes_on() -> bool:
            game = self.game
            return real() and not (game.step == "ROAD" and not page(game) and game.find_proc("sProc_Road"))

        self.game.day_is_on = goes_on  # type: ignore[method-assign]
        try:
            super().day()
        finally:
            self.game.day_is_on = real  # type: ignore[method-assign]

    def to_the_hero(self) -> None:
        """The blood bout of this circuit, where they wait. One stop of the first round has no road to it."""
        game = self.game
        shown = game.read(game.place("gRoadMap"), 4 + 7 * ROAD_STOP)
        at, dangers = shown[0], list(shown[6::ROAD_STOP])
        if BLOOD not in dangers:  # not drawn yet
            game.wait(6)
            return
        blood = dangers.index(BLOOD)
        if game.won % 3 == 1:
            press = "A" if at == blood else "D"
        elif game.won % 3 == 0 and blood >= 3:
            press = "D" if at + blood == 5 else "A"
        else:
            press = "A" if at == blood or blood < 3 <= at else "D"
        if press == "A" and at == blood:
            game.screenshot(f"runs_{self.seed}_road_to_the_hero")
        game.press(press, 8)

    # ------------------------------------------------------------ bouts

    def weaken(self) -> None:
        """Rivals have one health and, on the road, bare hands. Ours can hardly be hurt."""
        game = self.game
        for u in list(game.units("red")):
            at = symbol("gUnitArrayRed") + (u.slot - 0x81) * UNIT
            game.write(at + 0x12, bytes([1, 1, 0]))
            game.write(at + 0x17, bytes([0, 0]))
            if game.won % 3 != 2:
                game.write(at + 0x1E, bytes(10))
        for u in list(game.units("blue")):
            at = symbol("gUnitArrayBlue") + (u.slot - 1) * UNIT
            game.write(at + 0x12, bytes([60, 60, 25, 30, 25, 30, 30]))

    def look(self) -> None:
        """On each of our turns. After switching off they are as strong as they were when the bout began."""
        super().look()
        self.weaken()

    def anything(self) -> None:
        """No random buttons here, which could give the run up too"""

    def fight(self) -> str:
        self.day()
        self.game.wait_for_turn()
        self.game.animations_off()
        self.check_the_sand()
        patron = self.deal
        if self.hero:
            self.look_for_the_hero()
        self.weaken()
        self.game.write(symbol("sActiveMsg"), bytes(4))  # or the last words of the run before still count
        ending = self.bout()
        if ending == "BOUT_WON":
            self.rest()
            state = self.game.read(self.game.place("gDeal") + 1, 1)[0]
            if patron:
                self.seen[f"{patron}'s deal {'kept' if state == 3 else 'broken'}"] += 1
        return ending

    def look_for_the_hero(self) -> None:
        game = self.game
        leads = game.call("Hall_LeadsIn", 1) & 0xFF
        there = [u for u in game.units("red") if game.call("Team_HeroOf", game.unit_address_of(u.slot))]
        if not there:
            return
        if len(there) != 1 or not leads or game.known().heroes[leads - 1].person != self.hero:
            raise Oddity(f"{self.hero} should lead, but there are {there}")
        game.point(*there[0].at)
        game.wait(60)
        game.screenshot(f"runs_{self.seed}_the_hero")
        self.seen["one of the winners came back"] += 1
        self.hero = 0

    def lose(self) -> None:
        """The noble goes down, and nobody can help them"""
        game = self.game
        self.day()
        game.wait_for_turn()
        game.animations_off()
        game.write(symbol("sActiveMsg"), bytes(4))
        other = next((u for u in game.units("blue") if u.slot != 1 and u.alive and u.health), None)
        if not other:
            self.fall_alone()
            return
        game.write(symbol("gUnitArrayBlue") + 12, bytes([DEAD | 1, 0, 0, 0]))
        game.point(*other.at)
        game.press("A", 40)
        game.press("A", 20)
        game.choose("Wait")
        for _ in range(100):
            if game.message == "BOUT_LOST":
                return
            game.wait(5)
        raise Oddity("the noble is gone, and the run goes on")

    def fall_alone(self) -> None:
        """Weak, and in nobody's favor, until the rivals have come"""
        game = self.game
        for _ in range(10):
            game.set("lord", health=1, defense=0, resistance=0, speed=0)
            game.write(game.place("gCrowd"), bytes(1))
            game.point(*game._empty_spot())
            game.press("A", 40)
            game.choose("End")
            for _ in range(200):
                if game.message == "BOUT_LOST":
                    return
                if game.is_our_turn():
                    break
                game.wait(10)
        raise Oddity("nobody went for the noble")

    # ------------------------------------------------------------ after a run

    def last_pages(self, *wanted: str) -> None:
        """Each in turn. At each it is switched off once, and has to know the same. Then on as if it hadn't been."""
        game, found = self.game, []
        with tempfile.TemporaryDirectory() as folder:
            before = str(Path(folder) / "before")
            for _ in range(400):
                seen = page(game)
                if seen:
                    if long := too_long(game):
                        raise Oddity(f"too long: {long}")
                    found.append(seen.title)
                    game.screenshot(f"runs_{self.seed}_{self.runs}_end_{len(found)}")
                    knows = game.known()
                    game.send(f"d {before}")
                    game.power_cycle()
                    game.leave_title()
                    game.wait(60)
                    now = game.known()
                    if (game.step, game.won, game.coins, game.things()) != ("HOUSE", 0, 0, Counter()):
                        raise Oddity(f"after {seen.title} a new run begins at {game.step}, {game.won} won")
                    if (now.points, now.ended, now.won, now.hall, now.runs) != (
                        *(knows.points, knows.ended, knows.won, knows.hall),
                        knows.runs + 1,
                    ):
                        raise Oddity(f"switched off at {seen.title}: {knows} became {now}")
                    game.send(f"u {before}")
                    game.wait(5)
                    self.seen["switched off on a last page"] += 1
                    game.press("B", 20)
                elif game.find_proc("sProc_Talk"):  # the old gambler has a word on this page
                    game.press("A", 10)
                elif found and not game.map_is_up():
                    break
                else:
                    # past the closing words, but an A any later could close the page that is on its way
                    game.press("A", 10) if game.message in ("FREE", "BOUT_LOST") else game.wait(3)
        if len(found) != len(wanted) or not all(want in title for want, title in zip(wanted, found, strict=True)):
            raise Oddity(f"the last pages were {found}")
        game.wait(400)
        game.leave_title()
        self.runs += 1

    def play(self) -> str:
        game = self.game
        for _ in range(1 + self.seed % 3):
            if (ending := self.fight()) != "BOUT_WON":
                raise Oddity(f"the first run: {ending}")
        points = game.won
        self.lose()
        self.last_pages("ends", "")
        first = game.known()
        if (first.points, first.ended, first.won, first.heroes) != (points + 2, 1, 0, []):
            raise Oddity(f"after a first run with {points} wins: {first}")
        if game.call("Bar_Step") != 1 + (points + 2 >= 8):
            raise Oddity(f"{points + 2} points open {game.call('Bar_Step')} steps")

        while (ending := self.fight()) == "BOUT_WON":
            pass
        if ending != "FREE":
            raise Oddity(f"the second run: {ending} after {game.won}")
        team = [u.person for u in game.units("blue") if u.slot > 1 and not u.state & DEAD]
        self.last_pages("free", *(["hall"] if team else []), "")
        second = game.known()
        if sorted(hero.person for hero in second.heroes) != sorted(team) or second.won != 1:
            raise Oddity(f"{team} won, and the hall has {second.heroes}")
        if (second.points, second.ended) != (points + 2 + 9 + 2, 2) or "FREEDOM" not in second.challenges:
            raise Oddity(f"after freedom: {second}")
        if not team:
            return "nobody but the noble lived to see freedom"

        # A road where one of them waits in the first circuit
        for seed in range(1, 200):
            game.write(game.place("gRun"), struct.pack("<I", seed))
            if game.call("Hall_Circuit") == 1:
                break
        game.call("Run_Save")
        self.hero = game.call("Hall_Returns") & 0xFF
        while self.hero:
            if game.won > 1:
                raise Oddity(f"{self.hero} never came")
            if (ending := self.fight()) != "BOUT_WON":
                raise Oddity(f"the third run: {ending}")
        if not game.read(game.place("gQuarters"), 1)[0]:
            raise Oddity("no quarters in the third run")
        self.seen["quarters"] += 1
        retired = [hero for hero in game.known().heroes if hero.retired]
        if game.known().hall != second.hall or retired:
            raise Oddity("the hall changed in the middle of a run")
        kept = sum(n for what, n in self.seen.items() if what.endswith("kept"))
        if not kept:
            raise Oddity("no deal was kept")
        return f"three runs, {len(self.been)} screens switched off at, {kept} deals kept"


def save(seed: int) -> tuple[int, str, bool, Counter[str]]:
    player = Runs(seed)
    try:
        return seed, player.play(), True, player.seen
    except (Oddity, AssertionError) as wrong:
        player.game.screenshot(f"runs_{seed}_wrong")
        place = f"run {player.runs}, {player.game.won} wins, at {player.last!r}, turn {player.game.turn}"
        return (
            seed,
            f"{wrong} ({place}). See runs_{seed}_wrong.png",
            False,
            player.seen,
        )
    finally:
        player.game.close()


def main() -> None:
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    first = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    seen: Counter[str] = Counter()
    fine = True
    with ProcessPoolExecutor(4) as pool:
        for seed, ending, good, did in pool.map(save, range(first, first + count)):
            print(f"{'ok    ' if good else 'FAILED'} {seed}: {ending}", flush=True)
            seen += did
            fine &= good
    print(", ".join(f"{what} {n}" for what, n in seen.most_common()))
    sys.exit(not fine)


if __name__ == "__main__":
    main()
