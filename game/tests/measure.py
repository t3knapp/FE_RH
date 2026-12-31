#!/usr/bin/env python3
"""How hard is the third bout of a run, the Collector's? A decent computer player answers it in the real game.

python3 game/tests/measure.py path/to/game.gba runs [how many, 48]     plays runs up to the third bout, keeps the teams
python3 game/tests/measure.py path/to/game.gba big [dice, 2] [health attack speed defense, in hundredths ...]
                                                                       plays the third bout with each of those teams

ROAR_VARIANT="src/crowd.h:ROAR_LIVES 5:ROAR_LIVES 4" builds it with another rule instead. Several have ; between.

It builds a copy of the hack with pilot.c in it, in build/measure, so the hack itself never holds any of this. The
player weighs attacks by the game's own sums, sets rivals up, keeps out of reach, drinks, heals and buys encores. It
pushes nothing over, sets no traps and casts no tricks, so a person who does should win more.

The second command changes the rivals who stand beside the boss, or with "boss" before the numbers the boss alone,
or with "all" everyone, in memory only. Every variant has the same teams and the same dice, so differences are the
numbers'.
"""

import json
import math
import os
import random
import shutil
import struct
import subprocess
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from random_circuits import MATE, MATES, Journey
from random_fights import GONE, Oddity
from resting import Page, page

from game import BUILD, DEAD, HERE, MOVED, TITLE, Unit, constant, symbol

PLACE = BUILD / "measure"
TEAMS = PLACE / "teams"
MOST_TURNS = 20
STATS = 0x14  # power, skill, speed, defense, resistance in the game's unit
VULNERARY, STAVES = 0x6C, (0x4B, 0x4C)
PICKED_UP, SITS_OUT, CANTOING = 0x1, 0x8, 0x40


# ---------------------------------------------------------------- a build with the player in it


def swapped_rivals(source: str) -> str:
    """src/rivals.c for the other side, with a person's fears in place of a rival's."""
    changes = (
        ("#include \"cp_common.h\"\n",
         "#include \"cp_common.h\"\n#include \"crowd.h\"\n#include \"bm.h\"\n#include \"floor.h\"\n"
         "#define FACTION_BLUE 0x80\n#undef FACTION_RED\n#define FACTION_RED 0\n"
         "static int Pilot_Risk(struct Unit * unit, int x, int y, bool8 braced);\n"
         "bool8 Pilot_Leaves(struct Unit * target);\nint Pilot_Meal(struct Unit * unit, int x, int y);\n"),
        ("if (!OnTheSand(target) || (lured", "if (!OnTheSand(target) || Pilot_Leaves(target) || (lured"),
        ("#define BEING_FELLED 1200", "#define BEING_FELLED 2500"),
        ("#define HURT_PERCENT 60", "#define HURT_PERCENT 100"),
        ("Danger(x, y) * (IN_THE_OPEN + (Floor_WillSoak(x, y) ? SOAKED_DAMAGE * HURT_PERCENT : 0))",
         "Pilot_Risk(rival, x, y, FALSE) - Pilot_Meal(rival, x, y)"),
        ("s8 Rival_CanStopAt(", "static s8 Pilot_CanStopAt("),
        ("Rival_CanStopAt(", "Pilot_CanStopAt("),
        ("static int Danger(", "int Pilot_NotUsed("),
        ("outside = gPlaySt.chapterTurnNumber == 1 && lured == NULL;", "outside = FALSE;"),  # the rivals' rule alone
        ("    return gBmMapMovement[y][x] <=", "    if (!Floor_IsOpen(x, y)) /* wings carry them over it */\n"
         "        return FALSE;\n\n    return gBmMapMovement[y][x] <="),
        ("        GenerateUnitMovementMap(rival);",   # as the player is shown it: some only fly beside a friend
         "        GenerateUnitMovementMapExt(rival, UNIT_MOV(rival));"),
    )  # fmt: skip
    for old, new in changes:
        assert old in source, f"rivals.c has changed: no {old!r}"
        source = source.replace(old, new)
    return source.replace("static static", "static").split("static bool8 HasStaff(")[0]


