"""What the first playtest found (docs/playtests/wave-1.md), and the menus of a fight as they are now."""

import struct
import unittest

from fighting import Fight
from test_crowd import Crowd
from test_floor import Floor

from game import DEAD, symbol

STEEL = {"sword": 0x03, "lance": 0x16, "axe": 0x20, "bow": 0x2E}  # as the menu has them
HELP_LINE = 0x240  # the first tile of the line at the bottom
GRAVE, HEART = 0x1E, 0x1F
OPTIONS = 0x40  # in gPlaySt


class Screen(Floor, Crowd):
    def sprites(self) -> list[tuple[int, int, int]]:
        """x, y and first tile of everything drawn as a sprite."""
        data = self.game.read(0x07000000, 1024)
        rows = (struct.unpack_from("<3H", data, i * 8) for i in range(128))
        return [(x & 0x1FF, y & 0xFF, look & 0x3FF) for y, x, look in rows if y & 0x300 != 0x200 and y & 0xFF < 160]

    def wait_for_words(self, name: str) -> None:
        """Until the game has looked these words up, and a while longer for them to be written."""
        for _ in range(60):
            if self.game.message == name:
                self.game.wait(240)
                self.game.screenshot(f"fixes1_{name.lower()}")
                return
            self.game.wait(5)
        self.fail(f"{name} never came up, but {self.game.message}")

    def wait_for_title(self) -> None:
        for _ in range(100):
            if not self.game.map_is_up():
                self.game.wait(300)
                return
            self.game.wait(10)
        self.fail("the fight never ended")


class Options(Screen):
    def options(self) -> bytes:
        return self.game.read(symbol("gPlaySt") + OPTIONS, 8)

    def begin_with_animations(self) -> Fight:
        return Crowd.begin(self, animations=True)

    def change_the_first(self) -> None:
        """The first option is Animation. One to the right is another kind of it."""
        self.open_map_menu(*self.game._empty_spot())
        self.game.choose("Options")
        self.game.wait(240)
        self.game.press("R", 20)
        self.game.press("B", 120)

    def test_options_outlive_the_run_and_the_power(self) -> None:
        game = self.begin_with_animations()
        before = self.options()
        self.change_the_first()
        chosen = self.options()
        self.assertNotEqual(chosen, before, "the test must change something")
        game.power_cycle()
        game.new_run(animations=True)
        self.assertEqual(self.options(), chosen)

    def test_options_changed_right_before_the_power_goes_are_there_when_the_fight_goes_on(self) -> None:
        game = self.begin_with_animations()
        self.change_the_first()
        chosen = self.options()
        game.power_cycle()
        game.leave_title()
        game.wait_for_turn()
        self.assertEqual(self.options(), chosen)

    def test_the_turn_does_not_end_by_itself_unless_someone_wants_it_to(self) -> None:
        self.begin_with_animations()
        ends_by_hand = self.options()[1] >> 6 & 1
        self.assertTrue(ends_by_hand, "there may be roar left to spend")


class Menus(Screen):
    def test_nobody_is_rescued_and_nothing_is_traded_or_thrown_away(self) -> None:
        game = self.begin()
        game.walk("orsa", *game.unit("orsa").at)  # beside the noble and Kesh
        self.assertEqual({"Rescue", "Trade"} & set(game.menu()), set())
        game.choose("Item")
        game.press("A", 30)
        self.assertEqual(len(game.menu()), 1, "only Equip is left")

    def test_suspend_speaks_of_start_and_start_goes_on(self) -> None:
        game = self.begin()
        game.act("wick", (3, 5))
        self.open_map_menu(*self.game._empty_spot())
        game.choose("Suspend")
        self.wait_for_words("SUSPEND_ASK")
        game.press("A", 10)
        self.wait_for_words("SUSPENDED")
        game.press("A", 10)
        self.wait_for_title()
        game.leave_title()
        game.wait_for_turn()
        self.assertEqual(game.unit("wick").at, (3, 5))

    def test_a_fight_can_be_dropped(self) -> None:
        game = self.begin()
        game.act("wick", (3, 5))
        self.open_map_menu(*self.game._empty_spot())
        game.choose("Give up")
        self.wait_for_words("GIVE_UP_ASK")
        game.press("A", 60)  # the cursor starts on No
        self.assertTrue(game.is_our_turn(), "nothing happened yet")
        self.open_map_menu(*self.game._empty_spot())
        game.choose("Give up")
        self.wait_for_words("GIVE_UP_ASK")
        game.press("L", 10)
        game.press("A", 10)
        self.wait_for_words("BOUT_GIVEN_UP")
        game.press("A", 10)
        self.wait_for_title()
        game.want("first")  # or Start would open a run. A fight that was still there would come first
        game.leave_title()
        game.wait_for_turn()
        self.assertEqual((game.turn, game.unit("wick").at), (1, (4, 5)), "Start began a new fight")


