"""The crowd, in the real game: B6, B7, B9, B11, B88 and B89."""

import struct
import unittest
from typing import cast

from building import PASTS
from fighting import Fight
from test_classes import Powers

from game import DEAD, MOVED, names, symbol

HIDDEN, NOT_DEPLOYED = 0x1, 0x8
BLUE, RED = 0, 0x80
STRIKE, TRAP = 0, 1  # how someone fell, from fight.h
OTHERS = {"orsa", "kesh", "wick", "rival", "rival_brute", "rival_blade", "rival_archer"}

METER = 0xB148  # its first tile, and its set of colors


class Crowd(unittest.TestCase):
    def begin(self, fight: str = "first", animations: bool = False) -> Fight:
        self.game = cast(Fight, Fight.start(fight, animations))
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
        """Which way the thumb on the meter points, from what is on the screen."""
        if plate := self.plate():
            for way, name in (("up", "LIVES"), ("down", "DIES")):
                picture = self.game.read(names()["places"][f"gPicture_{name}"], 128)
                if plate[:64] + plate[192:256] == picture:
                    return way
        return "none"

    def plate(self) -> bytes:
        """What the meter looks like now, two rows of 6 tiles. Empty if it isn't on the screen."""
        sprites = self.game.read(0x07000000, 1024)
        for y, x, look in (struct.unpack_from("<3H", sprites, i * 8) for i in range(128)):
            if look & 0xF3FF == METER and y & 0x300 != 0x200 and y & 0xFF < 16 and x & 0x1FF == 104:
                return self.game.read(0x06012900, 192) + self.game.read(0x06012D00, 192)
        return b""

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

    def duel(self, who: str = "lord", keep: set[str] | None = None, animations: bool = False) -> Fight:
        """who and the captain face to face at 3, 6 and 4, 6, with only those in keep besides. Both have 40
        health, and neither strikes twice."""
        game = self.begin(animations=animations)
        game.is_captain("captain", False)
        game.remove(*sorted(OTHERS - {who} - (keep or set())))
        if who != "lord":
            game.stand("lord", (1, 1))
        game.stand(who, (3, 6))
        game.stand("captain", (4, 6))
        for name in (who, "captain"):
            game.set(name, max_health=40, health=40, speed=4)
        return game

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

    def test_b6_the_number_is_shown(self) -> None:
        game = self.begin()
        seen = set()
        for roar in range(11):
            self.roar = roar
            game.wait(4)
            seen.add(self.plate())
        self.assertNotIn(b"", seen)
        self.assertEqual(len(seen), 11, "each roar should look different")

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
        self.game.write(self.game.place("gPasts") + 1, b"\0")  # two Performers would get one more roar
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
        for dice, health, pays in (("hit", 40, 0), ("miss", 40, 0), ("hit", 1, 1), ("crit", 40, 1), ("crit", 1, 2)):
            with self.subTest(dice, health=health):
                game = self.duel()
                game.set("captain", health=health)
                game.set("lord", skill=10)  # their chance to crit
                game.attack("lord", (3, 6), "captain", dice, "miss")
                self.assertEqual(self.roar, 3 + pays)

    def test_b7_in_a_real_turn(self) -> None:
        """Hitting back pays nothing, and a turn with an attack costs 1."""
        game = self.duel()
        self.roar = 9
        game.set("captain", speed=4)
        game.attack("lord", (3, 6), "captain", "hit", "miss")
        self.assertEqual(self.roar, 9)
        game.pass_turn("miss", "crit")
        self.assertEqual(self.roar, 8)
        self.assertLess(game.unit("captain").health, 32, "our noble should have hit back")
        game.pass_turn("miss", "miss")
        self.assertEqual(self.roar, 6)


