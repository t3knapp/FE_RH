"""Classes picked at levels 4 and 6, and the legend after the second boss, in the real game: B22, B23, B24, B57 and
B60, and recruits who have picked."""

import json
import unittest
from pathlib import Path

from building import HEAL, BuildTest
from resting import Page, Rest, all_rows, go_to, hold, item, page, pick, set_coins, too_long, wait_page

from game import STEPS, constant, symbol

LIBRARY = json.loads((Path(__file__).parents[2] / "docs/arena/classes/data/classes.json").read_text())
CLASSES = {made["name"]: made for made in LIBRARY["classes"]}
PATHS = LIBRARY["paths"]
KINDS = ("Sword", "Lance", "Axe", "Bow", "Staff", "Anima", "Light", "Dark")
NUMBERS = ("hp", "pow", "skl", "spd", "def", "res")
LEVEL, EXP, RANKS = 8, 9, 0x28
MATES, MATE = 24, 12  # in struct Run
EPITHETS, START, SECOND, LEGEND = 2, 8, 9, 10  # in struct Mate
LEGEND_MADE = 22  # in struct Run
PLACES = {"lord": 0, "orsa": 1, "kesh": 2}


def job(name: str) -> int:
    return constant("JOB_" + name.upper().replace(" ", "_"))


class Growing(unittest.TestCase):
    def rest(self, step: str = "REST", won: int = 1, seed: int = 1) -> Rest:
        game = Rest.at(step, won, seed)
        self.addCleanup(game.close)
        wait_page(game)
        return game

    def mate(self, game: Rest, who: str, field: int, value: int | None = None) -> int:
        at = game.place("gRun") + MATES + PLACES[who] * MATE + field
        if value is not None:
            game.write(at, bytes([value]))
        return game.read(at, 1)[0]

    def make(self, game: Rest, who: str, level: int, start: str, first: str = "", second: str = "") -> None:
        """Someone with these classes, by writing them down. Their numbers stay as they are."""
        address = game.unit_address(who)
        game.write(address + LEVEL, bytes([level]))
        self.wear(game, who, first or start)
        self.mate(game, who, START, job(start))
        self.mate(game, who, SECOND, job(second) if second else 0)

    def wear(self, game: Rest, who: str, name: str) -> None:
        table = symbol("gClassData") + (job(name) - 1) * 84
        game.write(game.unit_address(who) + 4, table.to_bytes(4, "little"))
        game.write(game.unit_address(who) + RANKS, game.read(table + 0x2C, 8))

    def numbers(self, game: Rest, who: str) -> list[int]:
        unit = game.unit(who)
        return [unit.max_health, *unit.stats]

    def next_day(self, game: Rest) -> Page:
        """The rest action is over. Whatever was earned is asked before the next screen."""
        pick(game, "Patch")
        wait_page(game, "patched")
        game.press("A", 40)
        return wait_page(game)


