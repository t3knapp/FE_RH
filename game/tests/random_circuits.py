#!/usr/bin/env python3
"""Whole circuits played by chance, from the first screen of a run to the first turn behind the first big bout. Looks
for freezes, and adds up money, gear, wounds and levels on the way. Every join from the second on runs this.

FE8_ROM=path/to/game.gba python3 game/tests/random_circuits.py [how many, 20] [the first seed, 0]

Rivals are weakened, or hardly any circuit would be won this way. Every fifth one has them at full strength. Needs a
finished build.
"""

import random
import struct
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

from building import EPITHETS, dress_up
from fighting import Fight
from keeping import CLAWS, claws, kind_of
from random_fights import Oddity, Player
from resting import page

from game import DEAD, HOUSES, STEPS, TITLE, UNIT, Unit, symbol

RUN, MATES, MATE = 84, 24, 12  # struct Run, where its mates begin, and how long one is
PURSE = 3
ITEMS = (0x6C, 0x6D)  # Vulnerary and Elixir
CHARMS = range(0xDE, 0xEC)  # everything else that can be had so far is a weapon or a staff
MOST_PRESSES = 1500  # on all screens between two bouts
LAST_WORDS = ("Go on", "That's everyone")

Things = Counter[tuple[int, int]]  # which and its uses, and how many


class Journey(Fight):
    """A run, and what it has"""

    def run(self) -> bytes:
        return self.read(self.place("gRun"), RUN)

    @property
    def step(self) -> str:
        return STEPS[self.run()[4]]

    @property
    def won(self) -> int:
        return self.run()[5]

    @property
    def coins(self) -> int:
        return struct.unpack_from("<H", self.run(), 12)[0]

    @property
    def roar(self) -> int:
        return self.read(self.place("gCrowd"), 1)[0]

    def unit(self, who: str) -> Unit:
        """Two rivals can be of one kind. Then the one who still stands."""
        first = super().unit(who)
        return next((u for u in self.units() if u.person == first.person and u.alive), first)

    def level(self, slot: int) -> int:
        return self.read(symbol("gUnitArrayBlue") + (slot - 1) * UNIT + 8, 1)[0]

    def fell_and_lives(self, slot: int) -> bool:
        return self.run()[MATES + (slot - 1) * MATE] != 0

    def rack(self) -> list[tuple[int, int]]:
        data = self.run()[14:22]
        return [(data[i], data[i + 1]) for i in range(0, 8, 2) if data[i]]

    def things(self) -> Things:
        """Everything the team has: in hand, on the rack, and won but not handed out. Claws are part of a beast."""
        found = Counter(self.rack())
        for unit in self.units("blue"):
            found.update(thing for thing in unit.items if thing[0] not in map(claws, CLAWS))
        waiting = self.read(self.place("gRest"), 8)
        found.update((waiting[i], waiting[i + 1]) for i in range(0, 8, 2) if waiting[i])
        return found

    def belongings(self) -> tuple[object, ...]:
        return self.coins, self.things(), [(u.person, u.max_health, self.level(u.slot)) for u in self.units("blue")]


