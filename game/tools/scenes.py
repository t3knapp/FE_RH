"""Paints the arenas: what each tile looks like, by the arena, the state it is in, what the rules call the tile, and
where it lies.

The rules keep a plain map: "sand", "water", "pillar". Here a tile knows its neighbors, so a pool has a rim and a pit
has cliffs. Every arena is painted as a whole screen of 240 by 160 for each of its views, and cut into tiles afterwards.
Marks, traps and whatever can break go on top. tools/arenas.py packs the result, and src/arena_looks.c picks from it.

The crowd has three pictures: sitting, and two in which one half of them is in the air.
"""

import random
from collections.abc import Callable, Iterable, Iterator
from functools import cached_property
from typing import Any

import sprites
from sprites import BOARDS, BROWN, COOL, FIRE, GOLD, MARBLE, MEAT, OCHER, RED, SAND, STONE, VIOLET, WATER, WOOD, Color

WIDE, HIGH = 15, 10  # tiles
SIZE = 16
FRAMES = 3
RINGS = 3
LANES = range(5, 10)  # where the lanes of Memory Lane are

Look = tuple[Color, ...]  # 16 by 16 dots, row by row
Spot = tuple[int, int]
Box = tuple[int, int, int, int]
Inks = dict[str, Color]

INSIDE = [(x, y) for y in range(1, HIGH - 1) for x in range(1, WIDE - 1)]
STONE_INKS: Inks = {**{k: STONE[k] for k in "abd"}, "h": STONE["hi"], "D": STONE["dd"]}
STRIPE_INKS: Inks = {"R": sprites.STRIPE}
SNARE_INKS: Inks = {"o": sprites.color("303848"), "k": GOLD["hi"]}
SPIKE_INKS: Inks = {"d": sprites.color("303848"), "w": sprites.color("e8f0f8"), "s": sprites.color("8890a8")}
CASE_INKS: Inks = {
    **{"o": STONE["dd"], "w": STONE["hi"], "g": sprites.GLASS, "y": GOLD["a"], "b": BROWN, "d": WOOD},
}
ARM_INKS: Inks = {
    **{"h": STONE["hi"], "k": STONE["d"], "y": GOLD["a"], "b": BROWN, "w": STONE["d"]},
    **{"r": RED[0], "R": RED[1]},
}


def ring_of(x: int, y: int) -> int:
    """0 for the tiles along the wall."""
    return min(x - 1, WIDE - 2 - x, y - 1, HIGH - 2 - y)


class Canvas:
    def __init__(self, wide: int = WIDE * SIZE, high: int = HIGH * SIZE) -> None:
        self.wide, self.high = wide, high
        self.rows: list[list[Color]] = [[STONE["dd"]] * wide for _ in range(high)]

    def dot(self, x: int, y: int, ink: Color, box: Box | None = None) -> None:
        if 0 <= x < self.wide and 0 <= y < self.high and (not box or box[0] <= x < box[2] and box[1] <= y < box[3]):
            self.rows[y][x] = ink

    def dots(self, spots: Iterable[Spot], ink: Color) -> None:
        for x, y in spots:
            self.dot(x, y, ink)

    def rect(self, left: int, top: int, right: int, bottom: int, ink: Color) -> None:
        left, right = max(left, 0), min(right, self.wide)
        for row in self.rows[max(top, 0) : max(bottom, 0)]:
            row[left:right] = [ink] * max(right - left, 0)

    def draw(self, rows: str, inks: Inks, x: int = 0, y: int = 0) -> None:
        """One of the sprites, with its corner here."""
        for down, row in enumerate(rows.split()):
            for across, letter in enumerate(row):
                if letter != ".":
                    self.dot(x + across, y + down, inks[letter])

    def cut(self, x: int, y: int) -> Look:
        rows = self.rows[y * SIZE : (y + 1) * SIZE]
        return tuple(dot for row in rows for dot in row[x * SIZE : (x + 1) * SIZE])

    @classmethod
    def tile(cls, look: Look) -> "Canvas":
        canvas = cls(SIZE, SIZE)
        canvas.rows = [[*look[y * SIZE : (y + 1) * SIZE]] for y in range(SIZE)]
        return canvas

    def recolor(self, change: Callable[[Color], Color]) -> None:
        known: dict[Color, Color] = {}
        for row in self.rows:
            for x, ink in enumerate(row):
                if ink not in known:
                    known[ink] = change(ink)
                row[x] = known[ink]


# ------------------------------------------------------------------------------------------------------- floors


def sand_tile(seed: int, kind: str = "plain") -> Canvas:
    r, tile = random.Random(seed), Canvas(SIZE, SIZE)
    tile.rect(0, 0, SIZE, SIZE, SAND["a"])
    for _ in range(5):
        x, y, long = r.randrange(1, 12), r.randrange(1, 15), r.randrange(2, 5)
        tile.rect(x, y, x + long, y + 1, SAND["b"])
        if r.random() < 0.6:
            tile.rect(x + 1, y - 1, x + 3, y, SAND["hi"])
    for _ in range(3):
        tile.dot(r.randrange(SIZE), r.randrange(SIZE), SAND["b"])
    if kind in ("steps", "back"):
        for x, y in ((3, 12), (7, 9), (6, 4), (10, 1)):
            y = 13 - y if kind == "back" else y
            for across, down, ink in ((0, 0, "d"), (1, 0, "d"), (0, 1, "b"), (1, 1, "d"), (0, 2, "b"), (1, -1, "hi")):
                tile.dot(x + across, y + down, SAND[ink])
    if kind == "stain":
        for y, left, right in ((6, 5, 9), (7, 4, 10), (8, 5, 9), (9, 6, 8)):
            tile.rect(left, y, right, y + 1, SAND["d"])
        tile.dots(((10, 9), (11, 5)), SAND["d"])
        tile.dots(((6, 7), (7, 7), (6, 8)), SAND["dd"])
    if kind == "stones":
        for x, y in ((4, 5), (11, 10), (9, 3)):
            tile.dot(x, y, SAND["hi"])
            tile.dots(((x + 1, y), (x, y + 1)), SAND["d"])
            tile.dot(x + 1, y + 1, SAND["dd"])
    return tile


