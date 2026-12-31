"""What only shows once the pieces of wave 4 are in one game: moving floors under each of the houses."""

import random
import unittest

import test_whole_run
from fighting import Fight
from keeping import BeastFight
from resting import Page, all_rows, go_to, page, too_long, wait_page
from test_crowdpleaser import Bar
from test_floor import Floor
from test_moving import Moving, ring
from test_run import RunTest
from test_teams import SPAWN, RoadTest
from whole_runs import WholeDays, WholePilot

from game import CHARACTER, HOUSES, TITLE, UNIT, constant, names, symbol

HOUSE = 7  # in struct Run
OUT = 0x9  # hidden, not on the sand
STATUS, BERSERK = 0x30, 0xF4  # for fifteen turns, as the Menagerie's beasts are


class FloorsAndHouses(Moving, BeastFight):  # type: ignore[misc]
    """The house is set by hand, for these fights are from tables/moving.toml."""

    def keep(self, house: str) -> None:
        self.game.write(self.game.place("gRun") + HOUSE, bytes([HOUSES.index(house)]))
        if house == "CROWDPLEASER":
            self.game.call("Bar_BoutBegins")

    def on_the_edge(self, *who: str) -> None:
        """Turn 2 of the Sinking Floor. The first of them stands on the ring that falls."""
        Moving.begin(self, "sinking_floor", *who, "captain")
        self.to_turn(2)
        self.game.stand("captain", (10, 5))
        for one, at in zip(who, ((1, 1), (6, 4), (5, 4)), strict=False):
            self.game.stand(one, at)

    def test_b16_a_dead_one_does_not_get_up_where_the_floor_is_gone(self) -> None:
        self.on_the_edge("orsa", "lord")
        self.keep("BEASTMASTER")
        self.beast("orsa", "Dead one")
        self.roar = 9
        self.game.end_turn()
        self.assertTrue(self.game.unit("orsa").state & OUT, "it stands on nothing")
        self.assertEqual(self.game.unit("orsa").health, 0)

    def test_b16_a_beast_without_its_handler_minds_the_floor_too(self) -> None:
        Moving.begin(self, "sinking_floor", "lord", "rival", "captain")
        self.to_turn(2)
        self.game.stand("lord", (6, 4))
        self.game.stand("captain", (10, 5))
        self.game.stand("rival", (1, 1))
        self.game.write(self.game.unit_address("rival") + STATUS, bytes([BERSERK]))
        self.free("rival")
        self.game.end_turn()
        rival = self.here("rival")
        self.assertIsNotNone(rival, "gone with the edge")
        self.assertNotIn(rival.at if rival else None, ring(0))

    def test_b63_an_eye_floats_over_what_is_gone_and_never_stops_there(self) -> None:
        Moving.begin(self, "sinking_floor", "lord", "wick", "captain")
        self.keep("BEASTMASTER")
        self.beast("wick", "Eye")
        self.game.stand("lord", (6, 4))
        self.game.stand("wick", (4, 4))
        self.game.stand("captain", (10, 5))
        self.to_turn(6)
        reach = self.reach("wick")
        self.assertIn((5, 4), reach)
        self.assertFalse(reach & (ring(0) | ring(1) | ring(2)))

    def test_b100_the_edge_costs_a_hit_and_they_are_out_of_the_bout(self) -> None:
        for who in ("orsa", "lord"):
            with self.subTest(who):
                self.on_the_edge(who, "lord" if who == "orsa" else "orsa", "kesh")
                self.keep("CROWDPLEASER")
                self.roar = 9
                self.game.end_turn()
                self.game.screenshot(f"join4_edge_{who}")
                self.assertEqual(self.roar, 9 - 2 - 2, "the floor, and a turn without an attack")
                for _ in range(2):
                    self.assertTrue(self.game.unit(who).state & OUT)
                    self.assertFalse(self.game.unit(who).state & 4, "nobody dies in this house")
                    self.assertEqual(self.game.unit("kesh").health, self.roar)
                    self.assertEqual(self.game.unit(who).health, 0)
                    self.assertEqual(self.game.read(self.unit_map(1, 1), 1)[0], 0)
                    self.game.end_turn()
                self.game.call("Bar_BoutEnds")
                self.assertGreater(self.game.unit(who).health, 9, "what they really have")
                self.game.close()

    def test_b100_it_says_who_is_out(self) -> None:
        self.on_the_edge("orsa", "lord", "kesh")
        self.keep("CROWDPLEASER")
        self.game.point(7, 5)
        self.game.press("A", 40)
        self.game.choose("End")
        for _ in range(100):
            if self.game.find_proc("ProcScr_Popup"):
                self.game.wait(30)
                self.game.screenshot("join4_says_who_is_out")
                self.assertEqual(self.game.turn, 2, "at once, not when somebody acts next")
                return
            self.game.wait(5)
        self.fail("nothing is said")

    def test_b100_the_edge_can_empty_the_bar(self) -> None:
        self.on_the_edge("orsa", "lord", "kesh")
        self.keep("CROWDPLEASER")
        self.roar = 2
        self.game.point(7, 5)
        self.game.press("A", 40)
        self.game.choose("End")
        for _ in range(150):
            if self.game.message == "BOUT_LOST":
                return
            self.game.wait(10)
        self.fail("the run goes on")

    def test_b100_the_lion_goes_by_what_they_really_have(self) -> None:
        Moving.begin(self, "lions_chain", "lord", "orsa", "rival", "captain")
        spots = sorted(self.marked())
        self.game.stand("orsa", spots[0])
        self.game.stand("rival", spots[-1])
        self.game.set("orsa", max_health=60, health=60)
        self.game.set("rival", max_health=60, health=20)
        self.keep("CROWDPLEASER")
        self.game.end_turn()
        self.assertLess(self.health("rival")[0], 20, "20 is less than 60, whatever the bar says")

    def unit_map(self, x: int, y: int) -> int:
        return self.game.u32(self.game.u32(symbol("gBmMapUnit")) + 4 * y) + x

    def reach(self, who: str) -> set[tuple[int, int]]:
        game = self.game
        game.point(*game.unit(who).at)
        game.press("A", 40)
        rows = game.u32(symbol("gBmMapMovement"))
        found = {(x, y) for y in range(10) for x, c in enumerate(game.read(game.u32(rows + 4 * y), 15)) if c < 120}
        game.press("B", 40)
        return found


