"""What only shows once the pieces of wave 4 are in one game: moving floors under each of the houses."""

import unittest

from keeping import BeastFight
from test_moving import Moving, ring

from game import HOUSES, symbol

HOUSE = 7  # in struct Run
OUT = 0x9  # hidden, not on the sand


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


if __name__ == "__main__":
    unittest.main()