class Drawn(Screen):
    def test_a_help_line_that_fits_stands_still_and_shows_once(self) -> None:
        game = self.begin()
        self.only("orsa", "lord", "captain")
        game.walk("orsa", 5, 3)
        game.choose("Push")
        game.wait(60)
        seen = set()
        for _ in range(12):
            line = [(x, tile) for x, y, tile in self.sprites() if tile >= HELP_LINE and y > 130]
            self.assertEqual(len(line), len({tile for _, tile in line}), "no piece of it shows twice")
            seen.add(tuple(sorted(line)))
            game.wait(11)
        self.assertEqual(len(seen), 1)
        self.assertTrue(line)
        game.screenshot("fixes1_help_line")

    def test_the_range_leaves_pillars_and_walls_alone(self) -> None:
        game = self.begin()
        game.point(*game.unit("lord").at)
        game.press("A", 60)
        game.screenshot("fixes1_range")
        colored, stone = 0, 0
        for y in range(10):
            row = game.read(symbol("gBG2TilemapBuffer") + y * 2 * 64, 60)
            for x in range(15):
                shows = row[x * 4 : x * 4 + 2] != b"\0\0"
                if game.terrain(x, y) == game.terrain(6, 3):
                    self.assertFalse(shows, f"the stone at {x}, {y} is colored")
                    stone += 1
                colored += shows
        self.assertGreater(colored, 20)
        self.assertGreater(stone, 40)

    def test_the_roar_hides_while_a_window_lies_over_it(self) -> None:
        game = self.begin()
        self.assertNotEqual(self.plate(), b"")
        game.walk("orsa", *game.unit("orsa").at)
        game.choose("Item")
        game.wait(20)
        game.screenshot("fixes1_item_menu")
        self.assertEqual((self.plate(), self.finger()), (b"", "none"))
        for _ in range(3):
            game.press("B", 30)
        self.assertNotEqual(self.plate(), b"", "it is back")


