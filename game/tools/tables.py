"""The numbers: tables/*.toml, and putting them into the game's own tables.

Every file can hold any of these, and a name may be used only once over all files:

    [numbers]            NAME = 3          a number the C code knows by that name
    [class.Name]         slot, stats, growth  on top of docs/arena/classes/data/classes.json. Also moves, how they
                                           fight on the battle screen with each weapon, by the game's own animations
    [person.name]        id, name, class   someone who can fight, as PID_NAME. Also face, help for a message name, and
                                           captain = true, and woman = true for the figure they wear
    [face.name]          a portrait that isn't ours, see faces.py. of = "name" says whose it is if they are called
                                           otherwise, like = 0x02 which of the original's is used without it,
                                           trim = true that colors may be joined if there are too many
    [look.Class]         the figures that a class wears on the map, see looks.toml and figures.py
    [item.NAME]          slot, fields      changes to one of the game's items, as ITEM_NAME in the decomp or ours.
                                           docs/arena/ITEMS.md says which slots are taken. Also look = "AXE_IRON",
                                           whose battle look it borrows, bonus = { def = 2 } while it is in hand, and
                                           against = ["Shield"], the classes it is strong against
    [set.name]           tile set numbers  where tiles are cut from
    [tile.name]          set, tile, terrain  a kind of floor, as TILE_NAME. Or on, draw: another with drawings on it,
                                           and its terrain too if that differs
    [drawing.name]       colors, rows      a drawing of ours, 16 by 16. "." lets the tile show through
    [terrain.NAME]       cost, defense, avoid  changes to a kind of ground, for whoever doesn't fly
    [fight.name]         arena, blue, red  a fixed fight, as FIGHT_NAME. With kind = "captain" it is won
                                           when their captain is down. Someone in it can have another class
"""

import json
import re
import struct
import tomllib
from pathlib import Path
from typing import Any

from compiler import Symbol
from rom import Rom

Table = dict[str, Any]
SECTIONS = ("numbers", "class", "person", "item", "set", "tile", "drawing", "terrain", "fight", "face", "look")
STATS = ("hp", "pow", "skl", "spd", "def", "res", "con", "mov")
KINDS = ("Sword", "Lance", "Axe", "Bow", "Staff", "Anima", "Light", "Dark")
BOSS = 0x8000  # the trait that the game gives to bosses, with a shield over their figure
BY_KIND, EMPTY_HANDS = 0x100, 9  # in a list of battle animations: this goes for a whole kind of weapon, and for none
KEPT_TRAITS = 0x5D01  # riding, flying, being a woman, and having been promoted
EVERY_WEAPON = 181  # rank A. The next one up, S, gives a bonus of its own
CHARACTER, CLASS, ITEM = 52, 84, 36  # bytes in one entry of the game's tables
OLD_ITEMS, ITEMS = 206, 255  # how many kinds of item the game has, and how many a unit can tell apart
ITEM_CODE = (0x08016400, 0x08017800)  # the only code that looks things up in the table of items
BONUSES = ("hp", "pow", "skl", "spd", "def", "res", "lck", "mov", "con")

# Where a field of an item sits, and how it is stored
ITEM_FIELDS = {
    "name": (0x00, "H"),
    "help": (0x02, "H"),
    "use_help": (0x04, "H"),
    "kind": (0x07, "B"),
    "attributes": (0x08, "I"),
    "uses": (0x14, "B"),
    "might": (0x15, "B"),
    "hit": (0x16, "B"),
    "weight": (0x17, "B"),
    "crit": (0x18, "B"),
    "range": (0x19, "B"),
    "price": (0x1A, "H"),
    "rank": (0x1C, "B"),
    "icon": (0x1D, "B"),
    "use_effect": (0x1E, "B"),
    "effect": (0x1F, "B"),
}
ITEM_EXTRAS = {"slot", "look", "bonus", "against"}


