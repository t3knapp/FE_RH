"""Who made what is in the game: credits.txt to the lines of the Credits screen. That file tells how it is written."""

import json
from pathlib import Path
from typing import NamedTuple

WHAT, WHO = 16, 20  # letters that fit, at a guess. A test measures them in the game


class Line(NamedTuple):
    what: str  # of what, or a section's name, or empty where the makers of the line above go on
    who: str


def entries(path: Path) -> list[tuple[str, list[str]]]:
    """Each thing and its makers. A section has none"""
    found: list[tuple[str, list[str]]] = []
    section: set[str] = set()
    for number, line in enumerate(path.read_text().splitlines(), 1):
        wrong = f"{path.name}, line {number}: "
        if line.startswith("## "):
            what, names = line[3:].strip(), []
            section = set()
        elif not line or line.startswith("#"):
            continue
        else:
            what, _, who = line.partition(": ")
            names = [name.strip() for name in who.split(",")]
            if not found:
                raise SystemExit(wrong + "it comes before the first ## Section")
            if not all(names):
                raise SystemExit(wrong + "it needs 'What it is: Maker, Maker'")
            if what in section:
                raise SystemExit(wrong + f"{what} is there twice")
            section.add(what)
        if not line.isascii():
            raise SystemExit(wrong + "the game only has plain letters")
        if len(what) > WHAT or any(len(name) > WHO for name in names):
            raise SystemExit(wrong + f"too long. What it is has {WHAT} letters, and each maker {WHO}")
        found.append((what, names))
    return found


def read(path: Path) -> list[Line]:
    lines: list[Line] = []
    for what, names in entries(path):
        if not names:
            lines += [Line("", "")] if lines else []
            lines.append(Line(what, ""))
            continue
        rows = [""]
        for i, name in enumerate(names):
            word = name + ("," if i < len(names) - 1 else "")
            if rows[-1] and len(rows[-1]) + 1 + len(word) > WHO:
                rows.append("")
            rows[-1] += (" " if rows[-1] else "") + word
        lines += [Line(what if i == 0 else "", row) for i, row in enumerate(rows)]
    return lines


def makers(path: Path) -> list[str]:
    """Everyone the readme has to name. The creator of this game is only named in the game"""
    return sorted({name for what, names in entries(path) if what != "Creator" for name in names})


def code(path: Path) -> str:
    def text(words: str) -> str:
        return json.dumps(words) if words else "NULL"

    lines = read(path)
    return "\n".join(
        [
            f"/* Written by build.py from {path.name}. Do not edit. */",
            '#include "credits.h"',
            "const struct CreditLine gCreditLines[] = {",
            *(f"    {{ {text(what)}, {text(who)} }}," for what, who in lines),
            "};",
            "const int gCreditLineCount = ARRAY_COUNT(gCreditLines);",
            "",
        ]
    )
