"""The figures on the map that were picked, in the real game: B130, B131, B132 and B134.

With ROAR_ART set, the community's are in the build. Without it, the original's. These tests hold for both."""

import os
import struct
import sys
import unittest
import zipfile

from building import person_of
from resting import go_to, pick, wait_page, wait_past
from test_classes import CLASSES, Powers, job
from test_run import BIG, RunTest
from test_teams import MUSTER, RIVALS, SAID, RoadTest

from game import CHARACTER, HERE, constant, names, symbol

sys.path.insert(0, str(HERE / "tools"))
import faces  # noqa: E402
import portraits  # noqa: E402
from rom import Rom, lz77_unpack  # noqa: E402

HAS_ART = "ROAR_ART" in os.environ
NEW = ("Trapper", "Surgeon", "Hexer", "Enchanter")  # starting classes that never look like the original's
FIRST = [name for name, made in CLASSES.items() if made["kind"] == "promoted"]
STARTERS = [name for name, made in CLASSES.items() if made["kind"] == "starter"]
START_OF = {to: start for start in STARTERS for to in CLASSES[start]["promotes_to"]}
DRAWN_TWICE = (  # the original has a woman's figure for these, in the class behind the man's
    *("Blade", "Archer", "Mage", "Swordmaster", "Assassin", "Hero", "Wyvern Lord", "Sniper", "Sage", "Mage Knight"),
    "Bishop",
)
FOR_ALL = ("general", "great_knight", "wyvern_lord")  # one figure for a man and a woman
STAYS = (("Warrior", "man"), ("Ranger", "man"))  # nothing better was found for the map
PICKED_FIRST = {  # the original draws only a man or only a woman, so someone was picked to be the other from the start
    ("Crusher", "woman"): "crusher_woman",
    ("Spear", "woman"): "spear_woman",
    ("Berserker", "woman"): "berserker_woman",
    ("Rogue", "woman"): "rogue_woman_first",
    ("Warrior", "woman"): "warrior_woman_first",
    ("Valkyrie", "man"): "valkyrie_man_first",
    ("Lord", "man"): "lord_man",
}
LAST_FIRST = (
    "crusher_woman",
    "hexer_man",
    "hexer_woman",
    "sniper_man",
    "sniper_woman",
    "valkyrie_man",
    "valkyrie_woman",
)
SHAPES = {(16, 48): (2, 2), (16, 96): (2, 4), (32, 96): (4, 4)}  # a picture's size, and that of a figure in tiles
FIGURES = 0x02034010  # where the game keeps every standing figure: three pictures of 32 by 32 tiles
ROW = 32 * 32
OUR_COLORS = 0x59EE20  # those of our side's figures, in the file


def whose(name: str, who: str) -> str:
    """What the picture for this class is called"""
    name = name.lower().replace(" ", "_")
    return {"hero_woman": "hero_woman_B", "rogue_woman": "rogue_woman_A"}.get(
        f"{name}_{who}", f"{name}_{'all' if name in FOR_ALL else who}"
    )


def all_figures() -> list[str]:
    return [name[7:].lower() for name in names()["constants"] if name.startswith("FIGURE_")]


def drawing(name: str, kind: str) -> tuple[tuple[int, int], bytes]:
    """The community's picture, and the same in the game's tiles"""
    with zipfile.ZipFile(f"{os.environ['ROAR_ART']}/map/figures.zip") as art:
        name = next(n for n in art.namelist() if n.lower() == f"{name}_{kind}.png".lower())
        rows = portraits.read_png(zipfile.Path(art, name), None)
    colors = struct.unpack("<16H", (HERE / "build/the-roar.gba").read_bytes()[OUR_COLORS : OUR_COLORS + 32])
    dots = [[colors.index(portraits.screen_color(*dot)) if dot else 0 for dot in row] for row in rows]
    return (len(rows[0]), len(rows)), faces.tiles(dots)