class Traveller(Player):
    game: Journey

    def __init__(self, seed: int) -> None:
        self.seed = seed
        self.dice = random.Random(seed)
        self.seen: Counter[str] = Counter()
        self.game = Journey()
        self.game.wait(TITLE)
        self.game.start_run(seed + 1)

    def switch_off(self) -> None:
        """And on again. Nothing is lost, and nothing is there twice."""
        before = self.game.step, self.game.belongings()
        self.seen["switched off between bouts"] += 1
        self.game.power_cycle()
        self.game.leave_title()
        self.game.wait(20)
        after = self.game.step, self.game.belongings()
        # The last page of a screen may only say what was done. Then the next screen comes
        if after[1] != before[1] or not 0 <= STEPS.index(after[0]) - STEPS.index(before[0]) <= 1:
            raise Oddity(f"switched off with {before}, and came back to {after}")

    def day(self) -> None:
        """Any choice on any screen, until an arena opens."""
        game, dice = self.game, self.dice
        for presses in range(MOST_PRESSES):
            if not game.day_is_on():
                return
            seen = page(game)
            if seen:
                if dice.random() < 0.02:
                    self.switch_off()
                    continue
                last = next((row for row in seen.rows if row in LAST_WORDS), None)
                if last and dice.random() < 0.3:
                    for _ in range(seen.rows.index(last) - seen.at + seen.top):
                        game.press("D", 4)
                else:
                    for _ in range(dice.randrange(seen.count)):
                        game.press("D", 4)
                self.seen[f"page: {seen.title}"] += 1
                game.press("B" if dice.random() < 0.1 else "A", 8)
            else:
                game.press(dice.choice("UDLRAAAB"), 8)
            if game.coins > 200:
                raise Oddity(f"{game.coins} coins")
            if presses % 20 == 0:
                self.check_the_team()
        raise Oddity(f"never got past {game.step}")

    def check_the_team(self) -> None:
        team = [u for u in self.game.units("blue")]
        if self.game.step not in ("ROAD", "NAME", "READY"):
            return
        if not 1 <= len(team) <= 4 or len({u.person for u in team}) != len(team):
            raise Oddity(f"a team of {team}")
        for u in team:
            tools = sum(item in ITEMS for item, _ in u.items)
            charms = sum(item in CHARMS for item, _ in u.items)
            if kind_of(u.job) and [item for item, _ in u.items] != [claws(kind_of(u.job))]:
                raise Oddity(f"{u} carries {u.items}")
            if tools > 1 or charms > 1 or len(u.items) - tools - charms > 2 or not u.items:
                raise Oddity(f"{u} carries {u.items}")

    def weaken(self) -> None:
        """The rivals. And ours can take more."""
        for u in list(self.game.units("red")):
            at = symbol("gUnitArrayRed") + (u.slot - 0x81) * UNIT
            self.game.write(at + 0x12, bytes([max(1, u.max_health // 3)] * 2))
            self.game.write(at + 0x14, bytes([0, u.stats[1] // 3]))
        for u in list(self.game.units("blue")):
            self.game.write(symbol("gUnitArrayBlue") + (u.slot - 1) * UNIT + 0x17, bytes([15, 15]))  # defenses

    def names(self) -> list[str]:
        """What was earned in the bout that was just won"""
        run = self.game.read(self.game.place("gRun") + 24, 48)
        return [EPITHETS[n] for mate in range(4) for n in run[mate * 12 + 2 :][:2] if n]

    def rest(self) -> None:
        """The bout is won and the words are up. On to the first page, and add up what it says."""
        game = self.game
        fallen = {u.person for u in game.units("blue") if u.state & DEAD}
        before = {u.person: (u, game.level(u.slot)) for u in game.units("blue") if u.person not in fallen}
        things = game.things()
        for _ in range(200):
            if game.step == "LEVEL" and page(game):
                break
            game.wait(10) if game.day_is_on() else game.press("A", 10)
        else:
            raise Oddity("no page came after the win")
        if game.things() != things:
            raise Oddity(f"had {things}, and now {game.things()}")
        after = {u.person: u for u in game.units("blue")}
        if set(after) != set(before):
            raise Oddity(f"{set(before)} lived, but the team is {set(after)}")
        for person, (old, level) in before.items():
            new = after[person]
            half = (new.max_health + 1) // 2
            gains = 1 + game.call("Past_ExtraExp", game.unit_address_of(new.slot)) // 100  # Scholars learn more
            rested = min(new.max_health, old.health + gains + (new.max_health + 2) // 3)
            if new.health != (rested if old.health else half) or game.fell_and_lives(new.slot) != (old.health == 0):
                raise Oddity(f"{old} rested and is {new}")
            if game.level(new.slot) != level + gains:
                raise Oddity(f"{new} went from level {level} to {game.level(new.slot)}")

    def play(self) -> str:
        game = self.game
        while True:
            self.day()
            game.wait_for_turn()
            if self.seed % 4:
                game.animations_off()
            if game.won == 3:
                return f"through, with {len(list(game.units('blue')))} of ours"
            if self.seed % 5:
                self.weaken()
            if self.seed % 3 == 0:
                dress_up(game, self.dice)
            names = self.names()
            self.seen[f"bouts for the {HOUSES[game.run()[7]]}"] += 1
            coins, number = game.coins, game.won + 1
            ending = self.bout()
            if ending != "BOUT_WON":
                break
            tickets = 12 in game.read(game.place("gChants"), 3)  # Season Tickets
            if (game.won, game.coins) != (number, coins + PURSE + game.roar * (1 + tickets)):
                raise Oddity(f"bout {number} with {coins} coins and {game.roar} roar: {game.won}, {game.coins}")
            self.rest()
            self.seen["bouts with everyone's deeds counted"] += 1
            for name in (Counter(self.names()) - Counter(names)).elements():
                self.seen[f"named {name}"] += 1
        if ending == "BOUT_LOST":
            for _ in range(60):
                if not game.map_is_up():
                    break
                game.press("A", 15)
            else:
                raise Oddity("the lost bout never ended")
            game.leave_title()
            game.wait(60)
            if game.step != "HOUSE" or game.won or game.coins or game.things():
                raise Oddity(f"a new run begins at {game.step} with {game.belongings()}")
        return f"{ending} in bout {number}"


def circuit(seed: int) -> tuple[int, str, bool, Counter[str]]:
    player = Traveller(seed)
    try:
        return seed, player.play(), True, player.seen
    except (Oddity, AssertionError) as wrong:
        player.game.screenshot(f"circuit_{seed}")
        return seed, f"{wrong} (after {player.game.won} wins). See circuit_{seed}.png", False, player.seen
    finally:
        player.game.close()


def main() -> None:
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    first = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    seen: Counter[str] = Counter()
    fine = True
    with ProcessPoolExecutor(4) as pool:
        for seed, ending, good, did in pool.map(circuit, range(first, first + count)):
            print(f"{'ok    ' if good else 'FAILED'} {seed}: {ending}", flush=True)
            seen += did
            fine &= good
    print(", ".join(f"{what} {n}" for what, n in seen.most_common()))
    sys.exit(not fine)


if __name__ == "__main__":
    main()