class WayOut(RunTest):
    """B33: winning the last bout frees the noble and everyone who lives, and the page says what became of each."""

    def finish(self, won: int, house: str = "", dead: tuple[str, ...] = ()) -> Page:
        """Wins the bout, or loses it if the noble is among the dead, up to the last page"""
        self.game = Fight()
        self.addCleanup(self.game.close)
        self.game.wait(TITLE)
        self.game.start_run(1, "ROAD", won, house=house)
        self.to_fight()
        game = self.game
        for who in dead:
            game.write(game.unit_address(who) + 12, b"\5\0\0\0")
        if "lord" not in dead:
            for unit in list(game.units("red")):
                game.write(symbol("gUnitArrayRed") + (unit.slot - 0x81) * UNIT + 12, b"\5\0\0\0")
        who = "lord" if "lord" not in dead else "kesh"
        game.act(who, game.unit(who).at)
        for _ in range(60):
            seen = page(game)
            if seen:
                return seen
            game.press("A", 10)
        raise AssertionError("the run ended without a word")

    def fates(self, seen: Page) -> dict[str, str]:
        found = {}
        for _ in range(seen.count):
            now = page(self.game)
            assert now
            found[now.row.split()[0]] = now.about[2]
            self.assertEqual(too_long(self.game), [])
            self.game.press("D", 6)
        return found

    def test_b33_everyone_who_lives_goes_free_and_each_has_an_end(self) -> None:
        for house in HOUSES[1:]:
            with self.subTest(house):
                seen = self.finish(8, house)
                self.assertIn("free", seen.title)
                found = self.fates(seen)
                self.assertGreaterEqual(len(found), 3)
                self.assertEqual(len(set(found.values())), len(found), found)
                self.assertTrue(all(found.values()), found)
                self.game.wait(60)
                self.game.screenshot(f"join4_free_{house}")
                self.game.close()

    def test_b33_whoever_falls_in_the_last_bout_does_not_go(self) -> None:
        found = self.fates(self.finish(8, dead=("kesh",)))
        self.assertIn("Fell", found["Kesh"])
        self.assertNotIn("Fell", found["Orsa"])

    def test_b33_nobody_goes_free_from_a_lost_run(self) -> None:
        seen = self.finish(4, dead=("lord", "orsa"))
        self.assertIn("ends", seen.title)
        found = self.fates(seen)
        self.assertEqual(found["Orsa"], found[seen.rows[0].split()[0]], "both are dead")
        self.assertIn("Sold", found["Kesh"])

    def test_b33_every_fighter_has_words_that_fit(self) -> None:
        """All who can be on a team, one after another in Kesh's place"""
        self.finish(8)
        people = {n: k for k, n in names()["constants"].items() if k.startswith("PID_")}
        said = {}
        self.game.press("D", 6)
        roster = [
            n for n, name in people.items() if f"MSG_FATE_{name[4:]}" in names()["constants"] and name != "PID_CAPTAIN"
        ]
        self.assertEqual(len(roster), 24 + 14)
        at = self.game.unit_address_of(2)
        for person in roster:
            self.game.write(at, (symbol("gCharacterData") + (person - 1) * CHARACTER).to_bytes(4, "little"))
            self.game.press("D", 6)
            self.game.press("U", 6)
            now = page(self.game)
            assert now
            self.assertEqual(too_long(self.game), [])
            said[person] = now.about[2]
        self.assertEqual(len(set(said.values())), len(roster))