class FirstClass(Growing):
    def test_b22_every_path_can_be_taken(self) -> None:
        for start, classes in PATHS.items():
            for first in classes:
                with self.subTest(start=start, first=first), Rest.at("REST") as game:
                    wait_page(game)
                    self.make(game, "kesh", 4, start)
                    before = self.numbers(game, "kesh")
                    seen = self.next_day(game)
                    self.assertIn("Pick a class", seen.title)
                    self.assertEqual([row.strip() for row in seen.rows], classes)
                    pick(game, first)
                    self.assertIn("Before", wait_page(game, "Before").title)
                    self.assertEqual(game.unit("kesh").job, job(first))
                    gain = [CLASSES[first]["gain3"][n] for n in NUMBERS]
                    self.assertEqual(self.numbers(game, "kesh"), [b + g for b, g in zip(before, gain, strict=True)])
                    ranks = game.read(game.unit_address("kesh") + RANKS, 8)
                    for kind in CLASSES[first]["weapons"]:
                        self.assertGreater(ranks[KINDS.index(kind)], 0, kind)

    def test_b22_nobody_picks_before_level_4(self) -> None:
        game = self.rest(won=2)
        self.make(game, "kesh", 3, "Blade")
        self.assertNotIn("class", self.next_day(game).title)

    def test_b22_a_lesson_brings_the_class_before_the_first_boss_and_nothing_else_does(self) -> None:
        for won, taught in ((1, True), (2, True), (2, False)):
            with self.subTest(won=won, taught=taught):
                game = self.rest(won=won)
                for who in PLACES:
                    game.write(game.unit_address(who) + LEVEL, bytes([won + 1]))
                if taught:
                    pick(game, "Train")
                    wait_page(game, "Who gets a lesson")
                    pick(game, "Kesh")
                    game.wait(20)
                    seen = wait_page(game)
                    while "class" not in seen.title and "shop" not in seen.title:
                        game.press("A", 40)
                        seen = wait_page(game)
                else:
                    seen = self.next_day(game)
                level = game.read(game.unit_address("kesh") + LEVEL, 1)[0]
                self.assertEqual(level, won + 1 + taught)
                self.assertEqual("Pick a class for Kesh" in seen.title, taught and won == 2, seen.title)

    def test_b22_whoever_had_a_lesson_after_the_first_bout_picks_after_the_second(self) -> None:
        game = self.rest("LEVEL", won=2)
        self.make(game, "kesh", 4, "Blade")
        for who in ("lord", "orsa"):
            game.write(game.unit_address(who) + LEVEL, b"\3")
        game.press("A", 40)
        self.assertEqual(wait_page(game).title, "Pick a class for Kesh")
        pick(game, "Hero")
        wait_page(game, "Before")
        game.press("A", 40)
        self.assertNotIn("class", wait_page(game).title)

    def test_b22_the_level_after_a_fight_leads_straight_to_the_pick(self) -> None:
        game = self.rest("LEVEL", won=3)
        for who in PLACES:
            game.write(game.unit_address(who) + LEVEL, b"\4")
        game.press("A", 40)
        titles = []
        for _ in range(6):
            seen = wait_page(game)
            titles.append(seen.title)
            game.press("A", 40)
        expected = [t for who in ("Noble", "Orsa", "Kesh") for t in (f"Pick a class for {who}", "Before and after")]
        self.assertEqual(titles, expected, "everyone picks, one after the other")

    def test_b22_the_noble_grows_along_the_path_of_their_weapon(self) -> None:
        game = self.rest()
        game.write(game.unit_address("lord") + LEVEL, b"\4")
        self.assertEqual([row.strip() for row in self.next_day(game).rows], PATHS["Blade"])

    def test_b22_there_is_no_way_past_the_pick_and_switching_off_brings_it_back(self) -> None:
        game = self.rest()
        self.make(game, "kesh", 4, "Blade")
        self.next_day(game)
        game.press("B", 20)
        self.assertIn("Pick a class", wait_page(game).title)
        game.power_cycle()
        game.leave_title()
        self.assertIn("Pick a class", wait_page(game).title)
        pick(game, "Hero")
        wait_page(game, "Before")
        game.power_cycle()
        game.leave_title()
        self.assertNotIn("Pick", wait_page(game).title, "a pick is made once")
        self.assertEqual(game.unit("kesh").job, job("Hero"))


class SecondClass(Growing):
    def test_b23_every_pair_can_be_taken(self) -> None:
        for start, classes in PATHS.items():
            for first in classes:
                rest = [name for name in classes if name != first]
                for second in rest:
                    with self.subTest(start=start, first=first, second=second), Rest.at("REST") as game:
                        wait_page(game)
                        self.make(game, "kesh", 6, start, first)
                        before, weapons = self.numbers(game, "kesh"), game.read(game.unit_address("kesh") + RANKS, 8)
                        seen = self.next_day(game)
                        self.assertIn("second", seen.title)
                        self.assertEqual([row.strip() for row in seen.rows], [f"Also a {name}" for name in rest])
                        pick(game, second)
                        wait_page(game, "Before")
                        self.assertEqual(game.unit("kesh").job, job(first), "their figure stays")
                        self.assertEqual(self.mate(game, "kesh", SECOND), job(second))
                        self.assertEqual(game.read(game.unit_address("kesh") + RANKS, 8), weapons, "no new weapons")
                        gain = [CLASSES[second]["gain6"][n] for n in NUMBERS]
                        self.assertEqual(self.numbers(game, "kesh"), [b + g for b, g in zip(before, gain, strict=True)])


