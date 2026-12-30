"""Quarters, in the real game: B48, by the list in docs/arena/PROGRESSION.md."""

import unittest
from unittest import mock

from resting import coins, hold, item, page, pick, say_yes, set_coins, too_long, wait_page, wait_past
from saving import Record, bits
from test_patrons import Bargain

from game import HOUSES, STEPS, TITLE, UNIT, Game, constant, symbol

QUARTERS = ("NONE", "BUNK", "GRINDSTONE", "COT", "POSTS", "FRIEND")  # as in quarters.h
ROWS = ("Extra bunk", "Grindstone", "Infirmary cot", "Practice posts", "A friend at the gate")
BIG = 6


class QuartersTest(unittest.TestCase):
    def at(self, step: str, won: int = 1, stop: int = 0, quarters: str = "NONE", seed: int = 1) -> Bargain:
        """A run with these quarters, at the beginning of a screen. The step before it opens nothing."""
        game = self.game = Bargain()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.start_run(seed, step, won, stop)
        for _ in range(60):
            if game.day_is_on() and game.read(game.place("gRun") + 5, 1)[0] == won:
                break
            game.wait(1)
        game.write(game.place("gQuarters"), bytes([QUARTERS.index(quarters)]))
        return game

    def again(self, game: Bargain) -> None:
        """Saves what the test wrote, and opens the screen anew."""
        game.wait(30)
        game.call("Run_Save")
        game.power_cycle()
        game.leave_title()
        game.wait(40)

    def new_run(self, record: Record) -> Bargain:
        with mock.patch.object(Game, "record", record):
            game = self.game = Bargain()
            self.addCleanup(game.close)
            game.wait(TITLE)
            game.start_run(1, "CHANT", 0)
            wait_page(game, "Chant")
            game.press("A", 10)
            say_yes(game)
            wait_past(game, "CHANT")
        return game


class Choice(QuartersTest):
    def test_b48_after_the_first_freedom_one_of_five_is_chosen(self) -> None:
        for number, row in enumerate(ROWS, 1):
            with self.subTest(row):
                game = self.new_run(Record(done=bits(("FREEDOM",)), ended=1, won=1, told=(0xFFFFFFFF,) * 4))
                seen = wait_page(game, "quarters")
                self.assertEqual(tuple(seen.rows), ROWS)
                for _ in ROWS:
                    self.assertEqual(too_long(game), [])
                    game.press("D", 5)
                    wait_page(game)
                game.screenshot("quarters")
                pick(game, row)
                say_yes(game)
                wait_past(game, "QUARTERS")
                self.assertEqual(game.read(game.place("gQuarters"), 1)[0], number)

    def test_b48_b100_a_cot_is_no_use_to_the_crowdpleaser(self) -> None:
        game = self.at("CHANT", 0)
        game.write(game.place("gRun") + 7, bytes([HOUSES.index("CROWDPLEASER")]))
        wait_page(game, "Chant")
        game.press("A", 10)
        say_yes(game)
        seen = wait_page(game, "quarters")
        pick(game, "Infirmary cot")
        self.assertEqual(wait_page(game).title, seen.title, "refused")
        self.assertIn("No use", wait_page(game).about[0])
        self.assertEqual(too_long(game), [])

    def test_b48_before_that_nothing_is_asked(self) -> None:
        game = self.new_run(Record(ended=3))
        wait_past(game, "QUARTERS")
        self.assertIsNone(page(game))
        self.assertEqual(game.read(game.place("gQuarters"), 1)[0], 0)

    def test_b48_a_new_run_has_none_of_the_last_ones(self) -> None:
        game = self.at("ROAD", quarters="BUNK")
        self.again(game)
        game.power_cycle()
        game.start_run(2, "ROAD", 1)
        game.wait(30)
        self.assertEqual(game.read(game.place("gQuarters"), 4), bytes(4))

    def test_b48_b38_the_list_of_unlocks_has_them(self) -> None:
        game = self.at("SHOP")
        with mock.patch.object(Game, "record", None):
            wait_page(game)
            pick(game, "Your team")
            pick(game, "Unlocks")
            seen = wait_page(game)
            rows = []
            for _ in range(seen.count):
                rows.append(" ".join([wait_page(game).row, *wait_page(game).about]))
                game.press("D", 4)
        self.assertTrue(any("quarters" in row.lower() for row in rows), rows)


class Bunk(QuartersTest):
    def fill(self, game: Bargain) -> None:
        """Two more, so that there are five"""
        game.wait(20)
        for who, job, sword in (("VEY", "BLADE", "SWORD_STEEL"), ("BRAM", "CRUSHER", "AXE_STEEL")):
            game.call("Team_Add", constant(f"PID_{who}"), constant(f"JOB_{job}"))
            hold(game, who, (item(sword), 15))

    def test_b48_a_fifth_can_join_and_only_with_the_bunk(self) -> None:
        for quarters, most in (("NONE", 4), ("BUNK", 5)):
            with self.subTest(quarters):
                game = self.at("REST", quarters=quarters)
                self.again(game)
                pick(game, "Recruit")
                for number in range(3):
                    wait_page(game, "Who joins")
                    for _ in range(number and 1):
                        game.press("D", 5)
                    game.press("A", 8)
                    if "goes" in wait_page(game).title or "leaves" in wait_page(game).title:
                        break
                self.assertEqual(len(list(game.units("blue"))), most)

    def test_b48_four_fight_and_the_player_says_who(self) -> None:
        game = self.at("NAME", 1, 3, "BUNK")
        self.fill(game)
        game.write(game.place("gRun") + 4, bytes([STEPS.index("NAME")]))
        self.again(game)
        for _ in range(60):
            seen = page(game)
            if seen and "sits" in seen.title:
                break
            game.press("B", 8) if seen else game.wait(5)
        seen = wait_page(game, "sits")
        self.assertEqual([r.split()[0] for r in seen.rows], ["Orsa", "Kesh", "Vey", "Bram"])
        game.press("B", 6)
        wait_page(game, "sits")  # somebody has to
        pick(game, "Kesh")
        wait_past(game, "PATRON")
        game.wait_for_turn()
        game.animations_off()
        self.assertEqual(game.call("Build_CountUp", 0), 4)
        self.assertTrue(game.unit("kesh").state & 8)
        up = [u for u in game.units("blue") if not u.state & 8]
        self.assertEqual(len({u.at for u in up}), 4)
        game.screenshot("quarters_four_of_five")
        for unit in list(game.units("red")):
            game.write(symbol("gUnitArrayRed") + (unit.slot - 0x81) * UNIT + 12, b"\5\0\0\0")
        game.act("lord", game.unit("lord").at)
        for _ in range(80):
            if game.day_is_on():
                break
            game.press("A", 10)
        seen = wait_page(game, "Growing")
        self.assertEqual(seen.count, 5, "the one who watched learned too")
        self.assertEqual(len(list(game.units("blue"))), 5)


