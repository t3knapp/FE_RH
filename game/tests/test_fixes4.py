"""What the playtest of a whole run found (docs/playtests/wave-4.md), in the real game.
B4, B7, B16, B18, B19, B24, B28, B33, B57, B62, B63, B76, B77, B78, B79, B95 and B100."""

import struct
import unittest
from typing import Any

import test_join4
from building import BuildFight, BuildTest
from fighting import Fight
from keeping import FORMS, BeastFight
from resting import all_rows, find_stop, go_to, item, page, pick, too_long, wait_page
from test_bearer import Bearer
from test_classes import Powers
from test_crowdpleaser import Bar
from test_favorite import Stage
from test_feeding import Keeper
from test_levels import Growing
from test_loot import STEEL_AXE, STEEL_SWORD, Loot
from test_old_champion import Lane
from test_rivals import Rivals, between
from test_run import Road, RunTest
from test_twins import MATE, MATES, START, Hall, job

from game import TITLE, Game, constant, symbol

VULNERARY = 0x6C
COLUMN = 9  # of the stat screen, in tiles


def small_sprites(game: Game) -> list[tuple[int, int]]:
    """Where those of eight dots are"""
    sprites = [struct.unpack_from("<3H", game.read(0x07000000, 1024), i * 8) for i in range(128)]
    return [(x & 0x1FF, y & 0xFF) for y, x, _ in sprites if y & 0x300 != 0x200 and x >> 14 == y >> 14 == 0]


class Hands(Loot):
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


class Charge(Powers):
    def test_b57_who_else_a_charge_hits_is_marked(self) -> None:
        for legend, marked in (("Great Knight", {(4, 4), (5, 4)}), ("", set())):
            with self.subTest(legend):
                game = self.begin(wick=(1, 4), rival=(3, 4), rival_brute=(4, 4), rival_blade=(5, 4))
                self.make("wick", "Blade", "Great Knight", "Paladin", legend)
                game.aim("wick", (2, 4), "rival")
                game.wait(20)
                corners = set(small_sprites(game))
                found = {(x, 4) for x in (4, 5, 6) if {(16 * x, 64), (16 * x + 8, 72)} <= corners}
                self.assertEqual(found, marked)
                game.screenshot(f"fixes4_charge_{len(legend)}")


class Meter(Loot):
    def test_b7_the_roar_is_drawn_over_whoever_stands_there(self) -> None:
        self.only("lord", "captain")
        self.game.stand("lord", (1, 1))
        self.game.wait(20)
        sprites = [struct.unpack_from("<3H", self.game.read(0x07000000, 1024), i * 8) for i in range(128)]
        shown = [(x & 0x1FF, y & 0xFF, look >> 10 & 3) for y, x, look in sprites if y & 0x300 != 0x200]
        self.assertTrue([layer for x, y, layer in shown if 100 <= x < 120 and y < 16 and layer == 1])
        self.game.screenshot("fixes4_roar_on_top")


class TwinTiming(Hall):
    def test_b76_down_on_their_own_turn_is_down_for_all_of_ours(self) -> None:
        game = self.game
        for who in ("castor", "pol"):
            game.is_captain(who, False)
        game.remove(*(who for who in ("orsa", "kesh", "wick")))
        game.stand("castor", (4, 5))
        game.set("castor", health=1)
        game.stand("lord", (3, 5))
        game.set("lord", max_health=60, health=60)
        game.pass_turn("miss", "hit")
        self.hold()
        self.assertTrue(self.is_down("castor"), "a counter felled them on their turn")
        game.screenshot("fixes4_twin_still_down")
        self.end()
        self.assertFalse(self.is_down("castor"))
        self.assertEqual(game.unit("castor").health, game.unit("castor").max_health)

    def test_b57_b76_one_charge_never_fells_both(self) -> None:
        mate = self.game.place("gRun") + MATES + (self.game.unit("orsa").slot - 1) * MATE
        self.game.write(mate + START, bytes([job("Blade"), job("Paladin"), job("Great Knight")]))
        table = symbol("gClassData") + (job("Great Knight") - 1) * 84
        self.game.write(self.game.unit_address("orsa") + 4, table.to_bytes(4, "little"))
        x, y = self.game.unit("castor").at
        self.game.stand("pol", (x + 1, y))
        self.game.set("pol", health=1)
        self.fell("castor")
        self.game.settle()
        self.assertTrue(self.is_down("castor"))
        self.assertEqual(self.game.unit("pol").health, 1)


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