class Told(Screen):
    def lose_orsa(self, roar: int, armed: bool = True) -> tuple[int, int]:
        """The captain fells Orsa, with this much roar. Returns where."""
        game = self.begin()
        self.only("lord", "orsa", "captain")
        game.stand("lord", (1, 8))
        game.stand("orsa", (4, 4))
        game.stand("captain", (5, 4))
        game.set("orsa", health=1, defense=0)
        if not armed:
            game.write(game.unit_address("orsa") + 0x1E, bytes(10))
        game.set("captain", power=20, skill=30)
        self.roar = roar
        game.pass_turn("hit")
        return 4, 4

    def marks(self) -> list[int]:
        return [tile for x, y, tile in self.sprites() if tile in (GRAVE, HEART) and (x, y) == (4 * 16 + 4, 4 * 16)]

    def test_a_grave_for_the_dead(self) -> None:
        self.lose_orsa(roar=3, armed=False)  # a weapon on that tile would show in its place
        self.game.screenshot("fixes1_dead")
        self.assertTrue(self.game.unit("orsa").state & DEAD)
        self.assertEqual(self.marks(), [GRAVE])

    def test_a_heart_for_the_spared_and_it_gives_way(self) -> None:
        self.lose_orsa(roar=9)
        self.game.screenshot("fixes1_spared")
        self.assertEqual(self.marks(), [HEART])
        self.game.stand("lord", (4, 4))
        self.game.wait(10)
        self.assertEqual(self.marks(), [])

    def test_up_and_down_have_their_own_color(self) -> None:
        self.begin()
        corners = set()
        for roar in (4, 5):
            self.roar = roar
            self.game.wait(30)
            self.game.screenshot(f"fixes1_thumb_{roar}")
            corners.add(self.plate()[7] & 0xF)  # inside the edge, beside the hand
        self.assertEqual(len(corners), 2)

    def aim_at_a_braced_rival(self, speed: int) -> bool:
        """Is the window under the forecast there?"""
        game = self.begin()
        self.only("kesh", "lord", "captain")
        game.stand("lord", (1, 8))
        game.stand("kesh", (4, 4))
        game.stand("captain", (5, 4))
        game.set("captain", max_health=60, health=60, speed=speed)
        game.set_state("captain", "braced")
        game.aim("kesh", (4, 4), "captain")
        game.wait(60)
        game.screenshot(f"fixes1_braced_{speed}")
        return any(game.read(symbol("gBG1TilemapBuffer") + 17 * 64, 60))

    def test_the_forecast_says_why_a_hit_is_halved(self) -> None:
        self.assertTrue(self.aim_at_a_braced_rival(speed=20))
        self.assertEqual(self.game.message, "BRACED_HALF")

    def test_and_that_only_the_first_of_two_is(self) -> None:
        self.assertTrue(self.aim_at_a_braced_rival(speed=0))
        self.assertEqual(self.game.message, "BRACED_HALF_THEN")


class Pick(Screen):
    def pick(self, down: int) -> Fight:
        game = Fight()
        self.game = game
        self.addCleanup(game.close)
        game.wait(400)
        game.want("first")
        game.leave_title("s")
        for _ in range(100):
            if game.find_proc("sProc_Menu"):
                break
            game.wait(5)
        else:
            self.fail("nobody asked for a weapon")
        game.wait(30)
        for _ in range(down):
            game.press("D", 10)
        game.screenshot(f"fixes1_pick_{down}")
        game.press("B", 20)  # there is no way around the choice
        self.assertTrue(game.find_proc("sProc_Menu"))
        game.press("A", 30)
        game.wait_for_turn()
        return game

    def test_the_noble_can_have_any_of_four_and_use_it(self) -> None:
        for down, weapon in enumerate(STEEL):
            with self.subTest(weapon):
                game = self.pick(down)
                self.assertEqual(game.unit("lord").items, [(STEEL[weapon], 15)])
                self.only("lord", "captain")
                at = (6, 4) if weapon == "bow" else (5, 4)
                game.stand("lord", (4, 4))
                game.stand("captain", at)
                game.set("captain", max_health=60, health=60, power=0)
                game.attack("lord", (4, 4), "captain", "hit", "miss")
                self.assertLess(game.unit("captain").health, 60)
                game.screenshot(f"fixes1_noble_{down}")


class Numbers(Screen):
    """docs/devtools/STURDY_SIMS.md: finishing someone must be worth a turn, and stepping forward no death sentence."""

    def test_most_rivals_stand_after_one_solid_hit(self) -> None:
        game = self.begin()
        might = {"lord": 8, "orsa": 11, "kesh": 8, "wick": 8}  # steel
        for who, weapon in might.items():
            power = game.unit(who).stats[0] + weapon
            fall = [u.slot for u in game.units("red") if power - u.stats[3] >= u.health]
            self.assertLessEqual(len(fall), 1, f"{who} fells {len(fall)} of 5 at one blow")

    def test_kesh_lives_through_a_first_step_forward_if_every_blow_lands(self) -> None:
        game = self.begin()
        game.attack("kesh", (9, 2), "rival_blade", "hit", "hit")
        before = game.unit("kesh").health
        game.pass_turn(*["hit"] * 3)
        self.assertGreater(game.unit("kesh").health, 0)
        self.assertLess(game.unit("kesh").health, before - 5, "more than one of them hit back")


if __name__ == "__main__":
    unittest.main()