def build(rom: Path) -> None:
    game = PLACE / "tree/game"
    shutil.rmtree(PLACE / "tree", ignore_errors=True)
    shutil.copytree(HERE, game, ignore=shutil.ignore_patterns("build", "__pycache__"))
    shutil.copytree(HERE.parent / "docs/arena/classes/data", PLACE / "tree/docs/arena/classes/data")
    rivals = swapped_rivals((game / "src/rivals.c").read_text())
    pilot = (game / "tests/pilot.c").read_text().replace("Rival_CanStopAt", "Pilot_CanStopAt")
    (game / "src/pilot.c").write_text(rivals + pilot)
    (game / "hooks/pilot.txt").write_text("listen fall Pilot_SeesFall 90\nlisten bout_begin Pilot_BoutBegins\n")
    for change in filter(None, os.environ.get("ROAR_VARIANT", "").split(";")):  # file:old text:new text
        file, old, new = change.split(":")
        text = (game / file).read_text()
        assert old in text, f"{file} has no {old!r}"
        (game / file).write_text(text.replace(old, new))
    decomp = HERE / "build/fireemblem8u"
    subprocess.run([sys.executable, game / "build.py", rom.resolve(), "--decomp", decomp], check=True)


# ---------------------------------------------------------------- the player


class Pilot(Journey):
    patience = 1500  # weighing everything takes many frames

    def think(self, again: bool = False) -> tuple[str, int, tuple[int, int], int, int, int]:
        self.call("Pilot_Think", int(again))
        what, unit, x, y, target, slot, _, _, worth = struct.unpack("<8Bi", self.read(self.place("gPilot"), 12))
        return ("nobody", "attacks", "waits")[what], unit, (x, y), target, slot, worth

    def by_slot(self, slot: int) -> Unit:
        return next(u for u in self.units() if u.slot == slot)

    def over(self) -> bool:
        return self.message in ("BOUT_WON", "BOUT_LOST", "FREE")

    def ready(self) -> bool:
        """On past boxes and the captain's fate, until the cursor is ours. FALSE once the bout is over."""
        for i in range(400):
            if self.over():
                return False
            if self.find_proc("sProc_Menu"):
                shown = self.menu()
                if "Finish them" in shown:
                    self.wait(10)
                    self.press("B", 10)  # an A too early may have asked why they can't be spared
                    self.choose("Finish them")
                    continue
                self.press("A" if "Steel" in " ".join(shown) else "B", 15)
            elif self.is_our_turn():
                return True
            else:
                self.press("B" if i % 5 == 4 else "A", 15)
        self.screenshot("measure_stuck")
        raise Oddity("frozen")

    def go(self, unit: Unit, to: tuple[int, int]) -> list[str]:
        """Walk there, and say what the menu has."""
        for calm in (0, 20, 60):
            self.point(*unit.at)
            self.wait(calm)
            self.press("A", 25)
            self.point(*to)
            self.wait(calm)
            self.press("A", 15)
            for _ in range(40):
                if self.find_proc("sProc_Menu"):
                    break
                self.wait(6)
            else:  # somebody else was still picked up
                for _ in range(3):
                    self.press("B", 15)
                continue
            self.wait(4)
            shown = self.menu()
            while shown[-1] not in ("Wait", "End"):  # a long menu takes the game a few frames to put together
                self.wait(4)
                if shown == self.menu():
                    break
                shown = self.menu()
            if "End" not in shown:
                return shown
            self.press("B", 30)  # the first A came too soon, and picked nobody up
        self.screenshot("measure_walk")
        raise Oddity(f"{unit} can't go to {to}")

    def attacks(self, unit: Unit, to: tuple[int, int], target: int, slot: int) -> None:
        usable = [i for i, (item, _) in enumerate(unit.items) if self.usable(unit, item)]
        shown = self.go(unit, to)
        if "Attack" not in shown:
            self.choose("Wait")
            return
        self.choose("Attack")
        for _ in range(usable.index(slot) if slot in usable else 0):
            self.press("D", 6)
        self.press("A", 25)
        for _ in range(10):
            if self.read(symbol("gBattleTarget") + 0x0B, 1)[0] == target:
                break
            self.press("R", 12)
        self.press("A", 30)

    def usable(self, unit: Unit, item: int) -> bool:
        packed = item | 1 << 8
        return bool(self.call("Rules_CanUse", self.unit_address_of(unit.slot), packed) & 0xFF)

    def drink(self, unit: Unit, to: tuple[int, int]) -> bool:
        place = next((i for i, (item, _) in enumerate(unit.items) if item == VULNERARY), None)
        if place is None or unit.health * 100 > unit.max_health * 55:
            return False
        self.go(unit, to)
        self.choose("Item")
        for _ in range(place):
            self.press("D", 6)
        self.press("A", 20)
        self.press("A", 40)
        return True

    def heal(self, unit: Unit) -> bool:
        """With a staff, whoever has lost the most and can be reached"""
        if not any(item in STAVES for item, _ in unit.items):
            return False
        hurt = [u for u in self.standing("blue") if u.slot != unit.slot and self.needs_healing(u)]
        taken = {u.at for u in self.standing("blue red") if u.slot != unit.slot}
        reach = self.reach(unit)
        for friend in sorted(hurt, key=lambda u: u.health - u.max_health):
            x, y = friend.at
            spots = [s for s in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if s in reach and s not in taken]
            if not spots:
                continue
            rivals = [u.at for u in self.standing("red")]
            spot = max(spots, key=lambda s: min((abs(s[0] - a) + abs(s[1] - b) for a, b in rivals), default=0))
            if "Staff" not in self.go(unit, spot):
                self.choose("Wait")
                return True
            self.choose("Staff")
            self.press("A", 25)
            for _ in range(6):
                picking = self.find_proc("gProcScr_TargetSelection")
                if picking and tuple(self.read(self.u32(picking + 0x30), 2)) == friend.at:
                    break
                self.press("R", 12)
            self.press("A", 40)
            return True
        return False

    def needs_healing(self, unit: Unit) -> bool:
        return unit.max_health - unit.health >= 8

    def reach(self, unit: Unit) -> set[tuple[int, int]]:
        self.point(*unit.at)
        self.press("A", 25)
        rows = self.u32(symbol("gBmMapMovement"))
        found = {(x, y) for y in range(10) for x, c in enumerate(self.read(self.u32(rows + 4 * y), 15)) if c < 120}
        for _ in range(2):
            self.press("B", 15)
        return found

    def standing(self, side: str) -> list[Unit]:
        return [u for u in self.units(side) if not u.state & GONE and u.health]

    def stay(self) -> None:
        """Riders may go on after an attack, and so may a few powers. They stop where they are."""
        for _ in range(3):  # an A meant for something else may have shown how far a rival goes
            if not any(u.health and u.state & 0xF == PICKED_UP for u in self.units("red")):
                break
            self.press("B", 20)
        others = (u for u in self.units("blue") if u.health and not u.state & (DEAD | MOVED | SITS_OUT))
        rider = next((u for u in others if u.state & (PICKED_UP | CANTOING)), None)
        if (
            rider and not rider.state & CANTOING
        ):  # or an A meant for the arena's own moment picked them up: put them down
            for _ in range(2):
                self.press("B", 15)
            rider = next((u for u in self.units("blue") if u.slot == rider.slot and u.state & PICKED_UP), None)
        if rider:
            self.point(*rider.at)
            self.press("A", 40)
            if self.find_proc("sProc_Menu"):
                self.choose("Wait")

    def turn_of_ours(self) -> None:
        healed: set[int] = set()
        for _ in range(16):
            if not self.ready():
                return
            self.stay()
            what, slot, to, target, weapon, _ = self.think()
            if what == "nobody":
                if not self.encore():
                    break
                continue
            unit = self.by_slot(slot)
            if what == "attacks":
                self.attacks(unit, to, target, weapon)
                continue
            if unit.slot not in healed:
                healed.add(unit.slot)
                if self.heal(unit):
                    continue
            if self.drink(unit, to):
                continue
            self.go(unit, to)
            self.choose("Wait")
        if self.ready():
            self.stay()
            turn = self.turn
            self.point(*self._empty_spot())
            self.press("A", 30)
            if self.find_proc("sProc_Menu") and "End" in self.menu():
                self.choose("End")
            for _ in range(60):
                if self.side or self.turn != turn or self.over():
                    break
                self.wait(5)

    def encore(self) -> bool:
        """Someone goes again, if they have an attack worth it and those who fall still live, or it could end things."""
        rivals = self.standing("red")
        if self.roar < 4 or (self.roar < 8 and len(rivals) > 1):
            return False
        what, slot, *_, worth = self.think(again=True)
        if what != "attacks" or worth < 1000:
            return False
        self.point(*self._empty_spot())
        self.press("A", 30)
        shown = self.menu()
        name = next((c for c in shown if c.strip() == "Encore"), None)
        if not name:
            self.press("B", 20)
            return False
        roar = self.roar
        self.choose(name)
        for _ in range(8):
            picking = self.find_proc("gProcScr_TargetSelection")
            if picking and tuple(self.read(self.u32(picking + 0x30), 2)) == self.by_slot(slot).at:
                break
            self.press("R", 12)
        self.press("A", 40)
        self.ready()
        return self.roar < roar

    def bout(self) -> dict[str, object]:
        """From our first turn to the end of it"""
        before = len(self.standing("blue"))
        fell: Counter[str] = Counter()
        standing = {u.person for u in self.standing("blue")}
        lowest, shown = 10, 0
        for _ in range(2 * MOST_TURNS):  # a turn that can't be ended must not go on for good
            if not self.ready() or self.turn > MOST_TURNS:
                break
            self.turn_of_ours()
            if self.over():
                break
            now = {u.person: u for u in self.units("blue")}
            lowest = min(lowest, self.roar)
            for person in list(standing):
                unit = now.get(person)
                if unit is None or unit.state & GONE or not unit.health:
                    standing.discard(person)
                    fell["dies" if unit is None or unit.state & 4 else "lives"] += 1
            if self.place("gCollector"):
                data = self.read(self.place("gCollector") + 8, 40)
                shown = max(shown, sum(bool(data[i * 8]) for i in range(5)))
        for person in standing:
            unit = next((u for u in self.units("blue") if u.person == person), None)
            if unit is None or unit.state & 4 or not unit.health:
                fell["dies" if unit is None or unit.state & 4 else "lives"] += 1
        won = self.message in ("BOUT_WON", "FREE")
        falls = [list(four) for four in struct.iter_unpack("<4B", self.read(self.place("gPilotFalls"), 32)) if four[3]]
        return {"won": won, "turns": self.turn, "ours": before, "died": fell["dies"], "saved": fell["lives"],
                "roar": self.roar, "grabbed": shown, "falls": falls}  # fmt: skip