class Verdict(Crowd):
    def test_b9_answers_by_the_roar(self) -> None:
        self.begin()
        for roar, lives in ((0, False), (4, False), (5, True), (10, True)):
            self.roar = roar
            self.assertEqual(self.fall("kesh", "rival"), lives, f"roar {roar}")

    def _fells(self, who: str, roar: int, animations: bool = False) -> Fight:
        """The captain takes who's last health on the rivals' turn."""
        game = self.duel(who, {"orsa"}, animations)
        game.set(who, health=1)
        self.roar = roar
        game.point(8, 8)
        game.press("A", 40)
        game.choose("End")
        for _ in range(60):
            if game.side == RED:
                break
            game.press("A", 4)
        game.dice("hit")
        for _ in range(600):
            if game.unit(who).state & (DEAD | NOT_DEPLOYED):
                break
            game.wait(4)
        game.wait(20)
        self.verdict = game.message
        where, held = game.side, 0
        while game.find_proc("ProcScr_Popup") and held < 300:
            game.wait(10)
            held += 10
            if held % 40 == 0:
                game.screenshot(f"crowd_verdict_{who}_{roar}_{held}")
        self.assertGreaterEqual(held, 60, "the verdict should stay long enough to read")
        self.assertEqual((game.side, where), (RED, RED), "the fight should wait for it")
        return game

    def test_b9_below_5_they_die(self) -> None:
        game = self._fells("kesh", 4)
        self.assertEqual(self.verdict, "VERDICT_DIES")
        self.assertTrue(game.unit("kesh").state & DEAD)

    def test_b9_at_5_they_live_and_leave_the_sand(self) -> None:
        game = self._fells("kesh", 5)
        self.assertEqual(self.verdict, "VERDICT_LIVES")
        game.wait_for_turn()
        kesh = game.unit("kesh")
        self.assertTrue(kesh.alive)
        self.assertEqual(kesh.state & (HIDDEN | NOT_DEPLOYED), HIDDEN | NOT_DEPLOYED)
        self.assertEqual(game.state("kesh", "wounded"), 1)
        self.assertIn("End", self.open_map_menu(*kesh.at), "their tile should be empty")

    def test_b9_with_battle_animations(self) -> None:
        game = self._fells("kesh", 5, animations=True)
        game.wait_for_turn()
        self.assertTrue(game.unit("kesh").alive)
        self.assertEqual(self.finger(), "down", "3 are left after a turn without an attack")

    def test_b9_felled_by_a_hit_back_on_our_own_turn(self) -> None:
        for roar in (4, 5):
            with self.subTest(roar=roar):
                game = self.duel("kesh", {"orsa"})
                game.set("kesh", health=1)
                self.roar = roar
                game.attack("kesh", (3, 6), "captain", "miss", "hit")
                game.wait_for_turn()
                kesh = game.unit("kesh")
                self.assertEqual(kesh.alive, roar == 5)
                self.assertTrue(kesh.state & HIDDEN, "nobody at 0 health stands on the sand")
                self.assertIn("End", self.open_map_menu(3, 6))

    def test_b11_the_noble_falls_and_lives_and_the_bout_goes_on(self) -> None:
        game = self._fells("lord", 5)
        game.wait_for_turn()
        self.assertTrue(game.unit("lord").alive)
        self.assertEqual((game.message == "BOUT_LOST", game.turn), (False, 2))

    def test_b11_the_noble_dies_and_the_run_ends(self) -> None:
        game = self._fells("lord", 4)
        self._bout_is_lost(game)

    def test_b11_nobody_left_standing_is_a_loss(self) -> None:
        """Even if the crowd let the last one live."""
        game = self._fells("lord", 5)
        game.wait_for_turn()
        game.set("orsa", health=1, speed=0)
        game.stand("orsa", (3, 6))
        self.roar = 5
        game.point(8, 8)
        game.press("A", 40)
        game.choose("End")
        for _ in range(60):
            if game.side == RED:
                break
            game.press("A", 4)
        game.dice("hit")
        self._bout_is_lost(game)
        self.assertTrue(game.unit("orsa").alive)

    def _bout_is_lost(self, game: Fight) -> None:
        for _ in range(80):
            if game.message == "BOUT_LOST":
                return
            game.wait(10)
        self.fail("the bout went on")


