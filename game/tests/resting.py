"""Reading and using the full-screen lists of src/page.h, where everything between two bouts happens."""

from dataclasses import dataclass
from functools import cache
from typing import Self

from game import STEPS, TITLE, Game, constant, names

LETTERS, ROWS, LINES = 48, 5, 14
TEXT = 8  # struct Text: where its next letter goes is byte 2, how many tiles it has byte 4


@dataclass
class Page:
    at: int  # the row the hand is on
    count: int
    title: str
    rows: list[str]  # those on the screen
    about: list[str]
    beside: list[str]
    top: int

    @property
    def row(self) -> str:
        """The one the hand is on"""
        return self.rows[self.at - self.top]


def page(game: Game) -> Page | None:
    """The page that waits for a button, if there is one."""
    if "gPageSeen" not in names()["places"] or not game.find_proc("sProc_Page"):
        return None
    data = game.read(game.place("gPageSeen"), 4 + LINES * LETTERS)
    at, top, count, ready = data[:4]
    if not ready:
        return None
    lines = [data[4 + i * LETTERS :][:LETTERS].split(b"\0")[0].decode("ascii") for i in range(LINES)]
    about = lines[6:8] + ([lines[13]] if lines[13] else [])  # some pages have a third line there
    return Page(at, count, lines[0], lines[1 : 1 + min(ROWS, count)], about, lines[8:13], top)


def too_long(game: Game) -> list[str]:
    """The lines whose words run out of their room. The rest of such a line is drawn over the letters of other lines."""
    seen = page(game)
    texts = game.read(game.place("sTexts"), LINES * TEXT)
    over = [i for i in range(LINES) if texts[i * TEXT + 2] > texts[i * TEXT + 4] * 8]
    lines = (
        [seen.title, *(seen.rows + [""] * ROWS)[:ROWS], *seen.about[:2], *seen.beside, *seen.about[2:]] if seen else []
    )
    return [lines[i] for i in over]


def wait_page(game: Game, title: str = "") -> Page:
    """Waits until a page is up and takes buttons. title: until it is this one."""
    seen = None
    for _ in range(60):
        seen = page(game)
        if seen and title in seen.title:
            return seen
        game.wait(5)
    game.screenshot("no_page")
    raise AssertionError(f"no page {title!r} came up, but {seen}")


def go_to(game: Game, text: str) -> Page:
    """Moves the hand to the first row with this in it."""
    seen = wait_page(game)
    for _ in range(seen.count):
        if text in seen.row:
            return seen
        game.press("D", 4)
        seen = wait_page(game)
    raise AssertionError(f"no row has {text!r}: {all_rows(game)}")


def pick(game: Game, text: str) -> None:
    go_to(game, text)
    game.press("A", 6)


def go_past(game: Game, title: str) -> None:
    """Whichever row the hand is on"""
    wait_page(game, title)
    game.press("A", 6)


def all_rows(game: Game) -> list[str]:
    """Every row of the page, by moving the hand through all of them once around."""
    seen = wait_page(game)
    rows = {}
    for _ in range(seen.count):
        rows[seen.at] = seen.row
        before = seen.at
        for _ in range(10):  # a page that takes long to draw misses a short press
            game.press("D", 4)
            seen = wait_page(game)
            if seen.at != before:
                break
    return [rows[i] for i in sorted(rows)]


def say_yes(game: Game) -> None:
    """To the question whether they are sure, which follows on a choice for the whole run"""
    wait_page(game, "Sure?")
    game.press("A", 10)


def wait_past(game: Game, step: str) -> None:
    """Waits until the day has gone on from this step to a later one."""
    for _ in range(80):
        if game.read(game.place("gRun") + 4, 1)[0] > STEPS.index(step):
            return
        game.wait(5)
    raise AssertionError(f"the day never went on from {step}")


def coins(game: Game) -> int:
    return int.from_bytes(game.read(game.place("gRun") + 12, 2), "little")


def set_coins(game: Game, number: int) -> None:
    game.write(game.place("gRun") + 12, number.to_bytes(2, "little"))


def rack(game: Game) -> list[int]:
    """What the spares are, without their uses"""
    data = game.read(game.place("gRun") + 14, 8)
    return [data[i] for i in range(0, 8, 2) if data[i]]


def hold(game: Game, who: str, *items: tuple[int, int]) -> None:
    """Gives someone these things and uses, and nothing else"""
    data = b"".join(bytes(item) for item in items)
    game.write(game.unit_address(who) + 30, data.ljust(10, b"\0"))


def item(name: str) -> int:
    """One from tables/, by its name there"""
    return constant(f"ITEM_{name}")


class Rest(Game):
    """A run that begins at one of the screens after a bout"""

    @classmethod
    def at(cls, step: str, won: int = 1, seed: int = 1, prize: str = "", past: int = 0) -> Self:
        """prize: at a bout that pays this, by its name in src/run.h. past: who the noble was, from src/pasts.h"""
        stop = find_stop(won, seed, prize) if prize else 0
        game = cls()
        game.wait(TITLE)
        game.start_run(seed, step, won, stop, past)
        return game


@cache
def find_stop(won: int, seed: int, prize: str) -> int:
    """The first stop of that round which pays this, by looking at what each opens."""
    for stop in range(7):
        with Rest() as game:
            game.wait(TITLE)
            game.start_run(seed, "REWARD", won, stop)
            seen = wait_page(game)
            kind = (
                "RECRUIT"
                if "joins" in seen.title
                else "TRAINING"
                if "lesson" in seen.rows[0]
                else "CONSUMABLES"
                if all("Vulnerary, " in row for row in seen.rows)
                else "PACK"
            )
        if kind == prize:
            return stop
    raise AssertionError(f"nothing pays {prize} in this circuit")
