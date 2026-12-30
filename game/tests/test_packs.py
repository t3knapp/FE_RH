"""The thirteen gear packs, and the relic an elite may bring. docs/arena/PACKS.md, B97"""

import struct
import tomllib
import unittest
from collections import Counter
from pathlib import Path
from typing import NamedTuple

from fighting import Fight
from resting import Rest, all_rows, find_stop, item, pick, rack, wait_page, wait_past

from game import TITLE, symbol

HERE = Path(__file__).parent
RANKS = 0x28
SWORD, LANCE, AXE, BOW, STAFF, ANIMA, LIGHT, DARK = range(8)

# The tables of PACKS.md once more, common to legendary
PACKS: dict[str, tuple[str, str, str, str]] = {
    "Fine Steel": (
        "SWORD_STEEL LANCE_STEEL AXE_STEEL BOW_STEEL ANIMA_FIRE LIGHT_LIGHTNING DARK_FLUX",
        "FINE_SWORD FINE_LANCE FINE_AXE FINE_BOW ANIMA_ELFIRE",
        "SWORD_SILVER LANCE_SILVER AXE_SILVER BOW_SILVER ANIMA_FIMBULVETR DARK_FENRIR",
        "SWORD_BRAVE LANCE_BRAVE AXE_BRAVE BOW_BRAVE",
    ),
    "Blood Show": (
        "SWORD_SLIM LANCE_SLIM ANIMA_THUNDER",
        "SWORD_SHAMSIR BOW_SHORTBOW AXE_BATTLEAXE LIGHT_SHINE",
        "SWORD_KILLER LANCE_KILLER AXE_KILLER BOW_KILLER LIGHT_DIVINE",
        "LIGHT_AURA",
    ),
    "Armor Buster": ("SWORD_ARMORSLAYER LANCE_HEAVYSPEAR AXE_HAMMER", "RUST", "SWORD_RAPIER", ""),
    "Long Arm": (
        "LANCE_JAVELIN AXE_HANDAXE",
        "LANCE_SHORTSPEAR BOW_LONGBOW SWORD_LIGHTBRAND",
        "LANCE_SPEAR AXE_TOMAHAWK ANIMA_BOLTING LIGHT_PURGE",
        "SWORD_WINDSWORD",
    ),
    "Field Medic": ("STAFF_HEAL", "STAFF_MEND STAFF_RESTORE", "STAFF_PHYSIC", "STAFF_FORTIFY"),
    "Show-Offs": ("", "PEACOCK_SWORD PARADE_LANCE GILDED_AXE RIBBON_BOW FIREWORKS", "RED_RIBBON", ""),
    "No Escape": ("SWORD_ZANBATO LANCE_HORSESLAYER AXE_HALBERD", "WEIGHTED_NET", "STAFF_SLEEP", ""),
    "Troublemakers": ("", "TORCH_AXE FIRE_ARROWS MATADOR SALT_LANCE FLASH FROSTBITE", "EMBER_RING", ""),
    "Turncoats": ("", "SWORD_LANCEREAVER LANCE_AXEREAVER AXE_SWORDREAVER DARK_LUNA", "AXE_SWORDSLAYER", ""),
    "Stand Fast": ("", "GUARD_SWORD GUARD_LANCE GUARD_AXE STAFF_BARRIER", "LONG_TETHER", ""),
    "Junk Heap": ("", "", "BEGGARS_BOWL", ""),
    "Death Wish": (
        "",
        "DEVIL_SWORD DEVIL_LANCE DARK_NOSFERATU",
        "AXE_DEVIL DARK_ECLIPSE SWORD_RUNESWORD CRACKED_MIRROR",
        "",
    ),
    "Grave Goods": ("", "HEADSTONE DIRGE", "GRAVE_CANDLE", ""),
}
NAMES = ("", *PACKS, "Relic", "Odds and ends")
JUNK, RELIC, MIXED = NAMES.index("Junk Heap"), NAMES.index("Relic"), NAMES.index("Odds and ends")
CHARMS = {item(n) for n in "RED_RIBBON EMBER_RING LONG_TETHER BEGGARS_BOWL CRACKED_MIRROR GRAVE_CANDLE".split()}
RELICS = {
    item(name)
    for name in (
        "AXE_GARM LANCE_SIEGMUND SWORD_AUDHULMA BOW_NIDHOGG ANIMA_EXCALIBUR SWORD_SIEGLINDE LANCE_VIDOFNIR "
        "LIGHT_IVALDI DARK_GLEIPNIR STAFF_LATONA"
    ).split()
}
TIERS = {
    item(name): (pack, tier + 1)
    for pack, tiers in PACKS.items()
    for tier, names in enumerate(tiers)
    for name in names.split()
}


