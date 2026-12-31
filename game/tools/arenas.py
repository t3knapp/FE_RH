"""Arenas: arenas/*.toml to the maps, tiles and colors the game loads.

scenes.py paints them, so no game art is in here. The rules lay a tile down by name, and its number is the same in all
arenas. Behind those numbers come the looks: each arena has its own, one for every different picture that scenes.py
makes of a tile. src/arena_looks.c swaps a tile for its look when the game draws it, by the tables that write_looks
makes.
"""

import random
import re
import struct
import tomllib
from dataclasses import dataclass
from pathlib import Path

from compiler import Symbol
from rom import Rom, lz77_store, plain_store
from scenes import FRAMES, HIGH, WIDE, Look, Scene
from sprites import Color
from tables import Table, constant

CHAPTER = 148  # bytes in one entry of the game's chapter table
INKS = 15  # colors in a palette, beside the one that is never seen
COLORS = 5  # palettes a map can have. Five darker ones for fog follow them
PIECES = 1024  # 8x8 pieces a map can have
TILES = 1024
NAMED = 256  # of those, how many the rules can have names for
EVENTS, CHANGES, FIRST_FREE = 1, 2, 3  # places in the game's table of map parts
TITLE_ROOM = 196  # the game centers its titles in this much of the picture
LOOKS_ENTRY = 4 * (3 + FRAMES)  # bytes in one entry of gArenaLooks, src/arena_looks.c
TITLE = 12  # bytes in one entry of its table of titles
KEPT_CHAPTERS = (5, 6, 0x38)  # the game treats these in a special way


def read(paths: list[Path], tables: Table) -> dict[str, Table]:
    arenas = {}
    ids: dict[int, str] = {}
    for path in paths:
        arena = tomllib.loads(path.read_text())
        rows = arena["map"].strip("\n").splitlines()
        if len(rows) != HIGH or {len(row) for row in rows} != {WIDE}:
            raise SystemExit(f"{path.name}: scenes.py paints maps of {WIDE} by {HIGH}")
        for key in {k for row in rows for k in row} - arena["key"].keys():
            raise SystemExit(f"{path.name}: the key doesn't say what {key!r} is")
        for tile in (*arena["key"].values(), *arena.get("also", [])):
            if tile not in tables["tile"]:
                raise SystemExit(f"{path.name}: there is no tile called {tile}")
        if arena["id"] in KEPT_CHAPTERS or ids.setdefault(arena["id"], path.name) != path.name:
            raise SystemExit(f"{path.name}: id {arena['id']} is taken")
        arena["grid"] = [[arena["key"][k] for k in row] for row in rows]
        spots = [tuple(spot) for side in arena["starts"].values() for spot in side]
        if len(set(spots)) != len(spots) or any(not (0 <= x < len(rows[0]) and 0 <= y < len(rows)) for x, y in spots):
            raise SystemExit(f"{path.name}: two starts on one spot, or one off the map")
        arenas[path.stem] = arena
    return arenas


def numbering(tables: Table) -> dict[str, int]:
    """Tile 0 stays empty."""
    assert len(tables["tile"]) < NAMED
    return {name: i for i, name in enumerate(sorted(tables["tile"]), 1)}


def constants(arenas: dict[str, Table], tables: Table) -> dict[str, int]:
    return {
        **{f"ARENA_{constant(n)}": a["id"] for n, a in arenas.items()},
        # As the map stores them: a tile's number times four
        **{f"TILE_{constant(n)}": i * 4 for n, i in numbering(tables).items()},
        **{
            f"VIEW_{constant(name)}_{constant(view)}": i
            for name, arena in arenas.items()
            for i, view in enumerate(Scene(name, arena).views)
        },
    }


def terrain_numbers(decomp: Path) -> dict[str, int]:
    text = (decomp / "include/constants/terrains.h").read_text()
    return {name: int(n, 16) for name, n in re.findall(r"TERRAIN_(\w+)\s*=\s*(0x[0-9A-Fa-f]+)", text)}


def quarters(look: Look) -> list[Look]:
    """The four pieces of a tile, in the order of the game."""
    return [
        tuple(dot for y in range(8) for dot in look[(top + y) * 16 + left :][:8]) for top in (0, 8) for left in (0, 8)
    ]


def pack(groups: list[frozenset[Color]]) -> list[list[Color]]:
    """Few palettes that have every group of colors together in one. Their first color is never seen."""
    r = random.Random(1)
    best: list[set[Color]] = []
    for attempt in range(200):
        order = sorted(groups, key=lambda group: (-len(group), sorted(group) if attempt == 0 else r.random()))
        palettes: list[set[Color]] = []
        for group in order:
            fits = [p for p in palettes if len(p | group) <= INKS]
            if fits:
                max(fits, key=lambda p: len(group & p)).update(group)
            else:
                palettes.append({*group})
        if not best or len(palettes) < len(best):
            best = palettes
        if len(best) <= COLORS:
            break
    return [sorted(palette) for palette in best]


