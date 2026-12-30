"""The Colonnade's pillars and the Trapper's traps, in the real game: B16, B17 and the traps in B91.

Pillars stand at (6, 3), (8, 3), (7, 4), (7, 5), (6, 7) and (8, 7). So (7, 3) has one way out, over (7, 2).
"""

import unittest

from game import DEAD, Game, Unit, constant, symbol

ALL_PILLARS = {(6, 3), (8, 3), (7, 4), (7, 5), (6, 7), (8, 7)}
RIVALS = ("captain", "rival", "rival_brute", "rival_blade", "rival_archer")
FRIENDS = ("lord", "orsa", "kesh", "wick")
FIRST_ROW = {(6, 3), (7, 3), (8, 3), (9, 3), (10, 3)}  # what the pillar at (6, 3) changes when it goes right
HELD = 4  # in struct Fighter
WALL, RUBBLE = 0x1A, 0x1C


class Floor(unittest.TestCase):
    def setUp(self) -> None:
        self.game = Game.start("first")
        self.addCleanup(self.game.close)

    # ---------------------------------------------------------------- setting the scene

    def on_map(self, at: tuple[int, int], slot: int) -> None:
        rows = self.game.u32(symbol("gBmMapUnit"))
        self.game.write(self.game.u32(rows + 4 * at[1]) + at[0], bytes([slot]))

    def put(self, who: str, at: tuple[int, int]) -> None:
        unit = self.game.unit(who)
        self.on_map(unit.at, 0)
        self.on_map(at, unit.slot)
        self.game.write(self.game.unit_address(who) + 0x10, bytes(at))

    def only(self, *names: str) -> None:
        """Everyone else is out of the fight."""
        for who in (*RIVALS, *FRIENDS):
            if who not in names:
                unit = self.game.unit(who)
                self.on_map(unit.at, 0)
                self.game.write(self.game.unit_address(who) + 0x0C, bytes([DEAD | 1]))

    def health(self, who: str, health: int) -> None:
        self.game.write(self.game.unit_address(who) + 0x13, bytes([health]))

    def held(self, who: str) -> int:
        """Where the game remembers that someone can't move."""
        slot = self.game.unit(who).slot
        return self.game.place("gFighters") + ((slot & 0x3F) - 1 + (16 if slot > 0x80 else 0)) * 8 + HELD

    def hold(self, who: str) -> None:
        self.game.write(self.held(who), b"\x01")

    def is_held(self, who: str) -> bool:
        return self.game.read(self.held(who), 1) != b"\0"

    # ---------------------------------------------------------------- looking and playing

    def marked(self) -> set[tuple[int, int]]:
        place = self.game.place("gMarkedRows")
        rows = [self.game.u32(place + 4 * y) for y in range(10)]
        return {(x, y) for y in range(10) for x in range(15) if rows[y] >> x & 1}

    def ground(self, kind: int) -> set[tuple[int, int]]:
        return {(x, y) for y in range(10) for x in range(15) if self.game.terrain(x, y) == kind}

    def push(self, who: str, stand: tuple[int, int]) -> None:
        self.game.walk(who, *stand)
        self.game.choose("Push")
        self.game.press("A", 40)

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
        self.game.point(1, 8)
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
        self.put("captain", (13, 8))
        self.push("lord", (5, 3))
        self.assertEqual(self.marked(), FIRST_ROW, "it lands on two tiles, and takes the next pillar with it")
        self.assertEqual(self.ground(RUBBLE), set(), "nothing falls before the rivals have moved")
        self.assertTrue(self.game.unit("lord").state & 2, "pushing takes the whole turn")
        self.game.end_turn()
        self.assertEqual(self.ground(RUBBLE), FIRST_ROW)
        self.assertEqual(self.marked(), set())

    def test_b16_a_wall_stops_a_pillar(self) -> None:
        self.only("lord", "captain")
        self.put("captain", (13, 1))
        self.put("lord", (6, 5))
        self.push("lord", (6, 6))
        self.assertEqual(self.marked(), {(6, 7), (6, 8)})

    def test_b16_whoever_stays_under_it_takes_the_damage_on_either_side(self) -> None:
        self.only("lord", "orsa", "kesh", "captain", "rival")
        self.put("captain", (10, 3))
        self.hold("captain")
        self.put("rival", (13, 8))
        self.hold("rival")
        self.put("orsa", (7, 3))
        self.push("kesh", (5, 3))
        before = self.game.unit("orsa").health, self.game.unit("captain").health, self.game.unit("rival").health
        self.game.end_turn()
        after = self.game.unit("orsa").health, self.game.unit("captain").health, self.game.unit("rival").health
        damage = constant("PILLAR_DAMAGE")
        self.assertEqual(after, (before[0] - damage, before[1] - damage, before[2]))

    def test_b16_a_pillar_can_finish_the_last_rival(self) -> None:
        self.only("lord", "kesh", "captain")
        self.put("captain", (10, 3))
        self.hold("captain")
        self.health("captain", 5)
        self.push("kesh", (5, 3))
        self.assertEqual(self.run_to_the_end(), ["BOUT_WON"])

    def test_b16_when_both_sides_fall_at_once_the_bout_is_lost_and_ends_once(self) -> None:
        self.only("lord", "kesh", "captain")
        self.put("captain", (10, 3))
        self.hold("captain")
        self.health("captain", 5)
        self.put("lord", (7, 3))
        self.health("lord", 5)
        self.push("kesh", (5, 3))
        self.assertEqual(self.run_to_the_end(), ["BOUT_LOST"])
        self.game.leave_title()
        self.game.wait_for_turn()
        self.assertEqual(self.game.u32(self.game.place("gRecord")), 2, "Start should begin a new run")
        self.assertEqual(self.ground(RUBBLE) | self.marked(), set(), "the new arena is whole")

    def test_b16_everyone_falling_at_once_ends_the_bout_too(self) -> None:
        self.only("lord", "captain")
        self.put("captain", (10, 3))
        self.hold("captain")
        self.health("captain", 5)
        self.push("lord", (5, 3))
        self.put("lord", (7, 3))
        self.health("lord", 5)
        self.assertEqual(self.run_to_the_end(), ["BOUT_LOST"])

    def test_b16_a_leaning_pillar_is_still_there_after_switching_off(self) -> None:
        self.only("lord", "captain")
        self.put("captain", (13, 8))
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
        self.put("captain", (13, 8))
        self.push("lord", (5, 3))
        self.game.walk("orsa", 6, 2)
        self.assertNotIn("Push", self.game.menu())

    def test_b17_the_arena_can_be_crossed_when_everything_has_fallen(self) -> None:
        self.only("lord", "orsa", "kesh", "captain")
        self.put("captain", (13, 8))
        self.hold("captain")
        self.put("orsa", (6, 5))
        self.put("kesh", (6, 6))
        self.push("lord", (5, 3))
        self.push("orsa", (6, 5))
        self.push("kesh", (5, 7))
        self.game.end_turn()
        inside = {(x, y) for x in range(1, 14) for y in range(1, 9)}
        blocked = inside & self.ground(WALL)
        self.assertLessEqual(blocked, ALL_PILLARS)
        self.assertEqual(blocked, {(7, 4)})
        self.game.walk("kesh", 6, 7)

    def test_rubble_is_slow_and_covers_whoever_stands_on_it(self) -> None:
        self.only("lord", "orsa", "captain")
        self.put("captain", (13, 8))
        self.hold("captain")
        self.push("orsa", (5, 3))
        self.game.end_turn()
        self.put("lord", (5, 2))
        with self.assertRaises(AssertionError):
            self.game.walk("lord", 8, 3)  # 5 steps to spend: three on sand and two of rubble would be 5, but not 6
            self.game.walk("lord", 10, 3)
        self.game.press("B", 20)
        self.game.press("B", 20)