# The game's own table of items, and what tables/ puts behind its end
OLD_ITEMS, ITEM, KIND, USES = 0xCE, 36, 7, 20
NEW_ITEMS = {
    entry["slot"]: {KIND: entry.get("kind", 9), USES: entry.get("uses", 1)}
    for file in (HERE.parent / "tables").glob("*.toml")
    for entry in tomllib.loads(file.read_text()).get("item", {}).values()
}


class Pack(NamedTuple):
    name: str
    things: list[tuple[int, int]]  # and how many uses


class Offers(Rest, Fight):
    """At a won bout's reward, where our own dice can be thrown again and again"""

    def roll(self, seed: int, fight: int, elite: bool = False, bout: int = 0) -> list[Pack]:
        """After this bout, rolled as if it were a later fight. Without a bout, the two are the same."""
        self.write(self.place("gRun"), struct.pack("<I", seed))
        self.write(self.place("gRest") + 39, bytes([bout or fight]))
        self.call("Packs_Roll", fight, elite)
        return self.offered()

    def offered(self) -> list[Pack]:
        things = struct.unpack("<9H", self.read(self.place("gRest") + 8, 18))
        packs = self.read(self.place("gRest") + 43, 3)
        cut = [[(t & 0xFF, t >> 8) for t in things[i * 3 :][:3] if t] for i in range(3)]
        return [Pack(NAMES[packs[i]], cut[i]) for i in range(3)]

    def fact(self, thing: int, field: int) -> int:
        """One byte of what the game knows about a kind of item"""
        if thing < OLD_ITEMS:
            return self.read(symbol("gItemData") + thing * ITEM + field, 1)[0]
        return NEW_ITEMS[thing][field]

    def kind(self, thing: int) -> int:
        return self.fact(thing, KIND)

    def most_uses(self, thing: int) -> int:
        return self.fact(thing, USES)

    def teach(self, who: str, *kinds: int) -> None:
        """They can use these kinds of weapon, and no other."""
        self.write(self.unit_address(who) + RANKS, bytes(181 if kind in kinds else 0 for kind in range(8)))


TEAM = ("lord", "orsa", "kesh")


class Packs(unittest.TestCase):
    def offers(self, *kinds: tuple[int, ...]) -> Offers:
        """kinds: for each of the team, what they can use"""
        game = Offers.at("REWARD", won=1, prize="PACK")
        self.addCleanup(game.close)
        wait_page(game)
        for who, known in zip(TEAM, kinds, strict=False):
            game.teach(who, *known)
        return game


