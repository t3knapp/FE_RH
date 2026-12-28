#!/usr/bin/env python3
"""Build the prototype (chapters 1 and 2) from your own copy of the game.

    python3 build.py path/to/game.gba

Writes build/the-long-siege.gba. The input file is only read, never changed.
README.md says what to install first.
"""

import argparse
import hashlib
import os
import re
import struct
import subprocess
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "tools"))
import art  # noqa: E402
import make_map  # noqa: E402
import small_art  # noqa: E402

CLEAN_SHA1 = "c25b145e37456171ada4b0d440bf88a19f4d509f"
ROM_BASE = 0x08000000
OUR_BASE = 0x09000000  # the game fills 16 MB; everything new goes after it
MSG_FIRST = 0x1000

CHARACTER_SIZE, CLASS_SIZE, CHAPTER_SIZE, MENU_ITEM_SIZE = 52, 84, 148, 36
# Places in the game's table of map graphics: tile set 3, and the colours of Renais castle.
CASTLE_PIECES, CASTLE_TILES, CASTLE_COLOURS, CASTLE_WATER, WATER_COLOURS = 24, 26, 72, 28, 25
WEAPON_RANK_SLOT = {"SWORD": 0, "LANCE": 1, "AXE": 2, "BOW": 3, "STAFF": 4, "ANIMA": 5}
SUBJECTS = ("sword", "lance", "axe", "armor", "siege")  # in the order of chapter.h
NO_SMALL_FACE = (0x60, 0x5D)  # villagers the game shows as a question mark in the unit window
PLANS = {
    "throne": "AI_FIGHT, AI_PLAN_THRONE",
    "infirmary": "AI_IGNORE, AI_PLAN_INFIRMARY",
    "gate": "AI_FIGHT, AI_PLAN_GATE",
    "wait": "AI_STAND, AI_PLAN_WAIT",
}


def run(cmd, **kwargs):
    done = subprocess.run([str(c) for c in cmd], capture_output=True, **kwargs)
    if done.returncode:
        sys.exit(f"{Path(str(cmd[0])).name} failed:\n{done.stderr.decode(errors='replace')}")
    return done.stdout


# ---------------------------------------------------------------- text


def read_text(path):
    entries, name = {}, None
    for line in path.read_text().splitlines():
        if line.startswith("## "):
            name = line[3:].strip()
            entries[name] = []
        elif line.strip() and not line.startswith("#"):
            entries[name].append(line)
    return {name: encode_text(name, lines) for name, lines in entries.items()}


def encode_text(name, lines):
    for line in lines:
        shown = re.sub(r"\[.*?\]", "", line)
        if len(shown) > 34:
            sys.exit(f"text.txt, {name}: this line is too long for a box: {shown}")
    text = "\n".join(lines)
    text = re.sub(r"(\](?:\[[^\]]*\])*)\n(?=\[(?:Left|Right)\])", r"\1", text)  # a new speaker starts clean
    codes = {"A": b"\x03", "Left": b"\x09", "Right": b"\x0c"}
    out = b""
    for part in re.split(r"(\[.*?\])", text):
        if part.startswith("[Face:"):
            out += bytes([0x10, int(part[6:-1], 16), 1])
        elif part.startswith("["):
            out += codes[part[1:-1]]
        else:
            out += part.encode("ascii").replace(b"\n", b"\x01")
    return out + b"\0"


# ---------------------------------------------------------------- generated source


def everyone(tuning):
    for group in ("player", "asleep", "resident", "enemy"):
        for key, unit in tuning[group].items():
            yield group, key, unit


def unit_lines(side, key, u):
    spots = u["at"] if isinstance(u["at"][0], list) else [u["at"]]
    ai = {"player": "0, 0", "asleep": "0, 0", "resident": "6, 3", "enemy": PLANS.get(u.get("plan"))}[side]
    allegiance = {"player": 0, "asleep": 0, "resident": 1, "enemy": 2}[side]
    items = ", ".join(f"ITEM_{u[slot]}" for slot in ("weapon", "spare") if slot in u) or "0"
    return [
        f"    {{ .charIndex = PID_{key.upper()}, .classIndex = CLASS_{u['class']},"
        f" .allegiance = {allegiance}, .level = {u['level']}, .xPosition = {x}, .yPosition = {y},"
        f" .itemDrop = {int(u.get('drops', False))}, .items = {{ {items} }}, .ai = {{ {ai} }} }},"
        for x, y in spots
    ]


