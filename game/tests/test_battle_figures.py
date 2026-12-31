"""The figures on the battle screen that were picked, in the real game: B130 to B134.

With ROAR_ART set, the community's are in the build. Without it, the original's. These tests hold for both."""

import os
import re
import struct
import sys
import unittest
import zipfile
import zlib
from functools import partial
from pathlib import Path
from typing import Any

from building import person_of
from fighting import STATES
from test_animations import shown
from test_classes import CLASSES, WEAPONS, Powers, job
from test_figures import DRAWN_TWICE, FIRST, FOR_ALL, NEW, PICKED_FIRST, START_OF, STARTERS
from test_legend_look import LOOKS, OUR_SIDE, Battle, clothes, most

from game import CHARACTER, HERE, constant, names, symbol

sys.path.insert(0, str(HERE / "tools"))
import portraits  # noqa: E402
from rom import Rom, lz77_unpack  # noqa: E402

HAS_ART = "ROAR_ART" in os.environ
POSES = (
    [name for name in names()["constants"] if name.startswith("POSE_")] if (HERE / "build/names.json").exists() else []
)
OLD = 201  # animations in the original
STILL_ORIGINAL = (("Wyvern Lord", "Sword"),)  # nobody has drawn it
MONKS_HEAL_ON_THE_MAP = ("Surgeon", "Staff")  # the original's, whose figure a Surgeon has without the art
DRAWN_RED = ("spear_woman",)  # by the artist
STAFF, HAND_AXE = "STAFF_HEAL", "AXE_HANDAXE"
FOLDERS = {"Anima": "Magic", "Light": "Magic", "Dark": "Magic"}
SHOW = 0x86
ANIMATIONS_WITH_PICTURE = 0x26  # an option of the game's, for each player
FROM_BOTH = ("Anima", "Light", "Dark", "Handaxe")
STATE = 0x0C  # in a unit: 2 for someone who has had their turn
THROWN = {
    "Sword": "SWORD_LIGHTBRAND",
    "Lance": "LANCE_JAVELIN",
}  # from two tiles they take other steps


def ways(name: str) -> list[tuple[str, str, int]]:
    """Every way for a class to strike: the kind, what is in their hand, and from how far"""
    found = []
    for kind, item in arms(name):
        if kind == "Staff":
            continue
        found += [(kind, item, far) for far in ((2,) if kind == "Bow" else (2, 1) if kind in FROM_BOTH else (1,))]
        found += [(kind, THROWN[kind], 2)] if kind in THROWN else []
    return found


def whose(name: str, who: str) -> str:
    low = name.lower().replace(" ", "_")
    return f"{low}_{'all' if low in FOR_ALL else who}"


def poses_of(look: str) -> dict[str, int]:
    start = f"POSE_{look.upper()}_"
    return {name[len(start) :].capitalize(): constant(name) for name in POSES if re.fullmatch(start + "[A-Z]+", name)}


def arms(name: str) -> list[tuple[str, str]]:
    """What a class can hold: the kind, and one of them. Axes are for hitting and for throwing"""
    found = [(kind, STAFF if kind == "Staff" else WEAPONS[kind]) for kind in CLASSES[name]["weapons"]]
    return [*found, *([("Handaxe", HAND_AXE)] if "Axe" in CLASSES[name]["weapons"] else [])]


