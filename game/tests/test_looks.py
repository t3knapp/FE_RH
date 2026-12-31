"""How the arenas look, in the real game: B122 to B125. tools/scenes.py paints them, src/arena_looks.c picks the picture
of each tile.

Most tests here compare what the console has on its screen, dot for dot, with what the painter makes of the same state
of the arena. The state is worked out here from the rules' own map and the turn, not asked of the code that is tested.
"""

import hashlib
import struct
import sys
import tomllib
import unittest
from typing import cast

from fighting import Fight
from test_collector import CASES
from test_moving import INSIDE, STUCK, ring

from game import HERE, constant, names, symbol

sys.path.insert(0, str(HERE / "tools"))
import arenas  # noqa: E402
import tables  # noqa: E402

FIGHTS = {
    "colonnade": "first",
    "fire_lanes": "fire_lanes",
    "cistern": "cistern",
    "lions_chain": "lions_chain",
    "sinking_floor": "sinking_floor",
    "trophy_hall": "collector",
    "butchers_yard": "beast_pit",
    "hall_of_mirrors": "twins",
    "big_stage": "favorite",
    "memory_lane": "old_champion",
}
WHOLE = [(x, y) for y in range(10) for x in range(15)]
EDGE = [at for at in WHOLE if at not in INSIDE]
LOUD = 8
WEAPONS = {"sword": 0x03, "lance": 0x16, "axe": 0x20, "bow": 0x2E, "staff": 0x4B, "tome": 0x38}
LIGHTS = [(7, 4), (9, 6), (5, 6), (4, 3), (9, 2), (10, 4)]  # the middle, by turn
Look = tuple[tuple[int, int, int], ...]  # 16 by 16 dots, row by row


def painter(arena: str):
    import scenes

    return scenes.Scene(arena, tomllib.loads((HERE / f"arenas/{arena}.toml").read_text()))


