#!/usr/bin/env python3
"""How many whole runs does a decent computer player win, with each house? Nine bouts to freedom in the real game.

python3 game/tests/whole_runs.py path/to/game.gba [runs for each house, 12] [the first seed, 0] [houses, all four]
python3 game/tests/whole_runs.py add [file, build/measure/whole.jsonl]      adds up what was played

The player is measure.py's: it weighs attacks by the game's own sums, keeps out of reach, drinks, heals and buys
encores. The Beastmaster feeds on purpose: what the noble doesn't need goes to whichever beast gets the most out of it,
steel is bought as food before a beast takes a form, and beasts eat off the sand. Between bouts it goes where there is
the least danger, fills the team, trains, patches up and sees to it that nobody runs out of weapons, and leaves every
choice of class, name and pack to chance. It never uses a class's commands, tricks, charms, traps or the floor, so a
person should win more. The Warlord stays at three people, or as many as ROAR_WARLORDS says, for each empty place makes
the noble stronger. All houses play the same seeds.

What earlier runs left is ROAR_SAVE: "new" for a very first run, which only has the Warlord, "open" with everything
unlocked and nobody in the hall (as it is without it), "hall" with everything and twelve champions. ROAR_DEALS says how
many of ten patrons' offers are taken, 0 without it. With ROAR_ROAD=blood it goes to every blood bout it can reach,
which is where someone from the hall can wait, and with ROAR_ROAD=later only from the second circuit on.
"""

import json
import os
import random
import re
import shutil
import subprocess
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

from keeping import FORMS, kind_of
from measure import PLACE, STOP, Days, Pilot, add_up, build, constants, describe, item_names
from random_circuits import MATE, MATES, a_hall
from random_fights import Oddity
from resting import Page, page
from saving import EVERYTHING, Record
from test_patrons import PATRONS, STATES
from test_quarters import QUARTERS

from game import HERE, HOUSES, TITLE, Unit, constant, symbol

FOUND = Path(os.environ.get("ROAR_FOUND", PLACE / "whole.jsonl"))
SAVE = os.environ.get("ROAR_SAVE", "open")
DEALS = int(os.environ.get("ROAR_DEALS", "0"))
ORDER = ("WARLORD", "STANDARD_BEARER", "BEASTMASTER", "CROWDPLEASER")
BOUTS = 9
BOSSES = (
    "COLLECTOR",
    "PIT_HOUND",
    "PIT_SPIDER",
    "PIT_DEAD",
    "PIT_BONES",
    "PIT_EYE",
    "CASTOR",
    "FAVORITE",
    "OLD_CHAMPION",
)
GUARDS, KEEPER = "CROWDPLEASER", "BEASTMASTER"
FOODS = ("BOW_STEEL", "ANIMA_FIRE", "STAFF_HEAL", "SWORD_STEEL")  # steel that becomes different forms, best first
STEEL_PRICE, ENOUGH_BLOWS = 5, 9
BASICS = (  # always for sale, at the end of the list
    *("VULNERARY", "SWORD_STEEL", "LANCE_STEEL", "AXE_STEEL", "BOW_STEEL"),
    *("ANIMA_FIRE", "LIGHT_LIGHTNING", "DARK_FLUX", "STAFF_HEAL"),
)


class WholePilot(Pilot):
    """And what only one house needs to know"""

    house = ""

    def needs_healing(self, unit: Unit) -> bool:
        """There it guards, so it is for whoever has no guard yet"""
        if self.house == GUARDS:
            return not self.call("Bar_IsGuarded", self.unit_address_of(unit.slot)) & 1
        return super().needs_healing(unit)

    def encore(self) -> bool:
        """Roar is life in that house, so the last six are not for sale unless it ends the bout"""
        if self.house == GUARDS and self.roar < (3 if len(self.standing("red")) == 1 else 7):
            return False
        return super().encore()


