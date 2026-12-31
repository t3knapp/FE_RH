"""The faces that were picked, in the real game: B128, B129, B134 and B155. With ROAR_ART set, the community's are in
the build. Without it, the original's. These tests hold for both."""

import os
import struct
import sys
import unittest
from pathlib import Path

from building import BuildFight, person_of
from resting import go_past, go_to, pick, too_long, wait_page, wait_past
from saving import Record
from seeing import sprites
from test_patrons import NAMES, PatronTest
from test_run import RunTest

from game import CHARACTER, HERE, TITLE, constant, names, symbol

sys.path.insert(0, str(HERE / "tools"))
import portraits  # noqa: E402
from rom import Rom, lz77_unpack  # noqa: E402

FACE_ENTRY = 28  # bytes in one entry of the game's table of portraits
OLD_FACES = 172
FOR_NOBODY = 0x7F00  # the original's small pictures for people without a face begin here
PEOPLE = (  # everyone with a face of their own, beside the noble
    *("orsa", "kesh", "wick", "teval", "ystra", "cael", "moth", "sen", "vey", "dunmar", "corin", "berrin", "idris"),
    *("tully", "vesper", "ash", "bram", "mirel", "nettle", "sabra", "rook", "quill", "marrek", "lark"),
)
CAPTAINS = (
    *("enzo", "hild", "bruna", "osric", "tamsin", "gorr", "ilse", "dace", "ruk", "selka", "harl", "nessa", "torv"),
    *("oda", "crane", "yorick", "petra", "vance", "sigrid", "kolt", "jarrah"),
)
BOSSES = {"collector": "collector", "castor": "twin_1", "pol": "twin_2", "favorite": "favorite"}
PATRONS = {
    **{"MERCHANT": "wine_merchant", "GENERAL": "old_general", "WIDOW": "widow", "PHYSICIAN": "physician"},
    **{"GAMBLER": "gambler", "TRADER": "animal_trader", "CENSOR": "censor"},
}
HAS_ART = "ROAR_ART" in os.environ
COLLECTED = Path(os.environ.get("ROAR_ART", HERE)) / "portraits"


def face(name: str) -> int:
    return constant(f"FACE_{name.upper()}")


