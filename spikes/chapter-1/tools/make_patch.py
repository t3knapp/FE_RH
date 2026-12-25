#!/usr/bin/env python3
"""Make a patch that turns the clean US game into the current version, without having the game.

    python3 tools/make_patch.py path/to/decomp path/to/decomp-filled out.ups

Both folders are the decomp at the commit README.md names. The first was built with a
baserom.gba of 16 MB of 0x00, the second with 16 MB of 0xFF. They differ exactly in the
bytes the decomp does not know, so if both give the same patch, it relies on none of them.

The patch holds the checksum of the clean game and of the result, so a patching app can
notice a wrong game file and a wrong result. It is a UPS file, because IPS cannot reach
past 16 MB, where our code is.
"""

import subprocess
import sys
import tempfile
from pathlib import Path
from zlib import crc32

HERE = Path(__file__).resolve().parent.parent
CLEAN_CRC32 = 0xA47246AE  # No-Intro's value for the ROM whose SHA-1 is build.CLEAN_SHA1
SIZE = 16 * 1024 * 1024


def number(n):
    out = bytearray()
    while True:
        low, n = n & 0x7F, n >> 7
        if n == 0:
            out.append(low | 0x80)
            return bytes(out)
        out.append(low)
        n -= 1


def make_ups(base, target, base_crc32):
    """A UPS patch for the ROM with this CRC-32, of which `base` may be an incomplete copy.

    The bytes that change must be right in `base`; the others do not matter.
    """
    assert len(base) == SIZE < len(target)
    changes = bytes(a ^ b for a, b in zip(base, target)) + target[SIZE:]
    # CRC-32 is linear: crc(a ^ b) = crc(a) ^ crc(b) ^ crc(zeros). So the checksum of the
    # patched game follows from that of the clean one, and then runs on over the added part.
    result = base_crc32 ^ crc32(changes[:SIZE]) ^ crc32(bytes(SIZE))
    result = crc32(target[SIZE:], result)

    patch = bytearray(b"UPS1" + number(len(base)) + number(len(target)))
    at = last = 0
    while at < len(changes):
        if changes[at] == 0:
            at += 1
            continue
        end = changes.find(b"\0", at)
        end = len(changes) if end < 0 else end
        patch += number(at - last) + changes[at:end] + b"\0"
        at = last = end + 1
    patch += base_crc32.to_bytes(4, "little") + result.to_bytes(4, "little")
    return bytes(patch + crc32(patch).to_bytes(4, "little"))


def build(decomp, folder):
    base, target = Path(decomp) / "fireemblem8.gba", Path(folder) / "patched.gba"
    command = [sys.executable, HERE / "build.py", base, "--stand-in", "--decomp", decomp, "-o", target]
    subprocess.run(command, check=True, stdout=subprocess.DEVNULL)
    return base.read_bytes(), target.read_bytes()


def main():
    blank, filled, output = sys.argv[1:]
    with tempfile.TemporaryDirectory() as folder:
        first, second = build(blank, folder), build(filled, folder)
    if first[0] == second[0]:
        sys.exit("The two decomp builds are the same, so they cannot show which bytes are unknown.")
    patch = make_ups(*first, CLEAN_CRC32)
    if patch != make_ups(*second, CLEAN_CRC32):
        sys.exit("This version depends on parts of the game the decomp does not know. It needs the real game file.")
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    Path(output).write_bytes(patch)
    print(f"Wrote {output} ({len(patch):,} bytes)")


if __name__ == "__main__":
    main()
