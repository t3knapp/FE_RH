"""The Twins in the Hall of Mirrors, in the real game: B76. The fight is in tables/bosses.toml."""

import unittest
from typing import cast

from fighting import Fight
from test_classes import MATE, MATES, START, job

from game import constant, symbol

OURS = ("lord", "orsa", "kesh", "wick")
MIRRORS = {(5, 2): (9, 7), (9, 7): (5, 2), (10, 2): (5, 7), (5, 7): (10, 2)}
STUCK = 99
OFF_THE_SAND = 0x1 | 0x8
LANCE, AXE = 0x16, 0x20


class Hall(unittest.TestCase):
    def setUp(self) -> None:
        self.game = cast(Fight, Fight.start("twins"))
        self.addCleanup(self.game.close)
        self.hold()

    def hold(self, turns: int = STUCK) -> None:
        for who in ("castor", "pol"):
            self.game.set_state(who, "held", turns)

    @property
    def roar(self) -> int:
        return self.game.read(self.game.place("gCrowd"), 1)[0]

    def is_down(self, who: str) -> bool:
        unit = self.game.unit(who)
        return unit.health == 0 and bool(unit.state & OFF_THE_SAND)

    def fell(self, who: str, by: str = "orsa") -> None:
        self.game.set(who, health=1)
        x, y = self.game.unit(who).at
        self.game.write(self.game.unit_address(by) + 12, bytes(4))
        self.game.stand(by, (x - 1, y))
        self.game.aim(by, (x - 1, y), who)
        self.game.dice("hit")
        self.game.press("A", 30)

    def end(self) -> None:
        self.game.end_turn()
        self.hold()

    def sand(self) -> list[tuple[int, tuple[int, int]]]:
        data = self.game.read(self.game.place("gSand"), 14 * 8)
        return [(data[i], (data[i + 2], data[i + 3])) for i in range(0, len(data), 8) if data[i]]


