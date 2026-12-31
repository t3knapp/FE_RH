"""New faces for the game: the sheets of portraits.py, behind the original's 172.

tables/faces.toml says who has one. A face whose name is a person's, or that says whose it is with `of`, is theirs. The
code knows each as FACE_NAME. Without a sheet it is the one the person had, or the original's that `like` names, or 0.
"""

import struct
from pathlib import Path
from typing import Any, NamedTuple

import portraits
from compiler import Symbol
from rom import Rom, lz77_store

ENTRY, FACES = 28, 172  # bytes for each in the game's table, and how many it has
TABLE_USE = 0x08005524  # where the only code that reads the table has its place, one entry before the first
SHEET_HEAD = b"\0\x04\x10\0"  # not compressed, and 0x1000 bytes with these four
BLINKS = 1
HALF_AT, SHUT_AT = 0x18, 0x58  # the eyes, among the tiles of the large face
REST_AT = 0x1C  # the mouth at rest and the face around it. The status screen takes them from here

# Which tiles of the face, 12 wide, go where on the game's sheet, 32 wide: left, top, wide, high, and the first there
PIECES = (
    *((2, 0, 8, 4, 0x00), (2, 4, 8, 4, 0x08), (2, 8, 4, 2, 0x10)),
    *((6, 8, 4, 2, 0x50), (0, 6, 2, 4, 0x14), (10, 6, 2, 4, 0x16)),
)


class Face(NamedTuple):
    number: int  # as the game counts them, from 1
    sheet: Path | None
    trim: bool
    close: tuple[int, int] | None = None  # where the close-up is in the large face, in dots


def read(tables: dict[str, Any], art: Path | None) -> dict[str, Face]:
    found: dict[str, Face] = {}
    number = FACES
    for name, entry in tables["face"].items():
        person = tables["person"].get(entry.get("of", name), {})
        sheet = art / "portraits" / f"{name}.png" if art else None
        if sheet and sheet.exists():
            number += 1
            close = tuple(entry["close"]) if "close" in entry else None
            found[name] = Face(number, sheet, entry.get("trim", False), close)
        else:
            found[name] = Face(person.get("face", entry.get("like", 0)), None, False)
    return found


def constants(found: dict[str, Face]) -> dict[str, int]:
    return {f"FACE_{name.upper()}": face.number for name, face in found.items()}


def tile(rows: portraits.Rows, left: int, top: int) -> bytes:
    """Eight by eight dots, two to a byte, the left one lowest"""
    dots = [rows[top * 8 + y][left * 8 + x] for y in range(8) for x in range(8)]
    return bytes(a | b << 4 for a, b in zip(dots[::2], dots[1::2], strict=True))


def tiles(rows: portraits.Rows) -> bytes:
    return b"".join(tile(rows, x, y) for y in range(len(rows) // 8) for x in range(len(rows[0]) // 8))


def large(portrait: portraits.Portrait) -> bytes:
    sheet = [bytes(32)] * (32 * 4)
    for left, top, wide, high, first in PIECES:
        for y in range(high):
            for x in range(wide):
                sheet[first + y * 32 + x] = tile(portrait.face, left + x, top + y)
    mouth = portrait.mouth
    rest = portraits.cut(portrait.face, (mouth.left * 8, mouth.top * 8), portraits.PART)
    for first, part in ((HALF_AT, portrait.half), (SHUT_AT, portrait.shut), (REST_AT, rest)):
        for i in range(8 if part else 0):
            sheet[first + i // 4 * 32 + i % 4] = tile(part, i % 4, i // 4)
    return SHEET_HEAD + b"".join(sheet)


def small(portrait: portraits.Portrait, close: tuple[int, int] | None) -> portraits.Rows:
    """A close-up of the large face, or the artist's own small one"""
    if close is None:
        return portrait.small
    left, top = close
    wide, high = portraits.SMALL
    if not (0 <= left <= portraits.FACE[0] - wide and 0 <= top <= portraits.FACE[1] - high):
        raise SystemExit(f"tables/faces.toml: a close-up at {left}, {top} is not all on the face")
    return portraits.cut(portrait.face, close, portraits.SMALL)


def write(rom: Rom, symbols: dict[str, Symbol], tables: dict[str, Any], found: dict[str, Face]) -> None:
    """A longer copy of the game's table takes its place. Then everyone gets theirs"""
    old = symbols["portrait_data"].address
    entries = rom.read(old, FACES * ENTRY)
    for face in found.values():
        if face.sheet is None:
            continue
        made = portraits.read(face.sheet, face.trim)
        colors = struct.pack("<16H", *(made.colors.get(i, 0) for i in range(16)))
        parts = (large(made), lz77_store(tiles(small(made, face.close))), colors, b"".join(map(tiles, made.mouths)))
        places = [rom.append(part) for part in parts]
        at = made.mouth.left, made.mouth.top, made.eyes.left, made.eyes.top
        entries += struct.pack("<5I8B", *places, 0, *at, BLINKS, 0, 0, 0)
    assert rom.u32(TABLE_USE) == old - ENTRY
    rom.write_u32(TABLE_USE, rom.append(entries) - ENTRY)
    for name, face in found.items():
        person = tables["person"].get(tables["face"][name].get("of", name))
        if person and face.sheet:
            at_person = symbols["gCharacterData"].address + (person["id"] - 1) * 52
            rom.write(at_person + 6, struct.pack("<HB", face.number, 0))
