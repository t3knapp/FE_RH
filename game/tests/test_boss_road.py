"""Which boss waits at the end of a circuit, in the real game: B73."""

import struct
import unittest

from fighting import Fight, Side
from resting import Rest
from test_classes import CLASSES, WEAPONS, Powers
from test_run import BIG, RunTest

from game import HOUSES, TITLE, constant, names, symbol


def odds(ours: Side, hit: int, damage: int, health: tuple[int, int]) -> float:
    """How often we are the one left, if both take turns to attack and the other always answers."""
    standing = {health: 1.0}
    won = lost = 0.0
    while sum(standing.values()) > 0.001:
        for we_strike in (True, False, False, True):
            after: dict[tuple[int, int], float] = {}
            chance, hurt, crit = (ours.hit / 100, ours.damage, ours.crit / 100) if we_strike else (hit / 100, damage, 0)
            for (us, them), often in standing.items():
                ends = ((1 - chance, 0), (chance * (1 - crit), hurt), (chance * crit, 3 * hurt))
                for share, points in ends:
                    left = (us, them - points) if we_strike else (us - points, them)
                    if left[1] <= 0:
                        won += often * share
                    elif left[0] <= 0:
                        lost += often * share
                    else:
                        after[left] = after.get(left, 0) + often * share
            standing = after
    return won / (won + lost)


BOSSES = ("NONE", "COLLECTOR", "BEAST_PIT", "TWINS", "FAVORITE", "OLD_CHAMPION")  # BOSS_ in src/run.h
STAGES = {
    "COLLECTOR": "TROPHY_HALL",
    "BEAST_PIT": "BUTCHERS_YARD",
    "TWINS": "HALL_OF_MIRRORS",
    "FAVORITE": "BIG_STAGE",
    "OLD_CHAMPION": "MEMORY_LANE",
}
MAY_BE = ({"COLLECTOR"}, {"FAVORITE", "BEAST_PIT"}, {"TWINS"})  # from easy to hard: TRAINING_AND_BOSSES.md
SCRATCH = 0x0203FE00
CHAMPION_STATS = (44, 14, 18, 20, 9, 6)
CHAMPION_ITEMS = [0x03, 0x01]
Run = tuple[str, str, str]


def champion() -> bytes:
    """struct Champion: person, class, first class, second, legend, level, six stats, four items."""
    who = (constant("PID_KESH"), constant("JOB_SWORDMASTER"), constant("JOB_BLADE"), 0, 0, 10)
    return struct.pack("<16B", *who, *CHAMPION_STATS, *CHAMPION_ITEMS, 0, 0)


class Dealt(RunTest):
    def deal(self, seed: int, runs: int = 9, house: str = "", known: bool = False) -> Run:
        """The three bosses of a run, as the road has them."""
        game = self.game
        run = game.place("gRun")
        game.write(run, struct.pack("<I", seed))
        game.write(run + 7, bytes([HOUSES.index(house)]))
        game.write(game.place("gRecord"), struct.pack("<I", runs))
        game.write(game.place("gChampion"), champion() if known else bytes(16))
        found = []
        for circuit in (1, 2, 3):
            game.call("Road_StopAt", SCRATCH, circuit, BIG)
            arena, *_, boss, _ = game.read(SCRATCH, 6)
            self.assertEqual(arena, constant("ARENA_" + STAGES[BOSSES[boss]]))
            found.append(BOSSES[boss])
        game.write(SCRATCH, bytes(16))
        return found[0], found[1], found[2]

    def setUp(self) -> None:
        self.begin(step="ROAD")
        self.wait_for("ROAD")

    def test_b73_each_big_fight_has_one_of_its_own_and_never_the_same_twice(self) -> None:
        seen: tuple[set[str], ...] = (set(), set(), set())
        for seed in range(1, 41):
            run = self.deal(seed)
            self.assertEqual(len(set(run)), 3, run)
            self.assertEqual(run, self.deal(seed), "the same run has the same bosses")
            for found, boss in zip(seen, run, strict=True):
                found.add(boss)
        self.assertEqual(seen, MAY_BE)

    def test_b73_the_very_first_run_is_fixed(self) -> None:
        for seed in (1, 2, 3, 4):
            for house in ("", "WARLORD"):
                self.assertEqual(self.deal(seed, runs=1, house=house), ("COLLECTOR", "FAVORITE", "TWINS"))

    def test_b73_a_warlord_never_meets_the_twins_in_the_second(self) -> None:
        for seed in range(1, 31):
            run = self.deal(seed, house="WARLORD")
            self.assertNotEqual(run[1], "TWINS")
            self.assertEqual(len(set(run)), 3, run)

    def test_b78_the_old_champion_comes_last_and_rarely_and_only_if_there_is_one(self) -> None:
        last = [self.deal(seed, known=True)[2] for seed in range(1, 81)]
        self.assertTrue(8 <= last.count("OLD_CHAMPION") <= 32, last.count("OLD_CHAMPION"))
        for seed in range(1, 81):
            self.assertNotIn("OLD_CHAMPION", self.deal(seed)[2:])


