"""The arenas that move, in the real game: B16 and B17, and the captain's bouts on the road (B3 and B19).

docs/arena/BAD_FOOTING.md has the rules. The fights are in tables/moving.toml, one for each arena, with the same people
in all of them.
"""

import struct
import unittest
from typing import cast

from fighting import Fight
from test_run import BIG, SEEDS, STOP, RunTest

from game import Unit, constant, symbol

OURS = ("lord", "orsa", "kesh", "wick")
RIVALS = ("captain", "rival", "rival_brute")
WALL, WATER = 0x1A, 0x3C
INSIDE = {(x, y) for x in range(1, 14) for y in range(1, 9)}
SWORD_IRON = 0x01
STUCK = 99  # turns, more than any test takes
WIDE = {1: 0, 2: 0, 3: 1, 4: 2, 5: 2, 6: 1, 7: 0, 8: 0}  # how far the low ground goes from the middle, by row
Spots = set[tuple[int, int]]


def ring(number: int) -> Spots:
    return {(x, y) for x, y in INSIDE if min(x - 1, y - 1, 13 - x, 8 - y) == number}


def around(at: tuple[int, int], reach: int) -> Spots:
    return {(x, y) for x, y in INSIDE if abs(x - at[0]) + abs(y - at[1]) <= reach}


class Moving(unittest.TestCase):
    game: Fight

    def begin(self, fight: str, *who: str) -> Fight:
        """Only these are there. Rivals are held where they are, until a test lets them go."""
        self.game = cast(Fight, Fight.start(fight))
        self.addCleanup(self.game.close)
        self.game.is_captain("captain", False)
        self.game.remove(*(one for one in (*OURS, *RIVALS) if one not in who))
        for one in who:
            if one in RIVALS:
                self.game.set_state(one, "held", STUCK)
        return self.game

    def free(self, who: str) -> None:
        self.game.set_state(who, "held", 0)

    # ---------------------------------------------------------------- looking

    def marked(self) -> Spots:
        place = self.game.place("gMarkedRows")
        return {(x, y) for x, y in INSIDE if self.game.u32(place + 4 * y) >> x & 1}

    def ground(self, kind: int) -> Spots:
        return {(x, y) for x, y in INSIDE if self.game.terrain(x, y) == kind}

    def drawn(self, *tiles: str) -> Spots:
        rows = self.game.u32(symbol("gBmMapBaseTiles"))
        lines = [self.game.read(self.game.u32(rows + 4 * y), 30) for y in range(10)]
        wanted = {constant("TILE_" + tile).to_bytes(2, "little") for tile in tiles}
        return {(x, y) for x, y in INSIDE if lines[y][2 * x : 2 * x + 2] in wanted}

    def here(self, who: str) -> Unit | None:
        number = constant(f"PID_{who.upper()}")
        return next((u for u in self.game.units() if u.person == number and u.alive), None)

    def health(self, *who: str) -> list[int]:
        return [self.game.unit(one).health for one in who]

    @property
    def roar(self) -> int:
        return self.game.read(self.game.place("gCrowd"), 1)[0]

    @roar.setter
    def roar(self, value: int) -> None:
        self.game.write(self.game.place("gCrowd"), bytes([value]))

    def lay(self, item: int, at: tuple[int, int]) -> None:
        """Something the crowd threw, that anyone may take."""
        self.game.write(self.game.place("gSand"), struct.pack("<BB4B2x", item, 7, *at, 1, 0))

    def ground_name(self, at: tuple[int, int]) -> str:
        """What the box in the corner calls a tile."""
        self.game.point(*at)
        self.game.wait(40)
        return self.game.message

    def switch_off(self) -> None:
        self.game.power_cycle()
        self.game.leave_title()
        self.game.wait_for_turn()

    def to_turn(self, turn: int) -> None:
        while self.game.turn < turn:
            self.game.end_turn()

    def crossed(self) -> bool:
        """Whether there is a way on foot between where the two teams start, or what is left of it."""
        walls = self.ground(WALL)
        open_ground = INSIDE - walls
        west, east = min(open_ground), max(open_ground)
        seen = {west}
        new = [west]
        while new:
            x, y = new.pop()
            for step in {(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)} & open_ground - seen:
                seen.add(step)
                new.append(step)
        self.assertEqual(seen, open_ground, "no tile is cut off")
        return east in seen