PLAIN_SAND = [sand_tile(seed) for seed in (1, 12, 3, 14)]
OTHER_SAND = {kind: sand_tile(seed, kind) for kind, seed in (("steps", 5), ("back", 5), ("stain", 8), ("stones", 9))}


def sandy(to: Canvas, seed: int, special: dict[Spot, str], quiet: bool) -> None:
    """quiet: the same everywhere, for under a mark or a trap. That saves pieces."""
    r = random.Random(seed)
    for x, y in INSIDE:
        tile = OTHER_SAND[special[x, y]] if (x, y) in special else r.choice(PLAIN_SAND)
        for down, row in enumerate((PLAIN_SAND[0] if quiet else tile).rows):
            to.rows[y * SIZE + down][x * SIZE : (x + 1) * SIZE] = row


def slabs(to: Canvas, ink: Inks, seed: int, chance: float, quiet: bool) -> None:
    r = random.Random(seed)
    for tile_x, tile_y in INSIDE:
        x, y = tile_x * SIZE, tile_y * SIZE
        to.rect(x, y, x + SIZE, y + SIZE, ink["a"] if (tile_x + tile_y) % 2 else ink["b"])
        to.rect(x, y, x + SIZE, y + 1, ink["hi"])
        to.rect(x, y, x + 1, y + SIZE, ink["hi"])
        to.rect(x, y + SIZE - 1, x + SIZE, y + SIZE, ink["d"])
        to.rect(x + SIZE - 1, y, x + SIZE, y + SIZE, ink["d"])
        if r.random() < chance:
            across, down = x + r.randrange(3, 9), y + 3
            for _ in range(r.randrange(4, 9)):
                if not quiet:
                    to.dot(across, down, ink["d"])
                down += 1
                across += r.choice((0, 1, 0, -1))


def planks(to: Canvas, seed: int, quiet: bool) -> None:
    """The boards repeat every three tiles."""
    r = random.Random(seed)
    grain = [[(r.randrange(3, 44), r.randrange(4, 12), r.choice((2, 3, 5))) for _ in range(3)] for _ in range(6)]
    for number, y in enumerate(range(SIZE, (HIGH - 1) * SIZE, 8)):
        to.rect(SIZE, y, (WIDE - 1) * SIZE, y + 8, BOARDS["a"])
        to.rect(SIZE, y, (WIDE - 1) * SIZE, y + 1, BOARDS["hi"])
        to.rect(SIZE, y + 7, (WIDE - 1) * SIZE, y + 8, BOARDS["b"])
        if quiet:
            continue
        for x in range(SIZE, (WIDE - 1) * SIZE, 48):
            for start, long, down in grain[number % 6]:
                to.rect(x + start, y + down, min((WIDE - 1) * SIZE, x + start + long), y + down + 1, BOARDS["b"])
            joint = x + number % 3 * SIZE
            if joint < (WIDE - 1) * SIZE:
                to.rect(joint, y, joint + 1, y + 8, BOARDS["d"])
                to.dots(((joint + 2, y + 3), (joint - 2, y + 3)), BOARDS["d"])


# --------------------------------------------------------------------------------------- the stands and the wall


def person(to: Canvas, x: int, y: int, r: random.Random, box: Box, back: bool, up: bool) -> None:
    hair = r.choice(sprites.HAIR[:2] + sprites.HAIR)
    skin = r.choice((sprites.SKIN[0], *sprites.SKIN))
    lit, dark = r.choices(sprites.SHIRTS, (3, 2, 3, 2))[0]
    if hair is dark is BROWN:
        hair = STONE["dd"]
    side = 0 if back else r.choice((1, 3))
    arms = ((0,), (4,), (0, 4))[r.randrange(3)] if r.random() < 0.14 else ()
    if up:
        y, arms = y - 2 if y else y, (0, 4)  # there is no room above the top row
        to_feet = 8
    else:
        to_feet = 6
    for across in (1, 2, 3):
        to.dot(x + across, y, hair, box)
        to.dot(x + across, y + 1, hair if back else skin, box)
        to.dot(x + across, y + 2, skin, box)
    if back:
        to.dot(x + 1, y + 2, hair, box)
        to.dot(x + 3, y + 2, hair, box)
    else:
        to.dot(x + side, y + 1, hair, box)
        to.dot(x + 3, y + 2, sprites.SKIN[1], box)
    for across in range(5):
        to.dot(x + across, y + 3, dark if across in (0, 4) else lit, box)
        to.dot(x + across, y + 4, dark if across > 2 else lit, box)
        to.dot(x + across, y + 5, dark, box)
        if across in (1, 3):
            for down in range(6, to_feet):
                to.dot(x + across, y + down, dark, box)
    for across in arms:
        to.dot(x + across, y + 2, lit, box)
        to.dot(x + across, y + 1, lit, box)
        to.dot(x + across, y, skin, box)


def crowd_row(to: Canvas, y: int, xs: Iterable[int], r: random.Random, box: Box, frame: int, back: bool) -> None:
    to.rect(box[0], y + 6, box[2], y + 7, STONE["d"])
    for number, x in enumerate(xs):
        if r.random() < 0.94:
            person(to, x, y, r, box, back, frame != 0 and (number + y + frame) % 2 == 0)


