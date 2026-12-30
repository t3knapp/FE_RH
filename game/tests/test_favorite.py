"""The Favorite on the Big Stage, in the real game: B77. The fight is in tables/bosses.toml."""

import unittest
from typing import cast

from fighting import Fight

from game import constant, symbol

OURS = ("lord", "orsa", "kesh", "wick")
RIVALS = ("favorite", "rival", "rival_brute", "rival_archer")
STATUES = {(6, 2), (8, 4), (6, 5), (8, 7)}
LIGHTS = [(7, 4), (9, 6), (5, 6), (4, 3), (9, 2), (10, 4)]  # the middle, by turn
STUCK = 99
Spots = set[tuple[int, int]]


class Stage(unittest.TestCase):
    def begin(self, *who: str) -> Fight:
        self.game = cast(Fight, Fight.start("favorite"))
        self.addCleanup(self.game.close)
        self.game.remove(*(one for one in (*OURS, *RIVALS) if one not in who))
        for one in who:
            if one in RIVALS:
                self.game.set_state(one, "held", STUCK)
        return self.game

    @property
    def theirs(self) -> int:
        return self.game.read(self.game.place("gFavorite") + 1, 1)[0]

    @theirs.setter
    def theirs(self, value: int) -> None:
        self.game.write(self.game.place("gFavorite") + 1, bytes([value]))

    @property
    def ours(self) -> int:
        return self.game.read(self.game.place("gCrowd"), 1)[0]

    def free(self, who: str) -> None:
        self.game.set_state(who, "held", 0)

    def tiles(self, *names: str) -> Spots:
        rows = self.game.u32(symbol("gBmMapBaseTiles"))
        wanted = {constant("TILE_" + name).to_bytes(2, "little") for name in names}
        found = set()
        for y in range(10):
            row = self.game.read(self.game.u32(rows + 4 * y), 30)
            found |= {(x, y) for x in range(15) if row[2 * x : 2 * x + 2] in wanted}
        return found


class Meter(Stage):
    def test_b77_three_at_first_and_one_more_each_turn(self) -> None:
        self.begin("lord", "rival")
        self.game.stand("rival", (13, 8))
        self.game.stand("lord", (1, 8))
        self.assertEqual(self.theirs, 3)
        self.game.end_turn()
        self.assertEqual(self.theirs, 4)
        self.game.screenshot("favorite_lights_up")
        self.game.end_turn()
        self.assertEqual(self.theirs, 5, "the Favorite is down, so nobody spends it")

    def test_b77_downing_one_of_theirs_takes_one(self) -> None:
        self.begin("lord", "favorite", "rival")
        self.game.stand("rival", (4, 7))
        self.game.set("rival", health=1)
        self.theirs = 4
        self.game.attack("lord", (3, 7), "rival", "hit")
        self.assertEqual(self.theirs, 3)

    def test_b77_downing_one_of_ours_and_a_critical_give_one_each(self) -> None:
        self.begin("lord", "wick", "favorite", "rival")
        self.game.stand("lord", (1, 1))
        self.game.stand("wick", (2, 8))
        self.game.stand("rival", (3, 8))
        self.game.set("wick", health=1)
        self.theirs = 0
        self.game.pass_turn("hit")
        self.assertEqual(self.theirs, 2, "one for the down, one for the new turn")
        self.game.stand("lord", (2, 8))
        self.game.set("lord", max_health=60, health=60)
        self.theirs = 0
        self.game.set_state("rival", "held", STUCK)
        self.game.pass_turn("crit")
        self.assertEqual(self.theirs, 2, "one for the critical, one for the new turn")

    def test_b77_after_switching_off_it_is_the_same(self) -> None:
        self.begin("lord", "rival")
        self.theirs = 2
        self.game.act("lord", (1, 5))
        self.game.settle()
        self.game.power_cycle()
        self.game.leave_title()
        self.game.wait_for_turn()
        self.assertEqual(self.theirs, 2)


