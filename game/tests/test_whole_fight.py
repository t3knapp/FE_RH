"""The first real fight with all its pieces at once: rules, crowd, floor, traps and rivals, each hearing the others.

What a single piece does alone is in its own file. Here nobody tells a moment by hand: real pillars fall, real traps
spring, and the rivals decide for themselves.
"""

import unittest

from fighting import Fight
from test_crowd import BLUE, HIDDEN, NOT_DEPLOYED, RED, Crowd
from test_floor import FIRST_ROW, RUBBLE, Floor

from game import DEAD, MOVED, constant, symbol

HAS_ACTED = 0x400  # the game's own mark on a rival who had their go
TOUGH = {"max_health": 60, "health": 60}


class Joined(Floor, Crowd):
    def end(self) -> None:
        """End our turn, and stop as soon as it is the rivals'."""
        self.game.point(*self.game._empty_spot())
        self.game.press("A", 40)
        self.game.choose("End")
        for _ in range(60):
            if self.game.side == RED:
                return
            self.game.press("A", 4)
        self.fail("our turn never ended")

    def verdicts(self) -> list[str]:
        """Let the rivals' turn and the floor play out, without pressing anything. What the crowd said meanwhile."""
        said: list[str] = []
        shown = False
        for _ in range(1500):
            up = self.game.find_proc("ProcScr_Popup") != 0
            if up and not shown:
                self.game.wait(40)  # until its words are there
                said.append(self.game.message)
                self.game.screenshot(f"join1_{said[-1].lower()}")
            shown = up
            if self.game.side == BLUE or self.game.message.startswith("BOUT_"):
                return said
            self.game.wait(4)
        self.fail("the rivals' turn never ended")

    def under_the_pillar(self, health: int = 5) -> None:
        """Kesh and a held captain stand where the pillar will land. Orsa pushes it, and is safe."""
        self.only("lord", "orsa", "kesh", "captain", "rival")
        self.game.stand("rival", (13, 8))
        self.game.set("rival", **TOUGH)
        self.hold("rival")
        self.game.stand("captain", (10, 3))
        self.game.set("captain", health=health)
        self.hold("captain")
        self.game.stand("lord", (1, 8))
        self.game.stand("kesh", (7, 3))
        self.game.set("kesh", health=health)
        self.push("orsa", (5, 3))

    def note_an_attack(self) -> None:
        """As if one of ours had attacked this turn. gCrowd.attacked is the second byte."""
        self.game.write(self.game.place("gCrowd") + 1, b"\1")

    def away(self, who: str) -> None:
        """Spared: alive with nothing left, and not on the sand."""
        unit = self.game.unit(who)
        self.assertEqual((unit.health, unit.state & (DEAD | HIDDEN | NOT_DEPLOYED)), (0, HIDDEN | NOT_DEPLOYED))


class PillarsAndTheCrowd(Joined):
    def test_b9_the_crowd_judges_whoever_a_pillar_fells(self) -> None:
        for roar, said in ((4, "VERDICT_DIES"), (5, "VERDICT_LIVES")):
            with self.subTest(roar=roar):
                self.setUp()
                self.under_the_pillar()
                self.roar = roar
                self.end()
                self.assertEqual(self.verdicts(), [said])
                self.game.wait_for_turn()
                if roar == 5:
                    self.away("kesh")
                    self.assertEqual(self.game.state("kesh", "wounded"), 1)
                else:
                    self.assertFalse(self.game.unit("kesh").alive)

    def test_b7_a_rival_under_a_pillar_pays_only_if_we_attacked(self) -> None:
        for attacked, left in ((False, 6), (True, 8)):
            with self.subTest(attacked=attacked):
                self.setUp()
                self.under_the_pillar()
                self.game.set("kesh", **TOUGH)
                self.roar = 8
                if attacked:
                    self.note_an_attack()
                self.game.end_turn()
                self.assertIsNone(self.here("captain"))
                self.assertEqual(self.roar, left)

    def test_b9_the_roar_a_fallen_rival_pays_can_save_ours_under_the_same_pillar(self) -> None:
        self.under_the_pillar()
        self.roar = 4
        self.note_an_attack()
        self.end()
        self.assertEqual(self.verdicts(), ["VERDICT_LIVES"])

    def test_b9_someone_spared_stays_away_for_the_rest_of_the_bout(self) -> None:
        self.under_the_pillar()
        self.roar = 10
        self.game.end_turn()
        self.away("kesh")
        self.game.stand("rival", (5, 5))
        self.game.attack("orsa", (4, 5), "rival", "hit", "miss")
        self.game.end_turn()
        self.away("kesh")
        self.game.power_cycle()
        self.game.leave_title()
        self.game.wait_for_turn()
        self.away("kesh")
        self.game.end_turn()
        self.away("kesh")


