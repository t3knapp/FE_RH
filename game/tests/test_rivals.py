"""What rivals choose, in the real game: B79 and the rival half of B16."""

import unittest
from collections.abc import Iterable

from fighting import FIGHTER, MOST
from test_twins import job

from game import UNIT, Game, constant, symbol

ACTED = 0x400  # the game's own mark on a rival who had their go this turn
RIVALS = ("captain", "rival", "rival_brute", "rival_archer", "rival_blade")
OURS = ("lord", "orsa", "kesh", "wick")
OFF_BALANCE, BRACED, HELD = 0, 1, 4  # places in struct Fighter
SPEED = 0x16
PLACE = {"health": 0x13, "defense": 0x17}

Tile = tuple[int, int]


def between(a: Tile, b: Tile) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


class Rivals(unittest.TestCase):
    def fight(self, **places: Tile) -> Game:
        """The first fight with only these people in it, standing here. All are hard to fell, and ours easy to hit."""
        game = Game.start("first")
        self.addCleanup(game.close)
        for who in (*RIVALS, *OURS):
            address = game.unit_address(who)
            if who not in places:
                game.write(address + 0x0C, b"\x05\0\0\0")  # down and gone
                continue
            game.write(address + 0x10, bytes(places[who]))
            game.write(address + 0x12, b"\x3c\x3c")
            if who in OURS:
                game.write(address + SPEED, b"\0")
        self.redraw_places(game)
        return game

    def redraw_places(self, game: Game) -> None:
        """The game keeps a map of who stands where, and only makes it again when someone acts."""
        rows = game.u32(symbol("gBmMapUnit"))
        for y in range(10):
            row = bytes(next((u.slot for u in game.units() if u.alive and u.at == (x, y)), 0) for x in range(15))
            game.write(game.u32(rows + 4 * y), row)

    def mark(self, game: Game, tiles: Iterable[Tile]) -> None:
        rows = [0] * 24
        for x, y in tiles:
            rows[y] |= 1 << x
        game.write(game.place("gMarkedRows"), b"".join(row.to_bytes(4, "little") for row in rows))

    def fighter(self, game: Game, who: str) -> int:
        """Where our own notes on someone are."""
        slot = game.unit(who).slot
        return game.place("gFighters") + FIGHTER * ((slot & 0x3F) - 1 + (MOST if slot > 0x80 else 0))

    def hurt(self, game: Game, who: str) -> int:
        unit = game.unit(who)
        return unit.max_health - unit.health

    def standing(self, game: Game) -> set[str]:
        people = {unit.person for unit in game.units() if unit.alive}
        return {who for who in (*RIVALS, *OURS) if constant(f"PID_{who.upper()}") in people}

    def watch(self, game: Game) -> list[tuple[str, dict[str, int]]]:
        """Ends our turn. Who acted, in order, and what each did to our people's health."""
        game.point(*game._empty_spot())
        game.press("A", 40)
        game.choose("End")
        array = symbol("gUnitArrayRed")
        slots = {who: game.unit(who).slot - 0x81 for who in RIVALS if game.unit(who).alive}
        ours = [who for who in OURS if game.unit(who).alive]
        order: list[str] = []
        health = [{who: game.unit(who).health for who in ours}]
        for _ in range(3000):
            game.wait(3)
            if game.side == 0 and order:
                break
            for who, slot in slots.items():
                state = int.from_bytes(game.read(array + slot * UNIT + 12, 4), "little")
                if state & ACTED and who not in order:
                    order.append(who)
                    health.append({w: game.unit(w).health for w in ours})
        game.wait_for_turn()
        health.append({who: game.unit(who).health for who in ours})
        return [
            (who, {w: health[i + 1][w] - health[i + 2][w] for w in ours if health[i + 1][w] != health[i + 2][w]})
            for i, who in enumerate(order)
        ]


