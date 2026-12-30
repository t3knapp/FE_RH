"""Where our code plugs into the game: hooks/*.txt, one order a line.

replace GameFunction OurFunction     the game calls ours instead
wrap GameFunction OurFunction        the same, and ours can call the original as Old_GameFunction
moment name                          a moment of ours that others can listen to. Code calls Tell_name(pointer)
listen name OurFunction [place]      called at that moment. Lower places go first, 50 if not said
unit_command OurMenuItem [place]     a command in the menu after moving, below Attack
map_command OurMenuItem [place]      a command in the menu on empty ground, above End
"""

import struct
from dataclasses import dataclass, field
from pathlib import Path

ROOM = 96  # bytes kept for the way back into an original function


@dataclass
class Hooks:
    replace: dict[str, str] = field(default_factory=dict)
    wrap: dict[str, str] = field(default_factory=dict)
    moments: dict[str, list[tuple[int, str]]] = field(default_factory=dict)
    unit_commands: list[tuple[int, str]] = field(default_factory=list)
    map_commands: list[tuple[int, str]] = field(default_factory=list)


def read(paths: list[Path]) -> Hooks:
    hooks = Hooks()
    owner: dict[str, str] = {}
    listeners = []
    for path in paths:
        for number, line in enumerate(path.read_text().splitlines(), 1):
            words = line.split("#")[0].split()
            if not words:
                continue
            match words:
                case ["replace" | "wrap" as order, game, ours]:
                    if game in owner:
                        raise SystemExit(f"{path.name}:{number}: {owner[game]} already hooks {game}. Use a moment")
                    owner[game] = path.name
                    getattr(hooks, order)[game] = ours
                case ["moment", name]:
                    if name in hooks.moments:
                        raise SystemExit(f"{path.name}:{number}: the moment {name} is there twice")
                    hooks.moments[name] = []
                case ["listen", name, ours, *place]:
                    listeners.append((path.name, number, name, int(place[0]) if place else 50, ours))
                case ["unit_command" | "map_command" as order, ours, *place]:
                    getattr(hooks, order + "s").append((int(place[0]) if place else 50, ours))
                case _:
                    raise SystemExit(f"{path.name}:{number}: not an order: {line}")
    for file, number, name, spot, ours in listeners:
        if name not in hooks.moments:
            raise SystemExit(f"{file}:{number}: there is no moment called {name}")
        hooks.moments[name].append((spot, ours))
    for found in (*hooks.moments.values(), hooks.unit_commands, hooks.map_commands):
        found.sort()
    return hooks


def moments_header(hooks: Hooks) -> str:
    return "\n".join(f"void Tell_{name}(void * what);" for name in hooks.moments)


def moments_code(hooks: Hooks, shape: int) -> str:
    lines = ["/* Written by build.py from hooks/. Do not edit. */", f"const unsigned int gRunShape = {shape:#x};"]
    for name, listeners in hooks.moments.items():
        lines += ["", *(f"void {ours}();" for _, ours in listeners), f"void Tell_{name}(void * what)", "{"]
        lines += [*(f"    {ours}(what);" for _, ours in listeners), "}"]
    return "\n".join(lines) + "\n"


def way_back_code(hooks: Hooks) -> str:
    """Room for each Old_ function. The bytes go in once we know where everything sits."""
    lines = [".text", ".thumb"]
    for game in hooks.wrap:
        lines += [".align 2", f".global Old_{game}", ".thumb_func", f"Old_{game}:", f".space {ROOM}"]
    return "\n".join(lines) + "\n"


def jump(address: int, size: int, target: int) -> bytes:
    """Code that goes from the start of a game function to ours with every register as it was."""
    assert address % 2 == 0
    if size >= 14 or size >= 12 and address % 4 == 0:
        # push {r0, r1}; ldr r0, =target; str r0, [sp, #4]; pop {r0, pc}
        gap = b"" if address % 4 == 0 else b"\0\0"
        return struct.pack("<4H", 0xB403, 0x4801, 0x9001, 0xBD01) + gap + struct.pack("<I", target | 1)
    if size >= 8 and address % 4 == 0:
        return struct.pack("<HHI", 0x4B00, 0x4718, target | 1)  # ldr r3, =target; bx r3. Loses a fourth argument
    raise SystemExit(f"the function at {address:#x} is too short to hook")


