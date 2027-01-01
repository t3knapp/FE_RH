"""The Favorite on the Big Stage, in the real game: B77. The fight is in tables/bosses.toml."""

import struct
import unittest
from typing import cast

from fighting import Fight
from seeing import sprites

from game import Game, constant, symbol


def plates(game: Game) -> list[tuple[int, int, int, int, int]]:
    """The roar, and the Favorite's"""
    return [one for one in sprites(game) if one[0] in (104, 136) and one[1] < 4 and (one[2], one[4]) in PLATES]


PLATES = ((0x148, 11), (0x5E, 0))  # the first tile, and the set of colors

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

    def test_b165_picking_something_up_first_costs_neither_walk(self) -> None:
        self.begin("lord", "favorite")
        self.game.stand("lord", (1, 8))
        self.game.stand("favorite", (13, 1))
        self.free("favorite")
        self.theirs = 4
        lance, gift = constant("ITEM_LANCE_IRON"), 1
        self.game.write(self.game.place("gSand"), bytes([lance, 10, 13, 1, gift, 0]))
        self.game.end_turn()
        self.assertIn((lance, 10), self.game.unit("favorite").items)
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


class Marks(unittest.TestCase):
    """What a turn from now holds is on the sand: B16"""

    def frame(self, game) -> set[tuple[int, int]]:
        """The upper left corner of whatever has four corners around it, in tiles"""
        sprites = [struct.unpack_from("<3H", game.read(0x07000000, 1024), i * 8) for i in range(128)]
        found: dict[int, set[tuple[int, int, int]]] = {}
        for y, x, look in sprites:
            if y & 0x300 != 0x200 and x >> 14 == 0 and y >> 14 == 0:
                found.setdefault(look, set()).add((x >> 12 & 3, x & 0x1FF, y & 0xFF))
        for corners in found.values():
            if {flip for flip, _, _ in corners} == {0, 1, 2, 3} and len(corners) == 4:
                places = {(x // 16, y // 16) for _, x, y in corners}
                if len(places) == 4 and max(x for x, _ in places) - min(x for x, _ in places) > 1:  # not the hand's
                    return places
        return set()


class LightNext(Stage, Marks):
    def test_b77_where_the_light_goes_next_is_marked(self) -> None:
        self.begin("lord", "rival")
        self.game.stand("lord", (1, 8))
        self.game.stand("rival", (13, 8))
        self.game.wait(20)
        self.assertEqual(self.frame(self.game), {(8, 5), (10, 5), (8, 7), (10, 7)})
        self.game.point(10, 7)
        self.game.wait(40)
        self.assertEqual(self.game.message, "GROUND_LIGHT_NEXT")
        self.game.screenshot("fixes4_light_next")

    def test_b77_the_light_says_that_it_pays(self) -> None:
        for ours, theirs, attacked, says in (
            ((7, 3), (13, 8), 1, "LIGHT_PAYS_US"),
            ((7, 3), (13, 8), 0, "LIGHT_PAYS_NOT"),
            ((1, 8), (7, 4), 1, "LIGHT_PAYS_THEM"),
        ):
            with self.subTest(says):
                game = self.begin("lord", "rival")
                game.stand("lord", ours)
                game.stand("rival", theirs)
                game.write(game.place("gCrowd"), bytes([5, attacked]))
                game.point(*game._empty_spot())
                game.press("A", 40)
                game.choose("End")
                said = set()
                for _ in range(150):
                    said.add(game.message)
                    if game.message == says:
                        game.wait(30)
                        game.screenshot(f"fixes4_{says.lower()}")
                        break
                    game.wait(4)
                self.assertIn(says, said)


class BigStage(Stage):
    def test_b77_their_roar_is_not_drawn_into_a_face(self) -> None:
        for command in ("Attack", "Item"):
            for at, next_to in (((12, 5), (13, 5)), ((3, 5), (2, 5))):
                with self.subTest(command=command, at=at):
                    game = self.begin("orsa", "lord", "favorite")
                    game.stand("orsa", at)
                    game.stand("favorite", next_to)
                    game.walk("orsa", *at)
                    self.assertTrue(plates(game))
                    game.choose(command)
                    game.wait(30)
                    game.screenshot(f"fixes5_{command}_{at[0]}")
                    self.assertEqual(plates(game), [])
                    game.close()

    def test_b77_their_roar_never_goes_where_faces_are_kept(self) -> None:
        game = self.begin("orsa", "lord", "favorite")
        game.stand("orsa", (6, 6))
        game.wait(20)
        self.assertTrue(all(tile < 0x200 for _, _, tile, _, _ in plates(game)))
        self.assertEqual({x for x, *_ in plates(game)}, {104, 136})

    def test_b6_nobody_on_the_top_row_covers_the_roar(self) -> None:
        for x in (6, 7, 8, 9):
            with self.subTest(x):
                game = self.begin("orsa", "lord", "favorite")
                game.stand("orsa", (x, 1))
                game.point(x, 1)
                game.wait(20)
                self.see_plates(f"hover_{x}")
                game.press("A", 40)
                self.see_plates(f"picked_{x}")
                game.press("A", 40)
                self.see_plates(f"menu_{x}")
                game.close()

    def see_plates(self, name: str) -> None:
        """Nothing in front of either, and nothing see-through on them: on the real screen that lets others shine
        through."""
        game = self.game
        game.screenshot(f"fixes5_top_{name}")
        drawn = sprites(game)
        for left, wide in ((104, 32), (136, 16)):
            mine = min(
                (layer, i) for i, (x, y, tile, layer, _) in enumerate(drawn) if x == left and y < 4 and tile >= 0x18
            )
            for i, (x, y, tile, layer, colors) in enumerate(drawn):
                if (layer, i) < mine and y < 16 and left - 8 < x < left + wide and (x, y) != (left, drawn[mine[1]][1]):
                    self.fail(f"{(x, y, hex(tile), layer, colors)} is in front of the one at {left}")

    def test_b80_the_favorites_whole_name_is_in_the_forecast(self) -> None:
        game = self.begin("orsa", "lord", "favorite")
        for who, name in (("favorite", b"Favorite"), ("orsa", b"Orsa")):
            words = game.call("Forecast_NameOf", game.unit_address(who))
            self.assertEqual(game.read(words, 10).split(b"\0")[0], name)
        game.stand("orsa", (12, 5))
        game.stand("favorite", (13, 5))
        game.aim("orsa", (12, 5), "favorite")
        game.screenshot("fixes5_favorites_name")
