"""The one legend of a run is gold: B143 to B146. Read from the screen itself, dot by dot.

The fight is [fight.tricks], where nobody has a class of ours until a test says so."""

import os
import unittest
from collections import Counter
from collections.abc import Callable
from functools import partial

from building import BuildTest
from keeping import COMMON, KINDS, BeastFight
from resting import pick, wait_page
from test_classes import CLASSES, LEGEND, Powers
from test_levels import Growing

from game import SHOTS, Game, constant, symbol

Color = tuple[int, int, int]
Box = tuple[int, int, int, int]  # left, top, right, bottom
Shots = list[dict[Box, Counter[Color]]]  # of a battle, one moment after the other


def between(low: int, high: int, up: int) -> int:
    return (low * (20 - up) + high * up) // 20


# In the game's own steps of 0 to 31
BLUES = {(7, 7, 18), (7, 10, 28), (5, 20, 31), (3, 30, 31)}  # what only the player's figures wear on the sand
STEPS_UP = [(12, 5, 0), (24, 12, 0), (30, 19, 0), (31, 27, 6), (31, 31, 23)]
GLEAM = STEPS_UP[-1]  # never there but in the gleam
GOLDS: set[Color] = {  # each of the four, and on its way to the next one and back in a gleam
    (between(low[0], high[0], up), between(low[1], high[1], up), between(low[2], high[2], up))
    for low, high in zip(STEPS_UP, STEPS_UP[1:], strict=False)
    for up in (0, 7, 14, 20)
}
IN_BATTLE = {(9, 5, 2), (14, 8, 1), (22, 14, 1), (29, 21, 3), (31, 26, 8), (31, 30, 19), (31, 31, 27)}
SCREEN: Box = (0, 0, 240, 160)
OUR_SIDE: Box = (120, 30, 240, 112)  # of the battle screen, between the names above and the panels below
THEIR_SIDE: Box = (0, 30, 120, 112)
OUR_PANEL: Box = (121, 114, 240, 160)
THEIR_PANEL: Box = (0, 114, 119, 160)
LOOKS = tuple(name for name, made in CLASSES.items() if made["kind"] != "starter")


def see(game: Game, box: Box = SCREEN) -> Counter[Color]:
    """How many dots of each color are in there now"""
    SHOTS.mkdir(parents=True, exist_ok=True)
    raw = SHOTS / f"gold_{os.getpid()}.ppm"
    game.send(f"s {raw}")
    game.read(0x02000000, 1)  # the harness is done with it once it answers
    data = raw.read_bytes()[-240 * 160 * 3 :]
    raw.unlink()
    left, top, right, bottom = box
    dots: Counter[Color] = Counter()
    for y in range(top, bottom):
        row = data[(y * 240 + left) * 3 : (y * 240 + right) * 3]
        dots.update((r >> 3, g >> 3, b >> 3) for r, g, b in zip(row[::3], row[1::3], row[2::3], strict=True))
    return dots


def tile(at: tuple[int, int]) -> Box:
    x, y = at
    return x * 16, y * 16, x * 16 + 16, y * 16 + 16


def count(dots: Counter[Color], colors: set[Color]) -> int:
    return sum(dots[color] for color in colors)


def is_yellow(color: Color) -> bool:
    """Gold, bronze or brass: red over green over blue, and far from gray"""
    r, g, b = color
    return r >= g > b and r - b >= 9 and (r - g) * 4 <= (r - b) * 3


def yellow(dots: Counter[Color]) -> int:
    return sum(n for color, n in dots.items() if is_yellow(color))


def most(plain: Shots, gold: Shots, box: Box, amount: Callable[[Counter[Color]], int]) -> int:
    """How much more there is in the same moment of the same fight"""
    return max(amount(b[box]) - amount(a[box]) for a, b in zip(plain, gold, strict=True))


def clothes(dots: Counter[Color]) -> int:
    return count(dots, IN_BATTLE)


def light(color: Color) -> float:
    """As the rules for readable pages on the web work it out"""
    parts = [c / 31 / 12.92 if c / 31 <= 0.04 else ((c / 31 + 0.055) / 1.055) ** 2.4 for c in color]
    return 0.2126 * parts[0] + 0.7152 * parts[1] + 0.0722 * parts[2]