def read(paths: list[Path], classes: Path) -> Table:
    tables: Table = {section: {} for section in SECTIONS}
    for path in paths:
        for section, entries in tomllib.loads(path.read_text()).items():
            if section not in tables:
                raise SystemExit(f"{path.name}: [{section}] means nothing. Known: {', '.join(SECTIONS)}")
            for name, entry in entries.items():
                if name in tables[section]:
                    raise SystemExit(f"{path.name}: {section} {name} is in another file too")
                tables[section][name] = entry
    library = json.loads(classes.read_text())
    for made in library["classes"]:
        entry = {
            "slot": made["slot"],
            "weapons": made["weapons"],
            **made["base"],
            "growth": made["growth"],
            "gains": [made[gain] for gain in ("gain3", "gain6") if gain in made],
            **tables["class"].get(made["name"], {}),
        }
        tables["class"][made["name"]] = entry
    check(tables)
    return {**tables, "paths": library["paths"], "legend": library["gain9"]}


def constant(name: str) -> str:
    return re.sub(r"\W+", "_", name).upper()


def check(tables: Table) -> None:
    for section, key in (("class", "slot"), ("person", "id"), ("item", "slot")):
        seen: dict[int, str] = {}
        for name, entry in tables[section].items():
            other = seen.setdefault(entry[key], name)
            if other != name:
                raise SystemExit(f"{section} {name} and {other} both have {key} {entry[key]}")
    for name, person in tables["person"].items():
        if person["class"] not in tables["class"]:
            raise SystemExit(f"{name} is a {person['class']}, which is not one of our classes")
        if not 0 < person["id"] < 0x100:
            raise SystemExit(f"{name}: ids go from 1 to 255")
    if tables["look"].keys() - tables["class"].keys():
        raise SystemExit(f"a look is for a class that doesn't exist: {tables['look'].keys() - tables['class'].keys()}")
    for name, entry in tables["item"].items():
        if not 0 < entry["slot"] < ITEMS:
            raise SystemExit(f"item {name}: slots go from 1 to {ITEMS - 1}")
        if set(entry.get("against", [])) - tables["class"].keys() or set(entry.get("bonus", {})) - set(BONUSES):
            raise SystemExit(f"item {name}: it is against a class or gives a bonus that doesn't exist")
        unknown = set(entry) - ITEM_EXTRAS - ITEM_FIELDS.keys()
        if unknown:
            raise SystemExit(f"item {name}: {', '.join(unknown)} means nothing. Known: {', '.join(ITEM_FIELDS)}")
    for name, drawing in tables["drawing"].items():
        rows = drawing["rows"].split()
        if len(rows) != 16 or {len(row) for row in rows} != {16} or {*"".join(rows)} - {".", *drawing["colors"]}:
            raise SystemExit(f"drawing {name}: it needs 16 rows of 16, with a color for every letter")
    for name, tile in tables["tile"].items():
        if "on" in tile:
            if "on" in tables["tile"].get(tile["on"], {"on": ""}) or set(tile["draw"]) - tables["drawing"].keys():
                raise SystemExit(f"tile {name}: it must be drawn on a tile of the game's, with drawings that exist")
        elif tile["set"] not in tables["set"]:
            raise SystemExit(f"tile {name}: there is no set called {tile['set']}")


def names(tables: Table) -> dict[str, bytes]:
    """Words that come from tables, by message name."""
    return {
        **{f"NAME_{constant(n)}": p["name"].encode("ascii") + b"\0" for n, p in tables["person"].items()},
        **{f"CLASS_{constant(n)}": n.encode("ascii") + b"\0" for n in tables["class"]},
    }


def constants(tables: Table) -> dict[str, int]:
    return {
        **tables["numbers"],
        **{f"PID_{constant(n)}": p["id"] for n, p in tables["person"].items()},
        **{f"JOB_{constant(n)}": c["slot"] for n, c in tables["class"].items()},
        **{f"ITEM_{constant(n)}": i["slot"] for n, i in tables["item"].items()},
        **{f"FIGHT_{constant(n)}": i for i, n in enumerate(tables["fight"])},
    }


