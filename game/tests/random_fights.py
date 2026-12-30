#!/usr/bin/env python3
"""Whole fights played by chance, to look for freezes and for things that can't be. Every join runs this.

FE8_ROM=path/to/game.gba python3 game/tests/random_fights.py [how many, 20] [the first seed, 0]

It half knows what it does: it walks people somewhere and picks any command. In between it presses anything at all, and
now and then switches off. Every fourth fight has battle animations on. Of every eleven, one is with an Enchanter and a
Hexer, five are a strong team's against the bosses, and four are in the arenas that move. Every second one gives the
team pasts, names, practice and Chants, and two of every four classes, half of them legends. In one of every five the
others are beasts, and one of the four houses is on. Everyone who isn't a beast carries a consumable and a charm. Needs
a finished build.
"""

import random
import sys
import tomllib
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from building import dress_up
from fighting import Fight
from keeping import BIG, FORMS, KINDS, TROUBLES, claws, feed
from test_classes import CLASSES, MATE, MATES, START, WEAPONS, job

from game import DEAD, HOUSES, MOVED, UNIT, constant, names, symbol

GONE = DEAD | 0x1 | 0x8 | 0x20  # dead, hidden, not on the sand, carried
MOST_TURNS = 25
LIKED = (
    "Attack",
    "Sure crit",
    "Push",
    "Trap",
    "Encore",
    "Take",
    "Eat",
    "Feed",
    "Smash",
    "Enchant",
    "Curse",
    "Heal",
    "Raise",
    "Get up",
    "Element",
    "Let out",
    "Pull in",
    "Cut",
    "Step in",
    "Item",
    "Swap",
)
TABLES = Path(__file__).parent.parent / "tables"
CONSUMABLES, CHARMS = (
    {name: row["slot"] for name, row in tomllib.loads((TABLES / file).read_text())["item"].items()}
    for file in ("consumables.toml", "charms.toml")
)
CONSUMABLES["VULNERARY"] = 0x6C  # the original's
MOVING = "fire_lanes", "cistern", "lions_chain", "sinking_floor"
BOSSES = "collector", "beast_pit", "twins", "favorite", "old_champion"
FIGHTS = "first", "tricks", *BOSSES, *MOVING


class Oddity(Exception):
    pass