class Grindstone(QuartersTest):
    def test_b48_the_first_mend_at_each_shop_is_free(self) -> None:
        for quarters, costs in (("NONE", 3), ("GRINDSTONE", 0)):
            with self.subTest(quarters):
                game = self.at("SHOP", 2, quarters=quarters)
                hold(game, "orsa", (item("AXE_STEEL"), 5))
                hold(game, "kesh", (item("SWORD_STEEL"), 5))
                set_coins(game, 20)
                self.again(game)
                wait_page(game)
                pick(game, "Mend")
                seen = wait_page(game)
                self.assertTrue(seen.row.endswith(str(costs)), seen.row)
                self.assertEqual(too_long(game), [])
                game.screenshot(f"quarters_mend_{costs}")
                game.press("A", 8)
                self.assertEqual(coins(game), 20 - costs)
                self.assertTrue(wait_page(game).row.endswith("3"), "the second one costs")
                game.press("A", 8)
                self.assertEqual(coins(game), 20 - costs - 3)


class Cot(QuartersTest):
    def test_b48_the_wounded_fight_at_full_health(self) -> None:
        for quarters, half in (("NONE", True), ("COT", False)):
            with self.subTest(quarters):
                game = self.at("NAME", 1, 3, quarters)
                game.wait(10)
                game.write(game.place("gRun") + 24 + 12, b"\1")  # Orsa fell and lived
                game.write(game.place("gRun") + 4, bytes([STEPS.index("NAME")]))
                self.again(game)
                game.wait_for_turn()
                orsa = game.unit("orsa")
                self.assertEqual(orsa.health, (orsa.max_health + 1) // 2 if half else orsa.max_health)


class Posts(QuartersTest):
    def test_b48_one_lesson_a_run_costs_no_action(self) -> None:
        game = self.at("REST", quarters="POSTS")
        self.again(game)
        seen = wait_page(game, "Time for")
        self.assertIn("Practice posts", seen.rows)
        pick(game, "Practice posts")
        wait_page(game, "Who gets a lesson")
        game.power_cycle()  # halfway
        game.leave_title()
        wait_page(game, "Who gets a lesson")
        level = game.read(game.unit_address("orsa") + 8, 1)[0]
        pick(game, "Orsa")
        for _ in range(40):
            seen2 = page(game)
            if seen2 and "Time for" in seen2.title:
                break
            game.press("A", 8)
        self.assertEqual(game.read(game.unit_address("orsa") + 8, 1)[0], level + 1)
        seen = wait_page(game, "Time for")
        self.assertNotIn("Practice posts", seen.rows)
        self.assertEqual(game.read(game.place("gRun") + 4, 1)[0], STEPS.index("REST"))
        pick(game, "Patch up")
        self.assertIn("patched up", wait_page(game, "patched up").title)
        game.press("A", 8)
        wait_past(game, "REST")


class Friend(QuartersTest):
    def look_at(self, game: Bargain, place: int) -> None:
        for _ in range(12):
            at = game.read(game.place("gRoadMap"), 1)[0]
            if at == place:
                return
            game.press("D" if at < place else "U", 8)
        raise AssertionError(f"the hand never came to {place}")

    def test_b48_once_a_run_a_road_that_isnt_there(self) -> None:
        # From stop 0 roads lead to 3 and 4, not to 5
        for quarters, goes in (("NONE", False), ("FRIEND", True)):
            with self.subTest(quarters):
                game = self.at("ROAD", 1, quarters=quarters)
                self.again(game)
                game.wait(60)
                self.assertNotEqual(game.read(game.place("gRoadMap"), 1)[0], 5, "the hand begins at an ordinary one")
                self.look_at(game, 5)
                game.screenshot(f"quarters_friend_{goes}")
                game.press("A", 60)
                step = STEPS[game.read(game.place("gRun") + 4, 1)[0]]
                self.assertEqual(step != "ROAD", goes)
                if goes:
                    self.assertEqual(game.read(game.place("gRun") + 6, 1)[0], 5)
                    self.assertTrue(game.read(game.place("gQuarters") + 1, 1)[0])
                    self.assertFalse(game.call("Road_IsOpen", 5), "only once")

    def test_b48_an_ordinary_road_doesnt_use_the_friend_up(self) -> None:
        game = self.at("ROAD", 1, quarters="FRIEND")
        self.again(game)
        game.wait(60)
        self.look_at(game, 4)
        game.press("A", 60)
        self.assertFalse(game.read(game.place("gQuarters") + 1, 1)[0])


if __name__ == "__main__":
    unittest.main()