# ---------------------------------------------------------------- the days between, as a sensible person has them


STOP = 8  # bytes: arena, type, danger, prize, boss, demand


class Days:
    def __init__(self, game: Pilot, dice: random.Random) -> None:
        self.game, self.dice = game, dice
        self.bought = 0
        self.danger = 0  # of the bout we go to
        self.arena = self.kind = 0  # and its ARENA_ and BOUT_

    def pick(self, seen: Page, row: int) -> None:
        for _ in range((row - seen.at) % seen.count):
            self.game.press("D", 4)
        self.game.press("A", 8)

    def pass_by(self) -> None:
        """Every screen until an arena opens"""
        game = self.game
        for _ in range(900):
            if not game.day_is_on():
                return
            seen = page(game)
            if seen:
                self.on(seen)
            elif game.step == "ROAD" and game.find_proc("sProc_Road"):
                self.on_the_road()
            else:
                game.wait(6)
        game.screenshot("measure_day")
        raise Oddity(f"never got past {game.step}: {page(game)}")

    def on_the_road(self) -> None:
        """Anywhere, or with ROAR_ROAD=blood to the blood bout"""
        game = self.game
        shown = game.read(game.place("gRoadMap"), 4 + 7 * STOP)
        at, dangers = shown[0], list(shown[6::STOP])
        if 3 not in dangers:  # not drawn yet
            game.wait(6)
            return
        blood = dangers.index(3)
        won = game.run()[5]
        if os.environ.get("ROAR_ROAD") != "blood" or won > 1 or blood < 3:
            press = self.dice.choice("DDUA")
        elif won == 1:
            press = "A" if at == blood else "D"
        else:  # one stop of the first round has no road to it
            press = "D" if at + blood == 5 else self.dice.choice("DDUA")
        if press == "A":
            self.arena, _, self.danger, _, _, _, self.kind, _ = shown[4 + at * STOP :][:STOP]
        game.press(press, 8)

    def on(self, seen: Page) -> None:
        game, dice, title = self.game, self.dice, seen.title
        if title.endswith("Sure?"):
            self.pick(seen, 0)
        elif title.startswith("Take up to two"):
            taken = game.read(game.place("gOffers") + 7, 1)[0]
            self.pick(seen, 5 if taken == 2 else dice.randrange(5) if taken == 0 else (seen.at + 1) % 5)
        elif title.startswith("Time for one"):
            team = list(game.units("blue"))
            low = sum(u.health * 2 < u.max_health for u in team)
            row = 0 if len(team) < 4 else 2 if low else 1
            if row == 1 and (seen.at == 2 or (seen.at == 1 and "Everyone had" in seen.about[0])):
                row = 2  # nobody is left to train
            if row != seen.at:
                self.move_to(row)
            else:
                game.press("A", 8)
        elif "joins" in title:
            full = len(list(game.units("blue"))) >= 4
            free = [i for i, row in enumerate(seen.rows[: seen.count - 1]) if not row.endswith("joined you")]
            self.pick(seen, seen.count - 1 if full or not free else dice.choice(free))
        elif title.startswith("Who leaves"):
            game.press("B", 8)
        elif title.startswith("Who gets a lesson"):
            if "Had" in seen.about[0]:
                game.press("D", 4)
            else:
                game.press("A" if dice.random() < 0.5 else "D", 8)
        elif title.startswith("The shop"):
            big = seen.count == 6
            if game.coins >= (10 if big else 11) and self.bought < 3:
                self.pick(seen, 0)
            elif big and game.coins >= 3 and "worn" not in seen.about[0] and self.bought < 5:
                self.bought += 2
                self.pick(seen, 1)
            else:
                self.bought = 0
                self.pick(seen, seen.count - 1)
        elif title.startswith("Buy"):
            self.bought += 1
            best = max((r for r in range(seen.count)), key=lambda r: self.wish(r, seen))
            if self.bought > 6 or game.coins < 3:
                game.press("B", 8)
            else:
                self.pick(seen, best)
                game.wait(10)
                now = page(game)
                if now and now.title.startswith("Buy"):
                    game.press("B", 8)
        elif title.startswith("Mend"):
            coins = game.coins
            game.press("A", 8)
            if game.coins == coins:
                game.press("B", 8)
        elif title.startswith("Who takes it"):
            rows = [i for i, row in enumerate(seen.rows)]
            for want in ("room", "Fills"):
                for i in rows[: len(list(game.units("blue")))]:
                    self.move_to(i)
                    now = page(game)
                    if now and want in now.about[1] and "make" not in now.about[1]:
                        game.press("A", 8)
                        return
            self.move_to(len(list(game.units("blue"))))
            game.press("A", 8)
            now = page(game)
            if now and now.title == title and now.about == seen.about[:1] + now.about[1:]:
                game.press("B", 8)  # bought, and nowhere to put it. What was won can only be left behind
                now = page(game)
                if now and now.title == title:
                    self.move_to(seen.count - 1)
                    game.press("A", 8)
        elif title.startswith("What makes room"):
            game.press("A", 8)
        elif title.startswith("Without a weapon"):
            self.pick(seen, 1)
        elif game.step in ("HOUSE", "WEAPON", "PAST", "CHANT", "QUARTERS", "REWARD", "NAME") or any(
            word in title for word in ("class", "legend", "Which power")
        ):
            self.pick(seen, dice.randrange(seen.count))
        else:
            game.press("A", 8)

    def move_to(self, row: int) -> None:
        for _ in range(12):
            seen = page(self.game)
            if seen and seen.at == row:
                return
            self.game.press("D", 4)

    def wish(self, row: int, seen: Page) -> float:
        """In the bigger shop one of its three weapons, else a Vulnerary"""
        big = seen.count > 9
        return self.dice.random() + (2 if big and row < 3 else 1 if row == (seen.count - 9) else 0)