class Legends(Growing):
    """One a run, whom the player picks after the second boss"""

    def after(self, won: int = 6, step: str = "LEVEL", picks: tuple[str, str] = ("Hero", "Assassin")) -> Rest:
        """A team with both classes, on the page about levels"""
        game = self.rest(step, won=won)
        for who, start in (("lord", "Blade"), ("orsa", "Blade"), ("kesh", "Blade")):
            self.make(game, who, 7, start, *picks)
        return game

    def test_b57_the_player_picks_who_and_then_which_power(self) -> None:
        for who, wanted in (("kesh", "Hero"), ("lord", "Assassin")):
            with self.subTest(who=who, power=wanted):
                game = self.after()
                before = self.numbers(game, who)
                game.press("A", 40)
                seen = wait_page(game, "legend")
                self.assertEqual(seen.title, "Make one a legend")
                self.assertEqual(seen.count, 3)
                self.assertEqual(too_long(game), [])
                pick(game, "Noble" if who == "lord" else who.capitalize())
                seen = wait_page(game, "Which power")
                self.assertEqual([row.strip() for row in seen.rows], ["Legendary Hero", "Legendary Assassin"])
                self.assertEqual(too_long(game), [])
                pick(game, wanted)
                wait_page(game, "Before")
                self.assertEqual(self.mate(game, who, LEGEND), job(wanted))
                gain = [LIBRARY["gain9"][n] for n in NUMBERS]
                self.assertEqual(self.numbers(game, who), [b + g for b, g in zip(before, gain, strict=True)])
                game.press("A", 40)
                self.assertNotIn("legend", wait_page(game).title, "only one")

    def test_b57_the_second_question_leads_back_to_the_first(self) -> None:
        game = self.after()
        game.press("A", 40)
        wait_page(game, "Make one")
        pick(game, "Orsa")
        wait_page(game, "Which power")
        game.press("B", 20)
        wait_page(game, "Make one")
        game.press("B", 20)
        wait_page(game, "Make one")
        self.assertEqual([self.mate(game, who, LEGEND) for who in PLACES], [0, 0, 0])
        pick(game, "Kesh")
        wait_page(game, "Which power")
        pick(game, "Hero")
        wait_page(game, "Before")
        self.assertEqual([self.mate(game, who, LEGEND) for who in PLACES], [0, 0, job("Hero")])

    def test_b57_switching_off_on_either_question_brings_it_back(self) -> None:
        game = self.after()
        game.press("A", 40)
        for title in ("Make one", "Which power"):
            wait_page(game, "Make one")
            if title == "Which power":
                pick(game, "Kesh")
                wait_page(game, title)
            game.power_cycle()
            game.leave_title()
        wait_page(game, "Make one")

    def test_b57_no_one_takes_a_legends_place(self) -> None:
        game = self.after(step="REST")
        self.next_day_is_legend(game)
        pick(game, "Kesh")
        wait_page(game, "Which power")
        pick(game, "Hero")
        wait_page(game, "Before")
        self.mate(game, "kesh", LEGEND, 0)  # as if somebody else were in their place
        game.power_cycle()
        game.leave_title()
        self.assertNotIn("legend", wait_page(game).title)

    def next_day_is_legend(self, game: Rest) -> None:
        self.assertEqual(self.next_day(game).title, "Make one a legend")

    def test_b57_neither_level_9_nor_two_epithets_bring_one_sooner(self) -> None:
        game = self.after(won=5, step="REST")
        self.make(game, "kesh", 9, "Blade", "Hero", "Assassin")
        self.mate(game, "kesh", EPITHETS, 1)
        self.mate(game, "kesh", EPITHETS + 1, 2)
        self.assertNotIn("legend", self.next_day(game).title)

    def test_b57_whoever_still_has_a_class_to_pick_does_that_first(self) -> None:
        game = self.after()
        self.make(game, "orsa", 7, "Blade", "Hero")
        game.press("A", 40)
        self.assertIn("second", wait_page(game).title)
        pick(game, "Assassin")
        wait_page(game, "Before")
        game.press("A", 40)
        self.assertEqual(wait_page(game).title, "Make one a legend")

    def test_b24_the_team_page_says_when_the_legend_comes(self) -> None:
        for won, says in ((4, "After the second boss, one legend:"), (7, "The one legend is chosen.")):
            with self.subTest(won):
                game = self.after(won=won, step="REST")
                game.write(game.place("gRun") + LEGEND_MADE, bytes([won > 6]))
                game.press("S", 20)
                seen = wait_page(game, "Your team")
                self.assertEqual(seen.about[0], says)
                self.assertEqual(too_long(game), [])