class WholeDays(Days):
    """Any house, up to the ninth bout"""

    def __init__(self, game: Pilot, dice: random.Random, house: str) -> None:
        super().__init__(game, dice)
        self.house = house
        self.most = int(os.environ.get("ROAR_WARLORDS", "3")) if house == "WARLORD" else 4
        self.titles: Counter[str] = Counter()
        self.want: tuple[int, int] | None = None  # whose hands are nearly empty, and the row of what they need
        self.rounds = 0  # in one shop
        self.trained = False  # everyone, so a lesson is no way to spend the rest
        self.offers = random.Random(dice.random())  # dice of their own, so that the rest of the run stays the same

    def on(self, seen: Page) -> None:
        game, title = self.game, seen.title
        self.titles[f"{game.step}: {title}"] += 1
        team = list(game.units("blue"))
        if title.startswith("The shop"):
            self.want = (self.worn_out() or self.hungry()) if game.coins >= STEEL_PRICE and self.rounds < 4 else None
            if self.want:
                self.rounds += 1
                self.pick(seen, 0)
            else:
                super().on(seen)
        elif title.startswith("Buy") and self.want:
            self.pick(seen, seen.count - len(BASICS) + self.want[1])
        elif title.startswith("Who takes it") and self.want:
            self.move_to(self.want[0])
            self.want = None
            game.press("A", 8)
        elif title.startswith("Who takes it") and self.house == KEEPER and (row := self.eater()) is not None:
            self.move_to(row)
            game.press("A", 8)
        elif title.startswith("What makes room"):
            self.pick(seen, self.least_left(seen))
        elif game.step == "PATRON" and "Take the deal" in seen.rows:
            self.pick(seen, seen.rows.index("Take the deal") + int(self.offers.randrange(10) >= DEALS))
        elif game.step == "HOUSE":
            self.pick(seen, HOUSES.index(self.house) - 1)
        elif title.startswith("Take"):
            taken = game.read(game.place("gOffers") + 7, 1)[0]
            free = [i for i in range(5) if i != seen.at]
            self.pick(seen, seen.at if taken == 0 else self.dice.choice(free) if taken == 1 else seen.count - 1)
        elif title.startswith("Time for one") and len(team) >= self.most and self.forbids_patching():
            nobody_left = seen.at == 1 and "Everyone had" in seen.about[0]
            self.rest_with(seen, 0 if nobody_left or seen.at == 0 and self.trained else 1)
            self.trained = nobody_left
        elif title.startswith("Time for one") and len(team) >= self.most and len(team) < 4:
            low = sum(u.health * 2 < u.max_health for u in team) or team[0].health * 4 < team[0].max_health * 3
            self.rest_with(seen, 2 if low else 1)
        elif "joins" in title and len(team) >= self.most:
            self.pick(seen, seen.count - 1)
        else:
            super().on(seen)

    def forbids_patching(self) -> bool:
        return bool(self.game.call("Deal_ForbidsPatching") & 0xFF)

    def worn_out(self) -> tuple[int, int] | None:
        """Whoever has the fewest blows left, if that isn't enough for the next bouts"""
        game, least, found = self.game, ENOUGH_BLOWS, None
        for place, unit in enumerate(game.units("blue")):
            if kind_of(unit.job):  # claws last
                continue
            weapons = [(item, uses) for item, uses in unit.items if game.usable(unit, item)]
            blows = sum(uses for _, uses in weapons)
            fits = [row for row, item in enumerate(BASICS) if row and game.usable(unit, constant(f"ITEM_{item}"))]
            if blows < least and fits:
                kinds = [self.type_of(item) for item, _ in weapons]
                same = [row for row in fits if self.type_of(constant(f"ITEM_{BASICS[row]}")) in kinds]
                least, found = blows, (place, (same or fits)[0])
        return found

    def belly(self, unit: Unit) -> list[str]:
        """What a beast has eaten, the last first"""
        first, second = self.game.read(self.game.place("gRun") + MATES + (unit.slot - 1) * MATE + 4, 2)
        return [FORMS[n] for n in (first & 15, first >> 4, second & 15) if n]

    def eater(self) -> int | None:
        """The row of whoever gets the most out of what is handed over. None if nobody can eat it"""
        game = self.game
        item = int.from_bytes(game.read(game.place("sHanding"), 2), "little") & 0xFF
        food, tier = FORMS[game.call("Food_Of", item)], game.call("Food_Tier", item | 20 << 8)
        noble, *beasts = game.units("blue")
        if not food or not beasts:
            return None
        weapons = [(i, uses) for i, uses in noble.items if game.usable(noble, i)]
        best = max((game.call("Gear_TierOf", i) for i, _ in weapons), default=0)
        if game.usable(noble, item) and len(noble.items) < 2:
            if sum(uses for _, uses in weapons) < ENOUGH_BLOWS or (best < tier and best < 2):
                return 0

        def gain(unit: Unit) -> tuple[int, int]:
            grows = max(0, tier - unit.items[0][1]) * 4  # its claws
            new = 3 if food not in self.belly(unit) and game.level(unit.slot) < 6 else 0
            return grows + new, unit.max_health - unit.health

        return 1 + max(range(len(beasts)), key=lambda i: gain(beasts[i]))

    def hungry(self) -> tuple[int, int] | None:
        """A beast that takes a form soon and has too little to choose from, and the row of something new for it"""
        if self.house != KEEPER:
            return None
        for place, unit in enumerate(self.game.units("blue")):
            belly = self.belly(unit) if place else []
            level = self.game.level(unit.slot)
            if place and level < 6 and len(belly) < (1 if level < 3 else 2):
                new = [f for f in FOODS if FORMS[self.game.call("Food_Of", constant(f"ITEM_{f}"))] not in belly]
                return place, BASICS.index(new[0])
        return None

    def type_of(self, item: int) -> int:
        return self.game.read(symbol("gItemData") + item * 36 + 7, 1)[0]

    def least_left(self, seen: Page) -> int:
        """The row of what is nearly used up"""
        left = []
        for row in range(seen.count):
            self.move_to(row)
            now = page(self.game)
            found = re.search(r"Uses (\d+)", " ".join(now.about)) if now else None
            left.append(int(found[1]) if found else 99)
        return left.index(min(left))

    def on_the_road(self) -> None:
        """The least danger, and whatever is won there"""
        game = self.game
        shown = game.read(game.place("gRoadMap"), 4 + 7 * STOP)
        dangers = shown[6::STOP]
        if 3 not in dangers:  # not drawn yet
            game.wait(6)
            return
        open_now = [i for i in range(7) if game.call("Road_IsOpen", i) & 0xFF]
        wants_blood = os.environ.get("ROAR_ROAD") == "blood" or (
            os.environ.get("ROAR_ROAD") == "later" and game.won >= 3
        )
        if wants_blood and any(dangers[i] == 3 for i in open_now):
            wanted = 3
        else:
            wanted = min(dangers[i] for i in open_now)
        if shown[0] not in open_now or dangers[shown[0]] != wanted:
            game.press("D", 8)
            return
        self.rounds = 0
        self.arena, _, self.danger, _, _, _, self.kind, _ = shown[4 + shown[0] * STOP :][:STOP]
        game.press("A", 8)

    def rest_with(self, seen: Page, row: int) -> None:
        if row == 1 and (seen.at == 2 or (seen.at == 1 and "Everyone had" in seen.about[0])):
            row = 2
        if row == seen.at:
            self.game.press("A", 8)
        else:
            self.move_to(row)


