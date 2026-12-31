"""New figures for the map: the community's small pictures, beside the original's.

tables/looks.toml says which class has one. A picture is <name>_stand.png and <name>_walk.png, in map/figures.zip of the
folder for --art. Name is the class and "man" or "woman", if the table doesn't say otherwise. Without them the class
keeps the original's. src/figures.c says who wears which.

Standing, it is three pictures in a column. Walking, it is 15 of 32 by 32: four to the side, four down, four up, and
three of someone who was picked. How the game moves through those is the original's, from the class that wears it. Every
picture has the colors of the original's figures, so a side can lend its own.
"""

import struct
import zipfile
from pathlib import Path
from typing import Any, NamedTuple

import faces
import portraits
import tables
from compiler import Symbol
from rom import Rom, lz77_store

ICONS, MOST_ICONS = 107, 128  # standing pictures in the game's table, and as many as it can count
ICON = 8  # bytes for each
ICON_CODE = (0x08026600, 0x08028200)  # the only code that reads that table
CODE_ICONS = {0, 0x58, 0x59, 0x5A, 0x5B, 0x66}  # the ones that code asks for by number
CLASS_ICON = 6  # where a class says which is its own
SHAPES = {(16, 48): 0, (16, 96): 1, (32, 96): 2}  # as the game numbers them: 16 by 16, 16 by 32, 32 by 32
WALK_WIDE, WALK_HIGH = 32, (480, 488)  # the longer ones have a few loose tiles behind
WALK_BYTES = 32 * 256  # a motion can ask for loose tiles that a picture doesn't have. Those are empty
PICKED, PICKED_BYTES = 12 * 512, 512  # where the three pictures of someone who was picked begin, and bytes for each
WHO = ("man", "woman")


class Figure(NamedTuple):
    name: str
    motion: int  # the class of the original's whose steps it takes
    art: Path
    last_first: bool = False  # the artist drew the three of someone who was picked the other way round


class Standing(NamedTuple):
    shape: int
    tiles: bytes


def worn(look: dict[str, Any], who: str, second: str) -> tuple[str, str]:
    """What anyone of a class wears, and what one of ours with a second class does. "" for the original's"""
    return look.get(f"{who}_first", second if look.get("always") else ""), second


def _named(tables: dict[str, Any]) -> list[tuple[str, str, int]]:
    """Class, name and motion of every figure that the table asks for, whether there is a picture or not. Four for each
    class: a man's two and a woman's two"""
    found = []
    for job, look in tables["look"].items():
        for who in WHO:
            motion = (who == "woman" and look.get("her")) or tables["class"][job]["slot"]
            names = worn(look, who, look.get(who, f"{job.lower().replace(' ', '_')}_{who}"))
            found += [(job, name, motion) for name in names]
    return found


def read(tables: dict[str, Any], art: Path | None) -> list[Figure]:
    pictures = art / "map/figures.zip" if art else None
    if pictures is None or not pictures.exists():
        return []
    with zipfile.ZipFile(pictures) as archive:
        there = set(archive.namelist())
    found: dict[str, Figure] = {}
    for job, name, motion in _named(tables):
        if {f"{name}_stand.png", f"{name}_walk.png"} <= there:
            turned = tables["look"][job].get("last_first", [])
            found.setdefault(name, Figure(name, motion, pictures, turned is True or name in turned))
    return list(found.values())


def _rows(figure: Figure, kind: str, colors: list[int]) -> portraits.Rows:
    path = zipfile.Path(figure.art, f"{figure.name}_{kind}.png")
    dots = [
        [portraits.screen_color(*dot) if dot else colors[0] for dot in row] for row in portraits.read_png(path, None)
    ]
    if not {dot for row in dots for dot in row} <= set(colors):
        raise SystemExit(f"{figure.name}_{kind}: it has a color that the figures of the original don't have")
    return [[colors.index(dot) for dot in row] for row in dots]


def standing(figure: Figure, colors: list[int]) -> Standing:
    rows = _rows(figure, "stand", colors)
    size = len(rows[0]), len(rows)
    if size not in SHAPES:
        raise SystemExit(f"{figure.name}_stand: {size[0]} by {size[1]} dots is no size of a figure")
    return Standing(SHAPES[size], faces.tiles(rows))


