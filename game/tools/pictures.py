"""Turning pictures/*.txt, small drawings of ours in letters, into tiles for figures on the screen.

    K = 1 281820     the letter K is color 1 of the set, and this is how red, green and blue it is. Without the last
                     part, the set is one that the game already has. "." is see-through
    ## THUMB_UP      a picture, called gPicture_THUMB_UP in the code. Rows of letters follow
    # anything       a note, also behind a line

A file whose colors are all given is a set of its own: gColors_ and the name of the file.

A set with more than 15 colors is a scene, 240 by 160: a picture behind everything, up to 62 colors, and its frames if
it moves. It is called gScene_ and the name of the file. A row that is only "=" is the one of the first frame.

A face has a picture of its name, and two more that end in _TALKS and _BLINKS. Where those belong is in NAME_MOUTH_LEFT,
_MOUTH_TOP, _EYES_LEFT and _EYES_TOP, in tiles, and each is 4 by 2 tiles. _SMALL is made of it, 32 by 32 dots.
If there is a portrait called like the file among those that aren't ours (portraits.py), it takes the place of the face,
and the rest of the file gets its colors.
"""

from pathlib import Path
from typing import NamedTuple

import portraits

SCENE_COLORS = 64  # where a scene's colors begin among the screen's 256. Words and boxes have those before
SCENE_WIDE, SCENE_HIGH = 240, 160
SCENE_TILES = 512  # as many as fit in their part of the memory for pictures
FACE_PARTS = "TALKS", "BLINKS"


class Set(NamedTuple):
    colors: dict[int, int]  # as the screen wants them
    pictures: dict[str, list[list[int]]]  # rows of color numbers

    @property
    def is_scene(self) -> bool:
        return max(self.colors, default=0) > 15


class Scene(NamedTuple):
    places: list[int]  # which tile is where, row by row. The moving ones have the first numbers
    moving: int
    frames: list[list[int]]  # the moving tiles, for each frame
    still: list[int]


def read(path: Path) -> Set:
    letters = {".": 0}
    found = Set({}, {})
    rows: list[list[int]] = []
    for number, line in enumerate(path.read_text().splitlines(), 1):
        name = line[3:] if line.startswith("## ") else ""
        words = (name or line).split("#")[0].split()
        if name:
            rows = found.pictures.setdefault(words[0], [])
        elif len(words) >= 3 and words[1] == "=":
            letters[words[0]] = int(words[2])
            if len(words) > 3:
                red, green, blue = (part >> 3 for part in bytes.fromhex(words[3]))
                found.colors[int(words[2])] = red | green << 5 | blue << 10
        elif words == ["="]:
            rows.append(next(iter(found.pictures.values()))[len(rows)])
        elif words:
            if set(words[0]) - letters.keys():
                raise SystemExit(f"{path}, line {number}: a letter without a color")
            rows.append([letters[letter] for letter in words[0]])
    for name, drawn in found.pictures.items():
        if not drawn or len(drawn) % 8 or len(drawn[0]) % 8 or {len(row) for row in drawn} != {len(drawn[0])}:
            raise SystemExit(f"{path}, {name}: it needs whole tiles of 8 by 8")
    return found


def portrait(found: Set, name: str, sheet: Path | None) -> portraits.Portrait:
    """The face of this name: ours, or the one on the sheet. What else the set has gets the sheet's colors"""
    if sheet is None:
        face = found.pictures[name]
        parts = [portraits.lay_over(face, found.pictures[f"{name}_{part}"], found.colors) for part in FACE_PARTS]
        return portraits.Portrait(found.colors, face, parts[0], parts[1])
    theirs = portraits.read(sheet)
    alike = {0: 0} | {
        dot: min(theirs.colors, key=lambda i: portraits.distance(theirs.colors[i], color))
        for dot, color in found.colors.items()
    }
    for rows in found.pictures.values():
        rows[:] = [[alike[dot] for dot in row] for row in rows]
    found.colors.clear()
    found.colors.update(theirs.colors)
    return theirs


