"""Turn map.txt into the game's map format.

The castle uses the game's tile set 3 with the colours of Renais castle (chapter 16). Only
tile numbers live here; those pictures stay in the ROM. Our own furniture is in art.txt.
"""

import random

import art

# Terrain ids, from the decomp's include/constants/terrains.h
PLAINS, FOREST, THICKET, FLOOR, WALL_DAMAGED, RUBBLE = 0x01, 0x0C, 0x0D, 0x17, 0x1B, 0x1C
RIVER, BLOCKED, RUINS_VISIT, BARREL, STAIRS_GROUND = 0x10, 0x2E, 0x37, 0x39, 0x2D

GATE_LEFT, GATE_RIGHT = 0x1A1, 0x1A2
CHEST_SHUT, CHEST_OPEN = 0x21, 0x01
RUBBLE_TILES = [0x349, 0x34A, 0x34B, 0x34C, 0x369, 0x36A, 0x36B, 0x36C]
GRASS = [0x42, 0x43, 0x62, 0x63, 0x82, 0x83]
TREES = [0xC2, 0xC3, 0xE0]
PILLAR = 0x2CF
STAIRS = {"left": 0x1C4, "middle": 0x1C6, "right": 0x1C5}
POST, POST_FACE, POST_FOOT = 0x1E4, 0x32A, 0x224
WALL_DOWN = 0x22A  # a wall's top that carries on southwards

# What the chapter's own copy of the tile set calls these tiles.
TERRAIN_OVERRIDES = {
    GATE_LEFT: WALL_DAMAGED,
    GATE_RIGHT: WALL_DAMAGED,
    CHEST_SHUT: RUINS_VISIT,
    **{t: RUBBLE for t in RUBBLE_TILES},
}

# Our own pictures: the letter in map.txt, the picture in art.txt, the ground behind it, which
# pictures it shares its colours with, and what kind of terrain it is.
BLUE_FLOOR, COBBLES = 0x311, 0x335
PICTURES = {
    "b": ("BED", BLUE_FLOOR, "rooms", BLOCKED),
    "e": ("BED_FULL", BLUE_FLOOR, "rooms", BLOCKED),
    "t": ("TABLE", BLUE_FLOOR, "rooms", BLOCKED),
    "S": ("SHELF", BLUE_FLOOR, "rooms", BLOCKED),
    "X": ("CRATE", BLUE_FLOOR, "rooms", BLOCKED),
    "B": ("BARREL", BLUE_FLOOR, "rooms", BARREL),
    "x": ("WRECK", BLUE_FLOOR, "rooms", BLOCKED),
    "f": ("FORGE", COBBLES, "yard", BLOCKED),
    "a": ("ANVIL", COBBLES, "yard", BLOCKED),
    "R": ("RACK", COBBLES, "yard", BLOCKED),
    "w": ("WELL", COBBLES, "yard", BLOCKED),
    "i": ("BRAZIER", COBBLES, "yard", BLOCKED),
    "y": ("DUMMY", COBBLES, "yard", BLOCKED),
    "(": ("CART_FRONT", COBBLES, "yard", BLOCKED),
    ")": ("CART_BACK", COBBLES, "yard", BLOCKED),
    "l": ("TIMBER", COBBLES, "yard", BLOCKED),
    "h": ("HERBS", art.GRASS, "grass", BLOCKED),
    "n": ("FLOWERS", art.GRASS, "grass", BLOCKED),
    "A": ("TENT", 0x2D4, "camp", BLOCKED),
    "v": ("BURNED", art.GRASS, "grass", BLOCKED),
    "L": ("LADDER", 0x1CA, "camp", STAIRS_GROUND),  # over a wall that runs north to south
}
OUTDOORS = {"B": COBBLES, "X": COBBLES}  # these also stand in the courtyard
ROCKS = ("ROCKS", art.GRASS, "grass", RUBBLE)