# ---------------------------------------------------------------- measuring


def run_to_the_big_one(seed: int) -> list[dict[str, object]]:
    game = Pilot()
    found = []
    try:
        game.wait(TITLE)
        game.start_run(seed + 1000)
        days = Days(game, random.Random(seed))
        for bout in (1, 2, 3):
            days.pass_by()
            game.wait_for_turn()
            game.animations_off()
            if bout == 3:
                game.send(f"d {TEAMS / f'{seed}.state'}")
                game.read(0x02000000, 1)
                found.append({"seed": seed, "team": [describe(game, u) for u in game.units("blue")]})
                break
            result = game.bout()
            found.append(
                {"seed": seed, "bout": bout, "danger": days.danger, "arena": days.arena, "kind": days.kind, **result}
            )
            if not result["won"]:
                break
            for _ in range(80):
                if game.day_is_on():
                    break
                game.press("A", 10)
    except (Oddity, AssertionError) as wrong:
        game.screenshot(f"measure_{seed}")
        found.append({"seed": seed, "wrong": str(wrong)[:300]})
    finally:
        game.close()
    return found


def describe(game: Pilot, unit: Unit) -> str:
    items = {n: name for name, n in reversed(list(item_names().items()))}
    jobs = {n: name[4:] for name, n in constants().items() if name.startswith("JOB_")}
    held = ", ".join(f"{items.get(i, hex(i))} {uses}" for i, uses in unit.items)
    hurt = game.read(game.place("gRun") + MATES + (unit.slot - 1) * MATE, 1)[0]
    return (
        f"{jobs.get(unit.job, unit.job)} level {game.level(unit.slot)} {unit.health}/{unit.max_health}"
        f"{unit.stats}{' hurt' if hurt else ''}: {held}"
    )