class FireLanes(Moving):
    ODD = {(x, y) for x, y in INSIDE if x in (5, 7, 9)} - {(7, 3), (7, 6)}
    EVEN = {(x, y) for x, y in INSIDE if x in (6, 8)}

    def test_b16_the_lanes_take_turns_and_are_striped_a_turn_before(self) -> None:
        self.begin("fire_lanes", "lord", "captain")
        for lanes in (self.ODD, self.EVEN, self.ODD):
            self.assertEqual(self.marked(), lanes)
            self.assertEqual(self.drawn("LANE_1_MARKED", "LANE_2_MARKED"), lanes)
            self.assertEqual(self.drawn("LANE_1", "LANE_2"), (self.ODD | self.EVEN) - lanes)
            self.game.end_turn()

    def test_b16_the_fire_hurts_everyone_in_the_lane_and_nobody_else(self) -> None:
        self.begin("fire_lanes", "lord", "orsa", "captain", "rival")
        self.game.stand("orsa", (5, 1))
        self.game.stand("captain", (9, 8))
        self.game.stand("rival", (8, 8))
        before = self.health("lord", "orsa", "captain", "rival")
        self.game.end_turn()
        burnt = constant("FIRE_DAMAGE")
        self.assertEqual(
            self.health("lord", "orsa", "captain", "rival"),
            [before[0], before[1] - burnt, before[2] - burnt, before[3]],
        )

    def test_b16_a_rival_leaves_a_lane_that_burns_next(self) -> None:
        self.begin("fire_lanes", "lord", "rival")
        self.game.stand("lord", (1, 1))
        self.game.stand("rival", (9, 6))
        self.free("rival")
        before = self.health("rival")
        self.game.end_turn()
        self.assertNotIn(self.game.unit("rival").at, self.ODD)
        self.assertEqual(self.health("rival"), before)

    def test_b16_a_rival_does_not_step_into_a_lane_to_pick_something_up(self) -> None:
        for lane, x in (("burns next", 8), ("burns later", 9)):
            with self.subTest(lane):
                self.begin("fire_lanes", "lord", "rival")
                self.to_turn(2)
                self.game.stand("lord", (1, 1))
                self.game.stand("rival", (12, 8))
                self.free("rival")
                self.lay(SWORD_IRON, (x, 8))
                before = self.health("rival")
                self.game.end_turn()
                self.assertEqual(self.health("rival"), before)
                self.assertEqual(self.game.unit("rival").at == (x, 8), lane == "burns later")

    def test_b16_a_rival_steps_into_a_lane_if_it_is_the_only_way_to_attack(self) -> None:
        self.begin("fire_lanes", "lord", "rival")
        self.game.set("lord", max_health=60, health=60)
        self.game.stand("lord", (6, 1))
        for spot in ((6, 2), (8, 1)):  # so that only the two lanes beside the noble are left
            self.block(spot)
        self.game.stand("rival", (9, 2))
        self.game.set("rival", power=20)  # strong enough for it to be worth the burns
        self.free("rival")
        self.game.end_turn()
        self.assertIn(self.game.unit("rival").at, {(5, 1), (7, 1)})

    def block(self, at: tuple[int, int]) -> None:
        """Nobody can stop there."""
        rows = self.game.u32(symbol("gBmMapTerrain"))
        self.game.write(self.game.u32(rows + 4 * at[1]) + at[0], bytes([WALL]))

    def test_b16_the_lanes_go_on_where_they_were_after_switching_off(self) -> None:
        self.begin("fire_lanes", "lord", "captain")
        self.to_turn(2)
        self.switch_off()
        self.assertEqual(self.marked(), self.EVEN)
        self.assertEqual(self.drawn("LANE_2_MARKED"), self.EVEN)
        self.game.end_turn()
        self.assertEqual(self.marked(), self.ODD)

    def test_b16_no_lane_is_left_aflame(self) -> None:
        self.begin("fire_lanes", "lord", "captain")
        self.game.stand("captain", (9, 8))
        self.game.end_turn()
        self.assertEqual(self.drawn("LANE_1_FIRE", "LANE_2_FIRE"), set())

    def test_b93_the_fire_grows_with_the_circuit(self) -> None:
        self.begin("fire_lanes", "lord", "captain")
        self.game.set("captain", max_health=60, health=60)
        self.game.stand("captain", (9, 8))
        self.game.write(self.game.place("gBout"), b"\xff")  # as if it were a bout of the third circuit
        self.game.write(self.game.place("gRun") + 5, b"\x06")
        self.game.end_turn()
        grown = (constant("FIRE_DAMAGE") * constant("HARM_CIRCUIT_3") + 50) // 100
        self.assertGreater(grown, constant("FIRE_DAMAGE"))
        self.assertEqual(self.health("captain"), [60 - grown])

    def test_b16_the_fire_can_finish_the_last_rival(self) -> None:
        self.begin("fire_lanes", "lord", "captain")
        self.game.stand("captain", (9, 8))
        self.game.set("captain", health=3)
        self.game.point(1, 1)
        self.game.press("A", 40)
        self.game.choose("End")
        for _ in range(100):
            if self.game.message == "BOUT_WON":
                return
            self.game.wait(10)
        self.fail("the bout never ended")

    def test_a_trap_can_lie_in_a_lane(self) -> None:
        self.begin("fire_lanes", "lord", "wick", "captain")
        self.game.stand("wick", (4, 6))
        self.game.walk("wick", 4, 6)
        self.game.choose("Trap")
        self.game.choose("Snare")
        self.game.point(5, 6)
        self.game.press("A", 40)
        self.assertEqual(self.drawn("LANE_1_MARKED_SNARE"), {(5, 6)})
        self.game.choose("Wait")
        self.game.wait(30)
        self.game.end_turn()
        self.assertEqual(self.drawn("LANE_1_SNARE"), {(5, 6)})

    def test_the_box_in_the_corner_says_what_happens_there(self) -> None:
        self.begin("fire_lanes", "lord", "captain")
        self.assertEqual(self.ground_name((5, 1)), "GROUND_BURNS")
        self.assertEqual(self.ground_name((6, 1)), "GROUND_LANE")

    def test_b17_it_can_be_crossed(self) -> None:
        self.begin("fire_lanes", "lord", "captain")
        for _ in range(2):
            self.assertTrue(self.crossed())
            self.game.end_turn()