def boss_of(game: WholePilot) -> str:
    """Whose big fight it is, or nothing"""
    there = {unit.person for unit in game.units("red")}
    return next((name for name in BOSSES if constant(f"PID_{name}") in there), "")


def quarters_of(game: WholePilot) -> str:
    return QUARTERS[game.read(game.place("gQuarters"), 1)[0]]


def one_run(job: tuple[str, int]) -> list[dict[str, object]]:
    house, seed = job
    game = WholePilot()
    game.house = house
    game.record = {
        "new": Record(),
        "open": replace(EVERYTHING, runs=9),
        "hall": replace(EVERYTHING, runs=9, hall=a_hall(random.Random(seed))),
    }[SAVE]
    found: list[dict[str, object]] = []
    days = WholeDays(game, random.Random(seed), house)
    try:
        game.wait(TITLE)
        game.start_run(seed + 5000)
        for bout in range(1, BOUTS + 1):
            days.pass_by()
            patron, state = game.read(game.place("gDeal"), 2)
            deal = PATRONS[patron] if STATES[state] == "TAKEN" else ""
            game.wait_for_turn()
            game.animations_off()
            team = [describe(game, u) for u in game.units("blue")]
            where: dict[str, object] = {"bout": bout, "danger": days.danger, "arena": days.arena, "kind": days.kind}
            where |= {"boss": boss_of(game), "deal": deal, "quarters": quarters_of(game)}
            heroes = [u for u in game.units("red") if game.call("Team_HeroOf", game.unit_address_of(u.slot))]
            where["led by"] = "someone from the hall" if heroes else ""
            result = game.bout()
            found.append({"house": house, "seed": seed, **where, **result, "team": team})
            if not result["won"]:
                game.screenshot(f"whole_{house}_{seed}")
                break
            for _ in range(80):
                if bout == BOUTS or game.day_is_on():
                    break
                game.press("A", 10)
            found[-1]["kept"] = STATES[game.read(game.place("gDeal") + 1, 1)[0]] == "KEPT"
    except (Oddity, AssertionError, StopIteration) as wrong:
        game.screenshot(f"whole_{house}_{seed}")
        found.append({"house": house, "seed": seed, "wrong": f"{type(wrong).__name__} {wrong}"[:300]})
    finally:
        game.close()
    if os.environ.get("ROAR_TITLES"):
        print(house, seed, dict(days.titles), flush=True)
    return found


