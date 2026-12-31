"""The title and the opening menu, in the real game: B135 to B139 and B141. B140 and B142 are in test_tools.py."""

import struct
import sys
import unittest
from dataclasses import dataclass, replace

from fighting import Fight
from resting import page, wait_page
from saving import EVERYTHING, QUIET, STARTS_OVER, TEACHES, Record
from test_gambler import hear

from game import HERE, STEPS, TITLE, Game, names, symbol

sys.path.insert(0, str(HERE / "tools"))
import credits  # noqa: E402
import pictures  # noqa: E402

ALL = ["Continue", "New run", "Champions", "Unlocks", "Options", "Credits"]
SHOWN = 8  # lines of the credits at once
HAND = 0x06010000  # its picture on every page
OPTIONS = 0x40  # struct PlaySt: where its options are


@dataclass
class Menu:
    rows: list[str]
    at: int
    asks: bool  # the rows of New run are up

    @property
    def row(self) -> str:
        return self.rows[self.at]


class Opening(Game):
    def title_is_up(self) -> bool:
        return self.find_proc("sProc_Title") != 0

    def menu_now(self) -> Menu | None:
        """The opening menu, if it waits for a button. struct MenuSeen in src/menu.c"""
        if not self.find_proc("sProc_Opening"):
            return None
        at, count, asks, ready = self.read(self.place("gMenuSeen"), 4)
        words = {number: name for name, number in names()["messages"].items()}
        raw = self.read(self.place("gMenuSeen") + 4, 2 * count)
        rows = [words[int.from_bytes(raw[i : i + 2], "little")] for i in range(0, len(raw), 2)]
        return Menu([ROW[row] for row in rows], at, bool(asks)) if ready else None

    def wait_menu(self) -> Menu:
        for _ in range(60):
            if seen := self.menu_now():
                return seen
            self.wait(5)
        self.screenshot("no_menu")
        raise AssertionError("the menu never opened")

    def open_menu(self, key: str = "S") -> Menu:
        self.bring_record()
        for _ in range(60):
            if self.find_proc("sProc_Opening"):
                return self.wait_menu()
            self.press(key, 12)  # the makers' names before the title go away with it too
        raise AssertionError("the title never led to the menu")

    def pick_row(self, text: str) -> None:
        for _ in range(6):
            if self.wait_menu().row == text:
                self.press("A", 8)
                return
            self.press("D", 6)
        raise AssertionError(f"{text} is not in {self.wait_menu().rows}")

    def wait_credits(self) -> list[tuple[str, str]]:
        """What the credits show, line by line: struct CreditsSeen in src/credits.c"""
        for _ in range(60):
            if self.find_proc("sProc_Credits") and self.read(self.place("gCreditsSeen"), 1)[0]:
                at_lines = [self.u32(self.place("gCreditsSeen") + 4 + 4 * i) for i in range(SHOWN)]
                rows = b"".join(self.read(at, 8) for at in at_lines)
                places = [int.from_bytes(rows[i : i + 4], "little") for i in range(0, len(rows), 4)]
                texts = [self.read(at, 48).split(b"\0")[0].decode("ascii") if at else "" for at in places]
                return list(zip(texts[::2], texts[1::2], strict=True))
            self.wait(5)
        self.screenshot("no_credits")
        raise AssertionError("the credits never opened")

    def credits_too_long(self) -> list[int]:
        """The texts whose letters run out of their room. struct Text: byte 2 is where it ends, 4 its tiles"""
        texts = self.read(symbol("gPrepItemTexts") + 8, 2 * SHOWN * 8)
        return [i // 8 for i in range(0, len(texts), 8) if texts[i + 2] > texts[i + 4] * 8]

    def step(self) -> str:
        return STEPS[self.read(self.place("gRun") + 4, 1)[0]]

    def seed(self) -> int:
        return self.u32(self.place("gRun"))

    def wait_for_day(self) -> None:
        for _ in range(60):
            if self.day_is_on() and (page(self) or self.step() == "ROAD"):  # the road is a map, not a page
                return
            self.wait(5)
        self.screenshot("no_day")
        raise AssertionError("no run began")


ROW = {
    "MENU_CONTINUE": "Continue",
    "MENU_NEW_RUN": "New run",
    "MENU_CHAMPIONS": "Champions",
    "MENU_UNLOCKS": "Unlocks",
    "MENU_OPTIONS": "Options",
    "MENU_CREDITS": "Credits",
    "MENU_BEGIN": "Begin",
    "MENU_RESET": "Reset tutorial",
    "MENU_BACK": "Go back",
    "MENU_YES": "Yes, end it",
    "MENU_NO": "No, wait",
}


def shown(game: Game, layer: int, bits: int) -> list[list[int]]:
    """One background as the screen has it: the color of each dot, or -1 where it is see-through"""
    places = game.read(0x06006000 + 0x800 * layer, 0x800)
    colors = [int.from_bytes(raw, "little") for raw in zip(*[iter(game.read(0x05000000, 0x200))] * 2, strict=True)]
    size = bits * 8
    tiles = game.read(0x06008000 if layer == 3 else 0x06000000, 0x8000)
    rows = [[-1] * 240 for _ in range(160)]
    for y in range(160):
        for x in range(240):
            place = int.from_bytes(places[(y // 8 * 32 + x // 8) * 2 :][:2], "little")
            row = tiles[(place & 0x3FF) * size + y % 8 * bits :][:bits]
            dot = row[x % 8] if bits == 8 else row[x % 8 // 2] >> 4 * (x % 2) & 15
            if dot:
                rows[y][x] = colors[dot if bits == 8 else (place >> 12) * 16 + dot]
    return rows


class NewSave(Opening):
    record = None


class TitleTest(unittest.TestCase):
    def on(self, kind: type[Opening] = Opening) -> Opening:
        game = kind()
        self.addCleanup(game.close)
        return game

    def begin(self) -> Opening:
        game = self.on()
        game.wait(TITLE)
        return game

    def with_a_run(self, step: str = "SHOP", won: int = 1) -> Opening:
        """At the title, with a run that was switched off between two bouts"""
        game = self.begin()
        game.start_run(77, step, won)
        game.wait_for_day()
        game.power_cycle()
        return game

    # ---------------------------------------------------------------- the title

    def past_the_warning(self) -> Opening:
        """The first screen waits for a button. What follows comes by itself."""
        game = self.on(NewSave)
        game.wait(300)
        game.press("A")
        return game

    def test_b135_ours_comes_first_and_stays(self) -> None:
        game = self.past_the_warning()
        seen = 0
        for _ in range(160):  # half a minute on the title. The original shows its classes after 14 seconds
            game.wait(20)
            self.assertFalse(game.find_proc("gProcScr_TitleScreen"), "the original's title")
            seen += game.title_is_up()
            self.assertFalse(seen and not game.title_is_up(), "it went away by itself")
        self.assertGreater(seen, 90)

    def test_b135_the_film_never_plays(self) -> None:
        game = self.past_the_warning()
        last = 0
        for _ in range(400):
            game.wait(5)
            last = last + 1 if game.find_proc("ProcScr_OpAnim") else 0
            self.assertLess(last, 3, "the opening film goes on")
            if game.title_is_up():
                return
        self.fail("the title never came")

    def test_b135_it_shows_the_name_the_arena_and_what_to_press(self) -> None:
        """Every dot of the name and of what is behind it, as the screen has them, against the drawings"""
        game = self.past_the_warning()
        for _ in range(200):
            if game.title_is_up():
                break
            game.wait(10)
        game.wait(60)
        name = pictures.read(HERE / "pictures" / "name.txt")
        behind = pictures.read(HERE / "pictures" / "title.txt")
        rows = shown(game, 1, 4)
        for y, drawn in enumerate(name.pictures["NAME_OF_GAME"]):
            self.assertEqual(rows[y], [name.colors.get(n, -1) for n in drawn], f"row {y} of the name")
        rows = shown(game, 3, 8)
        frames = list(behind.pictures.values())
        for y in range(0, 160, 8):  # tile by tile, for a few may have moved on to the next frame already
            for x in range(0, 240, 8):
                tile = [rows[y + i][x : x + 8] for i in range(8)]
                looks = [[[behind.colors[n] for n in frame[y + i][x : x + 8]] for i in range(8)] for frame in frames]
                self.assertIn(tile, looks, f"behind it, at {x}, {y}")
        press = [
            any(dot >= 0 for row in shown(game, 0, 4)[144:160] for dot in row[x : x + 8]) for x in range(0, 240, 8)
        ]
        self.assertTrue(all(press[12:18]), "Press Start is written")
        self.assertFalse(any(press[:10] + press[20:]), "in the middle")

    # ---------------------------------------------------------------- the menu

    def test_b136_a_new_save_has_nothing_to_go_on_with(self) -> None:
        for key in "SA":
            with self.subTest(key):
                game = self.on(NewSave)
                game.wait(TITLE)
                menu = game.open_menu(key)
                self.assertEqual((menu.rows, menu.at, menu.asks), (ALL[1:], 0, False))

    def test_b136_a_run_brings_continue(self) -> None:
        menu = self.with_a_run().open_menu()
        self.assertEqual((menu.rows, menu.at), (ALL, 0))

    def test_b136_the_coin_goes_round(self) -> None:
        game = self.begin()
        game.open_menu()
        for key, row in (("D", "Champions"), ("D", "Unlocks"), ("U", "Champions"), ("U", "New run"), ("U", "Credits")):
            game.press(key, 6)
            self.assertEqual(game.wait_menu().row, row)
        game.press("D", 6)
        self.assertEqual(game.wait_menu().row, "New run")

    # ---------------------------------------------------------------- runs

    def test_b137_continue_between_two_bouts(self) -> None:
        for step in ("SHOP", "ROAD"):
            with self.subTest(step):
                game = self.with_a_run(step)
                game.open_menu()
                game.pick_row("Continue")
                game.wait_for_day()
                self.assertEqual((game.step(), game.seed()), (step, 77))
                self.assertEqual(game.read(game.place("gRun") + 5, 1)[0], 1, "bouts won")

    def test_b137_continue_in_a_fight(self) -> None:
        game = self.begin()
        game.new_run("first")
        before = [(u.person, u.at, u.health) for u in game.units()]
        game.point(*game._empty_spot())
        game.press("A", 40)
        game.choose("Suspend")
        for _ in range(60):
            if game.title_is_up():
                break
            game.press("A", 20)
        game.power_cycle()
        game.open_menu()
        game.pick_row("Continue")
        game.wait_for_turn()
        self.assertEqual([(u.person, u.at, u.health) for u in game.units()], before)

    def test_b137_a_new_run(self) -> None:
        game = self.begin()
        game.open_menu()
        game.pick_row("New run")
        game.wait_for_day()
        self.assertEqual((game.step(), game.known().runs), ("HOUSE", 1))

    def test_b137_it_asks_before_a_run_ends(self) -> None:
        game = self.with_a_run()
        game.open_menu()
        game.pick_row("New run")
        menu = game.wait_menu()
        self.assertEqual((menu.rows, menu.row, menu.asks), (["Yes, end it", "No, wait"], "No, wait", True))
        game.press("A", 10)
        menu = game.wait_menu()
        self.assertEqual((menu.rows, menu.row, menu.asks), (ALL, "New run", False))
        game.pick_row("Continue")
        game.wait_for_day()
        self.assertEqual((game.step(), game.seed()), ("SHOP", 77), "the run is still there")

    def test_b137_yes_ends_it(self) -> None:
        game = self.with_a_run()
        game.open_menu()
        game.pick_row("New run")
        game.wait_menu()
        game.press("U", 6)
        game.press("A", 8)
        game.wait_for_day()
        self.assertEqual(game.step(), "HOUSE")
        self.assertNotEqual(game.seed(), 77)
        self.assertEqual(game.known().runs, 2)

    # ---------------------------------------------------------------- what else is there

    def test_b138_pages_come_back_to_their_row(self) -> None:
        game = self.with_a_run()
        game.open_menu()
        for row, title in (("Champions", "hall"), ("Unlocks", "unlocks")):
            game.pick_row(row)
            seen = wait_page(game)
            self.assertIn(title, seen.title.lower())
            hand = game.read(HAND, 128)
            game.press("S", 10)  # between bouts it looks ahead, but here there is no run to look at
            self.assertEqual(wait_page(game).title, seen.title)
            game.press("B", 20)
            self.assertEqual(game.wait_menu().row, row)
        game.pick_row("Options")
        game.wait(60)
        self.assertTrue(game.find_proc("sProc_MenuOptions"))
        self.assertIsNone(game.menu_now())
        self.assertEqual(game.read(HAND, 128), hand, "its hand is still a hand")
        game.press("B", 60)
        self.assertEqual(game.wait_menu().row, "Options")
        game.pick_row("Continue")
        game.wait_for_day()
        self.assertEqual((game.step(), game.seed()), ("SHOP", 77), "looking around changed nothing")

    def test_b138_b_goes_back(self) -> None:
        game = self.with_a_run()
        game.open_menu()
        game.pick_row("New run")
        game.wait_menu()
        game.press("B", 10)
        menu = game.wait_menu()
        self.assertEqual((menu.row, menu.asks), ("New run", False))
        game.press("B", 60)
        self.assertTrue(game.title_is_up())
        self.assertEqual(game.open_menu().rows, ALL)

    # ---------------------------------------------------------------- the tutorial

    def test_b147_reset_tutorial(self) -> None:
        """He has given some of them, and may have been turned off since"""
        for mode, taught in ((TEACHES, (5, 0)), (TEACHES, (0, 1)), (QUIET, (5, 6))):
            with self.subTest(mode=mode, taught=taught):
                game = self.begin()
                game.record = replace(EVERYTHING, gambler=mode, taught=taught)
                game.open_menu()
                game.pick_row("New run")
                menu = game.wait_menu()
                self.assertEqual((menu.rows, menu.row), (["Begin", "Reset tutorial", "Go back"], "Begin"))
                game.press("D", 6)
                self.assertEqual(game.message, "MENU_RESET_HELP")
                self.assertEqual((game.known().gambler, game.known().taught), (mode, taught), "not before A")
                game.press("A", 8)
                self.assertEqual(game.message, "MENU_RESET_DONE")
                self.assertEqual((game.known().gambler, game.known().taught), (STARTS_OVER, (0, 0)))
                self.assertEqual(game.wait_menu().row, "Reset tutorial")
                game.pick_row("Go back")
                self.assertEqual(game.wait_menu().row, "New run")
                game.pick_row("New run")  # nothing is left to reset
                game.wait_for_day()
                self.assertEqual((game.step(), game.known().gambler), ("HOUSE", STARTS_OVER))

    def test_b147_begin_resets_nothing(self) -> None:
        game = self.begin()
        game.record = replace(EVERYTHING, gambler=TEACHES, taught=(5, 6))
        game.open_menu()
        game.pick_row("New run")
        game.pick_row("Begin")
        game.wait_for_day()
        self.assertEqual((game.step(), game.known().taught), ("HOUSE", (5, 6)))

    def test_b147_beside_the_question(self) -> None:
        """The run that waits is still there after a reset"""
        game = self.with_a_run()
        game.open_menu()
        game.write(game.place("gRecord") + len(EVERYTHING.pack()) - 12, struct.pack("<3I", 5, 6, TEACHES))
        game.pick_row("New run")
        menu = game.wait_menu()
        self.assertEqual((menu.rows, menu.row), (["Yes, end it", "Reset tutorial", "No, wait"], "No, wait"))
        self.assertEqual(game.message, "MENU_ENDS_RUN")
        game.pick_row("Reset tutorial")
        self.assertEqual(game.known().taught, (0, 0))
        game.press("U", 6)
        self.assertEqual(game.message, "MENU_ENDS_RUN")
        game.pick_row("No, wait")
        game.pick_row("Continue")
        hear(game, "SHOP")  # he is at it again
        self.assertEqual((game.step(), game.seed()), ("SHOP", 77))

    # ---------------------------------------------------------------- credits

    def test_b141_everyone_is_on_it_and_fits(self) -> None:
        game = self.begin()
        game.open_menu()
        game.pick_row("Credits")
        first = game.wait_credits()
        lines = [(line.what, line.who) for line in credits.read(HERE / "credits.txt")]
        self.assertGreater(len(lines), len(first), "it has to move for the rest")
        self.assertEqual(first, lines[: len(first)])
        game.press("U", 6)
        self.assertEqual(game.wait_credits(), first, "nothing is above the first line")

        seen = list(first)
        for _ in lines[len(first) :]:
            game.press("D", 6)
            now = game.wait_credits()
            self.assertEqual(now[:-1], seen[-len(first) + 1 :], "it moves by one line")
            seen.append(now[-1])
            self.assertEqual(game.credits_too_long(), [])
        self.assertEqual(seen, lines)
        game.press("D", 6)
        self.assertEqual(game.wait_credits(), lines[-len(first) :], "nothing is below the last line")
        game.press("U", 6)
        self.assertEqual(game.wait_credits(), lines[-len(first) - 1 : -1], "and back up")

        game.press("B", 60)
        self.assertEqual(game.wait_menu().row, "Credits")

    def test_b139_options_hold(self) -> None:
        """The first one, battle animations, and the last, the old gambler"""
        game = self.begin()
        game.record = Record(gambler=TEACHES)
        game.open_menu()
        game.pick_row("Options")
        game.wait(60)
        config = symbol("gPlaySt") + OPTIONS
        before = game.read(config, 8)
        game.press("R", 10)
        changed = game.read(config, 8)
        self.assertNotEqual(changed, before)
        for _ in range(16):
            game.press("D", 10)
        game.press("R", 10)
        game.press("B", 60)
        quiet = game.known().gambler
        self.assertNotEqual(quiet, TEACHES)
        game.wait_menu()
        game.pick_row("New run")
        game.wait_for_day()
        self.assertEqual(game.read(config, 8), changed)
        game.power_cycle()
        game.open_menu()
        self.assertEqual((game.read(config, 8), game.known().gambler), (changed, quiet))


if __name__ == "__main__":
    unittest.main()


class FirstMinutes(unittest.TestCase):
    def test_the_guide_and_the_options_are_where_it_says(self) -> None:
        with Fight.start("first") as game:
            game.point(*game._empty_spot())
            game.press("A", 40)
            shown = [row.strip() for row in game.menu()]
        self.assertIn("Guide", shown)
        self.assertIn("Options", shown)
