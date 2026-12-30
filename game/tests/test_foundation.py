"""The empty arena, in the real game: B40 for our own numbers, and B41."""

import hashlib
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from game import BUILD, HERE, ROM, Game, constant

sys.path.insert(0, str(HERE / "tools"))
from rom import CLEAN_SHA1, apply_ups  # noqa: E402

ORIGINAL_SIZE = 16 * 1024 * 1024


class Build(unittest.TestCase):
    def test_b41_refuses_a_wrong_game(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            wrong = Path(folder) / "wrong.gba"
            wrong.write_bytes(bytes(ORIGINAL_SIZE))
            done = subprocess.run([sys.executable, HERE / "build.py", wrong], capture_output=True, text=True)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("not an unchanged US copy", done.stderr)

    def test_b41_the_patch_makes_the_same_game(self) -> None:
        if "FE8_ROM" not in os.environ:
            self.skipTest("needs the original game")
        clean = Path(os.environ["FE8_ROM"])
        made = apply_ups(clean.read_bytes(), (BUILD / "the-roar.ups").read_bytes())
        self.assertEqual(made, ROM.read_bytes())
        self.assertEqual(hashlib.sha1(clean.read_bytes()).hexdigest(), CLEAN_SHA1)


class EmptyArena(unittest.TestCase):
    def setUp(self) -> None:
        self.game = Game.start("empty")
        self.addCleanup(self.game.close)

    def test_the_noble_stands_alone_on_the_colonnade(self) -> None:
        lord = self.game.unit("lord")
        self.assertEqual([u.person for u in self.game.units()], [constant("PID_LORD")])
        self.assertEqual((lord.at, lord.health, lord.stats[0]), ((4, 4), 17, 4))
        sand, stone = self.game.terrain(4, 4), self.game.terrain(6, 3)
        self.assertNotEqual(sand, stone)
        self.assertEqual({self.game.terrain(x, 0) for x in range(15)}, {stone}, "the wall should have no gap")

    def test_walking_takes_a_turn_and_the_next_turn_comes(self) -> None:
        self.game.act("lord", (6, 4))
        lord = self.game.unit("lord")
        self.assertEqual(lord.at, (6, 4))
        self.assertTrue(lord.state & 2, "whoever acted should be done for the turn")
        self.game.end_turn()
        self.assertEqual(self.game.turn, 2)
        self.assertFalse(self.game.unit("lord").state & 2)

    def test_pillars_stand_in_the_way(self) -> None:
        with self.assertRaises(AssertionError):
            self.game.walk("lord", 6, 3)

    def test_b40_a_suspended_bout_resumes_where_it_was(self) -> None:
        self.game.act("lord", (5, 6))
        before = [*self.game.units()], self.game.turn
        self._suspend_by_switching_off()
        self.assertEqual(([*self.game.units()], self.game.turn), before)
        self.game.end_turn()
        self.assertEqual(self.game.turn, 2)

    def test_b40_our_own_numbers_come_back_too(self) -> None:
        """Which fight is on is ours to remember. The game knows nothing of it."""
        place = self.game.place("gBout")
        before = self.game.read(place, 4)
        self.game.act("lord", (5, 5))
        self._suspend_by_switching_off(spoil=place)
        self.assertEqual(self.game.read(place, 4), before)

    def test_b40_a_damaged_run_is_not_resumed(self) -> None:
        self.game.act("lord", (5, 5))
        for copy in (0x0E007400, 0x0E007A00):
            self.game.write(copy, b"\xff\xff\xff\xff")
        self.game.power_cycle()
        self.game.leave_title()
        self.game.wait_for_turn()
        self.assertEqual(self.game.turn, 1)
        self.assertNotEqual(self.game.unit("lord").at, (5, 5))

    def test_the_record_outlives_the_run(self) -> None:
        self.assertEqual(self.game.u32(self.game.place("gRecord")), 1)
        self.game.power_cycle()
        self.game.new_run("empty")
        self.assertEqual(self.game.u32(self.game.place("gRecord")), 2)

    def _suspend_by_switching_off(self, spoil: int = 0) -> None:
        """The game saves after everything we do, so switching off is enough."""
        self.game.power_cycle()
        if spoil:
            self.game.write(spoil, b"\xaa\xaa\xaa\xaa")
        self.game.leave_title()
        self.game.wait_for_turn()


class FirstFight(unittest.TestCase):
    def test_both_teams_are_there(self) -> None:
        with Game.start("first") as game:
            self.assertEqual(len([*game.units("blue")]), 4)
            self.assertEqual(len([*game.units("red")]), 5)
            self.assertEqual(game.unit("orsa").items[0][0], 0x20)  # a steel axe

    def test_the_bout_ends_when_every_rival_is_down(self) -> None:
        with Game.start("first") as game:
            for rival in ("rival", "rival_brute", "rival_blade", "rival_archer", "captain"):
                address = game.unit_address(rival)
                game.write(address + 0x0C, b"\x05\0\0\0")  # down and gone
            game.act("lord", (4, 4))
            game.wait(60)
            self.assertEqual(game.message, "BOUT_WON")

    def test_the_run_ends_when_the_noble_falls_last(self) -> None:
        """The original has its own game over for an empty field, which left the lost fight suspended."""
        for way_out in ("read on", "switch off"):
            with self.subTest(way_out), Game.start("first") as game:
                for friend in ("orsa", "kesh", "wick"):
                    game.write(game.unit_address(friend) + 0x0C, b"\x05\0\0\0")
                game.write(game.unit_address("lord") + 0x13, b"\x01")
                game.write(game.unit_address("lord") + 0x16, b"\0")  # too slow to dodge
                for _ in range(8):
                    if game.message == "BOUT_LOST":
                        break
                    self._pass_the_turn(game)
                self.assertEqual(game.message, "BOUT_LOST")
                if way_out == "read on":
                    for _ in range(10):
                        if not game.map_is_up():
                            break
                        game.press("A", 60)
                    self.assertFalse(game.map_is_up(), "the lost fight went on")
                else:
                    game.power_cycle()
                game.leave_title()
                game.wait_for_turn()
                self.assertEqual(game.u32(game.place("gRecord")), 2, "Start should have begun a new run")
                self.assertEqual(game.turn, 1)
                self.assertTrue(all(u.alive and u.health == u.max_health for u in game.units()))
                self.assertEqual({u.slot > 0x80 for u in game.units()}, {True, False}, "both teams should be there")

    def _pass_the_turn(self, game: Game) -> None:
        turn = game.turn
        game.point(1, 8)
        game.press("A", 40)
        game.choose("End")
        for _ in range(200):
            game.wait(20)
            if game.message == "BOUT_LOST" or game.turn != turn and game.is_our_turn():
                return


if __name__ == "__main__":
    unittest.main()