def way_back(code: bytes, address: int, at: int) -> bytes:
    """The start of the game function at address, made to work from at, then a jump to the rest of it."""
    taken = 12 if address % 4 == 0 else 14
    halves = [h for (h,) in struct.iter_unpack("<H", code[: len(code) // 2 * 2])]
    out: list[int] = []
    numbers: list[tuple[int, int, int]] = []  # which place in out loads which number into which register
    calls: list[int] = []

    def refuse(why: str) -> None:
        raise SystemExit(f"can't wrap the function at {address:#x}: {why}. Replace it, or hook another one")

    i = 0
    while i * 2 < taken:
        if i >= len(halves):
            refuse("it is too short")
        half, here = halves[i], address + i * 2
        if half & 0xF800 in (0x4800, 0xA000):  # ldr rX, [pc] and add rX, pc
            place = (here + 4 & ~3) + (half & 0xFF) * 4
            value = place
            if half & 0xF800 == 0x4800:
                offset = place - address
                if offset + 4 > len(code):
                    refuse("it reads a number outside itself")
                value = int.from_bytes(code[offset : offset + 4], "little")
            numbers.append((len(out), half >> 8 & 7, value))
            out.append(0)
        elif half & 0xF800 == 0xF000:  # bl, in two halves
            i += 1
            offset = (half & 0x7FF) << 12 | (halves[i] & 0x7FF) << 1
            target = here + 4 + (offset - (1 << 23) if offset >> 22 & 1 else offset)
            # push {r3}; ldr r3, =target; mov ip, r3; pop {r3}; bl to a "bx ip" at the end
            out.append(0xB408)
            numbers.append((len(out), 3, target | 1))
            out += [0, 0x469C, 0xBC08]
            calls.append(len(out))
            out += [0, 0]
        elif half & 0xF000 == 0xD000 or half & 0xF800 == 0xE000:
            refuse("it branches in its first few steps")
        elif half & 0xFF00 == 0x4700 or half & 0xFF00 == 0xBD00:
            refuse("it returns in its first few steps")
        elif half & 0xFC00 == 0x4400 and (half >> 3 & 15 == 15 or (half & 7 | half >> 4 & 8) == 15):
            refuse("it uses its own address")
        else:
            out.append(half)
        i += 1
    read = {  # numbers between the code, which only look like it
        ((address + j * 2 + 4 & ~3) + (half & 0xFF) * 4 - address) // 2
        for j, half in enumerate(halves)
        if half >> 11 == 9
    }
    for j in range(i, len(halves)):  # nothing further on may jump back into the part we moved
        half = halves[j]
        if j in read or j - 1 in read:
            continue
        if half & 0xF000 == 0xD000 and half >> 8 & 15 < 14:
            to = j + 2 + ((half & 0xFF) - 256 if half & 0x80 else half & 0xFF)
        elif half & 0xF800 == 0xE000:
            to = j + 2 + ((half & 0x7FF) - 2048 if half & 0x400 else half & 0x7FF)
        else:
            continue
        if 0 < to < i:
            refuse("it loops back to its first few steps")

    out.append(0xB403)  # push {r0, r1}; ldr r0, =rest; str r0, [sp, #4]; pop {r0, pc}
    numbers.append((len(out), 0, address + i * 2 | 1))
    out += [0, 0x9001, 0xBD01]
    if calls:
        stub = len(out)
        out.append(0x4760)  # bx ip
        for place in calls:
            distance = (stub - place) * 2 - 4
            out[place : place + 2] = [0xF000 | distance >> 12 & 0x7FF, 0xF800 | distance >> 1 & 0x7FF]
    if len(out) % 2:
        out.append(0x46C0)
    for n, (place, register, _) in enumerate(numbers):
        literal = len(out) * 2 + n * 4
        out[place] = 0x4800 | register << 8 | (literal - (place * 2 + 4 & ~3)) // 4
    result = struct.pack(f"<{len(out)}H", *out) + b"".join(struct.pack("<I", v) for _, _, v in numbers)
    assert at % 4 == 0 and len(result) <= ROOM
    return result
