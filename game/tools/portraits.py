"""Reading a portrait the way the community shares them: one picture of 128 by 112 dots with at most 16 colors.

    The face is at the top left, 96 by 80. At the right are the small face, 32 by 32, and under it eyes, half shut and
    then shut. Below the face are two rows of three mouths: open, half open and closed, one row for talking and one for
    smiling. Eyes and mouths are 32 by 16. Whatever has the color of the top left dot is see-through.

Where a mouth and eyes belong differs from face to face and isn't written anywhere, so we lay them where they fit best.
Nor is it which row smiles: the other is the one whose closed mouth fits the face. Some sheets have a list of their
colors in a corner, which we don't look at. These sheets are other people's work and stay out of this repository. See
--art in build.py.
"""

import struct
import zlib
from collections import Counter
from itertools import combinations, product
from pathlib import Path
from typing import NamedTuple
from zipfile import Path as ZipPath

Rows = list[list[int]]  # of color numbers. 0 is see-through
Color = tuple[int, int, int]

SHEET = 128, 112
FACE = 96, 80
PART = 32, 16
MOUTHS_AT = [(x, y) for y in (80, 96) for x in (0, 32, 64)]
HALF_AT, EYES_AT = (96, 48), (96, 64)
SMALL, SMALL_AT = (32, 32), (96, 16)
MOST_COLORS = 15  # beside the one that is see-through
CHANNELS = {2: 3, 3: 1, 6: 4}  # bytes for each dot, by the kind of PNG
SIGNATURE = b"\x89PNG\r\n\x1a\n"


class Part(NamedTuple):
    left: int  # in tiles of 8 dots, in the face
    top: int
    rows: Rows  # the face there, with the part laid over it


class Portrait(NamedTuple):
    colors: dict[int, int]  # as the screen wants them
    face: Rows
    mouth: Part  # open
    eyes: Part  # shut
    half: Rows = []  # the eyes half shut, in the same place. Only the part, see-through where the face stays as it is
    shut: Rows = []
    mouths: list[Rows] = []  # smiling and then talking, each open, half open and closed. The same
    small: Rows = []


def screen_color(red: int, green: int, blue: int) -> int:
    return red >> 3 | green >> 3 << 5 | blue >> 3 << 10


def distance(one: int, other: int) -> int:
    """Between two colors of the screen"""
    return sum(abs((one >> shift & 31) - (other >> shift & 31)) for shift in (0, 5, 10))


def cut(rows: Rows, at: tuple[int, int], size: tuple[int, int]) -> Rows:
    return [row[at[0] : at[0] + size[0]] for row in rows[at[1] : at[1] + size[1]]]


def wrong(face: Rows, part: Rows, left: int, top: int, apart: list[list[int]]) -> int:
    """How badly a part fits there, with the place in tiles"""
    return sum(
        apart[face[top * 8 + y][left * 8 + x]][dot] for y, row in enumerate(part) for x, dot in enumerate(row) if dot
    )