class Picked(unittest.TestCase):
    def setUp(self) -> None:
        self.game = BuildFight()
        self.addCleanup(self.game.close)
        self.game.wait(TITLE)

    def of(self, who: str) -> tuple[int, int]:
        """The number of their face, and of the small one in its place"""
        data = self.game.read(symbol("gCharacterData") + (person_of(who) - 1) * CHARACTER, 9)
        return struct.unpack_from("<HB", data, 6)

    def test_b128_everyone_has_the_face_that_was_picked(self) -> None:
        for who in (*PEOPLE, *CAPTAINS):
            with self.subTest(who):
                self.assertEqual(self.of(who), (face(who), 0))
        numbers = [face(who) for who in (*PEOPLE, *CAPTAINS)]
        self.assertEqual(len(set(numbers)), len(numbers), "nobody shares one")
        self.assertNotIn(0, numbers)

    def test_b128_the_bosses_have_theirs(self) -> None:
        for who, name in BOSSES.items():
            with self.subTest(who):
                self.assertEqual(self.of(who)[0], face(name))

    @unittest.skipUnless(HAS_ART, "without the community's pictures there are no new ones")
    def test_b128_every_new_face_is_whole(self) -> None:
        found = [number for name, number in names()["constants"].items() if name.startswith("FACE_")]
        self.assertEqual(len([number for number in found if number > OLD_FACES]), len(list(COLLECTED.glob("*.png"))))
        for number in found:
            start = self.game.call("GetPortraitData", number)
            img, small, colors, mouth, card, x1, y1, x2, y2, blinks = struct.unpack(
                "<5I5B", self.game.read(start, FACE_ENTRY)[:25]
            )
            with self.subTest(number):
                self.assertEqual(self.game.read(img, 4), b"\0\x04\x10\0")
                self.assertEqual(self.game.read(small, 4), b"\x10\0\2\0")
                self.assertTrue(all(0x08000000 < at < 0x0A000000 for at in (colors, mouth)))
                self.assertEqual((card, blinks), (0, 1))
                for x, y in ((x1, y1), (x2, y2)):
                    self.assertTrue(x <= 8 and y <= 8, "on the face")

    @unittest.skipUnless(HAS_ART, "without the community's pictures there are no new ones")
    def test_b155_every_small_face_is_cut_from_the_large_one(self) -> None:
        rom = Rom((HERE / "build/the-roar.gba").read_bytes())
        for sheet in sorted(COLLECTED.glob("*.png")):
            with self.subTest(sheet.stem):
                entry = self.game.read(self.game.call("GetPortraitData", face(sheet.stem)), FACE_ENTRY)
                _, small, colors = struct.unpack_from("<3I", entry)
                tiles = lz77_unpack(rom, small)
                self.assertEqual(len(tiles), 16 * 32)
                dots = [dot for byte in tiles for dot in (byte & 15, byte >> 4)]  # eight by eight for each tile
                rows = [[dots[(y // 8 * 4 + x // 8) * 64 + y % 8 * 8 + x % 8] for x in range(32)] for y in range(32)]
                picked = portraits.read(sheet, trim=True)
                shades = struct.unpack("<16H", self.game.read(colors, 32))
                self.assertEqual({i: shades[i] for i in picked.colors}, picked.colors)
                places = [
                    (x, y) for y in range(49) for x in range(65) if portraits.cut(picked.face, (x, y), (32, 32)) == rows
                ]
                self.assertEqual(len(places), 1, "each dot is one of the large face, in its place")
                left, top = places[0]
                eyes = picked.eyes
                self.assertTrue(top < eyes.top * 8 + 8 < top + 28, "with the eyes")
                self.assertTrue(left < eyes.left * 8 + 16 < left + 32, "with the eyes")

    def test_b134_the_originals_faces_are_all_still_there(self) -> None:
        for number in (1, 2, 0x14, OLD_FACES):
            entry = self.game.read(self.game.call("GetPortraitData", number), FACE_ENTRY)
            self.assertEqual(entry, self.game.read(symbol("portrait_data") + (number - 1) * FACE_ENTRY, FACE_ENTRY))


class OnTheSand(RunTest):
    def test_b128_a_captain_has_their_own_face_and_the_rest_have_none(self) -> None:
        for won in (0, 1):
            with self.subTest(won=won):
                game = self.begin(seed=3, step="READY", won=won)
                self.to_fight()
                captain = game.unit("captain")
                who = game.call("Team_RealPerson", captain.person)
                name = next(name for name in CAPTAINS if person_of(name) == who)
                at = game.unit_address("captain")
                self.assertEqual(game.call("GetUnitPortraitId", at), face(name))
                self.assertEqual(game.call("GetUnitMiniPortraitId", at), face(name))
                self.assertFalse(game.call("Hall_Wears", at) & 0xFF, "nor a laurel")
                for other in game.units("red"):
                    if other.person != captain.person:
                        small = game.call("GetUnitMiniPortraitId", game.unit_address_of(other.slot))
                        self.assertGreater(small, FOR_NOBODY)
                game.point(*captain.at)
                game.wait(40)
                game.screenshot(f"faces_captain_{won}")
                game.close()

    def test_b128_and_keeps_it_on_your_team(self) -> None:
        game = self.begin(step="REST", won=1)
        wait_page(game, "one thing")
        for who in ("enzo", "jarrah"):
            unit = game.call("Team_Add", person_of(who), constant("JOB_HERO"))
            self.assertEqual(game.call("GetUnitPortraitId", unit), face(who))
            self.assertEqual(game.call("GetUnitMiniPortraitId", unit), face(who))


class Patrons(PatronTest):
    PLACE = (25, 3)  # where the face is on the page, in tiles
    FIRST_TILE = 0x270

    def shows_one(self, game: BuildFight) -> bool:
        """All of a small face, or nothing of one"""
        tiles = self.tiles(game)
        if tiles == [self.FIRST_TILE + i for i in range(16)]:
            return True
        self.assertFalse([tile for tile in tiles if self.FIRST_TILE <= tile < self.FIRST_TILE + 16])
        return False

    def tiles(self, game: BuildFight) -> list[int]:
        x, y = self.PLACE
        at = symbol("gBG0TilemapBuffer") + (y * 32 + x) * 2
        return [
            struct.unpack("<H", game.read(at + 64 * row + 2 * i, 2))[0] & 0x3FF for row in range(4) for i in range(4)
        ]

    def test_b128_each_shows_their_face_with_the_offer(self) -> None:
        for patron, name in PATRONS.items():
            with self.subTest(patron):
                game = self.offer(patron)
                seen = wait_page(game, NAMES[patron])
                self.assertEqual(self.shows_one(game), face(name) != 0)
                for _ in range(seen.count):
                    self.assertEqual(too_long(game), [])
                    game.press("D", 6)
                    wait_page(game)
                self.assertEqual(self.shows_one(game), face(name) != 0, "it stays while the hand moves")
                game.screenshot(f"faces_{name}")

    def test_b128_and_when_the_deal_is_over(self) -> None:
        game = self.take("WIDOW")
        self.win(game)
        self.outcome(game)
        self.assertEqual(self.shows_one(game), face("widow") != 0)
        game.screenshot("faces_widow_after")


class Noble(RunTest):
    WHO = ("man", "woman")

    def to_the_choice(self, house: str) -> None:
        self.game.wait(5)
        wait_page(self.game, "house")
        pick(self.game, house)
        wait_page(self.game, "Who are")

    def choose(self, who: str) -> None:
        go_to(self.game, f"A {who}")
        self.game.wait(10)
        self.game.press("A", 6)

    def shown(self) -> int:
        """Whose large face is on the screen, in front of everything"""
        if (0x300, 0) not in [one[2:4] for one in sprites(self.game) if one[1] < 160]:
            return 0
        proc = self.game.u32(symbol("gFaces"))
        return struct.unpack("<H", self.game.read(proc + 0x3E, 2))[0] if proc else 0

    def of_the_noble(self) -> int:
        return self.game.call("GetUnitPortraitId", self.game.unit_address("lord"))

    def test_b129_each_house_has_a_man_and_a_woman(self) -> None:
        rows = ("Warlord", "Beastmaster", "Bearer", "Crowdpleaser")
        for house, prefix in zip(rows, ("warlord", "beastmaster", "bearer", "crowdpleaser"), strict=True):
            for who in self.WHO:
                with self.subTest(house, who=who):
                    game = self.begin()
                    self.to_the_choice(house)
                    seen = wait_page(game)
                    self.assertEqual(sorted(seen.rows), ["A man", "A woman"])
                    go_to(game, f"A {who}")
                    game.wait(10)
                    self.assertEqual(too_long(game), [])
                    self.assertEqual(self.shown(), face(f"{prefix}_{who}"), "it is there before you pick")
                    game.screenshot(f"faces_{prefix}_{who}")
                    game.press("A", 6)
                    go_past(game, "weapon")
                    wait_past(game, "WEAPON")
                    self.assertEqual(self.of_the_noble(), face(f"{prefix}_{who}"))
                    self.assertEqual(game.call("GetUnitMiniPortraitId", game.unit_address("lord")), self.of_the_noble())
                    game.close()

    def test_b129_the_two_are_not_the_same(self) -> None:
        self.begin()
        for house in ("warlord", "beastmaster", "bearer", "crowdpleaser"):
            self.assertNotEqual(face(f"{house}_man"), face(f"{house}_woman"))

    def test_b129_the_choice_outlives_switching_off_and_the_whole_day(self) -> None:
        for who in self.WHO:
            with self.subTest(who):
                game = self.begin()
                self.to_the_choice("Warlord")
                self.choose(who)
                wait_page(game, "weapon")
                game.power_cycle()
                game.leave_title()
                go_past(game, "weapon")
                self.wait_for("PAST")
                self.assertEqual(self.of_the_noble(), face(f"warlord_{who}"))
                game.power_cycle()
                game.leave_title()
                self.wait_for("PAST")
                self.assertEqual(self.of_the_noble(), face(f"warlord_{who}"))
                game.close()

    def test_b129_back_to_it_and_to_the_house(self) -> None:
        game = self.begin()
        self.to_the_choice("Warlord")
        self.choose("man")
        wait_page(game, "weapon")
        game.press("B", 6)
        self.assertEqual(wait_page(game, "Who are").row, "A man", "the hand is where it was")
        self.choose("woman")
        wait_page(game, "weapon")
        game.press("B", 6)
        wait_page(game, "Who are")
        game.press("B", 6)
        wait_page(game, "house")
        self.assertEqual(self.shown(), 0, "no face stays behind")

    def test_b129_the_next_run_asks_again(self) -> None:
        game = self.begin()
        self.to_the_choice("Warlord")
        self.choose("man")
        wait_page(game, "weapon")
        game.power_cycle()
        game.start_run(2)
        self.to_the_choice("Warlord")
        first = wait_page(game).row
        game.close()
        self.begin()
        self.to_the_choice("Warlord")
        self.assertEqual(wait_page(self.game).row, first)

    def test_b129_a_record_from_version_1_loads(self) -> None:
        self.game = game = BuildFight()
        self.addCleanup(game.close)
        game.record = Record(runs=5, points=33)
        game.wait(TITLE)
        game.start_run(1)
        self.assertEqual((game.known().runs, game.known().points), (6, 33))
        self.wait_for("HOUSE")


if __name__ == "__main__":
    unittest.main()
