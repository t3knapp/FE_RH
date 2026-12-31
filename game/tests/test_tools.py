"""The build tools, without the original game: hooking its functions, words, and mistakes in tables."""

import random
import re
import struct
import sys
import tempfile
import unittest
import zipfile
import zlib
from itertools import product
from pathlib import Path

from game import HERE

sys.path.insert(0, str(HERE / "tools"))
import credits  # noqa: E402
import faces  # noqa: E402
import figures  # noqa: E402
import hooks  # noqa: E402
import pictures  # noqa: E402
import portraits  # noqa: E402
import tables  # noqa: E402
import words  # noqa: E402
from rom import apply_ups, make_ups  # noqa: E402

GAME, OURS = 0x08001000, 0x09000100


def code(*halves: int) -> bytes:
    return struct.pack(f"<{len(halves)}H", *halves)


def written(text: str) -> Path:
    folder = Path(tempfile.mkdtemp())
    path = folder / "piece.txt"
    path.write_text(text)
    return path


class WayBack(unittest.TestCase):
    PLAIN = (0xB510, 0x1C04, 0x3001, 0x3002, 0x3003, 0x3004)

    def test_plain_steps_are_copied_and_the_rest_follows(self) -> None:
        made = hooks.way_back(code(*self.PLAIN, 0xBD10, 0), GAME, OURS)
        self.assertEqual(made[:12], code(*self.PLAIN))
        self.assertIn(struct.pack("<I", GAME + 12 | 1), made)

    def test_a_number_read_from_the_code_comes_along(self) -> None:
        start = code(0xB510, 0x4803, *self.PLAIN[2:], 0xBD10, 0)  # ldr r0 from 16 bytes in
        made = hooks.way_back(start + struct.pack("<I", 0x12345678), GAME, OURS)
        (load,) = struct.unpack_from("<H", made, 2)
        place = (2 + 4 & ~3) + (load & 0xFF) * 4
        self.assertEqual(struct.unpack_from("<I", made, place)[0], 0x12345678)

    def test_a_number_that_looks_like_a_jump_back_is_still_a_number(self) -> None:
        """Whether an address of ours does depends on how much code we have, so any change could stop the build."""
        start = code(0xB510, 0x4803, *self.PLAIN[2:], 0xBD10, 0)
        made = hooks.way_back(start + struct.pack("<I", 0x0801E7F8), GAME, OURS)
        self.assertIn(struct.pack("<I", 0x0801E7F8), made)

    def test_a_call_still_finds_its_function(self) -> None:
        start = code(0xB510, 0x1C04, 0xF000, 0xF87E, 0x3003, 0x3004, 0xBD10, 0)  # calls 0x100 further on
        made = hooks.way_back(start, GAME, OURS)
        self.assertIn(struct.pack("<I", GAME + 4 + 4 + 0xFC | 1), made)

    def test_refuses_what_it_can_not_move(self) -> None:
        branch, back_to_start = (0xB510, 0xD002, 0, 0, 0, 0, 0, 0), (*self.PLAIN, 0xE7FA, 0)
        for halves in (branch, back_to_start, self.PLAIN[:4]):
            with self.assertRaises(SystemExit):
                hooks.way_back(code(*halves), GAME, OURS)


class Orders(unittest.TestCase):
    def test_listeners_go_by_place(self) -> None:
        plugs = hooks.read([written("listen dawn Late 90\nmoment dawn\nlisten dawn Usual\nlisten dawn Early 10")])
        self.assertEqual([name for _, name in plugs.moments["dawn"]], ["Early", "Usual", "Late"])

    def test_two_pieces_can_not_hook_one_function(self) -> None:
        with self.assertRaisesRegex(SystemExit, "already hooks"):
            hooks.read([written("replace Same A"), written("wrap Same B")])

    def test_a_moment_must_exist(self) -> None:
        with self.assertRaisesRegex(SystemExit, "no moment"):
            hooks.read([written("listen never A")])


class Words(unittest.TestCase):
    def test_encodes_lines_and_codes(self) -> None:
        self.assertEqual(words.encode("X", ["One", "two.[A]"]), b"One\x01two.\x03\0")

    def test_b28_a_line_of_one_space_stays(self) -> None:
        """Without it the page about hands wrote "andtheir"."""
        self.assertEqual(words.read([written("## AND\n \n\n# a note\n")]), {"AND": b" \0"})

    def test_refuses_long_lines_and_unknown_codes(self) -> None:
        for line in ("x" * 40, "[Blink]"):
            with self.assertRaises(SystemExit):
                words.encode("X", [line])