# Tops of walls, by which neighbours carry the wall on: 1 north, 2 east, 4 south, 8 west.
WALL = {
    3: 0x228,
    5: 0x1CA,
    6: 0x208,
    7: 0x20D,
    9: 0x229,
    10: 0x1AA,
    11: 0x1AA,
    12: 0x209,
    13: 0x1ED,
    14: 0x1AA,
    15: 0x1AA,
}
ROAD = {
    0: 0x2D4,
    1: 0x2D7,
    2: 0x2D8,
    3: 0x319,
    4: 0x2D7,
    5: 0x2D7,
    6: 0x2F9,
    8: 0x2D8,
    9: 0x31A,
    10: 0x2D8,
    11: 0x2B9,
    12: 0x2FA,
    13: 0x2DA,
    14: 0x299,
    15: 0x2D4,
}
# The hall window and carpet, by distance from the throne: (across, down).
WINDOW = [
    [0x247, 0x3BB, 0x3BC, 0x3BD, 0x247],
    [0x267, 0x3DB, 0x3DC, 0x3DD, 0x267],
    [0x307, 0x3D9, 0x3F7, 0x3DA, 0x307],
]
CARPET = {"top": [0x290, 0x270, 0x2AE], "middle": [0x254, 0x271, 0x274], "bottom": [0x2B0, 0x273, 0x2B1]}

YARD = "qwRafily()"


def read_grid(path):
    rows = path.read_text().split()
    assert len({len(r) for r in rows}) == 1, "every row of map.txt must be the same length"
    assert len(rows) * len(rows[0]) < 1024, "the game's map buffer holds 1,023 tiles"
    return rows


# How the map changes in chapter 2: the west wall repaired, and a ladder against a wall.
WALL_SPOT, WALL_GAPS = (5, 10, 3, 5), [(6, 11), (6, 12), (6, 13)]  # left, top, width, height
LADDER_WEST, LADDER_EAST = (6, 12), (25, 16)