def stands(
    to: Canvas, frame: int, seed: int, gates: Iterable[int], cloths: Iterable[int], cloth: tuple[Color, Color] = RED
) -> None:
    """The crowd on all four sides, and the wall that keeps the arena in."""
    wide, high = to.wide, to.high
    r = random.Random(seed)
    boxes: list[Box] = [(0, 0, wide, 7), (0, 7, 11, 149), (wide - 11, 7, wide, 149), (0, 149, wide, high)]
    for box in boxes:
        to.rect(*box, STONE["dd"])
    north = [x for x in range(0, wide, 6) if not any(gate - 5 < x < gate + 16 for gate in gates)]
    crowd_row(to, 0, north, r, boxes[0], frame, False)
    for y in range(7, 143, 7):
        crowd_row(to, y, (0, 6), r, boxes[1], frame, False)
        crowd_row(to, y, (wide - 11, wide - 5), r, boxes[2], frame, False)
    the_wall(to, gates, cloths, cloth)
    # Those in front may hide a bit of the wall when they jump
    south = (0, 146, wide, high)
    crowd_row(to, 149, range(0, wide, 6), r, south, frame, True)
    crowd_row(to, 155, range(-3, wide, 6), r, south, frame, True)


def the_wall(to: Canvas, gates: Iterable[int], cloths: Iterable[int], cloth: tuple[Color, Color]) -> None:
    wide = to.wide
    to.rect(11, 7, wide - 11, 9, STONE["hi"])
    to.rect(11, 9, wide - 11, 10, STONE["a"])
    to.rect(11, 10, wide - 11, 16, STONE["b"])
    to.rect(11, 15, wide - 11, 16, STONE["d"])
    for x in range(24, wide - 16, 16):
        to.rect(x, 10, x + 1, 15, STONE["d"])
    to.rect(11, 7, 13, 149, STONE["hi"])
    to.rect(13, 9, 15, 147, STONE["a"])
    to.rect(15, 12, 16, 145, STONE["d"])
    to.rect(wide - 13, 7, wide - 11, 149, STONE["a"])
    to.rect(wide - 15, 9, wide - 13, 147, STONE["hi"])
    to.rect(wide - 16, 12, wide - 15, 145, STONE["b"])
    to.rect(15, 144, wide - 15, 145, STONE["b"])
    to.rect(13, 145, wide - 13, 147, STONE["hi"])
    to.rect(11, 147, wide - 11, 148, STONE["a"])
    to.rect(11, 148, wide - 11, 149, STONE["d"])
    for x in gates:
        to.rect(x, 4, x + 16, 16, STONE["a"])
        to.rect(x + 1, 3, x + 15, 4, STONE["hi"])
        to.rect(x, 4, x + 1, 16, STONE["hi"])
        to.rect(x + 15, 4, x + 16, 16, STONE["d"])
        to.rect(x + 5, 5, x + 11, 6, STONE["dd"])
        to.rect(x + 3, 6, x + 13, 7, STONE["dd"])
        to.rect(x + 2, 7, x + 14, 16, STONE["dd"])
        for across in (4, 7, 10):
            to.rect(x + across, 6, x + across + 1, 16, STONE["b"])
        for y in (9, 13):
            to.rect(x + 2, y, x + 14, y + 1, STONE["b"])
    lit, dark = cloth
    for x in cloths:
        to.rect(x, 8, x + 10, 15, lit)
        to.rect(x + 8, 8, x + 10, 15, dark)
        to.rect(x, 8, x + 10, 9, OCHER)
        to.rect(x + 3, 10, x + 6, 13, OCHER)
        to.dot(x + 4, 11, lit)
        for across in (0, 1, 4, 5, 8, 9):
            to.dot(x + across, 15, dark if across > 7 else lit)


def shade(to: Canvas, ink: Color) -> None:
    """The wall's shadow on the floor."""
    to.rect(16, 16, to.wide - 16, 17, ink)
    to.rect(16, 16, 17, 144, ink)


# -------------------------------------------------------------------------------------- what is part of a floor


def block(to: Canvas, x: int, y: int) -> None:
    """A piece of wall that fighters walk around."""
    left, top, right, bottom = x * SIZE, y * SIZE, (x + 1) * SIZE, (y + 1) * SIZE
    to.rect(left, top, right, bottom - 6, STONE["a"])
    to.rect(left, top, right, top + 1, STONE["hi"])
    to.rect(left, top, left + 1, bottom - 6, STONE["hi"])
    to.rect(right - 1, top + 1, right, bottom - 6, STONE["b"])
    to.rect(left, bottom - 6, right, bottom - 1, STONE["b"])
    to.rect(left, bottom - 6, right, bottom - 5, STONE["d"])
    to.rect(left, bottom - 1, right, bottom, STONE["dd"])
    to.rect(right - 1, bottom - 6, right, bottom, STONE["d"])
    to.rect(left + 8, bottom - 5, left + 9, bottom - 1, STONE["d"])
    to.dots(((left + 5, top + 4), (left + 6, top + 5), (left + 11, top + 7)), STONE["b"])


def grate(to: Canvas, x: int, y: int, lit: bool) -> None:
    """A vent in the floor. A lit one burns next."""
    x, y = x * SIZE, y * SIZE
    to.rect(x + 1, y + 1, x + 15, y + 15, STONE["a"])
    to.rect(x + 1, y + 1, x + 15, y + 2, STONE["hi"])
    to.rect(x + 1, y + 1, x + 2, y + 15, STONE["hi"])
    to.rect(x + 14, y + 2, x + 15, y + 15, STONE["d"])
    to.rect(x + 2, y + 14, x + 15, y + 15, STONE["d"])
    to.rect(x + 3, y + 3, x + 13, y + 13, sprites.GLOW if lit else STONE["dd"])
    for down in (5, 8, 11):
        to.rect(x + 3, y + down - 1, x + 13, y + down + (down < 11), STONE["d"])
        to.rect(x + 3, y + down - 1, x + 13, y + down, STONE["b"])
    for down in (6, 9):
        to.rect(x + 5, y + down, x + 11, y + down + 1, FIRE["r"])
        to.rect(x + 7, y + down, x + 9, y + down + 1, FIRE["o"])