class Tables(unittest.TestCase):
    CLASSES = HERE.parent / "docs/arena/classes/data/classes.json"

    def test_ours_are_sound(self) -> None:
        found = tables.read(sorted((HERE / "tables").glob("*.toml")), self.CLASSES)
        self.assertEqual(len(found["class"]), 43, "28 classes, the noble's, and seven beasts in two sizes")

    def test_refuses_two_people_with_one_id(self) -> None:
        text = '[person.a]\nid = 9\nname = "A"\nclass = "Blade"\n[person.b]\nid = 9\nname = "B"\nclass = "Blade"'
        with self.assertRaisesRegex(SystemExit, "both have id 9"):
            tables.read([written(text)], self.CLASSES)


class Patches(unittest.TestCase):
    def test_b41_a_patch_gives_back_what_it_was_made_from(self) -> None:
        clean = bytes(range(256)) * 8
        target = clean[:5] + b"\0\xff\xff" + clean[8:-1] + b"\x01" + b"new\0\0end"
        self.assertEqual(apply_ups(clean, make_ups(clean, target)), target)


class Pictures(unittest.TestCase):
    ROW = "K......." + "\n" + "........\n" * 7

    def test_letters_become_tiles(self) -> None:
        found = pictures.read(written(f"K = 1 F80800  # a color\n\n## DOT  # a note\n{self.ROW}"))
        self.assertEqual(found.colors, {1: 0x1F | 1 << 5})
        self.assertEqual(pictures.tiles(found.pictures["DOT"]), [1, 0, 0, 0, 0, 0, 0, 0])

    def test_tiles_go_from_left_to_right_and_then_down(self) -> None:
        wide = [[1 + 2 * (y // 8)] * 8 + [2 + 2 * (y // 8)] * 8 for y in range(16)]
        self.assertEqual([n & 15 for n in pictures.tiles(wide)[::8]], [1, 2, 3, 4])

    def test_mistakes_stop_the_build(self) -> None:
        for name, text in (("no such color", f"## DOT\n{self.ROW}"), ("half a tile", "K = 1\n## DOT\nK.......\n")):
            with self.subTest(name), self.assertRaises(SystemExit):
                pictures.read(written(text))

    def test_more_colors_than_a_set_has_make_a_scene(self) -> None:
        """A whole screen: equal tiles are kept once, and those that move come first, for each frame"""
        letters = "abcdefghijklmnopqrst"
        colors = "\n".join(f"{letter} = {i + 1} 101010" for i, letter in enumerate(letters))
        first = ("a" * 8 + "b" * 8 + "a" * 8 + "\n") * 8
        second = "=\n" * 7 + "a" * 8 + "t" + "b" * 7 + "a" * 8 + "\n"
        found = pictures.read(written(f"{colors}\n## ONE\n{first}## TWO\n{second}"))
        scene = pictures.scene(found)
        base = pictures.SCENE_COLORS
        self.assertEqual(scene.places, [1, 0, 1])
        self.assertEqual(scene.moving, 1)
        self.assertEqual(scene.frames[0], [(base + 1) * 0x01010101] * 16)
        self.assertEqual(scene.frames[1][:14], scene.frames[0][:14])
        self.assertEqual(scene.frames[1][14], (base + 1) * 0x01010100 + base + 19)
        self.assertEqual(scene.still, [base * 0x01010101] * 16)

    def test_b140_the_name_is_a_drawing_of_its_own(self) -> None:
        found = pictures.read(HERE / "pictures" / "name.txt")
        self.assertEqual(list(found.pictures), ["NAME_OF_GAME"])
        rows = found.pictures["NAME_OF_GAME"]
        self.assertEqual((len(rows[0]), len(rows)), (240, 48))
        self.assertLess(max(found.colors), 16)


class Credits(unittest.TestCase):
    def lines(self, text: str) -> list[tuple[str, str]]:
        return [(line.what, line.who) for line in credits.read(written(text))]

    def test_b141_a_line_for_each_thing(self) -> None:
        text = "# a note\n## Faces\nThe gambler: Eden\n\n## Code\nCompiler: pret\n"
        ours = [("Faces", ""), ("The gambler", "Eden"), ("", ""), ("Code", ""), ("Compiler", "pret")]
        self.assertEqual(self.lines(text), ours)

    def test_b141_many_makers_take_more_lines(self) -> None:
        """A name is never cut in two"""
        found = self.lines("## Battle figures\nRogue, woman: Leo_Link, Epicer, Kanto Emblem, Seliost1\n")
        self.assertEqual(found[1:], [("Rogue, woman", "Leo_Link, Epicer,"), ("", "Kanto Emblem,"), ("", "Seliost1")])

    def test_b141_mistakes_stop_the_build(self) -> None:
        wrong = ("A: B", "## A\nNobody made this", "## A\nThing:", "## A\n" + "x" * 17 + ": B", "## A\nB: " + "x" * 21)
        for text in (*wrong, "## A\nB: Andr\u00e9", "## A\nB: C\nB: D", "## A\nB: C, , D"):
            with self.subTest(text), self.assertRaises(SystemExit):
                self.lines(text)

    def test_b142_the_readme_names_everyone(self) -> None:
        readme = (HERE.parent / "README.md").read_text().split("## Credits")[1]
        for name in credits.makers(HERE / "credits.txt"):
            self.assertIn(name, readme)


def png(rows: list[list[int]], colors: list[tuple[int, int, int]], kind: int = 0) -> bytes:
    """With four bits to a dot, and each line packed in this way"""

    def part(name: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + name + data + struct.pack(">I", zlib.crc32(name + data))

    lines, above = b"", bytes(len(rows[0]) // 2)
    for row in rows:
        line = bytes(a << 4 | b for a, b in zip(row[::2], row[1::2], strict=True))
        guess = (bytes(len(line)), b"\0" + line[:-1], above)[kind]
        lines += bytes([kind, *((a - b) & 0xFF for a, b in zip(line, guess, strict=True))])
        above = line
    head = struct.pack(">IIBBBBB", len(rows[0]), len(rows), 4, 3, 0, 0, 0)
    body = part(b"IHDR", head) + part(b"PLTE", bytes(sum(colors, ()))) + part(b"IDAT", zlib.compress(lines))
    return b"\x89PNG\r\n\x1a\n" + body + part(b"IEND", b"")


def full_png(rows: list[list[tuple[int, int, int]]], clear: bool = False) -> bytes:
    """With red, green and blue for each dot, and how solid it is if it is wanted"""

    def part(name: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + name + data + struct.pack(">I", zlib.crc32(name + data))

    lines = b"".join(b"\0" + b"".join(bytes(dot) + b"\xff" * clear for dot in row) for row in rows)
    head = struct.pack(">IIBBBBB", len(rows[0]), len(rows), 8, 6 if clear else 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + part(b"IHDR", head) + part(b"IDAT", zlib.compress(lines)) + part(b"IEND", b"")


class Portraits(unittest.TestCase):
    """Sheets as the community makes them: the face, and beside and below it eyes and mouths to lay over it"""

    COLORS = [(248, 0, 0), (0, 0, 0), (0, 248, 0), (248, 248, 248)]  # the second is behind him
    MOUTH, EYES = (40, 56), (32, 24)  # where they belong

    def sheet(self) -> list[list[int]]:
        rows = [[1] * 128 for _ in range(112)]
        dice = random.Random(1)  # nothing looks like anything else
        for y in range(16, 80):
            for x in range(8, 88):
                rows[y][x] = dice.choice((0, 0, 2))
        rows[79][87] = 0
        for (left, top), (x0, y0) in ((self.MOUTH, (0, 80)), (self.EYES, (96, 64))):
            for y in range(16):
                for x in range(32):
                    rows[y0 + y][x0 + x] = rows[top + y][left + x]
            rows[y0 + 8][x0 + 9] = 3  # what is different
            rows[y0][x0] = 1  # nothing to lay over
        return rows

    def test_each_part_goes_where_it_belongs(self) -> None:
        for kind in range(3):
            with self.subTest(kind):
                found = portraits.read(self.written(png(self.sheet(), self.COLORS, kind)))
                self.assertEqual((found.mouth.left, found.mouth.top), (5, 7))
                self.assertEqual((found.eyes.left, found.eyes.top), (4, 3))
                self.assertEqual(found.face[0][0], 0, "see-through")
                self.assertEqual((len(found.face), len(found.face[0])), (80, 96))
                for part, (left, top) in ((found.mouth, self.MOUTH), (found.eyes, self.EYES)):
                    changed = [
                        (x, y) for y in range(16) for x in range(32) if part.rows[y][x] != found.face[top + y][left + x]
                    ]
                    self.assertEqual(changed, [(9, 8)])
                self.assertEqual(found.colors[found.mouth.rows[8][9]], 0x7FFF)
                self.assertEqual(found.colors[found.face[79][87]], 0x1F, "the first color of the sheet, moved")

    def test_a_sheet_that_does_not_fit_stops_the_build(self) -> None:
        for name, data in (("size", png([[0] * 96] * 80, self.COLORS)), ("no picture", b"GIF89a")):
            with self.subTest(name), self.assertRaises(SystemExit):
                portraits.read(self.written(data))

    def test_the_code_has_the_same_names_with_and_without_a_sheet(self) -> None:
        ours = HERE / "pictures" / "gambler.txt"
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "portraits").mkdir()
            without = pictures.code([ours], Path(folder))[0]
            (Path(folder) / "portraits" / "gambler.png").write_bytes(png(self.sheet(), self.COLORS))
            header, lines = pictures.code([ours], Path(folder))
        names = [re.findall(r"(?:gPicture|gColors|GAMBLER)_\w+(?:\[\d+\])?", text) for text in (without, header)]
        self.assertEqual(*names)
        self.assertIn("#define GAMBLER_MOUTH_LEFT 5\n", header)
        self.assertIn("#define GAMBLER_MOUTH_LEFT 3\n", without)
        self.assertNotEqual(lines, pictures.code([ours], None)[1])

    def full(self) -> list[list[tuple[int, int, int]]]:
        return [[self.COLORS[dot] for dot in row] for row in self.sheet()]

    def test_b128_sheets_with_a_color_for_each_dot_are_read_too(self) -> None:
        for clear in (False, True):
            with self.subTest(clear=clear):
                found = portraits.read(self.written(full_png(self.full(), clear)))
                listed = portraits.read(self.written(png(self.sheet(), self.COLORS)))
                for ours, theirs in ((found.face, listed.face), (found.mouth.rows, listed.mouth.rows)):
                    self.assertEqual(
                        [[found.colors.get(dot) for dot in row] for row in ours],
                        [[listed.colors.get(dot) for dot in row] for row in theirs],
                    )
                self.assertEqual((found.mouth.left, found.mouth.top, found.eyes.left, found.eyes.top), (5, 7, 4, 3))

    def test_b128_too_many_colors_stop_the_build_unless_it_may_join_some(self) -> None:
        rows = self.full()
        for i in range(14):  # with the three that are there, two too many
            rows[70][20 + i] = (0, 248, 120 + i * 8) if i > 1 else (8, 240 - i * 240, 0)
        path = self.written(full_png(rows))
        with self.assertRaisesRegex(SystemExit, "17 colors"):
            portraits.read(path)
        found = portraits.read(path, trim=True)
        self.assertEqual(len(found.colors), 15)
        for kept in (0x1F, 0x1F << 5, 0x7FFF):
            self.assertIn(kept, found.colors.values(), "what is far from all others or used most stays")

    def test_b128_the_small_face_takes_the_nearest_colors_of_the_large_one(self) -> None:
        rows = self.full()
        for y in range(16, 48):
            for x in range(96, 128):
                rows[y][x] = (240, 8, 0)
        rows[16][96] = self.COLORS[1]
        for i in range(12):
            rows[70][20 + i] = (0, 128 + i * 8, 248)
        found = portraits.read(self.written(full_png(rows)))
        self.assertEqual((len(found.small), len(found.small[0]), found.small[0][0]), (32, 32, 0))
        self.assertEqual(found.colors[found.small[9][9]], 0x1F)

    def test_b155_a_close_up_has_the_dots_of_the_large_face(self) -> None:
        portrait = portraits.read(self.written(full_png(self.full())))
        found = faces.small(portrait, (40, 30))
        self.assertEqual(found, [row[40:72] for row in portrait.face[30:62]])
        self.assertEqual(faces.small(portrait, None), portrait.small, "or the artist's own")
        for outside in ((65, 0), (0, 49), (-1, 0)):
            with self.subTest(outside), self.assertRaises(SystemExit):
                faces.small(portrait, outside)

    def test_b128_the_mouth_at_rest_is_the_one_that_fits_the_face(self) -> None:
        for smiling, normal in ((0, 1), (1, 0)):
            with self.subTest(normal=normal):
                rows = self.full()
                for which in range(6):
                    for y in range(16):
                        for x in range(32):
                            rows[80 + which // 3 * 16 + y][which % 3 * 32 + x] = rows[56 + y][40 + x]
                    if which != normal * 3 + 2:
                        rows[80 + which // 3 * 16 + 4][which % 3 * 32 + 1 + which] = self.COLORS[3]
                found = portraits.read(self.written(full_png(rows)))
                white = next(i for i, color in found.colors.items() if color == 0x7FFF)
                places = [[row[x] for x in range(1, 7)].index(white) for row in (m[4] for m in found.mouths[:5])]
                order = [smiling * 3 + i for i in range(3)] + [normal * 3 + i for i in range(2)]
                self.assertEqual(places, order)
                self.assertNotIn(white, found.mouths[5][4], "the last is the face as it is")

    def test_b128_the_large_face_is_cut_the_way_the_game_puts_it_together(self) -> None:
        dice = random.Random(2)
        face = [[dice.randrange(16) for _ in range(96)] for _ in range(80)]
        nothing = portraits.Part(0, 0, [[0] * 32] * 16)
        sheet = faces.large(portraits.Portrait({}, face, nothing, nothing))
        self.assertEqual((sheet[:4], len(sheet)), (b"\0\x04\x10\0", 0x1004))
        # the game's list of sprites for a face: size in tiles, place on the screen, first tile
        for wide, high, left, top, first in (
            *((8, 4, 2, 0, 0x00), (8, 4, 2, 4, 0x08), (4, 2, 2, 8, 0x10), (4, 2, 6, 8, 0x50)),
            *((2, 4, 0, 6, 0x14), (2, 4, 10, 6, 0x16)),
        ):
            for x, y in product(range(wide), range(high)):
                tile = sheet[4 + (first + x + 32 * y) * 32 :][:32]
                dots = [dot for byte in tile for dot in (byte & 15, byte >> 4)]
                there = [face[(top + y) * 8 + i // 8][(left + x) * 8 + i % 8] for i in range(64)]
                self.assertEqual(dots, there, (left + x, top + y))

    def test_b128_the_status_screen_finds_the_mouth_where_it_looks(self) -> None:
        """It draws the face with these eight tiles in place of the ones at the mouth"""
        dice = random.Random(3)
        portrait = portraits.read(self.written(full_png(self.full())))
        face = [[dice.randrange(16) for _ in range(96)] for _ in range(80)]
        sheet = faces.large(portrait._replace(face=face))
        for x, y in product(range(4), range(2)):
            tile = sheet[4 + (0x1C + x + 32 * y) * 32 :][:32]
            dots = [dot for byte in tile for dot in (byte & 15, byte >> 4)]
            left, top = portrait.mouth.left + x, portrait.mouth.top + y
            self.assertEqual(dots, [face[top * 8 + i // 8][left * 8 + i % 8] for i in range(64)], (x, y))

    def test_b134_without_a_sheet_the_originals_face_is_used(self) -> None:
        text = """[person.someone]\nid = 9\nname = "A"\nclass = "Blade"\nface = 5
[face.someone]\n[face.a_lord]\nlike = 7\n[face.a_patron]"""
        table = tables.read([written(text)], Tables.CLASSES)
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "portraits").mkdir()
            for art in (None, Path(folder)):
                numbers = {name: face.number for name, face in faces.read(table, art).items()}
                self.assertEqual(numbers, {"someone": 5, "a_lord": 7, "a_patron": 0})
            (Path(folder) / "portraits" / "a_lord.png").write_bytes(full_png(self.full()))
            found = faces.read(table, Path(folder))
        self.assertEqual((found["someone"].number, found["a_patron"].number), (5, 0))
        self.assertGreater(found["a_lord"].number, 172, "behind the original's")

    def written(self, data: bytes) -> Path:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = Path(folder.name) / "someone.png"
        path.write_bytes(data)
        return path


class Figures(unittest.TestCase):
    COLORS = tuple((i * 16, 255 - i * 16, 128) for i in range(16))  # as the game has them for one side

    def art(self, wide: int, high: int, walk: int = 480, color: int = 5) -> tuple[Path, list[list[int]]]:
        """A folder with one figure, and which color each dot of it has"""
        dice = random.Random(wide * high)
        stand = [[dice.randrange(16) for _ in range(wide)] for _ in range(high)]
        stand[0][0] = 0
        steps = [[color] * 32 for _ in range(walk)]
        steps[0][0] = 0
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (folder / "map").mkdir()
        with zipfile.ZipFile(folder / "map/figures.zip", "w") as art:
            for kind, rows in (("stand", stand), ("walk", steps)):
                art.writestr(f"trapper_man_{kind}.png", full_png([[self.COLORS[dot] for dot in row] for row in rows]))
        return folder, stand

    def own(self) -> list[int]:
        return [portraits.screen_color(*color) for color in self.COLORS]

    TABLES = {"look": {"Trapper": {"always": True}}, "class": {"Trapper": {"slot": 13}, "Blade": {"slot": 19}}}

    def test_b130_a_figure_is_cut_into_the_games_tiles(self) -> None:
        for size, shape in (((16, 48), 0), ((16, 96), 1), ((32, 96), 2)):
            with self.subTest(size):
                folder, stand = self.art(*size)
                found = figures.read(self.TABLES, folder)
                self.assertEqual([figure.name for figure in found], ["trapper_man"], "a woman's is missing")
                made = figures.standing(found[0], self.own())
                self.assertEqual((made.shape, made.tiles), (shape, faces.tiles(stand)))

    def test_b130_someone_walking_has_room_for_every_step(self) -> None:
        for high in (480, 488):
            folder, _ = self.art(16, 48, walk=high)
            tiles = figures.walking(figures.read(self.TABLES, folder)[0], self.own())
            self.assertEqual(len(tiles), 32 * 256, "the original has 240 pieces of 32 bytes, and at most 5 more")
            self.assertEqual(tiles[32:64], bytes([0x55] * 32))

    def test_b131_a_picture_drawn_the_other_way_round_is_turned(self) -> None:
        """Three pictures of someone who was picked close the sheet. Some artists begin with the last of them"""
        folder, _ = self.art(16, 48)
        steps = [[1 + row // 32 % 15] * 32 for row in range(480)]
        with zipfile.ZipFile(folder / "map/figures.zip", "a") as art:
            for kind, rows in (("stand", steps[:48]), ("walk", steps)):
                art.writestr(f"trapper_woman_{kind}.png", full_png([[self.COLORS[dot] for dot in row] for row in rows]))
        turned = {**self.TABLES, "look": {"Trapper": {"always": True, "last_first": True}}}
        plain, other = (figures.walking(figures.read(t, folder)[1], self.own()) for t in (self.TABLES, turned))
        block = 16 * 32
        first = 12 * block
        self.assertEqual(plain[:first], other[:first], "walking stays as it is")
        picked = [plain[first + i * block : first + (i + 1) * block] for i in range(3)]
        self.assertEqual(len(set(picked)), 3)
        self.assertEqual(other[first : first + 3 * block], b"".join(reversed(picked)))
        self.assertEqual(plain[first + 3 * block :], other[first + 3 * block :])

    def test_b130_a_picture_that_does_not_fit_is_refused(self) -> None:
        folder, _ = self.art(24, 48)
        with self.assertRaisesRegex(SystemExit, "trapper_man_stand"):
            figures.standing(figures.read(self.TABLES, folder)[0], self.own())
        folder, _ = self.art(16, 48)
        with self.assertRaisesRegex(SystemExit, "color"):
            figures.standing(figures.read(self.TABLES, folder)[0], self.own()[:4] * 4)

    def test_b134_without_a_folder_there_are_none(self) -> None:
        self.assertEqual(figures.read(self.TABLES, None), [])


if __name__ == "__main__":
    unittest.main()