def write_generated(tuning, text, rows, wall, ladder, barricade, out):
    where = {c: [(x, y) for y, row in enumerate(rows) for x, k in enumerate(row) if k == c] for c in "GHNCs"}
    stores, bow, salvage = sorted(where["C"], key=lambda p: p[1])
    chapter = tuning["chapter"]
    joss = tuning["player"]["joss"]
    defines = {
        "MSG_FIRST": MSG_FIRST,
        **{f"MSG_{name}": MSG_FIRST + i for i, name in enumerate(text)},
        **{f"PID_{key.upper()}": u["id"] for _, key, u in everyone(tuning)},
        "HOLD_TURNS": chapter["hold_turns"],
        "CAPTAIN_TURN": chapter["captain_turn"],
        "REINFORCEMENT_TURN": chapter["reinforcement_turn"],
        "EXP_MULTIPLIER": chapter["exp_multiplier"],
        "GATE_HEALTH": tuning["gate"]["health"],
        "PATCH_AMOUNT": tuning["gate"]["patch"],
        "JOSS_HEALTH": joss["stats"][0],
        "JOSS_START_HEALTH": joss["start_health"],
        "GATE_X": where["G"][0][0],
        "GATE_Y": where["G"][0][1],
        "THRONE_X": where["H"][0][0],
        "THRONE_Y": where["H"][0][1],
        "INFIRMARY_X": where["N"][0][0],
        "INFIRMARY_Y": where["N"][0][1],
        "STORES_X": stores[0],
        "STORES_Y": stores[1],
        "BOW_X": bow[0],
        "BOW_Y": bow[1],
        "SALVAGE_X": salvage[0],
        "SALVAGE_Y": salvage[1],
        "LADDERS_HOLD_TURNS": tuning["ladders"]["hold_turns"],
        "LADDER_TURN": tuning["ladders"]["ladder_turn"],
        "LADDER_DOWN_TURNS": tuning["ladders"]["down_turns"],
        "SOUTH_TURN": tuning["ladders"]["south_turn"],
        "STAIRS_X": where["s"][0][0],
        "STAIRS_Y": where["s"][0][1],
        "TILE_STAIRS_LEFT": make_map.STAIRS["left"] * 4,
        "TILE_STAIRS_RIGHT": make_map.STAIRS["right"] * 4,
        "TILE_BARRICADE": barricade * 4,
        "BARRICADE_HEALTH": tuning["barricade"]["health"],
        "MSG_SLEEPER_FIRST": MSG_FIRST + list(text).index(f"SLEEPER_{next(iter(tuning['asleep'])).upper()}"),
        **{name.upper(): value for name, value in tuning["training"].items()},
        **{name.upper(): value for name, value in tuning["evening"].items()},
        "START_SALVAGE": tuning["siege"]["start_salvage"],
        "CACHE_SALVAGE": tuning["siege"]["cache_salvage"],
        **{f"WALL_{k}": v for k, v in zip(("X", "Y", "WIDE", "HIGH"), make_map.WALL_SPOT)},
        **{f"LADDER_WEST_{k}": v for k, v in zip("XY", make_map.LADDER_WEST)},
        **{f"LADDER_EAST_{k}": v for k, v in zip("XY", make_map.LADDER_EAST)},
        "TILES_WALL": ", ".join(str(t * 4) for t in wall),
        "TILE_LADDER": ladder * 4,
        "BREACH_X": 6,
        "BREACH_Y": 12,
        "GAP_X": 10,
        "GAP_Y": 11,
        "TILE_RUBBLE": make_map.RUBBLE_TILES[0] * 4,
        "TILE_CHEST_OPEN": make_map.CHEST_OPEN * 4,
    }
    lines = ["/* Written by build.py. Do not edit. */", "#ifndef GENERATED_H", "#define GENERATED_H", ""]
    lines += [f"#define {k} {v}" for k, v in defines.items()] + ["", "#endif", ""]
    (out / "generated.h").write_text("\n".join(lines))

    groups = {}
    for side, key, u in everyone(tuning):
        for place in [{"group": side.capitalize()} | u] + ([u | u["also"]] if "also" in u else []):
            found = unit_lines(side, key, place)
            # Climbers come one a turn, so their group is in order of turns.
            groups.setdefault(place["group"], []).extend(zip(place.get("turns", [0] * len(found)), found))
    for name, chapter_two in (("units.inc", False), ("units2.inc", True)):
        units = ["/* Written by build.py from tuning.toml. Do not edit. */"]
        for group, entries in groups.items():
            if group.endswith("2") == chapter_two:
                units += ["", f"CONST_DATA struct UnitDefinition Units_{group}[] = {{"]
                units += [*(line for _, line in sorted(entries, key=lambda e: e[0])), "    { 0 },", "};"]
        (out / name).write_text("\n".join(units) + "\n")

    skip = dict(tuning["skip_to_evening"])
    health, (left, right) = skip.pop("health"), skip.pop("gate")
    siege = {"gate_left": left, "gate_right": right, **skip}
    start = ["/* Written by build.py from tuning.toml. Do not edit. */"]
    start += ["extern CONST_DATA struct UnitDefinition Units_Player[], Units_Asleep2[];"]
    start += ["static const u8 sStartHealth[][2] = {"]
    start += [f"    {{ PID_{key.upper()}, {value} }}," for key, value in health.items()] + ["    { 0, 0 },", "};"]
    start += ["static const u8 sStartSiege[][2] = {"]
    start += [f"    {{ SIEGE_{key.upper()}, {value} }}," for key, value in siege.items()] + ["};", ""]
    (out / "start.inc").write_text("\n".join(start))

    def bits(names):
        return " | ".join(f"1 << SUBJECT_{name.upper()}" for name in names) or "0"

    people = ["/* Written by build.py from tuning.toml. Do not edit. */", "static const struct Person sPeople[] = {"]
    for side, key, u in everyone(tuning):
        if side in ("player", "asleep"):
            start = ", ".join(str(u.get("training", {}).get(subject, 0)) for subject in SUBJECTS)
            people.append(
                f"    {{ PID_{key.upper()}, {bits(u.get('strong', []))}, {bits(u.get('weak', []))}, {{ {start} }} }},"
            )
    (out / "people.inc").write_text("\n".join([*people, "};", ""]))

    table = ["/* Written by build.py from text.txt. Do not edit. */"]
    for name, data in text.items():
        table.append(f"static const char Text_{name}[] = {{ {', '.join(str(b) for b in data)} }};")
    table += ["", "const char * const gOurText[] = {", *(f"    Text_{n}," for n in text), "};", ""]
    (out / "text.c").write_text("\n".join(table))


