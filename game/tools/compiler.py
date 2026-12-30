"""Turning src/*.c into one block of code that sits behind the original game."""

import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import NamedTuple

BASE = 0x09000000  # the game fills 16 MB, and everything of ours goes after it

# Memory of our own, where the game kept what it sent over a link cable, which we don't have. A run's part is
# saved with a suspended fight, behind a head of 12 bytes, so its size is the save's limit. See save.c.
MEMORY = (("run", 0x0203C624, 0x600 - 12), ("scratch", 0x0203CC24, 0xE00))


class Symbol(NamedTuple):
    address: int
    size: int
    kind: str  # code, arm or data


def read_symbols(path: Path) -> dict[str, Symbol]:
    symbols = {}
    for line in path.read_text().splitlines():
        if line and not line.startswith("#"):
            name, address, size, kind = line.split()
            symbols[name] = Symbol(int(address, 16), int(size), kind)
    return symbols


def run(cmd: list, **kwargs) -> bytes:
    done = subprocess.run([str(c) for c in cmd], capture_output=True, **kwargs)
    if done.returncode:
        raise SystemExit(f"{Path(str(cmd[0])).name} failed:\n{done.stderr.decode(errors='replace')}")
    return done.stdout


def _object(source: Path, decomp: Path, src: Path, out: Path) -> Path:
    asm, obj = out / f"{source.stem}.s", out / f"{source.stem}.o"
    if source.suffix == ".c":
        flags = ["-nostdinc", "-undef", "-I", decomp / "tools/agbcc/include", "-iquote", decomp / "include"]
        flags += ["-iquote", decomp, "-iquote", out, "-iquote", src]
        c = run(["arm-none-eabi-cpp", *flags, source])
        agbcc = [decomp / "tools/agbcc/bin/agbcc", "-mthumb-interwork", "-Wimplicit", "-Wparentheses", "-Werror"]
        try:
            run([*agbcc, "-O2", "-fhex-asm", "-o", asm], input=c)
        except SystemExit as wrong:
            raise SystemExit(f"{source.name}: {wrong}") from None
        with asm.open("a") as f:
            f.write("\n\t.text\n\t.align 2, 0\n")
    run(["arm-none-eabi-as", "-mcpu=arm7tdmi", "-mthumb-interwork", asm, "-o", obj])
    return obj


def compile_all(
    sources: list[Path], decomp: Path, src: Path, out: Path, symbols: dict[str, Symbol]
) -> tuple[bytes, dict[str, int]]:
    """The block's bytes, and where each of our names ended up."""
    if not (decomp / "tools/agbcc/bin/agbcc").exists():
        raise SystemExit(f"No compiler in {decomp}. See game/README.md, 'What to install'.")
    with ThreadPoolExecutor() as pool:
        objects = list(pool.map(lambda s: _object(s, decomp, src, out), sources))

    needed = {
        line.split()[-1] for line in run(["arm-none-eabi-nm", "-u", *objects]).decode().splitlines() if " U " in line
    }
    lines = [".syntax unified"]
    for name in sorted(needed & symbols.keys()):
        address, _, kind = symbols[name]
        lines.append(f".global {name}")
        if kind == "data":
            lines.append(f".set {name}, {address:#x}")
        else:
            lines += [".thumb_func" if kind == "code" else ".arm", f".type {name}, %function"]
            lines.append(f".set {name}, {address + (kind == 'code'):#x}")
    game = out / "game_symbols.s"
    game.write_text("\n".join(lines) + "\n")
    run(["arm-none-eabi-as", game, "-o", out / "game_symbols.o"])

    memory = "".join(
        f" . = {start:#x}; .{name} (NOLOAD) : {{ {name}_start = .; *(.{name}*) . = ALIGN(4); {name}_end = .; }}"
        f' ASSERT(SIZEOF(.{name}) <= {size}, "no room left in .{name}")'
        for name, start, size in MEMORY
    )
    script = out / "link.ld"
    script.write_text(
        f"SECTIONS {{ . = {BASE:#x}; .rom : {{ *(.text*) . = ALIGN(4); *(.rodata*) . = ALIGN(4);"
        f" *(.data*) . = ALIGN(4); }} {memory} /DISCARD/ : {{ *(.comment) *(.ARM.attributes) }}"
        " .bss : { *(.bss*) *(COMMON) }"
        ' ASSERT(SIZEOF(.bss) == 0, "a variable has no home. See RUN_DATA in roar.h") }\n'
    )
    elf, binary = out / "roar.elf", out / "roar.bin"
    run(["arm-none-eabi-ld", "-T", script, "-e", "0", *objects, out / "game_symbols.o", "-o", elf])
    run(["arm-none-eabi-objcopy", "-O", "binary", "-j", ".rom", elf, binary])
    ours = {}
    for line in run(["arm-none-eabi-nm", elf]).decode().splitlines():
        where, _, name = line.split()
        ours[name] = int(where, 16)
    return binary.read_bytes(), ours