class OneEnding(Joined):
    """B11, when the last ones fall together."""

    def both_fall(self, *others: str, roar: int) -> None:
        self.only("lord", "kesh", "captain", *others)
        self.game.stand("captain", (10, 3))
        self.hold("captain")
        self.game.set("captain", health=5)
        self.game.stand("lord", (7, 3))
        self.game.set("lord", health=5)
        self.push("kesh", (5, 3))
        self.roar = roar

    def test_b11_the_noble_lives_and_the_last_rival_falls(self) -> None:
        self.both_fall(roar=5)
        self.assertEqual(self.run_to_the_end(), ["BOUT_WON"])

    def test_b11_the_noble_dies_with_the_last_rival(self) -> None:
        self.both_fall(roar=4)
        self.assertEqual(self.run_to_the_end(), ["BOUT_LOST"])

    def test_b11_everyone_is_down_but_the_crowd_let_the_noble_live(self) -> None:
        """Nobody stands on either side. No rival is left, and the noble lives: that is a win."""
        self.both_fall(roar=5)
        self.game.stand("kesh", (9, 3))
        self.game.set("kesh", health=5)
        self.assertEqual(self.run_to_the_end(), ["BOUT_WON"])

    def test_b11_nobody_is_left_and_a_rival_still_stands(self) -> None:
        self.both_fall("rival", roar=5)
        self.game.stand("rival", (13, 8))
        self.hold("rival")
        self.game.stand("kesh", (9, 3))
        self.game.set("kesh", health=5)
        self.assertEqual(self.run_to_the_end(), ["BOUT_LOST"])


class TrapsAndTheCrowd(Joined):
    def snare(self, kind: str = "Snare") -> None:
        """A rival with one way out, over a trap. Kesh stands past it."""
        self.only("lord", "wick", "kesh", "rival")
        self.game.stand("lord", (1, 8))
        self.game.stand("rival", (7, 3))
        self.game.stand("kesh", (1, 7))
        self.game.walk("wick", 5, 2)
        self.hide(kind, (7, 2))
        self.game.choose("Wait")
        self.game.stand("wick", (1, 6))

    def test_b7_a_real_trap_pays_only_if_we_attacked(self) -> None:
        for attacked, left in ((False, 6), (True, 8)):
            with self.subTest(attacked=attacked):
                self.setUp()
                self.snare()
                self.roar = 8
                if attacked:
                    self.note_an_attack()
                self.game.end_turn()
                self.assertTrue(self.is_held("rival"))
                self.assertEqual(self.roar, left)

    def test_b7_a_trap_that_fells_someone_pays_twice(self) -> None:
        self.snare("Spikes")
        self.game.stand("lord", (1, 8))
        self.game.set("rival", health=9)
        self.roar = 3
        self.note_an_attack()
        self.end()
        for _ in range(400):
            if self.here("rival") is None:
                break
            self.game.wait(2)
        self.assertEqual(self.roar, 5)

    def test_b91_a_rival_the_spikes_stopped_goes_on_and_attacks(self) -> None:
        self.snare("Spikes")
        self.game.set("rival", skill=31, **TOUGH)
        self.game.stand("kesh", (6, 1))
        self.game.set("kesh", speed=0, **TOUGH)
        self.game.carry("kesh", 0, 0)  # nothing to hit back with
        self.game.end_turn()
        self.assertEqual(self.game.unit("rival").health, 60 - constant("SPIKES_DAMAGE"))
        self.assertLess(self.game.unit("kesh").health, 60)

    def test_b91_the_next_rival_still_has_their_go(self) -> None:
        self.only("lord", "wick", "rival", "rival_brute")
        self.game.stand("lord", (1, 8))
        self.game.stand("rival", (7, 3))
        self.game.stand("rival_brute", (13, 8))
        self.game.walk("wick", 5, 2)
        self.hide("Snare", (7, 2))
        self.game.choose("Wait")
        self.game.end_turn()
        self.assertEqual(self.game.unit("rival").at, (7, 2))
        self.assertNotEqual(self.game.unit("rival_brute").at, (13, 8))

    def test_b89_an_encore_gives_a_trapper_another_trap(self) -> None:
        self.only("lord", "wick", "rival")
        self.hold("rival")
        self.game.stand("rival", (13, 8))
        self.game.walk("wick", 4, 5)
        self.hide("Snare", (4, 7))
        self.assertNotIn("Trap", self.game.menu())
        self.game.choose("Wait")
        self.game.wait(30)
        self.roar = 4
        self.open_map_menu(4, 5)
        self.game.choose("Encore")
        self.game.wait(30)
        self.game.walk("wick", 4, 5)
        self.assertIn("Trap", self.game.menu())