def walking(figure: Figure, colors: list[int]) -> bytes:
    rows = _rows(figure, "walk", colors)
    if len(rows[0]) != WALK_WIDE or len(rows) not in WALK_HIGH:
        raise SystemExit(f"{figure.name}_walk: it needs {WALK_WIDE} by {WALK_HIGH[0]} dots")
    tiles = faces.tiles(rows).ljust(WALK_BYTES, b"\0")
    if not figure.last_first:
        return tiles
    one, two, three = (tiles[PICKED + i * PICKED_BYTES :][:PICKED_BYTES] for i in range(3))
    return tiles[:PICKED] + three + two + one + tiles[PICKED + 3 * PICKED_BYTES :]


def code(numbers: dict[str, Any], found: list[Figure]) -> str:
    """Who wears what, as C. write() fills in the rest, once the game's own tables can be read"""
    place = {figure.name: i for i, figure in enumerate(found, 1)}
    figures = [place.get(name, 0) for _, name, _ in _named(numbers)]
    lines = ["/* Written by build.py from tables/. Do not edit. */", '#include "figures.h"', ""]
    lines += ["CONST_DATA struct Look gLooks[] = {"]
    for i, (job, look) in enumerate(numbers["look"].items()):
        two = [
            f"{{ {first}, {second or first} }}" for first, second in (figures[4 * i :][:2], figures[4 * i + 2 :][:2])
        ]
        lines.append(f"    {{ JOB_{tables.constant(job)}, {look.get('her', 0)}, {{ {', '.join(two)} }} }},")
    women = [f"PID_{tables.constant(name)}, " for name, person in numbers["person"].items() if person.get("woman")]
    return "\n".join(
        [
            *lines,
            "    { 0 },",
            "};",
            "",
            f"CONST_DATA u8 gFigureIcons[{len(found) + 1}] = {{ 0 }};",
            f"CONST_DATA struct MuInfo gFigureWalks[{len(found) + 1}] = {{ {{ 0 }} }};",
            f"CONST_DATA u8 gWomen[] = {{ {''.join(women)}0 }};",
            "",
        ]
    )


def constants(found: list[Figure]) -> dict[str, int]:
    return {f"FIGURE_{tables.constant(figure.name)}": i for i, figure in enumerate(found, 1)}


def _free_icons(rom: Rom, classes: int, numbers: dict[str, Any]) -> list[int]:
    """The game can count to 128. Behind the original's there are 21 places. The rest take those of classes that nobody
    here is"""
    slots = {entry["slot"] for entry in numbers["class"].values()}
    slots |= {look["her"] for look in numbers["look"].values() if "her" in look}
    used = {rom.read(classes + (slot - 1) * tables.CLASS + CLASS_ICON, 1)[0] for slot in slots} | CODE_ICONS
    return [i for i in range(MOST_ICONS - 1, -1, -1) if i not in used]


def write(
    rom: Rom, symbols: dict[str, Symbol], ours: dict[str, int], numbers: dict[str, Any], found: list[Figure]
) -> None:
    if not found:
        return
    colors = list(struct.unpack("<16H", rom.read(symbols["gPal_MapSprite"].address, 32)))
    old, walks = symbols["unit_icon_wait_table"].address, symbols["unit_icon_move_table"].address
    icons = bytearray(rom.read(old, ICONS * ICON).ljust(MOST_ICONS * ICON, b"\0"))
    free = _free_icons(rom, symbols["gClassData"].address, numbers)
    taken: dict[Standing, int] = {}  # two may stand the same way
    for i, figure in enumerate(found):
        stands = standing(figure, colors)
        if stands not in taken:
            if not free:
                raise SystemExit("there are more figures than the game has places for")
            taken[stands] = free.pop(0)
            sheet = rom.append(lz77_store(stands.tiles))
            struct.pack_into("<HHI", icons, taken[stands] * ICON, 2, stands.shape, sheet)
        rom.write(ours["gFigureIcons"] + i, bytes([taken[stands]]))
        motion = rom.u32(walks + (figure.motion - 1) * 8 + 4)
        walk = rom.append(lz77_store(walking(figure, colors)))
        rom.write(ours["gFigureWalks"] + i * 8, struct.pack("<II", walk, motion))
    new = rom.append(bytes(icons))
    for at in range(*ICON_CODE, 4):
        if rom.u32(at) == old:
            rom.write_u32(at, new)