def write_pictures(pieces, places, out):
    lines = [
        "/* Written by build.py from art.txt. Do not edit. */",
        '#include "global.h"',
        "",
        f"const int gOurPieceCount = {len(places)};",
        f"const u16 gOurPiecePlaces[] = {{ {', '.join(map(str, places))} }};",
        f"const u32 gOurPieces[] = {{ {', '.join(map(hex, struct.unpack(f'<{len(pieces) // 4}I', pieces)))} }};",
        "",
    ]
    (out / "pictures.c").write_text("\n".join(lines))


# ---------------------------------------------------------------- compiling


def compile_code(decomp, out, symbols):
    """Compile everything to one block that sits at OUR_BASE. Returns its bytes and symbols."""
    agbcc = decomp / "tools/agbcc/bin/agbcc"
    if not agbcc.exists():
        sys.exit(f"No compiler at {agbcc}. See README.md, 'What to install'.")
    objects = []
    for source in (*sorted((HERE / "src").glob("*.c")), out / "text.c", out / "pictures.c"):
        flags = ["-nostdinc", "-undef", "-I", decomp / "tools/agbcc/include", "-iquote", decomp / "include"]
        flags += ["-iquote", decomp, "-iquote", out, "-iquote", HERE / "src"]
        c = run(["arm-none-eabi-cpp", *flags, source])
        asm, obj = out / f"{source.stem}.s", out / f"{source.stem}.o"
        run(
            [agbcc, "-mthumb-interwork", "-Wimplicit", "-Wparentheses", "-Werror", "-O2", "-fhex-asm", "-o", asm],
            input=c,
        )
        with asm.open("a") as f:
            f.write("\n\t.text\n\t.align 2, 0\n")
        run(["arm-none-eabi-as", "-mcpu=arm7tdmi", "-mthumb-interwork", asm, "-o", obj])
        objects.append(obj)

    game = out / "game_symbols.s"
    lines = [".syntax unified", ".thumb"]
    for name, (address, kind) in symbols.items():
        lines.append(f".global {name}")
        if kind == "code":
            lines += [".thumb_func", f".type {name}, %function", f".set {name}, {address + 1:#x}"]
        else:
            lines.append(f".set {name}, {address:#x}")
    game.write_text("\n".join(lines) + "\n")
    run(["arm-none-eabi-as", game, "-o", out / "game_symbols.o"])

    script = out / "link.ld"
    script.write_text(
        f"SECTIONS {{ . = {OUR_BASE:#x}; .rom : {{ *(.text*) . = ALIGN(4); *(.rodata*) . = ALIGN(4);"
        " *(.data*) . = ALIGN(4); } /DISCARD/ : { *(.comment) *(.ARM.attributes) } .bss : { *(.bss*) *(COMMON) }"
        ' ASSERT(SIZEOF(.bss) == 0, "no room for new variables in RAM") }\n'
    )
    elf, binary = out / "ours.elf", out / "ours.bin"
    run(["arm-none-eabi-ld", "-T", script, "-e", "0", *objects, out / "game_symbols.o", "-o", elf])
    run(["arm-none-eabi-objcopy", "-O", "binary", "-j", ".rom", elf, binary])
    ours = {}
    for line in run(["arm-none-eabi-nm", elf]).decode().splitlines():
        address, _, name = line.split()
        ours[name] = int(address, 16)
    return binary.read_bytes(), ours