class Cistern(Moving):
    LOW = {(x, y) for x, y in INSIDE if abs(x - 7) <= WIDE[y]}

    def test_b16_it_floods_for_two_turns_and_drains_for_two(self) -> None:
        self.begin("cistern", "lord", "captain")
        # (marked, under water) on each turn
        for turn, (marked, wet) in enumerate(((1, 0), (0, 1), (1, 1), (0, 0), (1, 0), (0, 1)), 1):
            with self.subTest(turn=turn):
                self.assertEqual(self.game.turn, turn)
                self.assertEqual(self.marked(), self.LOW if marked else set())
                self.assertEqual(self.ground(WATER), self.LOW if wet else set())
                self.assertTrue(self.crossed(), "B17")
                self.game.end_turn()

    def test_b16_the_water_is_still_there_after_switching_off(self) -> None:
        self.begin("cistern", "lord", "captain")
        self.to_turn(3)
        self.switch_off()
        self.assertEqual((self.ground(WATER), self.marked()), (self.LOW, self.LOW))
        self.assertEqual(self.drawn("WATER_MARKED"), self.LOW)
        self.game.end_turn()
        self.assertEqual((self.ground(WATER), self.drawn("LOW")), (set(), self.LOW))

    def test_water_hurts_nobody_by_itself(self) -> None:
        self.begin("cistern", "lord", "captain")
        self.game.stand("captain", (7, 4))
        self.game.stand("lord", (5, 5))
        before = self.health("lord", "captain")
        self.to_turn(5)
        self.assertEqual(self.health("lord", "captain"), before)

    def test_water_takes_two_steps_to_cross(self) -> None:
        self.begin("cistern", "lord", "captain")
        self.to_turn(2)
        self.game.stand("lord", (4, 5))
        with self.assertRaises(AssertionError):
            self.game.walk("lord", 7, 5)  # three tiles away, and the noble has five steps
        self.game.press("B", 20)
        self.game.act("lord", (6, 5))
        self.assertEqual(self.game.unit("lord").at, (6, 5))

    def test_whoever_is_in_the_water_takes_three_more_from_hits(self) -> None:
        self.begin("cistern", "lord", "captain")
        self.to_turn(2)
        damage = []
        for spot, stand in (((4, 3), (3, 3)), ((6, 3), (5, 3))):  # dry, then wet
            self.game.stand("captain", spot)
            self.game.set_state("captain", "braced", 0)
            self.game.stand("lord", stand)
            damage.append(self.game.aim("lord", stand, "captain")[0].damage)
            for _ in range(4):
                self.game.press("B", 40)
        self.assertEqual(damage[1] - damage[0], constant("SOAKED_DAMAGE"))

    def test_nobody_burns_in_the_water(self) -> None:
        self.begin("cistern", "lord", "captain", "rival")
        self.game.stand("captain", (7, 4))
        self.game.stand("rival", (12, 4))
        self.game.trouble("captain", "burning")
        self.game.trouble("rival", "burning")
        self.game.end_turn()  # they burn once, and then the water comes
        self.assertEqual(self.game.troubles("captain") & {"burning"}, set())
        self.assertEqual(self.game.troubles("rival") & {"burning"}, {"burning"})
        self.game.trouble("captain", "burning")
        self.assertEqual(self.game.troubles("captain") & {"burning"}, set())

    def test_a_spark_goes_through_all_of_the_water(self) -> None:
        self.begin("cistern", "lord", "orsa", "captain", "rival", "rival_brute")
        self.to_turn(2)
        self.game.stand("orsa", (5, 5))
        self.game.stand("captain", (7, 1))
        self.game.stand("rival", (7, 8))
        self.game.stand("rival_brute", (8, 1))  # beside the captain, on dry ground
        before = self.health("orsa", "rival", "rival_brute", "captain")
        self.game.trouble("captain", "shocked")
        self.game.act("lord", self.game.unit("lord").at)
        self.game.settle()
        spark = constant("SHOCKED_DAMAGE")
        self.assertEqual(
            self.health("orsa", "rival", "rival_brute", "captain"),
            [before[0] - spark, before[1] - spark, before[2], before[3]],
        )
        self.assertIn("shocked", self.game.troubles("rival"))
        self.assertNotIn("shocked", self.game.troubles("orsa"))

    def test_the_box_in_the_corner_says_what_happens_there(self) -> None:
        self.begin("cistern", "lord", "captain")
        self.assertEqual(self.ground_name((7, 4)), "GROUND_FLOODS")
        self.game.end_turn()
        self.assertEqual(self.ground_name((7, 4)), "GROUND_WATER")
        self.game.end_turn()
        self.assertEqual(self.ground_name((7, 4)), "GROUND_DRAINS")


