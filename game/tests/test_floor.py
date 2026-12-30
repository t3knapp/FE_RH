"""The Colonnade's pillars and the Trapper's traps, in the real game: B16, B17 and the traps in B91.

Pillars stand at (6, 3), (8, 3), (7, 4), (7, 5), (6, 7) and (8, 7). So (7, 3) has one way out, over (7, 2).
"""

import struct
import unittest

from fighting import Fight

from game import TITLE, Unit, constant, symbol

ALL_PILLARS = {(6, 3), (8, 3), (7, 4), (7, 5), (6, 7), (8, 7)}
RIVALS = ("captain", "rival", "rival_brute", "rival_blade", "rival_archer")
FRIENDS = ("lord", "orsa", "kesh", "wick")
FIRST_ROW = {(6, 3), (7, 3), (8, 3), (9, 3), (10, 3)}  # what the pillar at (6, 3) changes when it goes right
WALL, RUBBLE = 0x1A, 0x1C
SEED_COLONNADE = 1  # the first bout of this run is in the Colonnade


class Floor(unittest.TestCase):
    def setUp(self) -> None:
        game = Fight.start("first")
        assert isinstance(game, Fight)
        self.game = game
        self.addCleanup(self.game.close)
        self.game.is_captain("captain", False)

    # ---------------------------------------------------------------- setting the scene

    def only(self, *names: str) -> None:
        """Everyone else is out of the fight."""
        self.game.remove(*(who for who in (*RIVALS, *FRIENDS) if who not in names))

    def hold(self, who: str) -> None:
        self.game.set_state(who, "held")

    def is_held(self, who: str) -> bool:
        return self.game.state(who, "held") > 0

    # ---------------------------------------------------------------- looking and playing

    def marked(self) -> set[tuple[int, int]]:
        place = self.game.place("gMarkedRows")
        rows = [self.game.u32(place + 4 * y) for y in range(10)]
        return {(x, y) for y in range(10) for x in range(15) if rows[y] >> x & 1}

    def ground(self, kind: int) -> set[tuple[int, int]]:
        return {(x, y) for y in range(10) for x in range(15) if self.game.terrain(x, y) == kind}

    def drawn(self, tile: str) -> set[tuple[int, int]]:
        rows = self.game.u32(symbol("gBmMapBaseTiles"))
        tiles = [self.game.read(self.game.u32(rows + 4 * y), 30) for y in range(10)]
        wanted = constant(tile).to_bytes(2, "little")
        return {(x, y) for y in range(10) for x in range(15) if tiles[y][2 * x : 2 * x + 2] == wanted}

    def push(self, who: str, stand: tuple[int, int]) -> None:
        self.game.walk(who, *stand)
        self.game.choose("Push")
        self.game.press("A", 40)

    def lift(self, who: str, whom: str) -> None:
        """Carry someone, as the original's Rescue leaves the two. Our menus don't have it."""
        game = self.game
        rows = game.u32(symbol("gBmMapUnit"))
        x, y = game.unit(whom).at
        game.write(game.u32(rows + 4 * y) + x, b"\0")
        for one, other, state in ((who, whom, 0x10), (whom, who, 0x21)):
            address = game.unit_address(one)
            game.write(address + 0x0C, struct.pack("<I", game.unit(one).state | state))
            game.write(address + 0x1B, bytes([game.unit(other).slot]))
        game.write(game.unit_address(whom) + 0x10, bytes(game.unit(who).at))

    def hide(self, trap: str, at: tuple[int, int]) -> None:
        """With a Trapper's menu open."""
        self.game.choose("Trap")
        self.game.choose(trap)
        self.game.point(*at)
        self.game.press("A", 40)

    def here(self, who: str) -> Unit | None:
        """Someone, or nobody if they fell. A fallen rival leaves nothing behind."""
        number = constant(f"PID_{who.upper()}")
        return next((u for u in self.game.units() if u.person == number and u.alive), None)

    def run_to_the_end(self) -> list[str]:
        """Let the turn pass and the bout end. Says which closing words came up."""
        self.game.point(*self.game._empty_spot())
        self.game.press("A", 40)
        self.game.choose("End")
        said: list[str] = []
        for _ in range(150):
            self.game.press("A", 12)
            if self.game.message.startswith("BOUT_") and self.game.message not in said:
                said.append(self.game.message)
            if not self.game.map_is_up():
                return said
        self.game.screenshot("never_ended")
        raise AssertionError(f"the bout never ended. It said {said}")