class BattleFigures(Powers):
    def two(self) -> None:
        """One of ours who is a man, one who is a woman, and the same among the rivals"""
        self.begin(vey=(3, 4), moth=(3, 6), rival=(8, 4), rival_blade=(8, 6))
        self.places = {who: self.game.unit_address(who) for who in ("vey", "moth", "rival", "rival_blade")}
        there = symbol("gCharacterData") + (person_of("hild") - 1) * CHARACTER
        self.game.write(self.places["rival_blade"], there.to_bytes(4, "little"))

    def becomes(self, rival: str, name: str) -> None:
        self.game.write(self.places[rival] + 4, (symbol("gClassData") + (job(name) - 1) * 84).to_bytes(4, "little"))

    def pose(self, who: str, item: str) -> int:
        """The animation that the battle screen takes for them, with this in hand or with nothing"""
        moves = self.game.u32(self.game.u32(self.places[who] + 4) + 0x34)
        weapon = constant(f"ITEM_{item}") | 0x100 if item else 0
        return (
            self.game.call("GetBattleAnimationId", self.places[who], moves, weapon, symbol("gBattleHitArray")) & 0xFFFF
        )

    def picked(self, look: str | None, name: str, kind: str) -> int | None:
        """The new one, or None for the original's"""
        if not HAS_ART or look is None or (name, kind) in STILL_ORIGINAL:
            return None
        there = poses_of(look)
        kind = FOLDERS.get(kind, kind)
        if kind == "Unarmed":  # who has no other stands as with a weapon
            return there.get(kind) or min(there.values())
        return there[kind if kind in there or kind != "Handaxe" else "Axe"]

    def check(self, who: str, name: str, look: str | None) -> None:
        """With everything the class can hold. look: what they should wear, or None for the original's"""
        for kind, item in (*arms(name), ("Unarmed", "")):
            with self.subTest(name, who=who, kind=kind):
                seen, pose = self.pose(who, item), self.picked(look, name, kind)
                self.assertEqual(seen if pose or OLD <= seen < 0xFFFF else None, pose)
                if HAS_ART or (name, kind) != MONKS_HEAL_ON_THE_MAP:
                    self.assertNotEqual(seen, 0xFFFF, "there is always something to show")

    def test_b130_the_new_starting_classes_have_their_own_on_both_sides(self) -> None:
        self.two()
        for name in STARTERS:
            for who, ours, theirs in (("man", "vey", "rival"), ("woman", "moth", "rival_blade")):
                self.make(ours, name)
                self.becomes(theirs, name)
                for one in (ours, theirs):
                    self.check(one, name, whose(name, who) if name in NEW else PICKED_FIRST.get((name, who)))

    def test_b131_b133_a_second_class_brings_the_look_of_the_first(self) -> None:
        self.two()
        for name in FIRST:
            start = START_OF[name]
            second = next(to for to in CLASSES[start]["promotes_to"] if to != name)
            for who, ours, theirs in (("man", "vey", "rival"), ("woman", "moth", "rival_blade")):
                self.make(ours, start, name)
                before = PICKED_FIRST.get((name, who))
                self.check(ours, name, before)
                self.make(ours, start, name, second)
                self.check(ours, name, whose(name, who))
                self.becomes(theirs, name)
                self.check(theirs, name, before)

    def test_b130_women_have_the_womans_figure_where_the_original_draws_one(self) -> None:
        self.two()
        for name in DRAWN_TWICE:
            hers = self.game.u32(symbol("gClassData") + job(name) * 84 + 0x34)  # the class behind the man's
            for kind, item in (*arms(name), ("Unarmed", "")):
                weapon = constant(f"ITEM_{item}") | 0x100 if item else 0
                wanted = self.game.call(
                    "Old_GetBattleAnimationId", self.places["moth"], hers, weapon, symbol("gBattleHitArray")
                )
                self.make("moth", START_OF.get(name, name), *([name] if name in START_OF else []))
                self.becomes("rival_blade", name)
                for one in ("moth", "rival_blade"):
                    with self.subTest(name, who=one, kind=kind):
                        self.assertEqual(self.pose(one, item), wanted & 0xFFFF)

    def test_b131_every_look_brings_its_own_colors(self) -> None:
        """The original fetches an archer's and a sniper's colors by their class, whatever they look like"""
        self.two()
        for name, who, one in (("Sniper", "man", "vey"), ("Sniper", "woman", "moth"), ("Hero", "man", "vey")):
            start = START_OF[name]
            second = next(to for to in CLASSES[start]["promotes_to"] if to != name)
            for classes in ((start, name, second), (start, name)):
                self.make(one, *classes)
                pose = self.pose(one, dict(arms(name))["Bow" if name == "Sniper" else "Sword"])
                for side, place in enumerate(("gpEkrBattleUnitLeft", "gpEkrBattleUnitRight")):
                    with self.subTest(classes, who=who, side=side):
                        self.game.write(symbol(place), self.places[one].to_bytes(4, "little"))
                        self.assertEqual(self.game.call("GetBanimPalette", pose, side), pose)