class Twice(Stage):
    def ready(self, meter: int) -> None:
        self.begin("lord", "favorite")
        self.game.stand("lord", (1, 8))
        self.game.set("lord", max_health=60, health=60, speed=0, defense=0)
        self.game.set("favorite", speed=0)
        self.game.stand("favorite", (2, 8))
        self.theirs = meter

    def test_b77_at_four_the_favorite_attacks_twice_and_pays_three(self) -> None:
        self.ready(4)
        self.game.pass_turn("hit", "miss", "hit")
        once = 60 - self.game.unit("lord").health
        self.assertEqual(self.theirs, 2, "4 less 3, and one for the new turn")
        self.game.set("lord", health=60)
        self.game.set_state("favorite", "held", STUCK)
        self.theirs = 3
        self.game.pass_turn("hit", "miss")
        self.assertEqual(once, 2 * (60 - self.game.unit("lord").health))
        self.assertEqual(self.theirs, 4)

    def test_b77_they_walk_and_then_walk_again(self) -> None:
        self.begin("lord", "favorite")
        self.game.stand("lord", (1, 8))
        self.game.stand("favorite", (13, 1))
        self.free("favorite")
        self.theirs = 4
        self.game.end_turn()
        x, y = self.game.unit("favorite").at
        self.assertGreater(13 - x + y - 1, 6, "further than one walk goes")

    def test_b77_a_down_while_the_name_is_lit_cancels_it(self) -> None:
        self.begin("lord", "orsa", "favorite", "rival")
        self.game.stand("lord", (1, 8))
        self.game.set("lord", max_health=60, health=60, speed=0)
        self.game.stand("favorite", (2, 8))
        self.game.set("favorite", speed=0)
        self.game.stand("rival", (4, 2))
        self.game.set("rival", health=1)
        self.theirs = 4
        self.game.attack("orsa", (3, 2), "rival", "hit")
        self.assertEqual(self.theirs, 3)
        self.game.pass_turn("hit", "miss")
        self.assertEqual(self.theirs, 4, "nothing was spent")


class Statues(Stage):
    def test_b77_pulling_one_down_costs_them_one(self) -> None:
        self.begin("lord", "rival")
        self.assertEqual(self.tiles("STATUE"), STATUES)
        self.game.stand("lord", (5, 5))
        self.game.stand("rival", (8, 5))
        before = self.game.unit("rival").health
        self.theirs = 4
        self.game.walk("lord", 5, 5)
        self.game.choose("Push")
        self.game.press("A", 30)
        self.game.settle()
        self.assertEqual(self.theirs, 3)
        self.assertEqual(self.tiles("STATUE_MARKED"), {(6, 5)})
        self.game.screenshot("favorite_statue_leans")
        self.game.end_turn()
        self.assertEqual(self.game.unit("rival").health, before - constant("PILLAR_DAMAGE"))
        self.assertEqual(self.tiles("STATUE", "STATUE_MARKED"), STATUES - {(6, 5)})


class Spotlight(Stage):
    def lit(self) -> Spots:
        names = [f"{ground}_LIT{more}" for ground in ("SAND", "RUBBLE") for more in ("", "_SNARE", "_SPIKES")]
        names += [f"{ground}_LIT_MARKED{m}" for ground in ("SAND", "RUBBLE") for m in ("", "_SNARE", "_SPIKES")]
        return self.tiles(*names)

    def test_b77_it_moves_every_turn(self) -> None:
        self.begin("lord", "rival")
        self.game.stand("lord", (1, 8))
        self.game.stand("rival", (13, 8))
        self.game.screenshot("favorite")
        for a, b in LIGHTS:
            nine = {(x, y) for x in (a - 1, a, a + 1) for y in (b - 1, b, b + 1)}
            self.assertEqual(self.lit(), nine - STATUES, f"turn {self.game.turn}")
            self.game.end_turn()

    def test_b77_held_alone_it_pays(self) -> None:
        for ours, theirs, attacked, change in (
            ((7, 3), (13, 8), 1, (0, 1)),  # one for us, less the turn's one. Theirs is the new turn's
            ((7, 3), (13, 8), 0, (-2, 1)),  # nobody cheers for a team that won't fight
            ((1, 8), (7, 4), 1, (-1, 2)),
            ((7, 3), (7, 5), 1, (-1, 1)),
        ):
            with self.subTest(ours=ours, theirs=theirs, attacked=attacked):
                self.begin("lord", "rival")
                self.game.stand("lord", ours)
                self.game.stand("rival", theirs)
                self.game.set("lord", max_health=60, health=60)
                self.game.write(self.game.place("gCrowd"), bytes([5, attacked]))
                self.theirs = 2
                self.game.pass_turn("miss")
                self.assertEqual((self.ours - 5, self.theirs - 2), change)


if __name__ == "__main__":
    unittest.main()
