"""The crowd, in the real game: B6, B7, B9, B11, B88 and B89."""

import struct
import unittest

from game import DEAD, MOVED, Game, constant, symbol

HIDDEN, NOT_DEPLOYED = 0x1, 0x8
BLUE, RED = 0, 0x80
STRIKE, TRAP = 0, 1  # how someone fell, from fight.h
FAR = {"wick": (2, 4), "rival": (13, 8), "rival_brute": (13, 7), "rival_blade": (13, 6), "rival_archer": (13, 1)}


class Crowd(unittest.TestCase):
    def begin(self, fight: str = "first", animations: bool = False) -> Game:
        self.game = Game.start(fight, animations)
        self.addCleanup(self.game.close)
        return self.game

    # ---------------------------------------------------------------- the roar

    @property
    def roar(self) -> int:
        return self.game.read(self.game.place("gCrowd"), 1)[0]

    @roar.setter
    def roar(self, value: int) -> None:
        self.game.write(self.game.place("gCrowd"), bytes([value]))

    def finger(self) -> str:
        """Which way the hand on the meter points, from what is on the screen."""
        sprites = self.game.read(0x07000000, 1024)
        for y, x, look in (struct.unpack_from("<3H", sprites, i * 8) for i in range(128)):
            if look & 0x3FF == 6 and y & 0x300 != 0x200 and y & 0xFF < 16:
                return "up" if x & 0x2000 else "down"
        return "none"

    # ---------------------------------------------------------------- telling a moment ourselves

    def tell(self, moment: str, what: bytes = b"\0" * 16) -> bytes:
        """Tell a moment as the other pieces do, for those a script can't bring about. Returns what is left of the
        struct. The game's routine for one frame is swapped for a few steps that call ours."""
        code, data, main = 0x0203FF00, 0x0203FF40, symbol("gMainCallback")
        assert not any(self.game.read(code, 0x80)), "this memory should be free"
        old = self.game.u32(main)
        # push {r4, lr}; r0 = data; r3 = ours; bl to the last bx r3; r0 = main; r1 = old; str r1, [r0]; return
        steps = (0xB510, 0x4806, 0x4B06, 0xF000, 0xF807, 0x4806, 0x4906, 0x6001, 0xBC10, 0xBC02, 0x4708, 0, 0x4718, 0)
        numbers = struct.pack("<4I", data, self.game.place(f"Tell_{moment}") | 1, main, old)
        self.game.write(data, what)
        self.game.write(code, struct.pack("<14H", *steps) + numbers)
        self.game.write(main, struct.pack("<I", code | 1))
        self.game.wait(2)
        self.assertEqual(self.game.u32(main), old, "our steps never ran")
        left = self.game.read(data, len(what))
        self.game.write(code, b"\0" * 0x80)
        return left

    def side_begins(self, side: int, turn: int) -> None:
        self.game.write(symbol("gPlaySt") + 0x0F, bytes([side]))
        self.game.write(symbol("gPlaySt") + 0x10, struct.pack("<H", turn))
        self.tell("side_begin", bytes([side]))

    def strike(self, by: str, on: str, **what: int) -> None:
        order = ("damage", "landed", "crit", "paid", "hitting_back", "felled")
        flags = {"landed": 1, **what}
        place = self.game.unit_address
        self.tell("strike", struct.pack("<2I6B", place(by), place(on), *(flags.get(name, 0) for name in order)))

    def fall(self, who: str, by: str = "", how: int = STRIKE) -> bool:
        """Someone falls. Is the answer that they live?"""
        other = self.game.unit_address(by) if by else 0
        return bool(self.tell("fall", struct.pack("<2I2B", self.game.unit_address(who), other, how, 0))[9])

    def spring(self) -> None:
        self.tell("trap_sprung", struct.pack("<2I", self.game.unit_address("rival"), self.game.unit_address("wick")))

    # ---------------------------------------------------------------- playing

    def put(self, **where: tuple[int, int]) -> None:
        """Set everyone down where the test needs them. Whoever isn't named stays out of the way. The
        game looks where everyone is once Wick has walked.""""""
        for who, at in {**FAR, **where}.items():
            self.game.write(self.game.unit_address(who) + 0x10, bytes(at))
        self.game.act("wick", FAR["wick"] if "wick" not in where else where["wick"])

    def stats(self, who: str, **what: int) -> None:
        places = {"max": 0x12, "health": 0x13, "power": 0x14, "skill": 0x15, "speed": 0x16, "defense": 0x17}
        for name, value in what.items():
            self.game.write(self.game.unit_address(who) + places[name], bytes([value]))

    def off_balance(self, who: str) -> None:
        slot = self.game.unit(who).slot
        self.game.write(self.game.place("gFighters") + 8 * (slot - 0x81 + 16), b"\1")

    def attack(self, who: str, command: str = "Attack") -> None:
        """Attack from where they stand, with the first weapon, the first rival offered."""
        self.game.walk(who, *self.game.unit(who).at)
        self.game.choose(command)
        self.game.press("A", 40)  # the weapon
        self.game.press("A", 30)  # the rival
        for _ in range(60):
            self.game.wait(20)
            if self.game.is_our_turn():
                return
        self.fail("the attack never ended")

    def open_map_menu(self, x: int, y: int) -> list[str]:
        self.game.point(x, y)
        self.game.press("A", 40)
        return self.game.menu()


class Meter(Crowd):
    def test_b6_starts_at_3_every_fight(self) -> None:
        game = self.begin()
        self.assertEqual(self.roar, 3)
        self.roar = 9
        self.tell("bout_begin")
        self.assertEqual(self.roar, 3, "roar doesn't carry over")
        game.screenshot("crowd_meter")

    def test_b6_stays_between_0_and_10(self) -> None:
        self.begin()
        self.roar = 10
        self.strike("lord", "rival", crit=1, felled=1)
        self.assertEqual(self.roar, 10)
        self.roar = 1
        self.side_begins(RED, 1)
        self.side_begins(BLUE, 2)
        self.assertEqual(self.roar, 0)

    def test_b6_the_verdict_is_always_shown(self) -> None:
        game = self.begin()
        for roar, points in ((0, "down"), (4, "down"), (5, "up"), (10, "up")):
            self.roar = roar
            game.wait(4)
            self.assertEqual(self.finger(), points, f"roar {roar}")
            game.screenshot(f"crowd_roar_{roar}")

    def test_b6_survives_switching_off(self) -> None:
        game = self.begin()
        self.roar = 7
        game.act("lord", (4, 4))
        game.power_cycle()
        game.leave_title()
        game.wait_for_turn()
        self.assertEqual(self.roar, 7)
        self.assertEqual(self.finger(), "up")


class Pay(Crowd):
    """B7, one line of the table in CROWD.md at a time."""

    def test_b7_strikes(self) -> None:
        self.begin()
        for name, what, pays in (
            ("a plain hit", {}, 0),
            ("a miss", {"landed": 0}, 0),
            ("a down", {"felled": 1}, 1),
            ("a critical", {"crit": 1}, 1),
            ("a critical that downs", {"crit": 1, "felled": 1}, 2),
            ("a paid critical", {"crit": 1, "paid": 1}, 0),
            ("a paid critical that downs", {"crit": 1, "paid": 1, "felled": 1}, 1),
            ("hitting back", {"crit": 1, "felled": 1, "hitting_back": 1}, 0),
        ):
            with self.subTest(name):
                self.roar = 3
                self.strike("lord", "rival", **what)
                self.assertEqual(self.roar, 3 + pays)

    def test_b7_rivals_earn_nothing(self) -> None:
        self.begin()
        self.strike("rival", "lord", crit=1)
        self.assertEqual(self.roar, 3)

    def test_b7_a_new_turn_costs_1_and_2_if_nobody_attacked(self) -> None:
        self.begin()
        self.roar = 9
        self.side_begins(BLUE, 1)
        self.assertEqual(self.roar, 9, "turn 1 is free")
        self.strike("lord", "rival", landed=0)  # a miss is an attack
        self.side_begins(RED, 1)
        self.side_begins(BLUE, 2)
        self.assertEqual(self.roar, 8)
        self.side_begins(RED, 2)
        self.strike("lord", "rival", hitting_back=1)  # hitting back is not
        self.side_begins(BLUE, 3)
        self.assertEqual(self.roar, 6)

    def test_b7_traps_pay_on_our_turn(self) -> None:
        self.begin()
        self.spring()
        self.assertEqual(self.roar, 4)
        self.assertFalse(self.fall("rival", "wick", TRAP))
        self.assertEqual(self.roar, 5)

    def test_b7_traps_pay_on_the_rivals_turn_only_if_we_attacked(self) -> None:
        self.begin()
        self.side_begins(RED, 1)
        self.spring()
        self.fall("rival", "", TRAP)
        self.assertEqual(self.roar, 3)
        self.side_begins(BLUE, 1)
        self.strike("lord", "rival")
        self.side_begins(RED, 1)
        self.spring()
        self.fall("rival", "", TRAP)
        self.assertEqual(self.roar, 5)

    def test_b7_a_down_by_a_strike_is_paid_once(self) -> None:
        self.begin()
        self.strike("lord", "rival", felled=1)
        self.fall("rival", "lord", STRIKE)
        self.assertEqual(self.roar, 4)

    def test_b7_in_a_real_exchange(self) -> None:
        self.begin()
        self.put(lord=(3, 6), captain=(4, 6), orsa=(1, 6), kesh=(1, 7))
        self.stats("lord", skill=30, power=30)
        self.stats("captain", speed=0)
        self.attack("lord")
        self.assertNotIn(constant("PID_CAPTAIN"), [u.person for u in self.game.units("red")])
        self.assertIn(self.roar, (4, 5))  # 5 if it was a critical too


class Verdict(Crowd):
    def test_b9_answers_by_the_roar(self) -> None:
        self.begin()
        for roar, lives in ((0, False), (4, False), (5, True), (10, True)):
            self.roar = roar
            self.assertEqual(self.fall("kesh", "rival"), lives, f"roar {roar}")

    def _felled_by_a_rival(self, who: str, roar: int, animations: bool = False) -> None:
        """The captain takes who's last health on the rivals' turn."""
        game = self.begin(animations=animations)
        others = {"lord": (1, 1), "orsa": (1, 2), "kesh": (1, 3)}
        self.put(**{**others, who: (3, 6), "captain": (4, 6)})
        self.stats(who, health=1, speed=0, defense=0)
        self.stats("captain", skill=30, power=20)
        self.roar = roar
        game.point(8, 8)
        game.press("A", 40)
        game.choose("End")
        for i in range(400):
            if self.game.unit(who).health == 0:
                break
            game.press("A" if i % 2 else "B", 10)
        for i in range(12):
            game.wait(12)
            game.screenshot(f"crowd_verdict_{who}_{roar}_{i:02}")

    def test_b9_below_5_they_die(self) -> None:
        self._felled_by_a_rival("kesh", 4)
        self.assertTrue(self.game.unit("kesh").state & DEAD)

    def test_b9_at_5_they_live_and_leave_the_sand(self) -> None:
        self._felled_by_a_rival("kesh", 5)
        self.game.wait_for_turn()
        kesh = self.game.unit("kesh")
        self.assertTrue(kesh.alive)
        self.assertEqual(kesh.state & (HIDDEN | NOT_DEPLOYED), HIDDEN | NOT_DEPLOYED)
        wounded = self.game.read(self.game.place("gFighters") + 8 * (kesh.slot - 1) + 5, 1)[0]
        self.assertEqual(wounded, 1)
        self.game.point(*kesh.at)
        self.game.press("A", 40)
        self.assertIn("End", self.game.menu(), "their tile should be empty")

    def test_b11_the_noble_falls_and_lives_and_the_bout_goes_on(self) -> None:
        self._felled_by_a_rival("lord", 5)
        self.game.wait_for_turn()
        self.assertTrue(self.game.unit("lord").alive)
        self.assertNotEqual(self.game.message, "BOUT_LOST")
        self.assertEqual(self.game.turn, 2)

    def test_b11_the_noble_dies_and_the_run_ends(self) -> None:
        self._felled_by_a_rival("lord", 4)
        for _ in range(40):
            if self.game.message == "BOUT_LOST":
                return
            self.game.wait(20)
        self.fail("the bout went on")


class SureCrit(Crowd):
    def _face_to_face(self, off_balance: bool = True, **stats: int) -> Game:
        game = self.begin()
        self.put(lord=(3, 6), captain=(4, 6), orsa=(1, 6), kesh=(1, 7))
        self.stats("lord", skill=0, **{"power": 4, "speed": 4, **stats})
        self.stats("captain", max=60, health=60, speed=4, defense=2)
        if off_balance:
            self.off_balance("captain")
        return game

    def test_b88_costs_3_and_always_lands(self) -> None:
        self._face_to_face()
        before = self.game.unit("captain").health
        self.attack("lord", "Sure crit")
        self.assertEqual(self.roar, 0, "3 paid, and nothing earned for the critical")
        plain = 4 + 8 - 2  # power, steel sword, defense
        self.assertEqual(before - self.game.unit("captain").health, 2 * plain)

    def test_b88_pays_1_for_the_down(self) -> None:
        self._face_to_face()
        self.stats("captain", health=5)
        self.attack("lord", "Sure crit")
        self.assertEqual(self.roar, 1)

    def test_b88_only_against_someone_off_balance(self) -> None:
        game = self._face_to_face(off_balance=False)
        game.walk("lord", 3, 6)
        self.assertNotIn("Sure crit", game.menu())

    def test_b88_offers_only_rivals_off_balance(self) -> None:
        game = self._face_to_face()
        game.write(game.unit_address("rival") + 0x10, bytes((3, 7)))
        game.act("kesh", (1, 7))  # so that the game sees where the rival is
        health = game.unit("rival").health
        self.attack("lord", "Sure crit")
        self.assertEqual(game.unit("rival").health, health)
        self.assertLess(game.unit("captain").health, 60)

    def test_b88_not_with_less_than_3(self) -> None:
        game = self._face_to_face()
        self.roar = 2
        game.walk("lord", 3, 6)
        game.choose("Sure crit")
        game.screenshot("crowd_sure_crit_too_poor")
        self.assertEqual(game.message, "SURE_CRIT_POOR")
        self.assertEqual(self.roar, 2)

    def test_b88_changing_your_mind_is_free(self) -> None:
        game = self._face_to_face()
        game.walk("lord", 3, 6)
        game.choose("Sure crit")
        game.press("A", 40)
        game.screenshot("crowd_sure_crit_forecast")
        for _ in range(2):
            game.press("B", 40)
        self.assertIn("Attack", game.menu())
        game.choose("Attack")
        game.press("A", 40)
        game.press("A", 30)
        game.wait(300)
        self.assertEqual(self.roar, 3)


class Encore(Crowd):
    def test_b89_someone_who_has_gone_goes_again(self) -> None:
        game = self.begin()
        game.act("lord", (4, 5) if game.unit("wick").at != (4, 5) else (4, 6))
        self.roar = 4
        at = game.unit("lord").at
        self.open_map_menu(*at)
        game.screenshot("crowd_encore_menu")
        game.choose("Encore")
        self.assertEqual(self.roar, 1)
        self.assertFalse(game.unit("lord").state & MOVED)
        game.act("lord", (at[0] - 1, at[1]))
        self.assertEqual(game.unit("lord").at, (at[0] - 1, at[1]))

    def test_b89_picked_from_the_field(self) -> None:
        game = self.begin()
        game.act("kesh", (6, 1))
        game.act("lord", (3, 4))
        self.roar = 10
        self.open_map_menu(8, 8)
        game.choose("Encore")
        game.screenshot("crowd_encore_pick")
        game.press("A", 30)
        done = [who for who in ("kesh", "lord") if game.unit(who).state & MOVED]
        self.assertEqual(len(done), 1)
        self.assertEqual(self.roar, 7)

    def test_b89_once_a_turn(self) -> None:
        game = self.begin()
        self.roar = 10
        for _ in range(2):
            game.act("lord", (4, 6))
            self.open_map_menu(4, 6)
            game.choose("Encore")
        self.assertEqual(self.roar, 7)
        self.assertEqual(game.message, "ENCORE_USED")
        self.assertTrue(game.unit("lord").state & MOVED)

    def test_b89_not_below_4(self) -> None:
        game = self.begin()
        game.act("lord", (4, 6))
        self.assertEqual(self.roar, 3)
        self.open_map_menu(4, 6)
        game.choose("Encore")
        self.assertEqual(game.message, "ENCORE_POOR")
        game.screenshot("crowd_encore_too_poor")
        self.assertEqual(self.roar, 3)
        self.assertTrue(game.unit("lord").state & MOVED)

    def test_b89_comes_back_next_turn(self) -> None:
        game = self.begin()
        self.roar = 10
        game.act("lord", (4, 6))
        self.open_map_menu(4, 6)
        game.choose("Encore")
        self.side_begins(RED, 1)
        self.side_begins(BLUE, 2)
        self.roar = 10
        game.act("lord", (4, 6))
        self.open_map_menu(4, 6)
        game.choose("Encore")
        self.assertEqual(self.roar, 7)

    def test_b89_not_shown_while_nobody_has_gone(self) -> None:
        self.begin()
        self.assertNotIn("Encore", self.open_map_menu(8, 8))

    def test_b89_is_not_undone_by_switching_off(self) -> None:
        game = self.begin()
        self.roar = 10
        game.act("lord", (4, 6))
        self.open_map_menu(4, 6)
        game.choose("Encore")
        game.power_cycle()
        game.leave_title()
        game.wait_for_turn()
        self.assertEqual(self.roar, 7)
        self.assertFalse(game.unit("lord").state & MOVED)


if __name__ == "__main__":
    unittest.main()
