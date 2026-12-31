"""Playing the real game by script. Everything here goes through what a player has, buttons, or looks at memory.

game = Game.start("empty")          straight to a fight from tables/, with battle animations off
game.act("orsa", (5, 4), "Wait")    move someone and pick a command by its name
"""

import json
import os
import struct
import subprocess
import tempfile
import unittest
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Self

from saving import COPIES, EVERYTHING, Record, in_save

HERE = Path(__file__).resolve().parent.parent
BUILD = HERE / "build"
ROM = BUILD / "the-roar.gba"
SHOTS = Path(os.environ.get("ROAR_SHOTS", BUILD / "shots"))

UNIT, CHARACTER = 0x48, 52
STEPS = (  # as in src/run.h
    *("NONE", "HOUSE", "NOBLE", "WEAPON", "PAST", "FIGHTERS", "CHANT", "QUARTERS", "WON", "LEVEL", "DEAL"),
    *("REWARD", "REST", "SHOP", "ROAD", "NAME", "PATRON", "READY", "FIGHT", "FREE"),
)
MOVED, DEAD = 0x2, 0x4
TITLE = 400  # frames until the title listens


def symbol(name: str) -> int:
    return _symbols[name]


def _read_symbols() -> dict[str, int]:
    found = {}
    for line in (HERE / "symbols.txt").read_text().splitlines()[1:]:
        name, address, _, _ = line.split()
        found[name] = int(address, 16)
    return found


_symbols = _read_symbols()
_names: dict[str, dict[str, int]] = {}


def names() -> dict[str, dict[str, int]]:
    """What the last build called things: messages, constants and places in memory."""
    if not _names:
        _names.update(json.loads((BUILD / "names.json").read_text()))
    return _names


def constant(name: str) -> int:
    return names()["constants"][name]


@dataclass
class Unit:
    slot: int  # 1 and up are ours, 0x81 and up are rivals
    person: int
    job: int
    state: int
    at: tuple[int, int]
    max_health: int
    health: int
    stats: tuple[int, ...]  # power, skill, speed, defense, resistance
    items: list[tuple[int, int]]  # which, and uses left

    @property
    def alive(self) -> bool:
        return not self.state & DEAD


HOUSES = ("", "WARLORD", "BEASTMASTER", "STANDARD_BEARER", "CROWDPLEASER")  # HOUSE_ in src/houses.h


