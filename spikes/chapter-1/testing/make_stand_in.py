#!/usr/bin/env python3
"""Make a ROM good enough for tests when the real game is not at hand.

    python3 testing/make_stand_in.py path/to/decomp build/stand-in.gba

The decomp must have been built with an empty 16 MB baserom.gba. About 7% of the game's
data is then blank: menus and boxes are black and battle animations crash, but the map,
the rules, the enemies and the events all run. Never commit or share the result.
"""

import math
import struct
import subprocess
import sys
from pathlib import Path

SINE_TABLE = 0x0D751C
SPARE_ROOM = 0xFF0000

# The game's "copy this uncompressed block", except that it copes with a blank one:
# ldr r2,[r0]; lsrs r2,#8; beq end; subs r2,#4; lsrs r2,#1; beq end;
# lsls r2,#11; lsrs r2,#11; adds r0,#4; swi 11; end: bx lr
COPY = struct.pack("<11H", 0x6802, 0x0A12, 0xD006, 0x3A04, 0x0852, 0xD003, 0x02D2, 0x0AD2, 0x3004, 0xDF0B, 0x4770)

decomp, output = Path(sys.argv[1]), Path(sys.argv[2])
rom = bytearray((decomp / "fireemblem8.gba").read_bytes())
names = subprocess.run(["arm-none-eabi-nm", decomp / "fireemblem8.elf"], capture_output=True, text=True, check=True)
unpack_raw = next(int(line.split()[0], 16) for line in names.stdout.splitlines() if line.endswith(" UnpackRaw"))

for i in range(320):
    struct.pack_into("<h", rom, SINE_TABLE + 2 * i, round(math.sin(2 * math.pi * i / 256) * 4096))
rom[SPARE_ROOM : SPARE_ROOM + len(COPY)] = COPY
struct.pack_into("<HHI", rom, unpack_raw - 0x08000000, 0x4B00, 0x4718, 0x08000000 + SPARE_ROOM + 1)

output.parent.mkdir(parents=True, exist_ok=True)
output.write_bytes(rom)