class Rising(Hall):
    def test_b76_one_down_gets_up_at_full_health_as_our_next_turn_begins(self) -> None:
        self.game.screenshot("twins")
        full = self.game.unit("castor").max_health
        self.fell("castor")
        self.game.settle()
        self.assertTrue(self.is_down("castor"))
        self.assertTrue(self.game.is_our_turn(), "not won, and nobody kneels yet")
        self.game.screenshot("twins_one_down")
        self.end()
        castor = self.game.unit("castor")
        self.assertEqual((castor.health, castor.state & OFF_THE_SAND), (full, 0))
        self.game.screenshot("twins_up_again")

    def test_b76_down_in_the_rivals_turn_counts_until_ours_begins(self) -> None:
        """Both in one round, one of them hitting back: that is together."""
        self.game.is_captain("castor", False)
        self.game.is_captain("pol", False)
        self.fell("castor")
        self.game.settle()
        self.game.set("pol", health=1)
        self.game.stand("pol", (4, 5))
        self.game.remove(*(who for who in OURS if who != "lord"))
        self.game.stand("lord", (3, 5))
        self.game.set("lord", max_health=60, health=60)
        self.hold(2)
        self.game.point(12, 8)
        self.game.press("A", 40)
        self.game.choose("End")
        self.game.dice("miss", "hit")
        for _ in range(100):
            if self.game.message == "BOUT_WON":
                return
            self.game.wait(10)
        self.fail("both were down together")

    def test_b76_both_down_win_and_kneel_once_as_a_pair(self) -> None:
        self.fell("castor")
        self.game.settle()
        self.fell("pol", "kesh")
        for _ in range(100):
            if self.game.find_proc("sProc_Menu"):
                break
            self.game.wait(5)
        self.game.wait(20)
        self.assertEqual(self.game.menu(), ["Finish them", "Spare them"])
        self.assertEqual(self.game.message, "TWINS_KNEEL")
        self.game.screenshot("twins_kneel")
        self.game.choose("Spare them")
        self.game.settle()
        self.assertEqual(self.game.message, "BOUT_WON")

    def test_b76_both_down_in_one_attack(self) -> None:
        mate = self.game.place("gRun") + MATES + (self.game.unit("orsa").slot - 1) * MATE
        self.game.write(mate + START, bytes([job("Mage"), job("Sage"), 0]))
        x, y = self.game.unit("castor").at
        self.game.stand("pol", (x, y + 1))
        self.game.set("pol", health=1)
        self.fell("castor")
        for _ in range(100):
            if self.game.find_proc("sProc_Menu"):
                break
            self.game.wait(5)
        self.game.wait(20)
        self.assertEqual(self.game.menu(), ["Finish them", "Spare them"])
        self.game.choose("Finish them")
        self.game.settle()
        self.assertEqual(self.game.message, "BOUT_WON")

    def test_b76_only_the_first_down_of_each_pays(self) -> None:
        self.game.write(self.game.place("gCrowd"), bytes([3]))
        self.fell("castor")
        self.game.settle()
        self.assertEqual(self.roar, 4)
        self.end()
        self.game.write(self.game.place("gCrowd"), bytes([3]))
        self.fell("castor")
        self.game.settle()
        self.assertEqual(self.roar, 3)

    def downs(self) -> list[int]:
        """What Orsa's downing Castor pays, three turns in a row"""
        paid = []
        for _ in range(3):
            self.game.write(self.game.place("gCrowd"), bytes([3]))
            self.fell("castor")
            self.game.settle()
            paid.append(self.roar - 3)
            self.end()
        return paid

    def test_b76_a_hero_isnt_paid_again_either(self) -> None:
        mate = self.game.place("gRun") + MATES + (self.game.unit("orsa").slot - 1) * MATE
        self.game.write(mate + START, bytes([job("Crusher"), job("Hero"), 0]))
        self.assertEqual(self.downs(), [2, 0, 0])

    def test_b76_a_show_off_isnt_paid_again_either(self) -> None:
        self.game.carry("orsa", constant("ITEM_GILDED_AXE"))
        self.assertEqual(self.downs(), [2, 0, 0])

    def test_b76_flowers_wait_for_a_down_that_pays(self) -> None:
        for paid, left in ((3, 0), (0, 1)):
            self.game.write(self.game.place("sBouquet"), b"\1")
            self.game.write(self.game.place("gCrowd"), bytes([3]))
            self.fell("castor")
            self.game.settle()
            self.assertEqual((self.roar - 3, self.game.read(self.game.place("sBouquet"), 1)[0]), (paid, left))
            self.end()

    def test_b76_after_switching_off_the_one_who_is_down_still_gets_up(self) -> None:
        self.fell("castor")
        self.game.settle()
        self.game.act("lord", self.game.unit("lord").at)
        self.game.power_cycle()
        self.game.leave_title()
        self.game.wait_for_turn()
        self.assertTrue(self.is_down("castor"))
        self.end()
        self.assertEqual(self.game.unit("castor").health, self.game.unit("castor").max_health)