class LionsChain(Moving):
    LION = 7, 4
    BLOCKS = {(7, 4), (4, 2), (10, 2), (4, 7), (10, 7), (9, 2), (5, 7)}

    def reach(self, tiles: int) -> Spots:
        return around(self.LION, tiles) - self.BLOCKS

    def test_b16_everything_in_its_reach_is_striped_every_turn(self) -> None:
        self.begin("lions_chain", "lord", "captain")
        for _ in range(2):
            self.assertEqual(self.marked(), self.reach(2))
            self.assertTrue(self.crossed(), "B17")
            self.game.end_turn()

    def test_b16_it_bites_only_the_weakest_in_reach_on_either_side(self) -> None:
        self.begin("lions_chain", "lord", "orsa", "captain", "rival", "rival_brute")
        self.game.stand("orsa", (6, 4))
        self.game.stand("captain", (8, 4))
        self.game.stand("rival", (7, 5))
        self.game.set("orsa", max_health=50, health=50, defense=31)
        self.game.set("captain", health=39, power=0)
        self.game.set("rival", health=38, power=0)
        self.game.set("rival_brute", health=2)  # out of reach
        bite = constant("BITE_DAMAGE")
        self.game.end_turn()
        self.assertEqual(self.health("captain", "rival", "rival_brute"), [39, 38 - bite, 2])
        self.game.set("orsa", health=20)
        self.game.set("rival", health=38)
        self.game.end_turn()
        self.assertEqual(self.health("orsa", "captain", "rival"), [20 - bite, 39, 38])

    def test_b16_a_winch_changes_its_reach_and_takes_the_whole_turn(self) -> None:
        self.begin("lions_chain", "lord", "orsa", "captain")
        for turn, (command, tiles) in enumerate((("Let out", 3), ("Let out", 4), ("Pull in", 3)), 1):
            self.game.stand("lord", (4, 6))
            self.game.stand("orsa", (1, 1))
            self.game.walk("lord", 5, 6)
            self.game.choose(command)
            self.game.wait(30)
            self.assertEqual(self.marked(), self.reach(tiles))
            self.assertTrue(self.game.unit("lord").state & 2, "gone for this turn")
            self.assertEqual(self.game.turn, turn)
            self.game.set("lord", health=17)
            self.game.end_turn()

    def test_the_chain_is_never_longer_than_four_or_shorter_than_one(self) -> None:
        self.begin("lions_chain", "lord", "captain")
        for command, other, tiles in (("Pull in", "Let out", 1), ("Let out", "Pull in", 4)):
            for _ in range(4):
                self.game.set("lord", health=17)
                self.game.stand("lord", (3, 8))
                self.game.walk("lord", 5, 8)
                if command not in self.game.menu():
                    break
                self.game.choose(command)
                self.game.wait(30)
                self.game.end_turn()
            else:
                self.fail("there is no end to it")
            self.assertIn(other, self.game.menu())
            self.assertEqual(self.marked(), self.reach(tiles))
            for _ in range(3):
                self.game.press("B", 30)

    def test_only_beside_a_winch(self) -> None:
        self.begin("lions_chain", "lord", "captain")
        self.game.walk("lord", *self.game.unit("lord").at)
        self.assertFalse({"Let out", "Pull in"} & {*self.game.menu()})

    def test_b16_the_chain_stays_as_it_was_after_switching_off(self) -> None:
        self.begin("lions_chain", "lord", "captain")
        self.game.stand("lord", (4, 6))
        self.game.walk("lord", 5, 6)
        self.game.choose("Let out")
        self.game.wait(60)
        self.switch_off()
        self.assertEqual(self.marked(), self.reach(3))
        self.game.end_turn()
        self.assertEqual(self.marked(), self.reach(3))

    def test_b16_a_rival_leaves_a_gift_in_its_reach_alone(self) -> None:
        self.begin("lions_chain", "lord", "rival")
        self.game.stand("lord", (1, 1))
        self.game.stand("rival", (12, 5))
        self.free("rival")
        self.lay(SWORD_IRON, (8, 5))
        before = self.health("rival")
        self.game.end_turn()
        self.assertEqual(self.health("rival"), before)

    def test_b16_a_rival_does_not_stop_in_its_reach(self) -> None:
        self.begin("lions_chain", "lord", "rival")
        self.game.stand("lord", (1, 4))
        self.game.stand("rival", (11, 4))
        self.game.set("rival", defense=31)  # so that the noble can't hurt them
        self.free("rival")
        for _ in range(3):
            before = self.health("rival")
            self.game.end_turn()
            self.assertNotIn(self.game.unit("rival").at, self.reach(2))
            self.assertEqual(self.health("rival"), before)

    def test_b16_a_rival_comes_into_its_reach_if_it_bites_someone_else(self) -> None:
        """The lion takes the weakest. So a scratch costs the rival nothing beside someone weaker, and too much if the
        rival is the weakest."""
        for health, comes in ((40, True), (10, False)):
            with self.subTest(health=health):
                self.begin("lions_chain", "lord", "orsa", "rival", "captain")  # the captain stays where they are
                self.game.stand("lord", (1, 1))
                self.game.stand("orsa", (7, 5))
                self.game.set("orsa", max_health=60, health=30, defense=30)
                self.game.stand("rival", (11, 5))
                self.game.set("rival", max_health=60, health=health, defense=31)
                self.free("rival")
                self.game.end_turn()
                rival = self.here("rival")
                self.assertTrue(rival, "bitten to death")
                self.assertEqual(self.game.unit("rival").at in self.reach(2), comes)