# ---------------------------------------------------------------- the ROM


class Rom:
    def __init__(self, data):
        self.data = bytearray(data)

    def read(self, address, size):
        return bytes(self.data[address - ROM_BASE : address - ROM_BASE + size])

    def write(self, address, data):
        self.data[address - ROM_BASE : address - ROM_BASE + len(data)] = data

    def u32(self, address):
        return struct.unpack("<I", self.read(address, 4))[0]

    def write_u32(self, address, value):
        self.write(address, struct.pack("<I", value))

    def append(self, data):
        while len(self.data) % 4:
            self.data.append(0)
        address = ROM_BASE + len(self.data)
        self.data += data
        return address

    def replace_function(self, address, new):
        """Make the game's function at address jump straight to ours."""
        assert address % 4 == 0
        self.write(address, struct.pack("<HHI", 0x4B00, 0x4718, new | 1))  # ldr r3, =new; bx r3


def lz77_unpack(rom, address):
    header = rom.u32(address)
    assert header & 0xFF == 0x10, "expected compressed data"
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


def lz77_store(data):
    """The game's compressed format, without bothering to make it smaller."""
    out = bytearray(struct.pack("<I", 0x10 | len(data) << 8))
    for i in range(0, len(data), 8):
        out += b"\0" + data[i : i + 8]
    return bytes(out)


def class_numbers(decomp):
    header = (decomp / "include/constants/classes.h").read_text()
    return {name: int(n, 0) for name, n in re.findall(r"CLASS_(\w+)\s*=\s*(0x[0-9A-Fa-f]+|\d+)", header)}


def set_characters(rom, symbols, tuning, classes, message):
    seen = set()
    for _, key, u in everyone(tuning):
        assert u["id"] not in seen, f"{key} shares its id with someone else"
        seen.add(u["id"])
        at = symbols["gCharacterData"][0] + (u["id"] - 1) * CHARACTER_SIZE
        number = classes[u["class"]]
        base = struct.unpack("6b", rom.read(symbols["gClassData"][0] + (number - 1) * CLASS_SIZE + 0x0B, 6))
        health, power, skill, speed, luck, defence, resistance = u["stats"]
        own = [a - b for a, b in zip((health, power, skill, speed, defence, resistance), base)]
        rom.write(at, struct.pack("<H", message[f"NAME_{key.upper()}"]))
        rom.write(at + 5, struct.pack("<BH", number, u.get("face", 0)))
        rom.write(at + 0x0B, struct.pack("8b", u["level"], *own, luck))
        ranks = bytearray(8)
        if "weapon" in u:
            ranks[WEAPON_RANK_SLOT[u["weapon"].split("_")[0]]] = 1
        rom.write(at + 0x14, ranks)
        rom.write_u32(at + 0x2C, 0)  # no support partners


def set_terrain(rom, symbols, rubble):
    spot = make_map.RUBBLE
    for name, (address, _) in symbols.items():
        if name.startswith("TerrainTable_MovCost_") and rom.read(address + spot, 1)[0] < 0x80:
            rom.write(address + spot, bytes([rubble["move_cost"]]))
    rom.write(symbols["TerrainTable_Avo_Common"][0] + spot, bytes([rubble["avoid"]]))
    rom.write(symbols["TerrainTable_Def_Common"][0] + spot, bytes([rubble["defence"]]))