class MarkedTiles(Rivals):
    def test_b16_a_rival_with_nobody_in_reach_leaves_a_marked_tile(self) -> None:
        game = self.fight(lord=(1, 1), rival=(12, 8))
        marked = {(x, y) for x in range(9, 14) for y in range(6, 9)} - {(13, 6)}  # the only way out leads back
        self.mark(game, marked)
        game.end_turn()
        self.assertNotIn(game.unit("rival").at, marked)

    def test_b16_a_rival_on_the_way_does_not_stop_on_a_marked_tile(self) -> None:
        game = self.fight(lord=(1, 1), rival=(13, 1))
        marked = {(x, y) for x in range(8, 11) for y in range(1, 9)}
        self.mark(game, marked)
        game.end_turn()
        at = game.unit("rival").at
        self.assertNotIn(at, marked)
        self.assertLess(at[0], 13, "they should still come closer")

    def test_b16_a_rival_attacks_from_a_tile_without_a_mark(self) -> None:
        game = self.fight(lord=(3, 5), rival=(4, 5))
        marked = {(4, 5), (3, 4), (3, 6)}
        self.mark(game, marked)
        game.end_turn()
        self.assertEqual(game.unit("rival").at, (2, 5))
        self.assertGreater(self.hurt(game, "lord"), 0)

    def test_b16_a_rival_stays_when_it_is_their_only_way_to_attack(self) -> None:
        game = self.fight(lord=(1, 1), rival=(2, 1))
        self.mark(game, {(2, 1), (1, 2)})
        game.write(game.unit_address("rival") + 0x14, b"\x14")  # strong enough for it to be worth the floor's harm
        game.end_turn()
        self.assertIn(game.unit("rival").at, {(2, 1), (1, 2)})
        self.assertGreater(self.hurt(game, "lord"), 0)

    def test_b16_a_rival_goes_for_someone_else_rather_than_stand_on_a_mark(self) -> None:
        game = self.fight(lord=(1, 1), wick=(5, 5), rival=(3, 3))
        game.write(game.unit_address("lord") + 0x13, b"\x01")  # one hit would win the bout
        self.mark(game, {(2, 1), (1, 2)})
        game.end_turn()
        self.assertGreater(self.hurt(game, "wick"), 0)

    def test_b16_a_rival_without_a_weapon_leaves_too(self) -> None:
        game = self.fight(lord=(1, 1), rival_archer=(9, 7))
        marked = {(x, y) for x in range(1, 10) for y in range(1, 9)} - {(1, 1)}
        self.mark(game, marked)
        game.write(game.unit_address("rival_archer") + 30, b"\0\0")
        game.end_turn()
        self.assertNotIn(game.unit("rival_archer").at, marked)

    def test_b16_a_held_rival_stays_on_a_marked_tile(self) -> None:
        for lord, reached in (((1, 1), False), ((11, 8), True)):
            with self.subTest(reached=reached):
                game = self.fight(lord=lord, rival=(12, 8))
                self.mark(game, {(12, 8)})
                game.write(self.fighter(game, "rival") + HELD, b"\x01")
                game.end_turn()
                self.assertEqual(game.unit("rival").at, (12, 8))
                self.assertEqual(self.hurt(game, "lord") > 0, reached)


class TheFloorsPrice(Rivals):
    """Every tile beside ours is marked. A pillar does 12."""

    def beside(self, ours: str = "lord", **target: int) -> Game:
        places = {"lord": (13, 8), ours: (1, 1)}
        game = self.fight(rival=(4, 2), **places)
        self.mark(game, {(2, 1), (1, 2)})
        for what, value in target.items():
            game.write(game.unit_address(ours) + PLACE[what], bytes([value]))
        return game

    def test_b16_a_scratch_is_not_worth_what_the_floor_does(self) -> None:
        game = self.beside(defense=30)
        game.end_turn()
        self.assertNotIn(game.unit("rival").at, {(2, 1), (1, 2)})

    def test_b16_nobody_dies_for_a_hit_on_just_anyone(self) -> None:
        game = self.beside("orsa", health=1)
        game.write(game.unit_address("rival") + PLACE["health"], b"\x0c")
        game.end_turn()
        self.assertIn("orsa", self.standing(game))
        self.assertEqual(game.unit("rival").health, 12)

    def test_b16_but_they_do_to_bring_down_the_noble(self) -> None:
        game = self.beside(health=1)
        game.write(game.unit_address("rival") + PLACE["health"], b"\x0c")
        game.write(self.fighter(game, "lord") + OFF_BALANCE, b"\x01")  # so they can't miss
        self.assertTrue(self.is_lost(game))

    def test_b16_whoever_is_held_there_strikes_all_the_same(self) -> None:
        game = self.fight(lord=(1, 1), rival=(2, 1), captain=(13, 8))  # the captain goes on with the bout
        self.mark(game, {(2, 1), (1, 2)})
        game.write(game.unit_address("rival") + PLACE["health"], b"\x0c")
        game.write(self.fighter(game, "rival") + HELD, b"\x01")
        game.write(self.fighter(game, "lord") + OFF_BALANCE, b"\x01")
        game.end_turn()
        self.assertGreater(self.hurt(game, "lord"), 0)

    def is_lost(self, game: Game) -> bool:
        """Ends our turn. Whether the rivals win before the next."""
        game.point(*game._empty_spot())
        game.press("A", 40)
        game.choose("End")
        for _ in range(400):
            if game.message == "BOUT_LOST" or game.turn != 1:
                break
            game.wait(5)
        return game.message == "BOUT_LOST"