class RivalsAndTheFloor(Joined):
    def test_b16_a_rival_leaves_what_a_real_pillar_marks(self) -> None:
        self.only("lord", "orsa", "captain")
        self.game.stand("lord", (1, 8))
        self.game.stand("captain", (10, 3))
        before = self.game.unit("captain").health
        self.push("orsa", (5, 3))
        self.assertIn((10, 3), self.marked())
        self.game.stand("orsa", (1, 7))
        self.game.end_turn()
        captain = self.game.unit("captain")
        self.assertNotIn(captain.at, FIRST_ROW)
        self.assertEqual(captain.health, before)
        self.assertEqual(self.ground(RUBBLE), FIRST_ROW)

    def test_b16_a_snared_rival_can_not_leave_the_stripes(self) -> None:
        self.only("lord", "wick", "orsa", "rival")
        self.game.stand("lord", (1, 8))
        self.game.stand("rival", (10, 3))
        self.game.set("rival", **TOUGH)
        self.push("orsa", (5, 3))
        self.game.stand("orsa", (1, 7))
        self.game.set_state("rival", "held", 2)
        self.game.end_turn()
        rival = self.game.unit("rival")
        self.assertEqual((rival.at, rival.health), ((10, 3), 60 - constant("PILLAR_DAMAGE")))


