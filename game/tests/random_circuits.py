#!/usr/bin/env python3
"""Whole circuits played by chance, from the first screen of a run to the first turn behind the first big bout. Looks
for freezes, and adds up money, gear, wounds and levels on the way. Every join from the second on runs this.

FE8_ROM=path/to/game.gba python3 game/tests/random_circuits.py [how many, 20] [the first seed, 0] [late | whole]

late: the second and the third circuit in place of the first, with a team that has classes, legends, relics and charms.
whole: all nine bouts, the last page and the start of the next run, with one house after the other.

Rivals are weakened, or hardly any circuit would be won this way. Every fifth one has them at full strength. Needs a
finished build.
"""

import random
import struct
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

from building import EPITHETS, dress_up
from fighting import Fight
from keeping import CLAWS, claws, kind_of
from random_fights import CHARMS, CONSUMABLES, Oddity, Player
from resting import item, page, too_long
from saving import TEACHES, Hero, Record, hall_of
from test_classes import WEAPONS
from test_patrons import PATRONS, STATES

from game import DEAD, HOUSES, STEPS, TITLE, UNIT, Unit, constant, symbol

RUN, MATES, MATE = 84, 24, 12  # struct Run, where its mates begin, and how long one is
PURSES = (3, 5, 7)  # by circuit
MOST_PRESSES = 1500  # on all screens between two bouts
LAST_WORDS = ("Go on", "That's everyone")
RELIC_OF = {
    item(WEAPONS[kind]): [item(name) for name in names]
    for kind, names in {
        "Sword": ("SWORD_AUDHULMA", "SWORD_SIEGLINDE"),
        "Lance": ("LANCE_SIEGMUND", "LANCE_VIDOFNIR"),
        "Axe": ("AXE_GARM",),
        "Bow": ("BOW_NIDHOGG",),
        "Anima": ("ANIMA_EXCALIBUR",),
        "Light": ("LIGHT_IVALDI",),
        "Dark": ("DARK_GLEIPNIR",),
    }.items()
}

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
        # A relic never wears out. The game's save keeps 63 for its 255 uses, and nothing reads either
        return Counter((thing, 0 if uses in (63, 255) else uses) for thing, uses in found.elements())

    def belongings(self) -> tuple[object, ...]:
        return self.coins, self.things(), [(u.person, u.max_health, self.level(u.slot)) for u in self.units("blue")]


# pages that can come first of all after a win
BEFORE_LEVELS = ("Now open", "Your first Chant", "For the whole run. Sure?")


JOBS = (  # with a weapon each, for those in the hall
    *(("SWORDMASTER", "SWORD_STEEL"), ("GENERAL", "GUARD_LANCE"), ("SNIPER", "BOW_STEEL"), ("SAGE", "ANIMA_FIRE")),
    *(("BERSERKER", "AXE_KILLER"), ("DRUID", "DARK_FLUX"), ("BISHOP", "LIGHT_SHINE"), ("SURGEON", "STAFF_HEAL")),
    *(("RANGER", "BOW_BRAVE"), ("PALADIN", "LANCE_STEEL"), ("GREAT_HOUND", "FANGS"), ("BONES", "BONE_BLADE")),
)
STARTS = ("BLADE", "CRUSHER", "SPEAR", "ARCHER")


def a_hall(dice: random.Random) -> bytes:
    """Twelve who won before, two of whom were captains once. The first is the best of the last team"""
    people = dice.sample([constant("PID_ENZO") + n for n in range(21)], 2) + dice.sample(range(2, 26), 10)
    dice.shuffle(people)
    heroes = []
    for i, person in enumerate(people):
        job, weapon = dice.choice(JOBS)
        second, legend = (constant(f"JOB_{dice.choice(STARTS)}") for _ in range(2))
        stats = tuple(dice.randrange(4, 25) for _ in range(5))
        names = tuple(dice.sample(range(1, len(EPITHETS)), 2))
        first = constant(f"JOB_{dice.choice(STARTS)}")
        worn = (item(weapon), item("VULNERARY"), 0, 0)
        who = person, constant(f"JOB_{job}"), first, second, legend, 9
        heroes.append(Hero(*who, (40, *stats), worn, names, best=int(i == 0)))
    return hall_of(*heroes)


