"""Reading a portrait the way the community shares them: one picture of 128 by 112 dots with at most 16 colors.

    The face is at the top left, 96 by 80. Below it are mouths, and the first is an open one. At the right are eyes,
    half shut and then shut. Each of these is 32 by 16. Whatever has the color of the top left dot is see-through.

Where a mouth and eyes belong differs from face to face and isn't written anywhere, so we lay them where they fit best.
These sheets are other people's work and stay out of this repository. See --art in build.py.
"""

import struct
import zlib
from itertools import product
from pathlib import Path
from typing import NamedTuple

Rows = list[list[int]]  # of color numbers. 0 is see-through

SHEET = 128, 112
FACE = 96, 80
PART = 32, 16
MOUTH_AT = 0, 80
EYES_AT = 96, 64
SIGNATURE = b"\x89PNG\r\n\x1a\n"


class Part(NamedTuple):
    left: int  # in tiles of 8 dots, in the face
    top: int
    rows: Rows  # the face there, with the part laid over it


class Portrait(NamedTuple):
    colors: dict[int, int]  # as the screen wants them
    face: Rows
    mouth: Part
    eyes: Part


def screen_color(red: int, green: int, blue: int) -> int:
    return red >> 3 | green >> 3 << 5 | blue >> 3 << 10


def distance(one: int, other: int) -> int:
    """Between two colors of the screen"""
    return sum(abs((one >> shift & 31) - (other >> shift & 31)) for shift in (0, 5, 10))


def cut(rows: Rows, at: tuple[int, int], size: tuple[int, int]) -> Rows:
    return [row[at[0] : at[0] + size[0]] for row in rows[at[1] : at[1] + size[1]]]


def lay_over(face: Rows, part: Rows, colors: dict[int, int]) -> Part:
    """Where it fits best, tile by tile. It may be narrower than PART, and then takes some of the face beside it"""
    dots = [(x, y, dot) for y, row in enumerate(part) for x, dot in enumerate(row) if dot]

    def wrong(at: tuple[int, int]) -> int:
        under = ((face[at[0] * 8 + y][at[1] * 8 + x], dot) for x, y, dot in dots)
        return sum(distance(colors[here], colors[dot]) if here else 99 for here, dot in under)

    spots = product(range((FACE[1] - len(part)) // 8 + 1), range((FACE[0] - len(part[0])) // 8 + 1))
    top, left = min(spots, key=wrong)
    first = min(left, (FACE[0] - PART[0]) // 8)
    rows = cut(face, (first * 8, top * 8), PART)
    for x, y, dot in dots:
        rows[y][(left - first) * 8 + x] = dot
    return Part(first, top, rows)


def read_png(path: Path) -> tuple[Rows, list[tuple[int, int, int]]]:
    """Only the kind with a list of colors. https://www.w3.org/TR/png-3/"""
    data = path.read_bytes()
    if not data.startswith(SIGNATURE):
        raise SystemExit(f"{path} is not a PNG picture")
    chunks: dict[bytes, bytes] = {}
    at = len(SIGNATURE)
    while at < len(data):
        size, name = struct.unpack_from(">I4s", data, at)
        chunks[name] = chunks.get(name, b"") + data[at + 8 : at + 8 + size]
        at += size + 12
    wide, high, bits, kind, _, _, laced = struct.unpack(">IIBBBBB", chunks[b"IHDR"])
    if (wide, high) != SHEET or kind != 3 or laced:
        raise SystemExit(f"{path}: it needs {SHEET[0]} by {SHEET[1]} dots, a list of colors, and no interlacing")
    packed, length = zlib.decompress(chunks[b"IDAT"]), (wide * bits + 7) // 8
    rows, above = [], bytes(length)
    for start in range(0, high * (length + 1), length + 1):
        line = bytearray(packed[start + 1 : start + 1 + length])
        for i in range(length):
            left, up, corner = (line[i - 1], above[i], above[i - 1]) if i else (0, above[i], 0)
            guess = left + up - corner
            nearest = min((left, up, corner), key=lambda value: abs(guess - value))
            line[i] = line[i] + (0, left, up, (left + up) // 2, nearest)[packed[start]] & 0xFF
        above = bytes(line)
        rows.append([above[x * bits // 8] >> 8 - bits - x * bits % 8 & (1 << bits) - 1 for x in range(wide)])
    colors = chunks[b"PLTE"]
    return rows, [(colors[i], colors[i + 1], colors[i + 2]) for i in range(0, len(colors), 3)]


def read(path: Path) -> Portrait:
    rows, palette = read_png(path)
    behind = rows[0][0]
    used = [behind, *sorted({dot for row in rows for dot in row} - {behind})]
    if len(used) > 16:
        raise SystemExit(f"{path}: {len(used)} colors, and there is room for 16")
    rows = [[used.index(dot) for dot in row] for row in rows]
    colors = {i: screen_color(*palette[dot]) for i, dot in enumerate(used) if i}
    face = cut(rows, (0, 0), FACE)
    mouth, eyes = (lay_over(face, cut(rows, at, PART), colors) for at in (MOUTH_AT, EYES_AT))
    return Portrait(colors, face, mouth, eyes)