class Roads(RunTest):
    def road_of(self, seed: int, won: int, house: str = "") -> Road:
        self.game = game = Fight()
        game.wait(TITLE)
        game.start_run(seed, "ROAD", won, house=house)
        self.wait_for("ROAD")
        road = self.road()
        game.close()
        return road

    def test_b4_a_run_begins_in_an_arena_that_is_easy_to_read(self) -> None:
        hard = {constant("ARENA_LIONS_CHAIN"), constant("ARENA_SINKING_FLOOR")}
        for seed in range(1, 9):
            self.assertFalse(hard & set(self.road_of(seed, 0).arenas[:3]), seed)
        self.assertTrue(any(hard & set(self.road_of(seed, 3).arenas[:3]) for seed in range(1, 6)))

    def test_b100_no_blood_for_the_crowdpleaser_in_the_first_circuit(self) -> None:
        for won, blood in ((0, 0), (3, 1)):
            for seed in (1, 2, 3):
                road = self.road_of(seed, won, "CROWDPLEASER")
                self.assertEqual(road.dangers[:6].count(3), blood)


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


class MemoryNext(Lane, Marks):
    def test_b16_b78_the_floor_that_changes_next_is_marked(self) -> None:
        game = self.begin("old_champion", "lord", "rival")
        game.stand("rival", (13, 8))
        marked = []
        for turn in range(1, 7):
            game.wait(20)
            marked.append(bool(self.frame(game)))
            if turn == 2:
                self.assertEqual(self.ground_name((7, 2)), "GROUND_CHANGES")
                self.assertNotEqual(self.ground_name((1, 1)), "GROUND_CHANGES")
                game.screenshot("fixes4_memory_changes")
            game.end_turn()
        self.assertEqual(marked, [False, True, False, True, False, False])


class Eating(BeastFight):
    def said(self, *wanted: str) -> set[str]:
        found = set()
        for _ in range(200):
            found.add(self.game.message)
            if set(wanted) <= found:
                break
            self.game.wait(3)
        return found

    def test_b63_a_meal_says_what_it_did(self) -> None:
        game = self.begin(wick=(3, 4), lord=(1, 4), rival=(12, 2))
        self.beast("wick", "Hound")
        self.lay("LANCE_SILVER", (4, 4))
        game.walk("wick", 4, 4)
        game.choose("Wait")
        self.assertLessEqual({"FORM_BRUTE", "NEWS_BITES"}, self.said("FORM_BRUTE", "NEWS_BITES"))
        game.wait(20)
        game.screenshot("fixes4_ate")

    def test_b63_the_last_weapon_is_not_on_the_menu(self) -> None:
        self.begin(wick=(3, 4), lord=(2, 4), rival=(12, 2))
        self.beast("wick", "Hound")
        self.assertNotIn("Feed", self.commands("lord"))
        self.game.write(self.game.unit_address("lord") + 30, bytes([STEEL_SWORD, 20, STEEL_SWORD, 20]).ljust(10, b"\0"))
        self.assertIn("Feed", self.commands("lord"))


