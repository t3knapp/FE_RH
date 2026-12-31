"""How a battle animation of the community becomes one of the game's, without the game: B130, B133 and B134."""

import random
import struct
import sys
import tempfile
import unittest
import zipfile
import zlib
from pathlib import Path

from game import HERE

sys.path.insert(0, str(HERE / "tools"))
import animations  # noqa: E402

WIDE, HIGH, BOTH = 248, 160, 488  # one picture, and one with a second behind it
MIDDLE, GROUND = 148, 88  # where the game puts a fighter on the right
SHAPES = {
    **{(0, 0): (8, 8), (0, 1): (16, 16), (0, 2): (32, 32), (0, 3): (64, 64)},
    **{(1, 0): (16, 8), (1, 1): (32, 8), (1, 2): (32, 16), (1, 3): (64, 32)},
    **{(2, 0): (8, 16), (2, 1): (8, 32), (2, 2): (16, 32), (2, 3): (32, 64)},
}
Dots = list[bytes]


def paint(rows: Dots, colors: list[tuple[int, int, int]]) -> bytes:
    """A PNG with a list of colors, as the community shares them. The list is in a corner of the picture as well"""

    def part(name: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + name + data + struct.pack(">I", zlib.crc32(name + data))

    head = struct.pack(">IIBBBBB", len(rows[0]), len(rows), 8, 3, 0, 0, 0)
    lines = zlib.compress(b"".join(b"\0" + row for row in rows))
    listed = b"".join(bytes(color) for color in colors)
    return (
        b"\x89PNG\r\n\x1a\n" + part(b"IHDR", head) + part(b"PLTE", listed) + part(b"IDAT", lines) + part(b"IEND", b"")
    )


def with_list(rows: Dots) -> Dots:
    corner = bytes(range(7, -1, -1)), bytes(range(15, 7, -1))
    return [row[:240] + corner[y] + row[248:] if y < 2 else row for y, row in enumerate(rows)]


def shown(pieces: bytes, at: int, sheet: bytes, mirrored: bool = False) -> Dots:
    """What the game would draw from there"""
    rows = [bytearray(WIDE) for _ in range(HIGH)]
    while struct.unpack_from("<I", pieces, at)[0] != 1:
        look, tile, x, y = struct.unpack_from("<IHhh", pieces, at)
        wide, high = SHAPES[look >> 14 & 3, look >> 30]
        for down in range(high):
            for along in range(wide):
                byte = sheet[(tile + down // 8 * 32 + along // 8) * 32 + down % 8 * 4 + along % 8 // 2]
                dot = byte >> 4 * (along & 1) & 15
                if dot:
                    there = x + (wide - 1 - along if look >> 28 & 1 else along)
                    rows[y + GROUND + down][MIDDLE - 1 - there if mirrored else MIDDLE + there] = dot
        at += 12
    return [bytes(row) for row in rows]


class Animations(unittest.TestCase):
    COLORS = [(168, 208, 160), *((i * 16, 248 - i * 16, i * 8) for i in range(1, 14)), (56, 56, 208), (40, 40, 40)]
    TABLES = {"look": {"Trapper": {"always": True, "cloth": {"3838d0": "800008"}}}}
    TEXT = """/// - Mode 1
C03
C07
2 p- One.png   # comes closer
C04
S02EA
3 p- Two.png
C06
C0D
~~~
""" + "".join(f"/// - Mode {mode}\n1 p- One.png\nC01\n~~~\n" for mode in (3, 5, 6, 7, 8, 9, 10, 11, 12))

    def blot(self, wide: int = WIDE, seed: int = 1, size: int = 50) -> Dots:
        """Someone with a jagged edge, and with a second picture behind them if there is room for it"""
        dice = random.Random(seed)
        rows = [bytearray(wide) for _ in range(HIGH)]
        for left in range(100, wide, 260):
            for y in range(50, 50 + size):
                for x in range(left + dice.randrange(9), left + size + dice.randrange(9)):
                    rows[y][x] = dice.randrange(1, 16)
        return with_list([bytes(row) for row in rows])

    def folder(self, text: str = TEXT, **pictures: Dots) -> Path:
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (folder / "battle").mkdir()
        with zipfile.ZipFile(folder / "battle/trapper_man.zip", "w") as art:
            art.writestr("1. Sword/Sword.txt", text)
            art.writestr("1. Sword/Sword_without_comment.txt", "nothing that anyone reads")
            for name, rows in pictures.items():
                art.writestr(f"1. Sword/{name}.png", paint(rows, self.COLORS))
        return folder

    def made(self, text: str = TEXT, **pictures: Dots) -> animations.Made:
        pictures = pictures or {"One": self.blot(), "Two": self.blot(seed=2)}
        (pose,) = animations.read(self.TABLES, self.folder(text, **pictures))
        return animations.make(pose)

    def steps(self, made: animations.Made, mode: int) -> list[tuple[int, ...]]:
        """(command,) or (how long, sheet, where its pieces begin)"""
        at = made.modes[mode]
        found: list[tuple[int, ...]] = []
        while (word := made.script[at]) != 0x80000000:
            if word >> 24 == 0x86:
                found.append((word & 0xFFFF, made.script[at + 1], made.script[at + 2]))
                at += 3
            else:
                found.append((word,))
                at += 1
        return found

    def test_b130_the_steps_are_the_artists(self) -> None:
        made = self.made()
        self.assertEqual(len(made.modes), 12, "two of the ten are drawn in two layers")
        for layer in (0, 1):
            steps = self.steps(made, layer)
            wanted = [0x85000003, 0x85000007, 2, 0x85000004, 0x8502EA48, 3, 0x85000006, 0x8500000D]
            self.assertEqual([step[0] for step in steps], wanted)
        for mode in range(2, 12):
            self.assertEqual([step[0] for step in self.steps(made, mode)], [1, 0x85000001])

    def test_b133_nothing_comes_after_the_stop(self) -> None:
        """An artist wrote "stop" before "their turn now", and the fight waited for that for ever"""
        self.assertIn("C06\nC0D", self.TEXT)
        for layer in (0, 1):
            made = self.made(self.TEXT.replace("C06\nC0D", "C0D\nC06"))
            self.assertEqual([step[0] for step in self.steps(made, layer)][-2:], [0x85000006, 0x8500000D])

    def test_b130_every_picture_comes_back_whole_on_both_sides(self) -> None:
        pictures = {"One": self.blot(), "Two": self.blot(seed=2)}
        made = self.made(self.TEXT, **pictures)
        seen = [step for step in self.steps(made, 0) if len(step) == 3]
        for (_, sheet, at), rows in zip(seen, pictures.values(), strict=True):
            wanted = [row[:240] + bytes(8) if y > 1 else bytes(WIDE) for y, row in enumerate(rows)]
            self.assertEqual(shown(made.right, at, made.sheets[sheet]), wanted)
            self.assertEqual(shown(made.left, at, made.sheets[sheet], mirrored=True), wanted)

    def test_b130_a_second_picture_goes_behind_the_other_fighter(self) -> None:
        wide = self.blot(BOTH, size=40)
        made = self.made(One=wide, Two=self.blot(size=40))
        front, behind = (next(s for s in self.steps(made, layer) if len(s) == 3) for layer in (0, 1))
        self.assertEqual(front[1], behind[1], "the game has one sheet at hand for both")
        self.assertEqual(shown(made.right, behind[2], made.sheets[behind[1]])[60][:240], wide[60][248:])
        nothing = [step for step in self.steps(made, 1) if len(step) == 3][1]
        self.assertFalse(any(map(any, shown(made.right, nothing[2], made.sheets[nothing[1]]))), "Two has only one")

    def test_b130_blue_for_us_and_red_for_rivals(self) -> None:
        colors = struct.unpack("<64H", self.made().colors)
        blue, red = colors[:16], colors[16:32]
        self.assertEqual(blue[14], 56 >> 3 | 56 >> 3 << 5 | 208 >> 3 << 10, "ours are the artist's")
        self.assertEqual(red[14], 128 >> 3 | 8 >> 3 << 10, "cloth has the red of the table on a rival")
        self.assertEqual(blue[:14] + blue[15:], red[:14] + red[15:], "and the rest stays")

    def test_b130_an_artist_may_have_drawn_a_rival(self) -> None:
        folder = self.folder(One=self.blot(), Two=self.blot(seed=2))
        turned = {"look": {"Trapper": {"always": True, "cloth": {"0000f8": "3838d0"}}}}
        colors = struct.unpack("<64H", animations.make(animations.read(turned, folder)[0]).colors)
        self.assertEqual((colors[14], colors[30]), (248 >> 3 << 10, 56 >> 3 | 56 >> 3 << 5 | 208 >> 3 << 10))

    def test_b133_what_the_game_has_no_room_for_is_refused(self) -> None:
        with self.assertRaisesRegex(SystemExit, "One.*too large"):
            self.made(One=self.blot(BOTH, size=95), Two=self.blot())
        with self.assertRaisesRegex(SystemExit, "Three.png"):
            self.made(self.TEXT.replace("Two", "Three"))
        with self.assertRaisesRegex(SystemExit, "modes"):
            self.made(self.TEXT.split("/// - Mode 12")[0])
        with self.assertRaisesRegex(SystemExit, "no order"):
            self.made(self.TEXT.replace("C04", "Jump"))

    def test_b134_without_a_folder_there_are_none(self) -> None:
        self.assertEqual(animations.read(self.TABLES, None), [])


if __name__ == "__main__":
    unittest.main()
