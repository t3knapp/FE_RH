"""Apply a UPS patch and compare: check_patch.py CLEAN_ROM PATCH BUILT_ROM. Writes nothing."""

import sys
import zlib

src = open(sys.argv[1], "rb").read()
p = open(sys.argv[2], "rb").read()
i = 4


def v():
    global i
    r = 0
    s = 1
    while 1:
        b = p[i]
        i += 1
        r += (b & 127) * s
        if b & 128:
            return r
        s <<= 7
        r += s


a = v()
n = v()
out = bytearray(src.ljust(n, b"\0"))
at = 0
while i < len(p) - 12:
    at += v()
    while p[i]:
        out[at] ^= p[i]
        at += 1
        i += 1
    i += 1
    at += 1
e = [int.from_bytes(p[-12 + k : -8 + k or None], "little") for k in (0, 4)]
print(
    "source ok",
    zlib.crc32(src) == e[0],
    "result ok",
    zlib.crc32(out) == e[1],
    "same as real build",
    bytes(out) == open(sys.argv[3], "rb").read(),
)
