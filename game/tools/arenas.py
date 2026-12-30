"""Arenas: arenas/*.toml to the maps, tiles and colors the game loads.

Tiles are cut out of the player's own copy of the game when the hack is built, so no game art is in here. Every
arena gets a tile set with only what it uses. The number of a tile is the same in all of them, so code can lay
one down by name.
"""

import re
import struct
import tomllib
from collections.abc import Iterator
from pathlib import Path

from compiler import Symbol
from rom import Rom, lz77_store, lz77_unpack
from tables import Table, constant

CHAPTER = 148  # bytes in one entry of the game's chapter table
COLORS = 5  # palettes a map can have. Five darker ones for fog follow them
PIECES = 1024  # 8x8 pieces a map can have
TILES = 1024
EVENTS, CHANGES, FIRST_FREE = 1, 2, 3  # places in the game's table of map parts
TITLE_ROOM = 196  # the game centers its titles in this much of the picture
TITLE = 12  # bytes in one entry of its table of titles
KEPT_CHAPTERS = (5, 6, 0x38)  # the game treats these in a special way


def read(paths: list[Path], tables: Table) -> dict[str, Table]:
    arenas = {}
    ids: dict[int, str] = {}
    for path in paths:
        arena = tomllib.loads(path.read_text())
        rows = arena["map"].strip("\n").splitlines()
        if len({len(row) for row in rows}) != 1 or len(rows) < 10 or len(rows[0]) < 15:
            raise SystemExit(f"{path.name}: every row must be as wide, and the map at least 15 by 10")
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
    return {name: i for i, name in enumerate(sorted(tables["tile"]), 1)}


def constants(arenas: dict[str, Table], tables: Table) -> dict[str, int]:
    return {
        **{f"ARENA_{constant(n)}": a["id"] for n, a in arenas.items()},
        # As the map stores them: a tile's number times four
        **{f"TILE_{constant(n)}": i * 4 for n, i in numbering(tables).items()},
    }


def terrain_numbers(decomp: Path) -> dict[str, int]:
    text = (decomp / "include/constants/terrains.h").read_text()
    return {name: int(n, 16) for name, n in re.findall(r"TERRAIN_(\w+)\s*=\s*(0x[0-9A-Fa-f]+)", text)}


class Source:
    """One of the game's tile sets."""

    def __init__(self, rom: Rom, parts: int, entry: Table) -> None:
        def part(number: int) -> int:
            return rom.u32(parts + number * 4)

        self.pieces = lz77_unpack(rom, part(entry["pieces"]))
        if entry.get("more_pieces"):
            self.pieces = self.pieces.ljust(0x4000, b"\0")[:0x4000] + lz77_unpack(rom, part(entry["more_pieces"]))
        self.colors = rom.read(part(entry["colors"]), COLORS * 2 * 32)
        self.tiles = lz77_unpack(rom, part(entry["tiles"]))

    def corners(self, tile: int) -> Iterator[tuple[bytes, bytes, int]]:
        """For each quarter of a tile: its picture, its colors and those in fog, and how it is flipped."""
        for corner in struct.unpack_from("<4H", self.tiles, tile * 8):
            number, colors = corner & 1023, corner >> 12
            assert colors < COLORS
            both = self.colors[colors * 32 :][:32] + self.colors[(colors + COLORS) * 32 :][:32]
            yield self.pieces[number * 32 :][:32].ljust(32, b"\0"), both, corner & 0xC00


def tile_set(
    name: str,
    used: set[str],
    numbers: dict[str, int],
    tables: Table,
    sources: dict[str, Source],
    terrains: dict[str, int],
) -> tuple[bytes, bytes, bytes]:
    """The pieces, the tiles and the colors of an arena."""
    pieces: dict[bytes, int] = {bytes(32): 0}
    colors: dict[bytes, int] = {}
    corners, grounds = bytearray(TILES * 8), bytearray(TILES)
    for tile in sorted(used):
        entry, number = tables["tile"][tile], numbers[tile]
        for i, (picture, both, flip) in enumerate(sources[entry["set"]].corners(entry["tile"])):
            value = pieces.setdefault(picture, len(pieces)) | flip | colors.setdefault(both, len(colors)) << 12
            struct.pack_into("<H", corners, number * 8 + i * 2, value)
        grounds[number] = terrains[entry["terrain"]]
    if len(pieces) > PIECES or len(colors) > COLORS:
        raise SystemExit(f"{name}: too many different tiles. {len(pieces)} pieces and {len(colors)} palettes")
    palettes = [*colors, *[bytes(64)] * (COLORS - len(colors))]
    return (
        b"".join(pieces),
        bytes(corners + grounds),
        b"".join(b[:32] for b in palettes) + b"".join(b[32:] for b in palettes),
    )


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
    sources = {name: Source(rom, parts, entry) for name, entry in tables["set"].items()}
    terrains, numbers = terrain_numbers(decomp), numbering(tables)
    pattern = rom.read(chapters, CHAPTER)

    rom.write_u32(parts + EVENTS * 4, ours["gArenaEvents"])
    rom.write_u32(parts + CHANGES * 4, ours["gArenaChanges"])
    free = FIRST_FREE
    for name, arena in arenas.items():
        used = {tile for row in arena["grid"] for tile in row} | set(arena.get("also", []))
        pieces, tiles, colors = tile_set(name, used, numbers, tables, sources, terrains)
        grid = arena["grid"]
        layout = bytes([len(grid[0]), len(grid)])
        layout += b"".join(struct.pack("<H", numbers[tile] * 4) for row in grid for tile in row)
        places = range(free, free := free + 4)
        assert free < 256
        for place, data in zip(
            places, (lz77_store(pieces), colors, lz77_store(tiles), lz77_store(layout)), strict=True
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
