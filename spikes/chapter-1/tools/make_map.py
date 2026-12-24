"""Turn map.txt into the game's map format.

Only tile numbers live here. The pictures those numbers point at stay in the ROM.
The castle uses the game's tile set 9 (asset 108), the one from Ephraim's chapter 10.
"""

import random

# Terrain ids, from the decomp's include/constants/terrains.h
WALL_DAMAGED, RUBBLE, BLOCKED, RUINS_VISIT = 0x1B, 0x1C, 0x2E, 0x37

GATE_LEFT, GATE_RIGHT = 0x36E, 0x36F
CHEST_SHUT, CHEST_OPEN = 0x21, 0x01
THRONE = 0x370
INFIRMARY = 0x3D1
FLOOR, FLOOR_SHADED, FLOOR_PATH = 0x3EF, 0x3AF, 0x3DC
RUBBLE_TILES = [0x1BA, 0x1BB, 0x1DA, 0x1DB, 0x1FA, 0x1FB]
GRASS = [0x42, 0x43, 0x62, 0x63]
TREE = 0xC5
BURNED_HOUSE = 0x3E0
THICKET = [[0x100, 0x101], [0x120, 0x121]]  # nobody can walk through these

# What the chapter's own copy of the tile set calls these tiles.
TERRAIN_OVERRIDES = {
    GATE_LEFT: WALL_DAMAGED,
    GATE_RIGHT: WALL_DAMAGED,
    CHEST_SHUT: RUINS_VISIT,
    BURNED_HOUSE: BLOCKED,
    **{t: RUBBLE for t in RUBBLE_TILES},
}

# Which neighbours continue the shape: 1 north, 2 east, 4 south, 8 west.
WALL = {
    0: 0x2F9,
    1: 0x2F9,
    2: 0x2FA,
    3: 0x33D,
    4: 0x31F,
    5: 0x31F,
    6: 0x31D,
    7: 0x31D,
    8: 0x2D9,
    9: 0x33E,
    10: 0x2FD,
    11: 0x2FD,
    12: 0x31E,
    13: 0x31E,
    14: 0x2FD,
    15: 0x2FD,
}
RIVER = {
    0: 0x299,
    1: 0x298,
    2: 0x21A,
    3: 0x274,
    4: 0x239,
    5: 0x298,
    6: 0x254,
    7: 0x25C,
    8: 0x21A,
    9: 0x275,
    10: 0x21A,
    11: 0x27B,
    12: 0x255,
    13: 0x25D,
    14: 0x25A,
    15: 0x27E,
}
ROAD = {
    0: 0x3FB,
    1: 0x3FC,
    2: 0x3DB,
    3: 0x37C,
    4: 0x39E,
    5: 0x39E,
    6: 0x3BB,
    7: 0x3B9,
    8: 0x3BE,
    9: 0x3FE,
    10: 0x3BE,
    11: 0x3DD,
    12: 0x3BD,
    13: 0x3DE,
    14: 0x3BC,
    15: 0x3DC,
}

INSIDE = "_rHNC"


def read_grid(path):
    rows = path.read_text().split()
    assert len({len(r) for r in rows}) == 1, "every row of map.txt must be the same length"
    assert len(rows) * len(rows[0]) < 1024, "the game's map buffer holds 1,023 tiles"
    return rows


def in_castle(x, y):
    return 6 <= x <= 25 and 2 <= y <= 18


def choose_tiles(rows):
    rng = random.Random(8)  # fixed, so the map looks the same every build
    height, width = len(rows), len(rows[0])

    def at(x, y):
        return rows[y][x] if 0 <= x < width and 0 <= y < height else None

    def joined(x, y, kinds):
        around = [(x, y - 1), (x + 1, y), (x, y + 1), (x - 1, y)]
        return sum(1 << i for i, (a, b) in enumerate(around) if at(a, b) is None or at(a, b) in kinds)

    def tile(x, y):
        c = rows[y][x]
        if c == "#":
            return WALL[joined(x, y, "#G")]
        if c == "G":
            return GATE_LEFT if at(x + 1, y) == "G" else GATE_RIGHT
        if c == "~":
            return RIVER[joined(x, y, "~")]
        if c == "=" and in_castle(x, y):
            return FLOOR_PATH
        if c in "=M":
            return ROAD[joined(x, y, "=MG")]
        if c == "_":
            return FLOOR_SHADED if at(x - 1, y) == "#" else FLOOR
        if c == "r":
            return rng.choice(RUBBLE_TILES)
        return {
            "H": THRONE,
            "N": INFIRMARY,
            "C": CHEST_SHUT,
            "T": TREE,
            "v": BURNED_HOUSE,
            "^": THICKET[y % 2][x % 2],
        }.get(c) or rng.choice(GRASS)

    return [[tile(x, y) for x in range(width)] for y in range(height)]


def map_bytes(tiles):
    """Width, height, then one 16-bit value per tile (the tile number times four)."""
    out = bytearray([len(tiles[0]), len(tiles)])
    for row in tiles:
        for t in row:
            out += (t * 4).to_bytes(2, "little")
    return bytes(out)