class Figures(Powers):
    def is_person(self, who: str, name: str) -> None:
        there = symbol("gCharacterData") + (person_of(name) - 1) * CHARACTER
        self.game.write(self.game.unit_address(who), there.to_bytes(4, "little"))

    def icon(self, who: str) -> int:
        return self.game.call("GetUnitSMSId", self.places[who]) & 0xFF

    def figure(self, name: str) -> int:
        """The number of its standing picture"""
        place = constant(f"FIGURE_{name.upper().replace(' ', '_')}")
        return self.game.read(self.game.place("gFigureIcons") + place - 1, 1)[0]

    def original(self, name: str, woman: bool) -> int:
        slot = job(name) + (woman and name in DRAWN_TWICE)
        return self.game.read(symbol("gClassData") + (slot - 1) * 84 + 6, 1)[0]

    def picked(self, name: str, who: str) -> int:
        if not HAS_ART or (name, who) in STAYS:
            return self.original(name, who == "woman")
        return self.figure(whose(name, who))

    def from_the_start(self, name: str, who: str) -> int:
        """What everyone of a class wears, rivals too"""
        if name in NEW:
            return self.picked(name, who)
        if HAS_ART and (name, who) in PICKED_FIRST:
            return self.figure(PICKED_FIRST[name, who])
        return self.original(name, who == "woman")

    def two(self) -> None:
        """One of ours who is a man, one who is a woman, and the same among the rivals"""
        self.begin(vey=(3, 4), moth=(3, 6), rival=(8, 4), rival_blade=(8, 6))
        self.places = {who: self.game.unit_address(who) for who in ("vey", "moth", "rival", "rival_blade")}
        self.is_person("rival_blade", "hild")
        self.game.call("EndAllMus")  # the noble's, who stood under the cursor before a test moved them

    def test_b130_the_new_starting_classes_have_their_own_on_both_sides(self) -> None:
        self.two()
        for name in NEW:
            for who, ours, theirs in (("man", "vey", "rival"), ("woman", "moth", "rival_blade")):
                with self.subTest(name, who=who):
                    self.make(ours, name)
                    self.game.write(self.places[theirs] + 4, self.class_of(name))
                    self.assertEqual(self.icon(ours), self.picked(name, who))
                    self.assertEqual(self.icon(theirs), self.picked(name, who))
        for name in STARTERS:  # the road shows classes, and a captain who is a woman with 0x80 on top
            for who, more in (("man", 0), ("woman", 0x80)):
                with self.subTest("on the road", name=name, who=who):
                    seen = self.game.call("GetClassSMSId", job(name) | more) & 0xFF
                    self.assertEqual(seen, self.from_the_start(name, who))

    def test_b130_the_other_starting_classes_keep_the_originals_where_it_has_one(self) -> None:
        self.two()
        for name in STARTERS:
            if name not in NEW:
                with self.subTest(name):
                    self.make("vey", name)
                    self.make("moth", name)
                    self.assertEqual(self.icon("vey"), self.original(name, False))
                    self.assertEqual(self.icon("moth"), self.from_the_start(name, "woman"))

    def test_b131_a_second_class_brings_the_look_of_the_first(self) -> None:
        self.two()
        for name in FIRST:
            start = START_OF[name]
            second = next(to for to in CLASSES[start]["promotes_to"] if to != name)
            for who, ours, theirs in (("man", "vey", "rival"), ("woman", "moth", "rival_blade")):
                with self.subTest(name, who=who):
                    self.make(ours, start, name)
                    self.assertEqual(self.icon(ours), self.from_the_start(name, who), "not before")
                    self.make(ours, start, name, second)
                    self.assertEqual(self.icon(ours), self.picked(name, who))
                    self.game.write(self.places[theirs] + 4, self.class_of(name))
                    self.assertEqual(self.icon(theirs), self.from_the_start(name, who), "never a rival")

    def class_of(self, name: str) -> bytes:
        return (symbol("gClassData") + (job(name) - 1) * 84).to_bytes(4, "little")

    @unittest.skipUnless(HAS_ART, "without the community's pictures there are no new ones")
    def test_b130_b131_every_figure_stands_whole(self) -> None:
        self.two()
        self.game.wait(5)
        found = all_figures()
        self.assertGreater(len(found), 30)
        for name in found:
            with self.subTest(name):
                self.game.call("ResetUnitSprites")
                at = self.game.call("UseUnitSprite", self.figure(name)) & 0x3FF
                size, tiles = drawing(name, "stand")
                wide, high = SHAPES[size]
                for frame in range(3):
                    here = tiles[frame * wide * high * 32 :][: wide * high * 32]
                    for row in range(high):
                        place = FIGURES + frame * 8 * ROW + row * ROW + at * 32
                        self.assertEqual(self.game.read(place, wide * 32), here[row * wide * 32 :][: wide * 32])

    def walks(self, who: str) -> bytes:
        """What the game has at hand for someone walking"""
        self.game.point(*self.game.unit(who).at)
        self.game.press("A", 30)
        return self.game.read(symbol("gMUGfxBuffer"), 0x1E00)

    def test_b130_b131_they_walk_as_they_stand(self) -> None:
        for name, start, second in (
            *(("Trapper", "Trapper", ""), ("Hexer", "Hexer", ""), ("Swordmaster", "Blade", "Hero")),
            *(("Crusher", "Crusher", ""), ("Valkyrie", "Surgeon", ""), ("Valkyrie", "Surgeon", "Bishop")),
            *(("General", "Shield", "Paladin"), ("Wyvern Lord", "Spear", "Paladin"), ("Paladin", "Spear", "")),
        ):
            for who, ours in (("man", "vey"), ("woman", "moth")):
                with self.subTest(name, who=who):
                    self.two()
                    self.make(ours, start, name if name != start else "", second)
                    seen = self.walks(ours)
                    changed = second or name in NEW
                    drawn = whose(name, who) if changed else PICKED_FIRST.get((name, who))
                    if HAS_ART and drawn:
                        steps = drawing(drawn, "walk")[1][:0x1E00]
                        if drawn in LAST_FIRST:
                            steps = steps[:0x1800] + steps[0x1C00:] + steps[0x1A00:0x1C00] + steps[0x1800:0x1A00]
                        self.assertEqual(seen, steps)
                    else:
                        slot = job(name) + (who == "woman" and name in DRAWN_TWICE)
                        self.assertEqual(seen, self.original_walk(slot))
                    self.game.screenshot(f"looks_walk_{name}_{who}_{second}".lower().replace(" ", "_"))
                    self.game.close()

    def original_walk(self, slot: int) -> bytes:
        rom = Rom((HERE / "build/the-roar.gba").read_bytes())
        return lz77_unpack(rom, rom.u32(symbol("unit_icon_move_table") + (slot - 1) * 8))[:0x1E00]

    def test_b132_only_the_picture_changes(self) -> None:
        """The game goes by the class and its number, which stay"""
        self.two()
        self.make("vey", "Shield", "General", "Paladin")
        unit = self.game.unit_address("vey")
        before = self.game.read(unit, 72)
        self.icon("vey")
        self.game.point(*self.game.unit("vey").at)
        self.game.press("A", 30)
        walking = self.game.find_proc("ProcScr_Mu")
        self.assertEqual(self.game.read(walking + 0x41, 1)[0], job("General"), "for the sound of the steps")
        self.game.press("B", 30)
        self.assertEqual(self.game.read(unit, 12), before[:12])