class Traveller(Player):
    game: Journey
    agrees = 0.3  # to a patron's deal

    def __init__(self, seed: int, late: bool = False, whole: bool = False) -> None:
        self.seed = seed
        self.house = HOUSES[1 + seed % 4] if whole else ""
        self.start = 3 + 3 * (seed % 2) if late else 0
        self.dice = random.Random(seed)
        self.seen: Counter[str] = Counter()
        self.deal = ""  # the patron whose deal is on
        self.cold = 0  # the Widow was let down, and the crowd knows
        self.left = 0  # of the roar, after a win
        self.game = Journey()
        if seed % 4 != 3:  # what earlier runs opened. Every fourth has everything
            points = self.dice.choice((0, 7, 20, 44, 79))
            if whole:  # enough for the house it plays, at least
                points = max(points, (0, 8, 29, 62)[seed % 4])
            self.game.record = Record(points=points, done=self.dice.getrandbits(17), ended=seed % 4)
        if seed % 8 > 3:
            self.game.record = replace(self.game.record or Record(), runs=9, hall=a_hall(self.dice))
        if seed % 2:  # the old gambler teaches
            self.game.record = replace(self.game.record or Record(), gambler=TEACHES)
        self.game.wait(TITLE)
        self.game.start_run(seed + 1, "ROAD" if late else "", self.start)

    def switches_off(self, title: str) -> bool:
        return self.dice.random() < 0.02

    def switch_off(self) -> None:
        """And on again. Nothing is lost, and nothing is there twice."""
        before = self.game.step, self.game.belongings()
        was_paid = self.has_paid()
        self.seen["switched off between bouts"] += 1
        self.game.power_cycle()
        self.game.leave_title()
        self.game.wait(20)
        after = self.game.step, self.game.belongings()
        # The last page of a screen may only say what was done. Then the next screen comes
        if self.has_paid() and not was_paid:  # and that was the page of a patron, who pays as it opens
            after = after[0], before[1]
        if after[1] != before[1] or not 0 <= STEPS.index(after[0]) - STEPS.index(before[0]) <= 1:
            raise Oddity(f"switched off with {before}, and came back to {after}")

    def has_paid(self) -> bool:
        """The patron, for the last bout"""
        return self.game.read(self.game.place("gDeal") + 10, 1)[0] != 0

    def day(self) -> None:
        """Any choice on any screen, until an arena opens."""
        game, dice = self.game, self.dice
        for presses in range(MOST_PRESSES):
            if not game.day_is_on():
                return
            patron, state, _, later = game.read(game.place("gDeal"), 4)
            self.deal = PATRONS[patron] if STATES[state] == "TAKEN" else ""
            self.cold = later & 1
            seen = page(game)
            if seen:
                if long := too_long(game):
                    raise Oddity(f"too long: {long}")
                if self.switches_off(seen.title):
                    self.switch_off()
                    continue
                if self.house and game.step == "HOUSE":
                    for _ in range((HOUSES.index(self.house) - 1 - seen.at) % seen.count):
                        game.press("D", 4)
                    game.press("A", 8)
                    continue
                if "Take the deal" in seen.rows and dice.random() < self.agrees:  # or most would be turned down
                    for _ in range((seen.rows.index("Take the deal") - seen.at) % seen.count):
                        game.press("D", 4)
                    game.press("A", 8)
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
        if self.game.step not in ("ROAD", "NAME", "PATRON", "READY"):
            return
        if not 1 <= len(team) <= self.game.call("Team_Room") or len({u.person for u in team}) != len(team):
            raise Oddity(f"a team of {team}")
        for u in team:
            carried = [item for item, _ in u.items]
            tools, charms = (sum(item in kind.values() for item in carried) for kind in (CONSUMABLES, CHARMS))
            most = 3 if CHARMS["BIG_BELT"] in carried else 2
            if kind_of(u.job) and carried != [claws(kind_of(u.job))]:
                raise Oddity(f"{u} carries {u.items}")
            if tools > 1 or charms > 1 or len(carried) - tools - charms > most or not carried:
                raise Oddity(f"{u} carries {u.items}")

    def check_the_sand(self) -> None:
        """As many of ours as there should be, and nobody on top of anybody"""
        team = list(self.game.units("blue"))
        up = [u.at for u in team if not u.state & (DEAD | 8)]
        self.seen[f"bouts with a deal: {self.deal}" if self.deal else "bouts without a deal"] += 1
        if len(team) == 5:
            self.seen["bouts with one of five on the bench"] += 1
        if len(up) != min(len(team), 4) - (self.deal == "GENERAL") or len(set(up)) != len(up):
            raise Oddity(f"{team} are here, and {len(up)} of them fight. The deal: {self.deal or 'none'}")

    def weaken(self) -> None:
        """The rivals. And ours can take more, the later the more."""
        sturdy = 15 + 5 * (self.game.won // 3 if self.house else 0)
        for u in list(self.game.units("red")):
            at = symbol("gUnitArrayRed") + (u.slot - 0x81) * UNIT
            self.game.write(at + 0x12, bytes([max(1, u.max_health // 3)] * 2))
            self.game.write(at + 0x14, bytes([0, u.stats[1] // 3]))
        for u in list(self.game.units("blue")):
            self.game.write(symbol("gUnitArrayBlue") + (u.slot - 1) * UNIT + 0x17, bytes([sturdy] * 2))  # defenses

    def names(self) -> list[str]:
        """What was earned in the bout that was just won"""
        run = self.game.read(self.game.place("gRun") + 24, 60)
        return [EPITHETS[n] for mate in range(5) for n in run[mate * 12 + 2 :][:2] if n]

    def rest(self) -> None:
        """The bout is won and the words are up. On to the first page, and add up what it says."""
        game = self.game
        self.left = game.roar
        fallen = {u.person for u in game.units("blue") if u.state & DEAD}
        before = {u.person: (u, game.level(u.slot)) for u in game.units("blue") if u.person not in fallen}
        things = game.things()
        for _ in range(200):
            seen = page(game)
            if seen and seen.title in BEFORE_LEVELS:
                self.seen[f"page: {seen.title}"] += 1
                if long := too_long(game):
                    raise Oddity(f"too long: {long}")
            elif game.step == "LEVEL" and seen:
                break
            on_the_way = game.day_is_on() and not seen and not game.find_proc("sProc_Talk")  # the old gambler's
            game.wait(10) if on_the_way else game.press("A", 10)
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
            if self.lives_off_the_roar():
                rested = new.max_health
            if new.health != (rested if old.health else half) or game.fell_and_lives(new.slot) != (old.health == 0):
                raise Oddity(f"{old} rested and is {new}")
            if game.level(new.slot) != level + gains:
                raise Oddity(f"{new} went from level {level} to {game.level(new.slot)}")

    def arm(self) -> None:
        """A strong build for everyone, once: a relic for whoever can use one, a consumable and a charm"""
        self.classes()
        for u in list(self.game.units("blue")):
            relics = [RELIC_OF[thing] for thing, _ in u.items if thing in RELIC_OF]
            if relics:
                self.game.write(self.game.unit_address_of(u.slot) + 30, bytes([self.dice.choice(relics[0]), 0xFF]))
        self.fill_the_hands()
        dress_up(self.game, self.dice)

    def last_page(self) -> None:
        """What became of everyone (B33), and then the next run"""
        game = self.game
        for _ in range(200):
            seen = page(game)
            if seen:
                break
            if game.message == "FREE" or game.find_proc("sProc_Talk"):
                game.press("A", 10)
            else:  # the page is on its way, and would be pressed away
                game.wait(5)
        else:
            raise Oddity("free, and nothing is said")
        if seen.title in BEFORE_LEVELS:  # a press of the fight went on to here, past the page before
            self.seen["the closing page went by"] += 1
            seen = None
        team = len(list(game.units("blue")))
        rows = team + (game.call("Dead_Count") & 0xFF)  # those who died on the way are behind the team
        if seen and ("free" not in seen.title or seen.count != rows or too_long(game)):
            raise Oddity(f"the last page is {seen}")
        game.wait(60)
        game.screenshot(f"free_{self.seed}")
        if seen and team > 1:  # then who enters the hall (B39)
            entered = game.known().heroes[: team - 1]
            if not {hero.person for hero in entered} <= {unit.person for unit in game.units("blue")}:
                raise Oddity(f"in the hall are {entered}")
        for _ in range(60):
            game.press("A", 10)
            if game.step == "HOUSE" and page(game):
                return
        raise Oddity("no new run begins")

    def play(self) -> str:
        game = self.game
        while True:
            self.day()
            game.wait_for_turn()
            if self.seed % 4:
                game.animations_off()
            if game.won == self.start + 3 and not self.house:
                return f"through, with {len(list(game.units('blue')))} of ours"
            stolen = game.call("Teams_AreShowmen") & 1 if self.lives_off_the_roar() else 0
            starts = [max(1, max(1, roar - stolen) - self.cold) for roar in (self.left, min(10, self.left + 4))]
            if self.lives_off_the_roar() and self.left and game.roar not in starts:
                raise Oddity(f"{self.left} roar was left, and now there is {game.roar}")
            self.check_the_sand()
            if self.start and game.won == self.start:
                self.arm()
            if self.seed % 5:
                self.weaken()
            if self.seed % 3 == 0:
                dress_up(game, self.dice)
            names = self.names()
            self.seen[f"bouts for the {HOUSES[game.run()[7]]}"] += 1
            coins, number = game.coins, game.won + 1
            ending = self.bout()
            if number == 9 and ending == "FREE":
                self.last_page()
                return f"free, with {len(list(game.units('blue')))} of ours, {self.house or 'any house'}"
            if ending != "BOUT_WON":
                break
            tickets = 12 in game.read(game.place("gChants"), 3)  # Season Tickets
            paid = 0 if self.lives_off_the_roar() else game.roar * (1 + tickets)
            if (game.won, game.coins) != (number, coins + PURSES[(number - 1) // 3] + paid):
                raise Oddity(f"bout {number} with {coins} coins and {game.roar} roar: {game.won}, {game.coins}")
            self.rest()
            self.seen["bouts with everyone's deeds counted"] += 1
            for name in (Counter(self.names()) - Counter(names)).elements():
                self.seen[f"named {name}"] += 1
        if ending == "BOUT_LOST":
            for _ in range(60):
                if not game.map_is_up():
                    break
                seen = page(game)
                game.press("B" if seen else "A", 15)
                if seen:
                    self.seen[f"page: {seen.title}"] += 1
            else:
                raise Oddity("the lost bout never ended")
            game.leave_title()
            game.wait(60)
            if game.step != "HOUSE" or game.won or game.coins or game.things():
                raise Oddity(f"a new run begins at {game.step} with {game.belongings()}")
        return f"{ending} in bout {number}"


def circuit(seed: int, late: bool = False, whole: bool = False) -> tuple[int, str, bool, Counter[str]]:
    player = Traveller(seed, late, whole)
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
    late, whole = "late" in sys.argv, "whole" in sys.argv
    seen: Counter[str] = Counter()
    fine = True
    with ProcessPoolExecutor(4) as pool:
        for seed, ending, good, did in pool.map(circuit, range(first, first + count), [late] * count, [whole] * count):
            print(f"{'ok    ' if good else 'FAILED'} {seed}: {ending}", flush=True)
            seen += did
            fine &= good
    print(", ".join(f"{what} {n}" for what, n in seen.most_common()))
    sys.exit(not fine)


if __name__ == "__main__":
    main()