class NineBouts(unittest.TestCase):
    """B33, B2: a whole run with each house, from its first screen to the last page. The rivals of every bout are simply
    gone, so this is about what lies between. random_circuits.py and whole_runs.py really fight."""

    def run_of(self, house: str) -> None:
        game = WholePilot()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.start_run(3)
        days = WholeDays(game, random.Random(3), house)
        arenas = []
        for bout in range(1, 10):
            days.pass_by()
            game.wait_for_turn()
            game.animations_off()
            run = game.run()
            self.assertEqual((run[5], HOUSES[run[HOUSE]]), (bout - 1, house))
            self.assertLessEqual(3, len(list(game.units("blue"))))
            arenas.append(game.read(symbol("gPlaySt") + 0x0E, 1)[0])
            if bout % 4 == 1:  # nothing is lost on the way, whichever circuit it is
                before = game.belongings(), game.roar, [u.at for u in game.units()]
                game.power_cycle()
                game.leave_title()
                game.wait_for_turn()
                self.assertEqual((game.belongings(), game.roar, [u.at for u in game.units()]), before)
                game.animations_off()
            game.screenshot(f"join4_{house}_{bout}")
            self.win(game)
        seen = page(game)
        assert seen
        self.assertIn("free", seen.title)
        self.assertEqual(seen.count, len(list(game.units("blue"))))
        self.assertEqual(len({arenas[2], arenas[5], arenas[8]}), 3, "another boss each time")
        self.assertEqual(too_long(game), [])
        for _ in range(60):
            game.press("A", 10)
            if game.step == "HOUSE":  # through the title and its menu
                wait_page(game)
                break
        self.assertEqual((game.step, game.won, game.coins, game.things()), ("HOUSE", 0, 0, {}), "and the next begins")

    def win(self, game: WholePilot) -> None:
        for unit in list(game.units("red")):
            game.write(symbol("gUnitArrayRed") + (unit.slot - 0x81) * UNIT + 12, b"\5\0\0\0")
        game.act("lord", game.unit("lord").at)
        for _ in range(100):
            if game.day_is_on() or page(game):
                return
            game.press("A", 10)
        self.fail("the bout never ended")

    def test_b33_as_a_warlord(self) -> None:
        self.run_of("WARLORD")

    def test_b33_as_a_standard_bearer(self) -> None:
        self.run_of("STANDARD_BEARER")

    def test_b33_as_a_beastmaster(self) -> None:
        self.run_of("BEASTMASTER")

    def test_b33_as_a_crowdpleaser(self) -> None:
        self.run_of("CROWDPLEASER")


class CaptainsAndTheBar(RoadTest):
    """The Crowdpleaser against teams with a trait or a captain with an epithet (B55, B100)"""

    house = "CROWDPLEASER"

    def test_b100_showmen_cost_one_roar_but_never_the_last(self) -> None:
        seed, bout, place = next(
            (seed, bout, place)
            for seed in range(1, 200)
            for bout in (4, 5)
            for place in range(3 * (bout - 4), 3 * (bout - 3))
            if self.ask(seed, bout, place).trait == "SHOWMEN"
        )
        for left, begins in ((9, 8), (1, 1)):
            with self.subTest(left=left):
                game = Fight()
                self.addCleanup(game.close)
                game.wait(TITLE)
                game.start_run(seed, "READY", bout - 1, place, house=self.house)
                game.wait_for_turn()
                game.call("Bar_BoutEnds")
                game.write(game.place("gBar") + 1, bytes([left]))
                game.call("Bar_BoutBegins")
                self.assertEqual(game.read(game.place("gCrowd"), 1)[0], begins)