class TheTurn(Joined):
    def ends_itself(self) -> None:
        """Turn the original's option on, as the options menu does. The bit is set when it is off."""
        place = symbol("gPlaySt") + 0x41
        self.game.write(place, bytes([self.game.read(place, 1)[0] & ~0x40 & 0xFF]))

    def last_to_go(self, roar: int) -> None:
        self.only("lord", "captain")
        self.game.stand("captain", (13, 8))
        self.hold("captain")
        self.roar = roar
        self.ends_itself()
        self.game.act("lord", (4, 5))
        self.game.wait(60)

    def test_b89_a_turn_that_ends_itself_waits_while_an_encore_can_be_bought(self) -> None:
        self.last_to_go(4)
        self.assertEqual((self.game.turn, self.game.side), (1, BLUE))
        self.open_map_menu(4, 5)
        self.game.choose("Encore")
        self.assertFalse(self.game.unit("lord").state & MOVED)
        self.game.act("lord", (4, 6))
        self.game.wait(60)
        self.assertNotEqual((self.game.turn, self.game.side), (1, BLUE), "nothing is left to do")

    def test_a_turn_that_ends_itself_ends_when_the_crowd_would_not_pay(self) -> None:
        self.last_to_go(3)
        self.assertNotEqual((self.game.turn, self.game.side), (1, BLUE))

    def test_b40_switching_off_in_the_middle_of_the_rivals_turn(self) -> None:
        """Each rival acts once, whoever had gone already."""
        self.only("lord", "captain", "rival", "rival_brute")
        self.game.stand("lord", (1, 1))
        for who, at in (("captain", (13, 3)), ("rival", (13, 5)), ("rival_brute", (13, 7))):
            self.game.stand(who, at)
        self.roar = 7
        self.end()
        rivals = ("captain", "rival", "rival_brute")
        for _ in range(600):
            if sum(self.game.unit(who).state & HAS_ACTED != 0 for who in rivals) == 2:
                break
            self.game.wait(1)
        else:
            self.fail("never saw two who had acted")
        self.game.power_cycle()
        self.game.leave_title()
        self.game.wait_for_turn()
        self.assertEqual((self.game.turn, self.roar), (2, 5))
        for who, (x, y) in (("captain", (13, 3)), ("rival", (13, 5)), ("rival_brute", (13, 7))):
            at = self.game.unit(who).at
            walked = abs(at[0] - x) + abs(at[1] - y)
            job = self.game.u32(self.game.unit_address(who) + 4)
            self.assertEqual(walked, self.game.read(job + 0x12, 1)[0], f"{who} walks once, as far as they can")


class TheOpening(Joined):
    def test_b6_nothing_stands_on_a_black_screen_before_the_arena_is_there(self) -> None:
        """No figures and no roar over black: everything fades in at once."""
        from PIL import Image

        self.game.close()
        self.game = Fight()
        self.addCleanup(self.game.close)
        self.game.wait(400)
        self.game.write(self.game.place("gWantedFight"), bytes([constant("FIGHT_FIRST") + 1]))
        self.game.leave_title("s")
        for i in range(60):
            self.game.wait(3)
            with Image.open(self.game.screenshot("join1_opening")) as picture:
                grey = picture.convert("L").histogram()
            if any(grey[64:]):  # something can be seen, so all of it should be
                self.assertGreater(sum(grey[1:]), sum(grey) / 2, f"{i * 3} frames in")
        self.assertEqual(self.roar, 3)


class Marks(Joined):
    def test_b81_no_ground_says_that_it_helps_you_dodge(self) -> None:
        """It doesn't, so the box in the corner shouldn't show a number for it."""
        self.assertEqual(self.game.read(symbol("TerrainTable_Avo_Common") + RUBBLE, 1), b"\0")

    def test_b91_a_held_fighter_has_a_mark(self) -> None:
        self.game.wait(8)
        before = self.sprites_at("rival")
        self.hold("rival")
        self.game.wait(8)
        self.assertEqual(self.sprites_at("rival"), before + 1)

    def test_b91_the_mark_stays_behind_windows(self) -> None:
        """Menus and boxes are on layers 0 and 1, the arena and the roar on 2 and below."""
        self.hold("rival")
        self.game.wait(8)
        found = self.game.read(0x07000000, 1024)
        looks = [int.from_bytes(found[i + 4 : i + 6], "little") for i in range(0, 1024, 8)]
        layers = {look >> 10 & 3 for look in looks if look & 0x3FF == constant("HELD_TILE")}
        self.assertEqual(layers, {2})

    def sprites_at(self, who: str) -> int:
        """How many of the held marks are on the screen, at their feet."""
        x, y = self.game.unit(who).at
        found = self.game.read(0x07000000, 1024)
        wanted = 0
        for i in range(0, 1024, 8):
            a, b, c = (int.from_bytes(found[i + j : i + j + 2], "little") for j in (0, 2, 4))
            wanted += c & 0x3FF == constant("HELD_TILE") and b & 0x1FF == x * 16 and abs((a & 0xFF) - y * 16 - 8) <= 4
        return wanted


if __name__ == "__main__":
    unittest.main()