def fights_code(tables: Table, arenas: dict[str, Table]) -> str:
    """The fixed fights, and where teams start in each arena, as C."""
    lines = ["/* Written by build.py from tables/. Do not edit. */", '#include "roar.h"', ""]
    rows = []
    for name, fight in tables["fight"].items():
        arena = arenas[fight["arena"]]
        spawns = []
        for side, faction in (("blue", "FACTION_BLUE"), ("red", "FACTION_RED")):
            starts = arena["starts"][side]
            if len(fight[side]) > len(starts):
                raise SystemExit(f"fight {name}: {fight['arena']} has only {len(starts)} places for {side}")
            for who, (x, y) in zip(fight[side], starts, strict=False):
                person = tables["person"][who["who"]]
                job = tables["class"][who.get("class", person["class"])]
                stats = [who.get(stat, job[stat]) for stat in STATS[:6]]
                items = ", ".join(f"ITEM_{item}" for item in who["items"])
                spawns.append(
                    f"    {{ {faction}, PID_{constant(who['who'])}, {job['slot']}, {who.get('level', 1)}, {x}, {y},"
                    f" {{ {', '.join(map(str, stats))} }}, {{ {items} }} }},"
                )
        ident = re.sub(r"\W+", "_", name)
        kind = fight.get("kind", "melee").upper()
        if kind == "CAPTAIN" and not any(tables["person"][who["who"]].get("captain") for who in fight["red"]):
            raise SystemExit(f"fight {name}: a captain's bout needs a captain")
        if spawns:
            lines += [f"static CONST_DATA struct Spawn sSpawns_{ident}[] = {{", *spawns, "};", ""]
        rows.append(
            f"    {{ ARENA_{constant(fight['arena'])}, BOUT_{kind}, {len(spawns)},"
            f" {f'sSpawns_{ident}' if spawns else '0'} }},"
        )
    lines += ["CONST_DATA struct Fight gFights[] = {", *rows, "};", ""]
    lines += ["CONST_DATA struct Starts gStarts[] = {"]
    for name, arena in arenas.items():
        blue, red = arena["starts"]["blue"], arena["starts"]["red"]
        spots = [", ".join(f"{{ {x}, {y} }}" for x, y in side) for side in (blue, red)]
        lines.append(f"    {{ ARENA_{constant(name)}, {len(blue)}, {len(red)}, {{ {spots[0]} }}, {{ {spots[1]} }} }},")
    lines += ["};", ""]
    return "\n".join(lines)


def classes_code(tables: Table) -> str:
    """Who can become what, and what it gives, as C."""

    def job(name: str) -> str:
        return f"JOB_{constant(name)}"

    def row(gain: dict[str, int]) -> str:
        return "{ " + ", ".join(str(gain[stat]) for stat in STATS[:6]) + " }"

    paths = [f"    {{ {job(n)}, {{ {', '.join(map(job, to))} }} }}," for n, to in tables["paths"].items()]
    gains = [
        f"    {{ {job(n)}, {row(c['gains'][0])}, {row(c['gains'][1])} }},"
        for n, c in tables["class"].items()
        if c.get("gains")
    ]
    lines = [
        "/* Written by build.py from docs/arena/classes/data/classes.json. Do not edit. */",
        '#include "classes.h"',
        "",
    ]
    lines += ["CONST_DATA struct Path gPaths[] = {", *paths, "    { 0 },", "};", ""]
    lines += ["CONST_DATA struct Gains gGains[] = {", *gains, "    { 0 },", "};", ""]
    lines += [f"CONST_DATA s8 gLegendGains[6] = {row(tables['legend'])};", ""]
    return "\n".join(lines)


def looks_code(tables: Table) -> str:
    """Which of the original's items each new one looks like in battle, as C."""
    lines = ["/* Written by build.py from tables/. Do not edit. */", '#include "roar.h"', ""]
    lines += ["CONST_DATA u8 gItemLooks[][2] = {"]
    lines += [f"    {{ ITEM_{n}, ITEM_{i['look']} }}," for n, i in tables["item"].items() if "look" in i]
    return "\n".join([*lines, "    { 0, 0 },", "};", ""])