class OnTheMap(RunTest):
    def shown(self, game: Fight, name: str) -> list[str]:
        game.wait(120)
        for _ in range(2):
            game.press("R", 12)
        self.assertEqual(self.road().at, BIG)
        game.screenshot(f"road_{name}")
        said = struct.unpack("<2H", game.read(game.place("gRoadMap") + 192, 4))
        return [next(name for name, n in names()["messages"].items() if n == words) for words in said]

    def test_b73_the_map_says_who_and_their_rule_from_the_first_day(self) -> None:
        for won in (0, 3, 6):
            game = self.begin(step="ROAD", won=won)
            boss = ("COLLECTOR", "FAVORITE", "TWINS")[won // 3]  # a first run, as a Warlord
            game.write(game.place("gRun") + 7, bytes([HOUSES.index("WARLORD")]))
            with self.subTest(boss=boss):
                self.assertEqual(self.shown(game, boss.lower())[0], f"BOSS_{boss}")

    def test_b73_the_first_run_as_it_is_drawn(self) -> None:
        for won, boss in ((3, "FAVORITE"), (6, "TWINS")):
            game = self.begin(step="ROAD", won=won)
            self.assertEqual(self.shown(game, boss.lower()), [f"BOSS_{boss}", f"BOSS_{boss}_RULE"])


class TheirTeams(RunTest):
    def meet(self, won: int, runs: int, wanted: str) -> Fight:
        """Start runs until this boss stands there."""
        game = self.begin()
        for seed in range(1, 40):
            game.power_cycle()
            game.start_run(seed, step="READY", won=won, stop=BIG)
            game.write(game.place("gRecord"), struct.pack("<I", runs))
            game.wait_for_turn()
            if game.read(symbol("gPlaySt") + 0x0E, 1)[0] == constant(f"ARENA_{wanted}"):
                return game
        raise AssertionError(f"never came to {wanted}")

    def test_b76_two_twins_and_nobody_else(self) -> None:
        for won in (8,):
            game = self.meet(won, 9, "HALL_OF_MIRRORS")
            people = [u.person for u in game.units("red")]
            self.assertEqual(people, [constant("PID_CASTOR"), constant("PID_POL")])
            game.screenshot(f"twins_after_{won}")

    def test_b77_the_favorite_and_three_ordinary_fighters(self) -> None:
        for won in (5,):
            game = self.meet(won, 9, "BIG_STAGE")
            people = [u.person for u in game.units("red")]
            self.assertEqual(people[0], constant("PID_FAVORITE"))
            self.assertEqual(len(people), 4)
            self.assertNotIn(constant("PID_CAPTAIN"), people)

    def test_b75_six_beasts_but_two_at_first(self) -> None:
        game = self.meet(5, 9, "BUTCHERS_YARD")
        self.assertEqual(len(list(game.units("red"))), 2)
        for unit in game.units("red"):
            game.write(game.place("gFighters") + (unit.slot - 0x81 + 10) * 16 + 4, b"\x63")
        for _ in range(4):
            for unit in game.units("red"):
                game.write(game.place("gFighters") + (unit.slot - 0x81 + 10) * 16 + 4, b"\x63")
            game.end_turn()
        people = [u.person for u in game.units("red")]
        self.assertEqual(len(people), 6)
        self.assertEqual(people[4:], [constant("PID_PIT_WINGED"), constant("PID_PIT_HORNED")])


if __name__ == "__main__":
    unittest.main()


class Alone(Powers):
    """Since 1.1 the first big bout is for a team that is mostly without classes, so the rule is about its boss alone
    (docs/arena/TRAINING_AND_BOSSES.md). Both hold steel of the same kind."""

    def test_b58_a_starter_alone_loses_to_the_first_boss(self) -> None:
        with Rest() as run:
            run.wait(TITLE)
            run.start_run(1, step="READY", won=2, stop=6)
            run.wait_for_turn()
            boss = run.unit("collector")
        power, skill, speed, defense, _ = boss.stats
        health, attack = boss.max_health, power + 10  # with a steel lance
        found = {}
        for name in (made for made in CLASSES if CLASSES[made]["kind"] == "starter"):
            base = CLASSES[name]["base"]
            kind = CLASSES[name]["weapons"][0]
            game = self.begin(wick=(2, 4), rival=(12, 2))
            self.make("wick", name, weapon=WEAPONS[kind])
            game.set("wick", max_health=base["hp"], health=base["hp"], power=base["pow"], speed=base["spd"])
            game.set("wick", defense=base["def"], skill=base["skl"])
            game.carry("rival", constant("ITEM_" + WEAPONS[kind]))  # so that neither has the better of it
            game.set("rival", max_health=health, health=health, speed=speed, defense=defense, skill=skill)
            game.stand("rival", (4 if kind == "Bow" else 3, 4))
            ours, _ = self.look("wick", (2, 4), "rival")
            hit = 70 + 2 * skill - 2 * base["spd"]  # with a steel lance
            found[name] = round(odds(ours, hit, attack - base["def"], (base["hp"], health)), 2)
            game.close()
        self.assertEqual(len(found), 10)
        self.assertLess(max(found.values()), 0.5, found)