class Criticals(Rivals):
    def test_b166_a_rival_keeps_away_from_the_one_whose_critical_would_end_them(self) -> None:
        """Two fighters alike and equally near, one with a killer's sword."""
        for deadly, other in (("kesh", "wick"), ("wick", "kesh")):
            with self.subTest(deadly):
                game = self.fight(lord=(1, 8), kesh=(3, 3), wick=(3, 6), captain=(6, 5), rival=(13, 1))
                for who in ("kesh", "wick"):
                    at = game.unit_address(who)
                    game.write(at + 0x14, bytes([5, 0, 0, 0, 0, 0]))  # strength, skill, speed, defense and so on
                    edge = "ITEM_SWORD_KILLER" if who == deadly else "ITEM_SWORD_STEEL"
                    game.write(at + 30, bytes([constant(edge), 20]).ljust(10, b"\0"))
                captain = game.unit_address("captain")
                game.write(captain + 0x15, b"\x14\0\0")  # sure to hit, easy to hit, nothing in the way
                game.write(captain + PLACE["health"], b"\x14")
                game.end_turn()
                self.assertEqual((self.hurt(game, deadly), self.hurt(game, other) > 0), (0, True))


class Plans(Rivals):
    def test_b79_the_teams_start_within_reach_of_each_other(self) -> None:
        with Game.start("first") as game:
            game.walk("kesh", 9, 2)
            self.assertIn("Attack", game.menu())
        with Game.start("first") as game:
            game.end_turn()  # they may miss, but someone should have come close enough to try
            ours, theirs = [u.at for u in game.units("blue")], [u.at for u in game.units("red")]
            self.assertEqual(min(between(a, b) for a in ours for b in theirs), 1)

    def test_b79_every_rival_acts_once_before_our_next_turn(self) -> None:
        game = self.fight(
            lord=(4, 4), orsa=(4, 6), captain=(10, 4), rival=(9, 5), rival_brute=(9, 3), rival_archer=(11, 3)
        )
        done = self.watch(game)
        self.assertEqual(sorted(who for who, _ in done), ["captain", "rival", "rival_archer", "rival_brute"])
        self.assertEqual(game.turn, 2)

    def test_b79_rivals_take_the_one_they_can_fell(self) -> None:
        game = self.fight(lord=(3, 4), wick=(3, 6), captain=(6, 5))
        game.write(game.unit_address("wick") + 0x13, b"\x02")
        game.end_turn()
        self.assertFalse(game.unit("wick").alive)

    def test_b79_an_archer_shoots_from_where_nobody_hits_back(self) -> None:
        game = self.fight(lord=(4, 4), rival_archer=(5, 4))
        game.end_turn()
        self.assertEqual(between(game.unit("rival_archer").at, (4, 4)), 2)
        self.assertGreater(self.hurt(game, "lord"), 0)

    def test_b79_one_rival_sets_someone_up_and_the_next_finishes_them(self) -> None:
        """Only the lance beats Kesh's sword, so it goes first, and the captain hits the one it unbalanced."""
        game = self.fight(kesh=(3, 5), lord=(1, 1), captain=(6, 5), rival=(7, 6))
        done = self.watch(game)
        self.assertEqual([who for who, _ in done], ["rival", "captain"])
        self.assertTrue(all(set(harm) == {"kesh"} for _, harm in done), done)

    def test_b79_a_rival_picks_the_one_who_is_off_balance(self) -> None:
        for off in ("wick", "kesh"):
            with self.subTest(off):
                game = self.fight(lord=(1, 1), kesh=(3, 3), wick=(3, 6), captain=(6, 5))
                game.write(self.fighter(game, off) + OFF_BALANCE, b"\x01")
                game.end_turn()
                self.assertGreater(self.hurt(game, off), 0)

    def test_b79_rivals_catch_someone_between_them(self) -> None:
        """Two swords against a sword. Neither beats it, but one on each side does."""
        game = self.fight(kesh=(4, 5), lord=(1, 1), captain=(5, 5), rival_blade=(6, 6))
        game.write(self.fighter(game, "captain") + HELD, b"\x01")
        done = self.watch(game)
        self.assertEqual([who for who, _ in done], ["rival_blade", "captain"])
        self.assertEqual(game.unit("rival_blade").at, (3, 5))

    def test_b79_a_set_up_does_not_take_the_only_tile_the_next_one_needs(self) -> None:
        game = self.fight(lord=(1, 1), rival_brute=(4, 1), rival=(5, 1))
        self.mark(game, {(1, 2)})
        game.write(game.unit_address("rival_brute") + 0x14, b"\x0a")  # strong enough to be the one who should have it
        game.end_turn()
        self.assertEqual(game.unit("rival_brute").at, (2, 1))

    def test_b84_a_rival_with_nobody_in_reach_braces(self) -> None:
        game = self.fight(lord=(1, 1), rival=(13, 8))
        game.end_turn()
        self.assertEqual(game.read(self.fighter(game, "rival") + BRACED, 1), b"\x01")