class Traps(Floor):
    def setUp(self) -> None:
        super().setUp()
        self.only("lord", "wick", "kesh", "rival")
        self.put("lord", (1, 8))
        self.put("kesh", (1, 7))
        self.put("rival", (7, 3))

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
        self.put("wick", (2, 8))
        self.game.end_turn()
        self.assertNotEqual(self.game.unit("rival").at, (7, 2), "free again")

    def test_b91_a_snared_rival_still_strikes_whoever_is_beside_them(self) -> None:
        self.game.write(self.game.unit_address("rival") + 0x15, b"\x1f")  # skill, so that they hit
        self.put("kesh", (7, 1))
        self.game.write(self.game.unit_address("kesh") + 0x12, b"\x3c\x3c")  # health to live through it
        self.game.write(self.game.unit_address("kesh") + 0x14, b"\0")  # and no power to win it
        self.game.write(self.game.unit_address("kesh") + 0x17, b"\0")  # nor to dodge it
        self.game.walk("wick", 5, 2)
        self.hide("Snare", (7, 2))
        self.game.choose("Wait")
        self.game.end_turn()
        self.assertEqual(self.game.unit("rival").at, (7, 2))
        self.assertLess(self.game.unit("kesh").health, 60)

    def test_b91_spikes_hurt_more_and_a_rival_walks_on(self) -> None:
        self.game.walk("wick", 5, 2)
        self.hide("Spikes", (7, 2))
        self.game.choose("Wait")
        self.game.write(self.game.unit_address("wick") + 0x14, b"\0")  # so nobody hurts the rival in a fight
        before = self.game.unit("rival").health
        self.game.end_turn()
        rival = self.game.unit("rival")
        self.assertEqual(rival.health, before - constant("SPIKES_DAMAGE"))
        self.assertNotIn(rival.at, {(7, 2), (7, 3)})
        self.assertFalse(self.is_held("rival"))

    def test_b91_a_trap_can_finish_the_last_rival(self) -> None:
        self.health("rival", 9)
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
        self.game.walk("wick", 4, 5)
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
        self.put("rival", (13, 8))
        self.hold("rival")
        self.put("kesh", (4, 3))
        self.game.walk("wick", 5, 2)
        self.hide("Spikes", (7, 3))
        self.game.choose("Wait")
        self.game.wait(30)
        self.push("kesh", (5, 3))
        self.game.end_turn()
        self.assertEqual(self.ground(RUBBLE), FIRST_ROW)
        self.put("rival", (7, 3))
        self.put("wick", (4, 5))
        self.put("kesh", (1, 7))
        before = self.game.unit("rival").health
        self.game.act("kesh", (1, 6))
        self.game.end_turn()
        self.assertEqual(self.game.unit("rival").health, before)


if __name__ == "__main__":
    unittest.main()