class Weapon(Hall):
    def test_b76_their_weapon_falls_and_they_pick_it_up_again(self) -> None:
        x, y = self.game.unit("castor").at
        self.fell("castor")
        self.game.settle()
        ((item, at),) = self.sand()
        self.assertEqual(item, LANCE)
        self.game.remove("orsa")
        self.end()
        self.assertEqual(self.sand(), [])
        self.assertEqual(self.game.state("castor", "disarmed"), 0)
        self.assertEqual(self.game.unit("castor").items[0][0], LANCE)
        self.assertLessEqual(abs(at[0] - x) + abs(at[1] - y), 2)

    def test_b76_without_it_they_are_unarmed(self) -> None:
        self.fell("castor")
        self.game.settle()
        ((_, at),) = self.sand()
        self.game.stand("kesh", at)
        self.game.act("kesh", at)
        self.game.settle()
        self.assertEqual(self.sand(), [])
        self.end()
        self.assertEqual(self.game.unit("castor").health, self.game.unit("castor").max_health)
        self.assertEqual(self.game.state("castor", "disarmed"), 1)
        self.fell("castor")  # and has nothing more to lose
        self.game.settle()
        self.assertEqual(self.sand(), [])

    def test_b76_one_who_got_up_unarmed_leaves_no_second_weapon(self) -> None:
        self.game.set_state("pol", "disarmed", 1)
        self.fell("castor")
        self.game.settle()
        before = sum(item == AXE for u in self.game.units("blue") for item, _ in u.items)
        self.fell("pol", "kesh")
        for _ in range(100):
            if self.game.find_proc("sProc_Menu"):
                break
            self.game.wait(5)
        self.game.wait(20)
        self.game.choose("Finish them")
        self.game.settle()
        self.assertEqual(sum(item == AXE for u in self.game.units("blue") for item, _ in u.items), before)


class Mirrors(Hall):
    """BOSS_STAGES.md: walk into a mirror and you step out of its pair. So can they."""

    def movement(self) -> dict[tuple[int, int], int]:
        rows = self.game.u32(symbol("gBmMapMovement"))
        return {
            (x, y): cost
            for y in range(10)
            for x, cost in enumerate(self.game.read(self.game.u32(rows + 4 * y), 15))
            if cost < 120
        }

    def test_b76_step_through_and_go_on_with_the_steps_that_are_left(self) -> None:
        self.game.stand("kesh", (5, 4))
        self.game.point(5, 4)
        self.game.press("A", 40)
        most = max(self.movement().values())
        self.game.press("B", 20)
        self.game.walk("kesh", 5, 2)
        self.game.screenshot("mirrors_menu")
        self.game.choose("Step in")
        self.game.settle()
        self.assertEqual(self.game.unit("kesh").at, (9, 7))
        self.game.screenshot("mirrors_out")
        self.game.point(9, 7)
        self.game.press("A", 40)
        self.assertEqual(max(self.movement().values()), most - 3, "two to the mirror, one through it")
        self.game.point(9, 6)
        self.game.press("A", 40)
        self.assertIn("Wait", self.game.menu())
        self.game.choose("Wait")
        self.game.settle()
        self.assertEqual(self.game.unit("kesh").at, (9, 6))
        self.end()
        self.game.point(9, 6)
        self.game.press("A", 40)
        self.assertEqual(max(self.movement().values()), most, "a new turn")

    def test_b76_they_can_attack_after_it(self) -> None:
        self.game.stand("pol", (10, 7))
        self.game.stand("kesh", (5, 3))
        self.game.act("kesh", (5, 2), "Step in")
        self.game.settle()
        self.game.attack("kesh", (9, 7), "pol", "miss", "miss")
        self.game.point(9, 7)
        self.game.press("A", 40)
        self.assertNotIn("Attack", self.game.menu())

    def test_b76_not_with_someone_behind_the_other_one(self) -> None:
        self.game.stand("pol", (9, 7))
        self.game.stand("kesh", (5, 3))
        self.game.walk("kesh", 5, 2)
        self.assertNotIn("Step in", self.game.menu())

    def test_b76_they_step_through_too(self) -> None:
        """Pol stands beside a mirror. Across the wall it is far to the noble, and through the mirror near."""
        self.game.remove("orsa", "kesh", "wick")
        self.game.stand("castor", (13, 8))
        self.game.stand("pol", (10, 3))
        self.game.stand("lord", (3, 7))
        self.game.set("lord", max_health=60, health=60)
        self.game.set_state("pol", "held", 0)
        before = self.game.unit("lord").health
        self.game.pass_turn("hit")
        self.assertLess(self.game.unit("lord").health, before)
        x, y = self.game.unit("pol").at
        self.assertEqual(abs(x - 3) + abs(y - 7), 1)

    def test_b76_nobody_steps_through_twice_for_nothing(self) -> None:
        self.game.remove("orsa", "kesh", "wick")
        self.game.stand("lord", (1, 1))
        self.game.set("lord", max_health=60, health=60, defense=31)
        self.hold(0)
        for _ in range(4):
            self.game.end_turn()  # would hang if they went back and forth
        near = min(
            sum(abs(a - b) for a, b in zip(self.game.unit(w).at, (1, 1), strict=True)) for w in ("castor", "pol")
        )
        self.assertEqual(near, 1)

    def test_b76_who_stands_on_a_mirror_goes_on_from_there(self) -> None:
        """Nobody can stop for good on one, and nobody goes back and forth: then the turn would never end."""
        self.game.remove("orsa", "kesh", "wick")
        self.game.set("lord", max_health=60, health=60, defense=31)
        for start, noble in (
            ((10, 2), (1, 8)),
            ((9, 7), (1, 1)),
            ((5, 7), (12, 1)),
            ((5, 2), (13, 8)),
            ((12, 1), (5, 3)),
        ):
            with self.subTest(start=start, noble=noble):
                self.game.stand("lord", noble)
                self.game.stand("castor", start)
                before = self.game.unit("lord").health
                self.game.set_state("castor", "held", 0)
                for _ in range(4):
                    self.game.end_turn()
                    self.game.set_state("pol", "held", STUCK)
                x, y = self.game.unit("castor").at
                self.assertEqual(abs(x - noble[0]) + abs(y - noble[1]), 1, f"at {x}, {y} after four turns")
                self.assertLessEqual(self.game.unit("lord").health, before)

    def test_b76_the_box_names_a_mirror(self) -> None:
        self.game.point(5, 2)
        self.game.wait(40)
        self.assertEqual(self.game.message, "GROUND_MIRROR")
        rows = self.game.u32(symbol("gBmMapBaseTiles"))
        for x, y in MIRRORS:
            tile = int.from_bytes(self.game.read(self.game.u32(rows + 4 * y) + 2 * x, 2), "little")
            self.assertIn(tile, (constant("TILE_MIRROR_1"), constant("TILE_MIRROR_2")))