class BeforeAndAfter(Growing):
    def test_b60_old_and_new_numbers_stand_side_by_side(self) -> None:
        game = self.rest()
        self.make(game, "kesh", 4, "Blade")
        old = self.numbers(game, "kesh")
        self.next_day(game)
        pick(game, "Swordmaster")
        seen = wait_page(game, "Before")
        words = " ".join(seen.rows)
        names = ("Health", "Power", "Skill", "Speed", "Defense", "Resist")
        for name, before, now in zip(names, old, self.numbers(game, "kesh"), strict=True):
            self.assertIn(f"{name} {before} to {now}", words)
        self.assertIn("Moves 5 to 6", words)
        self.assertIn("Kesh is now a Swordmaster.", seen.about[0])


class Ahead(Growing):
    def test_b24_exp_and_the_classes_ahead_can_be_read_between_fights(self) -> None:
        game = self.rest()
        self.make(game, "kesh", 3, "Blade")
        game.write(game.unit_address("kesh") + EXP, bytes([40]))
        self.make(game, "orsa", 4, "Crusher", "Hero")
        game.press("S", 20)
        seen = wait_page(game, "Your team")
        self.assertEqual(seen.count, 4)
        game.press("D", 6)
        seen = wait_page(game)
        self.assertIn("Adds a second class in 200 exp:", seen.about[0])
        self.assertEqual(seen.about[1], "Berserker, Warrior")
        game.press("D", 6)
        seen = wait_page(game)
        self.assertIn("Picks a class in 60 exp:", seen.about[0])
        self.assertEqual(seen.about[1], "Swordmaster, Assassin, Hero")
        game.press("B", 20)
        self.assertIn("Time for", wait_page(game).title, "back where they were")

    def test_b24_and_from_the_road_map(self) -> None:
        with Rest() as game:
            game.wait(400)
            game.start_run(1, "ROAD", 1)
            game.wait(120)
            before = game.read(game.place("gRun"), 24)
            for _ in range(2):  # and again, once the map is back
                game.press("S", 60)
                self.assertEqual(wait_page(game, "Your team").count, 4)
                game.press("B", 120)
                self.assertIsNone(page(game))
                self.assertEqual(STEPS[game.read(game.place("gRun") + 4, 1)[0]], "ROAD")
            game.screenshot("road_after_ahead")
            self.assertEqual(game.read(game.place("gRun"), 24), before)
            game.press("A", 60)
            self.assertNotEqual(STEPS[game.read(game.place("gRun") + 4, 1)[0]], "ROAD", "the way on is still open")

    def test_b24_and_in_a_fight(self) -> None:
        with Rest() as game:
            game.wait(400)
            game.start_run(1, "READY", 1)
            game.wait_for_turn()
            game.point(*game._empty_spot())
            game.press("A", 40)
            game.choose("Guide")
            game.choose("Classes")
            self.assertEqual(wait_page(game, "Your team").count, 4)
            game.screenshot("ahead_in_a_fight")
            game.press("B", 60)
            self.assertIsNone(page(game))
            self.assertTrue(game.is_our_turn())
            game.screenshot("after_ahead")

    def test_b24_deeds_and_pasts_open_from_there(self) -> None:
        game = self.rest()
        game.press("S", 20)
        wait_page(game, "Your team")
        for row in (0, 3):
            with self.subTest(row=row):
                for _ in range(row):
                    game.press("D", 6)
                game.press("A", 30)
                self.assertNotIn("Your team", wait_page(game).title) if row == 0 else self.assertGreater(
                    wait_page(game).count, 4
                )
                game.screenshot(f"ahead_opens_{row}")
                game.press("B", 30)
                self.assertEqual(wait_page(game, "Your team").count, 4)


