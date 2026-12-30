"""What the playtest of the builds found: stacked criticals, roar, names, second classes, and rules that nobody could
read. Behind B7, B23, B24, B25, B57, B86, B87, B94 and the pages.
"""

import unittest

from building import PASTS, SWORD_STEEL, BuildTest
from fighting import Fight
from resting import Page, Rest, go_to, hold, item, pick, set_coins, too_long, wait_page
from test_classes import Powers
from test_levels import Growing

from game import constant, symbol

SOON = 0x80
PALADIN_MOVES = 7
ENTRIES = 12


def movement(game: Fight) -> dict[tuple[int, int], int]:
    """How far each tile is for whoever is picked up"""
    rows = game.u32(symbol("gBmMapMovement"))
    return {
        (x, y): cost for y in range(10) for x, cost in enumerate(game.read(game.u32(rows + 4 * y), 15)) if cost < 120
    }


class Criticals(BuildTest):
    def test_b87_forty_is_the_most_before_level_6(self) -> None:
        fight = self.run_bout()
        at = fight.unit("kesh").at
        fight.set("kesh", skill=31)
        fight.past("DUELIST", big=True)
        fight.set_state("captain", "offBalance")
        for level, most in ((1, 40), (3, 40), (5, 40), (6, 75), (9, 75)):
            fight.write(fight.unit_address("kesh") + 8, bytes([level]))
            self.assertEqual(fight.aim("kesh", at, "captain")[0].crit, most, f"level {level}")
            for _ in range(4):
                fight.press("B", 30)

    def test_b88_a_paid_critical_is_still_certain(self) -> None:
        fight = self.run_bout()
        fight.set_state("captain", "offBalance")
        fight.roar = 5
        fight.walk("kesh", *fight.unit("kesh").at)
        fight.choose("Sure crit")
        fight.press("A", 30)
        self.assertEqual(fight.forecast()[0].crit, 100)

    def test_b87_the_ceiling_is_ours_alone(self) -> None:
        fight = self.run_bout()
        fight.plain("captain", SWORD_STEEL, skill=31, health=40)
        fight.set_state("kesh", "offBalance")
        fight.write(symbol("gPlaySt") + 0x0F, b"\x80")
        fight.call("BattleGenerateSimulation", fight.unit_address("captain"), fight.unit_address("kesh"), 0xFFFFFFFF, 0)
        self.assertGreater(fight.forecast()[0].crit, 40)


class Names(BuildTest):
    def names(self, fight) -> dict[str, list[str]]:
        return {who: fight.epithets(who) for who in ("lord", "orsa", "kesh") if fight.epithets(who)}

    def deed(self, fight, who: str, *numbers: int) -> None:
        fight.write(fight.mate(who) + 2, bytes(n | SOON for n in numbers).ljust(2, b"\0"))

    def test_b25_one_name_a_bout_for_the_rarest_deed(self) -> None:
        fight = self.run_bout()
        self.deed(fight, "orsa", 6, 2)  # the Wall and the Ox
        self.deed(fight, "lord", 7)
        self.win(fight)
        self.assertEqual(self.names(fight), {"orsa": ["WALL"]})
        self.assertEqual([fight.earned(who) for who in ("lord", "orsa", "kesh")], [[], [], []])

    def test_b25_the_same_deed_goes_to_whoever_has_fewer_names(self) -> None:
        fight = self.run_bout()
        fight.write(fight.mate("lord") + 2, bytes([2, 1 | SOON]))
        self.deed(fight, "orsa", 1)
        self.win(fight)
        self.assertEqual(self.names(fight), {"lord": ["OX"], "orsa": ["UNDYING"]})

    def test_b25_a_rarer_deed_takes_the_place_of_a_common_one(self) -> None:
        fight = self.duel(more=("rival_blade",))
        fight.stand("rival_blade", (12, 8))
        self.deed(fight, "kesh", 2, 3)
        fight.set("kesh", health=10)
        fight.set("rival", health=1)
        self.attack(fight, "hit")
        self.assertIn("UNDYING", fight.earned("kesh"))
        self.assertEqual(len(fight.earned("kesh")), 2)

    def test_b25_no_name_in_the_bout_right_after(self) -> None:
        for named_last, names in ((1, {}), (0, {"orsa": ["WALL"]})):
            with self.subTest(named_last):
                fight = self.run_bout()
                fight.write(fight.place("gNamedLast"), bytes([named_last]))
                self.deed(fight, "orsa", 6)
                self.win(fight)
                self.assertEqual(self.names(fight), names)
                self.assertEqual(fight.read(fight.place("gNamedLast"), 1)[0], 1 - named_last)


    def test_b25_a_missed_closer_comes_with_the_next_last_blow(self) -> None:
        """Three running, but the third fell in a bout without names"""
        fight = self.run_bout()
        x, y = fight.unit("kesh").at
        taken = {u.at for u in fight.units()}
        spots = ((x, y + 1), (x, y - 1), (x - 1, y), (x + 1, y))
        fight.stand("orsa", next(s for s in spots if s not in taken and fight.terrain(*s) == fight.terrain(x, y)))
        fight.write(fight.mate("kesh") + 7, b"\3")
        self.win(fight)
        self.assertEqual(self.names(fight), {"kesh": ["CLOSER"]})

    def test_b25_a_spoiled_ghost_gives_back_the_deed_it_pushed_out(self) -> None:
        fight = self.duel(kesh={"health": 60, "max_health": 60}, rival={"health": 60, "max_health": 60, "power": 1})
        fight.write(fight.mate("kesh") + 2, bytes([10, 2 | SOON]))  # the Kind for good, and the Ox in this bout
        for _ in range(3):
            fight.stand("kesh", (2, 7))
            self.attack(fight, "hit", "miss")
            if "GHOST" not in fight.earned("kesh"):
                fight.pass_turn("miss", "miss")
        self.assertEqual(fight.earned("kesh"), ["GHOST"])
        fight.pass_turn("hit", "miss")
        self.assertEqual(fight.earned("kesh"), ["OX"])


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


