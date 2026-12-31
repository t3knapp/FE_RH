"""New figures for the battle screen: the community's battle animations, as the game's own.

battle/<class>_<man|woman|all>.zip in the folder for --art holds a folder for each way to fight, such as "1. Sword". In
it are pictures and a text that says when each is shown. A class without a file keeps the original's, and so does a
weapon without a folder. src/figures.c says who wears which.

The text has ten parts. The first two, a blow and a critical blow from near, are drawn in two layers, and the second can
lie behind the other fighter. A line is

    6 p- Sword_003.png    shown for six frames. If the picture is 488 dots wide, its right half is the layer behind
    C1A                   an order that the game knows: strike, make a sound, wait for the blow to land
    S02EA                 a sound by its number, for which src/figures.c lends the game a hand

The game draws a figure from pieces of 8 by 8 to 64 by 64 dots, out of a sheet with room for 256 tiles. So every picture
is cut into pieces here, and those of as many pictures as possible share a sheet. That takes a while, so what comes out
is kept in build/animations until the file or this one changes.
"""

import hashlib
import pickle
import re
import struct
import zipfile
import zlib
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path
from typing import Any, NamedTuple

import figures
import portraits
import tables
from compiler import Symbol
from rom import Rom, lz77_pack

KINDS = ("Sword", "Lance", "Axe", "Handaxe", "Bow", "Magic", "Staff", "Unarmed")  # as the folders are numbered, from 1
OLD_POSES, POSE = 201, 32  # animations in the game's table, and bytes for each
POSE_CODE = (0x08059B00, 0x08070B00)  # the only code that reads that table
MODES = [1, 3, 5, 6, 7, 8, 9, 10, 11, 12]  # as the artists number them: a layer behind counts, but isn't written
LAYERED = {1, 3}
SHOW, ORDER, END = 0x86000000, 0x85000000, 0x80000000
STOP = 0x0D  # the order at the end of an attack
SOUND = 0x48  # an order of the game's that makes a sound. Ours have the number of the sound on top
SCREEN, WIDE, BOTH, HIGH = 240, 248, 488, 160  # the last 8 dots of a picture have only the list of colors
MIDDLE, GROUND = 148, 88  # where a fighter on the right stands, in the picture
SHEET_WIDE, SHEET_HIGH, TILE = 32, 8, 32  # in tiles, and bytes in one
MOST_SCRIPT, MOST_PIECES = 0x2A00, 0x57F0  # bytes that the game has room for
PIECES = {  # sizes in tiles, largest first, and how the game calls them
    **{(8, 8): 0xC0000000, (8, 4): 0xC0004000, (4, 8): 0xC0008000, (4, 4): 0x80000000, (4, 2): 0x80004000},
    **{(2, 4): 0x80008000, (2, 2): 0x40000000, (4, 1): 0x40004000, (1, 4): 0x40008000, (2, 1): 0x00004000},
    **{(1, 2): 0x00008000, (1, 1): 0x00000000},
}
FILLED = (0.75, 0.85, 1)  # so much of a piece must be tiles that no other draws. Tighter if a sheet is too small
MIRRORED = 1 << 28
Rows = list[bytes]


class Pose(NamedTuple):
    look: str  # the file, "trapper_man"
    kind: str
    art: Path
    folder: str
    cloth: tuple[tuple[str, str], ...] = ()  # colors that show the side: blue, and red


class Made(NamedTuple):
    modes: list[int]  # where each begins in the script
    script: list[int]  # the number of a sheet stands where its address goes
    sheets: list[bytes]  # what is drawn from, in tiles
    right: bytes  # the pieces of each picture, for a fighter on the right, and mirrored
    left: bytes
    colors: bytes


class Piece(NamedTuple):
    look: int
    wide: int
    tile: int
    x: int
    y: int


def _named(job: str, look: dict[str, Any], who: str) -> list[list[str]]:
    """The files that anyone of a class would wear, and one of ours with a second class. The first that is there"""
    start = job.lower().replace(" ", "_")
    first, second = zip(*(figures.worn(look, who, f"{start}_{end}") for end in (who, "all")), strict=True)
    return [list(first), [*second, *first]]