def report(rows: list[dict[str, object]]) -> None:
    arenas = {n: name[6:] for name, n in constants().items() if name.startswith("ARENA_") and name != "ARENA_ROWS"}
    for house in ORDER:
        of = [r for r in rows if r["house"] == house]
        broke = [r for r in of if "wrong" in r]
        fights = [r for r in of if "won" in r]
        runs = len({r["seed"] for r in of}) - len(broke)
        if not fights:
            continue
        free = sum(bool(r["won"]) for r in fights if r["bout"] == BOUTS)
        print(f"\n== {house}: {free} of {runs} runs won, {len(broke)} broke off")
        for bout in range(1, BOUTS + 1):
            add_up(f"  bout {bout}", [r for r in fights if r["bout"] == bout])
    road = [r for r in rows if "won" in r and int(str(r["bout"])) % 3]
    print("\n== Bouts on the road")
    for circuit in (1, 2, 3):
        for danger in (1, 2, 3):
            of = [r for r in road if (int(str(r["bout"])) + 2) // 3 == circuit and r["danger"] == danger]
            add_up(f"  circuit {circuit}, danger {danger}", of)
    for arena in sorted({int(str(r["arena"])) for r in road}):
        add_up(f"  {arenas.get(arena, arena)}", [r for r in road if r["arena"] == arena])
    for kind, name in enumerate(("melee", "captain's bout")):
        add_up(f"  {name}", [r for r in road if r["kind"] == kind])
    for what in ("deal", "boss", "quarters", "led by"):
        print(f"\n== By {what}")
        for name in sorted({str(r.get(what, "")) for r in rows if "won" in r}):
            of = [r for r in rows if "won" in r and r.get(what, "") == name]
            kept = f", {sum(bool(r.get('kept')) for r in of)} kept" if name and what == "deal" else ""
            add_up(f"  {name or 'none'}{kept}", of)


def main() -> None:
    if sys.argv[1] == "add":
        file = Path(sys.argv[2]) if len(sys.argv) > 2 else FOUND
        report([json.loads(line) for line in file.read_text().splitlines()])
        return
    count, first = (int(n) for n in (*sys.argv[2:4], *("12", "0")[len(sys.argv[2:4]) :]))
    houses = sys.argv[4:] or ORDER
    assert item_names()
    jobs = [(house, seed) for seed in range(first, first + count) for house in houses]
    rows = []
    with ProcessPoolExecutor(int(os.environ.get("ROAR_CORES", "4"))) as pool, FOUND.open("a") as notes:
        for run in pool.map(one_run, jobs):
            rows += run
            notes.writelines(json.dumps(row) + "\n" for row in run)
            notes.flush()
            last = run[-1]
            ending = last.get("wrong") or f"{'free' if last['won'] else 'lost'} in bout {last['bout']}"
            print(last["house"], last["seed"], ending, flush=True)
    report(rows)


if __name__ == "__main__":
    if os.environ.get("ROAR_MEASURES") or sys.argv[1] == "add":
        main()
    else:
        rom = Path(sys.argv[1]).resolve()
        if not os.environ.get("ROAR_BUILT"):
            build(rom)
        inside = PLACE / "tree/game/tests"
        for ours in (HERE / "tests").glob("*.py"):
            shutil.copy(ours, inside)
        env = {**os.environ, "ROAR_MEASURES": "1", "ROAR_FOUND": str(FOUND), "FE8_ROM": str(rom)}
        sys.exit(subprocess.run([sys.executable, inside / "whole_runs.py", *sys.argv[1:]], env=env).returncode)
