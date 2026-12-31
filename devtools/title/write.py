"""Writes the title, its lettering and the opening menu to game/pictures, where the build picks them up.

    python3 devtools/title/write.py          all of them
    python3 devtools/title/write.py name     only the name of the game, after changing NAME in lettering.py

Needs numpy and pillow. The game itself needs neither: what is written here is kept in the repository."""

import string
import sys
from pathlib import Path

import menu
import title
from common import W
from lettering import lettering
from PIL import Image

PICTURES = Path(__file__).resolve().parents[2] / "game" / "pictures"
LETTERS = string.ascii_letters + string.digits
FLICKER = (0, 0.05, 0.02, 0.07, 0.03, -0.02)
NOTE = "# {} Written by devtools/title/write.py, not by hand\n"


def write(name, about, drawings):
    """Drawings with one set of colors. A row that is the same as in the first drawing is only a "=" """
    letters = {}
    lines = []
    first = None
    for called, im in drawings.items():
        im = im.convert("RGBA")
        lines.append(f"\n## {called}")
        rows = []
        for y in range(im.height):
            row = ""
            for x in range(im.width):
                *color, solid = im.getpixel((x, y))
                row += letters.setdefault(tuple(color), LETTERS[len(letters) % len(LETTERS)]) if solid else "."
            rows.append(row)
        if len(letters) > len(LETTERS):
            raise SystemExit(f"{name} has more than {len(LETTERS)} colors")
        same = first if first and len(first) == len(rows) and len(first[0]) == len(rows[0]) else [None] * len(rows)
        lines += ["=" if row == before else row for row, before in zip(rows, same, strict=True)]
        first = first or rows
    colors = [f"{letter} = {i} {bytes(color).hex()}" for i, (color, letter) in enumerate(letters.items(), 1)]
    (PICTURES / f"{name}.txt").write_text("\n".join([NOTE.format(about), *colors, *lines]) + "\n")


def on(size, draw):
    im = Image.new("RGBA", size)
    draw(im)
    return im


def write_name():
    name = lettering()
    room = Image.new("RGBA", (W, 48))
    room.alpha_composite(name, ((W - name.width) // 2, 1))
    write("name", "The name of the game, for the title.", {"NAME_OF_GAME": room})


def write_title():
    frames = {f"TITLE_{i}": title.scene(flick, i) for i, flick in enumerate(FLICKER)}
    write("title", "The title without its words, in six frames.", frames)


def write_menu():
    write("menu", "What is behind the opening menu, in two frames.", {f"MENU_{i}": menu.back(i) for i in (0, 1)})
    plates = {"MENU_PLATE": on((96, 32), lambda im: menu.plate(im, 0, 0, False))}
    plates["MENU_PLATE_LIT"] = on((96, 32), lambda im: menu.plate(im, 0, 0, True))
    for turn in range(3):
        plates[f"COIN_{turn}"] = on((8, 8), lambda im, turn=turn: menu.coin(im, 0, 0, turn))
    plates["MENU_BOX"] = on((W, 32), menu.box)
    write("plates", "The rows of the opening menu, its coin, and the box for a question.", plates)


if __name__ == "__main__":
    write_name()
    if sys.argv[1:] != ["name"]:
        write_title()
        write_menu()