class Player:
    def __init__(self, seed: int) -> None:
        self.seed = seed
        self.dice = random.Random(seed)
        self.seen: Counter[str] = Counter()
        name = FIGHTS[seed % len(FIGHTS)]
        self.game = Fight.start(name, animations=seed % 4 == 0)
        if name in MOVING:  # long enough for the floor to act a few times
            for who in ("lord", "orsa", "kesh", "wick"):
                self.game.set(who, max_health=60, health=60)
            for who in ("captain", "rival", "rival_brute"):
                self.game.set(who, power=8, skill=12)
        if name == "tricks":  # with some health, so that there is time for tricks
            for who in ("lord", "vey", "moth", "wick"):
                self.game.set(who, max_health=60, health=60)
        if name in BOSSES:  # strong, or no fight is ever won this way
            for who in ("lord", "orsa", "kesh", "wick"):
                self.game.set(who, max_health=60, health=60, power=20, skill=25, defense=12)
        if seed % 2:
            dress_up(self.game, self.dice)
        if seed % 4 > 1:
            self.classes()
        self.game.write(self.game.place("gRun") + 7, bytes([self.dice.randrange(1, len(HOUSES))]))
        if seed % 5 == 1:
            self.pack()
        self.fill_the_hands()
        if self.lives_off_the_roar():
            self.game.call("Bar_BoutBegins")
            self.seen["with the Crowdpleaser"] += 1

    def lives_off_the_roar(self) -> bool:
        return self.game.read(self.game.place("gRun") + 7, 1)[0] == HOUSES.index("CROWDPLEASER")

    def classes(self) -> None:
        """Everyone has promoted along a way of their own."""
        game, dice = self.game, self.dice
        for unit in game.units("blue"):
            start = dice.choice([made for made in CLASSES.values() if made["kind"] == "starter"])
            first, second = dice.sample(start["promotes_to"], 2)
            address, table = game.unit_address_of(unit.slot), symbol("gClassData") + (job(first) - 1) * 84
            game.write(address + 4, table.to_bytes(4, "little"))
            game.write(address + 0x28, game.read(table + 0x2C, 8))
            game.write(address + 30, bytes(10))
            for i, kind in enumerate(CLASSES[first]["weapons"]):
                item = "STAFF_HEAL" if kind == "Staff" else WEAPONS[kind]
                game.write(address + 30 + 2 * i, bytes([constant("ITEM_" + item), 20]))
            legend = dice.choice((0, job(first), job(second)))
            mate = game.place("gRun") + MATES + (unit.slot - 1) * MATE
            game.write(mate + START, bytes([job(start["name"]), job(second), legend]))

    def pack(self) -> None:
        """Everyone but the noble is a beast, of any size, with anything in its belly."""
        game, dice = self.game, self.dice
        game.write(game.place("gRun") + 7, bytes([HOUSES.index("BEASTMASTER")]))
        for unit in list(game.units("blue"))[1:]:
            who = next(
                name[4:].lower() for name, n in names()["constants"].items() if name[:4] == "PID_" and n == unit.person
            )
            kind, foods = dice.choice(KINDS), FORMS[1:]
            address, table = (
                game.unit_address(who),
                symbol("gClassData") + (job(dice.choice((kind, BIG[kind]))) - 1) * 84,
            )
            game.write(address + 4, table.to_bytes(4, "little"))
            game.write(address + 0x28, game.read(table + 0x2C, 8))
            game.write(address + 30, bytes([claws(kind), dice.randrange(1, 6)]).ljust(10, b"\0"))
            game.write(game.place("gRun") + MATES + (unit.slot - 1) * MATE + START, bytes([job(kind), 0, 0]))
            feed(
                game,
                who,
                belly=tuple(dice.sample(foods, 3)),
                forms=tuple(dice.sample(foods, 2)),
                legend=dice.randrange(3),
                trouble=dice.choice(TROUBLES),
                stone=dice.random() < 0.3,
            )

    def fill_the_hands(self) -> None:
        for unit in self.game.units("blue"):
            things = [self.dice.choice(list(CONSUMABLES.values())), self.dice.choice(list(CHARMS.values()))]
            at = symbol("gUnitArrayBlue") + (unit.slot - 1) * UNIT + 30
            for i, thing in enumerate(things, start=len(unit.items)):
                if i < 5:
                    self.game.write(at + 2 * i, bytes([thing, 1]))

    def over(self) -> bool:
        return self.game.message.startswith("BOUT_") or self.game.message == "FREE"

    def look(self) -> None:
        """What must hold whenever it is our turn."""
        game = self.game
        roar = game.read(game.place("gCrowd"), 1)[0]
        if roar > 10:
            raise Oddity(f"roar {roar}")
        places: dict[tuple[int, int], int] = {}
        shared = self.lives_off_the_roar()
        for unit in game.units():
            if unit.state & GONE:
                continue
            if unit.health == 0:
                raise Oddity(f"{unit} stands at 0 health")
            if shared and unit.person < constant("PID_CAPTAIN") and (unit.health, unit.max_health) != (roar, 10):
                raise Oddity(f"{unit} doesn't have the roar for health, which is {roar}")
            if unit.at in places:
                raise Oddity(f"{unit} shares a tile with {places[unit.at]:#x}")
            if game.terrain(*unit.at) == 0x1A:
                raise Oddity(f"{unit} stands in a wall")
            places[unit.at] = unit.slot

    def back_to_the_map(self) -> None:
        """Out of whatever is open, until the cursor is ours. A freeze ends up here."""
        for i in range(500):
            if self.over():
                return
            if not self.game.map_is_up():
                self.game.leave_title()
            if self.game.is_our_turn():
                for _ in range(3):  # the cursor moves while someone is picked up, too
                    self.game.press("B", 15)
                if self.game.is_our_turn():
                    return
            self.game.press("B" if i % 3 else "A", 20)
        raise Oddity("frozen")

    def anything(self) -> None:
        for _ in range(self.dice.randrange(5, 40)):
            if self.over():  # what comes after it isn't to be pressed away
                return
            self.game.press(self.dice.choices("AUDLRBrlsS", (30, 12, 12, 12, 12, 12, 3, 3, 2, 2))[0], 6)

    def act(self) -> None:
        """Someone who hasn't gone walks next to a rival, or anywhere, and does whatever the menu offers."""
        game, dice = self.game, self.dice
        ready = [u for u in game.units("blue") if not u.state & (GONE | MOVED)]
        rivals = [u for u in game.units("red") if not u.state & GONE]
        if not ready or not rivals:
            return
        who = dice.choice(ready)
        game.point(*who.at)
        game.press("A", 40)
        rows, moves = game.u32(symbol("gBmMapMovement")), []
        taken = {u.at for u in game.units() if not u.state & GONE}
        for y in range(10):
            for x, cost in enumerate(game.read(game.u32(rows + 4 * y), 15)):
                if cost < 120 and ((x, y) == who.at or (x, y) not in taken):
                    moves.append((x, y))
        if not moves:
            return
        near = dice.choice(rivals).at
        if dice.random() < 0.8:
            moves = sorted(moves, key=lambda at: abs(at[0] - near[0]) + abs(at[1] - near[1]))[:3]
        game.point(*dice.choice(moves))
        game.press("A", 20)
        self.pick()

    def pick(self) -> None:
        for _ in range(4):
            for _ in range(20):
                if self.game.find_proc("sProc_Menu"):
                    break
                self.game.wait(5)
            else:
                return
            self.game.wait(12)  # the game takes a few frames to put a long one together
            offered = self.game.menu()
            if not offered:
                raise Oddity("a menu with nothing in it")
            liked = [c for c in LIKED if c in offered]
            command = self.dice.choice(liked if liked and self.dice.random() < 0.8 else offered)
            self.seen[command if command.isprintable() and command.isascii() else "another"] += 1
            self.game.choose(command)
            for _ in range(self.dice.randrange(3)):
                self.game.press(self.dice.choice("UDLR"), 8)
            self.game.press("A", 30)
            if command in ("Attack", "Sure crit"):
                self.game.press("A", 30)
                self.game.press("A", 60)
                return

    def pay(self) -> None:
        """An encore, a Chant, or a look at the guide"""
        for liked in (
            ("Encore", "Chant", "Chant", "Guide"),
            ("Shields Up", "Boo", "Switch", "Arm Me", "What they do", "Rules", "Classes", "Team", "Deal", "Deal"),
        ):
            offered = [c for c in liked if self.game.find_proc("sProc_Menu") and c in self.game.menu()]
            if not offered:
                break
            command = self.dice.choice(offered)
            self.seen[command] += 1
            self.game.choose(command)
        for _ in range(3):
            self.game.press(self.dice.choice("RRA"), 10)
        self.game.press("A", 60)

    def bout(self) -> str:
        """From our first turn to the closing words, or until it takes too long."""
        game, dice = self.game, self.dice
        while not self.over() and game.turn <= MOST_TURNS:
            for _ in range(5):
                self.back_to_the_map()
                if self.over():
                    break
                self.look()
                chance = dice.random()
                if chance < 0.7:
                    self.act()
                elif chance < 0.8:
                    game.point(*game._empty_spot())
                    game.press("A", 40)
                    self.pay()
                elif chance < 0.97:
                    self.anything()
                else:
                    self.seen["switched off"] += 1
                    game.power_cycle()
                    game.leave_title()
            self.back_to_the_map()
            if self.over():
                break
            game.point(*game._empty_spot())
            game.press("A", 40)
            for _ in range(20):  # someone who can still move goes there first
                if game.find_proc("sProc_Menu"):
                    break
                game.wait(5)
            else:  # nobody can stand there, so they stay
                mover = game.u32(symbol("gActiveUnit"))
                game.point(*game.read(mover + 0x10, 2))
                game.press("A", 40)
            if "End" not in game.menu():  # someone still had a move left after their attack
                self.seen["went on"] += 1
                game.choose("Wait")
                continue
            game.choose("End")
            if dice.random() < 0.15:  # in the middle of the rivals' turn
                game.wait(dice.randrange(400))
                if not self.over():
                    self.seen["switched off"] += 1
                    game.power_cycle()
                    game.leave_title()
        return game.message if self.over() else f"still going on turn {game.turn}"

    def play(self) -> str:
        game, ending = self.game, self.bout()
        if self.over():  # the title comes back, and a new fight can start
            for _ in range(60):
                if not game.map_is_up():
                    break
                game.press("A", 15)
            else:
                raise Oddity("the bout never ended")
            game.leave_title()
            game.wait_for_turn()
            if game.turn != 1:
                raise Oddity("Start went back to a finished bout")
        return ending


def fight(seed: int) -> tuple[int, str, bool, Counter[str]]:
    player = Player(seed)
    try:
        return seed, player.play(), True, player.seen
    except (Oddity, AssertionError) as wrong:
        player.game.screenshot(f"random_{seed}")
        return seed, f"{wrong} (turn {player.game.turn}). See random_{seed}.png", False, player.seen
    finally:
        player.game.close()


def main() -> None:
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    first = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    seen: Counter[str] = Counter()
    fine = True
    with ProcessPoolExecutor(4) as pool:
        for seed, ending, good, did in pool.map(fight, range(first, first + count)):
            print(f"{'ok    ' if good else 'FAILED'} {seed}: {ending}", flush=True)
            seen += did
            fine &= good
    print(", ".join(f"{what} {n}" for what, n in seen.most_common()))
    sys.exit(not fine)


if __name__ == "__main__":
    main()
