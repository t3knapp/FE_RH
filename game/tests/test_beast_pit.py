"""The Beast Pit in the Butcher's Yard, in the real game: B75. The fight is in tables/bosses.toml."""

import unittest
from typing import cast

from fighting import Fight

from game import DEAD, constant, symbol

OURS = ("lord", "orsa", "kesh", "wick")
FIRST, SECOND, LAST = ("pit_hound", "pit_spider"), ("pit_bones", "pit_dead"), ("pit_winged", "pit_horned")
GATES = {2: {(7, 1), (7, 8)}, 4: {(2, 2), (2, 7)}}  # by the turn in which they rattle
MEAT = {(5, 2), (9, 4), (5, 7)}
STUCK = 99
Spots = set[tuple[int, int]]


class Yard(unittest.TestCase):
    def setUp(self) -> None:
        self.game = cast(Fight, Fight.start("beast_pit"))
        self.addCleanup(self.game.close)
        for who in FIRST:
            self.game.set_state(who, "held", STUCK)

    def tiles(self, name: str) -> Spots:
        rows = self.game.u32(symbol("gBmMapBaseTiles"))
        wanted = constant("TILE_" + name).to_bytes(2, "little")
        found = set()
        for y in range(10):
            row = self.game.read(self.game.u32(rows + 4 * y), 30)
            found |= {(x, y) for x in range(15) if row[2 * x : 2 * x + 2] == wanted}
        return found

    def beasts(self) -> set[int]:
        return {u.person for u in self.game.units("red") if not u.state & DEAD and u.health}

    def people(self, *names: str) -> set[int]:
        return {constant("PID_" + name.upper()) for name in names}

    def hold_all(self) -> None:
        for unit in self.game.units("red"):
            place = self.game.place("gFighters") + (unit.slot - 0x81 + 10) * 16
            self.game.write(place + 4, bytes([STUCK]))

    def to_turn(self, turn: int) -> None:
        """Nobody comes near anybody."""
        while self.game.turn < turn:
            self.hold_all()
            self.game.end_turn()
        self.hold_all()

    def fell(self, who: str) -> None:
        """The noble does it, from beside them."""
        self.game.set(who, health=1)
        x, y = self.game.unit(who).at
        self.game.stand("lord", (x - 1, y))
        self.game.attack("lord", (x - 1, y), who, "hit")

    @property
    def roar(self) -> int:
        return self.game.read(self.game.place("gCrowd"), 1)[0]


class Gates(Yard):
    def test_b75_two_at_first_two_on_turn_3_and_two_on_turn_5(self) -> None:
        self.assertEqual(self.beasts(), self.people(*FIRST))
        self.game.screenshot("beast_pit")
        self.to_turn(2)
        self.assertEqual(self.beasts(), self.people(*FIRST))
        self.to_turn(3)
        self.assertEqual(self.beasts(), self.people(*FIRST, *SECOND))
        self.assertEqual({self.game.unit(who).at for who in SECOND}, GATES[2])
        self.game.screenshot("beast_pit_3")
        self.to_turn(4)
        self.assertEqual(self.beasts(), self.people(*FIRST, *SECOND))
        self.to_turn(5)
        self.assertEqual(self.beasts(), self.people(*FIRST, *SECOND, *LAST))
        self.assertEqual({self.game.unit(who).at for who in LAST}, GATES[4])
        self.to_turn(7)
        self.assertEqual(len(self.beasts()), 6)

    def test_b75_a_gate_rattles_the_turn_before(self) -> None:
        for turn in range(1, 7):
            self.to_turn(turn)
            self.assertEqual(self.tiles("GATE_RATTLES"), GATES.get(turn, set()), f"turn {turn}")
            if turn == 2:
                self.game.point(7, 1)
                self.game.wait(40)
                self.assertEqual(self.game.message, "GROUND_RATTLES")
                self.game.screenshot("beast_pit_rattles")

    def test_b75_whoever_stands_on_a_gate_doesnt_block_it(self) -> None:
        self.to_turn(2)
        self.game.stand("orsa", (7, 1))
        self.to_turn(3)
        self.assertEqual(self.game.unit("orsa").at, (7, 1))
        x, y = self.game.unit("pit_bones").at
        self.assertEqual(abs(x - 7) + abs(y - 1), 1)

    def test_b75_after_switching_off_the_next_pair_still_comes_once(self) -> None:
        self.to_turn(2)
        self.game.act("lord", self.game.unit("lord").at)
        self.game.power_cycle()
        self.game.leave_title()
        self.game.wait_for_turn()
        self.assertEqual(self.tiles("GATE_RATTLES"), GATES[2])
        self.to_turn(3)
        self.assertEqual(self.beasts(), self.people(*FIRST, *SECOND))

    def test_b75_whoever_comes_in_has_nothing_from_whoever_had_the_place_before(self) -> None:
        self.game.set_state("pit_hound", "snares", 2)
        self.fell("pit_hound")
        self.to_turn(3)
        for who in SECOND:
            for what in ("snares", "offBalance", "braced", "disarmed"):
                self.assertEqual(self.game.state(who, what), 0, (who, what))


