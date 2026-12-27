"""Add our own pictures from art.txt to the game's castle tile set.

The game draws its map from 16 by 16 dot tiles. Each is four 8 by 8 pieces, and each piece
picks one of ten sets of 16 colours. The castle tile set uses the first five; the other five
are for fog, which this chapter does not have. So our pictures take those colour sets, and
the pieces and tile numbers that our map leaves unused.
"""

import struct

ANIMATED = range(0x100, 0x140)  # the game redraws these pieces to make water move
OWN_SETS = range(5, 10)
WATER = 0xB4
GRASS = 0x42

# What the letters in art.txt mean.
COLOURS = {
    "o": 0x241C2C,
    "w": 0xF8F4F0,
    "l": 0xB8B0C0,
    "g": 0x78708C,
    "t": 0xD09858,
    "b": 0x986038,
    "k": 0x4C3030,
    "r": 0xC03840,
    "d": 0x802838,
    "y": 0xF8D858,
    "f": 0xF08028,
    "s": 0x3878D0,
    "e": 0x388840,
    "G": 0x78C050,
}


def gba(rgb):
    return (rgb >> 19 & 31) | (rgb >> 11 & 31) << 5 | (rgb >> 3 & 31) << 10


def distance(a, b):
    return sum(((a >> s & 31) - (b >> s & 31)) ** 2 for s in (0, 5, 10))


def read_art(path):
    art, name = {}, None
    for line in path.read_text().splitlines():
        if line.startswith("## "):
            name = line[3:].strip()
            art[name] = []
        elif line and not line.startswith("#"):
            art[name].append(line)
    for name, rows in art.items():
        assert [len(r) for r in rows] == [16] * 16, f"{name} in art.txt is not 16 by 16"
    return art