class Numbers:
    game: Any

    def shown(self, who: str, name: str) -> list[bool]:
        """Whether our heading and the lines under it have words"""
        game = self.game
        game.point(*game.unit(who).at)
        game.hold("r", 3)
        game.wait(60)
        rows = [game.read(symbol("gUiTmScratchA") + 2 * (32 * y + COLUMN), 8) for y in (3, 5, 7)]
        game.screenshot(f"fixes4_stats_{name}")
        game.press("B", 60)
        return [any(row) for row in rows]


class LentPowers(Bearer, Numbers):
    def test_b62_lent_powers_show_on_whoever_has_them(self) -> None:
        game = self.begin(wick=(2, 4), lord=(3, 4), rival=(12, 2))
        self.make("wick", "Mage")
        self.noble("Crusher", "Swordmaster", "Warrior")
        self.assertEqual(self.shown("wick", "lent"), [True, True, True])
        self.assertEqual(self.shown("lord", "noble"), [False] * 3)
        game.stand("lord", (6, 4))
        self.assertEqual(self.shown("wick", "alone"), [False] * 3)


class BeastStats(BeastFight, Numbers):
    def test_b63_what_a_beast_ate_is_on_its_stat_screen(self) -> None:
        self.begin(wick=(3, 4), lord=(1, 4), rival=(12, 2))
        self.beast("wick", "Hound", belly=("BRUTE", "SHELLCRACKER"), forms=("BRUTE",))
        self.assertEqual(self.shown("wick", "beast"), [True, True, True])
        self.beast("wick", "Hound")
        self.assertEqual(self.shown("wick", "beast_hungry"), [True, True, False])


class Pages(Keeper):
    def test_b63_giving_says_what_the_food_does(self) -> None:
        self.hand_out(item("LANCE_SILVER"))
        seen = go_to(self.game, self.who(self.hound).title())
        self.assertIn("is gone for good", " ".join(seen.about))
        self.assertIn("Brute: 3 more damage", " ".join(seen.about))
        self.assertIn("Claws", " ".join(seen.beside))
        self.assertIn(" to ", " ".join(seen.beside))
        self.assertEqual(too_long(self.game), [])
        self.game.screenshot("fixes4_give")


class Team(BuildTest):
    def test_b63_the_team_page_says_what_they_ate(self) -> None:
        game = BuildFight()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.start_run(1, "READY", 1, house="BEASTMASTER")
        game.wait_for_turn()
        beast = list(game.units("blue"))[1]
        game.write(game.place("gRun") + MATES + MATE + 4, bytes([FORMS.index("RUNED"), 0, 0]))
        game.order("Guide", "Team")
        wait_page(game, "team")
        for wanted in ("Runed", "Ate nothing"):
            seen = wait_page(game)
            while wanted not in " ".join(seen.beside):
                before = seen.at
                game.press("D", 6)
                seen = wait_page(game)
                self.assertGreater(seen.at, before, f"nobody has {wanted}, not even {beast}")
            self.assertEqual(too_long(game), [])
            game.screenshot(f"fixes4_team_{wanted.split()[-1].lower()}")

    def test_b95_the_page_about_pasts_explains_its_numbers(self) -> None:
        game = BuildFight()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.start_run(1, "PAST", 0)
        seen = wait_page(game)
        for _ in range(seen.count):
            seen = wait_page(game)
            self.assertIn("2 or 3", seen.about[2])
            self.assertEqual(too_long(game), [])
            game.press("D", 6)
        game.screenshot("fixes4_pasts")


class Levels(Growing):
    def test_b24_level_9_says_why_there_is_no_legend(self) -> None:
        game = self.rest("LEVEL", won=7)
        self.make(game, "kesh", 9, "Blade", "Hero", "Swordmaster")
        self.mate(game, "kesh", 2, 0)
        self.mate(game, "kesh", 3, 0)
        found = []
        for _ in range(3):
            seen = wait_page(game)
            found += [*seen.about, *seen.beside]
            game.press("D", 6)
        self.assertTrue([line for line in found if "Legend: 0 of 2 names" in line], found)
        self.assertEqual(too_long(game), [])
        game.screenshot("fixes4_no_legend")


