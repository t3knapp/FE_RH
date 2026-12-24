#!/usr/bin/env python3
"""Write symbols.txt: where the game functions and tables we use sit in the ROM.

    python3 tools/export_symbols.py path/to/fireemblem8.elf

Only needed after the code starts using something new from the game. The file comes from
building the decomp (https://github.com/FireEmblemUniverse/fireemblem8u). It keeps names
that appear in src/ or build.py, and nothing but names and addresses.
"""

import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent

used = set()
for path in [*(HERE / "src").iterdir(), HERE / "build.py"]:
    used |= set(re.findall(r"\b[A-Za-z_]\w+\b", path.read_text()))

lines = ["# name, address, kind. Written by tools/export_symbols.py."]
listing = subprocess.run(["arm-none-eabi-readelf", "-sW", sys.argv[1]], capture_output=True, text=True, check=True)
seen = set()
for line in listing.stdout.splitlines():
    parts = line.split()
    if len(parts) != 8 or parts[4] != "GLOBAL" or parts[6] == "UND" or parts[7] in seen:
        continue
    address, name = int(parts[1], 16), parts[7]
    if (name in used and name != "end") or name.startswith("TerrainTable_MovCost_"):
        seen.add(name)
        kind = "code" if parts[3] == "FUNC" else "data"
        lines.append(f"{name} {address & ~1 if kind == 'code' else address:#010x} {kind}")
(HERE / "symbols.txt").write_text("\n".join([lines[0], *sorted(lines[1:])]) + "\n")
