#!/usr/bin/env python3
"""Build the hack from your own copy of the game.

    python3 build.py path/to/game.gba      writes build/the-roar.gba and build/the-roar.ups
    python3 build.py --check               compiles everything without the game, to find mistakes

The input file is only read, never changed. The project files say what to install first.
"""

import argparse
import hashlib
import json
import os
import struct
import sys
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "tools"))
import animations  # noqa: E402

import arenas  # noqa: E402
import compiler  # noqa: E402
import credits  # noqa: E402
import faces  # noqa: E402
import figures  # noqa: E402
import hooks  # noqa: E402
import pictures  # noqa: E402
import tables  # noqa: E402
import words  # noqa: E402
from rom import CLEAN_SHA1, SIZE, Rom, make_ups  # noqa: E402

CLASSES = HERE.parent / "docs/arena/classes/data/classes.json"
MENU_ITEM = 36
ATTACK, END = 3, 1  # our commands go behind this many in the unit menu, and before this many in the map menu


def files(folder: str, ending: str) -> list[Path]:
    return sorted((HERE / folder).glob(f"*.{ending}"))


def run_shape() -> int:
    """Changes with everything we compile. A suspended fight from another version might not fit, so it is dropped."""
    everything = b"".join(
        p.read_bytes() for p in (*files("src", "[ch]"), *files("tables", "toml"), *files("arenas", "toml"))
    )
    return zlib.crc32(everything)


def read_game(path: Path) -> bytes:
    data = path.read_bytes()
    found = hashlib.sha1(data).hexdigest()
    if found != CLEAN_SHA1:
        raise SystemExit(
            "This is not an unchanged US copy of Fire Emblem: The Sacred Stones.\n"
            f"  its SHA-1:  {found}\n  needed:     {CLEAN_SHA1}"
        )
    assert len(data) == SIZE
    return data


def write_header(constants: dict[str, int], plugs: hooks.Hooks, out: Path) -> None:
    lines = ["/* Written by build.py. Do not edit. */", "#ifndef GENERATED_H", "#define GENERATED_H", ""]
    # Some of our items keep the name the decomp has for them
    lines += [f"#undef {name}\n#define {name} {value}" for name, value in constants.items()]
    lines += ["", hooks.moments_header(plugs), "", "#endif", ""]
    (out / "generated.h").write_text("\n".join(lines))


def write_text(text: dict[str, bytes], out: Path) -> None:
    lines = ["/* Written by build.py from text/. Do not edit. */"]
    lines += [f"static const char Text_{name}[] = {{ {', '.join(map(str, data))} }};" for name, data in text.items()]
    lines += ["", "const char * const gOurText[] = {", *(f"    Text_{name}," for name in text), "};", ""]
    (out / "words.c").write_text("\n".join(lines))


def add_commands(rom: Rom, menu: int, ours: list[int], first: int | None) -> None:
    """Add commands to one of the game's menus, behind its first few or else before the last one."""
    if not ours:
        return
    items, start = [], rom.u32(menu + 8)
    while rom.read(start, MENU_ITEM) != bytes(MENU_ITEM):
        items.append(rom.read(start, MENU_ITEM))
        start += MENU_ITEM
    place = len(items) - END if first is None else first
    items[place:place] = [rom.read(address, MENU_ITEM) for address in ours]
    rom.write_u32(menu + 8, rom.append(b"".join(items) + bytes(MENU_ITEM)))


def plug_in(rom: Rom, symbols: dict[str, compiler.Symbol], ours: dict[str, int], plugs: hooks.Hooks) -> None:
    for game, mine in {**plugs.replace, **plugs.wrap}.items():
        address, size, kind = symbols[game]
        if kind != "code":
            raise SystemExit(f"{game} is {kind}, which can't be hooked")
        if game in plugs.wrap:
            at = ours[f"Old_{game}"] & ~1
            rom.write(at, hooks.way_back(rom.read(address, size), address, at))
        rom.write(address, hooks.jump(address, size, ours[mine]))
    add_commands(rom, symbols["gUnitActionMenuDef"].address, [ours[n] for _, n in plugs.unit_commands], ATTACK)
    add_commands(rom, symbols["gMapMenuDef"].address, [ours[n] for _, n in plugs.map_commands], None)


OPTIONS, OPTION_ORDER = 0x08A2E99C, 0x08A2E978  # the game's lists of its options, and of the 13 rows that it shows
OPTION_SIZE, ROWS_SHOWN, UNSHOWN = 44, 13, 15


