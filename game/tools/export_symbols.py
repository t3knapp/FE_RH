"""Write symbols.txt: where everything in the original game sits.

    python3 tools/export_symbols.py path/to/fireemblem8.elf

The file comes from building the decomp once with the real game. It holds names, addresses and sizes, and
nothing from the game itself. It only needs running again if the decomp is replaced by a newer one.
"""

import subprocess
import sys
from collections import Counter
from pathlib import Path

HEADER = "# name address size kind. Written by tools/export_symbols.py."


def main() -> None:
    listing = subprocess.run(["arm-none-eabi-readelf", "-sW", sys.argv[1]], capture_output=True, text=True, check=True)
    found: dict[str, str] = {}
    local: Counter[str] = Counter()
    hidden: dict[str, str] = {}
    for line in listing.stdout.splitlines():
        parts = line.split()
        if len(parts) != 8 or parts[6] in ("UND", "ABS") or parts[3] not in ("FUNC", "OBJECT", "NOTYPE"):
            continue
        value, size, name = int(parts[1], 16), int(parts[2], 0), parts[7]
        if not name.replace("_", "a").isalnum() or value < 0x02000000:
            continue
        kind = "data"
        if parts[3] == "FUNC":
            kind = "code" if value & 1 else "arm"
        entry = f"{name} {value & ~1 if kind == 'code' else value:#010x} {size} {kind}"
        if parts[4] == "GLOBAL":
            found[name] = entry
        elif parts[3] != "NOTYPE":
            local[name] += 1
            hidden[name] = entry
    for name, times in local.items():  # the game's private names, where they can only mean one thing
        if times == 1:
            found.setdefault(name, hidden[name])
    out = Path(__file__).resolve().parent.parent / "symbols.txt"
    out.write_text("\n".join([HEADER, *(found[name] for name in sorted(found))]) + "\n")
    print(f"{len(found):,} names")


if __name__ == "__main__":
    main()