class Pillars(Floor):
    def test_b16_a_pushed_pillar_is_striped_first_and_falls_after_the_rivals(self) -> None:
        self.only("lord", "orsa", "captain")
        self.game.stand("captain", (13, 8))
        self.push("lord", (5, 3))
        self.assertEqual(self.marked(), FIRST_ROW, "it lands on two tiles, and takes the next pillar with it")
        self.assertEqual(self.ground(RUBBLE), set(), "nothing falls before the rivals have moved")
        self.assertTrue(self.game.unit("lord").state & 2, "pushing takes the whole turn")
        self.game.end_turn()
        self.assertEqual(self.ground(RUBBLE), FIRST_ROW)
        self.assertEqual(self.marked(), set())
        self.assertEqual(self.drawn("TILE_RUBBLE"), FIRST_ROW, "no stripes are left on the screen")

    def test_b16_a_wall_stops_a_pillar(self) -> None:
        self.only("lord", "captain")
        self.game.stand("captain", (13, 1))
        self.game.stand("lord", (6, 5))
        self.push("lord", (6, 6))
        self.assertEqual(self.marked(), {(6, 7), (6, 8)})

    def test_b16_whoever_stays_under_it_takes_the_damage_on_either_side(self) -> None:
        self.only("lord", "orsa", "kesh", "captain", "rival")
        self.game.stand("captain", (10, 3))
        self.hold("captain")
        self.game.stand("rival", (13, 8))
        self.hold("rival")
        self.game.stand("orsa", (7, 3))
        self.push("kesh", (5, 3))
        before = self.game.unit("orsa").health, self.game.unit("captain").health, self.game.unit("rival").health
        self.game.end_turn()
        after = self.game.unit("orsa").health, self.game.unit("captain").health, self.game.unit("rival").health
        damage = constant("PILLAR_DAMAGE")
        self.assertEqual(after, (before[0] - damage, before[1] - damage, before[2]))

    def test_b16_a_pillar_can_finish_the_last_rival(self) -> None:
        self.only("lord", "kesh", "captain")
        self.game.stand("captain", (10, 3))
        self.hold("captain")
        self.game.set("captain", health=5)
        self.push("kesh", (5, 3))
        self.assertEqual(self.run_to_the_end(), ["BOUT_WON"])

    def test_b16_when_both_sides_fall_at_once_the_bout_is_lost_and_ends_once(self) -> None:
        self.only("lord", "kesh", "captain")
        self.game.stand("captain", (10, 3))
        self.hold("captain")
        self.game.set("captain", health=5)
        self.game.stand("lord", (7, 3))
        self.game.set("lord", health=5)
        self.push("kesh", (5, 3))
        self.assertEqual(self.run_to_the_end(), ["BOUT_LOST"])
        # A road whose first bout is in the Colonnade again: the other arenas may have marks from their first turn.
        self.game.write(self.game.place("gWantedRun"), struct.pack("<I4B", SEED_COLONNADE, 0, 0, 0, 0))
        self.game.leave_title()
        self.game.wait_for_turn()
        self.assertLessEqual(ALL_PILLARS, self.ground(WALL))
        self.assertEqual(self.game.u32(self.game.place("gRecord")), 2, "Start should begin a new run")
        self.assertEqual(self.ground(RUBBLE), set(), "the new arena is whole")
        seed, _, _, stop = struct.unpack("<I3B", self.game.read(self.game.place("gRun"), 7))
        with Fight() as fresh:
            marked = self.marked()  # the Lion's Chain has some from the start
            fresh.wait(TITLE)
            fresh.start_run(seed, "READY", 0, stop)
            fresh.wait_for_turn()
            self.game = fresh
            self.assertEqual(marked, self.marked(), "as if nothing had been before")

    def test_b16_everyone_falling_at_once_ends_the_bout_too(self) -> None:
        self.only("lord", "captain")
        self.game.stand("captain", (10, 3))
        self.hold("captain")
        self.game.set("captain", health=5)
        self.push("lord", (5, 3))
        self.game.stand("lord", (7, 3))
        self.game.set("lord", health=5)
        self.assertEqual(self.run_to_the_end(), ["BOUT_LOST"])

    def test_b16_a_leaning_pillar_is_still_there_after_switching_off(self) -> None:
        self.only("lord", "captain")
        self.game.stand("captain", (13, 8))
        self.push("lord", (5, 3))
        self.game.power_cycle()
        self.game.leave_title()
        self.game.wait_for_turn()
        self.assertEqual(self.marked(), FIRST_ROW)
        self.game.end_turn()
        self.assertEqual(self.ground(RUBBLE), FIRST_ROW)
        self.game.power_cycle()
        self.game.leave_title()
        self.game.wait_for_turn()
        self.assertEqual(self.ground(RUBBLE), FIRST_ROW)

    def test_b16_a_leaning_pillar_can_not_be_pushed_again(self) -> None:
        self.only("lord", "orsa", "captain")
        self.game.stand("captain", (13, 8))
        self.push("lord", (5, 3))
        self.game.walk("orsa", 6, 2)
        self.assertNotIn("Push", self.game.menu())

    def test_b17_the_arena_can_be_crossed_when_everything_has_fallen(self) -> None:
        self.only("lord", "orsa", "kesh", "captain")
        self.game.stand("captain", (13, 8))
        self.hold("captain")
        self.game.stand("orsa", (6, 5))
        self.game.stand("kesh", (6, 6))
        self.push("lord", (5, 3))
        self.push("orsa", (6, 5))
        self.push("kesh", (5, 7))
        self.game.end_turn()
        inside = {(x, y) for x in range(1, 14) for y in range(1, 9)}
        blocked = inside & self.ground(WALL)
        self.assertLessEqual(blocked, ALL_PILLARS)
        self.assertEqual(blocked, {(7, 4)})
        self.game.walk("kesh", 6, 7)

    def rubble_in_the_first_row(self) -> None:
        self.only("lord", "orsa", "captain")
        self.game.stand("captain", (13, 8))
        self.hold("captain")
        self.push("orsa", (5, 3))
        self.game.end_turn()

    def test_b16_whoever_falls_lets_go_of_the_one_they_carry(self) -> None:
        self.only("lord", "orsa", "kesh", "captain")
        self.game.stand("captain", (13, 8))
        self.hold("captain")
        self.game.stand("lord", (7, 2))
        self.game.act("orsa", (7, 3))
        self.lift("orsa", "lord")
        self.assertTrue(self.game.unit("lord").state & 0x20, "carried")
        self.game.set("orsa", health=5)
        self.push("kesh", (5, 3))
        self.game.end_turn()
        self.assertIsNone(self.here("orsa"))
        lord = self.game.unit("lord")
        self.assertFalse(lord.state & 0x21, "neither hidden nor carried")
        self.game.walk("lord", *lord.at)

    def test_rubble_takes_two_steps_to_cross(self) -> None:
        self.rubble_in_the_first_row()
        self.game.stand("orsa", (1, 1))
        self.game.stand("lord", (5, 3))
        with self.assertRaises(AssertionError):
            self.game.walk("lord", 8, 3)  # three tiles away, and the noble has five steps
        self.game.press("B", 20)
        self.game.act("lord", (7, 3))
        self.assertEqual(self.game.unit("lord").at, (7, 3))

    def test_rubble_takes_three_off_every_hit(self) -> None:
        self.rubble_in_the_first_row()
        self.game.set("lord", power=20)
        self.game.set_state("captain", "braced", 0)  # rivals with nobody in reach brace, which would halve the hits
        damage = []
        for spot, stand in (((9, 3), (9, 2)), ((10, 2), (9, 2))):
            self.game.stand("captain", spot)
            self.game.stand("lord", (8, 2))
            ours, _ = self.game.aim("lord", stand, "captain")
            damage.append(ours.damage)
            for _ in range(4):
                self.game.press("B", 40)
        self.assertEqual(damage[1] - damage[0], 3)