def flame(to: Canvas, x: int, bottom: int, high: int) -> None:
    for up in range(high):
        t = up / high
        wide = (3.6 * (1 - t) ** 0.75 if t > 0.25 else 2.9) * high / 11 + 0.4
        lean = round(1.2 * t * t * (1 if x % 2 else -1))
        for across in range(-6, 7):
            for ink, less, until in (("r", 0.0, 1.0), ("o", 1.1, 0.8), ("y", 2.2, 0.55)):
                if abs(across) <= wide - less and t < until:
                    to.dot(x + across + lean, bottom - up, FIRE[ink])


def flames(to: Canvas, x: int, y: int, under_wall: bool) -> None:
    for across, bottom, high in ((5, 6, 10), (10, 13, 13)) if y % 2 else ((10, 6, 10), (5, 13, 13)):
        flame(to, x * SIZE + across, y * SIZE + bottom, min(high, bottom + 1) if under_wall else high)


def brazier(to: Canvas, x: int) -> None:
    to.rect(x + 2, 10, x + 8, 12, STONE["dd"])
    to.rect(x + 1, 9, x + 9, 10, STONE["b"])
    to.rect(x + 4, 12, x + 6, 16, STONE["dd"])
    flame(to, x + 5, 8, 8)


def ripples(to: Canvas, x: int, y: int, r: random.Random) -> None:
    to.rect(x, y, x + SIZE, y + SIZE, WATER["b"])
    for _ in range(3):
        a, b = x + r.randrange(1, 9), y + r.randrange(3, 15)
        to.dots(((a, b), (a + 4, b)), WATER["a"])
        to.rect(a + 1, b - 1, a + 4, b, WATER["a"])
        if r.random() < 0.5:
            to.rect(a + 2, b - 1, a + 4, b, WATER["hi"])
    a, b = x + r.randrange(1, 8), y + r.randrange(4, 15)
    to.rect(a, b, a + 5, b + 1, WATER["d"])


def paving(to: Canvas, x: int, y: int, puddle: bool) -> None:
    to.rect(x, y, x + 16, y + 16, STONE["b"])
    to.rect(x, y + 7, x + 16, y + 8, STONE["d"])
    to.rect(x, y + 15, x + 16, y + 16, STONE["d"])
    to.rect(x + 7, y, x + 8, y + 7, STONE["d"])
    to.rect(x + 15, y + 8, x + 16, y + 16, STONE["d"])
    to.rect(x, y + 8, x + 15, y + 9, STONE["a"])
    to.rect(x, y, x + 7, y + 1, STONE["a"])
    to.rect(x + 8, y, x + 15, y + 1, STONE["a"])
    if puddle:
        a, b = x + 4, y + 9
        for down, left, right in ((0, 2, 5), (1, 0, 8), (2, 1, 9), (3, 4, 7)):
            to.rect(a + left, b + down, a + right, b + down + 1, WATER["b"])
        to.rect(a + 2, b + 1, a + 4, b + 2, WATER["a"])


def pool(to: Canvas, where: set[Spot], full: bool, quiet: bool) -> None:
    for tile_x, tile_y in where:
        x, y = tile_x * SIZE, tile_y * SIZE
        if full:
            ripples(to, x, y, random.Random(3 if quiet else 3 + (tile_x + 2 * tile_y) % 4))
        else:
            paving(to, x, y, not quiet and (3 * tile_x + 5 * tile_y) % 7 < 2)
    for tile_x, tile_y in where:
        x, y = tile_x * SIZE, tile_y * SIZE
        rim_above = (tile_x, tile_y - 1) not in where and tile_y > 1
        if rim_above:
            to.rect(x, y, x + 16, y + 2, STONE["hi"])
            to.rect(x, y + 2, x + 16, y + (3 if full else 6), STONE["d"])
            to.rect(x, y + (3 if full else 6), x + 16, y + (4 if full else 7), WATER["d"] if full else STONE["dd"])
        if (tile_x, tile_y + 1) not in where and tile_y < HIGH - 2:
            to.rect(x, y + 14, x + 16, y + 16, STONE["a"])
            to.rect(x, y + 14, x + 16, y + 15, STONE["hi"])
            if full:
                to.rect(x, y + 13, x + 16, y + 14, WATER["a"])
        top = y + 2 if rim_above else y
        if (tile_x - 1, tile_y) not in where:
            to.rect(x, y, x + 2, y + 16, STONE["hi"])
            to.rect(x + 2, top, x + (3 if full else 5), y + 16, WATER["d"] if full else STONE["d"])
        if (tile_x + 1, tile_y) not in where:
            to.rect(x + 14, y, x + 16, y + 16, STONE["a"])
            to.rect(x + 13, top, x + 14, y + 16, WATER["a"] if full else STONE["d"])
    for x, y in where:  # stone at the inner corners
        for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            if (x + dx, y) in where and (x, y + dy) in where and (x + dx, y + dy) not in where:
                left, top = x * SIZE + (0 if dx < 0 else 14), y * SIZE + (0 if dy < 0 else 14)
                to.rect(left, top, left + 2, top + 2, STONE["hi"] if dx < 0 else STONE["a"])


