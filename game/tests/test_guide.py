"""The guide, the rules to read in a fight: B24."""

import re
import unittest
from pathlib import Path

from building import BuildTest
from resting import all_rows, pick, too_long, wait_page

from game import constant

HERE = Path(__file__).resolve().parent.parent

ENTRIES = 12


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


class GuideWords(unittest.TestCase):
    """What the guide says, as text/guide.txt has it"""

    def about(self, rule: str) -> str:
        found = re.search(rf"^## {rule}\n((?:(?!##).+\n?)+)", (HERE / "text/guide.txt").read_text(), re.M)
        assert found, f"the guide has no {rule}"
        return " ".join(found[1].split())

    def test_b161_bracing_has_the_name_of_its_command(self) -> None:
        for rule in ("RULE_BRACE_ABOUT", "RULE_SAND_1_ABOUT"):
            self.assertIn("Brace", self.about(rule))
            self.assertNotIn("Wait", self.about(rule))

    def test_b161_what_a_full_case_adds(self) -> None:
        about = self.about("RULE_BOSSES_1_ABOUT")
        self.assertIn(f"{constant('GRIP_FIRST')} more damage", about)
        self.assertIn(f"{constant('GRIP_LATER')} from circuit 2 on", about)


class GuideCoversAll(BuildTest):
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
