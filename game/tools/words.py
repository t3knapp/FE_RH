"""The game's words: text/*.txt to the bytes the game shows."""

import re
from pathlib import Path

FIRST = 0x1000  # message numbers from here on are ours. The original game ends below it
WIDEST = 34  # letters that fit in a text box, at a guess. Pictures are the real check
CODES = {"A": b"\x03", "Left": b"\x09", "Right": b"\x0c", "X": b"\x00", "Yes": b"\x18", "No": b"\x19"}


def encode(name: str, lines: list[str]) -> bytes:
    for line in lines:
        shown = re.sub(r"\[.*?\]", "", line)
        if len(shown) > WIDEST:
            raise SystemExit(f"{name}: this line is too long for a box: {shown}")
    text = "\n".join(lines)
    text = re.sub(r"(\](?:\[[^\]]*\])*)\n(?=\[(?:Left|Right)\])", r"\1", text)  # a new speaker starts clean
    out = b""
    for part in re.split(r"(\[.*?\])", text):
        if part.startswith("[Face:"):
            out += bytes([0x10, int(part[6:-1], 16), 1])
        elif part.startswith("["):
            if part[1:-1] not in CODES:
                raise SystemExit(f"{name}: {part} means nothing. Known: {', '.join(CODES)}, Face:number")
            out += CODES[part[1:-1]]
        else:
            out += part.encode("ascii").replace(b"\n", b"\x01")
    return out + b"\0"


def read(paths: list[Path]) -> dict[str, bytes]:
    """'## NAME' starts an entry. Lines that start with one # are notes, and empty lines don't count. One of only
    spaces does: it is what stands between two words."""
    entries: dict[str, list[str]] = {}
    for path in paths:
        name = ""
        for line in path.read_text().splitlines():
            if line.startswith("## "):
                name = line[3:].strip()
                if name in entries:
                    raise SystemExit(f"{path.name}: {name} is there twice")
                entries[name] = []
            elif line and not line.startswith("#"):
                if not name:
                    raise SystemExit(f"{path.name}: words before the first ## NAME")
                entries[name].append(line)
    return {name: encode(name, lines) for name, lines in entries.items()}