class TileSet:
    """The game's tile set: its pieces, which pieces and colours make a tile, and the colours."""

    def __init__(self, pieces, config, colours, water_colours):
        self.pieces = pieces
        self.config = bytearray(config)
        self.colours = list(struct.unpack("<160H", colours))
        blank = self.entries(0xC4)
        self.free_tiles = [n for n in range(0x100, 1024) if self.entries(n) == blank]
        self.sets = {}  # colour set number by name
        self.new_pieces = {}
        self.ours = set()  # tiles made of new pieces
        # Water shares its colours with grass, so it moves to a set of its own.
        self.colours[OWN_SETS[0] * 16 : OWN_SETS[0] * 16 + 16] = [
            c & 31 | (c >> 5 & 31) * 5 // 8 << 5 | (c >> 10 & 31) * 7 // 8 << 10  # deeper than the palace pools
            for c in struct.unpack("<16H", water_colours[:32])
        ]
        self.sets["water"] = OWN_SETS[0]

    def entries(self, tile):
        return struct.unpack_from("<4H", self.config, tile * 8)

    def dots(self, tile, own_set=None):
        """The tile as 16 rows of 16 colours."""
        rows = [[0] * 16 for _ in range(16)]
        for part, entry in enumerate(self.entries(tile)):
            piece = self.pieces[(entry & 0x3FF) * 32 :][:32]
            colours = entry >> 12 if own_set is None else own_set
            for y in range(8):
                for x in range(8):
                    fx, fy = 7 - x if entry & 0x400 else x, 7 - y if entry & 0x800 else y
                    dot = piece[fy * 4 + fx // 2] >> (4 * (fx % 2)) & 15
                    rows[part // 2 * 8 + y][part % 2 * 8 + x] = self.colours[colours * 16 + dot]
        return rows

    def clone(self, tile, terrain, own_set=None):
        """The same picture under a new number, so that it can be another kind of ground."""
        number = self.free_tiles.pop(0)
        entries = self.entries(tile)
        if own_set is not None:
            entries = [e & 0x0FFF | own_set << 12 for e in entries]
        struct.pack_into("<4H", self.config, number * 8, *entries)
        self.config[0x2000 + number] = terrain
        return number

    def mirrored(self, tile):
        a, b, c, d = (e ^ 0x400 for e in self.entries(tile))
        number = self.clone(tile, self.config[0x2000 + tile])
        struct.pack_into("<4H", self.config, number * 8, b, a, d, c)
        return number

    def add(self, rows, set_name, terrain):
        """A new tile from 16 rows of 16 colours."""
        if set_name not in self.sets:
            number = self.sets[set_name] = OWN_SETS[len(self.sets)]
            self.colours[number * 16 : number * 16 + 16] = [0x8000] * 16  # no colour looks like this
        first = self.sets[set_name] * 16
        table = self.colours[first : first + 16]
        for colour in sorted({c for row in rows for c in row}):
            if colour not in table[1:]:
                assert 0x8000 in table[1:], f"the {set_name} pictures use more than 15 colours"
                table[table.index(0x8000, 1)] = colour
        self.colours[first : first + 16] = table
        number = self.free_tiles.pop(0)
        for part in range(4):
            piece = bytearray()
            for y in range(8):
                line = rows[part // 2 * 8 + y][part % 2 * 8 :][:8]
                dots = [table.index(c, 1) for c in line]
                piece += bytes(dots[x] | dots[x + 1] << 4 for x in (0, 2, 4, 6))
            at = self.new_pieces.setdefault(bytes(piece), len(self.new_pieces))
            struct.pack_into("<H", self.config, (number * 4 + part) * 2, at | self.sets[set_name] << 12)
        self.config[0x2000 + number] = terrain
        self.ours.add(number)
        return number

    def simplified(self, tile, count):
        """The tile's dots in only its most common colours, and those colours."""
        rows = self.dots(tile)
        kept = sorted({c for row in rows for c in row}, key=lambda c: (-sum(row.count(c) for row in rows), c))[:count]
        return [[min(kept, key=lambda k: distance(k, c)) for c in row] for row in rows], kept

    def picture(self, sprite, floor, set_name, terrain, floor_colours=5):
        """One of the pictures in art.txt, on top of a floor. Together a set has 15 colours."""
        behind, _ = self.simplified(floor, floor_colours)
        rows = [
            [behind[y][x] if dot == "." else gba(COLOURS[dot]) for x, dot in enumerate(line)]
            for y, line in enumerate(sprite)
        ]
        return self.add(rows, set_name, terrain)

    def shore(self, land, terrain):
        """Water with a bank on the sides in `land` (1 north, 2 east, 4 south, 8 west)."""
        water = self.dots(WATER, self.sets["water"])
        grass, kept = self.simplified(GRASS, 4)
        bank = gba(0x907850)
        first = self.sets["water"] * 16
        for unused, colour in zip((1, 2, 4, 14, 15), [bank, *kept]):  # the water does without these
            self.colours[first + unused] = colour

        rows = [list(row) for row in water]
        for y in range(16):
            for x in range(16):
                sides = [(1, y, x), (2, 15 - x, y), (4, 15 - y, x), (8, x, y)]
                depth = min((d - (along // 2 * 5 % 3 == 0) for side, d, along in sides if land & side), default=99)
                if depth < 3:
                    rows[y][x] = grass[y][x]
                elif depth < 5:
                    rows[y][x] = bank
        return self.add(rows, "water", terrain)

    def finish(self, used):
        """Place our pieces where the map leaves room. Returns config, colours, pieces, places."""
        own = self.new_pieces
        taken = set(ANIMATED)
        for tile in set(used) - self.ours:
            taken |= {e & 0x3FF for e in self.entries(tile)}
        room = [n for n in range(1024) if n not in taken][: len(own)]
        assert len(room) == len(own), "no room left for our pictures"
        for tile in self.ours:
            entries = [e & 0xF000 | room[e & 0x3FF] for e in self.entries(tile)]
            struct.pack_into("<4H", self.config, tile * 8, *entries)
        colours = [0 if c == 0x8000 else c for c in self.colours]
        return bytes(self.config), struct.pack("<160H", *colours), b"".join(own), room