def tile_set(
    name: str, looks: dict[int, tuple[Look, ...]], grounds: dict[int, int]
) -> tuple[list[bytes], bytes, bytes]:
    """The pieces, the tiles and the colors of an arena. looks: by the number of the tile, one look for each frame of
    the crowd, or only one if it never moves. Pieces that move come first, right after the empty one. For the second
    frame and those after it the pieces are only the ones that move."""
    moving = {number: [*zip(*(quarters(frame) for frame in frames), strict=True)] for number, frames in looks.items()}
    groups = {frozenset(dot for picture in piece for dot in picture) for tile in moving.values() for piece in tile}
    if any(len(group) > INKS for group in groups):
        raise SystemExit(f"{name}: there are more than {INKS} colors in 8 by 8 dots")
    palettes = pack([*groups])
    home = {group: next(n for n, p in enumerate(palettes) if group <= {*p}) for group in groups}
    places = [{ink: i for i, ink in enumerate(palette, 1)} for palette in palettes]

    def store(piece: tuple[Look, ...]) -> tuple[tuple[bytes, ...], int]:
        number = home[frozenset(dot for picture in piece for dot in picture)]
        inks = [[places[number][dot] for dot in picture] for picture in piece]
        pictures = tuple(bytes(a | b << 4 for a, b in zip(i[::2], i[1::2], strict=True)) for i in inks)
        return (pictures if len({*pictures}) > 1 else pictures[:1]), number

    stored = {number: [store(piece) for piece in tile] for number, tile in moving.items()}
    different = {pictures: None for tile in stored.values() for pictures, _ in tile}
    order = sorted(different, key=lambda pictures: len(pictures) == 1)
    pieces = {pictures: i for i, pictures in enumerate(order, 1)}
    if len(pieces) >= PIECES or len(palettes) > COLORS or max(looks) >= TILES:
        raise SystemExit(
            f"{name}: too many different tiles. {len(pieces)} pieces, {len(palettes)} palettes and {max(looks)} tiles"
        )
    corners = bytearray(TILES * 8)
    for number, tile in stored.items():
        struct.pack_into("<4H", corners, number * 8, *(pieces[pictures] | palette << 12 for pictures, palette in tile))
    ground = bytes(grounds.get(number, 0) for number in range(TILES))
    frames = [bytes(32) + b"".join(pictures[0] for pictures in order)]
    jumpers = [pictures for pictures in order if len(pictures) > 1]
    frames += [b"".join(pictures[frame] for pictures in jumpers) for frame in range(1, FRAMES)]
    return frames, bytes(corners) + ground, color_table(palettes)