class Game:
    record: Record | None = EVERYTHING
    """What earlier runs left in the save. With None it is as empty as a new one. Otherwise everything is open, so that
    tests of other things need not know about locks."""

    patience = 60  # how often Fight.call looks whether our steps are done, every two frames

    def __init__(self) -> None:
        if "FE8_ROM" not in os.environ:
            raise unittest.SkipTest("needs the original game. See check.py")
        harness = build_harness()
        self.process = subprocess.Popen([harness, ROM], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)

    @classmethod
    def start(cls, fight: str = "first", animations: bool = False) -> Self:
        game = cls()
        game.wait(TITLE)
        game.new_run(fight, animations)
        return game

    def new_run(self, fight: str = "first", animations: bool = False) -> None:
        """From the title to the first turn of a fight. Throws a suspended fight away."""
        self.want(fight)
        self.leave_title("s")
        self.wait_for_turn()
        if not animations:
            self.animations_off()

    def want(self, fight: str) -> None:
        """At the title: Start begins this fight in place of a run."""
        self.write(self.place("gWantedFight"), bytes([constant(f"FIGHT_{fight.upper()}") + 1]))

    def start_run(
        self, seed: int = 1, step: str = "", won: int = 0, stop: int = 0, past: int = 0, house: str = ""
    ) -> None:
        """From the title into a run with this seed. step: begin there, such as "SHOP", after that many wins and with
        the noble, who was past before, Orsa and Kesh. The house of the Beastmaster has a Hound and a Spider instead.
        Without a step it begins at the beginning. Throws whatever was suspended away."""
        steps = STEPS.index(step) if step else 0
        self.write(self.place("gWantedRun"), struct.pack("<I5B", seed, steps, won, stop, past, HOUSES.index(house)))
        self.leave_title("s")

    def leave_title(self, held: str = "") -> None:
        """Press Start until the title is gone. held: buttons to keep down meanwhile. Without Select the opening menu
        is on the way, where Start picks the first row: Continue, or New run if there is nothing to go on with."""
        self.bring_record()
        for _ in range(60):
            if self.map_is_up() or self.day_is_on():
                return
            self.hold(held + "S", 3)
            for _ in range(4):  # some tests change things right after this, before the first screen is drawn
                if self.map_is_up() or self.day_is_on():
                    break
                if held:
                    self.hold(held, 3)
                else:
                    self.wait(3)
        raise AssertionError("the title never went away")

    def bring_record(self) -> None:
        """Before the title is left: the save knows what earlier runs left, unless it knows something already."""
        if self.record and not any(self.read(copy, 3) == b"REC" for copy in COPIES):
            self.write(COPIES[0], in_save(self.record.pack()))

    def close(self) -> None:
        assert self.process.stdin and self.process.stdout
        self.process.stdin.close()
        self.process.stdout.close()
        self.process.wait()

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    # ---------------------------------------------------------------- the console

    def send(self, order: str) -> None:
        assert self.process.stdin
        self.process.stdin.write(order + "\n")
        self.process.stdin.flush()

    def read(self, address: int, size: int) -> bytes:
        self.send(f"r {address:x} {size}")
        assert self.process.stdout
        return bytes.fromhex(self.process.stdout.readline())

    def write(self, address: int, data: bytes) -> None:
        self.send(f"p {address:x} {data.hex()}")

    def u32(self, address: int) -> int:
        return int.from_bytes(self.read(address, 4), "little")

    def wait(self, frames: int) -> None:
        self.send(f"w {frames}")

    def hold(self, keys: str, frames: int) -> None:
        self.send(f"k {keys} {frames}")

    def press(self, key: str, then: int = 10) -> None:
        self.hold(key, 3)
        self.wait(then)

    def power_cycle(self) -> None:
        self.send("x")
        self.wait(TITLE)

    def screenshot(self, name: str) -> Path:
        """Saves a picture in build/shots, twice as big as the screen, and says where."""
        SHOTS.mkdir(parents=True, exist_ok=True)
        raw, png = SHOTS / f"{name}.ppm", SHOTS / f"{name}.png"
        self.send(f"s {raw}")
        self.read(0x02000000, 1)  # the harness is done with it once it answers
        try:
            from PIL import Image
        except ImportError:
            return raw
        with Image.open(raw) as picture:
            picture.resize((480, 320), Image.Resampling.NEAREST).save(png)
        raw.unlink()
        return png

    # ---------------------------------------------------------------- what the game knows

    def known(self) -> Record:
        """What outlives the run, as it is now"""
        return Record.unpack(self.read(self.place("gRecord"), len(EVERYTHING.pack())))

    def place(self, name: str) -> int:
        """Where one of our own variables is."""
        return names()["places"][name]

    def map_is_up(self) -> bool:
        return self.find_proc("gProc_BMapMain") != 0

    def day_is_on(self) -> bool:
        """A run is between two bouts."""
        return self.find_proc("sProc_Day") != 0

    def is_opening(self) -> bool:
        """The title or its menu is up, where B goes back."""
        return self.find_proc("sProc_Title") != 0 or self.find_proc("sProc_Opening") != 0

    def find_proc(self, script: str) -> int:
        """The address of a running routine, the game's or ours, or 0. They sit in one list of 64."""
        start, size = symbol("sProcArray"), 0x6C
        data = self.read(start, 64 * size)
        wanted = (_symbols[script] if script in _symbols else self.place(script)).to_bytes(4, "little")
        return next((start + i for i in range(0, len(data), size) if data[i : i + 4] == wanted), 0)

    @property
    def turn(self) -> int:
        return int.from_bytes(self.read(symbol("gPlaySt") + 0x10, 2), "little")

    @property
    def side(self) -> int:
        """Whose turn it is: 0 ours, 0x80 the rivals', 0x40 nobody's."""
        return self.read(symbol("gPlaySt") + 0x0F, 1)[0]

    @property
    def message(self) -> str:
        """The last words the game looked up, if they are ours."""
        number = self.u32(symbol("sActiveMsg"))
        return next((name for name, n in names()["messages"].items() if n == number), "")

    def cursor(self) -> tuple[int, int]:
        x, y = struct.unpack("<hh", self.read(symbol("gBmSt") + 0x14, 4))
        return x, y

    def units(self, side: str = "blue red") -> Iterator[Unit]:
        for name, array, first, count in (("blue", "gUnitArrayBlue", 1, 20), ("red", "gUnitArrayRed", 0x81, 50)):
            if name not in side:
                continue
            data = self.read(symbol(array), count * UNIT)
            for i in range(count):
                u = data[i * UNIT : (i + 1) * UNIT]
                character, job, state = (
                    struct.unpack_from("<I", u)[0],
                    struct.unpack_from("<I", u, 4)[0],
                    struct.unpack_from("<I", u, 12)[0],
                )
                if character:
                    yield Unit(
                        slot=first + i,
                        person=(character - symbol("gCharacterData")) // CHARACTER + 1,
                        job=(job - symbol("gClassData")) // 84 + 1,
                        state=state,
                        at=(u[16], u[17]),
                        max_health=u[18],
                        health=u[19],
                        stats=tuple(u[20:25]),
                        items=[(u[i], u[i + 1]) for i in range(30, 40, 2) if u[i]],
                    )

    def unit(self, who: str) -> Unit:
        """Someone by their name in tables/."""
        number = constant(f"PID_{who.upper()}")
        return next(u for u in self.units() if u.person == number)

    def unit_address(self, who: str) -> int:
        return self.unit_address_of(self.unit(who).slot)

    def unit_address_of(self, slot: int) -> int:
        return (
            symbol("gUnitArrayRed") + (slot - 0x81) * UNIT
            if slot > 0x80
            else symbol("gUnitArrayBlue") + (slot - 1) * UNIT
        )

    def terrain(self, x: int, y: int) -> int:
        rows = self.u32(symbol("gBmMapTerrain"))
        return self.read(self.u32(rows + 4 * y) + x, 1)[0]

    # ---------------------------------------------------------------- playing

    def animations_off(self) -> None:
        self.write(symbol("gPlaySt") + 0x42, b"\x22")

    def is_our_turn(self) -> bool:
        """The cursor is ours to move."""
        return self.turn > 0 and self.side == 0 and self.find_proc("gProcScr_PlayerPhase") != 0 and self._cursor_moves()

    def _cursor_moves(self) -> bool:
        before = self.cursor()
        for there, back in ("DU", "UD"):
            self.press(there, 8)
            moved = self.cursor() != before
            self.press(back, 8)
            if moved:
                return self.cursor() == before
        return False

    def wait_for_turn(self, tries: int = 400) -> None:
        """Press on through scenes and the rivals' turn, until we can move the cursor."""
        for i in range(tries):
            if self.is_our_turn():
                return
            step = STEPS[self.read(self.place("gRun") + 4, 1)[0] % len(STEPS)]
            beginning = step in ("NOBLE", "WEAPON", "PAST", "FIGHTERS", "CHANT", "QUARTERS")  # where B goes back
            beginning |= self.is_opening()
            self.press("B" if i % 6 == 5 and not beginning else "A", 20)
            if not beginning and not self.is_opening():
                self.press("B", 5)
        self.screenshot("stuck")
        raise AssertionError("the game never gave us a turn")

    def point(self, x: int, y: int) -> None:
        for _ in range(60):
            cx, cy = self.cursor()
            if (cx, cy) == (x, y):
                return
            self.press("R" if cx < x else "L" if cx > x else "D" if cy < y else "U", 5)
        raise AssertionError(f"the cursor never reached {x}, {y}")

    def menu(self) -> list[str]:
        """The commands of the menu that is open, top to bottom."""
        proc = self.find_proc("sProc_Menu")
        assert proc, "no menu is open"
        items = [self.u32(proc + 0x34 + i * 4) for i in range(self.read(proc + 0x60, 1)[0])]
        found = []
        for item in items:
            definition = self.u32(item + 0x30)
            text = self.read(self.u32(definition), 20).split(b"\0")[0]
            message = int.from_bytes(self.read(definition + 4, 2), "little")
            found.append(MENU_WORDS.get(message) or _ours(text, message))
        return found

    def choose(self, command: str) -> None:
        """Pick a command from the menu that is open."""
        shown = self.menu()
        assert command in shown, f"{command} is not in {shown}"
        proc = self.find_proc("sProc_Menu")
        for _ in range(20):
            if self.read(proc + 0x61, 1)[0] == shown.index(command):
                break
            self.press("D", 8)
        self.press("A", 30)

    def walk(self, who: str, x: int, y: int) -> None:
        """Move someone, and stop where their menu opens."""
        self.point(*self.unit(who).at)
        self.press("A", 40)
        self.point(x, y)
        self.press("A", 20)
        for _ in range(30):
            if self.find_proc("sProc_Menu"):
                return
            self.wait(10)
        raise AssertionError(f"{who} can't go to {x}, {y}")

    def act(self, who: str, to: tuple[int, int], command: str = "Wait") -> None:
        self.walk(who, *to)
        self.choose(command)
        self.wait(30)

    def end_turn(self) -> None:
        """Let the rivals play, and come back on our next turn."""
        before = self.turn
        self.point(*self._empty_spot())
        self.press("A", 40)
        self.choose("End")
        for _ in range(40):
            if self.side != 0 or self.turn != before:
                break
            self.press("A", 10)  # some may still have moves left, and the game asks
        self.wait_for_turn()

    def _empty_spot(self) -> tuple[int, int]:
        taken = {u.at for u in self.units() if u.alive}
        x, y = self.cursor()
        spots = [(x + dx, y + dy) for d in range(12) for dx in range(-d, d + 1) for dy in {d - abs(dx), abs(dx) - d}]
        wide, high = struct.unpack("<hh", self.read(symbol("gBmMapSize"), 4))
        return next(s for s in spots if 0 <= s[0] < wide and 0 <= s[1] < high and s not in taken)