class Rolling(Packs):
    def test_b97_three_packs_with_two_or_three_things_of_their_own(self) -> None:
        game = self.offers((SWORD,), (AXE, BOW), (ANIMA, DARK, STAFF))  # nobody raises the dead: no Grave Candle
        seen: Counter[str] = Counter()
        third = 0
        for seed in range(120):
            packs = game.roll(seed, seed % 8 + 1)
            self.assertEqual(len({pack.name for pack in packs}), 3, "three different ones")
            for pack in packs:
                seen[pack.name] += 1
                third += len(pack.things) == 3
                kinds = [kind for kind, _ in pack.things]
                self.assertIn(len(kinds), (2, 3))
                self.assertEqual(len(set(kinds)), len(kinds), "nothing twice")
                if pack.name in PACKS and pack.name != "Junk Heap":
                    self.assertEqual({TIERS[kind][0] for kind in kinds}, {pack.name})
        self.assertEqual(set(seen) & set(PACKS), set(PACKS), "every pack turns up")
        self.assertLess(seen["Odds and ends"], 4)
        self.assertGreater(third, 40)
        self.assertLess(third, 140)

    def test_b97_someone_can_use_everything(self) -> None:
        teams: list[list[tuple[int, ...]]] = [[(kind,)] * 3 for kind in range(8)]
        teams += [[(SWORD,), (LIGHT, STAFF), (LANCE,)], [(DARK,), (BOW,), (BOW,)]]
        game = self.offers()
        for team in teams:
            for who, kinds in zip(TEAM, team, strict=True):
                game.teach(who, *kinds)
            known = {kind for kinds in team for kind in kinds}
            for seed in range(25):
                for pack in game.roll(seed, seed % 8 + 1, elite=seed % 2 == 0):
                    self.assertTrue(pack.things)
                    for thing, _ in pack.things:
                        if thing not in CHARMS:
                            self.assertIn(game.kind(thing), known, f"{pack} for {known}")

    def test_b97_a_better_one_than_the_roll_is_half_worn(self) -> None:
        """After bout 1 nothing rare is rolled, so what is rare stands in for something plainer."""
        game = self.offers((SWORD,), (AXE,), (LIGHT, STAFF))
        found = 0
        for seed in range(150):
            for pack in game.roll(seed, 1):
                for thing, uses in pack.things:
                    if pack.name != "Junk Heap" and thing not in CHARMS and TIERS[thing][1] >= 3:
                        self.assertEqual(uses, (game.most_uses(thing) + 1) // 2, f"{thing:#x}")
                        self.assertEqual(TIERS[thing][1], 3, "one tier up at most")
                        found += 1
        self.assertGreater(found, 0)

    def test_b97_junk_is_better_and_nearly_broken(self) -> None:
        game = self.offers((SWORD, LANCE), (AXE, BOW), (ANIMA, LIGHT, DARK, STAFF))
        found = 0
        for seed in range(150):
            for pack in game.roll(seed, 1):
                if pack.name != "Junk Heap":
                    continue
                for thing, uses in pack.things:
                    found += 1
                    self.assertEqual(uses, 4)
                    self.assertNotEqual(game.kind(thing), STAFF)
                    self.assertIn(TIERS[thing][1], (2, 3), "one better than common or uncommon")
        self.assertGreater(found, 10)

    def test_b97_better_things_later(self) -> None:
        game = self.offers((SWORD, LANCE), (AXE, BOW), (ANIMA, LIGHT, STAFF))
        share = []
        for fight in (1, 8):
            packs = [pack for seed in range(40) for pack in game.roll(seed, fight) if pack.name != "Junk Heap"]
            rare = [TIERS[thing][1] >= 3 for pack in packs for thing, _ in pack.things]
            share.append(sum(rare) / len(rare))
        self.assertLess(share[0], 0.12)
        self.assertGreater(share[1], 0.3)

    def test_b5_the_same_seed_rolls_the_same(self) -> None:
        game = self.offers()
        first = game.roll(7, 5)
        self.assertNotEqual(game.roll(8, 5), first)
        self.assertEqual(game.roll(7, 5), first)

    def test_b71_a_recruit_never_comes_with_a_net(self) -> None:
        game = self.offers()
        game.teach("lord", LANCE)
        for seed in range(60):
            game.write(game.place("gRun"), struct.pack("<I", seed))
            game.call("Rest_Dice", 1, 0)
            thing = game.call("Gear_RollWeapon", 2, game.unit_address("lord"), 0, 0) & 0xFF
            self.assertNotEqual(thing, item("WEIGHTED_NET"))


class Relics(Packs):
    def relics(self, game: Offers, fight: int, rolls: int, elite: bool = True, bout: int = 0) -> list[int]:
        found = []
        for seed in range(rolls):
            for i, pack in enumerate(game.roll(seed, fight, elite, bout)):
                if pack.name == "Relic":
                    self.assertEqual((i, len(pack.things)), (2, 1), "alone, in place of the last")
                    self.assertIn(pack.things[0][0], RELICS)
                    found.append(pack.things[0][0])
                else:
                    self.assertFalse({thing for thing, _ in pack.things} & RELICS)
        return found

    def test_b96_only_an_elite_pays_one_and_more_often_later(self) -> None:
        game = self.offers((SWORD, LANCE), (AXE, BOW), (ANIMA, LIGHT, DARK, STAFF))
        self.assertEqual(self.relics(game, 8, 60, elite=False), [])
        for fight, low, high in ((2, 0.01, 0.10), (5, 0.09, 0.22), (8, 0.22, 0.38)):
            with self.subTest(fight):
                found = self.relics(game, fight, 250)
                self.assertGreater(len(found) / 250, low)
                self.assertLess(len(found) / 250, high)

    def test_b96_the_circuit_counts_not_the_better_roll(self) -> None:
        """An elite's packs roll two fights later. The second bout of a circuit would be in the next one."""
        game = self.offers((SWORD, LANCE), (AXE, BOW), (ANIMA, LIGHT, DARK, STAFF))
        for bout, high in ((2, 0.10), (5, 0.22)):
            with self.subTest(bout):
                self.assertLess(len(self.relics(game, bout + 2, 250, bout=bout)) / 250, high)

    def test_b96_never_sold_and_nobody_brings_one(self) -> None:
        game = self.offers((SWORD, LANCE), (AXE, BOW), (ANIMA, LIGHT, DARK, STAFF))
        for roll in ("Gear_RollStock", "Gear_RollWeapon"):
            args = (3,) if roll == "Gear_RollStock" else (3, game.unit_address("lord"))
            found = {game.call(roll, *args) & 0xFF for _ in range(80)}
            self.assertGreater(len(found), 2)
            self.assertFalse(found & RELICS)

    def test_b96_one_somebody_can_use_and_nobody_has(self) -> None:
        game = self.offers((LANCE,), (LANCE,), (LANCE,))
        lances = {item("LANCE_SIEGMUND"), item("LANCE_VIDOFNIR")}
        self.assertEqual(set(self.relics(game, 8, 60)), lances)
        game.write(game.unit_address("kesh") + 30, bytes([item("LANCE_SIEGMUND"), 0xFF]))
        self.assertEqual(set(self.relics(game, 8, 60)), {item("LANCE_VIDOFNIR")})
        game.write(game.place("gRun") + 14, bytes([item("LANCE_VIDOFNIR"), 0xFF]))
        self.assertEqual(self.relics(game, 8, 60), [])


class OnScreen(Packs):
    def test_b97_a_pack_shows_what_is_in_it_and_can_be_looked_at(self) -> None:
        game = self.offers()
        packs = game.offered()
        seen = wait_page(game)
        self.assertEqual(all_rows(game), [pack.name for pack in packs])
        self.assertGreater(len(seen.about[0]), 10, "what the pack is about")
        names = seen.about[1].split(", ")
        self.assertEqual(len(names), len(packs[0].things))
        game.screenshot("packs")

        game.press("A", 6)
        inside = wait_page(game, packs[0].name)
        self.assertEqual(inside.row, "Take this pack")
        rows = all_rows(game)
        self.assertEqual([row.split("  ")[0].strip() for row in rows[1:]], names)
        game.press("D", 5)
        looked = wait_page(game)
        self.assertRegex(looked.about[0], "Might|[A-Z]")
        self.assertRegex(" ".join(looked.beside), "Noble|Orsa|Kesh|Anyone")
        game.screenshot("pack_inside")

        game.press("B", 6)
        self.assertEqual(all_rows(game), [pack.name for pack in packs], "nothing is taken yet")

    def test_b97_the_whole_pack_is_handed_out(self) -> None:
        game = self.offers()
        pack = game.offered()[1]
        game.press("D", 5)
        game.press("A", 6)
        pick(game, "Take this pack")
        for _ in pack.things:
            wait_page(game, "Who takes")
            pick(game, "rack")
        wait_past(game, "REWARD")
        self.assertEqual(rack(game), [thing for thing, _ in pack.things])

    def test_b97_picking_a_thing_does_not_take_the_pack(self) -> None:
        game = self.offers()
        name = game.offered()[0].name
        game.press("A", 6)
        wait_page(game, name)
        game.press("D", 5)
        game.press("A", 6)
        self.assertEqual(wait_page(game).title, name)

    def test_b96_a_relic_is_red_and_never_breaks(self) -> None:
        with Offers() as game:
            game.wait(TITLE)
            game.start_run(1, "REWARD", 1, find_stop(1, 1, "PACK"))
            wait_page(game)
            garm = item("AXE_GARM") | 0xFF00
            game.write(game.place("gRest") + 8 + 12, struct.pack("<3H", garm, 0, 0))
            game.write(game.place("gRest") + 45, bytes([RELIC]))
            game.press("U", 5)
            self.assertIn("Garm", wait_page(game).about[1])
            game.screenshot("pack_relic")
            game.press("A", 6)
            game.press("D", 5)
            seen = wait_page(game)
            self.assertIn("5 health", seen.about[1])
            game.screenshot("pack_relic_inside")
            pick(game, "Take this pack")
            pick(game, "Orsa")
            wait_past(game, "REWARD")
            self.assertIn(item("AXE_GARM"), [thing for thing, _ in game.unit("orsa").items])


class Words(unittest.TestCase):
    def test_a_worn_thing_says_so(self) -> None:
        with Offers() as game:
            game.wait(TITLE)
            game.start_run(1, "REWARD", 1, find_stop(1, 1, "PACK"))
            wait_page(game)
            things = [item("SWORD_SILVER") | 4 << 8, item("BEGGARS_BOWL") | 1 << 8, item("DARK_NOSFERATU") | 4 << 8]
            game.write(game.place("gRest") + 8, struct.pack("<3H", *things))
            game.write(game.place("gRest") + 43, bytes([JUNK]))
            game.press("D", 5)
            game.press("U", 5)
            game.screenshot("pack_junk")
            game.press("A", 6)
            rows = all_rows(game)
            self.assertIn("4 of ", rows[1])
            self.assertNotIn(" of ", rows[2])
            game.press("D", 5)
            game.press("D", 5)
            about = wait_page(game).about
            self.assertIn("three uses", about[0])
            self.assertIn("5 harder", about[1])
            game.screenshot("pack_charm")