class Freed(test_join4.WayOut):
    def test_b33_those_who_died_on_the_way_are_named_too(self) -> None:
        game = self.begin(1, "ROAD", 7)
        self.to_fight()
        self.win("kesh")
        self.wait_for("ROAD")
        self.to_fight()
        for unit in list(game.units("red")):
            game.write(symbol("gUnitArrayRed") + (unit.slot - 0x81) * 72 + 12, b"\5\0\0\0")
        game.act("lord", game.unit("lord").at)
        seen = None
        for _ in range(60):
            seen = page(game)
            if seen and "free" in seen.title:
                break
            game.press("A", 10)
        assert seen
        self.assertIn("free", seen.title)
        rows = all_rows(game)
        self.assertTrue([row for row in rows if row.startswith("Kesh")], rows)
        self.assertIn("under the sand", self.fates(wait_page(game))["Kesh"])
        go_to(game, "Kesh")
        game.screenshot("fixes4_dead_named")

    test_b33_everyone_who_lives_goes_free_and_each_has_an_end = None  # type: ignore
    test_b33_whoever_falls_in_the_last_bout_does_not_go = None  # type: ignore
    test_b33_nobody_goes_free_from_a_lost_run = None  # type: ignore
    test_b33_every_fighter_has_words_that_fit = None  # type: ignore


class NoHealth(Bar):
    def test_b100_no_page_shows_health(self) -> None:
        for step, prize in (("LEVEL", ""), ("REWARD", "RECRUIT")):
            with self.subTest(step):
                stop = find_stop(1, 1, prize) if prize else 0
                self.game = game = BuildFight()
                game.wait(TITLE)
                game.start_run(1, step, 1, stop, house=self.house)
                seen = wait_page(game)
                for _ in range(seen.count):
                    seen = wait_page(game)
                    self.assertNotIn("Health", " ".join([*seen.rows, *seen.about, *seen.beside]))
                    self.assertEqual(too_long(game), [])
                    game.press("D", 6)
                game.screenshot(f"fixes4_no_health_{step.lower()}")
                game.close()

    def test_b1_whoever_is_on_offer_has_their_health(self) -> None:
        for house, says in (("STANDARD_BEARER", "Health"), ("BEASTMASTER", "Health"), ("CROWDPLEASER", "Shrugs off")):
            with self.subTest(house):
                game = self.run_from("FIGHTERS", house=house)
                seen = wait_page(game)
                words = next(line for line in seen.beside if says in line)
                self.assertGreater(int(words.split()[-1]), 0, words)
                self.assertEqual(too_long(game), [])
                game.screenshot(f"fixes4_on_offer_{house.lower()}")
                game.close()

    def test_b100_a_staff_talks_of_guarding(self) -> None:
        game = self.bout()
        game.call("GetStringFromIndex", 0x4AF)
        self.assertEqual(game.message, "BAR_STAFF_HEAL")


class Guide(BuildTest):
    def test_b24_the_guide_covers_all_that_the_playtest_asked(self) -> None:
        fight = self.run_bout()
        fight.map_menu()
        fight.choose("Guide")
        fight.choose("Rules")
        rows = all_rows(fight)
        for name in (
            "What each can carry",
            "Commands of the arenas",
            "The houses",
            "Beasts and feeding",
            "The big fights",
        ):
            self.assertIn(name, rows)
            pick(fight, name)
            seen = wait_page(fight, name)
            for _ in range(seen.count):
                seen = wait_page(fight)
                self.assertTrue(any(seen.about), seen.row)
                self.assertEqual(too_long(fight), [], seen.row)
                fight.press("D", 6)
            fight.screenshot(f"fixes4_guide_{name.split()[-1].lower()}")
            fight.press("B", 10)
            wait_page(fight)


if __name__ == "__main__":
    unittest.main()