def pit(to: Canvas, where: set[Spot]) -> None:
    """Nothing is left there. What lies beside it ends in a broken cliff."""
    for x, y in where:
        to.rect(x * SIZE, y * SIZE, (x + 1) * SIZE, (y + 1) * SIZE, sprites.PIT)
    for tile_x, tile_y in where:
        x, y, r = tile_x * SIZE, tile_y * SIZE, random.Random(5 + tile_x % 2)
        if (tile_x, tile_y - 1) not in where:
            lit, dark = (STONE["d"], STONE["dd"]) if tile_y == 1 else (SAND["dd"], BROWN)
            for i in range(SIZE):
                jag = r.randrange(0, 3)
                to.rect(x + i, y, x + i + 1, y + 3 + jag, lit)
                to.rect(x + i, y + 3 + jag, x + i + 1, y + 7 + jag, dark)
                to.rect(x + i, y + 7 + jag, x + i + 1, y + 9 + jag + i % 3, sprites.PIT_EDGE)
        r = random.Random(7 + tile_y % 2)
        for dx in (-1, 1):
            if (tile_x + dx, tile_y) not in where and 0 < tile_x + dx < WIDE - 1:
                for i in range(SIZE):
                    for deep in range(r.randrange(1, 3)):
                        across = x + 15 - deep if dx > 0 else x + deep
                        to.dot(across, y + i, SAND["dd"] if deep else SAND["d"])
        r = random.Random(9 + tile_x % 2)
        if (tile_x, tile_y + 1) not in where and tile_y < HIGH - 2:
            for i in range(SIZE):
                to.rect(x + i, y + 16 - r.randrange(1, 3), x + i + 1, y + 16, SAND["hi"])


def chain(to: Canvas, *points: Spot) -> None:
    number = 0
    for (x0, y0), (x1, y1) in zip(points, points[1:], strict=False):
        long = max(abs(x1 - x0), abs(y1 - y0))
        for i in range(long + 1):
            x, y = round(x0 + (x1 - x0) * i / long), round(y0 + (y1 - y0) * i / long)
            if number % 4 < 3:
                to.rect(x, y, x + 2, y + 2, STONE["d"])
                to.dot(x, y, STONE["a"])
            else:
                to.dots(((x, y), (x + 1, y + 1)), STONE["dd"])
            number += 1


def bone(to: Canvas, x: int, y: int) -> None:
    to.rect(x, y, x + 7, y + 1, STONE["hi"])
    to.dots(((x - 1, y - 1), (x - 1, y + 1), (x + 7, y - 1), (x + 7, y + 1)), STONE["hi"])
    to.rect(x, y + 1, x + 7, y + 2, SAND["dd"])