def write_items(rom: Rom, symbols: dict[str, Symbol], tables: Table, message: dict[str, int]) -> None:
    """The game's table of items has no room behind it, so a longer copy takes its place."""
    old = symbols["gItemData"].address
    new = rom.append(rom.read(old, OLD_ITEMS * ITEM) + bytes((ITEMS - OLD_ITEMS) * ITEM))
    for slot in range(OLD_ITEMS, ITEMS):
        rom.write(new + slot * ITEM + 6, bytes([slot, 9]))  # an item that does nothing
    for name, entry in tables["item"].items():
        at = new + entry["slot"] * ITEM
        assert rom.read(at + 6, 1)[0] == entry["slot"], name
        for key, value in entry.items():
            if key in ITEM_FIELDS:
                offset, kind = ITEM_FIELDS[key]
                rom.write(at + offset, struct.pack(f"<{kind}", message[value] if isinstance(value, str) else value))
        if "bonus" in entry:
            given = struct.pack("9b", *(entry["bonus"].get(stat, 0) for stat in BONUSES))
            rom.write_u32(at + 0x0C, rom.append(given) if any(given) else 0)
        if "against" in entry:
            slots = [tables["class"][job]["slot"] for job in entry["against"]]
            rom.write_u32(at + 0x10, rom.append(bytes([*slots, 0])) if slots else 0)
    rom.write(old, rom.read(new, OLD_ITEMS * ITEM))  # for tests, which look there
    for at in range(*ITEM_CODE, 4):
        if rom.u32(at) == old:
            rom.write_u32(at, new)


def write(rom: Rom, symbols: dict[str, Symbol], tables: Table, message: dict[str, int]) -> None:
    """Put classes, people and items into the game's tables."""
    for name, entry in tables["class"].items():
        at = symbols["gClassData"].address + (entry["slot"] - 1) * CLASS
        assert rom.read(at + 4, 1)[0] == entry["slot"], name
        rom.write(at, struct.pack("<H", message[f"CLASS_{constant(name)}"]))
        rom.write(at + 0x0B, struct.pack("8b", *(entry[stat] for stat in STATS)))
        rom.write(at + 0x13, bytes([63, 31, 31, 31, 31, 31, 25]))  # the most the game can store
        rom.write(at + 0x1B, bytes(entry["growth"][stat] for stat in STATS[:6]))  # which stats a level favors
        rom.write(at + 0x2C, bytes(EVERY_WEAPON if kind in entry["weapons"] else 0 for kind in KINDS))
        # riding on, stealing, picking locks, finishing blows, summoning: our classes have powers of their own
        traits = int.from_bytes(rom.read(at + 0x28, 4), "little")
        rom.write_u32(at + 0x28, traits & KEPT_TRAITS)
        if "moves" in entry:
            kinds = {**{kind: i for i, kind in enumerate(KINDS)}, "None": EMPTY_HANDS}
            moves = [struct.pack("<HH", BY_KIND | kinds[kind], number) for kind, number in entry["moves"].items()]
            rom.write_u32(at + 0x34, rom.append(b"".join(moves) + bytes(4)))
    for name, person in tables["person"].items():
        at = symbols["gCharacterData"].address + (person["id"] - 1) * CHARACTER
        rom.write(at, struct.pack("<HH", message[f"NAME_{constant(name)}"], message[person.get("help", "HELP_PERSON")]))
        rom.write(
            at + 5,
            struct.pack(
                "<BHBB", tables["class"][person["class"]]["slot"], person.get("face", 0), person.get("small_face", 0), 0
            ),
        )
        rom.write(at + 0x0B, bytes([1]) + bytes(8 + 8 + 7))  # level 1, and nothing on top of the class
        rom.write(at + 0x28, struct.pack("<II", BOSS if person.get("captain") else 0, 0))  # and no friends
        rom.write(symbols["gAnimCharaPalConfig"].address + person["id"] * 7, bytes(7))  # nor their battle colors
    write_items(rom, symbols, tables, message)