class LaterPillars(Floor):
    def test_b16_a_pillar_does_more_in_later_circuits(self) -> None:
        for won, harm in ((2, 100), (5, 150), (8, 200)):
            with self.subTest(won=won):
                Floor.setUp(self)
                self.only("lord", "kesh", "captain")
                self.game.stand("captain", (10, 3))
                at = self.game.unit_address_of(self.game.unit("captain").slot)
                self.game.write(at + 0x12, bytes([60, 60]))
                self.hold("captain")
                self.push("kesh", (5, 3))
                self.game.write(self.game.place("gBout"), bytes([names()["constants"]["FIGHT_OF_RUN"]]))
                self.game.write(self.game.place("gRun") + 5, bytes([won]))
                self.game.end_turn()
                self.assertEqual(self.game.unit("captain").health, 60 - constant("PILLAR_DAMAGE") * harm // 100)


class Resistance(RoadTest):
    """Magic went through everyone's defense for twice what a blade did. The rivals' numbers, over many roads."""

    def test_b55_plain_rivals_resist_two_thirds_of_what_they_turn_aside_and_guards_little(self) -> None:
        met = set()
        for seed in range(1, 7):
            for bout in (2, 5, 8):
                for place in range(6):
                    team = self.ask(seed, bout, place)
                    for i, rival in enumerate(team.rivals):
                        defense, resistance = team.raw[i * SPAWN + 10 :][:2]
                        with self.subTest(rival=rival, bout=bout):
                            if rival.who == "rival":
                                self.assertAlmostEqual(resistance, (defense - 1) * 2 / 3, delta=1)
                            elif rival.who == "rival_guard":
                                self.assertLessEqual(resistance, defense / 2)
                        met.add(rival.who)
        self.assertLessEqual({"rival", "rival_guard"}, met)


class CrowdGuide(Bar):
    """What the guide of the map's menu says in the house that lives off the roar"""

    def test_b100_the_guide_tells_this_houses_rules(self) -> None:
        self.bout()
        self.game.map_menu()
        self.game.choose("Guide")
        self.game.choose("Rules")
        told = ""
        for _ in range(wait_page(self.game, "Rules").count):
            name = wait_page(self.game, "Rules").row
            self.assertEqual(too_long(self.game), [], name)
            self.game.press("A", 30)
            for _ in range(wait_page(self.game, name).count):
                self.assertEqual(too_long(self.game), [], name)
                seen = wait_page(self.game, name)
                told += f"{name}: {seen.row}: {' '.join(seen.about)}\n"
                self.game.press("D", 6)
            self.game.press("B", 30)
            self.game.press("D", 6)
        for line in (
            "It is one for all: Whoever is hit",
            "What it loses: 2 a hit, 3 a critical",
            "Encore, 2:",
            "Sure critical, 2:",
            "less than a third of",
            "Spare them: Costs 2 roar",
        ):
            self.assertIn(line, told)
        self.assertNotIn("With 5 roar", told)


if __name__ == "__main__":
    unittest.main()


class Freed(test_whole_run.WayOut):
    def test_b33_those_who_died_on_the_way_are_named_too(self) -> None:
        game = self.begin(1, "ROAD", 7)
        self.to_fight()
        self.win("kesh")
        self.wait_for("ROAD")
        self.to_fight()
        for unit in list(game.units("red")):
            game.write(symbol("gUnitArrayRed") + (unit.slot - 0x81) * 72 + 12, b"\5\0\0\0")
        game.act("lord", game.unit("lord").at)
        seen = None
        for _ in range(60):
            seen = page(game)
            if seen and "free" in seen.title:
                break
            game.press("A", 10)
        assert seen
        self.assertIn("free", seen.title)
        rows = all_rows(game)
        self.assertTrue([row for row in rows if row.startswith("Kesh")], rows)
        self.assertIn("under the sand", self.fates(wait_page(game))["Kesh"])
        go_to(game, "Kesh")
        game.screenshot("fixes4_dead_named")

    test_b33_everyone_who_lives_goes_free_and_each_has_an_end = None  # type: ignore
    test_b33_whoever_falls_in_the_last_bout_does_not_go = None  # type: ignore
    test_b33_nobody_goes_free_from_a_lost_run = None  # type: ignore
    test_b33_every_fighter_has_words_that_fit = None  # type: ignore