def constants() -> dict[str, int]:
    return json.loads((BUILD / "names.json").read_text())["constants"]


def item_names() -> dict[str, int]:
    return {name[5:]: n for name, n in constants().items() if name.startswith("ITEM_")}


def big_bout(job: tuple[int, int, tuple[str, ...]]) -> dict[str, object]:
    seed, dice, variant = job
    game = Pilot()
    try:
        game.send(f"u {TEAMS / f'{seed}.state'}")
        rnd = random.Random(seed * 1000 + dice)
        game.write(symbol("gRNSeeds"), struct.pack("<3H", *(rnd.getrandbits(16) for _ in range(3))))
        change(game, variant)
        return {"seed": seed, "dice": dice, **game.bout()}
    except (Oddity, AssertionError) as wrong:
        game.screenshot(f"measure_big_{seed}_{dice}")
        return {"seed": seed, "dice": dice, "wrong": str(wrong)[:300]}
    finally:
        game.close()


def change(game: Pilot, variant: tuple[str, ...]) -> None:
    whom = variant[0] if variant and variant[0] in ("boss", "all") else "others"
    numbers = [int(n) for n in variant if n not in ("boss", "all")]
    if not numbers:
        return
    health, attack, speed, defense = numbers
    for unit in game.units("red"):
        if whom != "all" and (unit.person == constant("PID_COLLECTOR")) != (whom == "boss"):
            continue
        might = game.read(symbol("gItemData") + unit.items[0][0] * 36 + 0x15, 1)[0]
        power, skill, fast, sturdy, resists = unit.stats
        full = max(1, round(unit.max_health * health / 100))
        power = max(0, round((power + might) * attack / 100) - might)
        fast, sturdy, resists = round(fast * speed / 100), round(sturdy * defense / 100), round(resists * defense / 100)
        game.write(game.unit_address_of(unit.slot) + 0x12, bytes([full, full, power, skill, fast, sturdy, resists]))