class SinkingFloor(Moving):
    def test_b16_the_rings_are_striped_for_a_turn_and_then_gone(self) -> None:
        self.begin("sinking_floor", "lord", "captain")
        self.game.stand("lord", (6, 4))
        self.game.stand("captain", (10, 5))
        gone: Spots = set()
        for turn, number in ((1, None), (2, 0), (3, 1), (4, None), (5, 2), (6, None)):
            with self.subTest(turn=turn):
                self.assertEqual(self.game.turn, turn)
                self.assertEqual(self.marked(), set() if number is None else ring(number))
                self.assertEqual(self.ground(WALL), gone)
                self.assertEqual(self.drawn("HOLE"), gone)
                self.assertTrue(self.crossed(), "B17")
                if number is not None:
                    gone = gone | ring(number)
                self.game.end_turn()

    def test_b16_whoever_is_on_it_is_gone_whatever_their_health(self) -> None:
        self.begin("sinking_floor", "lord", "orsa", "kesh", "captain", "rival")
        self.to_turn(2)
        self.game.stand("lord", (6, 4))
        self.game.stand("captain", (10, 5))
        self.game.stand("orsa", (1, 1))
        self.game.stand("kesh", (5, 4))
        self.game.stand("rival", (13, 8))
        self.game.set("orsa", max_health=60, health=60)
        self.game.set("rival", max_health=60, health=60)
        self.roar = 9  # the crowd lets Orsa live, but she is out of this bout
        self.game.end_turn()
        self.assertIsNone(self.here("rival"))
        self.assertGreater(self.game.unit("orsa").state & 0x9, 0, "no longer on the sand")
        self.assertEqual(self.game.state("orsa", "wounded"), 1)
        self.assertIsNotNone(self.here("captain"))
        self.assertIsNotNone(self.here("kesh"))

    def test_b16_a_rival_never_stays_on_a_ring_about_to_fall(self) -> None:
        """Not even when it is the only way to attack."""
        self.begin("sinking_floor", "lord", "rival")
        self.to_turn(2)
        self.game.set("lord", max_health=60, health=60)
        self.game.stand("lord", (1, 1))
        self.game.stand("rival", (3, 1))
        self.free("rival")
        self.game.point(7, 5)
        self.game.press("A", 40)
        self.game.choose("End")
        for _ in range(120):
            if self.game.side == 0x40 or self.game.message.startswith("BOUT_"):
                break
            self.game.wait(5)
        rival = self.game.unit("rival")
        self.assertNotIn(rival.at, ring(0))
        self.assertTrue(rival.alive)

    def test_b16_unless_it_brings_down_the_noble(self) -> None:
        self.begin("sinking_floor", "lord", "rival")
        self.to_turn(2)
        self.game.set("lord", health=1)
        self.game.set_state("lord", "offBalance")
        self.game.stand("lord", (1, 1))
        self.game.stand("rival", (3, 1))
        self.free("rival")
        self.game.point(7, 5)
        self.game.press("A", 40)
        self.game.choose("End")
        for _ in range(400):
            if self.game.message == "BOUT_LOST" or self.game.turn != 2:
                break
            self.game.wait(5)
        self.assertEqual(self.game.message, "BOUT_LOST")

    def test_b16_a_rival_who_cannot_leave_still_strikes(self) -> None:
        self.begin("sinking_floor", "lord", "orsa", "rival", "captain")
        self.to_turn(2)
        self.game.stand("lord", (6, 4))
        self.game.stand("captain", (10, 5))
        self.game.stand("rival", (1, 4))
        self.game.stand("orsa", (2, 4))
        self.game.set("orsa", max_health=60, health=60, defense=0)
        self.game.set("rival", power=20, skill=31)
        self.game.end_turn()
        self.assertLess(self.health("orsa")[0], 60)
        self.assertIsNone(self.here("rival"))

    def test_b16_what_is_gone_stays_gone_after_switching_off(self) -> None:
        self.begin("sinking_floor", "lord", "captain")
        self.game.stand("lord", (6, 4))
        self.game.stand("captain", (10, 5))
        self.to_turn(3)
        self.switch_off()
        self.assertEqual(self.ground(WALL), ring(0))
        self.assertEqual(self.marked(), ring(1))

    def test_b16_the_next_bout_has_its_whole_floor_again(self) -> None:
        self.begin("sinking_floor", "lord", "captain")
        self.game.stand("lord", (1, 4))
        self.game.stand("captain", (10, 5))
        self.to_turn(2)
        self.game.point(7, 5)
        self.game.press("A", 40)
        self.game.choose("End")
        for _ in range(100):
            if self.game.message == "BOUT_LOST":
                break
            self.game.wait(10)
        for _ in range(40):
            if not self.game.map_is_up():
                break
            self.game.press("A", 12)
        self.game.want("sinking_floor")
        self.game.leave_title()
        self.game.wait_for_turn()
        self.assertEqual((self.ground(WALL), self.marked()), (set(), set()))

    def test_b18_a_weapon_on_the_ring_ends_up_on_what_is_left(self) -> None:
        self.begin("sinking_floor", "lord", "orsa", "captain")
        self.to_turn(2)
        self.game.stand("lord", (6, 4))
        self.game.stand("captain", (10, 5))
        self.game.stand("orsa", (1, 4))
        axe = self.game.unit("orsa").items[0]
        old = struct.pack("<BB2B4x", SWORD_IRON, 7, 13, 8)  # and one that lay there before
        self.game.write(self.game.place("gSand"), old)
        self.game.end_turn()
        data = self.game.read(self.game.place("gSand"), 14 * 8)
        lying = {(data[i], data[i + 1]): (data[i + 2], data[i + 3]) for i in range(0, len(data), 8) if data[i]}
        self.assertEqual({*lying}, {axe, (SWORD_IRON, 7)})
        for at in lying.values():
            self.assertNotIn(at, ring(0))
            self.assertIn(at, ring(1), "the nearest tile")

    def test_the_box_in_the_corner_says_what_happens_there(self) -> None:
        self.begin("sinking_floor", "lord", "captain")
        self.game.stand("lord", (6, 4))
        self.game.stand("captain", (10, 5))
        self.to_turn(2)
        self.assertEqual(self.ground_name((1, 1)), "GROUND_FALLS")
        self.game.end_turn()
        self.assertEqual(self.ground_name((1, 1)), "GROUND_GONE")