def blood(to: Canvas, x: int, y: int, r: random.Random, size: int) -> None:
    for _ in range(size * 5):
        to.dot(round(x + r.gauss(0, size / 2)), round(y + r.gauss(0, size / 3.2)), MEAT["a"])
    for a in range(-size // 2, size // 2 + 1):
        for b in range(-size // 3, size // 3 + 1):
            if a * a / (size * size / 4) + b * b / (size * size / 9) <= 1:
                to.dot(x + a, y + b, MEAT["b"] if b > 0 and abs(a) < size / 3 else MEAT["a"])


def long_wall(to: Canvas, left: int, top: int, right: int, bottom: int) -> None:
    """Between the Twins."""
    to.rect(left, top, right, top + 14, STONE["a"])
    to.rect(left, top, right, top + 2, STONE["hi"])
    to.rect(left, top, left + 2, top + 14, STONE["hi"])
    to.rect(left + 4, top + 4, right - 4, top + 10, STONE["b"])
    to.rect(left + 4, top + 4, right - 4, top + 5, STONE["d"])
    to.rect(left + 4, top + 4, left + 5, top + 10, STONE["d"])
    to.rect(left, top + 14, right, top + 15, STONE["dd"])
    to.rect(left, top + 15, right, bottom, STONE["d"])
    for number, y in enumerate(range(top + 15, bottom - 1, 4)):
        to.rect(left, y + 3, right, y + 4, STONE["dd"])
        for x in range(left + (4 if number % 2 else 12), right, 16):
            to.rect(x, y, x + 1, y + 3, STONE["dd"])
        to.rect(left, y, right, y + 1, STONE["b"])
    to.rect(left, bottom - 1, right, bottom, STONE["dd"])
    to.rect(right, top + 4, right + 3, bottom + 3, COOL["d"])
    to.rect(left + 3, bottom, right, bottom + 3, COOL["d"])


def curtain(to: Canvas) -> None:
    for x in range(16, to.wide - 16):
        fold = (x - 16) % 8
        bottom = 18 + (3 if fold in (1, 2, 3) else 1 if fold in (0, 4) else 0)
        to.rect(x, 7, x + 1, SIZE, sprites.color("d07858") if fold == 1 else RED[0] if fold < 5 else RED[1])
        to.rect(x, SIZE, x + 1, bottom, RED[0] if fold < 5 else GOLD["d"])  # few colors where the floor has many
        to.dot(x, 7, GOLD["a"])
        to.dot(x, bottom - 1, GOLD["a"] if fold < 5 else GOLD["b"])
        to.dot(x, bottom, BOARDS["d"])


def dusk(ink: Color) -> Color:
    """Memory Lane is a memory: what was is seen at dusk. Fire is as bright as ever."""
    if ink in FIRE.values() or ink == sprites.GLOW:
        return ink
    light = (ink[0] * 3 + ink[1] * 5 + ink[2] * 2) / 10
    if ink in SAND.values():
        dim = light * 0.86, light * 0.76, light * 0.88
    else:
        dim = light * 0.84 + 6, light * 0.72 + 4, light * 0.86 + 12
    red, green, blue = (max(0, min(248, round(part))) & 0xF8 for part in dim)
    return red, green, blue


# --------------------------------------------------------------------------------------------------- the arenas

STAIN, STONES, STEPS, BACK = "stain", "stones", "steps", "back"
FOOTPRINTS: dict[str, tuple[int, dict[Spot, str]]] = {
    "colonnade": (
        7,
        {
            **{(4, 2): STEPS, (9, 7): BACK, (11, 3): STAIN, (3, 7): STONES, (10, 2): STONES},
            **{(12, 6): BACK, (11, 7): BACK, (7, 6): STAIN, (5, 7): STEPS},
        },
    ),
    "fire_lanes": (21, {(3, 3): STEPS, (11, 6): BACK, (12, 2): STONES, (2, 7): STONES, (4, 6): STAIN}),
    "cistern": (31, {(2, 3): STONES, (12, 6): STONES, (3, 5): STEPS, (11, 3): BACK}),
    "lions_chain": (41, {(3, 5): STEPS, (12, 4): BACK, (2, 2): STONES, (11, 8): STONES, (6, 2): STAIN}),
    "sinking_floor": (51, {(5, 3): STONES, (9, 6): STAIN, (8, 3): STEPS}),
    "butchers_yard": (71, {(3, 5): STEPS, (10, 3): BACK, (11, 5): STONES, (4, 8): STONES}),
}
BOTH, FOUR, TWO = (48, 176), (19, 83, 147, 211), (83, 147)
BLUE, WOODEN, PURPLE = (WATER["b"], WATER["d"]), (WOOD, BROWN), (VIOLET["a"], VIOLET["b"])
STANDS: dict[str, tuple[int, tuple[int, ...], tuple[int, ...], tuple[Color, Color]]] = {
    "colonnade": (11, BOTH, FOUR, RED),  # the seed of the crowd, gates, cloths and their colors
    "fire_lanes": (23, BOTH, TWO, RED),
    "cistern": (37, BOTH, FOUR, BLUE),
    "lions_chain": (43, BOTH, FOUR, RED),
    "sinking_floor": (53, BOTH, FOUR, RED),
    "trophy_hall": (67, BOTH, FOUR, WOODEN),
    "butchers_yard": (73, BOTH, TWO, RED),
    "hall_of_mirrors": (83, BOTH, FOUR, PURPLE),
    "big_stage": (97, (), (), RED),
}
EDGES = tuple(f"edge_{gone}" for gone in range(RINGS + 1))
VIEWS: dict[str, tuple[str, ...]] = {
    "cistern": ("dry", "wet"),
    "sinking_floor": EDGES,
    "trophy_hall": ("plain", *sprites.ARMS),  # of a full case: what it holds
    "big_stage": ("dark", "lit", "lit_nw", "lit_ne", "lit_sw", "lit_se"),  # of a tile: the light has round corners
    "memory_lane": ("pillars", "fire", *EDGES),
}
MEMORIES = {"pillars": "colonnade", "fire": "fire_lanes"}  # and the rest is the Sinking Floor
SHADOWS = {"trophy_hall": MARBLE["d"], "hall_of_mirrors": COOL["d"], "big_stage": BOARDS["d"]}  # else on sand
MARKS = {"marked": (sprites.STRIPES, STRIPE_INKS), "snare": (sprites.SNARE, SNARE_INKS)}
MARKS["spikes"] = (sprites.SPIKES, SPIKE_INKS)

# What else the rules call the same place later on
LATER = {"case": ("case_full",), "gate": ("gate_rattles",), "meat": ("bait",), "low": ("water",)}
OPEN = ("sand", "rubble", "low", "water", "lane_1", "lane_2")  # where a mark or a trap can be
CROWDED = ("big_stage", "memory_lane")  # so many different tiles that the floor under marks is plain
COMES_DOWN = ("pillar", "statue", "case", "meat")  # sand or rubble afterwards


class Scene:
    def __init__(self, name: str, arena: dict[str, Any]) -> None:
        self.name = name
        self.views = VIEWS.get(name, ("plain",))
        self.grid = [[arena["key"][letter] for letter in row] for row in arena["map"].split()]
        self.names = sorted({*arena["key"].values(), *arena.get("also", [])})
        self.shadow = SHADOWS.get(name, SAND["d"])
        self._floors: dict[tuple[str, str, int], Canvas] = {}
        self._looks: dict[tuple[str, str, int, int, int], Look] = {}

    def where(self, *kinds: str) -> set[Spot]:
        return {(x, y) for x, y in INSIDE if self.grid[y][x] in kinds}

    # ------------------------------------------------------------------ one tile

    def tile(self, view: str, name: str, x: int, y: int, frame: int = 0) -> Look:
        """frame: 1 and 2 are the crowd in the air."""
        frame = 0 if (x, y) in INSIDE else frame
        key = view, name, x, y, frame
        if key not in self._looks:
            self._looks[key] = self.paint(view, name, x, y, frame)
        return self._looks[key]

    def paint(self, view: str, name: str, x: int, y: int, frame: int) -> Look:
        if (x, y) not in INSIDE:
            return self.floor(view, "usual", frame).cut(x, y)
        parts = name.split("_")
        marks = [part for part in parts if part in MARKS]
        kind = "_".join(part for part in parts if part not in MARKS and part != "lit")
        floor = "aflame" if parts[-1] == "fire" else "usual"
        if marks and floor == "usual" or kind == "rubble":
            floor = (
                "lit" if kind.startswith("lane") and "marked" in marks else "quiet" if self.name in CROWDED else "usual"
            )
        canvas = Canvas.tile(self.floor(view, floor).cut(x, y))
        if self.name == "big_stage":
            self.shine(canvas, view)
        if "marked" in marks:
            canvas.draw(*MARKS["marked"])
        self.put(canvas, view, kind, x, y)
        for mark in marks:
            if mark != "marked":
                canvas.draw(*MARKS[mark])
        return canvas.cut(0, 0)

    def put(self, to: Canvas, view: str, kind: str, x: int, y: int) -> None:
        """What stands or lies on the floor."""
        shadow = self.shadow
        things: dict[str, list[tuple[str, Inks]]] = {
            "pillar": [(sprites.PILLAR, {**STONE_INKS, "s": shadow})],
            "rubble": [(sprites.RUBBLE, {**STONE_INKS, "s": shadow})],
            "lion": [
                (
                    sprites.LION,
                    {
                        **{
                            "o": STONE["dd"],
                            "c": STONE["dd"],
                            "k": STONE["dd"],
                            "g": STONE["a"],
                            "m": BROWN,
                            "t": BROWN,
                        },
                        **{"M": sprites.color("a86030"), "y": sprites.color("e0a850"), "b": sprites.color("b87838")},
                        **{"w": STONE["hi"], "h": STONE["hi"], "s": shadow},
                    },
                )
            ],
            "winch": [
                (
                    sprites.WINCH,
                    {
                        **{"o": STONE["dd"], "w": OCHER, "b": WOOD, "d": BROWN, "g": STONE["b"]},
                        **{"R": STONE["a"], "r": STONE["b"], "s": shadow},
                    },
                )
            ],
            "case": [(sprites.CASE, CASE_INKS)],
            "gate": [
                (
                    sprites.TRAPDOOR,
                    {
                        **{"h": STONE["a"], "a": STONE["b"], "d": STONE["d"], "D": STONE["dd"]},
                        **{"k": STONE["dd"], "g": STONE["b"]},
                    },
                )
            ],
            "meat": [
                (
                    sprites.HANGING,
                    {
                        **{"o": STONE["dd"], "d": WOOD, "b": WOOD, "g": STONE["a"], "s": shadow},
                        **{"m": MEAT["a"], "l": MEAT["hi"], "w": MEAT["w"]},
                    },
                )
            ],
            "bait": [
                (
                    sprites.BAIT,
                    {"o": STONE["dd"], "m": MEAT["a"], "l": MEAT["hi"], "w": MEAT["w"], "s": shadow},
                )
            ],
            "statue": [(sprites.STATUE, {**self.golden, "s": GOLD["b"]})],
        }
        for number, frame in ((1, VIOLET), (2, {"a": GOLD["a"], "b": GOLD["b"]})):
            inks = {
                "f": frame["b"],
                "F": frame["a"],
                "g": sprites.GLASS,
                "w": STONE["hi"],
                "o": STONE["dd"],
                "s": shadow,
            }
            things[f"mirror_{number}"] = [(sprites.MIRROR, inks)]
        things["gate_rattles"] = [*things["gate"], (sprites.AWAKE, {"R": sprites.STRIPE, "y": FIRE["y"]})]
        things["case_full"] = things["case"]
        if view in sprites.ARMS:
            things["case_full"] = [*things["case"], (sprites.ARMS[view], ARM_INKS)]
        if kind == "rubble" and self.grid[y][x] == "case":
            things["rubble"] = [(sprites.SHARDS, CASE_INKS)]
        elif kind == "rubble" and self.name == "big_stage":
            things["rubble"] = [(sprites.GOLDEN_RUBBLE, {**self.golden, "s": BOARDS["b"]})]

        thing = Canvas(SIZE, SIZE)
        thing.rows = [[*row] for row in to.rows]
        for rows, inks in things.get(kind, []):
            thing.draw(rows, {k: dusk(ink) for k, ink in inks.items()} if self.is_dusk else inks)
        if kind == "case":
            thing.rect(4, 9, 12, 11, STONE["d"])  # an empty stand
            thing.dots(((4, 3), (5, 3), (4, 4)), STONE["hi"])
        if kind == "pillar":
            thing.dots(sprites.CRACKS[(x + y) % 3], dusk(STONE["dd"]) if self.is_dusk else STONE["dd"])
        if kind == "statue":
            thing.rect(14, 12, 16, 16, shadow)
        to.rows = thing.rows

    @property
    def is_dusk(self) -> bool:
        return self.name == "memory_lane"

    @cached_property
    def golden(self) -> Inks:
        return {"o": GOLD["d"], "D": GOLD["d"], "h": GOLD["hi"], "a": GOLD["a"], "b": GOLD["b"], "d": GOLD["b"]}

    def shine(self, to: Canvas, view: str) -> None:
        """The light has a brighter color for each of the boards'."""
        if view == "dark":
            return
        up = {BOARDS[k]: ink for k, ink in sprites.LIT_BOARDS.items()}
        for y, row in enumerate(to.rows):
            for x, ink in enumerate(row):
                a = 9 - x if "w" in view else x - 6 if "e" in view else 0
                b = 9 - y if "n" in view else y - 6 if "s" in view[4:] else 0
                if view == "lit" or a <= 2 or b <= 2 or (a - 2) ** 2 + (b - 2) ** 2 <= 49:
                    row[x] = up.get(ink, ink)

    # ------------------------------------------------------------------ a whole floor

    def floor(self, view: str, how: str, frame: int = 0) -> Canvas:
        """how: usual, quiet for under marks, lit with every vent glowing, aflame with every lane burning."""
        key = view, how, frame
        if key not in self._floors:
            self._floors[key] = self.paint_floor(view, how, frame)
        return self._floors[key]

    def paint_floor(self, view: str, how: str, frame: int) -> Canvas:
        to, quiet, name = Canvas(), how == "quiet", self.name
        if name == "memory_lane":
            name = MEMORIES.get(view, "sinking_floor")
        if name == "trophy_hall":
            slabs(to, MARBLE, 61, 0.24, quiet)
        elif name == "hall_of_mirrors":
            slabs(to, COOL, 81, 0.12, quiet)
        elif name == "big_stage":
            planks(to, 91, quiet)
        else:
            sandy(to, *FOOTPRINTS[name], quiet)
        seed, gates, cloths, cloth = STANDS[name]
        stands(to, frame, seed, gates, cloths, cloth)
        shade(to, self.shadow)
        if name == "fire_lanes":
            self.lanes(to, how)
        elif name == "cistern":
            self.water_works(to, view == "wet", quiet)
        elif name == "lions_chain" and not quiet:
            chain(to, (150, 46), (138, 56), (121, 73))
            chain(to, (88, 112), (100, 96), (113, 75))
            bone(to, 150, 100)
            bone(to, 98, 46)
        elif name == "sinking_floor":
            gone = int(view[-1])
            pit(to, {(x, y) for x, y in INSIDE if ring_of(x, y) < gone})
        elif name == "butchers_yard" and not quiet:
            r = random.Random(9)
            for x, y, size in ((88, 58, 9), (152, 86, 10), (90, 134, 8), (118, 100, 6), (60, 90, 5), (180, 70, 5)):
                blood(to, x, y, r, size)
        elif name == "big_stage":
            curtain(to)
        walls = self.where("wall")
        if name == "hall_of_mirrors":
            xs, ys = sorted(x for x, _ in walls), sorted(y for _, y in walls)
            long_wall(to, xs[0] * SIZE, ys[0] * SIZE, (xs[-1] + 1) * SIZE, (ys[-1] + 1) * SIZE)
        else:
            for x, y in walls:
                block(to, x, y)
        if self.is_dusk:
            to.recolor(dusk)
        return to

    def lanes(self, to: Canvas, how: str) -> None:
        for x in (29, 69, 160, 200):
            brazier(to, x)
        for x, y in sorted(self.lane_spots):
            grate(to, x, y, how in ("lit", "aflame"))
        if how == "aflame":
            for x, y in sorted(self.lane_spots, key=lambda spot: (spot[0], spot[1])):
                flames(to, x, y, y == 1 or (x, y - 1) not in self.lane_spots)

    @cached_property
    def lane_spots(self) -> set[Spot]:
        if self.name == "memory_lane":
            return {(x, y) for x, y in INSIDE if x in LANES}
        return self.where("lane_1", "lane_2")

    def water_works(self, to: Canvas, full: bool, quiet: bool) -> None:
        pool(to, self.where("low"), full, quiet)
        x = 7 * SIZE  # where the water comes from, and where it goes
        to.rect(x, 4, x + 16, 16, STONE["a"])
        to.rect(x + 1, 3, x + 15, 4, STONE["hi"])
        to.rect(x + 3, 6, x + 13, 16, STONE["dd"])
        to.rect(x + 15, 4, x + 16, 16, STONE["d"])
        if full:
            to.rect(x + 4, 9, x + 12, 17, WATER["a"])
            to.rect(x + 6, 9, x + 7, 17, WATER["hi"])
            to.rect(x + 10, 10, x + 11, 17, WATER["hi"])
            to.rect(x + 4, 17, x + 12, 18, WATER["hi"])
        to.rect(x, 143, x + 16, 154, STONE["a"])
        to.rect(x, 143, x + 16, 144, STONE["hi"])
        to.rect(x + 2, 145, x + 14, 153, STONE["dd"])
        for across in (4, 7, 10):
            to.rect(x + across, 145, x + across + 1, 153, STONE["b"])

    # ------------------------------------------------------------------ everything there can be

    def can_be(self, view: str, name: str, x: int, y: int) -> bool:
        here = self.grid[y][x]
        if (x, y) not in INSIDE or here == "wall":
            return name == here
        parts = [part for part in name.split("_") if part not in MARKS]
        if "lit" in parts and name.startswith(("sand", "rubble")) != view.startswith("lit"):
            return False
        kind = "_".join(part for part in parts if part not in ("lit", "fire"))
        if self.name == "big_stage" and "lit" not in parts and kind in ("sand", "rubble") and view != "dark":
            return False
        if self.name == "trophy_hall":
            return (view == "plain") != (kind == "case_full") and self.on_ground(kind, here)
        if self.name == "cistern" and kind in ("low", "water"):
            return here == "low" and (kind == "water") == (view == "wet")
        if self.name == "memory_lane":
            if view == "fire":
                return kind == (("lane_1", "lane_2")[(x - LANES[0]) % 2] if x in LANES else "sand")
            if view != "pillars":
                return self.on_edge(view, kind, x, y)
        elif self.name == "sinking_floor":
            return self.on_edge(view, kind, x, y)
        return self.on_ground(kind, here)

    def on_edge(self, view: str, kind: str, x: int, y: int) -> bool:
        return kind == ("hole" if ring_of(x, y) < int(view[-1]) else "sand")

    def on_ground(self, kind: str, here: str) -> bool:
        if kind in ("sand", "rubble"):
            return here == "sand" or here in COMES_DOWN
        return kind == here or kind in LATER.get(here, ())

    def all_tiles(self) -> Iterator[tuple[tuple[str, str, int, int], Look]]:
        for view in self.views:
            for name in self.names:
                for y in range(HIGH):
                    for x in range(WIDE):
                        if self.can_be(view, name, x, y):
                            yield (view, name, x, y), self.tile(view, name, x, y)