class SecondClasses(Powers):
    def test_b23_a_second_paladin_rides_half_as_far(self) -> None:
        for classes, far in ((("Paladin",), 7), (("Paladin", "Hero", "Paladin"), 7), (("Hero", "Paladin"), None)):
            with self.subTest(classes):
                game = self.begin(wick=(3, 4), rival=(4, 4), rival_brute=(13, 8))
                self.make("wick", "Blade", *classes)
                moves = game.read(symbol("gClassData") + (constant(f"JOB_{classes[0].upper()}") - 1) * 84 + 0x12, 1)[0]
                game.aim("wick", (3, 4), "rival")
                game.dice("hit", "miss")
                game.press("A", 30)
                for _ in range(60):
                    if game.find_proc("gProcScr_PlayerPhase") and game.is_our_turn():
                        break
                    game.wait(10)
                game.wait(30)
                self.assertEqual(max(movement(game).values()), far or moves // 2)

    def test_b23_a_second_assassin_acts_again_once_a_fight(self) -> None:
        for classes, second_time in ((("Assassin",), True), (("Hero", "Assassin"), False)):
            with self.subTest(classes):
                game = self.begin(wick=(3, 4), rival=(4, 4), rival_brute=(8, 8), rival_blade=(13, 1))
                self.make("wick", "Blade", *classes)
                for who in ("rival", "rival_brute"):
                    game.set(who, health=1)
                game.attack("wick", (3, 4), "rival", "hit")
                self.assertFalse(self.has_gone("wick"))
                self.pass_quietly()
                x, y = game.unit("wick").at
                game.stand("rival_brute", (x + 1, y))
                game.attack("wick", (x, y), "rival_brute", "hit")
                self.assertEqual(self.has_gone("wick"), not second_time)

    def test_b23_a_second_swordmasters_criticals_double(self) -> None:
        for classes, times in ((("Hero", "Swordmaster"), 2), (("Hero", "Swordmaster", "Swordmaster"), 3)):
            with self.subTest(classes):
                game = self.begin(wick=(3, 4), rival=(4, 4))
                self.make("wick", "Archer", *classes)
                self.assertEqual(self.more_crit("wick", (3, 4), "rival"), 15)
                plain = self.look("wick", (3, 4), "rival")[0].damage
                game.attack("wick", (3, 4), "rival", "hit crit", "miss")
                self.assertEqual(self.lost("rival"), [times * plain])

    def test_b23_a_second_necromancer_raises_only_someone_beside_them(self) -> None:
        for classes, far in ((("Necromancer",), True), (("Druid", "Necromancer"), False)):
            with self.subTest(classes):
                game = self.begin(wick=(2, 5), lord=(3, 4), rival=(4, 4), rival_blade=(12, 2))
                self.make("wick", "Hexer", *classes)
                game.set("rival", health=1)
                game.attack("lord", (3, 4), "rival", "hit")
                self.assertEqual("Raise" in self.commands("wick"), far)
                game.stand("wick", (4, 5))
                self.assertIn("Raise", self.commands("wick"))

    def test_b57_a_legendary_sniper_shoots_five_tiles(self) -> None:
        for x, reached in ((6, True), (7, False)):
            with self.subTest(x):
                self.begin(wick=(1, 1), rival=(x, 1))
                self.make("wick", "Blade", "Sniper", "Ranger", "Sniper")
                self.assertEqual("Attack" in self.commands("wick"), reached)

    def test_b57_the_tiles_a_legendary_sniper_can_hit(self) -> None:
        game = self.begin(wick=(1, 1), rival=(13, 8))
        self.make("wick", "Blade", "Sniper", "Ranger", "Sniper")
        game.point(1, 1)
        game.press("A", 40)
        rows = game.u32(symbol("gBmMapRange"))
        shown = {(x, y) for y in range(10) for x, n in enumerate(game.read(game.u32(rows + 4 * y), 15)) if n}
        # The arena is bare here, so every tile they can walk to counts
        moves = game.read(symbol("gClassData") + (constant("JOB_SNIPER") - 1) * 84 + 0x12, 1)[0]
        meant = {(x, y) for x in range(15) for y in range(10) if abs(x - 1) + abs(y - 1) <= moves + 5}
        meant -= {(x, y) for x, y in meant if not (0 < x < 14 and 0 < y < 9)}
        self.assertEqual({(x, y) for x, y in shown if 0 < x < 14 and 0 < y < 9}, meant)
        game.screenshot("fixes3_sniper_tiles")

    def test_b22_what_a_mages_burn_looks_like(self) -> None:
        """It had no mark, so nobody saw that it was there."""
        game = self.begin(wick=(2, 4), rival=(4, 4))
        self.make("wick", "Mage")
        game.attack("wick", (2, 4), "rival", "hit")
        self.assertTrue(game.call("Trouble_PutMarks", game.unit_address("rival")))
        game.screenshot("fixes3_singed")


class Told(Powers):
    def test_b22_a_weapon_knocked_loose_is_told(self) -> None:
        game = self.begin(wick=(3, 4), rival=(4, 4))
        self.make("wick", "Blade", "Rogue")
        game.aim("wick", (3, 4), "rival")
        game.dice("hit", "miss")
        game.press("A", 4)
        said = set()
        for _ in range(60):
            game.wait(5)
            said.add(game.message)
        self.assertIn("KNOCKED_LOOSE", said)


class Guide(BuildTest):
    def open(self, *commands: str, won: int = 0):
        fight = self.run_bout(won)
        fight.map_menu()
        for command in commands:
            fight.choose(command)
        return fight

    def test_b24_team_and_classes_are_behind_one_command(self) -> None:
        fight = self.open("Guide")
        self.assertEqual(fight.menu(), ["Rules", "Classes", "Team"])
        fight.screenshot("fixes3_guide")
        fight.choose("Classes")
        wait_page(fight, "Your team")

    def test_b24_the_menu_fits_the_screen(self) -> None:
        fight = self.run_bout()
        fight.chants("BOO")
        fight.roar = 6
        fight.act("orsa", fight.unit("orsa").at)
        shown = fight.map_menu()
        self.assertTrue({"Encore", "Chant", "End", "Guide"} <= set(shown), shown)
        self.assertLessEqual(len(shown), 9)
        fight.screenshot("fixes3_full_menu")

    def test_every_rule_can_be_read(self) -> None:
        fight = self.open("Guide", "Rules")
        seen = wait_page(fight, "Rules")
        self.assertGreaterEqual(seen.count, ENTRIES)
        for row in range(seen.count):
            seen = wait_page(fight, "Rules")
            self.assertEqual(seen.at, row)
            name = seen.row
            self.assertTrue(all(seen.about), name)
            self.assertEqual(too_long(fight), [], name)
            fight.press("A", 30)
            inside = wait_page(fight, name)
            for _ in range(inside.count):
                self.assertEqual(too_long(fight), [], name)
                fight.press("D", 6)
            fight.screenshot(f"fixes3_rule_{row}")
            fight.press("B", 30)
            fight.press("D", 6)
        for _ in range(3):
            fight.press("B", 40)
        fight.wait(60)
        self.assertTrue(fight.is_our_turn())
        fight.screenshot("fixes3_back_on_the_map")


class Chants(BuildTest):
    def test_b94_quiet_chants_have_a_command_too(self) -> None:
        fight = self.run_bout()
        fight.chants("SCARS", "UNDERDOGS")
        self.assertIn("Chant", fight.map_menu())
        fight.choose("Chant")
        self.assertEqual(fight.menu(), ["What they do"])
        fight.choose("What they do")
        self.assertEqual(wait_page(fight, "Chants").rows, ["Scars", "Underdogs"])
        fight.press("B", 60)
        fight.wait(60)
        self.assertTrue(fight.is_our_turn())

    def test_b94_the_menu_says_what_each_costs(self) -> None:
        fight = self.run_bout()
        fight.chants("BOO", "SWITCH", "ARM_ME")
        fight.roar = 5
        fight.map_menu()
        fight.choose("Chant")
        self.assertEqual(fight.menu(), ["Boo", "Switch", "Arm Me", "What they do"])
        fight.screenshot("fixes3_chant_costs")

    def test_b94_a_quiet_chant_says_when_it_pays(self) -> None:
        fight = self.duel()
        fight.chants("SCARS")
        fight.set("kesh", health=10)
        fight.roar = 3
        fight.aim("kesh", (3, 7), "rival")
        fight.dice("hit", "miss")
        fight.press("A", 30)
        said = set()
        for _ in range(60):
            said.add(fight.message)
            fight.wait(5)
        self.assertIn("CHANT_PAID", said)
        self.assertEqual(fight.roar, 4)


class Words(Growing):
    def test_the_team_page_says_whole_sentences(self) -> None:
        game = self.rest()
        game.press("S", 20)
        wait_page(game, "Your team")
        seen = go_to(game, "Pasts, names and Chants")
        self.assertTrue(" ".join(seen.about).endswith("."), seen.about)
        self.assertEqual(too_long(game), [])

    def growing(self, name: str, level: int = 3, first: str = "") -> tuple[Page, Page]:
        """Kesh picks a class: the page to pick from, and what it did"""
        game = self.rest()
        self.make(game, "kesh", level, "Blade", first)
        self.next_day(game)
        asked = go_to(game, name)
        self.assertEqual(too_long(game), [])
        pick(game, name)
        return asked, wait_page(game, "Before")

    def test_an_assassin_is_not_a_assassin(self) -> None:
        for name, words in (("Assassin", "an Assassin."), ("Hero", "a Hero.")):
            with self.subTest(name):
                _, seen = self.growing(name)
                self.assertIn(f"is now {words}", seen.about[0])

    def test_b53_mending_says_whose_it_is(self) -> None:
        game = Rest.at("SHOP", 2, 1)
        self.addCleanup(game.close)
        set_coins(game, 9)
        hold(game, "orsa", (item("AXE_STEEL"), 2))
        pick(game, "Mend")
        self.assertIn("Orsa", " ".join(wait_page(game, "Mend").about))
        game.screenshot("fixes3_mend")

    def test_b23_the_pick_says_what_is_smaller_as_a_second_class(self) -> None:
        for name, whole, small in (("Assassin", "once a turn", "once a fight"), ("Swordmaster", "triple", "critical")):
            with self.subTest(name):
                asked, _ = self.growing(name)
                self.assertIn(whole, " ".join(asked.about).lower())
                asked, _ = self.growing(name, 6, "Hero")
                self.assertIn(small, " ".join(asked.about).lower())
                self.assertNotIn(whole, " ".join(asked.about).lower())

    def test_what_did_not_change_is_not_shown_as_a_change(self) -> None:
        """Moves 6 to 6, for one"""
        _, seen = self.growing("Hero", 6, "Swordmaster")
        self.assertNotRegex(" ".join(seen.rows + seen.beside), r"(\d+) to \1\b")


if __name__ == "__main__":
    unittest.main()
