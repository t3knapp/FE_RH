"""The Old Champion on Memory Lane, in the real game: B78, with a made-up champion in the hall."""

import unittest
from typing import cast
from unittest import mock

from fighting import Fight
from saving import Record
from test_boss_road import CHAMPION_ITEMS, CHAMPION_STATS, champion
from test_favorite import Marks
from test_moving import OURS, STUCK, Moving, ring
from test_run import RunTest

from game import Game, constant

PILLARS = {(6, 3), (8, 3), (7, 4), (7, 5), (6, 7), (8, 7)}
THEIRS = ("old_champion", "rival", "rival_brute", "rival_archer")
ODD = {(x, y) for x in (5, 7, 9) for y in range(1, 9)}
EVEN = {(x, y) for x in (6, 8) for y in range(1, 9)}


class Lane(Moving):
    """BOSS_STAGES.md: the Colonnade, then the Fire Lanes on turn 3, then the Sinking Floor on turn 5."""

    def begin(self, fight: str = "old_champion", *who: str) -> Fight:
        self.game = game = cast(Fight, Fight.start(fight))
        self.addCleanup(game.close)
        game.is_captain("old_champion", False)
        game.remove(*(one for one in (*OURS, *THEIRS) if one not in who))
        for one in who:
            if one in THEIRS:
                game.set_state(one, "held", STUCK)
        game.stand("lord", (4, 4))
        return game


class MemoryLane(Lane):
    def test_b78_three_floors_one_after_the_other(self) -> None:
        game = self.begin("old_champion", "lord", "rival")
        game.stand("rival", (10, 5))
        for turn in range(1, 10):
            with self.subTest(turn=turn):
                self.assertEqual(game.turn, turn)
                self.assertEqual(self.drawn("PILLAR"), PILLARS if turn < 3 else set())
                lanes = self.drawn("LANE_1", "LANE_2", "LANE_1_MARKED", "LANE_2_MARKED")
                self.assertEqual(lanes, ODD | EVEN if turn in (3, 4) else set())
                gone = set().union(*(ring(n) for n, after in enumerate((5, 6, 8)) if turn > after))
                self.assertEqual(self.drawn("HOLE"), gone)
                striped = {3: ODD, 4: EVEN, 5: ring(0), 6: ring(1), 8: ring(2)}.get(turn, set())
                self.assertEqual(self.marked(), striped)
                game.screenshot(f"memory_lane_{turn}")
            game.end_turn()

    def test_b78_the_floors_hurt_as_they_do_elsewhere(self) -> None:
        game = self.begin("old_champion", "lord", "rival")
        game.stand("rival", (9, 5))
        self.to_turn(3)
        before = self.health("rival")[0]
        game.end_turn()
        self.assertEqual(self.health("rival")[0], before - constant("FIRE_DAMAGE"))
        game.stand("rival", (13, 5))
        self.to_turn(5)
        self.assertIsNotNone(self.here("rival"))
        game.end_turn()
        self.assertIsNone(self.here("rival"))

    def test_b78_a_pillar_pushed_on_turn_2_still_falls(self) -> None:
        game = self.begin("old_champion", "lord", "rival")
        self.to_turn(2)
        game.stand("lord", (5, 7))
        game.stand("rival", (7, 7))
        before = self.health("rival")[0]
        game.walk("lord", 5, 7)
        game.choose("Push")
        game.press("A", 30)
        game.settle()
        game.end_turn()
        self.assertEqual(self.health("rival")[0], before - constant("PILLAR_DAMAGE"))
        self.assertEqual(self.drawn("RUBBLE"), set())
        self.assertEqual(self.marked(), ODD)

    def test_b78_rubble_from_turn_1_is_gone_on_turn_3(self) -> None:
        game = self.begin("old_champion", "lord", "rival")
        game.stand("lord", (5, 7))
        game.walk("lord", 5, 7)
        game.choose("Push")
        game.press("A", 30)
        game.settle()
        game.end_turn()
        self.assertTrue(self.drawn("RUBBLE"))
        self.to_turn(3)
        self.assertEqual(self.drawn("RUBBLE"), set())

    def test_b78_each_floor_is_the_same_after_switching_off(self) -> None:
        game = self.begin("old_champion", "lord", "rival")
        game.stand("rival", (10, 5))  # where the floor holds until then, or the fight would be won on turn 5
        for turn in (2, 3, 4, 6):
            self.to_turn(turn)
            game.act("lord", game.unit("lord").at)
            seen = [self.drawn(name) for name in ("PILLAR", "LANE_1", "LANE_2_MARKED", "HOLE")], self.marked()
            self.switch_off()
            after = [self.drawn(name) for name in ("PILLAR", "LANE_1", "LANE_2_MARKED", "HOLE")], self.marked()
            self.assertEqual(after, seen, f"turn {turn}")


class Champion(RunTest):
    def test_b78_they_have_the_class_and_gear_and_more_of_everything(self) -> None:
        best = champion() + bytes((0, 0, 1, 0))  # struct Hero: no epithets, the best of the last team, not retired
        change = mock.patch.object(Game, "record", Record(points=80, ended=1, runs=9, hall=best.ljust(240, b"\0")))
        change.start()
        self.addCleanup(change.stop)
        game = self.begin()
        game.power_cycle()
        for seed in range(1, 60):
            game.start_run(seed, step="READY", won=8, stop=6)
            game.wait_for_turn()
            boss = next((u for u in game.units("red") if u.person == constant("PID_OLD_CHAMPION")), None)
            if boss:
                break
            game.power_cycle()
        else:
            self.fail("never came")
        self.assertEqual(boss.job, constant("JOB_SWORDMASTER"))
        self.assertEqual([item for item, _ in boss.items], CHAMPION_ITEMS)
        health, power, *rest = CHAMPION_STATS
        self.assertEqual(boss.max_health, 2 * health)
        self.assertEqual(boss.stats, (power + constant("CHAMPION_ATTACK"), *rest))
        self.assertGreaterEqual(len(list(game.units("red"))), 4)
        game.screenshot("old_champion_in_a_run")


class Powers(Lane):
    def test_b78_class_powers_count_for_them(self) -> None:
        """A Swordmaster's 15 on top of the chance of a critical."""
        game = self.begin("old_champion", "lord", "old_champion", "orsa")
        game.stand("lord", (3, 4))
        game.stand("old_champion", (4, 4))
        _, theirs = game.aim("lord", (3, 4), "old_champion")
        skill = game.unit("old_champion").stats[1]
        self.assertEqual(theirs.crit, skill + 15)


if __name__ == "__main__":
    unittest.main()


class MemoryNext(Lane, Marks):
    def test_b16_b78_the_floor_that_changes_next_is_marked(self) -> None:
        game = self.begin("old_champion", "lord", "rival")
        game.stand("rival", (13, 8))
        marked = []
        for turn in range(1, 7):
            game.wait(20)
            marked.append(bool(self.frame(game)))
            if turn == 2:
                self.assertEqual(self.ground_name((7, 2)), "GROUND_CHANGES")
                self.assertNotEqual(self.ground_name((1, 1)), "GROUND_CHANGES")
                game.screenshot("fixes4_memory_changes")
            game.end_turn()
        self.assertEqual(marked, [False, True, False, True, False, False])
