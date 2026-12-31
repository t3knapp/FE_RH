"""Reading and changing a copy of the game, and making the patch from it."""

import struct
from zlib import crc32

CLEAN_SHA1 = "c25b145e37456171ada4b0d440bf88a19f4d509f"
SIZE = 16 * 1024 * 1024
BASE = 0x08000000


class Rom:
    """A copy of the game. Addresses are the ones the console uses, from 0x08000000."""

    def __init__(self, data: bytes) -> None:
        self.data = bytearray(data)

    def read(self, address: int, size: int) -> bytes:
        return bytes(self.data[address - BASE : address - BASE + size])

    def write(self, address: int, data: bytes) -> None:
        start = address - BASE
        assert 0 <= start and start + len(data) <= len(self.data), f"{address:#x} is outside the game"
        self.data[start : start + len(data)] = data

    def u32(self, address: int) -> int:
        return int.from_bytes(self.read(address, 4), "little")

    def write_u32(self, address: int, value: int) -> None:
        self.write(address, struct.pack("<I", value))

    def append(self, data: bytes) -> int:
        """Add data behind everything else, and return where it went."""
        while len(self.data) % 4:
            self.data.append(0)
        address = BASE + len(self.data)
        self.data += data
        return address


def lz77_unpack(rom: Rom, address: int) -> bytes:
    header = rom.u32(address)
    assert header & 0xFF == 0x10, f"no compressed data at {address:#x}"
    size, out, pos = header >> 8, bytearray(), address + 4
    while len(out) < size:
        flags, pos = rom.read(pos, 1)[0], pos + 1
        for bit in range(7, -1, -1):
            if len(out) >= size:
                break
            if flags >> bit & 1:
                a, b = rom.read(pos, 2)
                pos += 2
                back = ((a & 15) << 8 | b) + 1
                for _ in range((a >> 4) + 3):
                    out.append(out[-back])
            else:
                out += rom.read(pos, 1)
                pos += 1
    return bytes(out[:size])


def lz77_store(data: bytes) -> bytes:
    """The game's compressed format, without bothering to make it smaller."""
    out = bytearray(struct.pack("<I", 0x10 | len(data) << 8))
    for i in range(0, len(data), 8):
        out += b"\0" + data[i : i + 8]
    return bytes(out)


def lz77_pack(data: bytes) -> bytes:
    """The same, made smaller: what came before in the last 4096 bytes is named instead of said again."""
    out, at = bytearray(struct.pack("<I", 0x10 | len(data) << 8)), 0
    seen: dict[bytes, int] = {}
    while at < len(data):
        flags, block = 0, bytearray()
        for bit in range(7, -1, -1):
            if at >= len(data):
                break
            back, size = at - seen.get(data[at : at + 3], -1), 0
            if 2 <= back <= min(at, 4096):  # the console can't look only one byte back
                size = 3
                while size < 18 and at + size < len(data) and data[at + size] == data[at + size - back]:
                    size += 1
            if size and at + 3 <= len(data):
                flags |= 1 << bit
                block += struct.pack(">H", (size - 3) << 12 | back - 1)
            else:
                size = 1
                block.append(data[at])
            for i in range(at, at + size):
                if i == at or data[i : i + 3] != data[i - 1 : i + 2]:  # in a row of the same, the first will do
                    seen[data[i : i + 3]] = i
            at += size
        out += bytes([flags]) + block
    return bytes(out)


def plain_store(data: bytes) -> bytes:
    """What the game takes in place of compressed data, and copies much faster."""
    return struct.pack("<I", len(data) + 4 << 8) + data


def _number(n: int) -> bytes:
    out = bytearray()
    while True:
        low, n = n & 0x7F, n >> 7
        if n == 0:
            out.append(low | 0x80)
            return bytes(out)
        out.append(low)
        n -= 1


def make_ups(clean: bytes, target: bytes) -> bytes:
    """A UPS patch. It holds only what changed, and checksums of the game before and after."""
    padded = clean + bytes(len(target) - len(clean))
    changes = (int.from_bytes(padded, "little") ^ int.from_bytes(target, "little")).to_bytes(len(target), "little")
    patch = bytearray(b"UPS1" + _number(len(clean)) + _number(len(target)))
    at = last = 0
    while at < len(changes):
        if changes[at] == 0:
            at += 1
            continue
        end = changes.find(b"\0", at)
        end = len(changes) if end < 0 else end
        patch += _number(at - last) + changes[at:end] + b"\0"
        at = last = end + 1
    patch += struct.pack("<II", crc32(clean), crc32(target))
    return bytes(patch + crc32(patch).to_bytes(4, "little"))


def apply_ups(clean: bytes, patch: bytes) -> bytes:
    """What a patching app does, checksums included."""
    assert patch[:4] == b"UPS1" and crc32(patch[:-4]) == int.from_bytes(patch[-4:], "little"), "damaged patch"
    pos = 4

    def number() -> int:
        nonlocal pos
        value, shift = 0, 1
        while True:
            byte = patch[pos]
            pos += 1
            value += (byte & 0x7F) * shift
            if byte & 0x80:
                return value
            shift <<= 7
            value += shift

    before, after = struct.unpack("<II", patch[-12:-4])
    assert number() == len(clean) and crc32(clean) == before, "the patch is for another file"
    out = bytearray(clean.ljust(number(), b"\0"))
    at = 0
    while pos < len(patch) - 12:
        at += number()
        while patch[pos]:
            out[at] ^= patch[pos]
            at, pos = at + 1, pos + 1
        at, pos = at + 1, pos + 1
    assert crc32(out) == after, "the patched game came out wrong"
    return bytes(out)