class SureCrit(Crowd):
    def _face_to_face(self, off_balance: bool = True) -> Fight:
        game = self.duel()
        game.set("captain", speed=4)
        if off_balance:
            game.set_state("captain", "offBalance")
        return game

    def _take_it(self, game: Fight, *dice: str) -> None:
        game.walk("lord", 3, 6)
        game.choose("Sure crit")
        game.press("A", 30)  # the weapon
        game.strike(*dice)

    def test_b88_costs_3_and_always_lands(self) -> None:
        game = self._face_to_face()
        game.walk("lord", 3, 6)
        game.screenshot("crowd_sure_crit_menu")
        game.choose("Sure crit")
        game.press("A", 30)
        ours, _ = game.forecast()
        self.assertEqual((ours.hit, ours.crit), (100, 100))
        self.assertEqual(self.roar, 3, "looking is free")
        game.screenshot("crowd_sure_crit_forecast")
        before = game.unit("captain").health
        game.strike("miss", "miss")
        self.assertEqual(self.roar, 0, "3 paid, and nothing earned for the critical")
        self.assertGreater(before - game.unit("captain").health, ours.damage)

    def test_b88_pays_1_for_the_down(self) -> None:
        game = self._face_to_face()
        game.set("captain", health=1)
        self._take_it(game)
        self.assertEqual(self.roar, 1)

    def test_b88_a_second_strike_is_an_ordinary_one(self) -> None:
        game = self._face_to_face()
        game.set("captain", speed=0)
        self.roar = 9
        self._take_it(game, "miss", "miss")  # neither die is for the first strike
        self.assertEqual(self.roar, 6)

    def test_b88_only_against_someone_off_balance(self) -> None:
        game = self._face_to_face(off_balance=False)
        game.walk("lord", 3, 6)
        self.assertNotIn("Sure crit", game.menu())

    def test_b88_offers_only_rivals_off_balance(self) -> None:
        for off, steady in (("captain", "rival"), ("rival", "captain")):
            with self.subTest(off):
                game = self.duel(keep={"rival"})
                game.stand("rival", (3, 7))
                game.set("rival", health=30, max_health=30)
                game.set_state(off, "offBalance")
                before = game.unit(steady).health
                self._take_it(game, "miss")
                self.assertEqual(game.unit(steady).health, before)
                self.assertEqual(self.roar, 0)

    def test_b88_not_with_less_than_3(self) -> None:
        game = self._face_to_face()
        self.roar = 2
        game.walk("lord", 3, 6)
        self.assertNotIn("Sure crit", game.menu(), "never offered to who can't pay")

    def test_b88_changing_your_mind_is_free(self) -> None:
        game = self._face_to_face()
        game.walk("lord", 3, 6)
        game.choose("Sure crit")
        game.press("A", 40)
        for _ in range(2):
            game.press("B", 40)
        self.assertIn("Attack", game.menu())
        game.choose("Attack")
        game.press("A", 40)
        self.assertLess(game.forecast()[0].crit, 100)
        game.strike("sure", "miss")  # off balance, so only the critical is rolled
        self.assertEqual(self.roar, 3)

    def test_b88_rivals_cant_buy_one(self) -> None:
        game = self._face_to_face(off_balance=False)
        game.set_state("lord", "offBalance")
        self.roar = 10
        game.pass_turn("hit", "miss")
        self.assertEqual(self.roar, 8, "only the new turn costs anything")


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


class Roar(Powers):
    def crowded(self, health: int = 1) -> Fight:
        """Wick's next critical that downs someone pays for being both, for a Hero, a Show-Off and two firsts."""
        game = self.begin(wick=(3, 4), moth=(12, 1), rival=(4, 4), rival_blade=(12, 6))
        self.make("wick", "Blade", "Hero", weapon="PEACOCK_SWORD")
        game.write(game.place("gPasts") + 1, bytes([1 << (PASTS.index("PERFORMER") - 1)] * 2))
        game.set("rival", health=health)
        self.roar = 1
        return game

    def test_b7_one_attack_gives_4_at_most(self) -> None:
        game = self.crowded()
        game.attack("wick", (3, 4), "rival", "hit crit")
        self.assertEqual(self.roar, 5)

    def test_b7_the_next_attack_starts_from_nothing(self) -> None:
        game = self.crowded()
        game.set("rival_blade", health=1)
        game.attack("wick", (3, 4), "rival", "hit crit")
        self.make("moth", "Blade")
        game.stand("moth", (12, 5))
        game.attack("moth", (12, 5), "rival_blade", "hit crit")
        self.assertGreaterEqual(self.roar, 7)

    def test_b7_a_trap_after_an_attack_still_pays_when_switched_off_between(self) -> None:
        """What one attack may pay ends with it, and nothing of it is left after power comes back."""
        for off in (False, True):
            with self.subTest(off):
                game = self.crowded()
                game.attack("wick", (3, 4), "rival", "hit crit")
                if off:
                    game.power_cycle()
                    game.leave_title()
                    game.wait_for_turn()
                before = self.roar
                game.call("Crowd_Cheer", 1)
                self.assertEqual(self.roar, before + 1)

    def test_b7_your_thumb_comes_on_top(self) -> None:
        game = self.crowded()
        game.stand("rival", (12, 3))
        game.is_captain("rival", True)
        game.stand("rival", (4, 4))
        game.aim("wick", (3, 4), "rival")
        game.dice("hit crit")
        game.press("A", 30)
        for _ in range(60):
            if game.find_proc("sProc_Menu"):
                break
            game.wait(10)
        self.assertEqual(self.roar, 5)
        game.choose("Finish them")
        game.settle()
        self.assertEqual(self.roar, 7)