# The game's own commands, by message number
MENU_WORDS = {
    0x67A: "Seize",
    0x67B: "Attack",
    0x67C: "Staff",
    0x691: "Ride (Ballista)",
    0x692: "Exit (Ballista)",
    0x67D: "Play",
    0x67E: "Dance",
    0x67F: "Steal",
    0x693: "Summon (Deamon King)",
    0x694: "Pick",
    0x680: "Talk",
    0x681: "Support",
    0x682: "Visit",
    0x683: "Chest",
    0x684: "Door",
    0x685: "Armory",
    0x686: "Vendor",
    0x687: "SecretShop",
    0x688: "Arena",
    0x689: "Rescue",
    0x68A: "Drop",
    0x68B: "Take",
    0x68C: "Give",
    0x68D: "Item",
    0x68E: "Trade",
    0x68F: "Supply",
    0x695: "Wait",
    0x69A: "Unit",
    0x690: "Status",
    0x69C: "Guide",
    0x69E: "Records",
    0x69B: "Options",
    0x69D: "Retreat",
    0x69F: "Suspend",
    0x6A0: "End",
}


def _ours(text: bytes, message: int) -> str:
    return text.decode("ascii", "replace").strip() or f"message {message:#x}"


def build_harness() -> Path:
    source, program = Path(__file__).parent / "harness.c", BUILD / "harness"
    if not program.exists() or program.stat().st_mtime < source.stat().st_mtime:
        with tempfile.TemporaryDirectory(dir=BUILD) as folder:  # tests start side by side
            made = Path(folder) / "harness"
            subprocess.run(["gcc", "-O2", "-DM_CORE_GBA", "-DENABLE_VFS", "-o", made, source, "-lmgba"], check=True)
            made.replace(program)
    return program
