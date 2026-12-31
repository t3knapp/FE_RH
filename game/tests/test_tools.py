"""The build tools, without the original game: hooking its functions, words, and mistakes in tables."""

import struct
import sys
import tempfile
import unittest
from pathlib import Path

from game import HERE

sys.path.insert(0, str(HERE / "tools"))
import hooks  # noqa: E402
import pictures  # noqa: E402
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

    def test_b127_the_name_is_a_drawing_of_its_own(self) -> None:
        found = pictures.read(HERE / "pictures" / "name.txt")
        self.assertEqual(list(found.pictures), ["NAME_OF_GAME"])
        rows = found.pictures["NAME_OF_GAME"]
        self.assertEqual((len(rows[0]), len(rows)), (240, 48))
        self.assertLess(max(found.colors), 16)


if __name__ == "__main__":
    unittest.main()