class Looks(unittest.TestCase):
    game: Fight

    def begin(self, arena: str) -> Fight:
        self.arena = arena
        self.game = cast(Fight, Fight.start(FIGHTS[arena]))
        self.addCleanup(self.game.close)
        self.quiet()
        return self.game

    def quiet(self) -> None:
        """Nobody but the noble and one rival, who can't move and won't die."""
        people = {number: name[4:].lower() for name, number in names()["constants"].items() if name.startswith("PID_")}
        rival, *others = [people[unit.person] for unit in self.game.units("red") if unit.alive]
        self.game.remove(*[people[unit.person] for unit in self.game.units("blue") if unit.alive][1:], *others)
        self.game.set_state(rival, "held", STUCK)
        for who, at in (("lord", (4, 4)), (rival, (10, 5))):
            self.game.set(who, max_health=60, health=60)
            self.game.stand(who, at)
        self.roar(0)

    def roar(self, value: int) -> None:
        self.game.write(self.game.place("gCrowd"), bytes([value]))

    def redraw(self) -> None:
        """Whatever changed behind its back is drawn once the turn has passed."""
        self.game.call("Floor_DrawAll")
        self.game.call("RenderBmMap")
        self.game.wait(4)

    def switch_off(self) -> None:
        self.game.power_cycle()
        self.game.leave_title()
        self.game.wait_for_turn()

    # ---------------------------------------------------------------- what the console shows

    def seen(self) -> dict[tuple[int, int], Look]:
        """Every tile of the map as it is on the screen, without whoever stands there."""
        self.game.wait(2)
        control = int.from_bytes(self.game.read(0x0400000E, 2), "little")
        pictures = 0x06000000 + (control >> 2 & 3) * 0x4000
        entries = struct.unpack("<1024H", self.game.read(0x06000000 + (control >> 8 & 31) * 0x800, 2048))
        pieces = b"".join(self.game.read(pictures + i * 0x1000, 0x1000) for i in range(8))
        colors = struct.unpack("<256H", self.game.read(0x05000000, 512))

        def dot(x: int, y: int) -> tuple[int, int, int]:
            entry = entries[y // 8 * 32 + x // 8]
            across, down = (7 - x % 8 if entry & 0x400 else x % 8), (7 - y % 8 if entry & 0x800 else y % 8)
            ink = pieces[(entry & 1023) * 32 + down * 4 + across // 2] >> 4 * (across % 2) & 15
            color = colors[(entry >> 12) * 16 + ink]
            return (color & 31) << 3, (color >> 5 & 31) << 3, (color >> 10 & 31) << 3

        return {(x, y): tuple(dot(x * 16 + i, y * 16 + j) for j in range(16) for i in range(16)) for x, y in WHOLE}

    def tiles(self) -> dict[tuple[int, int], str]:
        """What the rules call each tile."""
        called = {n: name[5:].lower() for name, n in names()["constants"].items() if name.startswith("TILE_")}
        rows = self.game.u32(symbol("gBmMapBaseTiles"))
        lines = [struct.unpack("<15H", self.game.read(self.game.u32(rows + 4 * y), 30)) for y in range(10)]
        return {(x, y): called[lines[y][x]] for x, y in WHOLE}

    def view(self, at: tuple[int, int], tiles: dict[tuple[int, int], str]) -> str:
        """The state of the arena that the picture of this tile depends on, by the rules."""
        x, y = at
        turn = self.game.turn
        gone = sum(tiles[n + 1, n + 1] == "hole" for n in range(3))
        if self.arena == "cistern":
            return "wet" if turn % 4 in (2, 3) else "dry"
        if self.arena == "sinking_floor":
            return f"edge_{gone}"
        if self.arena == "memory_lane":
            return "pillars" if turn < 3 else "fire" if turn < 5 else f"edge_{gone}"
        if self.arena == "big_stage":
            cx, cy = LIGHTS[(turn - 1) % len(LIGHTS)]
            if abs(x - cx) > 1 or abs(y - cy) > 1:
                return "dark"
            return "lit" if x == cx or y == cy else f"lit_{'n' if y < cy else 's'}{'w' if x < cx else 'e'}"
        if tiles[at] == "case_full":
            data = self.game.read(self.game.place("gCollector") + 8, CASES * 8)
            item = next(data[i] for i in range(0, CASES * 8, 8) if (data[i + 2], data[i + 3]) == at)
            return next(kind for kind, number in WEAPONS.items() if number == item)
        return "plain"

    def assert_painted(self, state: str = "") -> dict[tuple[int, int], Look]:
        """All that is on the screen is ours, and is the picture of what the rules say is there."""
        scene, tiles, seen = painter(self.arena), self.tiles(), self.seen()
        wrong = [
            (at, tiles[at], self.view(at, tiles))
            for at in WHOLE
            if seen[at] != tuple(scene.tile(self.view(at, tiles), tiles[at], *at))
        ]
        if wrong:
            self.game.screenshot(f"wrong_{self.arena}")
        self.assertEqual(wrong, [], state)
        return seen


class Regular(Looks):
    def test_b122_the_colonnade_and_b124_what_falls_there(self) -> None:
        self.begin("colonnade")
        self.game.screenshot("look_colonnade")
        before = self.assert_painted()
        for y, bits in ((3, 0b0000_0100_0000), (5, 0b1000)):  # a pillar leans, and a tile has stripes
            self.game.write(self.game.place("gMarkedRows") + 4 * y, bits.to_bytes(4, "little"))
        self.game.call("Floor_Breaks", 2, 2)
        self.redraw()
        after = self.assert_painted("stripes and rubble")
        self.assertEqual({at for at in WHOLE if before[at] != after[at]}, {(6, 3), (3, 5), (2, 2)})

    def test_b122_the_top_row_is_right_after_a_help_line_moved_the_map(self) -> None:
        """With a line of help below, the map moves up a row for a cursor near the edge, and then back."""
        self.arena = "colonnade"
        self.game = cast(Fight, Fight.start("first"))
        self.addCleanup(self.game.close)
        self.game.stand("wick", (3, 7))
        self.game.walk("wick", 3, 8)
        self.game.choose("Trap")
        self.game.wait(20)
        self.game.choose("Snare")
        self.game.wait(40)
        self.assertEqual(self.camera(), (0, 16))
        self.game.press("B", 60)
        self.assertEqual(self.camera(), (0, 0))
        self.assert_painted("back again")

    def camera(self) -> tuple[int, int]:
        x, y = struct.unpack("<2h", self.game.read(symbol("gBmSt") + 0x0C, 4))
        return x, y

    def test_b123_the_fire_lanes(self) -> None:
        self.begin("fire_lanes")
        for turn in range(1, 4):
            self.game.screenshot(f"look_fire_lanes_{turn}")
            self.assert_painted(f"turn {turn}")
            self.game.end_turn()

    def test_b123_the_lanes_are_aflame_when_they_burn(self) -> None:
        self.begin("fire_lanes")
        self.game.point(2, 7)
        self.game.press("A", 40)
        self.game.choose("End")
        for _ in range(400):
            tiles = self.tiles()
            if tiles[5, 1] == "lane_1_fire":
                self.game.wait(20)  # one picture fades into the other
                self.game.screenshot("look_fire_lanes_aflame")
                self.assert_painted("aflame")
                return
            self.game.wait(1)
        self.fail("nothing burned")

    def test_b123_the_cistern_fills_and_drains(self) -> None:
        self.begin("cistern")
        looks = []
        for turn in range(1, 5):
            self.game.screenshot(f"look_cistern_{turn}")
            looks.append(self.assert_painted(f"turn {turn}"))
            self.game.end_turn()
        self.assertNotEqual(looks[0][7, 0], looks[1][7, 0], "the spout runs only while there is water")
        self.assertEqual(looks[0][7, 0], looks[3][7, 0])

    def test_b123_the_water_is_there_after_switching_off(self) -> None:
        self.begin("cistern")
        self.game.end_turn()
        before = self.assert_painted()
        self.switch_off()
        self.assertEqual(self.assert_painted("after switching off"), before)

    def test_b122_the_lions_chain(self) -> None:
        self.begin("lions_chain")
        self.game.screenshot("look_lions_chain")
        self.assert_painted()

    def test_b123_the_rings_fall_into_the_pit(self) -> None:
        self.begin("sinking_floor")
        looks = []
        for turn in range(1, 7):
            self.game.screenshot(f"look_sinking_floor_{turn}")
            looks.append(self.assert_painted(f"turn {turn}"))
            self.assertEqual(
                {at for at in INSIDE if self.tiles()[at] == "hole"},
                set().union(*(ring(n) for n, after in enumerate((2, 3, 5)) if turn > after)),
            )
            self.game.end_turn()
        self.assertNotEqual(looks[3][4, 1], looks[2][4, 1], "with more gone below, the cliff is another")


class Bosses(Looks):
    def test_b123_the_cases_show_what_they_hold(self) -> None:
        self.begin("trophy_hall")
        self.game.screenshot("look_trophy_hall")
        looks = [self.assert_painted("empty")]
        places = [at for at in WHOLE if self.tiles()[at] == "case"]
        for few in (list(WEAPONS)[:5], list(WEAPONS)[1:]):
            for i, kind in enumerate(few):
                place = self.game.place("gCollector") + 8 + i * 8
                self.game.write(place, bytes([WEAPONS[kind], 20]))
            for x, y in places:
                rows = self.game.u32(symbol("gBmMapBaseTiles"))
                full = constant("TILE_CASE_FULL").to_bytes(2, "little")
                self.game.write(self.game.u32(rows + 4 * y) + 2 * x, full)
            self.redraw()
            self.game.screenshot(f"look_trophy_hall_{few[0]}")
            looks.append(self.assert_painted(few[0]))
        for x, y in places:
            self.assertEqual(len({look[x, y] for look in looks}), 3, "each kind of weapon looks its own")
        x, y = places[1]
        self.game.write(self.game.place("gCollector") + 8 + 8 + 6, b"\1")
        self.game.call("Floor_Breaks", x, y)
        self.game.call("Floor_Breaks", 7, 5)
        self.redraw()
        self.game.screenshot("look_trophy_hall_smashed")
        smashed = self.assert_painted("smashed")
        self.assertNotEqual(smashed[x, y], smashed[7, 5], "broken glass isn't broken stone")

    def test_b123_the_gates_rattle_and_the_meat_drops(self) -> None:
        self.begin("butchers_yard")
        self.game.screenshot("look_butchers_yard")
        before = self.assert_painted()
        self.game.end_turn()
        self.game.screenshot("look_butchers_yard_rattles")
        after = self.assert_painted("two gates rattle")
        self.assertEqual({at for at in WHOLE if before[at] != after[at]}, {(7, 1), (7, 8)})
        rows = self.game.u32(symbol("gBmMapBaseTiles"))
        self.game.write(self.game.u32(rows + 4 * 2) + 2 * 5, constant("TILE_BAIT").to_bytes(2, "little"))
        self.game.call("RenderBmMap")
        self.game.screenshot("look_butchers_yard_bait")
        self.assertNotEqual(self.assert_painted("bait")[5, 2], before[5, 2])

    def test_b122_the_hall_of_mirrors(self) -> None:
        self.begin("hall_of_mirrors")
        self.game.screenshot("look_hall_of_mirrors")
        self.assert_painted()

    def test_b123_the_light_wanders_over_the_big_stage(self) -> None:
        self.begin("big_stage")
        self.game.call("Floor_Breaks", 9, 6)
        self.redraw()
        for turn in range(1, 7):
            self.game.screenshot(f"look_big_stage_{turn}")
            self.assert_painted(f"turn {turn}")
            self.game.end_turn()

    def test_b123_memory_lane_is_three_arenas(self) -> None:
        self.begin("memory_lane")
        for turn in range(1, 10):
            self.game.screenshot(f"look_memory_lane_{turn}")
            self.assert_painted(f"turn {turn}")
            if turn == 4:
                self.switch_off()
                self.assert_painted("after switching off")
            self.game.end_turn()


def apart(a: tuple[int, int, int], b: tuple[int, int, int]) -> bool:
    """Two colors that nobody takes for the same."""
    return sum(abs(p - q) for p, q in zip(a, b, strict=True)) >= 90


def differ(a: Look, b: Look) -> int:
    """How many of the 256 dots nobody takes for the same."""
    return sum(apart(p, q) for p, q in zip(a, b, strict=True))


def fiery(look: Look) -> int:
    return sum(red >= 180 and red - blue >= 100 and red - green >= 60 for red, green, blue in look)


class Drawings(unittest.TestCase):
    """The painter itself. The tests above show that the game has its pictures in the right places, and these that there
    is something to see on them.
    """

    def test_b122_things_stand_out_from_the_floor(self) -> None:
        for arena, view, things in (
            ("colonnade", "plain", ["pillar", "rubble"]),
            ("fire_lanes", "plain", ["lane_1", "lane_2"]),
            ("cistern", "dry", ["low"]),
            ("lions_chain", "plain", ["lion", "winch"]),
            ("sinking_floor", "edge_1", ["hole"]),
            ("trophy_hall", "plain", ["case", "pillar", "rubble"]),
            ("butchers_yard", "plain", ["gate", "gate_rattles", "meat", "bait"]),
            ("hall_of_mirrors", "plain", ["mirror_1", "mirror_2"]),
            ("big_stage", "dark", ["statue", "rubble"]),
            ("memory_lane", "pillars", ["pillar", "rubble"]),
            ("memory_lane", "fire", ["lane_1", "lane_2"]),
            ("memory_lane", "edge_1", ["hole"]),
        ):
            scene = painter(arena)
            looks = dict(scene.all_tiles())
            bare = [look for (v, tile, _, _), look in looks.items() if (v, tile) == (view, "sand")]
            for thing in things:
                spots = [(x, y) for v, tile, x, y in looks if (v, tile) == (view, thing)]
                self.assertTrue(spots, (arena, thing))
                for x, y in spots:
                    with self.subTest(arena=arena, thing=thing, at=(x, y)):
                        self.assertGreaterEqual(min(differ(looks[view, thing, x, y], sand) for sand in bare), 40)

    def test_b122_the_two_pairs_of_mirrors_have_other_frames(self) -> None:
        scene = painter("hall_of_mirrors")
        for (view, tile, x, y), look in scene.all_tiles():
            if tile == "mirror_1":
                self.assertGreaterEqual(differ(look, scene.tile(view, "mirror_2", x, y)), 20)

    def test_b123_a_lane_that_burns_is_full_of_flames(self) -> None:
        for arena in ("fire_lanes", "memory_lane"):
            for (view, tile, x, y), look in painter(arena).all_tiles():
                if tile.endswith("_fire"):
                    with self.subTest(arena=arena, tile=tile, at=(x, y)):
                        idle = painter(arena).tile(view, tile.removesuffix("_fire"), x, y)
                        self.assertGreaterEqual(differ(look, idle), 60)
                        self.assertGreaterEqual(fiery(look), fiery(idle) + 20)

    def test_b123_water_is_blue_and_dry_ground_is_not(self) -> None:
        scene = painter("cistern")
        for (_, tile, x, y), look in scene.all_tiles():
            if tile in ("low", "water"):
                with self.subTest(tile=tile, at=(x, y)):
                    blue = sum(b > r for r, _, b in look)
                    self.assertGreaterEqual(blue, 128) if tile == "water" else self.assertLess(blue, 64)
                    if tile == "water":
                        self.assertGreaterEqual(differ(look, scene.tile("dry", "low", x, y)), 128)

    def test_b123_the_light_is_brighter_than_the_dark(self) -> None:
        scene = painter("big_stage")
        for (view, tile, x, y), look in scene.all_tiles():
            if tile == "sand_lit" and view == "lit":
                with self.subTest(at=(x, y)):
                    dark = scene.tile("dark", "sand", x, y)
                    self.assertGreaterEqual(differ(look, dark), 200)
                    self.assertGreater(sum(map(sum, look)), sum(map(sum, dark)) + 256 * 90)

    def test_b123_each_case_shows_its_own_kind_of_weapon(self) -> None:
        import sprites

        scene = painter("trophy_hall")
        x, y = next((x, y) for _, tile, x, y in dict(scene.all_tiles()) if tile == "case")
        empty = scene.tile("plain", "case", x, y)
        shapes = {
            kind: {i for i, letter in enumerate("".join(rows.split())) if letter != "."}
            for kind, rows in sprites.ARMS.items()
        }
        self.assertEqual({*shapes}, {*WEAPONS})
        for kind in WEAPONS:
            look = scene.tile(kind, "case_full", x, y)
            changed = {i for i in range(256) if look[i] != empty[i]}
            best = min(shapes, key=lambda other: len(changed ^ shapes[other]))
            self.assertGreaterEqual(len(changed), 12, kind)
            self.assertEqual(best, kind)
        red = {
            kind: sum(r > 2 * b and r > 2 * g for r, g, b in scene.tile(kind, "case_full", x, y)) for kind in WEAPONS
        }
        self.assertEqual(max(red, key=lambda kind: red[kind]), "tome", "the book is red")


class Traps(unittest.TestCase):
    """B124, on the pictures themselves: every tile that a mark, a trap or rubble can be on."""

    def test_b124_marks_traps_and_rubble_stand_out(self) -> None:
        classes = HERE.parent / "docs/arena/classes/data/classes.json"
        table = tables.read(sorted((HERE / "tables").glob("*.toml")), classes)
        for name, arena in arenas.read(sorted((HERE / "arenas").glob("*.toml")), table).items():
            scene = painter(name)
            for (view, tile, x, y), look in scene.all_tiles():
                for what in ("marked", "snare", "spikes", "rubble"):
                    if what not in tile.split("_"):
                        continue
                    if what == "rubble":
                        bare = tile.replace("rubble", "sand")
                    else:
                        bare = "_".join(part for part in tile.split("_") if part != what)
                    without = scene.tile(view, bare, x, y)
                    changed = differ(look, without)
                    with self.subTest(arena=name, view=view, tile=tile, at=(x, y)):
                        self.assertGreaterEqual(changed, 20)
            self.assertLessEqual({*arena.get("also", [])}, {tile for (_, tile, _, _), _ in scene.all_tiles()})


class Crowd(Looks):
    def looks(self, frames: int = 90) -> list[dict[tuple[int, int], Look]]:
        found = []
        for _ in range(frames // 9):
            self.game.wait(7)
            seen = self.seen()
            if seen not in found:
                found.append(seen)
        return found

    def test_b125_the_crowd_jumps_while_the_roar_is_8_or_more(self) -> None:
        self.begin("colonnade")
        self.roar(LOUD - 1)
        still = self.looks()
        self.assertEqual(len(still), 1)
        for loud in (LOUD, 10):
            self.roar(loud)
            jumping = self.looks()
            self.assertGreater(len(jumping), 1)
            self.game.screenshot(f"look_crowd_{loud}")
            moved = {at for seen in jumping for at in WHOLE if seen[at] != still[0][at]}
            self.assertGreater(len(moved), 30, "nearly all of the stands")
            self.assertLessEqual(moved, {*EDGE}, "the sand stays as it is")
        self.roar(LOUD - 1)
        self.game.wait(40)
        self.assertEqual(self.looks(), still, "they sit down again")

    def test_b125_in_every_arena(self) -> None:
        for arena in FIGHTS:
            with self.subTest(arena):
                self.begin(arena)
                self.roar(LOUD)
                self.assertGreater(len(self.looks(45)), 1)

    def test_b125_a_battle_screen_shows_the_stands_whole(self) -> None:
        """The map stays around it. Whatever the crowd does meanwhile, it is a picture that the map has too."""
        game = self.begin("colonnade")
        shown = game.read(symbol("gPlaySt") + 0x42, 1)[0]
        game.write(symbol("gPlaySt") + 0x42, bytes([shown & ~6]))  # with battle animations
        self.roar(LOUD)
        game.stand("lord", (9, 5))
        game.aim("lord", (9, 5), "captain")
        game.dice("hit")
        on_map = set()
        for _ in range(90):
            game.wait(1)
            on_map.add(self.backdrop())
        self.assertGreater(len(on_map), 1)
        game.press("A", 45)
        self.assertTrue(game.find_proc("gProc_ekrBattle"))
        for _ in range(40):
            game.wait(3)
            self.assertIn(self.backdrop(), on_map)
        game.screenshot("look_crowd_battle")

    def backdrop(self) -> str:
        return hashlib.sha1(self.game.read(0x06008000, 0x1800)).hexdigest()


class Room(unittest.TestCase):
    def test_an_arena_that_needs_too_much_stops_the_build(self) -> None:
        dots = [tuple((8 * (i * j % 32), 8 * (j % 32), 8 * i) for j in range(256)) for i in range(32)]
        with self.assertRaises(SystemExit):
            arenas.tile_set("too_colorful", {i + 1: (cast(Look, look),) for i, look in enumerate(dots)}, {})


if __name__ == "__main__":
    unittest.main()