def small(face: portraits.Portrait) -> portraits.Rows:
    """The artist's own small face, or else a close-up between eyes and mouth, in a frame of the darkest color"""
    if face.small:
        return face.small
    wide, high = portraits.SMALL
    left = min(face.eyes.left * 8, portraits.FACE[0] - wide)
    top = max((face.eyes.top + face.mouth.top) * 4 + portraits.PART[1] // 2 - high // 2, 0)
    rows = portraits.cut(face.face, (left, top), portraits.SMALL)
    dark = min(face.colors, key=lambda i: portraits.distance(face.colors[i], 0))
    return [
        [dark if x in (0, wide - 1) or y in (0, high - 1) else dot for x, dot in enumerate(row)]
        for y, row in enumerate(rows)
    ]


def tiles(rows: list[list[int]]) -> list[int]:
    """Eight dots to a number, the leftmost lowest, tile by tile"""
    return [
        sum(rows[top + y][left + x] << 4 * x for x in range(8))
        for top in range(0, len(rows), 8)
        for left in range(0, len(rows[0]), 8)
        for y in range(8)
    ]


def scene(found: Set) -> Scene:
    """Four dots to a number, the leftmost lowest. Tiles that look the same in every frame are kept once"""
    frames = list(found.pictures.values())
    seen: list[tuple[tuple[int, ...], ...]] = []  # each place as it is in every frame
    for top in range(0, len(frames[0]), 8):
        for left in range(0, len(frames[0][0]), 8):
            seen.append(tuple(tuple(n for row in rows[top : top + 8] for n in row[left : left + 8]) for rows in frames))
    kinds = sorted(dict.fromkeys(seen), key=lambda looks: len(set(looks)) == 1)
    moving = sum(len(set(looks)) > 1 for looks in kinds)
    number = {looks: i for i, looks in enumerate(kinds)}

    def packed(dots: tuple[int, ...]) -> list[int]:
        return [
            sum(SCENE_COLORS - 1 + n << 8 * i for i, n in enumerate(dots[at : at + 4])) for at in range(0, len(dots), 4)
        ]

    return Scene(
        places=[number[looks] for looks in seen],
        moving=moving,
        frames=[[n for looks in kinds[:moving] for n in packed(looks[i])] for i in range(len(frames))],
        still=[n for looks in kinds[moving:] for n in packed(looks[0])],
    )


SCENE_STRUCT = """struct Scene
{
    const u16 * colors; /* from SCENE_COLORS on */
    const u16 * places; /* the tile of each place, row by row */
    const u32 * moving; /* these tiles come first, frame after frame */
    const u32 * still;  /* and then these */
    u16 colorCount, movingCount, stillCount, frames;
};"""


def check_scene(path: Path, found: Set, made: Scene) -> None:
    if any((len(rows[0]), len(rows)) != (SCENE_WIDE, SCENE_HIGH) for rows in found.pictures.values()):
        raise SystemExit(f"{path}: a scene is {SCENE_WIDE} by {SCENE_HIGH}")
    if any(0 in row for rows in found.pictures.values() for row in rows):
        raise SystemExit(f"{path}: nothing in a scene is see-through")
    if max(made.places) >= SCENE_TILES:
        raise SystemExit(f"{path}: {max(made.places) + 1} different tiles, and there is room for {SCENE_TILES}")


def code(paths: list[Path], art: Path | None = None) -> tuple[str, str]:
    """The header, and the C file. art: a folder with pictures that aren't ours"""
    header = [f"#define SCENE_COLORS {SCENE_COLORS}", SCENE_STRUCT]
    lines = ['#include "global.h"', '#include "pictures.h"', ""]

    def table(kind: str, name: str, numbers: list[int]) -> None:
        header.append(f"extern {kind} {name}[{len(numbers)}];")
        lines.append(f"CONST_DATA {kind} {name}[{len(numbers)}] = {{ {', '.join(map(hex, numbers))} }};")

    for path in paths:
        found = read(path)
        if found.is_scene:
            made = scene(found)
            check_scene(path, found, made)
            name, count = path.stem, max(found.colors)
            table("u16", f"gColors_{name}", [found.colors.get(i, 0) for i in range(1, count + 1)])
            table("u16", f"gPlaces_{name}", made.places)
            table("u32", f"gMoving_{name}", [n for frame in made.frames for n in frame] or [0])
            table("u32", f"gStill_{name}", made.still or [0])
            header.append(f"extern struct Scene gScene_{name};")
            parts = f"gColors_{name}, gPlaces_{name}, gMoving_{name}, gStill_{name}"
            counts = f"{count}, {made.moving}, {len(made.still) // 16}, {len(made.frames)}"
            lines.append(f"CONST_DATA struct Scene gScene_{name} = {{ {parts}, {counts} }};")
            continue
        sheet = art / "portraits" / f"{path.stem}.png" if art else None
        for name in [name for name in found.pictures if f"{name}_TALKS" in found.pictures]:
            face = portrait(found, name, sheet if sheet and sheet.exists() else None)
            found.pictures.update({name: face.face, f"{name}_TALKS": face.mouth.rows, f"{name}_BLINKS": face.eyes.rows})
            found.pictures[f"{name}_SMALL"] = small(face)
            for part, at in (("MOUTH", face.mouth), ("EYES", face.eyes)):
                header += [f"#define {name}_{part}_LEFT {at.left}", f"#define {name}_{part}_TOP {at.top}"]
        if found.colors:
            table("u16", f"gColors_{path.stem}", [found.colors.get(i, 0) for i in range(16)])
        for name, rows in found.pictures.items():
            table("u32", f"gPicture_{name}", tiles(rows))
    guard = ["#ifndef PICTURES_H", "#define PICTURES_H", '#include "global.h"', *header, "#endif"]
    return "\n".join(guard) + "\n", "\n".join(lines) + "\n"