class Fights(Powers):
    """Each look with each weapon through whole fights on the battle screen. A step that never ends would hang there"""

    def equip(self, who: str, name: str, item: str) -> None:
        """Class, ranks and weapon"""
        table = symbol("gClassData") + (job(name) - 1) * 84
        address = self.game.unit_address(who)
        self.game.write(address + 4, table.to_bytes(4, "little"))
        self.game.write(address + 0x28, self.game.read(table + 0x2C, 8))
        self.game.carry(who, constant(f"ITEM_{item}") if item else 0, 30 if item else 0)

    def fresh(self, *who: str) -> None:
        for one in who:
            power = 5 if one != "rival" else 20  # a Druid heals by half of what they do
            self.game.set(one, max_health=60, health=60, skill=5, power=power, defense=2, resistance=2)
            self.game.write(self.game.unit_address(one) + STATE, bytes(4))
            for state in STATES:  # so that they hit back again
                self.game.set_state(one, state, 0)

    def fight(self, name: str, who: str, has_second: bool = True) -> None:
        """They strike and miss, are missed and struck, from as far as each weapon reaches, and stand there without
        any. A starting class meets its like, so the rival's side is new as well"""
        start, ours = START_OF.get(name, name), "vey" if who == "man" else "moth"
        places: dict[str, Any] = {ours: (3, 4), "rival": (4, 4)}
        self.begin(**places)
        game = self.game
        game.write(symbol("gPlaySt") + 0x42, bytes([ANIMATIONS_WITH_PICTURE]))
        others = [to for to in CLASSES[start]["promotes_to"] if to not in (name, "Paladin")]  # who would ride on
        second = others[0] if name != start and has_second else ""
        self.grow(ours, start, second)
        for i, (kind, item, far) in enumerate(ways(name)):
            game.stand("rival", (3 + far, 4))
            for dice in (("hit", "miss"), ("crit", "hit"), ("miss", "hit"))[: 2 if i else 3]:
                with self.subTest(name, who=who, item=item, far=far, dice=dice):
                    self.equip(ours, name, item)
                    self.equip("rival", *(("Archer", "BOW_STEEL") if far == 2 else ("Blade", "SWORD_STEEL")))
                    if name == start:
                        self.equip("rival", name, item)
                    self.fresh(ours, "rival")
                    game.aim(ours, (3, 4), "rival")
                    game.dice(*dice)
                    game.press("A", 30)
                    self.look_on(name, kind)
                    if name == "Paladin":  # who can ride on. This one stays
                        game.point(3, 4)
                        game.press("A", 30)
                        game.choose("Wait")
                        game.settle()
                    lost = [60 - self.health(one) > 0 for one in ("rival", ours)]
                    self.assertEqual(lost, [die != "miss" for die in dice])
        with self.subTest(name, who=who, kind="nothing"):
            game.stand("rival", (4, 4))
            self.equip(ours, name, "")
            self.equip("rival", "Blade", "SWORD_STEEL")
            self.fresh(ours, "rival")
            game.point(7, 7)
            game.press("A", 40)
            game.choose("End")
            for _ in range(60):
                if game.side == 0x80:
                    break
                game.press("A", 4)
            game.dice("hit")
            self.look_on(name, "Unarmed")
            self.assertLess(self.health(ours), 60)

    def heal(self, name: str, who: str, has_second: bool = True) -> None:
        """With a staff, for a friend beside them"""
        start, ours, friend = START_OF.get(name, name), *(("vey", "moth") if who == "man" else ("moth", "vey"))
        places: dict[str, Any] = {ours: (3, 4), friend: (3, 5), "rival": (8, 4)}
        self.begin(**places)
        game = self.game
        game.write(symbol("gPlaySt") + 0x42, bytes([ANIMATIONS_WITH_PICTURE]))
        others = [to for to in CLASSES[start]["promotes_to"] if to != name]
        self.grow(ours, start, others[0] if name != start and has_second else "")
        with self.subTest(name, who=who, kind="Staff"):
            self.equip(ours, name, STAFF)
            self.fresh(ours)
            game.set(friend, max_health=60, health=20)
            game.walk(ours, 3, 4)
            game.choose("Staff")
            game.press("A", 25)
            game.press("A", 0)
            self.look_on(name, "Staff")
            self.assertGreater(self.health(friend), 20)

    def look_on(self, name: str, kind: str) -> None:
        """Until the fight is over"""
        game = self.game
        seen: set[int] = set()
        for _ in range(300):
            if game.find_proc("gProc_ekrBattle"):
                seen.update(struct.unpack("<2h", game.read(symbol("gBanimIdx"), 4)))
            elif seen:
                break
            game.wait(6)
        self.assertTrue(seen, "it is fought on the battle screen")
        game.settle()
        if HAS_ART and (name, kind) not in STILL_ORIGINAL:
            self.assertTrue(any(number >= OLD for number in seen), "in the new look")

    def fights(self, *names: str) -> None:
        for name in names:
            for who in ("man", "woman"):
                self.fight(name, who)

    def test_b130_b133_the_new_starting_classes(self) -> None:
        self.fights(*NEW)

    def test_b130_b133_who_was_picked_to_be_the_other(self) -> None:
        for name, who in PICKED_FIRST:
            if name != "Lord":
                self.fight(name, who, has_second=False)

    def test_b130_b133_staves(self) -> None:
        for name in (*NEW, *FIRST):
            if "Staff" in CLASSES[name]["weapons"] and (HAS_ART or (name, "Staff") != MONKS_HEAL_ON_THE_MAP):
                for who in ("man", "woman"):
                    self.heal(name, who)
        self.heal("Valkyrie", "man", has_second=False)

    def test_b130_b133_the_noble_with_a_sword(self) -> None:
        game = self.begin(lord=(3, 4), rival=(4, 4))
        game.write(symbol("gPlaySt") + 0x42, bytes([ANIMATIONS_WITH_PICTURE]))
        for item, far, dice in (
            *(("SWORD_STEEL", 1, dice) for dice in (("hit", "miss"), ("miss", "hit"), ("crit", "hit"))),
            *((THROWN["Sword"], 2, dice) for dice in (("hit", "miss"), ("crit", "hit"))),
        ):
            with self.subTest(item, dice=dice):
                game.stand("rival", (3 + far, 4))
                self.equip("lord", "Lord", item)
                self.equip("rival", *(("Archer", "BOW_STEEL") if far == 2 else ("Blade", "SWORD_STEEL")))
                self.fresh("lord", "rival")
                game.aim("lord", (3, 4), "rival")
                game.dice(*dice)
                game.press("A", 30)
                self.look_on("Lord", "Sword")
                lost = [60 - self.health(one) > 0 for one in ("rival", "lord")]
                self.assertEqual(lost, [die != "miss" for die in dice])

    def test_b131_b133_swords(self) -> None:
        self.fights("Swordmaster", "Assassin", "Hero", "Rogue")

    def test_b131_b133_axes_and_bows(self) -> None:
        self.fights("Berserker", "Warrior", "Sniper", "Ranger")

    def test_b131_b133_in_heavy_armor(self) -> None:
        self.fights("General", "Great Knight")

    def test_b131_b133_mounted(self) -> None:
        self.fights("Paladin", "Wyvern Lord")

    def test_b131_b133_magic(self) -> None:
        self.fights("Sage", "Druid", "Mage Knight")

    def test_b131_b133_more_magic(self) -> None:
        self.fights("Bishop", "Valkyrie", "Necromancer")