def margin(wins: int, count: int) -> int:
    share = wins / count
    return round(196 * math.sqrt(max(share * (1 - share), 0.01) / count))


def add_up(name: str, results: list[dict[str, object]]) -> None:
    good = [r for r in results if "wrong" not in r]
    for r in results:
        if "wrong" in r:
            print("  WRONG", r)
    if not good:
        return
    n = len(good)

    def mean(key: str) -> float:
        return sum(float(str(r[key])) for r in good) / n

    wins = sum(bool(r["won"]) for r in good)
    clean = sum(bool(r["won"]) and not r["died"] for r in good)
    print(
        f"{name}: won {wins} of {n} ({100 * wins // n}%, +-{margin(wins, n)}), nobody died in {100 * clean // n}%, "
        f"{mean('turns'):.1f} turns, of {mean('ours'):.1f} died {mean('died'):.2f}, saved {mean('saved'):.2f}, "
        f"weapons on show {mean('grabbed'):.1f}",
        flush=True,
    )


def by_stop(fights: list[dict[str, object]]) -> dict[tuple[int, int], list[dict[str, object]]]:
    """By where they were, and what won them"""
    groups: dict[tuple[int, int], list[dict[str, object]]] = {}
    for fight in fights:
        groups.setdefault((int(str(fight["arena"])), int(str(fight["kind"]))), []).append(fight)
    return groups