def read(tables: dict[str, Any], art: Path | None) -> list[Pose]:
    found: dict[tuple[str, str], Pose] = {}
    for job, look in tables["look"].items() if art else ():
        for name in dict.fromkeys(name for who in figures.WHO for names in _named(job, look, who) for name in names):
            path = Path(art or "") / f"battle/{name}.zip"
            if name and path.exists():
                with zipfile.ZipFile(path) as archive:
                    folders = sorted({file.split("/")[0] for file in archive.namelist() if "/" in file})
                for folder in folders:
                    kind = KINDS[int(folder[0]) - 1]
                    cloth = tuple(look.get("cloth", {}).items())
                    found.setdefault((name, kind), Pose(name, kind, path, folder, cloth))
    return list(found.values())


# ---------------------------------------------------------------- the text


def _parts(text: str, name: str) -> list[list[tuple[int, str]]]:
    """For each mode its steps: a number and a picture to show for so long, or an order and no picture"""
    parts: list[list[tuple[int, str]]] = [[]]
    for line in text.splitlines():
        line = line.split("#")[0].strip()
        if not line or line.startswith("/"):
            continue
        if line == "~~~":
            parts.append([])
        elif shown := re.fullmatch(r"(\d+)\s+p?-?\s*(\S.*\.png)", line, re.IGNORECASE):
            parts[-1].append((int(shown[1]), shown[2]))
        elif order := re.fullmatch(r"C([0-9A-F]{1,2})", line, re.IGNORECASE):
            parts[-1].append((ORDER | int(order[1], 16), ""))
        elif sound := re.fullmatch(r"S([0-9A-F]{1,4})", line, re.IGNORECASE):
            parts[-1].append((ORDER | int(sound[1], 16) << 8 | SOUND, ""))
        elif line != "L":  # where a cape begins to flutter until the blow has landed. Ours hold still
            raise SystemExit(f"{name}: this is no order: {line}")
    if len(parts) != len(MODES) + 1 or parts[-1]:
        raise SystemExit(f"{name}: it needs {len(MODES)} modes, and has {len(parts) - 1}")
    # Whatever stands behind the stop is never reached. If that is the other one's turn, the fight waits for ever
    return [sorted(part, key=lambda step: step == (ORDER | STOP, "")) for part in parts[:-1]]


# ---------------------------------------------------------------- the pictures


def _colors(listed: bytes) -> list[int]:
    return [portraits.screen_color(*listed[i : i + 3]) for i in range(0, len(listed), 3)]