class Traps(Floor):
    def setUp(self) -> None:
        super().setUp()
        self.only("lord", "wick", "kesh", "rival")
        self.game.stand("lord", (1, 8))
        self.game.stand("kesh", (1, 7))
        self.game.stand("rival", (7, 3))

    def test_b91_a_trapper_hides_a_trap_and_can_still_act(self) -> None:
        self.game.walk("wick", 5, 2)
        self.hide("Snare", (7, 2))
        menu = self.game.menu()
        self.assertIn("Wait", menu)
        self.assertNotIn("Trap", menu, "one a turn")
        self.assertFalse(self.game.unit("wick").state & 2)
        self.game.choose("Wait")
        self.game.wait(30)
        self.assertEqual(self.game.unit("wick").at, (5, 2))

    def test_b91_only_a_trapper_has_traps(self) -> None:
        self.game.walk("kesh", 2, 6)
        self.assertNotIn("Trap", self.game.menu())

    def test_b91_a_snare_stops_a_rival_for_this_turn_and_the_next(self) -> None:
        self.game.walk("wick", 5, 2)
        self.hide("Snare", (7, 2))
        self.game.choose("Wait")
        before = self.game.unit("rival").health
        self.game.end_turn()
        rival = self.game.unit("rival")
        self.assertEqual((rival.at, rival.health), ((7, 2), before - constant("SNARE_DAMAGE")))
        self.assertTrue(self.is_held("rival"))
        self.game.end_turn()
        self.assertEqual(self.game.unit("rival").at, (7, 2), "held")
        self.assertFalse(self.is_held("rival"))
        self.game.stand("wick", (2, 8))
        self.game.end_turn()
        self.assertNotEqual(self.game.unit("rival").at, (7, 2), "free again")

    def test_b91_a_snared_rival_still_strikes_whoever_is_beside_them(self) -> None:
        self.game.set("rival", skill=31)  # so that they hit
        self.game.stand("kesh", (7, 1))
        self.game.set("kesh", max_health=60, health=60, power=0, speed=0)  # and neither dies of it
        self.game.walk("wick", 5, 2)
        self.hide("Snare", (7, 2))
        self.game.choose("Wait")
        self.game.end_turn()
        self.assertEqual(self.game.unit("rival").at, (7, 2))
        self.assertLess(self.game.unit("kesh").health, 60)

    def test_b91_a_rival_who_was_stopped_still_acts_after_switching_off(self) -> None:
        self.game.set("rival", skill=31)
        self.game.stand("kesh", (7, 1))
        self.game.set("kesh", max_health=60, health=60, power=0, speed=0)
        self.game.walk("wick", 5, 2)
        self.hide("Snare", (7, 2))
        self.game.choose("Wait")
        self.game.point(*self.game._empty_spot())
        self.game.press("A", 40)
        self.game.choose("End")
        for _ in range(200):
            if self.is_held("rival"):
                break
            self.game.wait(2)
        self.game.wait(20)
        self.assertEqual(self.game.unit("kesh").health, 60, "not struck yet")
        self.game.power_cycle()
        self.game.leave_title()
        self.game.wait_for_turn()
        self.assertEqual(self.game.unit("rival").at, (7, 2))
        self.assertLess(self.game.unit("kesh").health, 60)

    def test_b91_a_rival_walks_into_a_trap_with_a_way_around_it(self) -> None:
        self.game.stand("rival", (11, 3))
        self.game.stand("wick", (9, 4))
        self.game.walk("wick", 9, 4)
        self.hide("Snare", (11, 5))
        self.game.choose("Wait")
        self.game.wait(30)
        self.game.stand("wick", (1, 1))
        self.game.stand("lord", (11, 8))
        self.game.end_turn()
        self.assertEqual(self.game.unit("rival").at, (11, 5))
        self.assertTrue(self.is_held("rival"))

    def test_b91_spikes_hurt_more_and_a_rival_walks_on(self) -> None:
        self.game.walk("wick", 5, 2)
        self.hide("Spikes", (7, 2))
        self.game.choose("Wait")
        self.game.stand("wick", (1, 6))  # too far for anyone to hit back
        self.game.write(symbol("gPlaySt") + 0x10, b"\2\0")  # on the first turn they'd keep their distance
        before = self.game.unit("rival").health
        self.game.end_turn()
        rival = self.game.unit("rival")
        self.assertEqual(rival.health, before - constant("SPIKES_DAMAGE"))
        self.assertFalse(self.is_held("rival"))
        steps = abs(rival.at[0] - 7) + abs(rival.at[1] - 2)
        self.assertEqual(steps, self.steps_of_the_rival() - 1, "they walk on, but not further than without it")

    def steps_of_the_rival(self) -> int:
        job = self.game.u32(self.game.unit_address("rival") + 4)
        return self.game.read(job + 0x12, 1)[0]

    def test_b91_a_trap_can_finish_the_last_rival(self) -> None:
        self.game.set("rival", health=9)
        self.game.walk("wick", 5, 2)
        self.hide("Spikes", (7, 2))
        self.game.choose("Wait")
        self.assertEqual(self.run_to_the_end(), ["BOUT_WON"])

    def test_b91_three_at_most_and_within_three_tiles(self) -> None:
        self.hold("rival")
        for spot in ((4, 7), (5, 7), (4, 8)):
            self.game.walk("wick", *self.game.unit("wick").at)
            self.hide("Snare", spot)
            self.game.choose("Wait")
            self.hold("rival")
            self.game.end_turn()
        self.game.walk("wick", *self.game.unit("wick").at)
        self.assertNotIn("Trap", self.game.menu())

    def test_b91_not_too_far_and_not_under_anything(self) -> None:
        self.game.walk("wick", 5, 3)
        self.game.choose("Trap")
        self.game.choose("Snare")
        for spot in ((9, 3), (6, 3), (7, 3), (5, 3), (5, 0)):  # too far, a pillar, a rival, Wick, the wall
            self.game.point(*spot)
            self.game.press("A", 30)
            self.assertEqual(self.game.find_proc("sProc_Menu"), 0, f"a trap at {spot}")
        self.game.point(5, 4)
        self.game.press("A", 40)
        self.assertIn("Wait", self.game.menu())

    def test_b91_backing_out_keeps_the_trap(self) -> None:
        self.game.walk("wick", 5, 2)
        self.game.choose("Trap")
        self.game.choose("Snare")
        self.game.press("B", 40)
        self.assertIn("Trap", self.game.menu())
        self.game.choose("Trap")
        self.game.press("B", 40)
        self.assertIn("Trap", self.game.menu())

    def test_b91_our_own_side_walks_over_traps(self) -> None:
        self.hold("rival")
        self.game.walk("wick", 4, 6)
        self.hide("Spikes", (2, 7))
        self.game.choose("Wait")
        self.game.wait(30)
        self.game.act("kesh", (2, 7))
        kesh = self.game.unit("kesh")
        self.assertEqual((kesh.at, kesh.health), ((2, 7), kesh.max_health))

    def test_b91_a_trap_is_still_there_after_switching_off(self) -> None:
        self.game.walk("wick", 5, 2)
        self.hide("Snare", (7, 2))
        self.game.choose("Wait")
        self.game.wait(60)
        self.game.power_cycle()
        self.game.leave_title()
        self.game.wait_for_turn()
        self.game.end_turn()
        self.assertEqual(self.game.unit("rival").at, (7, 2))
        self.assertTrue(self.is_held("rival"))

    def test_a_falling_pillar_buries_a_trap(self) -> None:
        self.game.stand("rival", (13, 8))
        self.hold("rival")
        self.game.stand("kesh", (4, 3))
        self.game.walk("wick", 5, 2)
        self.hide("Spikes", (7, 3))
        self.game.choose("Wait")
        self.game.wait(30)
        self.push("kesh", (5, 3))
        self.game.end_turn()
        self.assertEqual(self.ground(RUBBLE), FIRST_ROW)
        self.game.walk("wick", 5, 2)
        self.hide("Snare", (7, 3))
        self.assertIn("Wait", self.game.menu(), "there is room for a new one")


if __name__ == "__main__":
    unittest.main()
