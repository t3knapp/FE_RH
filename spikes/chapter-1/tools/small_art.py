"""Two pictures the game keeps apart from the map: chapter titles, and the small faces in the
unit window. Both are put together from pictures already in the player's own game file."""

import struct

TITLE_SIZE, PORTRAIT_SIZE = 12, 28
WIDE, HIGH = 256, 16
TITLE_ROOM = 196  # the game's own titles are centred in this much of it

# Titles are cut out of the game's own, since they are pictures and there is no font for them:
# (which title, first column, last column + 1).
TITLES = {
    "Ch.1: The Vanguard": [
        (1, 57, 95),  # "Ch.1: "
        (3, 58, 83),  # "The "
        (36, 99, 113),  # "Va"
        (27, 126, 132),  # "n"
        (46, 66, 73),  # "g"
        (46, 86, 92),  # "u"
        (7, 149, 162),  # "ar"
        (27, 132, 140),  # "d"
    ],
    "Ch.2: Ladders": [
        (2, 40, 78),  # "Ch.2: "
        (25, 70, 87),  # "La"
        (8, 113, 120),  # "d"
        (8, 113, 120),  # "d"
        (8, 90, 109),  # "ers"
    ],
}

# Where the head is in a big portrait: left, top, size.
HEAD = (2, 6, 58)


def unpack_pixels(data, wide):
    """4 bits a pixel, in 8x8 tiles, to rows of numbers."""
    rows = [[0] * wide for _ in range(len(data) * 2 // wide)]
    for i, byte in enumerate(data):
        tile, offset = divmod(i, 32)
        x, y = tile % (wide // 8) * 8 + offset % 4 * 2, tile // (wide // 8) * 8 + offset // 4
        rows[y][x], rows[y][x + 1] = byte & 15, byte >> 4
    return rows


def pack_pixels(rows):
    out = bytearray()
    for top in range(0, len(rows), 8):
        for left in range(0, len(rows[0]), 8):
            for row in rows[top : top + 8]:
                out += bytes(row[x] | row[x + 1] << 4 for x in range(left, left + 8, 2))
    return bytes(out)


def title(words, rom, table, unpack):
    line = [[] for _ in range(HIGH)]
    for number, start, end in TITLES[words]:
        picture = unpack_pixels(unpack(rom, rom.u32(table + number * TITLE_SIZE)), WIDE)
        for row, source in zip(line, picture):
            row += source[start:end]
    left = (TITLE_ROOM - len(line[0])) // 2
    return pack_pixels([[0] * left + row + [0] * (WIDE - left - len(row)) for row in line])


def small_face(rom, table, number):
    """Shrink the head of a big portrait to the 32x32 picture some villagers never got."""
    entry = table + (number - 1) * PORTRAIT_SIZE
    sheet = unpack_pixels(rom.read(rom.u32(entry) + 4, 0x1000), WIDE)
    colours = struct.unpack("<16H", rom.read(rom.u32(entry + 8), 32))
    colours = [(c & 31, c >> 5 & 31, c >> 10 & 31) for c in colours]
    portrait = [sheet[y][:64] for y in range(32)] + [sheet[y][64:128] for y in range(32)]

    left, top, size = HEAD
    small = []
    for y in range(32):
        row = []
        for x in range(32):
            weights = {}
            y0, y1, x0, x1 = (v * size / 32 for v in (y, y + 1, x, x + 1))
            for sy in range(int(y0), min(size, int(y1) + 1)):
                for sx in range(int(x0), min(size, int(x1) + 1)):
                    share = (min(y1, sy + 1) - max(y0, sy)) * (min(x1, sx + 1) - max(x0, sx))
                    if share > 0:
                        pixel = portrait[top + sy][left + sx]
                        weights[pixel] = weights.get(pixel, 0) + share
            total = sum(weights.values())
            if weights.get(0, 0) * 2 >= total:
                row.append(0)
                continue
            weights.pop(0, None)
            total = sum(weights.values())
            mean = [sum(colours[p][i] * w for p, w in weights.items()) / total for i in range(3)]
            row.append(min(range(1, 16), key=lambda p: sum((a - b) ** 2 for a, b in zip(colours[p], mean))))
        small.append(row)
    return pack_pixels(small)