def draw_map(rom, symbols, rows):
    """The chapter's map, and the castle tile set with our own pictures added."""

    def asset(number):
        return rom.u32(symbols["gChapterDataAssetTable"][0] + number * 4)

    tiles = art.TileSet(
        lz77_unpack(rom, asset(CASTLE_PIECES)),
        lz77_unpack(rom, asset(CASTLE_TILES)),
        rom.read(asset(CASTLE_COLOURS), 320),
        rom.read(asset(WATER_COLOURS), 32),
    )
    grid, wall, ladder, barricade = make_map.choose_tiles(rows, tiles, art.read_art(HERE / "art.txt"))
    used = {tile for row in grid for tile in row} | {make_map.CHEST_OPEN, make_map.RUBBLE_TILES[0]}
    used |= {*wall, ladder, barricade}
    return make_map.map_bytes(grid), wall, ladder, barricade, *tiles.finish(used)


def set_chapters(rom, symbols, ours, tuning, drawn, message):
    assets, chapter = symbols["gChapterDataAssetTable"][0], symbols["gChapterDataTable"][0]
    layout, config, colours = drawn

    # Slots 3, 4, 6, 7, 8 and 10 belong to the original prologue and chapter 1, which these replace.
    rom.write_u32(assets + 3 * 4, rom.append(lz77_store(config)))
    rom.write_u32(assets + 4 * 4, rom.append(lz77_store(layout)))
    rom.write_u32(assets + 6 * 4, ours["Chapter_MapChanges"])
    rom.write_u32(assets + 7 * 4, ours["Chapter_Events"])
    rom.write_u32(assets + 8 * 4, rom.append(colours))
    rom.write_u32(assets + 10 * 4, ours["Ladders_Events"])

    for events, turns, title, status in (
        (7, tuning["chapter"]["hold_turns"], "CHAPTER_TITLE", "GOAL_STATUS"),
        (10, tuning["ladders"]["hold_turns"], "LADDERS_TITLE", "LADDERS_STATUS"),
    ):
        rom.write(chapter + 4, bytes([CASTLE_PIECES, 0, 8, 3, 4, CASTLE_WATER, 0, 6]))
        rom.write(chapter + 0x10, bytes([8, 4]))  # where the camera starts
        rom.write(chapter + 0x13, bytes([19]))  # castle battle backgrounds
        rom.write(chapter + 0x2C, bytes([tuning["gate"]["health"]]))
        rom.write(chapter + 0x70, struct.pack("<HHB", message[title], message[title], events))
        rom.write(chapter + 0x88, struct.pack("<HHBBB", message[status], message["GOAL_WINDOW"], 2, turns + 1, 0))
        chapter += CHAPTER_SIZE


def set_pictures(rom, symbols, tuning):
    titles, portraits = symbols["chap_title_data"][0], symbols["portrait_data"][0]
    words = [tuning[chapter]["title"] for chapter in ("chapter", "ladders")]
    pictures = [small_art.title(w, rom, titles, lz77_unpack) for w in words]  # made of titles we then replace
    for i, picture in enumerate(pictures):
        rom.write_u32(titles + i * small_art.TITLE_SIZE, rom.append(lz77_store(picture)))
    for number in NO_SMALL_FACE:
        picture = small_art.small_face(rom, portraits, number)
        rom.write_u32(portraits + (number - 1) * small_art.PORTRAIT_SIZE + 4, rom.append(lz77_store(picture)))