def lay_over(face: Rows, part: Rows, colors: dict[int, int]) -> Part:
    """Where it fits best, tile by tile. It may be narrower than PART, and then takes some of the face beside it"""
    most = max(colors) + 1
    apart = [[distance(colors.get(a, 0), colors.get(b, 0)) if a else 99 for b in range(most)] for a in range(most)]
    spots = product(range((FACE[1] - len(part)) // 8 + 1), range((FACE[0] - len(part[0])) // 8 + 1))
    top, left = min(spots, key=lambda at: wrong(face, part, at[1], at[0], apart))
    first = min(left, (FACE[0] - PART[0]) // 8)
    rows = cut(face, (first * 8, top * 8), PART)
    for y, row in enumerate(part):
        for x, dot in enumerate(row):
            if dot:
                rows[y][(left - first) * 8 + x] = dot
    return Part(first, top, rows)


def read_png(path: Path | ZipPath, wanted: tuple[int, int] | None = SHEET) -> list[list[Color | None]]:
    """What each dot looks like, or None if it is clear. None: any size. https://www.w3.org/TR/png-3/"""
    data = path.read_bytes()
    if not data.startswith(SIGNATURE):
        raise SystemExit(f"{path} is not a PNG picture")
    chunks: dict[bytes, bytes] = {}
    at = len(SIGNATURE)
    while b"IEND" not in chunks:  # some have a loose byte behind it
        size, name = struct.unpack_from(">I4s", data, at)
        chunks[name] = chunks.get(name, b"") + data[at + 8 : at + 8 + size]
        at += size + 12
    wide, high, bits, kind, _, _, laced = struct.unpack(">IIBBBBB", chunks[b"IHDR"])
    if (wide, high) != (wanted or (wide, high)):
        raise SystemExit(f"{path}: it needs {wanted} dots")
    if kind not in CHANNELS or (kind != 3 and bits != 8) or laced:
        raise SystemExit(f"{path}: it needs color, and no interlacing")
    step = CHANNELS[kind]
    packed, length = zlib.decompress(chunks[b"IDAT"]), (wide * bits * step + 7) // 8
    lines, above = [], bytes(length)
    for start in range(0, high * (length + 1), length + 1):
        line = bytearray(packed[start + 1 : start + 1 + length])
        for i in range(length):
            left, up, corner = (line[i - step], above[i], above[i - step]) if i >= step else (0, above[i], 0)
            guess = left + up - corner
            nearest = min((left, up, corner), key=lambda value: abs(guess - value))
            line[i] = line[i] + (0, left, up, (left + up) // 2, nearest)[packed[start]] & 0xFF
        above = bytes(line)
        lines.append(above)
    if kind != 3:
        dots = [[line[x : x + step] for x in range(0, length, step)] for line in lines]
        return [[(dot[0], dot[1], dot[2]) if dot[-1] or step == 3 else None for dot in row] for row in dots]
    listed, clear = chunks[b"PLTE"], chunks.get(b"tRNS", b"")
    colors: list[Color | None] = [(listed[i], listed[i + 1], listed[i + 2]) for i in range(0, len(listed), 3)]
    for i, solid in enumerate(clear):
        colors[i] = colors[i] if solid else None
    most = (1 << bits) - 1
    return [[colors[line[x * bits // 8] >> 8 - bits - x * bits % 8 & most] for x in range(wide)] for line in lines]


def join_colors(dots: Counter[int]) -> dict[int, int]:
    """Until few enough are left, the two that are nearest become one, the one with more dots. Which became what"""
    became: dict[int, int] = {}
    left = Counter(dots)
    while len(left) > MOST_COLORS:
        pairs = combinations(sorted(left), 2)
        one, other = min(pairs, key=lambda pair: (distance(*pair), left[pair[0]] + left[pair[1]]))
        kept, gone = (one, other) if left[one] >= left[other] else (other, one)
        left[kept] += left.pop(gone)
        became = {color: kept if now == gone else now for color, now in became.items()} | {gone: kept}
    return became


def read(path: Path, trim: bool = False) -> Portrait:
    """trim: colors that are too many may be joined. Only for a sheet that its artist lets others edit"""
    sheet = read_png(path)
    behind = sheet[0][0]
    screen = [[0 if dot in (behind, None) else 1 + screen_color(*dot) for dot in row] for row in sheet]

    def part(at: tuple[int, int], size: tuple[int, int] = PART) -> Rows:
        return cut(screen, at, size)

    large = [part((0, 0), FACE), part(HALF_AT), part(EYES_AT), *map(part, MOUTHS_AT)]
    dots = Counter(dot - 1 for rows in large for row in rows for dot in row if dot)
    if len(dots) > MOST_COLORS and not trim:
        raise SystemExit(f"{path}: {len(dots)} colors, and there is room for {MOST_COLORS}")
    became = join_colors(dots)
    small = part(SMALL_AT, SMALL)
    colors = dict(enumerate(sorted(set(dots) - set(became)), 1))
    for color in {dot - 1 for row in small for dot in row if dot} - set(dots):
        if len(colors) < MOST_COLORS:
            colors[len(colors) + 1] = color
    number = {color: i for i, color in colors.items()}

    def dot_of(dot: int) -> int:
        color = became.get(dot - 1, dot - 1)
        if dot and color not in number:  # only in the small face
            number[color] = min(colors, key=lambda i: distance(colors[i], color))
        return number[color] if dot else 0

    face, half, shut, *mouths = ([[dot_of(dot) for dot in row] for row in rows] for rows in large)
    mouth, eyes = lay_over(face, mouths[0], colors), lay_over(face, shut, colors)
    apart = [[distance(colors.get(a, 0), colors.get(b, 0)) if a else 99 for b in range(16)] for a in range(16)]
    if wrong(face, mouths[2], mouth.left, mouth.top, apart) < wrong(face, mouths[5], mouth.left, mouth.top, apart):
        mouths = mouths[3:] + mouths[:3]
    small = [[dot_of(dot) for dot in row] for row in small]
    return Portrait(colors, face, mouth, eyes, half, shut, mouths, small)
