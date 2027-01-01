"""Weapons on the sand, the crowd's gifts and captains who kneel, in the real game: B8, B12, B18 and B19."""

import struct
import unittest

from resting import Rest, hold, item, pick, wait_page
from seeing import covered, sprites
from test_crowd import BLUE, RED
from test_whole_fight import TOUGH, Joined

from game import DEAD, STEPS, constant, symbol

STEEL_SWORD, IRON_LANCE, STEEL_AXE = 0x03, 0x14, 0x20
VULNERARY = 0x6C
TWO = bytes([STEEL_SWORD, 20, STEEL_SWORD, 19]) + bytes(6)
FALLEN, GIFT = 0, 1
TOLD = 6  # in struct Thrown, loot.h
Thing = tuple[int, int, tuple[int, int], int]  # which, uses left, where, and from what


class Loot(Joined):
    def setUp(self) -> None:
        super().setUp()
        self.game.is_captain("captain", True)

    def sand(self) -> list[Thing]:
        """What lies there."""
        data = self.game.read(self.game.place("gSand"), 14 * 8)
        found = (struct.unpack_from("<6B", data, i * 8) for i in range(14))
        return [(item, uses, (x, y), kind) for item, uses, x, y, kind, _ in found if item]

    def thrown(self) -> list[tuple[int, tuple[int, int], int]]:
        """What is in the air: which, where it lands, and on which turn."""
        data = self.game.read(self.game.place("gThrown"), 2 * 8)
        found = (struct.unpack_from("<8B", data, i * 8) for i in range(2))
        return [(item, (x, y), lands) for item, _, x, y, _, lands, _, _ in found if item]

    def put(self, item: int, at: tuple[int, int], uses: int = 20, kind: int = FALLEN) -> None:
        """Lay something down ourselves, in the last place."""
        self.game.write(self.game.place("gSand") + 13 * 8, bytes([item, uses, *at, kind, 0]))

    def icons(self) -> list[tuple[int, int]]:
        """Tiles with something of ours drawn on them, from what is on the screen."""
        sprites = self.game.read(0x07000000, 1024)
        found = []
        for y, x, look in (struct.unpack_from("<3H", sprites, i * 8) for i in range(128)):
            if 0x280 <= look & 0x3FF < 0x2A0 and look >> 12 == 10 and y & 0x300 != 0x200 and y & 0xFF < 160:
                found.append(((x & 0x1FF) // 16, (y & 0xFF) // 16))
        return found

    def fell(self, who: str = "lord", rival: str = "rival", at: tuple[int, int] = (5, 5)) -> None:
        """who brings a rival down with one blow."""
        self.game.stand(rival, at)
        self.game.set(rival, health=1, speed=0)
        self.game.attack(who, (at[0] - 1, at[1]), rival, "hit")

    def answer(self, word: str) -> None:
        for _ in range(60):
            if self.game.find_proc("sProc_Menu"):
                break
            self.game.wait(5)
        self.assertEqual(self.game.menu(), ["Finish them", "Spare them"])
        self.game.choose(word)
        for _ in range(60):  # past the box that says what we got
            if self.game.find_proc("sProcScr_CombatAction") == 0 and self.game.find_proc("ProcScr_Popup") == 0:
                break
            self.game.press("A", 5)

    def beat_captain(self, word: str) -> None:
        self.game.stand("captain", (5, 5))
        self.game.set("captain", health=1, speed=0)
        self.game.aim("lord", (4, 5), "captain")
        self.game.dice("hit")
        self.game.press("A", 30)
        self.answer(word)
        self.game.settle()


class OnTheSand(Loot):
    def test_b18_a_fallen_rival_leaves_their_weapon_with_the_uses_it_had(self) -> None:
        self.only("lord", "rival", "captain")
        self.game.carry("rival", IRON_LANCE, 17)
        self.fell()
        self.assertEqual(self.sand(), [(IRON_LANCE, 10, (5, 5), FALLEN)], "iron from a rival has ten uses left at most")
        self.game.wait(10)
        self.assertEqual(self.icons(), [(5, 5)])
        self.game.screenshot("loot_on_the_sand")

    def test_b18_ending_a_move_there_takes_it(self) -> None:
        self.only("lord", "kesh", "captain")
        self.put(IRON_LANCE, (4, 6), 17)
        self.game.act("kesh", (4, 6))
        self.game.screenshot("loot_taken")
        self.game.settle()
        self.assertIn((IRON_LANCE, 17), self.game.unit("kesh").items)
        self.assertEqual((self.sand(), self.icons()), ([], []))

    def test_b18_walking_over_it_does_not(self) -> None:
        self.only("lord", "kesh", "captain")
        self.put(IRON_LANCE, (3, 4))
        self.game.stand("kesh", (2, 4))
        self.game.stand("lord", (1, 8))
        self.game.act("kesh", (4, 4))
        self.assertEqual(len(self.sand()), 1)

    def test_b18_take_it_first_and_strike_with_it(self) -> None:
        self.only("lord", "kesh", "captain", "rival")
        self.game.carry("kesh", 0, 0)
        self.game.stand("rival", (5, 5))
        self.game.set("rival", **TOUGH)
        self.put(STEEL_SWORD, (4, 5))
        self.game.walk("kesh", 4, 5)
        self.assertNotIn("Attack", self.game.menu())
        self.game.screenshot("loot_take_command")
        self.game.choose("Take")
        self.game.wait(20)
        self.assertIn("Attack", self.game.menu())
        self.assertNotIn("Take", self.game.menu())
        self.game.press("B", 40)
        self.assertEqual(self.game.unit("kesh").at, (4, 5), "the walk can't be taken back")

    def test_b18_full_hands_leave_it_there(self) -> None:
        self.only("lord", "kesh", "captain")
        self.game.write(self.game.unit_address("kesh") + 30, bytes([STEEL_SWORD, 20] * 5))
        self.put(IRON_LANCE, (4, 6))
        self.game.walk("kesh", 4, 6)
        self.game.choose("Take")
        self.assertEqual(len(self.game.menu()), 5, "what they could leave for it")
        self.game.press("B", 30)
        self.game.choose("Wait")
        self.assertEqual(len(self.sand()), 1)

    def test_b18_rivals_walk_past_what_the_fallen_left(self) -> None:
        self.only("lord", "rival")
        self.game.stand("lord", (1, 8))
        self.game.end_turn()  # on the first they keep their distance
        self.game.stand("rival", (12, 8))
        x = 12 - self.move_of("rival")
        self.put(STEEL_AXE, (x, 8))
        self.game.end_turn()
        self.assertEqual(self.game.unit("rival").at, (x, 8))
        self.assertEqual(len(self.sand()), 1)

    def move_of(self, who: str) -> int:
        return self.game.read(self.game.u32(self.game.unit_address(who) + 4) + 0x12, 1)[0]

    def test_b18_two_who_fall_on_one_tile_leave_two_weapons(self) -> None:
        self.only("lord", "rival", "captain")
        self.put(STEEL_AXE, (5, 5))
        self.fell()
        places = [at for _, _, at, _ in self.sand()]
        self.assertEqual(len(set(places)), 2)
        for x, y in places:
            self.assertLessEqual(abs(x - 5) + abs(y - 5), 1)

    def test_b18_ours_drop_theirs_too_and_have_it_back_once_the_bout_is_over(self) -> None:
        """Whoever dies: their gear stays with the team (BREAK.md), which takes it from them then. Whoever the crowd
        spares never lets go of it, since the playtest of the first circuit."""
        for roar in (5, 4):
            with self.subTest(roar=roar):
                self.setUp()
                self.under_the_pillar()
                self.game.set("captain", **TOUGH)
                sword = self.game.unit("kesh").items[0]
                self.roar = roar
                self.game.end_turn()
                mine = [thing for thing in self.sand() if thing[2] == (7, 3)]
                self.assertEqual([thing[:2] for thing in mine], [sword] if roar == 4 else [])
                self.assertEqual(self.game.unit("kesh").items, [] if roar == 4 else [sword])
                self.tell("bout_end")
                self.assertEqual(self.sand(), [])
                self.assertEqual(self.game.unit("kesh").items, [sword])

    def test_b18_it_is_still_there_after_switching_off(self) -> None:
        self.only("lord", "rival", "captain")
        self.fell()
        before = self.sand()
        self.game.power_cycle()
        self.game.leave_title()
        self.game.wait_for_turn()
        self.assertEqual(self.sand(), before)
        self.assertEqual(self.icons(), [(5, 5)])

    def test_b18_the_drawing_is_whole_after_a_battle_with_animations(self) -> None:
        self.game.write(symbol("gPlaySt") + 0x42, b"\0")
        self.only("lord", "rival", "captain")
        self.put(STEEL_AXE, (2, 2))
        self.game.wait(10)
        before = self.drawing(13)
        self.assertTrue(any(before))
        self.fell()
        self.game.wait(10)
        self.assertEqual(self.drawing(13), before)
        self.game.end_turn()
        self.assertEqual(self.drawing(13), before)
        self.game.screenshot("loot_after_animations")

    def drawing(self, place: int) -> bytes:
        top = 0x06010000 + (0x280 + 2 * place) * 32
        return self.game.read(top, 64) + self.game.read(top + 0x400, 64) + self.game.read(0x05000200 + 10 * 32, 32)


class Gifts(Loot):
    def shout(self, roar: int = 8) -> None:
        """The last point comes from a blow, as it would."""
        self.only("lord", "captain", "rival", "rival_brute")
        self.game.stand("captain", (13, 1))
        self.game.stand("rival_brute", (13, 8))
        for who in ("captain", "rival_brute"):
            self.hold(who)
        self.roar = roar - 1
        self.fell()

    def test_b8_eight_roar_throws_a_gift_that_lands_a_turn_later(self) -> None:
        self.shout()
        self.assertEqual(self.roar, 8)
        ((gift, at, lands),) = self.thrown()
        self.assertEqual(lands, 2)
        self.assertEqual([thing for thing in self.sand() if thing[3] == GIFT], [], "not before the next turn")
        self.game.screenshot("loot_gift_in_the_air")
        self.game.end_turn()
        self.assertEqual(self.thrown(), [])
        self.assertIn((gift, at), [(item, where) for item, _, where, kind in self.sand() if kind == GIFT])
        self.game.screenshot("loot_gift_landed")

    def test_b8_its_message_waits_for_the_one_about_what_we_picked_up(self) -> None:
        self.only("lord", "captain", "rival")
        self.hold("rival")
        self.roar = 7
        self.game.stand("captain", (5, 5))
        self.game.set("captain", health=1, speed=0)
        self.game.aim("lord", (4, 5), "captain")
        self.game.dice("hit")
        self.game.press("A", 10)
        for _ in range(60):
            if self.game.find_proc("sProc_Menu"):
                break
            self.game.wait(5)
        self.game.choose("Finish them")
        shown, before = 0, 0
        for _ in range(500):
            now = self.popups()
            self.assertLessEqual(now, 1)
            shown += now > before
            before = now
            self.game.wait(2)
        self.assertEqual((shown, len(self.thrown())), (2, 1))

    def popups(self) -> int:
        procs, script = symbol("sProcArray"), symbol("ProcScr_Popup")
        return sum(self.game.u32(procs + i * 0x6C) == script for i in range(64))

    def test_b8_seven_is_not_enough(self) -> None:
        self.shout(7)
        self.assertEqual(self.thrown(), [])

    def test_b8_only_one_a_bout(self) -> None:
        self.shout()
        self.game.end_turn()
        self.roar = 7
        self.strike("lord", "captain", crit=1)
        self.assertEqual((self.roar, self.thrown()), (8, []))
        self.tell("bout_begin")
        self.roar = 7
        self.strike("lord", "captain", crit=1)
        self.assertEqual(len(self.thrown()), 1, "but one in the next")

    def test_b8_it_is_something_we_can_use(self) -> None:
        """Only swords and an axe can be swung here."""
        fitting = set(GIFTS.values())
        for seed in range(6):
            self.tell("bout_begin")
            self.game.write(symbol("gRNSeeds"), struct.pack("<3H", 7919 * seed + 1, 104 * seed, 31 * seed))
            self.roar = 7
            self.strike("lord", "captain", crit=1)
            ((gift, (x, y), _),) = self.thrown()
            self.assertIn(gift, fitting)
            self.assertNotIn((x, y), {unit.at for unit in self.game.units()})

    def test_b8_a_rival_can_take_it_too(self) -> None:
        self.only("lord", "rival")
        self.game.stand("lord", (1, 8))
        self.game.stand("rival", (13, 1))
        self.put(0x17, (13, 3), 10, GIFT)
        self.end()
        self.watch_popup("loot_rival_takes")
        self.game.wait_for_turn()
        self.assertEqual(self.game.unit("rival").at, (13, 3))
        self.assertIn((0x17, 10), self.game.unit("rival").items)
        self.assertEqual(self.sand(), [])

    def test_b165_a_rival_takes_a_gift_from_under_their_feet_and_goes_on(self) -> None:
        self.only("lord", "rival")
        self.game.stand("lord", (1, 8))
        self.game.stand("rival", (13, 1))
        self.put(0x17, (13, 1), 10, GIFT)
        self.end()
        self.watch_popup("loot_rival_takes_here")
        self.game.wait_for_turn()
        self.assertIn((0x17, 10), self.game.unit("rival").items)
        self.assertEqual(self.sand(), [])
        self.assertNotEqual(self.game.unit("rival").at, (13, 1))

    def test_b165_so_does_one_without_a_weapon(self) -> None:
        self.only("lord", "rival")
        self.game.stand("lord", (1, 8))
        self.game.stand("rival", (13, 1))
        self.game.set_state("rival", "disarmed")
        self.put(IRON_LANCE, (13, 1), 10)
        self.game.end_turn()
        self.assertEqual(self.game.state("rival", "disarmed"), 0)
        self.assertEqual(self.sand(), [])
        self.assertNotEqual(self.game.unit("rival").at, (13, 1))

    def test_b165_and_strikes_with_it_if_someone_is_in_reach(self) -> None:
        self.only("lord", "rival")
        self.game.stand("lord", (1, 8))
        self.game.set("lord", speed=0, max_health=60, health=60)
        self.game.stand("rival", (4, 8))
        self.game.set_state("rival", "disarmed")
        self.put(IRON_LANCE, (4, 8), 10)
        self.game.pass_turn("hit", "miss")
        self.assertEqual((self.game.state("rival", "disarmed"), self.sand()), (0, []))
        self.assertLess(self.game.unit("lord").health, 60)

    def test_b8_and_drops_it_again_when_they_fall(self) -> None:
        self.only("lord", "rival", "captain")
        self.game.write(self.game.unit_address("rival") + 30, bytes([IRON_LANCE, 9, 0x17, 10]))
        self.fell()
        self.assertEqual({thing[:2] for thing in self.sand()}, {(IRON_LANCE, 9), (0x17, 10)})

    def watch_popup(self, name: str) -> None:
        for _ in range(400):
            if self.game.find_proc("ProcScr_Popup"):
                self.game.wait(40)
                self.game.screenshot(name)
                return
            self.game.wait(2)
        self.fail("nothing was said")


GIFTS = {"silver sword": 0x04, "silver axe": 0x21, "elixir": 0x6D}


class Captains(Loot):
    def test_b12_finish_them_for_two_roar_and_their_weapon(self) -> None:
        self.only("lord", "captain", "rival")
        weapon = self.game.unit("captain").items[0]
        self.beat_captain("Finish them")
        self.assertEqual(self.roar, 3 + 1 + 2, "one for the down, two for the end")
        self.assertIn((weapon[0], 10), self.game.unit("lord").items, "iron from a rival has ten uses left at most")
        self.assertEqual(self.sand(), [])
        self.assertEqual(self.spared(), [])
        self.assertIsNone(self.here("captain"))

    def test_b12_spare_them_for_one_roar(self) -> None:
        self.only("lord", "captain", "rival")
        self.beat_captain("Spare them")
        self.assertEqual(self.roar, 3 + 1 - 1)
        self.assertEqual(len(self.game.unit("lord").items), 1, "they keep their weapon")
        self.assertEqual(self.sand(), [])
        self.assertEqual(self.spared(), [constant("PID_CAPTAIN")])
        self.assertIsNone(self.here("captain"))

    def test_b12_the_choice_waits_and_can_not_be_dodged(self) -> None:
        self.only("lord", "captain", "rival")
        self.game.stand("captain", (5, 5))
        self.game.set("captain", health=1, speed=0)
        self.game.aim("lord", (4, 5), "captain")
        self.game.dice("hit")
        self.game.press("A", 30)
        for _ in range(60):
            if self.game.find_proc("sProc_Menu"):
                break
            self.game.wait(5)
        self.game.wait(20)
        self.game.screenshot("loot_captain_kneels")
        for _ in range(3):
            self.game.press("B", 20)
        self.assertEqual(self.game.menu(), ["Finish them", "Spare them"])
        self.game.press("r", 40)
        self.game.screenshot("loot_captain_help")

    def test_b12_with_full_hands_the_weapon_stays_on_the_sand(self) -> None:
        self.only("lord", "captain", "rival")
        self.game.write(self.game.unit_address("lord") + 30, bytes([STEEL_SWORD, 20] * 5))
        self.beat_captain("Finish them")
        self.assertEqual([thing[2] for thing in self.sand()], [(5, 5)])

    def test_b12_a_captain_under_a_pillar_kneels_too(self) -> None:
        self.under_the_pillar()
        self.game.set("kesh", **TOUGH)
        self.end()
        self.wait_for_the_question()
        self.game.choose("Spare them")
        self.game.wait_for_turn()
        self.assertEqual(self.spared(), [constant("PID_CAPTAIN")])

    def test_b12_hitting_back_on_their_turn_asks_as_well(self) -> None:
        self.only("lord", "captain", "rival")
        self.game.stand("rival", (13, 8))
        self.hold("rival")
        self.game.stand("captain", (5, 5))
        self.game.stand("lord", (4, 5))
        self.game.set("lord", **TOUGH)
        self.game.set("captain", health=1)
        self.game.point(1, 1)
        self.game.press("A", 40)
        self.game.choose("End")
        for _ in range(60):
            if self.game.side == RED:
                break
            self.game.press("A", 4)
        self.game.dice("miss", "hit")
        self.wait_for_the_question()
        self.game.choose("Finish them")
        self.game.wait_for_turn()
        self.assertEqual(len(self.game.unit("lord").items), 2)

    def wait_for_the_question(self) -> None:
        for _ in range(600):
            if self.game.find_proc("sProc_Menu"):
                self.game.wait(20)
                self.assertEqual(self.game.menu(), ["Finish them", "Spare them"])
                return
            self.game.wait(4)
        self.game.screenshot("stuck")
        self.fail("nobody asked")

    def test_b12_a_captain_who_owes_us_holds_back_once(self) -> None:
        self.only("lord", "kesh", "wick", "captain")
        self.game.set_state("captain", "owes")
        self.roar = 0
        self.assertTrue(self.fall("kesh", "captain"))
        self.assertFalse(self.fall("wick", "captain"))

    def test_b12_an_ordinary_rival_does_not_kneel(self) -> None:
        self.only("lord", "captain", "rival")
        self.fell()
        self.assertEqual(self.game.side, BLUE)
        self.assertEqual(self.roar, 4)

    def spared(self) -> list[int]:
        count = self.game.read(self.game.place("gSparedCount"), 1)[0]
        data = self.game.read(self.game.place("gSpared"), 16)
        return [data[i * 2] for i in range(count)]


class Kinds(Loot):
    def test_b19_a_captains_bout_ends_when_the_captain_is_down(self) -> None:
        self.begin("captain")
        self.game.stand("wick", (1, 8))
        self.game.screenshot("loot_captains_goal")
        self.fell("kesh")
        self.assertFalse(self.game.message.startswith("BOUT_"), "an ordinary rival is not enough")
        self.game.stand("kesh", (1, 7))
        self.beat_captain("Finish them")
        self.assertEqual(self.game.message, "BOUT_WON")

    def test_b19_a_melee_goes_on_without_their_captain(self) -> None:
        self.only("lord", "captain", "rival")
        self.beat_captain("Finish them")
        self.assertNotEqual(self.game.message, "BOUT_WON")
        self.assertIsNotNone(self.here("rival"))
        self.assertFalse(self.game.unit("lord").state & DEAD)


if __name__ == "__main__":
    unittest.main()


class Saved(Loot):
    def test_b10_whoever_the_crowd_saves_keeps_their_weapon(self) -> None:
        for roar, keeps in ((5, True), (4, False)):
            with self.subTest(roar=roar):
                self.begin()
                self.game.is_captain("captain", True)
                self.under_the_pillar()
                self.game.set("captain", **TOUGH)
                sword = self.game.unit("kesh").items[0]
                self.roar = roar
                self.game.end_turn()
                left = [thing[:2] for thing in self.sand()]
                self.assertEqual((self.game.unit("kesh").items, left), ([sword], []) if keeps else ([], [sword]))

    def test_b18_a_grave_does_not_hide_what_the_dead_leave(self) -> None:
        self.under_the_pillar()
        self.game.set("captain", **TOUGH)
        self.roar = 0
        self.game.end_turn()
        ((_, _, at, _),) = self.sand()
        self.game.wait(20)
        self.assertIn(at, self.icons())
        self.assertNotIn(constant("GRAVE_TILE"), self.tiles())
        self.game.screenshot("fixes2_what_the_dead_leave")
        self.game.write(self.game.place("gSand"), bytes(14 * 8))
        self.game.wait(20)
        self.assertIn(constant("GRAVE_TILE"), self.tiles(), "once it is taken, their grave shows")

    def tiles(self) -> set[int]:
        sprites = self.game.read(0x07000000, 1024)
        found = (struct.unpack_from("<3H", sprites, i * 8) for i in range(128))
        return {look & 0x3FF for y, _, look in found if y & 0x300 != 0x200 and y & 0xFF < 160}


class Swapping(Loot):
    """Take with full hands: B167."""

    def carrying(self, who: str, *items: tuple[int, int]) -> None:
        held = b"".join(bytes(thing) for thing in items)
        self.game.write(self.game.unit_address(who) + 30, held.ljust(10, b"\0"))

    def leave(self, row: int) -> None:
        """Choose Take, and then that row of the list."""
        self.game.choose("Take")
        self.assertNotIn("Take", self.game.menu(), "the list is open")
        for _ in range(row):
            self.game.press("D", 8)
        self.game.press("A", 30)

    def ready(self, *items: tuple[int, int]) -> None:
        self.only("lord", "kesh", "captain", "rival")
        self.hold("rival")
        self.carrying("kesh", *items)

    def test_b167_the_one_picked_trades_places_with_the_one_on_the_sand(self) -> None:
        for row, stays in ((0, (STEEL_AXE, 7)), (1, (STEEL_SWORD, 20))):
            with self.subTest(row=row):
                self.setUp()
                self.ready((STEEL_SWORD, 20), (STEEL_AXE, 7))
                self.put(IRON_LANCE, (4, 6), uses=9)
                self.game.walk("kesh", 4, 6)
                self.leave(row)
                left = ((STEEL_SWORD, 20), (STEEL_AXE, 7))[row]
                self.assertEqual(self.game.unit("kesh").items, [stays, (IRON_LANCE, 9)])
                self.assertEqual([thing[:3] for thing in self.sand()], [(*left, (4, 6))])

    def test_b167_they_can_still_attack_with_it(self) -> None:
        self.ready((STEEL_AXE, 20), (STEEL_AXE, 19))
        self.game.stand("rival", (5, 5))
        self.put(STEEL_SWORD, (4, 5))
        self.game.walk("kesh", 4, 5)
        self.leave(0)
        self.assertIn("Attack", self.game.menu())

    def test_b167_b_changes_nothing(self) -> None:
        self.ready((STEEL_SWORD, 20), (STEEL_AXE, 7))
        self.put(IRON_LANCE, (4, 6))
        before = self.sand()
        self.game.walk("kesh", 4, 6)
        self.game.choose("Take")
        self.game.screenshot("swap_list")
        self.game.press("r", 40)
        self.game.screenshot("swap_help")
        self.game.press("B", 30)
        self.game.press("B", 30)
        self.assertIn("Take", self.game.menu())
        self.assertEqual(self.game.unit("kesh").items, [(STEEL_SWORD, 20), (STEEL_AXE, 7)])
        self.assertEqual(self.sand(), before)
        for _ in range(2):  # back to where they came from, and let go of them
            self.game.press("B", 60)
        self.game.walk("kesh", 4, 5)  # the step back is still free

    def test_b167_a_free_hand_is_never_asked(self) -> None:
        self.ready((STEEL_SWORD, 20), (VULNERARY, 3))
        self.put(IRON_LANCE, (4, 6))
        self.game.walk("kesh", 4, 6)
        self.game.choose("Take")
        self.assertEqual(len(self.game.unit("kesh").items), 3)
        self.assertEqual(self.sand(), [])

    def test_b167_an_item_trades_places_with_an_item_only(self) -> None:
        self.ready((STEEL_SWORD, 20), (STEEL_AXE, 7), (VULNERARY, 2))
        self.put(item("FIREBOMB"), (4, 6), uses=1, kind=GIFT)
        self.game.walk("kesh", 4, 6)
        self.game.choose("Take")
        self.assertEqual(len(self.game.menu()), 1, "no weapon is in the list")
        self.game.screenshot("swap_potion")
        self.game.press("A", 30)
        self.assertEqual(self.game.unit("kesh").items, [(STEEL_SWORD, 20), (STEEL_AXE, 7), (item("FIREBOMB"), 1)])
        self.assertEqual([thing[:3] for thing in self.sand()], [(VULNERARY, 2, (4, 6))])

    def test_b167_waiting_there_leaves_it_and_it_is_back_after_the_bout(self) -> None:
        self.ready((STEEL_SWORD, 20), (STEEL_AXE, 7))
        self.put(IRON_LANCE, (4, 6), uses=9)
        self.game.walk("kesh", 4, 6)
        self.leave(0)
        self.game.choose("Wait")
        self.game.settle()
        self.assertEqual([thing[0] for thing in self.sand()], [STEEL_SWORD])
        self.tell("bout_end")
        self.assertEqual(self.sand(), [])
        self.assertEqual(self.game.unit("kesh").items, [(STEEL_AXE, 7), (IRON_LANCE, 9), (STEEL_SWORD, 20)])

    def test_b167_nothing_is_lost_if_more_comes_back_than_they_can_hold(self) -> None:
        full = (STEEL_SWORD, 20), (STEEL_AXE, 7), (VULNERARY, 2), (item("BIG_BELT"), 1), (STEEL_AXE, 6)
        self.ready(*full)
        self.put(IRON_LANCE, (4, 6), uses=9)
        self.game.walk("kesh", 4, 6)
        self.leave(0)
        self.tell("bout_end")
        self.assertEqual(len(self.game.unit("kesh").items), 5)
        self.assertEqual([thing[:2] for thing in self.sand()], [(STEEL_SWORD, 20)], "it waits for the rack")
        self.tell("bout_won")
        rack = self.game.read(self.game.place("gRun"), 256)
        self.assertIn(bytes([STEEL_SWORD, 20]), rack)

    def test_b167_a_rival_without_a_weapon_leaves_ours(self) -> None:
        """They would take the same lance if it were a rival's."""
        for ours in (True, False):
            with self.subTest(ours=ours):
                self.setUp()
                self.ready((IRON_LANCE, 20), (STEEL_AXE, 7))
                self.game.stand("kesh", (8, 5))
                self.put(STEEL_SWORD, (9, 6))
                self.game.walk("kesh", 9, 6)
                self.leave(0)
                self.game.choose("Wait")
                self.game.settle()
                if not ours:
                    self.put(IRON_LANCE, (9, 6))
                self.game.stand("lord", (1, 2))
                self.game.stand("kesh", (1, 1))
                self.game.stand("rival", (8, 6))
                self.game.set_state("rival", "held", 0)
                self.game.set_state("rival", "disarmed", 1)
                self.assertEqual([thing[:3] for thing in self.sand()], [(IRON_LANCE, 20, (9, 6))])
                self.game.end_turn()
                self.assertEqual(len(self.sand()), int(ours))


class Hands(Loot):
    def carrying(self, who: str, items: bytes) -> None:
        self.game.write(self.game.unit_address(who) + 30, items.ljust(10, b"\0"))

    def test_b28_a_third_weapon_stays_on_the_sand(self) -> None:
        self.only("lord", "kesh", "captain")
        self.carrying("kesh", TWO)
        self.put(IRON_LANCE, (4, 6))
        self.game.walk("kesh", 4, 6)
        self.game.choose("Take")
        self.assertEqual(len(self.game.menu()), 2, "it asks for one of the two")
        self.game.press("B", 30)
        self.game.choose("Wait")
        self.game.settle()
        self.assertEqual((len(self.sand()), len(self.game.unit("kesh").items)), (1, 2))

    def test_b28_a_vulnerary_is_not_a_weapon(self) -> None:
        self.only("lord", "kesh", "captain")
        self.carrying("kesh", bytes([STEEL_SWORD, 20, VULNERARY, 3]))
        self.put(IRON_LANCE, (4, 6))
        self.game.act("kesh", (4, 6))
        self.game.settle()
        self.assertEqual((self.sand(), len(self.game.unit("kesh").items)), ([], 3))

    def test_b28_nor_does_a_captains_weapon_make_three(self) -> None:
        self.only("lord", "captain", "rival")
        self.carrying("lord", TWO)
        self.beat_captain("Finish them")
        self.assertEqual([thing[2] for thing in self.sand()], [(5, 5)])
        self.assertEqual(len(self.game.unit("lord").items), 2)

    def test_b18_two_who_fall_on_one_tile_both_leave_theirs(self) -> None:
        """The playtest saw one of two vanish. With the first one's still ours, and with two of the second's."""
        self.only("lord", "rival", "captain")
        self.put(STEEL_AXE, (5, 5))
        self.game.write(self.game.place("gSand") + 13 * 8 + 5, b"\2")
        self.game.write(self.game.unit_address("rival") + 30, bytes([IRON_LANCE, 9, STEEL_SWORD, 9]))
        self.fell()
        self.assertEqual({thing[0] for thing in self.sand()}, {STEEL_AXE, IRON_LANCE, STEEL_SWORD})
        self.assertEqual(len({thing[2] for thing in self.sand()}), 3)


class Colors(Loot):
    def test_b18_what_lies_there_keeps_its_colors_after_a_page(self) -> None:
        """They turned black, or blue."""
        for command in ("Team", "Classes"):
            with self.subTest(command):
                self.setUp()
                self.only("lord", "captain")
                self.put(STEEL_AXE, (5, 5))
                self.game.wait(10)
                colors = self.game.read(0x05000200 + 10 * 32, 32)
                self.assertTrue(any(colors))
                self.game.write(self.game.place("gRun") + 4, bytes([STEPS.index("FIGHT")]))
                self.game.point(*self.game._empty_spot())
                self.game.press("A", 40)
                self.game.choose("Guide")
                self.game.choose(command)
                self.game.wait(60)
                for _ in range(6):
                    self.game.press("B", 20)
                self.game.wait(60)
                self.assertTrue(self.game.is_our_turn())
                self.game.screenshot("fixes2_after_a_page")
                self.assertEqual(self.icons(), [(5, 5)])
                self.assertEqual(self.game.read(0x05000200 + 10 * 32, 32), colors)


class OverAWeapon(Loot):
    def carrying(self, who: str, *items: int) -> None:
        self.game.write(self.game.unit_address(who) + 30, b"".join(bytes([i, 20]) for i in items).ljust(10, b"\0"))

    def test_b18_attacking_over_a_weapon_leaves_it(self) -> None:
        """The menu has Take as well, and it wasn't chosen."""
        self.only("lord", "captain", "rival")
        self.hold("rival")
        self.game.set("rival", health=40, max_health=40)
        self.put(STEEL_AXE, (4, 5))
        self.game.stand("rival", (5, 5))
        self.game.attack("lord", (4, 5), "rival", "hit", "miss")
        self.assertIn(STEEL_AXE, [thing for thing, *_ in self.sand()])
        self.assertNotIn(STEEL_AXE, [thing for thing, _ in self.game.unit("lord").items])

    def test_b28_a_second_item_stays_on_the_sand(self) -> None:
        for holds, takes in (((STEEL_AXE,), True), ((STEEL_AXE, VULNERARY), False)):
            with self.subTest(holds):
                self.begin()
                self.only("lord", "kesh", "captain")
                self.carrying("kesh", *holds)
                self.put(item("FIREBOMB"), (4, 6), kind=1)
                self.game.act("kesh", (4, 6))
                self.game.settle()
                self.assertEqual(len(self.game.unit("kesh").items), 2)
                self.assertEqual(self.sand() == [], takes)


class Captain(Loot):
    def test_b19_a_captains_weapon_that_goes_to_the_rack_is_told(self) -> None:
        self.only("lord", "captain", "rival")
        self.hold("rival")
        self.carrying_two()
        self.game.stand("captain", (5, 5))
        self.game.set("captain", health=1, speed=0)
        self.game.aim("lord", (4, 5), "captain")
        self.game.dice("hit")
        self.game.press("A", 30)
        for _ in range(60):
            if self.game.find_proc("sProc_Menu"):
                break
            self.game.wait(5)
        self.game.choose("Finish them")
        said = set()
        for _ in range(60):
            said.add(self.game.message)
            if "CAPTAIN_WEAPON" in said:
                self.game.wait(20)
                self.game.screenshot("fixes4_captains_weapon")
                break
            self.game.wait(3)
        self.assertIn("CAPTAIN_WEAPON", said)

    def carrying_two(self) -> None:
        two = bytes([STEEL_SWORD, 20, STEEL_SWORD, 20])
        self.game.write(self.game.unit_address("lord") + 30, two.ljust(10, b"\0"))


class Kneeling(Loot):
    def kneel(self, at: tuple[int, int]) -> None:
        self.only("lord", "captain", "rival", "orsa", "kesh")
        self.hold("rival")
        self.game.stand("captain", at)
        self.game.set("captain", health=1, speed=0)
        self.game.stand("lord", (at[0] - 1, at[1]))
        self.game.aim("lord", (at[0] - 1, at[1]), "captain")
        self.game.dice("hit")
        self.game.press("A", 30)
        for _ in range(60):
            if self.game.find_proc("sProc_Menu"):
                break
            self.game.wait(5)
        self.game.wait(10)
        self.assertEqual(self.game.menu(), ["Finish them", "Spare them"])

    def test_b12_the_captain_is_seen_while_the_crowd_waits(self) -> None:
        for at in ((5, 5), (7, 4), (3, 7), (10, 3)):
            with self.subTest(at):
                self.begin()
                self.kneel(at)
                there = [
                    one
                    for one in sprites(self.game)
                    if abs(one[0] - at[0] * 16) <= 8 and at[1] * 16 - one[1] in (0, 16)
                ]
                self.assertTrue(there, "nobody is drawn there")
                self.assertFalse(covered(self.game, at), "under the menu")
                self.assertFalse(covered(self.game, self.game.unit("lord").at), "who struck is under the menu")
                self.game.screenshot(f"fixes5_kneels_{at[0]}_{at[1]}")
                self.game.choose("Finish them")
                self.game.settle()
                self.assertEqual([one for one in sprites(self.game) if one in there and one[4] == 13], [])

    def test_b40_the_question_covers_nobody_if_there_is_room(self) -> None:
        self.only("lord", "captain", "orsa", "kesh")
        for who, at in (("lord", (6, 4)), ("orsa", (7, 5)), ("kesh", (8, 4)), ("captain", (9, 5))):
            self.game.stand(who, at)
        self.game.point(1, 8)
        self.game.press("A", 40)
        self.game.choose("Suspend")
        self.game.wait(60)
        box = [one for one in sprites(self.game) if one[3] == 0 and one[1] < 150 and 24 < one[0] < 216]
        self.game.screenshot("fixes5_suspend")
        self.assertTrue(box)
        self.assertEqual([one for one in box if 56 <= one[1] < 96], [])


class Gift(Loot):
    def blow(self, last: bool) -> tuple[bool, bool]:
        """The noble's kill brings the roar to eight, and it is the last blow or it isn't. Whether the bout is won
        after it, and whether anyone was told of a gift."""
        self.begin()
        self.only("lord", "rival", *(() if last else ("rival_brute",)))
        self.hold("rival")
        self.roar = 7
        self.game.stand("rival", (5, 5))
        self.game.set("rival", health=1, speed=0)
        self.game.aim("lord", (4, 5), "rival")
        self.game.dice("crit")
        self.game.press("A", 5)
        won = told = False
        for _ in range(150):
            won |= self.game.message == "BOUT_WON"
            told |= bool(self.thrown()) and self.game.read(self.game.place("gThrown") + TOLD, 1) == b"\1"
            self.game.wait(2)
        self.assertEqual(self.roar, 8)
        return won, told

    def test_b8_a_gift_for_the_last_blow_is_not_announced(self) -> None:
        self.assertEqual(self.blow(last=True), (True, False))
        self.assertEqual(self.thrown(), [])

    def test_b8_any_other_gift_still_is(self) -> None:
        self.assertEqual(self.blow(last=False), (False, True))
        self.assertEqual(len(self.thrown()), 1)


class RedLine(unittest.TestCase):
    def test_b28_the_words_beside_the_red_ones_keep_their_colors(self) -> None:
        game = Rest.at("SHOP", won=2, seed=1)
        self.addCleanup(game.close)
        wait_page(game)
        for who in ("lord", "orsa", "kesh"):
            hold(game, who, (STEEL_SWORD, 20), (STEEL_AXE, 20))
        game.write(game.place("gRun") + 14, bytes([STEEL_SWORD, 20] * 4))
        game.write(game.place("gRun") + 12, b"\x63\0")
        pick(game, "Buy")
        wait_page(game, "Buy")
        pick(game, "Steel Axe")
        wait_page(game, "Who takes it")
        pick(game, "Orsa")
        seen = wait_page(game, "room")
        self.assertIn("Rack is full. It is lost!", seen.about[1])
        self.assertIn("Uses", seen.about[1])
        game.wait(20)
        game.screenshot("fixes5_red_line")
        usual, red = (struct.unpack("<16H", game.read(0x05000000 + place * 32, 32)) for place in (0, 8))
        self.assertEqual(red[1:13], usual[1:13])
        self.assertNotEqual(red[13:], usual[13:])
