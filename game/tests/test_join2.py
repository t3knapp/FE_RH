"""One whole circuit in the real game, where the pieces of wave 2 meet: B2, B10, B12, B18, B26, B28 to B30, B40, B50, B53,
B68, B70, B73 and B98. random_circuits.py plays them by chance."""

import struct
import unittest

from random_circuits import Journey
from resting import all_rows, go_to, hold, page, pick, rack, wait_page

from game import TITLE, UNIT, constant, symbol

STEEL_SWORD, STEEL_LANCE, STEEL_AXE, STEEL_BOW, HEAL = 0x03, 0x16, 0x20, 0x2E, 0x4B
VULNERARY = 0x6C
DEAD_AND_GONE = b"\x05\0\0\0"
RACK = 14  # in struct Run


class Joined2(unittest.TestCase):
    game: Journey

    def begin(self, seed: int = 1, step: str = "", won: int = 0, stop: int = 0) -> Journey:
        self.game = Journey()
        self.addCleanup(self.game.close)
        self.game.wait(TITLE)
        self.game.start_run(seed, step, won, stop)
        return self.game

    def fill_rack(self) -> None:
        full = bytes([STEEL_LANCE, 4, STEEL_LANCE, 3, STEEL_LANCE, 2, STEEL_LANCE, 1])
        self.game.write(self.game.place("gRun") + RACK, full)

    def win(self, *dead: str) -> None:
        """Every rival is gone, and whoever is named of ours is dead. Then the noble ends their move."""
        game = self.game
        for unit in list(game.units("red")):
            game.write(symbol("gUnitArrayRed") + (unit.slot - 0x81) * UNIT + 12, DEAD_AND_GONE)
        for who in dead:
            game.write(game.unit_address(who) + 12, DEAD_AND_GONE)
        game.act("lord", game.unit("lord").at)
        for _ in range(60):
            if game.day_is_on():
                return
            game.press("A", 10)
        raise AssertionError("the bout never ended")


class FullHands(Joined2):
    """What was picked up on the sand, with no place left for it. Nothing is lost unless the player says so."""

    def test_b28_what_has_no_place_after_a_bout_is_asked_about(self) -> None:
        game = self.begin(step="READY")
        game.wait_for_turn()
        self.fill_rack()
        hold(game, "kesh", (STEEL_SWORD, 9), (STEEL_SWORD, 8), (STEEL_AXE, 7), (STEEL_SWORD, 6), (STEEL_AXE, 5))
        before = game.things()
        self.win()
        wait_page(game, "Growing")
        self.assertEqual(game.things(), before)
        game.press("A")
        seen = wait_page(game, "Who takes it")
        self.assertIn("Steel Axe", seen.about[0])
        self.assertIn("rack: 4 of 4", seen.rows[3])
        self.assertEqual(game.things(), before)
        pick(game, "Orsa")  # she has one axe, and room for another
        self.assertIn((STEEL_AXE, 5), game.unit("orsa").items)
        self.assertIn("Steel Sword", wait_page(game, "Who takes it").about[0])
        for _ in range(2):
            pick(game, "Leave it behind")
        for _ in range(20):
            if game.step != "LEVEL":
                break
            game.wait(10)
        self.assertEqual(game.step, "REWARD")
        self.assertEqual(game.unit("kesh").items, [(STEEL_SWORD, 9), (STEEL_SWORD, 8)])
        self.assertEqual(sum(before.values()) - sum(game.things().values()), 2)

    def test_b28_the_gear_of_the_dead_is_asked_about_too(self) -> None:
        for back in "AB":  # both leave the page about levels
            with self.subTest(back):
                game = self.begin(step="READY")
                game.wait_for_turn()
                self.fill_rack()
                before = game.things()
                self.win("orsa")
                wait_page(game, "Growing")
                self.assertEqual(game.things(), before)
                game.press(back)
                self.assertIn("Steel Axe", wait_page(game, "Who takes it").about[0])

    def test_b28_b40_switching_off_meanwhile_asks_again(self) -> None:
        game = self.begin(step="READY")
        game.wait_for_turn()
        self.fill_rack()
        hold(game, "kesh", (STEEL_SWORD, 9), (STEEL_SWORD, 8), (STEEL_SWORD, 7), (STEEL_SWORD, 6))
        before = game.things()
        self.win("orsa")
        for _ in range(3):
            wait_page(game, "Growing")
            game.press("A")
            wait_page(game, "Who takes it")
            self.assertEqual(game.things(), before)
            game.power_cycle()
            game.leave_title()

    def test_b98_a_vulnerary_is_not_lost_after_a_bout_with_full_hands(self) -> None:
        game = self.begin(step="READY", stop=1)
        game.wait_for_turn()
        self.fill_rack()
        hold(game, "lord", (STEEL_SWORD, 9), (STEEL_SWORD, 8), (STEEL_SWORD, 7), (STEEL_SWORD, 6), (STEEL_SWORD, 5))
        self.win()
        game.write(game.place("gRun") + 12, b"\x14\0")
        self.through_to("SHOP")
        pick(game, "Buy")
        pick(game, "Vulnerary")
        coins = game.coins
        wait_page(game, "Who takes it")
        game.press("A")
        wait_page(game, "Buy")
        self.assertLess(game.coins, coins)
        self.assertIn((VULNERARY, 3), game.unit("lord").items)

    def through_to(self, step: str) -> None:
        """Presses on through the screens, and leaves behind what it is asked about."""
        for _ in range(150):
            if self.game.step == step and page(self.game):
                return
            if page(self.game):
                rows = all_rows(self.game)
                pick(self.game, next((r for r in rows if r in ("Leave it behind", "That's everyone")), rows[0]))
            self.game.wait(5)
        raise AssertionError(f"never came to {step}")


if __name__ == "__main__":
    unittest.main()