if __name__ == "__main__":
    unittest.main()


class Archers(Rivals):
    def test_b79_an_archer_does_not_stop_beside_us_for_nothing(self) -> None:
        """Two tiles from the noble are as good as any others, but Orsa stands next to some of them."""
        game = self.fight(rival_archer=(9, 4), lord=(5, 4), orsa=(7, 3))
        self.watch(game)
        at = game.unit("rival_archer").at
        self.assertGreater(self.hurt(game, "lord") + self.hurt(game, "orsa"), 0)
        self.assertGreater(min(between(at, game.unit(who).at) for who in ("lord", "orsa")), 1)

    def test_b79_nor_when_they_only_walk(self) -> None:
        game = self.fight(rival_archer=(9, 4), lord=(8, 2), orsa=(9, 2))
        slot = game.unit("rival_archer").slot
        game.write(symbol("gUnitArrayRed") + (slot - 0x81) * UNIT + 30, bytes(2))  # nothing to shoot with
        self.watch(game)
        self.assertGreater(min(between(game.unit("rival_archer").at, game.unit(w).at) for w in ("lord", "orsa")), 1)


class FirstTurn(Rivals):
    def reach_of(self, game, who: str) -> int:
        unit = game.unit(who)
        return game.read(game.u32(game.unit_address(who) + 4) + 0x12, 1)[0] + 1 if unit else 0

    def test_b79_whoever_reaches_nobody_keeps_out_of_our_reach(self) -> None:
        game = self.fight(lord=(3, 8), rival=(13, 8))
        reach = self.reach_of(game, "lord")
        game.end_turn()
        self.assertGreater(between(game.unit("rival").at, (3, 8)), reach)
        self.assertLess(game.unit("rival").at[0], 13, "as near as that lets them")

    def test_b79_out_of_reach_of_everything_we_carry(self) -> None:
        game = self.fight(orsa=(3, 8), lord=(1, 1), rival=(13, 8))
        two = bytes([constant("ITEM_AXE_STEEL"), 30, constant("ITEM_AXE_HANDAXE"), 20])
        game.write(game.unit_address("orsa") + 30, two.ljust(10, b"\0"))
        reach = self.reach_of(game, "orsa") + 1
        game.end_turn()
        self.assertGreater(between(game.unit("rival").at, (3, 8)), reach)

    def test_b79_a_healer_with_nobody_to_heal_holds_back_too(self) -> None:
        game = self.fight(lord=(3, 8), rival=(13, 7), rival_brute=(12, 8))
        healer = game.unit_address("rival_brute")
        table = symbol("gClassData") + (job("Surgeon") - 1) * 84
        game.write(healer + 4, table.to_bytes(4, "little"))
        game.write(healer + 0x28, game.read(table + 0x2C, 8))
        game.write(healer + 30, bytes([constant("ITEM_STAFF_HEAL"), 30]).ljust(10, b"\0"))
        reach = self.reach_of(game, "lord")
        game.end_turn()
        self.assertGreater(between(game.unit("rival_brute").at, (3, 8)), reach)

    def test_b79_only_on_the_first_turn(self) -> None:
        game = self.fight(lord=(3, 8), rival=(13, 8))
        reach = self.reach_of(game, "lord")
        game.end_turn()
        game.write(game.unit_address("rival") + 0x10, bytes((13, 8)))
        self.redraw_places(game)
        game.end_turn()
        self.assertLessEqual(between(game.unit("rival").at, (3, 8)), reach)
