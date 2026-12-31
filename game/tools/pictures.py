"""Turning pictures/*.txt, small drawings of ours in letters, into tiles for figures on the screen.

    K = 1 281820     the letter K is color 1 of the set, and this is how red, green and blue it is. Without the last
                     part, the set is one that the game already has. "." is see-through
    ## THUMB_UP      a picture, called gPicture_THUMB_UP in the code. Rows of letters follow
    # anything       a note, also behind a line

A file whose colors are all given is a set of its own: gColors_ and the name of the file.

A face has a picture of its name, and two more that end in _TALKS and _BLINKS. Where those belong is in NAME_MOUTH_LEFT,
_MOUTH_TOP, _EYES_LEFT and _EYES_TOP, in tiles, and each is 4 by 2 tiles. If there is a portrait called like the file
among those that aren't ours (portraits.py), it takes the place of the face, and the rest of the file gets its colors.
"""

from pathlib import Path
from typing import NamedTuple

import portraits

FACE_PARTS = "TALKS", "BLINKS"


class Set(NamedTuple):
    colors: dict[int, int]  # as the screen wants them
    pictures: dict[str, list[list[int]]]  # rows of color numbers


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


def tiles(rows: list[list[int]]) -> list[int]:
    """Eight dots to a number, the leftmost lowest, tile by tile"""
    return [
        sum(rows[top + y][left + x] << 4 * x for x in range(8))
        for top in range(0, len(rows), 8)
        for left in range(0, len(rows[0]), 8)
        for y in range(8)
    ]


def code(paths: list[Path], art: Path | None = None) -> tuple[str, str]:
    """The header, and the C file. art: a folder with pictures that aren't ours"""
    header, lines = [], ['#include "global.h"', '#include "pictures.h"', ""]

    def table(kind: str, name: str, numbers: list[int]) -> None:
        header.append(f"extern {kind} {name}[{len(numbers)}];")
        lines.append(f"CONST_DATA {kind} {name}[{len(numbers)}] = {{ {', '.join(map(hex, numbers))} }};")

    for path in paths:
        found = read(path)
        sheet = art / "portraits" / f"{path.stem}.png" if art else None
        for name in [name for name in found.pictures if f"{name}_TALKS" in found.pictures]:
            face = portrait(found, name, sheet if sheet and sheet.exists() else None)
            found.pictures.update({name: face.face, f"{name}_TALKS": face.mouth.rows, f"{name}_BLINKS": face.eyes.rows})
            for part, at in (("MOUTH", face.mouth), ("EYES", face.eyes)):
                header += [f"#define {name}_{part}_LEFT {at.left}", f"#define {name}_{part}_TOP {at.top}"]
        if found.colors:
            table("u16", f"gColors_{path.stem}", [found.colors.get(i, 0) for i in range(16)])
        for name, rows in found.pictures.items():
            table("u32", f"gPicture_{name}", tiles(rows))
    guard = ["#ifndef PICTURES_H", "#define PICTURES_H", '#include "global.h"', *header, "#endif"]
    return "\n".join(guard) + "\n", "\n".join(lines) + "\n"