def contrast(one: Color, other: Color) -> float:
    a, b = sorted((light(one), light(other)))
    return (b + 0.05) / (a + 0.05)


class Gold(Powers):
    def is_gold(self, box: Box) -> bool:
        """Either gold or blue, or something is wrong"""
        dots = see(self.game, box)
        golds, blues = count(dots, GOLDS), count(dots, BLUES)
        self.assertNotEqual(golds > 25, blues > 25, f"{golds} gold, {blues} blue")
        return golds > 25

    def crown(self, who: str, first: str = "Hero", second: str = "Assassin") -> None:
        self.make(who, "Blade", first, second, legend=first)

    def redraw(self) -> None:
        """As every step on the sand does"""
        self.game.call("RefreshUnitSprites")
        self.game.wait(4)

    def away(self) -> None:
        self.game.point(7, 9)
        self.game.wait(30)


class OnTheSand(Gold):
    def test_b143_the_legend_alone_is_gold(self) -> None:
        game = self.begin(lord=(3, 6), vey=(5, 6), captain=(9, 6))
        for who in ("lord", "vey"):
            self.make(who, "Blade", "Hero", "Assassin")
        self.away()
        self.redraw()
        self.assertEqual([self.is_gold(tile(at)) for at in ((3, 6), (5, 6))], [False, False])
        self.crown("vey")
        self.redraw()
        self.assertEqual([self.is_gold(tile(at)) for at in ((3, 6), (5, 6))], [False, True])
        self.assertLess(count(see(game, tile((9, 6))), GOLDS), 25, "a rival")
        game.screenshot("gold_sand")

    def test_b143_it_gleams_for_a_moment_every_two_seconds_or_so(self) -> None:
        game = self.begin(lord=(3, 6), vey=(5, 6))
        self.crown("vey")
        self.away()
        self.redraw()
        lit = []
        for _ in range(180):  # six seconds
            game.wait(2)
            lit.append(see(game, tile((5, 6)))[GLEAM] > 0)
        starts = [i for i in range(1, len(lit)) if lit[i] and not lit[i - 1]]
        self.assertIn(len(starts), (2, 3, 4))
        for one, next_one in zip(starts, starts[1:], strict=False):
            self.assertTrue(90 <= (next_one - one) * 2 <= 180, "every two seconds or so")
        self.assertLess(sum(lit), len(lit) // 5, "only a moment")

    def test_b143_gold_while_they_walk_and_gray_once_they_moved(self) -> None:
        game = self.begin(lord=(1, 8), vey=(3, 6), captain=(12, 2))
        self.crown("vey")
        self.redraw()
        game.point(3, 6)
        game.press("A", 30)
        game.point(5, 6)
        game.press("A", 0)
        way = []
        for _ in range(12):
            game.wait(3)
            dots = see(game, (40, 80, 104, 112))
            way.append((count(dots, GOLDS) > 25, count(dots, BLUES)))
        self.assertTrue(all(gold for gold, _ in way), way)
        for _ in range(20):
            if game.find_proc("sProc_Menu"):
                break
            game.wait(5)
        game.choose("Wait")
        game.wait(30)
        self.away()
        dots = see(game, tile((5, 6)))
        self.assertEqual((count(dots, GOLDS), count(dots, BLUES)), (0, 0), "gray like anyone else")

    def test_b143_on_the_pages_that_show_the_team(self) -> None:
        game = self.begin(lord=(1, 8), vey=(3, 6), moth=(5, 6))
        for who in ("vey", "moth"):
            self.make(who, "Blade", "Hero", "Assassin")
        for legend in (False, True):
            if legend:
                self.crown("vey")
            game.point(3, 6)
            game.press("r", 60)
            page = see(game, (64, 112, 97, 148))
            game.screenshot(f"gold_page_{legend}")
            game.press("B", 60)
            with self.subTest("someone's own page", legend=legend):
                self.assertEqual(count(page, GOLDS) > 25, legend)
            with self.subTest("the list of the team", legend=legend):
                game.point(7, 9)
                game.press("A", 40)
                game.choose("Unit")
                game.wait(60)
                golds = count(see(game, (4, 48, 26, 160)), GOLDS)
                game.screenshot(f"gold_list_{legend}")
                self.assertEqual(golds > 25, legend, f"{golds} dots of gold")
            with self.subTest("someone's page, from the list", legend=legend):
                for _ in range(2):  # the noble, Moth, Vey
                    game.press("D", 20)
                game.press("r", 60)
                golds = count(see(game, (64, 112, 97, 148)), GOLDS)
                game.screenshot(f"gold_list_page_{legend}")
                self.assertEqual(golds > 25, legend, f"{golds} dots of gold")
                game.press("B", 60)
                golds = count(see(game, (4, 48, 26, 160)), GOLDS)
                self.assertEqual(golds > 25, legend, f"back on the list, {golds} dots of gold")
                game.press("B", 60)

    def test_b143_on_the_page_about_the_fight(self) -> None:
        """Its plate with the time has the same set of colors as the legend elsewhere. It shows the noble first"""
        for legend in (False, True):
            with self.subTest(legend=legend):
                game = self.begin(lord=(3, 6), captain=(9, 6))
                self.make("lord", "Blade", "Hero", "Assassin", legend="Hero" if legend else "")
                self.away()
                game.press("A", 40)
                game.choose("Status")
                game.wait(90)
                game.screenshot(f"gold_status_{legend}")
                for side in ("ours", "theirs", "ours again"):
                    self.assertLess(yellow(see(game, (150, 124, 232, 152))), 150, f"the plate, {side}")
                    golds = count(see(game, (128, 52, 156, 78)), GOLDS)
                    if side != "theirs":
                        self.assertEqual(golds > 25, legend, f"{golds} dots of gold, {side}")
                    game.press("R" if side == "ours" else "L", 40)

    def test_b143_the_sand_is_right_again_after_each_page(self) -> None:
        """The roar meter, the figure and its gleam. Pages borrow colors from both"""
        meter: Box = (104, 0, 152, 16)
        for page in ("Status", "Unit"):
            with self.subTest(page):
                game = self.begin(lord=(3, 6), captain=(9, 6))
                self.crown("lord")
                self.away()
                self.redraw()
                before = see(game, meter)
                game.press("A", 40)
                game.choose(page)
                game.wait(90)
                self.assertNotEqual(see(game, meter), before, "the page is up")
                game.press("B", 90)
                game.screenshot(f"gold_after_{page}")
                self.assertEqual(see(game, meter), before)
                self.assertTrue(self.is_gold(tile((3, 6))))
                gleams = 0
                for _ in range(75):
                    game.wait(2)
                    gleams += see(game, tile((3, 6)))[GLEAM] > 0
                self.assertGreater(gleams, 0, "it gleams")

    def test_b144_never_on_a_rival(self) -> None:
        """Someone whom the rivals took over keeps their notes, and a champion who comes back has the same person"""
        game = self.begin(lord=(3, 6), vey=(5, 6), captain=(9, 6))
        self.crown("vey")
        table = game.read(game.unit_address("vey"), 8)
        game.write(game.unit_address("captain"), table)
        self.away()
        self.redraw()
        self.assertTrue(self.is_gold(tile((5, 6))))
        self.assertLess(count(see(game, tile((9, 6))), GOLDS), 25)

    def test_b145_the_name_box(self) -> None:
        game = self.begin(lord=(3, 6), vey=(5, 6), captain=(9, 6))
        self.crown("vey")
        self.redraw()
        boxes = {}
        for who, at in (("lord", (3, 6)), ("vey", (5, 6)), ("captain", (9, 6))):
            game.point(*at)
            game.wait(60)
            boxes[who] = min((see(game, box) for box in ((0, 0, 88, 40), (0, 120, 88, 160))), key=self.sand)
            game.screenshot(f"gold_name_{who}")
        for other in ("lord", "captain"):
            self.assertGreater(yellow(boxes["vey"]) - yellow(boxes[other]), 600, other)
        fill, _ = max(((c, n) for c, n in boxes["vey"].items() if is_yellow(c)), key=lambda pair: pair[1])
        letters = [n for color, n in boxes["vey"].items() if contrast(color, fill) >= 4.5]
        self.assertGreater(sum(letters), 60, "words that stand out")

    @staticmethod
    def sand(dots: Counter[Color]) -> int:
        """Dots of the bare floor. A box lies where there are fewest"""
        return max(dots.values())


class BeastOnTheSand(Gold, BeastFight):
    def test_b143_a_beast_can_be_one_too(self) -> None:
        self.begin(lord=(1, 8), vey=(3, 6), wick=(5, 6))
        for who, legend in (("vey", 1), ("wick", 0)):
            self.beast(who, "Hound", big=True, forms=("BRUTE", "PINNER"), legend=legend)
        self.away()
        self.redraw()
        self.assertEqual([self.is_gold(tile(at)) for at in ((3, 6), (5, 6))], [True, False])


class Battle(Gold):
    second = "Assassin"  # the class that brings the look of the first

    def watch(self, start: Callable[[], None], name: str) -> Shots:
        """The four parts of the battle screen, a few times while both fighters are on it"""
        game = self.game
        start()
        seen = []
        for i in range(140):
            game.wait(4)
            if game.find_proc("gProc_ekrBattle") and i % 4 == 0:
                seen.append({box: see(game, box) for box in (OUR_SIDE, THEIR_SIDE, OUR_PANEL, THEIR_PANEL)})
                if len(seen) == 6:
                    game.screenshot(name)
            if len(seen) == 9:
                break
        self.assertEqual(len(seen), 9, "no battle screen")
        return seen

    def attack(self, first: str, legend: bool) -> Shots:
        game = self.begin(animations=True, vey=(3, 6), captain=(5, 6))
        self.make("vey", "Blade", first, self.second, legend=first if legend else "")
        game.aim("vey", (3, 6) if first == "Sniper" else (4, 6), "captain")
        game.dice("hit", "hit")
        return self.watch(lambda: game.press("A", 0), f"gold_battle_{first.replace(' ', '_')}_{legend}")


class InBattle(Battle):
    def test_b144_their_clothes_are_gold(self) -> None:
        for first in LOOKS:
            with self.subTest(first):
                plain, gold = (self.attack(first, legend) for legend in (False, True))
                self.assertGreater(most(plain, gold, OUR_SIDE, clothes), 60)

    def test_b144_the_necromancers_cloak_too(self) -> None:
        """It is the largest thing they wear, and often hides the robe. With the community's pictures in the build, the
        original's figure is only worn until the second class"""
        self.second = ""
        mauve = {(23, 20, 23), (16, 12, 15), (11, 8, 10)}
        plain, gold = (self.attack("Necromancer", legend) for legend in (False, True))
        self.assertGreater(max(count(shot[OUR_SIDE], mauve) for shot in plain), 100)
        self.assertEqual(max(count(shot[OUR_SIDE], mauve) for shot in gold), 0)

    def test_b144_b145_the_rivals_side_stays_as_it_was(self) -> None:
        plain, gold = (self.attack("Hero", legend) for legend in (False, True))
        for box in (THEIR_SIDE, THEIR_PANEL):
            self.assertEqual(plain[3][box], gold[3][box])

    def test_b144_b145_when_the_rival_attacks_too(self) -> None:
        fights = []
        for legend in (False, True):
            game = self.begin(animations=True, vey=(3, 6), captain=(5, 6))
            self.make("vey", "Blade", "Hero", "Assassin", legend="Hero" if legend else "")
            game.point(7, 9)
            game.press("A", 40)
            game.dice("hit", "hit")
            fights.append(self.watch(lambda: self.game.choose("End"), f"gold_attacked_{legend}"))
        self.assertGreater(most(fights[0], fights[1], OUR_SIDE, clothes), 60)
        self.assertGreater(most(fights[0], fights[1], OUR_PANEL, yellow), 1500)

    def test_b145_the_panels(self) -> None:
        plain, gold = (self.attack("Hero", legend)[-1][OUR_PANEL] for legend in (False, True))
        self.assertGreater(yellow(gold) - yellow(plain), 1500)
        fill, _ = max(((c, n) for c, n in gold.items() if is_yellow(c)), key=lambda pair: pair[1])
        self.assertGreater(sum(n for color, n in gold.items() if contrast(color, fill) >= 4.5), 100, "words stand out")

    def test_b144_the_sand_is_as_before_afterwards(self) -> None:
        self.attack("Hero", True)
        self.game.settle()
        self.game.wait_for_turn()
        self.crown("vey")
        self.game.write(self.game.unit_address("vey") + 12, b"\0\0\0\0")  # as if they had not moved yet
        self.away()
        self.redraw()
        self.assertTrue(self.is_gold(tile(self.game.unit("vey").at)))

    def test_b143_gold_as_the_sand_comes_back(self) -> None:
        """For a moment before they turn gray. A page seen before the battle changes nothing about it"""
        for page in ("", "Status", "Unit"):
            with self.subTest(page):
                game = self.begin(animations=True, vey=(3, 6), captain=(5, 6))
                self.crown("vey")
                self.redraw()
                if page:
                    self.away()
                    game.press("A", 40)
                    game.choose(page)
                    game.wait(90)
                    game.press("B", 90)
                game.aim("vey", (4, 6), "captain")
                game.dice("hit", "hit")
                self.watch(partial(game.press, "A", 0), f"gold_back_{page}")
                while game.find_proc("gProc_ekrBattle"):
                    game.wait(2)
                golds = []
                for _ in range(30):
                    golds.append(count(see(game, (40, 80, 112, 112)), GOLDS))
                    game.wait(2)
                self.assertGreater(max(golds), 25, golds)
                self.assertLess(golds[-1], 25, "gray now")


class BeastInBattle(Battle, BeastFight):
    def attack(self, first: str, legend: bool) -> Shots:
        game = self.begin(animations=True, vey=(3, 6), captain=(5, 6))
        self.beast("vey", first, big=True, tier=COMMON, forms=("BRUTE", "PINNER"), legend=int(legend))
        game.aim("vey", (4, 6), "captain")
        game.dice("hit", "hit")
        return self.watch(lambda: game.press("A", 0), f"gold_battle_{first.replace(' ', '_')}_{legend}")

    def test_b144_their_clothes_are_gold(self) -> None:
        for kind in KINDS:
            with self.subTest(kind):
                plain, gold = (self.attack(kind, legend) for legend in (False, True))
                self.assertGreater(most(plain, gold, OUR_SIDE, clothes), 60)


class Kept(BuildTest):
    def test_b146_switched_off_it_stays_and_a_new_run_has_none(self) -> None:
        game = self.run_bout(won=6)
        address = game.unit_address("kesh")
        table = symbol("gClassData") + (constant("JOB_HERO") - 1) * 84
        game.write(address + 4, table.to_bytes(4, "little"))
        game.write(
            game.mate("kesh") + 8, bytes([constant("JOB_BLADE"), constant("JOB_ASSASSIN"), constant("JOB_HERO")])
        )
        before = game.unit("kesh")
        game.act("orsa", game.unit("orsa").at)
        game.settle()
        self.assertEqual(self.golden(game), ["kesh"])
        game.power_cycle()
        game.leave_title()
        game.wait_for_turn()
        self.assertEqual(self.golden(game), ["kesh"])
        self.assertEqual(game.unit("kesh"), before, "no number changes")
        game.power_cycle()
        game.start_run(1, "READY", 0)
        game.wait_for_turn()
        self.assertEqual(self.golden(game), [])

    def golden(self, game: Game) -> list[str]:
        """Who of the team is gold now"""
        game.point(*game._empty_spot())
        game.wait(40)
        return [who for who in ("lord", "orsa", "kesh") if count(see(game, tile(game.unit(who).at)), GOLDS) > 25]


class Made(Growing):
    def test_b143_from_the_moment_they_are_picked(self) -> None:
        game = self.rest("LEVEL", won=6)
        for who in ("lord", "orsa", "kesh"):
            self.make(game, who, 7, "Blade", "Hero", "Assassin")
        game.press("A", 40)
        wait_page(game, "Make one")
        pick(game, "Kesh")
        wait_page(game, "Which power")
        pick(game, "Hero")
        wait_page(game, "Before")
        self.assertNotEqual(self.mate(game, "kesh", LEGEND), 0)
        game.press("A", 40)
        pick(game, "That's everyone")
        wait_page(game, "Time for")
        self.next_day(game)
        pick(game, "Go on")
        game.wait_for_turn()
        game.point(*game._empty_spot())
        game.wait(40)
        golds = {w: count(see(game, tile(game.unit(w).at)), GOLDS) > 25 for w in ("lord", "orsa", "kesh")}
        self.assertEqual(golds, {"lord": False, "orsa": False, "kesh": True})


if __name__ == "__main__":
    unittest.main()