if __name__ == "__main__":
    unittest.main()


class TwinTiming(Hall):
    def test_b76_down_on_their_own_turn_is_down_for_all_of_ours(self) -> None:
        game = self.game
        for who in ("castor", "pol"):
            game.is_captain(who, False)
        game.remove(*(who for who in ("orsa", "kesh", "wick")))
        game.stand("castor", (4, 5))
        game.set("castor", health=1)
        game.stand("lord", (3, 5))
        game.set("lord", max_health=60, health=60)
        game.pass_turn("miss", "hit")
        self.hold()
        self.assertTrue(self.is_down("castor"), "a counter felled them on their turn")
        game.screenshot("fixes4_twin_still_down")
        self.end()
        self.assertFalse(self.is_down("castor"))
        self.assertEqual(game.unit("castor").health, game.unit("castor").max_health)

    def test_b57_b76_one_charge_never_fells_both(self) -> None:
        mate = self.game.place("gRun") + MATES + (self.game.unit("orsa").slot - 1) * MATE
        self.game.write(mate + START, bytes([job("Blade"), job("Paladin"), job("Great Knight")]))
        table = symbol("gClassData") + (job("Great Knight") - 1) * 84
        self.game.write(self.game.unit_address("orsa") + 4, table.to_bytes(4, "little"))
        x, y = self.game.unit("castor").at
        self.game.stand("pol", (x + 1, y))
        self.game.set("pol", health=1)
        self.fell("castor")
        self.game.settle()
        self.assertTrue(self.is_down("castor"))
        self.assertEqual(self.game.unit("pol").health, 1)