class Winning(Yard):
    def test_b75_it_is_won_when_all_six_are_down(self) -> None:
        for pair, turn in ((FIRST, 1), (SECOND, 3), (LAST, 5)):
            self.to_turn(turn)
            for who in pair:
                self.assertNotEqual(self.game.message, "BOUT_WON")
                self.game.write(self.game.unit_address("lord") + 12, bytes(4))  # may go again
                self.fell(who)
            if turn < 5:
                self.assertEqual(self.beasts(), set())
                self.assertTrue(self.game.is_our_turn(), "more are to come")
        self.assertEqual(self.game.message, "BOUT_WON")

    def test_b75_no_weapon_drops_and_nobody_kneels(self) -> None:
        self.fell("pit_hound")
        self.assertTrue(self.game.is_our_turn())
        self.assertEqual(self.game.read(self.game.place("gSand"), 14 * 8), bytes(14 * 8))

    def test_b75_an_empty_pit_isnt_hiding(self) -> None:
        """With nobody there to attack, the roar sinks no faster than after an attack."""
        for who in FIRST:
            self.game.write(self.game.unit_address("lord") + 12, bytes(4))
            self.fell(who)
        self.game.write(self.game.place("gCrowd"), bytes([8]))
        self.to_turn(2)
        self.assertEqual(self.roar, 7)
        self.to_turn(3)
        self.assertEqual(self.roar, 6)


class Meat(Yard):
    """BOSS_STAGES.md: cut down hanging meat and the beasts go for that instead of you."""

    def test_b75_cut_makes_bait_of_it(self) -> None:
        self.assertEqual(self.tiles("MEAT"), MEAT)
        self.game.act("kesh", (5, 3), "Cut")
        self.game.settle()
        self.assertEqual(self.tiles("BAIT"), {(5, 2)})
        self.assertEqual(self.tiles("MEAT"), MEAT - {(5, 2)})
        self.game.screenshot("beast_pit_bait")

    def test_b75_no_cut_away_from_it(self) -> None:
        self.game.walk("kesh", 5, 5)
        self.assertNotIn("Cut", self.game.menu())

    def test_b75_beasts_go_for_it_and_attack_nobody(self) -> None:
        self.game.stand("pit_hound", (7, 4))
        self.game.stand("pit_spider", (8, 2))
        for who in FIRST:
            self.game.set_state(who, "held", 0)
        before = {who: self.game.unit(who).health for who in OURS}
        self.game.act("kesh", (5, 3), "Cut")
        self.game.settle()
        self.game.end_turn()
        self.assertEqual({who: self.game.unit(who).health for who in OURS}, before)
        near = [abs(x - 5) + abs(y - 2) for x, y in (self.game.unit(who).at for who in FIRST)]
        self.assertIn(1, near)
        self.assertEqual(self.tiles("BAIT"), set(), "eaten")
        self.assertEqual(self.game.terrain(5, 2), self.game.terrain(6, 5), "open ground now")

    def test_b75_without_bait_they_attack(self) -> None:
        self.game.stand("pit_hound", (6, 4))
        self.game.set_state("pit_hound", "held", 0)
        before = sum(self.game.unit(who).health for who in OURS)
        self.game.pass_turn("hit")
        self.assertLess(sum(self.game.unit(who).health for who in OURS), before)

    def test_b75_bait_that_nobody_reaches_stays(self) -> None:
        self.game.act("kesh", (5, 3), "Cut")
        self.game.settle()
        self.game.end_turn()
        self.assertEqual(self.tiles("BAIT"), {(5, 2)})
        self.game.act("lord", self.game.unit("lord").at)
        self.game.power_cycle()
        self.game.leave_title()
        self.game.wait_for_turn()
        self.assertEqual(self.tiles("BAIT"), {(5, 2)}, "after switching off, too")


if __name__ == "__main__":
    unittest.main()