def color_table(palettes: list[list[Color]]) -> bytes:
    """And the same again, darker, for fog."""
    table = b""
    for share in (4, 3):
        for palette in [*palettes, *[[]] * (COLORS - len(palettes))]:
            inks = [sum((part >> 3) * share // 4 << 5 * i for i, part in enumerate(ink)) for ink in palette]
            table += struct.pack("<16H", *([0, *inks] + [0] * 16)[:16])
    return table


@dataclass
class Painted:
    looks: dict[int, tuple[Look, ...]]  # by the number of the tile
    columns: bytes  # by the number that the rules use: which column of planes, from 1, or 0
    planes: list[tuple[int, ...] | None]  # for each view, for each column: what to draw at each spot, or 0


def paint(name: str, arena: Table, numbers: dict[str, int]) -> Painted:
    """All looks of an arena, and where each belongs."""
    scene = Scene(name, arena)
    found: dict[tuple[Look, ...], int] = {}
    planes: dict[tuple[str, str], list[int]] = {}
    looks: dict[int, tuple[Look, ...]] = {}
    for (view, tile, x, y), look in scene.all_tiles():
        frames = tuple(scene.tile(view, tile, x, y, frame) for frame in range(FRAMES))
        frames = frames if len({*frames}) > 1 else (look,)
        number = found.setdefault(frames, len(numbers) + 1 + len(found))
        planes.setdefault((view, tile), [0] * WIDE * HIGH)[y * WIDE + x] = number * 4
        looks[number] = frames
        looks.setdefault(numbers[tile], frames)  # for where nobody expects it
    missing = {*scene.names} - {tile for _, tile in planes}
    if missing:
        raise SystemExit(f"{name}: scenes.py has no picture of {', '.join(sorted(missing))}")
    columns = bytearray(NAMED)
    for i, tile in enumerate(scene.names, 1):
        columns[numbers[tile]] = i
    every = [(view, tile) for view in scene.views for tile in scene.names]
    return Painted(looks, bytes(columns), [tuple(planes[key]) if key in planes else None for key in every])


def write_looks(rom: Rom, at: int, painted: Painted, frames: list[bytes]) -> None:
    """One entry of gArenaLooks, in src/arena_looks.c."""
    stored: dict[tuple[int, ...], int] = {}
    pointers = []
    for plane in painted.planes:
        if plane and plane not in stored:
            stored[plane] = rom.append(struct.pack(f"<{len(plane)}H", *plane))
        pointers.append(stored[plane] if plane else 0)
    still = frames[0][32:][: len(frames[1])]
    crowd = [rom.append(frame) for frame in (still, *frames[1:])]
    columns, planes = rom.append(painted.columns), rom.append(struct.pack(f"<{len(pointers)}I", *pointers))
    rom.write(at, struct.pack(f"<2I{FRAMES}I2H", columns, planes, *crowd, len(still), max(painted.columns)))


def write_grounds(rom: Rom, symbols: dict[str, Symbol], tables: Table, terrains: dict[str, int]) -> None:
    """What a kind of ground costs to cross, and how well it covers. Whoever flies has tables of their own."""
    for name, entry in tables["terrain"].items():
        for table, symbol in symbols.items():
            at = symbol.address + terrains[name]
            if table.startswith("TerrainTable_MovCost_") and "Fly" not in table and "cost" in entry:
                rom.write(at, bytes([entry["cost"]]))
            elif table in ("TerrainTable_Def_Common", "TerrainTable_Res_Common") and "defense" in entry:
                rom.write(at, bytes([entry["defense"]]))
            elif table == "TerrainTable_Avo_Common" and "avoid" in entry:
                rom.write(at, bytes([entry["avoid"]]))


def title(rom: Rom, symbols: dict[str, Symbol], text: bytes) -> bytes:
    """A chapter title, which the game keeps as a picture of 256 by 16. Ours are written in the game's text font."""
    glyphs, inks = symbols["TextGlyphs_System"].address, (0, 5, 1, 6)  # which title color each font color becomes
    rows: list[list[int]] = [[] for _ in range(16)]
    for letter in text.rstrip(b"\0"):
        glyph = rom.u32(glyphs + letter * 4)
        for y, row in enumerate(rows):
            line = rom.u32(glyph + 8 + y * 4)
            row += [inks[line >> 2 * x & 3] for x in range(rom.read(glyph + 5, 1)[0])]
    left = max(0, (TITLE_ROOM - len(rows[0])) // 2)
    rows = [([0] * left + row + [0] * 256)[:256] for row in rows]
    return bytes(
        rows[top + y][left + x] | rows[top + y][left + x + 1] << 4
        for top in (0, 8)
        for left in range(0, 256, 8)
        for y in range(8)
        for x in range(0, 8, 2)
    )


def write(
    rom: Rom,
    symbols: dict[str, Symbol],
    ours: dict[str, int],
    arenas: dict[str, Table],
    tables: Table,
    message: dict[str, int],
    text: dict[str, bytes],
    decomp: Path,
) -> None:
    """Each arena takes the place of an original chapter, and brings its own map parts."""
    parts, chapters = symbols["gChapterDataAssetTable"].address, symbols["gChapterDataTable"].address
    terrains, numbers = terrain_numbers(decomp), numbering(tables)
    pattern = rom.read(chapters, CHAPTER)
    write_grounds(rom, symbols, tables, terrains)

    rom.write_u32(parts + EVENTS * 4, ours["gArenaEvents"])
    rom.write_u32(parts + CHANGES * 4, ours["gArenaChanges"])
    free = FIRST_FREE
    for name, arena in arenas.items():
        painted = paint(name, arena, numbers)
        grounds = {number: terrains[tables["tile"][tile]["terrain"]] for tile, number in numbers.items()}
        frames, tiles, colors = tile_set(name, painted.looks, grounds)
        write_looks(rom, ours["gArenaLooks"] + arena["id"] * LOOKS_ENTRY, painted, frames)
        grid = arena["grid"]
        layout = bytes([len(grid[0]), len(grid)])
        layout += b"".join(struct.pack("<H", numbers[tile] * 4) for row in grid for tile in row)
        places = range(free, free := free + 4)
        assert free < 256
        for place, data in zip(
            places, (plain_store(frames[0]), colors, plain_store(tiles), lz77_store(layout)), strict=True
        ):
            rom.write_u32(parts + place * 4, rom.append(data))

        at = chapters + arena["id"] * CHAPTER
        rom.write(at, pattern)
        rom.write(at + 4, bytes([places[0], 0, places[1], places[2], places[3], 0, 0, CHANGES]))
        rom.write(at + 0x0C, bytes([0, 0, arena["id"], arena["id"]]))  # no fog, no screen to pick a team, the title
        picture = rom.append(lz77_store(title(rom, symbols, text[arena["title"]])))
        rom.write_u32(symbols["chap_title_data"].address + arena["id"] * TITLE, picture)
        rom.write(at + 0x10, bytes([0, 0, 0, arena["backdrop"]]))
        rom.write(at + 0x70, struct.pack("<HHB", *[message[arena["title"]]] * 2, EVENTS))
        rom.write(at + 0x88, struct.pack("<HHBBB", message["GOAL_LONG"], message["GOAL"], 0, 0, 0))