def _picture(data: bytes, name: str) -> tuple[Rows, list[int]]:
    """Color numbers, and what the numbers mean on the screen. Like portraits.read_png, but there are thousands"""
    chunks, at = {b"IDAT": b""}, len(portraits.SIGNATURE)
    while b"IEND" not in chunks:
        size, part = struct.unpack_from(">I4s", data, at)
        chunks[part] = chunks.get(part, b"") + data[at + 8 : at + 8 + size]
        at += size + 12
    wide, high, bits, kind, _, _, laced = struct.unpack(">IIBBBBB", chunks[b"IHDR"])
    if wide not in (WIDE, BOTH) or high != HIGH or (bits, kind, laced) != (8, 3, 0):
        raise SystemExit(f"{name}: it needs {WIDE} or {BOTH} by {HIGH} dots, and a list of colors")
    packed, rows = zlib.decompress(chunks[b"IDAT"]), [bytes(wide)]
    for start in range(0, high * (wide + 1), wide + 1):
        line, above = packed[start + 1 : start + 1 + wide], rows[-1]
        if how := packed[start]:
            made = bytearray(line)
            for i, up in enumerate(above):
                left, corner = (made[i - 1], above[i - 1]) if i else (0, 0)
                nearest = min((left, up, corner), key=lambda value: abs(left + up - corner - value))
                made[i] = made[i] + (0, left, up, (left + up) // 2, nearest)[how] & 0xFF
            line = bytes(made)
        rows.append(line)
    return rows[1:], _colors(chunks[b"PLTE"])


def _listed(rows: Rows, colors: list[int]) -> list[int]:
    """The 16 colors in the corner, from right to left. The first is behind everyone"""
    corner = [colors[rows[y][WIDE - 1 - x]] for y in range(2) for x in range(8)]
    return corner if len(set(corner)) > 1 else [colors[rows[y][-1 - x]] for y in range(2) for x in range(8)]


def _numbered(rows: Rows, colors: list[int], listed: list[int], name: str) -> list[Rows]:
    """The picture and the one behind it, in numbers of the list"""
    behind = rows[2][0]
    number = {i: listed.index(color) for i, color in enumerate(colors) if color in listed}
    number[behind] = 0
    layers = [[row[:SCREEN] for row in rows]]
    if len(rows[0]) == BOTH:
        back = [row[WIDE:] for row in rows]
        corner = bytes([behind]) * (WIDE - SCREEN)
        layers.append([row[: SCREEN - 8] + corner if y < 2 else row for y, row in enumerate(back)])
    used = set().union(*(set(row) for layer in layers for row in layer))
    if not used <= set(number):
        raise SystemExit(f"{name}: it has a color that isn't in its list")
    table = bytes(number.get(i, 0) for i in range(256))
    return [[row.translate(table) for row in layer] for layer in layers]


# ---------------------------------------------------------------- cutting it into pieces


def _tiles_used(rows: Rows, left: int, up: int) -> list[int]:
    """Which tiles have something in them, a number for each row, if the picture moves that far right and down"""
    solid = [int.from_bytes(row.translate(bytes([0]) + bytes([1]) * 255), "little") << 8 * left for row in rows]
    found = []
    for start in range(-up, HIGH, 8):
        dots = 0
        for row in solid[max(start, 0) : start + 8]:
            dots |= row
        found.append(sum(1 << i for i, tile in enumerate(_eights(dots)) if tile))
    return found


def _eights(dots: int) -> list[int]:
    return [value for (value,) in struct.iter_unpack("<Q", dots.to_bytes(SCREEN + 8, "little"))]


def _cut(rows: Rows, filled: float) -> list[tuple[int, int, int, int]]:
    """Left, top, width and height of pieces that hold all of the picture. Sizes in tiles, places in dots"""
    if not any(map(any, rows)):
        return []
    moved = [(_tiles_used(rows, left, up), left, up) for left, up in product(range(8), repeat=2)]
    used, left, up = min(moved, key=lambda one: sum(row.bit_count() for row in one[0]))
    found = []
    for wide, high in PIECES:
        need = wide * high * filled
        for y, x in product(range(len(used)), range(SCREEN // 8 + 1)):
            if not used[y] >> x & ((1 << wide) - 1) and wide * high > 1:
                continue
            across = ((1 << wide) - 1) << x
            if sum((row & across).bit_count() for row in used[y : y + high]) >= need:
                found.append((x * 8 - left, y * 8 - up, wide, high))
                used[y : y + high] = [row & ~across for row in used[y : y + high]]
    return found


def _tiles(rows: Rows, x: int, y: int, wide: int, high: int) -> bytes:
    """A piece in the game's tiles, row by row"""
    out = bytearray(wide * high * TILE)
    for down in range(max(0, -y), min(high * 8, HIGH - y)):
        row = rows[y + down]
        line = bytes(max(0, -x)) + row[max(0, x) : x + wide * 8]
        line = line.ljust(wide * 8, b"\0")
        for i in range(wide):
            a, b, c, d, e, f, g, h = line[i * 8 : i * 8 + 8]
            at = (down // 8 * wide + i) * TILE + down % 8 * 4
            out[at : at + 4] = bytes((a | b << 4, c | d << 4, e | f << 4, g | h << 4))
    return bytes(out)


class Sheet:
    def __init__(self) -> None:
        self.tiles = bytearray(SHEET_WIDE * SHEET_HIGH * TILE)
        self.taken = [0] * SHEET_HIGH
        self.known: dict[tuple[int, bytes], int] = {}

    def put(self, pieces: list[tuple[int, int, bytes]]) -> list[int] | None:
        """Where each of them is now, or None if they don't all fit"""
        taken, known, places = self.taken[:], dict(self.known), []
        for wide, high, tiles in pieces:
            if (wide, tiles) not in known:
                spots = product(range(SHEET_HIGH - high + 1), range(SHEET_WIDE - wide + 1))
                across = (1 << wide) - 1
                fits = (at for at in spots if not any(row >> at[1] & across for row in taken[at[0] :][:high]))
                free = next(fits, None)
                if free is None:
                    return None
                y, x = free
                taken[y : y + high] = [row | across << x for row in taken[y : y + high]]
                known[wide, tiles] = y * SHEET_WIDE + x
            places.append(known[wide, tiles])
        for (wide, high, tiles), place in zip(pieces, places, strict=True):
            for row in range(high):
                at = (place + row * SHEET_WIDE) * TILE
                self.tiles[at : at + wide * TILE] = tiles[row * wide * TILE :][: wide * TILE]
        self.taken, self.known = taken, known
        return places


def _put(sheets: list[Sheet], pieces: list[tuple[int, int, bytes]]) -> tuple[int, list[int]] | None:
    """Which sheet has room for all of a picture, the last one first, and where each piece is in it"""
    order = sorted(range(len(pieces)), key=lambda i: -len(pieces[i][2]))
    for number in (*reversed(range(len(sheets))), len(sheets)):
        sheet = sheets[number] if number < len(sheets) else Sheet()
        places = sheet.put([pieces[i] for i in order])
        if places is not None:
            sheets[number:] = [sheet, *sheets[number + 1 :]]
            return number, [place for _, place in sorted(zip(order, places, strict=True))]
    return None


def _pieces(found: list[Piece], mirrored: bool) -> bytes:
    out = b""
    for piece in found:
        look, x = (piece.look | MIRRORED, -(piece.x + piece.wide)) if mirrored else (piece.look, piece.x)
        out += struct.pack("<IHhhH", look, piece.tile, x, piece.y, 0)
    return out + struct.pack("<I8x", 1)


# ---------------------------------------------------------------- all of it


def _side_colors(listed: list[int], cloth: tuple[tuple[str, str], ...]) -> bytes:
    """Four sets: ours, the rivals', and two that nobody here wears. An artist may have drawn either of the first"""
    pairs = [[portraits.screen_color(*bytes.fromhex(color)) for color in pair] for pair in cloth]
    ours, rivals = ([next((p[side] for p in pairs if color in p), color) for color in listed] for side in (0, 1))
    return struct.pack("<64H", *ours, *rivals, *ours, *ours)


def make(pose: Pose) -> Made:
    with zipfile.ZipFile(pose.art) as archive:
        there = {Path(name).name.lower(): name for name in archive.namelist() if name.startswith(pose.folder + "/")}
        title = f"{pose.look}, {pose.folder}"
        text = next(name for low, name in there.items() if low.endswith(".txt") and "without" not in low)
        parts = _parts(archive.read(text).decode("utf-8", "replace"), title)
        files = {}
        for picture in dict.fromkeys(picture for part in parts for _, picture in part if picture):
            if picture.lower() not in there:
                raise SystemExit(f"{title}: there is no {picture}")
            files[picture] = _picture(archive.read(there[picture.lower()]), f"{title}, {picture}")
    listed = max((_listed(*file) for file in files.values()), key=lambda colors: len(set(colors)))
    sheets: list[Sheet] = []
    right, left = bytearray(_pieces([], False)), bytearray(_pieces([], True))
    shown: dict[str, tuple[int, list[int]]] = {}  # the sheet, and where the pieces of both layers begin
    for picture, (rows, colors) in files.items():
        layers = _numbered(rows, colors, listed, f"{title}, {picture}")
        for filled in FILLED:
            cut = [[(*at, _tiles(layer, *at)) for at in _cut(layer, filled)] for layer in layers]
            put = _put(sheets, [piece[2:] for layer in cut for piece in layer])
            if put:
                break
        else:
            raise SystemExit(f"{title}, {picture} is too large for the game")
        number, places = put
        begins = [0, 0]
        for i, layer in enumerate(cut):
            if layer:
                begins[i] = len(right)
                found = [Piece(PIECES[w, h], w * 8, places.pop(0), x - MIDDLE, y - GROUND) for x, y, w, h, _ in layer]
                right += _pieces(found, False)
                left += _pieces(found, True)
        shown[picture] = number, begins
    modes: list[int] = []
    script: list[int] = []
    frames = {picture: i for i, picture in enumerate(shown)}
    for mode, part in zip(MODES, parts, strict=True):
        for behind in (0, 1) if mode in LAYERED else (0,):
            modes.append(len(script))
            for number, picture in part:
                if picture:
                    on, begins = shown[picture]
                    script += [SHOW | (frames[picture] & 0xFF) << 16 | number, on, begins[behind]]
                else:
                    script.append(number)
            script.append(END)
    if len(script) * 4 > MOST_SCRIPT or len(right) > MOST_PIECES:
        raise SystemExit(f"{title}: too long, with {len(script) * 4} bytes of steps and {len(right)} of pieces")
    drawn = [bytes(sheet.tiles) for sheet in sheets]
    return Made(modes, script, drawn, bytes(right), bytes(left), _side_colors(listed, pose.cloth))


def kept(pose: Pose, folder: Path) -> Made:
    """What make() says, from the last time if nothing changed"""
    folder.mkdir(parents=True, exist_ok=True)
    print_ = hashlib.sha1(Path(__file__).read_bytes() + pose.art.read_bytes() + repr(pose[3:]).encode()).hexdigest()
    path = folder / f"{pose.look}_{pose.kind}.pickle"
    if path.exists():
        before, made = pickle.loads(path.read_bytes())
        if before == print_:
            return Made(*made)
    made = make(pose)
    path.write_bytes(pickle.dumps((print_, tuple(made))))
    return made


# ---------------------------------------------------------------- who fights how


def constants(found: list[Pose]) -> dict[str, int]:
    return {f"POSE_{tables.constant(pose.look)}_{pose.kind.upper()}": OLD_POSES + i for i, pose in enumerate(found)}


def _row(names: list[str], numbers: dict[tuple[str, str], int]) -> list[int]:
    """The animation for each kind, or 0. Whoever has no other for it throws an axe as they swing it, and stands with
    empty hands as with the first weapon"""
    name = next((name for name in names if any(name == look for look, _ in numbers)), "")
    row = [numbers.get((name, kind), 0) for kind in KINDS]
    axe, thrown, empty = (KINDS.index(kind) for kind in ("Axe", "Handaxe", "Unarmed"))
    row[thrown] = row[thrown] or row[axe]
    row[empty] = row[empty] or next((number for number in row if number), 0)
    return row


def code(numbers: dict[str, Any], found: list[Pose]) -> str:
    """Which animation goes with a look and a weapon, as C, in the order of figures.code()"""
    place = {(pose.look, pose.kind): OLD_POSES + i for i, pose in enumerate(found)}
    lines = ["/* Written by build.py from tables/. Do not edit. */", '#include "figures.h"', ""]
    lines += ["CONST_DATA u16 gPoses[][2][2][POSES] = {"]
    for job, look in numbers["look"].items():
        lines += [f"    {{ /* {job} */"]
        for who in figures.WHO:
            rows = (", ".join(map(str, _row(names, place))) for names in _named(job, look, who))
            lines.append(f"        {{ {', '.join(f'{{ {row} }}' for row in rows)} }},")
        lines.append("    },")
    return "\n".join([*lines, "    { { { 0 } } },", "};", ""])


def write(rom: Rom, symbols: dict[str, Symbol], found: list[Pose], keep: Path) -> None:
    if not found:
        return
    old = symbols["banim_data"].address
    table = bytearray(rom.read(old, OLD_POSES * POSE))
    with ProcessPoolExecutor() as pool:  # the first time takes most of a minute for one alone
        ready = list(pool.map(kept, found, [keep] * len(found)))
    for made in ready:
        sheets = [rom.append(lz77_pack(sheet)) for sheet in made.sheets]
        script, at = list(made.script), 0
        while at < len(script):
            shows = script[at] >> 24 == SHOW >> 24
            if shows:
                script[at + 1] = sheets[script[at + 1]]
            at += 3 if shows else 1
        modes = rom.append(struct.pack("<24I", *(begin * 4 for begin in made.modes), *[0] * (24 - len(made.modes))))
        parts = (struct.pack(f"<{len(script)}I", *script), made.right, made.left, made.colors)
        name = f"our{len(table) // POSE:03}".encode().ljust(12, b"\0")
        table += name + struct.pack("<5I", modes, *(rom.append(lz77_pack(part)) for part in parts))
    new = rom.append(bytes(table))
    for at in range(*POSE_CODE, 4):
        if rom.u32(at) == old:
            rom.write_u32(at, new)