class CaptainsBouts(RunTest):
    """Down their captain, and the rest give up."""

    KIND = 6  # in struct Stop

    def kinds(self) -> list[int]:
        data = self.game.read(self.game.place("gRoadMap") + 4, 7 * STOP.size)
        return [data[i * STOP.size + self.KIND] for i in range(7)]

    def test_b3_every_round_has_one_but_the_first_and_never_a_blood_bout(self) -> None:
        for seed in SEEDS:
            for won in (0, 3, 6):
                with self.subTest(seed=seed, won=won):
                    game = self.begin(seed, "ROAD", won)
                    self.wait_for("ROAD")
                    kinds, dangers = self.kinds(), self.road().dangers
                    self.assertEqual(sum(kinds[:3]), 0 if won == 0 else 1)
                    self.assertEqual(sum(kinds[3:BIG]), 1)
                    self.assertEqual(kinds[BIG], 0)
                    self.assertNotIn((1, 3), [*zip(kinds, dangers, strict=True)])
                    game.close()

    def test_b3_the_map_says_what_wins_each_bout(self) -> None:
        self.begin(seed=1, step="ROAD", won=3)
        self.wait_for("ROAD")
        for place, kind in enumerate(self.kinds()):
            self.look_at(place)
            goal = int.from_bytes(self.game.read(self.game.place("gRoadGoal"), 2), "little")
            wanted = "ROAD_GOAL_CAPTAIN" if kind else "ROAD_GOAL_ALL"
            self.assertEqual(self.message_name(goal), wanted)

    def message_name(self, number: int) -> str:
        from game import names

        return next(name for name, n in names()["messages"].items() if n == number)

    def captains_stop(self, won: int, seed: int = 1) -> int:
        self.begin(seed=seed, step="ROAD", won=won)
        self.wait_for("ROAD")
        place = self.kinds().index(1, 0 if won % 3 == 0 else 3)
        self.game.close()
        return place

    def test_b19_it_is_won_when_the_captain_is_down(self) -> None:
        game = self.begin(seed=1, step="READY", won=3, stop=self.captains_stop(3))
        game.wait_for_turn()
        self.assertEqual(game.read(game.place("gBout") + 2, 1)[0], 1)
        captain = next(game.units("red"))
        self.assertEqual(captain.person, constant("PID_CAPTAIN"))
        self.assertGreaterEqual(len([*game.units("red")]), 5, "one more than in a melee")
        game.write(game.unit_address("captain") + 12, b"\5\0\0\0")
        game.act("lord", game.unit("lord").at)
        for _ in range(60):
            if game.day_is_on():
                break
            game.press("A", 10)
        self.assertEqual(self.won, 4)

    def test_b3_everyone_has_a_place_of_their_own_however_many_there_are(self) -> None:
        seed, stop = self.stop_with_six()
        game = self.begin(seed=seed, step="READY", won=3, stop=stop)
        game.wait_for_turn()
        places = [unit.at for unit in game.units("red")]
        self.assertEqual(len(places), 6)
        self.assertEqual(len({*places}), 6)

    def stop_with_six(self) -> tuple[int, int]:
        """A captain's bout that is dangerous too: one more rival for each. A scratch team has five at most."""
        for seed in range(1, 30):
            self.begin(seed=seed, step="ROAD", won=3)
            self.wait_for("ROAD")
            stop = self.kinds().index(1)
            danger, kind = self.road().dangers[stop], self.road().types[stop]
            self.game.close()
            if danger == 2 and kind != 0:
                return seed, stop
        raise AssertionError("no such stop")

    def test_b19_everyone_but_the_captain_is_not_enough(self) -> None:
        game = self.begin(seed=1, step="READY", won=3, stop=self.captains_stop(3))
        game.wait_for_turn()
        for unit in list(game.units("red"))[1:]:
            game.write(game.unit_address_of(unit.slot) + 12, b"\5\0\0\0")
        game.act("lord", game.unit("lord").at)
        game.wait(60)
        self.assertFalse(game.day_is_on())
        self.assertNotEqual(game.message, "BOUT_WON")


class BeforeABout(RunTest):
    def test_b16_the_arena_says_its_rule_while_places_are_chosen(self) -> None:
        self.begin(seed=1, step="ROAD", won=3)
        self.wait_for("ROAD")
        arenas = [stop[0] for stop in self.road().stops[:3]]
        self.game.close()
        for stop, arena in enumerate(arenas):
            rule = next(
                (
                    r
                    for r in ("COLONNADE", "FIRE_LANES", "CISTERN", "LIONS_CHAIN", "SINKING_FLOOR")
                    if constant(f"ARENA_{r}") == arena
                ),
                "",
            )
            game = self.begin(seed=1, step="READY", won=3, stop=stop)
            game.wait(200)
            self.assertEqual(game.message, f"RULE_{rule}" if rule else "")
            game.close()


if __name__ == "__main__":
    unittest.main()