def main() -> None:
    what, numbers = sys.argv[1], sys.argv[2:]
    TEAMS.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(4) as pool:
        if what == "runs":
            for old in TEAMS.iterdir():
                old.unlink()
            count = int(numbers[0]) if numbers else 48
            found = list(pool.map(run_to_the_big_one, range(count)))
            for bout in (1, 2):
                for danger in (1, 2, 3):
                    of = [r for run in found for r in run if (r.get("bout"), r.get("danger")) == (bout, danger)]
                    add_up(f"bout {bout}, danger {danger}", of)
            arenas = {n: name for name, n in constants().items() if name.startswith("ARENA_") and name != "ARENA_ROWS"}
            fought = [r for run in found for r in run if "won" in r]
            for (arena, kind), of in sorted(by_stop(fought).items()):
                add_up(f"{arenas.get(arena, arena)}{', captain' if kind else ''}", of)
            for run in found:
                last = run[-1]
                print(last["seed"], last.get("wrong") or last.get("team") or f"lost bout {last['bout']}")
            return
        dice, rest = int(numbers[0]) if numbers else 2, numbers[1:]
        variant = tuple(rest)
        seeds = sorted(int(path.stem) for path in TEAMS.glob("*.state"))
        jobs = [(seed, d, variant) for seed in seeds for d in range(dice)]
        fights: list[dict[str, object]] = []
        for result in pool.map(big_bout, jobs):
            fights.append(result)
            print("   ", *(f"{k} {v}" for k, v in result.items()), flush=True)
        add_up(" ".join(variant) or "as it is", fights)


if __name__ == "__main__":
    if os.environ.get("ROAR_MEASURES"):
        main()
    else:
        rom = Path(sys.argv[1])
        if sys.argv[2] == "runs":
            build(rom)
        inside = PLACE / "tree/game/tests"
        for ours in (HERE / "tests").glob("*.py"):
            shutil.copy(ours, inside)
        env = {**os.environ, "ROAR_MEASURES": "1", "FE8_ROM": str(rom.resolve())}
        sys.exit(subprocess.run([sys.executable, inside / "measure.py", *sys.argv[2:]], cwd=inside, env=env).returncode)