def set_hooks(rom, symbols, ours):
    rom.replace_function(symbols["GetStringFromIndex"][0], ours["Hook_GetString"])
    rom.replace_function(symbols["GetStringFromIndexInBuffer"][0], ours["Hook_GetStringInBuffer"])
    rom.replace_function(symbols["UnpackChapterMapGraphics"][0], ours["Hook_UnpackMapGraphics"])
    rom.replace_function(symbols["ItemGot_GotLeItem"][0], ours["Hook_GotItem"])
    rom.replace_function(symbols["GetBattleUnitExpGain"][0], ours["Hook_BattleExp"])

    rom.replace_function(symbols["ComputeBattleUnitSupportBonuses"][0], ours["Hook_BattleSkills"])

    # Without this, "Attack" beside the gate offers to break your own gate.
    rom.write(symbols["TryAddTrapsToTargetList"][0], b"\x70\x47")  # bx lr

    # The title screen's "open the save menu" step becomes our quick start,
    # and its step into the original story is skipped.
    script = symbols["gProcScr_GameControl"][0]
    for old, new in (("StartSaveMenu", "Hook_StartSaveMenu"), ("GameCtrlStartIntroMonologue", "Hook_SkipOldStory")):
        call = symbols[old][0] | 1
        steps = [a for a in range(script, script + 0x400, 8) if rom.u32(a) == 2 and rom.u32(a + 4) == call]
        assert len(steps) == 1
        rom.write_u32(steps[0] + 4, ours[new] | 1)

    # Losing goes through one short event script, whatever the reason.
    script, old = symbols["EventScr_GameOver"][0], symbols["EventCallGameOverExt"][0] | 1
    steps = [a for a in range(script, script + 0x20, 4) if rom.u32(a) == old]
    assert len(steps) == 1
    rom.write_u32(steps[0], ours["Hook_GameOver"] | 1)

    # Nobody has scripted last words, and Tamsin can die without ending the game.
    rom.write(symbols["gDefeatTalkList"][0], b"\xff\xff")

    # Two new enemy plans at the end of the game's table of them.
    plans = symbols["gpAi2Table"][0]
    table = rom.read(rom.u32(plans), 0x13 * 4)
    table += struct.pack("<II", ours["AiPlan_Throne"], ours["AiPlan_Infirmary"])
    address = rom.append(table)
    for i in range(3):
        rom.write_u32(plans + i * 4, address)

    # Patch and Topple go right below Seize and the two kinds of Attack.
    menu = symbols["gUnitActionMenuDef"][0] + 8
    items, start = [], rom.u32(menu)
    while rom.read(start, MENU_ITEM_SIZE) != bytes(MENU_ITEM_SIZE):
        items.append(rom.read(start, MENU_ITEM_SIZE))
        start += MENU_ITEM_SIZE
    items[3:3] = [rom.read(ours[name], MENU_ITEM_SIZE) for name in ("Patch_MenuItem", "Topple_MenuItem")]
    rom.write_u32(menu, rom.append(b"".join(items) + bytes(MENU_ITEM_SIZE)))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("rom", type=Path)
    parser.add_argument("-o", "--output", type=Path, default=HERE / "build/the-long-siege.gba")
    parser.add_argument("--decomp", type=Path, default=os.environ.get("FE8_DECOMP", HERE / "build/fireemblem8u"))
    parser.add_argument("--stand-in", action="store_true", help="accept a ROM that is not the real game (tests only)")
    args = parser.parse_args()

    data = args.rom.read_bytes()
    found = hashlib.sha1(data).hexdigest()
    if found != CLEAN_SHA1 and not args.stand_in:
        sys.exit(
            "This is not an unchanged US copy of Fire Emblem: The Sacred Stones.\n"
            f"  its SHA-1:  {found}\n  needed:     {CLEAN_SHA1}"
        )
    assert len(data) == OUR_BASE - ROM_BASE, "the game should be exactly 16 MB"
    if args.output.resolve() == args.rom.resolve():
        sys.exit("The output would overwrite your original game file.")

    out = HERE / "build"
    out.mkdir(exist_ok=True)
    tuning = tomllib.loads((HERE / "tuning.toml").read_text())
    rows = make_map.read_grid(HERE / "map.txt")
    text = read_text(HERE / "text.txt")
    for _, key, u in everyone(tuning):
        text[f"NAME_{key.upper()}"] = u["name"].encode("ascii") + b"\0"
    message = {name: MSG_FIRST + i for i, name in enumerate(text)}
    symbols = {}
    for line in (HERE / "symbols.txt").read_text().splitlines():
        if line and not line.startswith("#"):
            name, address, kind = line.split()
            symbols[name] = (int(address, 16), kind)

    rom = Rom(data)
    layout, wall, ladder, barricade, config, colours, pieces, places = draw_map(rom, symbols, rows)
    write_generated(tuning, text, rows, wall, ladder, barricade, out)
    write_pictures(pieces, places, out)
    decomp = Path(args.decomp).resolve()
    code, ours = compile_code(decomp, out, symbols)

    assert rom.append(code) == OUR_BASE
    set_characters(rom, symbols, tuning, class_numbers(decomp), message)
    set_terrain(rom, symbols, tuning["rubble"])
    set_chapters(rom, symbols, ours, tuning, (layout, config, colours), message)
    set_pictures(rom, symbols, tuning)
    set_hooks(rom, symbols, ours)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(rom.data)
    print(f"Version {tuning['version']}: wrote {args.output} ({len(rom.data) - len(data):,} bytes added)")


if __name__ == "__main__":
    main()