@unittest.skipUnless(HAS_ART, "without the community's animations there are no new ones")
class Legends(Battle):
    """The one legend is gold in every figure they can have: the original's man and woman, and the picked ones"""

    def gold(self, name: str, who: str, second: str) -> int:
        """How many more dots of gold than on the same fighter who is no legend"""
        ours, far = "vey" if who == "man" else "moth", name == "Sniper"
        shots = []
        for legend in ("", name):
            places: dict[str, Any] = {ours: (3, 6), "captain": (5, 6)}
            game = self.begin(animations=True, **places)
            self.make(ours, "Blade", name, second, legend=legend)
            game.aim(ours, (3, 6) if far else (4, 6), "captain")
            game.dice("hit", "hit")
            shots.append(self.watch(partial(game.press, "A", 0), f"legend_{name}_{who}".replace(" ", "_")))
        return most(shots[0], shots[1], OUR_SIDE, clothes)

    def test_b144_before_and_after_their_second_class(self) -> None:
        for name in LOOKS:
            for who in ("man", "woman"):
                for second in ("", "Assassin"):
                    with self.subTest(name, who=who, second=second):
                        self.assertGreater(self.gold(name, who, second), 60)


class EveryPicture(unittest.TestCase):
    """What is in the game against what the artists drew, for each animation from its first to its last step"""

    def setUp(self) -> None:
        self.rom = Rom((HERE / "build/the-roar.gba").read_bytes())
        table = names()["places"].get("banim_data") or symbol("banim_data")
        reads = [at for at in range(0x08059B00, 0x08070B00, 4) if self.rom.u32(at) == table]
        self.assertEqual(reads, [], "the game looks in the longer table now")
        self.table = self.rom.u32(0x08059BD8)

    def test_b130_b131_every_picture_is_there_whole(self) -> None:
        folder = Path(os.environ["ROAR_ART"]) / "battle"
        self.assertGreater(len(POSES), 90)
        for name in POSES:
            look, kind = name.removeprefix("POSE_").lower().rsplit("_", 1)
            with self.subTest(name), zipfile.ZipFile(folder / f"{look}.zip") as art:
                files = [n for n in art.namelist() if f". {kind}" in n.split("/")[0].lower()]
                (text,) = (n for n in files if n.endswith(".txt") and "without" not in n)
                self.compare(constant(name), art, text, 32 if look in DRAWN_RED else 0)

    def compare(self, pose: int, art: zipfile.ZipFile, text: str, side: int) -> None:
        modes, *packed = struct.unpack("<5I", self.rom.read(self.table + pose * 32 + 12, 20))
        script, right, _, colors = (lz77_unpack(self.rom, at) for at in packed)
        ours = [f"{color & 31},{color >> 5 & 31},{color >> 10}" for color in struct.unpack_from("<16H", colors, side)]
        ours[0] = ""
        parts = art.read(text).decode().split("~~~")
        done: dict[tuple[str, int], bool] = {}
        sheets: dict[int, bytes] = {}
        for mode, (part, begin) in enumerate(
            zip(
                [parts[0]] * 2 + [parts[1]] * 2 + parts[2:10],
                struct.unpack("<12I", self.rom.read(modes, 48)),
                strict=True,
            )
        ):
            at = begin
            steps = sorted(part.splitlines(), key=lambda line: line.startswith("C0D"))  # one artist put more behind it
            for line in steps:
                words = line.split("#")[0].split(maxsplit=2)
                if not words or line.startswith("/") or words[0] == "L":
                    continue
                word = struct.unpack_from("<I", script, at)[0]
                at += 4
                if not words[0].isdigit():
                    number = int(words[0][1:], 16)
                    self.assertEqual(word, 0x85000000 | (number << 8 | 0x48 if words[0][0] == "S" else number))
                    continue
                self.assertEqual((word >> 24, word & 0xFFFF), (SHOW, int(words[0])))
                sheet, pieces = struct.unpack_from("<2I", script, at)
                at += 8
                behind = mode in (1, 3)
                if done.setdefault((words[2], behind), False):
                    continue
                done[words[2], behind] = True
                if sheet not in sheets:
                    sheets[sheet] = lz77_unpack(self.rom, sheet)
                seen = shown(right, pieces, sheets[sheet])
                self.assertEqual(
                    [[ours[dot] for dot in row[:240]] for row in seen[2:]],
                    drawn(art, f"{text.split('/')[0]}/{words[2]}", behind),
                    words[2],
                )
            self.assertEqual(struct.unpack_from("<I", script, at)[0], 0x80000000)