def choose_tiles(rows, tiles, pictures):
    """Tile numbers for every spot of the map, for the repaired west wall, and for a ladder
    and a barricade.

    Adds the ones we need to the tile set.
    """
    rng = random.Random(8)  # fixed, so the map looks the same every build
    height, width = len(rows), len(rows[0])
    throne = next((x, y) for y, row in enumerate(rows) for x, c in enumerate(row) if c == "H")
    made = {}

    for tile, terrain in TERRAIN_OVERRIDES.items():
        tiles.config[0x2000 + tile] = terrain

    def at(x, y):
        return rows[y][x] if 0 <= x < width and 0 <= y < height else " "

    def joined(x, y, kinds):
        around = [(x, y - 1), (x + 1, y), (x, y + 1), (x - 1, y)]
        return sum(1 << i for i, (a, b) in enumerate(around) if at(a, b) in kinds)

    def once(key, make):
        if key not in made:
            made[key] = make()
        return made[key]

    def is_post(x, y):
        if at(x, y) != "#":
            return False
        tops = joined(x, y, "#")
        ends_here = at(x, y + 1) not in "#FW"
        beside_gate = "G" in (at(x + 1, y), at(x - 1, y))
        return beside_gate or tops not in WALL or (at(x, y + 1) == "F" and tops != 10) or (ends_here and tops != 10)

    def in_yard(x, y):
        """Whether this spot belongs to the cobbled courtyard rather than a room."""
        return any(at(x + dx, y + dy) in YARD for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)))

    def wall_top(x, y):
        return POST if is_post(x, y) else WALL[joined(x, y, "#")]

    def wall_face(x, y):
        if is_post(x, y - 1):
            return POST_FACE
        return 0x363 if at(x - 1, y) != "F" else 0x362

    def blue_floor(x, y):
        if at(x, y - 1) == "#" and is_post(x, y - 1) or at(x, y - 1) == "F" and is_post(x, y - 2):
            return POST_FOOT
        if at(x, y - 1) == "P":
            return 0x30F
        beside, below = at(x - 1, y) in ("#", "F"), at(x, y - 1) in ("#", "F", "W")
        return {(0, 0): 0x311, (1, 0): 0x310, (0, 1): 0x312, (1, 1): 0x313}[beside, below]

    def cobbles(x, y):
        if at(x, y - 1) == "P":
            return 0x32D
        if at(x - 1, y) in ("#", "F"):
            return 0x334 if at(x, y - 1) not in ("#", "F") else 0x337
        return rng.choice([0x338, 0x339] if at(x, y - 1) in ("#", "F") else [0x335, 0x336])

    def tile(x, y):
        c = rows[y][x]
        across, down = x - throne[0], y - throne[1]
        if c == "#":
            return wall_top(x, y)
        if c == "F":
            return wall_face(x, y)
        if c == "W":
            return WINDOW[down + 3][across + 2]
        if c in "cH":
            part = "top" if down == 0 else "middle" if at(x, y + 1) == "c" else "bottom"
            return CARPET[part][across + 1]
        if c == "s":
            return STAIRS["left" if at(x - 1, y) != "s" else "right" if at(x + 1, y) != "s" else "middle"]
        if c == "G":
            return GATE_LEFT if at(x + 1, y) == "G" else GATE_RIGHT
        if c == "~":
            land = sum(
                1 << i for i, c in enumerate((at(x, y - 1), at(x + 1, y), at(x, y + 1), at(x - 1, y))) if c not in "~ "
            )
            if land:
                return once(("shore", land), lambda: tiles.shore(land, RIVER))
            return once("water", lambda: tiles.clone(art.WATER, RIVER, tiles.sets["water"]))
        if c in "=M":
            sides = joined(x, y, "=MGA ")
            return once("road side", lambda: tiles.mirrored(ROAD[13])) if sides == 7 else ROAD[sides]
        if c == "r":
            if at(x, y - 1) in "#_rC" or at(x + 1, y) in "#_rC":
                return rng.choice(RUBBLE_TILES)
            name, ground, colours, terrain = ROCKS
        elif c in PICTURES:
            name, ground, colours, terrain = PICTURES[c]
            if c in OUTDOORS and in_yard(x, y):
                ground, colours = OUTDOORS[c], "yard"
        else:
            if c == "_":
                return blue_floor(x, y)
            if c == "q":
                return cobbles(x, y)
            if c == "T":
                return rng.choice(TREES)
            if c == "^":
                tree = rng.choice(TREES)
                return once(("thicket", tree), lambda: tiles.clone(tree, THICKET))
            return {"P": PILLAR, "N": 0x28F, "C": CHEST_SHUT}.get(c) or rng.choice(GRASS)
        floor_colours = 4 if c == "L" else 5  # the ladder shares its colours with two other things
        return once((name, ground), lambda: tiles.picture(pictures[name], ground, colours, terrain, floor_colours))

    grid = [[tile(x, y) for x in range(width)] for y in range(height)]

    def with_changes(letter, spots):
        return ["".join(letter if (x, y) in spots else c for x, c in enumerate(row)) for y, row in enumerate(rows)]

    rows = with_changes("#", WALL_GAPS)
    left, top, wide, high = WALL_SPOT
    wall = [tile(x, y) for y in range(top, top + high) for x in range(left, left + wide)]
    rows = with_changes("L", [LADDER_WEST])
    ladder = tile(*LADDER_WEST)
    barricade = tiles.picture(pictures["BARRICADE"], COBBLES, "yard", WALL_DAMAGED)
    return grid, wall, ladder, barricade


def map_bytes(tiles):
    """Width, height, then one 16-bit value per tile (the tile number times four)."""
    out = bytearray([len(tiles[0]), len(tiles)])
    for row in tiles:
        for t in row:
            out += (t * 4).to_bytes(2, "little")
    return bytes(out)