class NobleFigure(RunTest):
    def test_b130_the_noble_is_what_was_chosen(self) -> None:
        for who, weapon, name in (("woman", "Bow", "Archer"), ("man", "Bow", "Archer"), ("man", "Sword", "Lord")):
            with self.subTest(who):
                game = self.begin()
                game.wait(5)
                wait_page(game, "house")
                pick(game, "Warlord")
                wait_page(game, "Who are")
                go_to(game, f"A {who}")
                game.press("A", 6)
                wait_page(game, "weapon")
                pick(game, weapon)
                wait_past(game, "WEAPON")
                slot = job(name) + (who == "woman")
                table = symbol("gClassData") + (slot - 1) * 84
                wanted, unit = game.read(table + 6, 1)[0], game.unit_address("lord")
                moves, hand = game.u32(table + 0x34), game.read(unit + 30, 2)
                drawn = HAS_ART and PICKED_FIRST.get((name, who))
                if drawn:
                    wanted = game.read(game.place("gFigureIcons") + constant(f"FIGURE_{drawn.upper()}") - 1, 1)[0]
                self.assertEqual(game.call("GetUnitSMSId", unit) & 0xFF, wanted)
                scratch = symbol("gBattleHitArray")
                pose = game.call("GetBattleAnimationId", unit, moves, int.from_bytes(hand, "little"), scratch)
                if drawn:
                    self.assertEqual(pose, constant(f"POSE_{drawn.upper()}_{weapon.upper()}"), "in battle too")
                else:
                    self.assertLess(pose, 201, "the original's")
                game.close()


if __name__ == "__main__":
    unittest.main()


class RoadFigures(RoadTest):
    """Whoever waits on the road is a man or a woman there too"""

    def icon_of(self, slot: int) -> int:
        return self.game.read(symbol("gClassData") + (slot - 1) * 84 + 6, 1)[0]

    def drawn(self, job_: str) -> tuple[bool, bool]:
        """Whether the road shows this class as a man, and as a woman"""
        self.game.call("ResetUnitSprites")
        self.game.wait(3)
        slots = self.game.read(symbol("gUnitSpriteSlots"), 128)
        return slots[self.icon_of(job(job_))] != 0xFF, slots[self.icon_of(job(job_) + 1)] != 0xFF

    def test_b130_the_old_champion(self) -> None:
        game, road = self.game, self.game.place("gRoadMap")
        game.write(road + 4 + BIG * 8 + 4, b"\5")  # BOSS_OLD_CHAMPION
        for who, seen in (("hild", (False, True)), ("enzo", (True, False))):
            for here in (0, BIG):  # on the way, and in the row below as well
                with self.subTest(who, here=here):
                    game.write(game.place("gChampion"), bytes([person_of(who), job("Swordmaster")]))
                    game.write(road, bytes([here]))
                    count = 1 if here else 0
                    game.write(road + MUSTER + 2, bytes([count]))
                    rival = road + MUSTER + RIVALS
                    game.write(rival + 1, bytes([constant("PID_OLD_CHAMPION"), job("Swordmaster")]))
                    self.assertEqual(self.drawn("Swordmaster"), seen)

    def test_b130_a_captain(self) -> None:
        game, muster = self.game, self.game.place("gRoadMap") + MUSTER
        for who, seen in (("hild", (False, True)), ("enzo", (True, False))):
            with self.subTest(who):
                game.write(muster + 2, b"\1")
                game.write(muster + RIVALS + 1, bytes([constant("PID_CAPTAIN"), job("Swordmaster")]))
                game.write(muster + SAID, bytes([person_of(who) - person_of("enzo")]))
                self.assertEqual(self.drawn("Swordmaster"), seen)