def lines(data: bytes) -> tuple[list[bytes], list[str]] | None:
    """The color numbers in a PNG and what they stand for, if it is as plain as nearly all of these are. There are too
    many of them for portraits.read_png"""
    chunks, at = {b"IDAT": b""}, 8
    while at + 12 <= len(data):
        size, name = struct.unpack_from(">I4s", data, at)
        chunks[name] = chunks.get(name, b"") + data[at + 8 : at + 8 + size]
        at += size + 12
    wide, high = struct.unpack(">II", chunks[b"IHDR"][:8])
    packed, listed = zlib.decompress(chunks[b"IDAT"]), chunks[b"PLTE"]
    if any(packed[:: wide + 1]):
        return None
    named = [",".join(str(value >> 3) for value in listed[i : i + 3]) for i in range(0, len(listed), 3)]
    return [packed[y * (wide + 1) + 1 :][:wide] for y in range(high)], named


def drawn(art: zipfile.ZipFile, name: str, behind: bool) -> list[list[str]]:
    """The artist's picture without the two rows that hold the list of colors"""
    there = next(n for n in art.namelist() if n.lower() == name.lower())
    found = lines(art.read(there))
    if found:
        rows: list = [list(row) for row in found[0]]
        named: dict = dict(enumerate(found[1]))
    else:
        dots = portraits.read_png(zipfile.Path(art, there), None)
        rows = dots
        named = {dot: ",".join(str(value >> 3) for value in dot) for row in dots for dot in row if dot}
    left = 248 if behind else 0
    if left >= len(rows[0]):
        return [[""] * 240 for _ in rows[2:]]
    named[rows[2][0]] = ""
    return [[named[dot] for dot in row[left : left + 240]] for row in rows[2:]]


if __name__ == "__main__":
    unittest.main()