class Recruits(Growing):
    """BREAK.md, "What a recruit brings, by stage"."""

    def recruit(self, won: int) -> tuple[Rest, int]:
        game = self.rest("REST", won)
        for _ in range(8):  # whatever the three have earned comes first
            if "Time for" in wait_page(game).title:
                break
            game.press("A", 40)
        pick(game, "Recruit")
        wait_page(game, "joins")
        shown = all_rows(game)[0]
        game.press("A", 30)
        fourth = list(game.units("blue"))[3]
        self.assertIn(fourth.job, [job(name) for name in CLASSES if name in shown], "as the page said")
        return game, fourth.slot

    def classes(self, game: Rest, slot: int) -> tuple[int, int, int]:
        unit = next(u for u in game.units("blue") if u.slot == slot)
        mate = game.read(game.place("gRun") + MATES + (slot - 1) * MATE, MATE)
        return unit.job, mate[START], mate[SECOND]

    def test_b22_before_the_first_boss_they_have_no_class_of_their_own_yet(self) -> None:
        for won in (1, 2):
            with self.subTest(won=won):
                now, start, second = self.classes(*self.recruit(won))
                self.assertEqual((now, second), (start, 0))

    def test_b22_from_fight_3_on_they_have_a_first_class_and_from_5_on_two(self) -> None:
        by_job = {job(name): name for name in CLASSES}
        for won in (3, 4, 5, 7, 8):
            with self.subTest(won=won):
                game, slot = self.recruit(won)
                now, start, second = self.classes(game, slot)
                path = PATHS[by_job[start]]
                self.assertIn(by_job[now], path)
                if won < 5:
                    self.assertEqual(second, 0)
                else:
                    self.assertIn(by_job[second], path)
                    self.assertNotEqual(second, now)
                level = game.read(game.unit_address_of(slot) + LEVEL, 1)[0]
                self.assertEqual(level, won + 1)
                self.assertEqual(STEPS[game.read(game.place("gRun") + 4, 1)[0]], "REST")


if __name__ == "__main__":
    unittest.main()


class Lessons(BuildTest):
    def test_b20_a_staff_teaches_nothing(self) -> None:
        fight = self.begin("rival")
        fight.plain("kesh", HEAL)
        fight.stand("kesh", (12, 3))
        fight.plain("lord", 0x03, health=5)
        fight.walk("kesh", 12, 3)
        fight.choose("Staff")
        fight.press("A", 30)
        fight.aim_at("lord")
        fight.settle()
        self.assertGreater(fight.unit("lord").health, 5)
        self.assertEqual(fight.read(fight.unit_address("kesh") + 9, 1), b"\0")


class Words(Growing):
    def test_the_team_page_says_whole_sentences(self) -> None:
        game = self.rest()
        game.press("S", 20)
        wait_page(game, "Your team")
        seen = go_to(game, "Pasts, names and Chants")
        self.assertTrue(" ".join(seen.about).endswith("."), seen.about)
        self.assertEqual(too_long(game), [])

    def growing(self, name: str, level: int = 4, first: str = "") -> tuple[Page, Page]:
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