def show_gambler_option(rom: Rom, message: dict[str, int]) -> None:
    """One more row in Options, for the old gambler, in place of an option that the game doesn't show. src/options.c has
    what it does."""
    at = OPTIONS + UNSHOWN * OPTION_SIZE
    rest = rom.read(at + 36, OPTION_SIZE - 36)  # its picture, and what changes it
    assert rom.read(at, 2) == b"\x9f\0" and rom.read(OPTION_ORDER + ROWS_SHOWN, 1) == b"\0"
    choices = b"".join(
        struct.pack("<2H2BH", message[f"OLDMAN_{name}_HELP"], message[f"OLDMAN_{name}"], x, wide, 0)
        for name, x, wide in (("ON", 0x70, 2), ("OFF", 0x87, 3), ("AGAIN", 0xAC, 7))
    )
    rom.write(at, struct.pack("<2H", message["OLDMAN_OPTION"], 0) + choices + bytes(8) + rest)
    rom.write(OPTION_ORDER + ROWS_SHOWN, bytes([UNSHOWN]))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("rom", type=Path, nargs="?")
    parser.add_argument("--check", action="store_true", help="only compile. Needs no game")
    parser.add_argument("--decomp", type=Path, default=os.environ.get("FE8_DECOMP", HERE / "build/fireemblem8u"))
    art = os.environ.get("ROAR_ART")
    help_art = "a folder with pictures that aren't ours, which stay out of this repository. Without it, ours are used"
    parser.add_argument("--art", type=Path, default=Path(art) if art else None, help=help_art)
    args = parser.parse_args()
    if args.art and not args.art.is_dir():
        parser.error(f"there is no folder {args.art}")
    if not args.rom and not args.check:
        parser.error("say where your copy of the game is")
    game = b"" if args.check else read_game(args.rom)

    out = HERE / "build"
    out.mkdir(exist_ok=True)
    decomp = Path(args.decomp).resolve()
    symbols = compiler.read_symbols(HERE / "symbols.txt")
    table = tables.read(files("tables", "toml"), CLASSES)
    portraits = faces.read(table, args.art)
    look = figures.read(table, args.art)
    poses = animations.read(table, args.art)
    arena = arenas.read(files("arenas", "toml"), table)
    text = {**words.read(files("text", "txt")), **tables.names(table)}
    message = {name: words.FIRST + i for i, name in enumerate(text)}
    plugs = hooks.read(files("hooks", "txt"))
    for name in (*plugs.replace, *plugs.wrap):
        if name not in symbols:
            raise SystemExit(f"the game has no function called {name}")

    constants = {
        "MSG_FIRST": words.FIRST,
        **{f"MSG_{name}": number for name, number in message.items()},
        **tables.constants(table),
        **faces.constants(portraits),
        **figures.constants(look),
        **animations.constants(poses),
        **arenas.constants(arena, table),
    }
    write_header(constants, plugs, out)
    write_text(text, out)
    (out / "fights.c").write_text(tables.fights_code(table, arena))
    (out / "classes_table.c").write_text(tables.classes_code(table))
    (out / "looks.c").write_text(tables.looks_code(table))
    (out / "figures_table.c").write_text(figures.code(table, look))
    (out / "poses.c").write_text(animations.code(table, poses))
    (out / "moments.c").write_text(hooks.moments_code(plugs, run_shape()))
    (out / "way_back.s").write_text(hooks.way_back_code(plugs))
    header, drawn = pictures.code(files("pictures", "txt"), args.art)
    (out / "pictures.h").write_text(header)
    (out / "pictures.c").write_text(drawn)
    (out / "credits_list.c").write_text(credits.code(HERE / "credits.txt"))
    made = [
        out / name
        for name in (
            "words.c",
            "credits_list.c",
            "pictures.c",
            "fights.c",
            "classes_table.c",
            "looks.c",
            "figures_table.c",
            "poses.c",
            "moments.c",
            "way_back.s",
        )
    ]
    code, ours = compiler.compile_all([*files("src", "c"), *made], decomp, HERE / "src", out, symbols)
    wanted = [*plugs.replace.values(), *plugs.wrap.values(), *(n for _, n in plugs.unit_commands + plugs.map_commands)]
    for name in wanted:
        if name not in ours:
            raise SystemExit(f"hooks/ names {name}, which is not in src/")
    names = {name: at for name, at in ours.items() if 0x02000000 <= at < 0x04000000 or at >= compiler.BASE}
    (out / "names.json").write_text(json.dumps({"messages": message, "constants": constants, "places": names}))
    if args.check:
        print(f"Compiled: {len(code):,} bytes")
        return

    rom = Rom(game)
    assert rom.append(code) == compiler.BASE
    tables.write(rom, symbols, table, message)
    faces.write(rom, symbols, table, portraits)
    figures.write(rom, symbols, ours, table, look)
    animations.write(rom, symbols, poses, out / "animations")
    arenas.write(rom, symbols, ours, arena, table, message, text, decomp)
    plug_in(rom, symbols, ours, plugs)
    for name in text:
        if name.startswith("GAME_"):  # ours takes the place of a message of the game's
            rom.write_u32(symbols["gMsgTable"].address + 4 * int(name[5:], 16), message[name])
    rom.write(symbols["gDefeatTalkList"].address, b"\xff\xff")  # nobody has last words from the original story

    show_gambler_option(rom, message)

    data = bytes(rom.data)
    (out / "the-roar.gba").write_bytes(data)
    (out / "the-roar.ups").write_bytes(make_ups(game, data))
    print(f"Wrote {out / 'the-roar.gba'} and its patch ({len(data) - len(game):,} bytes added)")


if __name__ == "__main__":
    main()
