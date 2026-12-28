#!/usr/bin/env python3
"""Play the chapter by script and check what happens. Takes under a minute.

    python3 testing/test_chapter.py build/the-long-siege.gba [test names]

Battle animations are switched off. Moves are written for the positions in tuning.toml
version 7; after moving units, expect to update them.
"""

import struct
import subprocess
import sys
import tomllib
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
TUNING = tomllib.loads((HERE / "tuning.toml").read_text())
TAMSIN, HARROD, ODO, JOSS, RAIDER, CAPTAIN = 0x01, 0x03, 0x0A, 0x11, 0x85, 0x87
WORKERS = {
    "mirel": ["wren", "pell", "bram", "kesh", "heal", "strengthen"],
    "gunda": ["gate", "wall", "barricade west", "barricade stairs", "mend", "fit", "forge"],
    "fenn": ["rubble", "battlefield", "medicine", "village", "camp"],
}
HOME = [*WORKERS, "tutor", "train"]
KINDS = {"forge": ["sword", "lance", "axe", "bow"], "battlefield": ["lance", "axe"]}
SUBJECTS = ["sword", "lance", "axe", "armor", "siege"]
BELOW_EAST_LADDER = (26, 16)
EAST_LADDER, WEST_GAP, STAIRS, RUBBLE = (25, 16), (6, 12), 0x2D, 0x1C
FIT = TUNING["evening"]["fit_damage"]
IRON_LANCE, CANNOT_REACH = 7, 0xFF  # its might; an attack from out of reach
BARRICADES, BLOCKED = {"west": [(6, 11), (6, 13)], "stairs": [(15, 8), (17, 8)]}, 0x1B
IRON_SWORD, IRON_LANCE_ID, STEEL_LANCE, STEEL_AXE = 0x01, 0x14, 0x16, 0x20
HAND_AXE, JAVELIN, VULNERARY = 0x28, 0x1C, 0x6C

PLAY_STATE, BATTLE_STATE, TRAPS, ACTIVE_MESSAGE = 0x0202BCF0, 0x0202BCB0, 0x0203A614, 0x0202B6AC
CHARACTERS, TERRAIN_MAP = 0x08803D64, 0x0202E4DC
BATTLE_ACTOR, BATTLE_TARGET = 0x0203A4EC, 0x0203A56C
ARMIES = {"blue": (0x0202BE4C, 8), "red": (0x0202CFBC, 40), "green": (0x0202DDCC, 4)}
EVENING_TEXTS = ("JOB_", "COST_", "NAME_JOB_", "EVENING_", "MENU_", "NAME_MENU_")
ACTED, DEAD, DROPS = 0x2, 0x4, 0x1000


def message_names():
    lines = (HERE / "build/generated.h").read_text().splitlines()
    pairs = [line.split()[1:] for line in lines if line.startswith("#define MSG_") and "MSG_FIRST" not in line]
    return {int(value): name[4:] for name, value in pairs}


class Game:
    def __init__(self, rom, evening=None):
        """Start chapter 1, or with a plan for the evening, hold L at the title to skip to that."""
        self.names, self.seen, self.log = message_names(), [], []
        self.plan = evening or {}
        self.at_ending = None
        self.process = subprocess.Popen([HERE / "build/harness", rom], stdin=-1, stdout=-1, text=True)
        self.wait(400)
        for _ in range(11):
            self.press("S", 9)
        if evening is not None:
            for _ in range(5):
                self.send("k l 150")
                self.send("k lS 3")
            self.send("k l 150")
        self.wait(700)
        self.take_control()
        for _ in range(20):
            if self.turn == 0:
                self.wait(30)
        self.send(f"p {PLAY_STATE + 0x42:x} 22")  # battle animations off

    def send(self, order):
        self.process.stdin.write(order + "\n")
        self.process.stdin.flush()

    def read(self, address, size):
        self.send(f"r {address:x} {size}")
        return bytes.fromhex(self.process.stdout.readline())

    def wait(self, frames):
        self.send(f"w {frames}")

    def press(self, key, then=10):
        self.send(f"k {key} 3")
        self.wait(then)

    @property
    def turn(self):
        return struct.unpack("<H", self.read(PLAY_STATE + 0x10, 2))[0]

    @property
    def chapter(self):
        return self.read(PLAY_STATE + 0xE, 1)[0] + 1

    def cursor(self):
        return struct.unpack("<hh", self.read(BATTLE_STATE + 0x14, 4))

    def units(self, army):
        start, count = ARMIES[army]
        data = self.read(start, count * 0x48)
        for at in range(0, len(data), 0x48):
            u = data[at : at + 0x48]
            character, state = struct.unpack_from("<I", u)[0], struct.unpack_from("<I", u, 12)[0]
            if character:
                yield dict(
                    id=(character - CHARACTERS) // 52 + 1,
                    state=state,
                    at=(u[16], u[17]),
                    health=u[19],
                    items=u[30:40:2],
                    uses=u[31:41:2],
                )

    def unit(self, number):
        return next(u for army in ARMIES for u in self.units(army) if u["id"] == number)

    def gate(self):
        data = self.read(TRAPS, 64)
        return [data[i + 3] for i in range(0, 64, 8) if data[i + 2] == 2]

    def terrain(self, x, y):
        rows = struct.unpack("<I", self.read(TERRAIN_MAP, 4))[0]
        return self.read(struct.unpack("<I", self.read(rows + 4 * y, 4))[0] + x, 1)[0]

    def chests(self):
        return [self.terrain(*spot) for spot in ((9, 12), (22, 5))]

    def restarted(self):
        return self.turn == 0 and any(self.units("blue"))

    def note_message(self):
        """What the game is saying now. Remembers everything said outside the evening's menus."""
        message = self.names.get(struct.unpack("<I", self.read(ACTIVE_MESSAGE, 4))[0])
        if message and not message.startswith(("NAME_", *EVENING_TEXTS)) and message not in self.seen:
            self.seen.append(message)
            if message == "ENDING":
                self.at_ending = {u["id"]: u for u in self.units("blue")}, self.gate(), self.chests()
        return message

    def take_control(self, tries=250):
        """Press A through scenes and enemy turns until the cursor answers.

        False if a chapter began instead: the next one, or this one again after losing.
        """
        for i in range(tries):
            message = self.note_message()
            if message and message.startswith(EVENING_TEXTS):
                self.spend_evening(**self.plan)
                continue
            first = {"TIP_ROOMS", "LADDERS_GOAL", "TIP_TOPPLE"} & set(self.seen)
            if first and self.seen[-1] not in first and self.restarted():
                return False
            opening = self.turn == 0 and self.seen and self.seen[-1] == "TIP_ROOMS"
            if opening or self.turn > 0 and self.read(PLAY_STATE + 0xF, 1)[0] == 0:
                before = self.cursor()
                self.press("D", 8)
                after = self.cursor()
                self.press("U", 8)
                if after != before:
                    return True
                if self.cursor() != before:
                    self.press("D", 8)
                    return True
            # B closes a menu that a stray A opened. After losing, the save menu needs several A in a row.
            self.press("B" if i % 6 == 5 and i < 100 else "A", 9)
            self.note_message()
            self.wait(12)
        raise AssertionError("the game stopped answering")

    def choose(self, start, entry):
        for _ in range(abs(entry - start)):
            self.press("D" if entry > start else "U", 8)
        self.press("A", 20)

    def spend_evening(self, tutor=None, train=None, **jobs):
        """Start on the evening's first page and leave when the last unit has trained.

        mirel, gunda, fenn: lists of jobs from WORKERS. A job for somebody is a tuple: the job, the kind
        of weapon if it has kinds, and the name. tutor: a name. train: a subject by name; others learn swords.
        """
        here = 0
        awake = [n for n, u in TUNING["player"].items() if not self.unit(u["id"])["state"] & DEAD]
        woken = jobs.get("mirel", [])
        awake += [n for n in TUNING["asleep"] if n in woken]
        for worker, orders in jobs.items():
            names = WORKERS[worker]
            self.choose(here, HOME.index(worker))
            here = HOME.index(worker)
            line = 0
            for order in orders:
                job, *details = (order,) if isinstance(order, str) else order
                self.choose(line, names.index(job))
                line = names.index(job)
                if job in KINDS:
                    self.choose(0, KINDS[job].index(details.pop(0)))
                if details:
                    self.choose(0, awake.index(details[0]))
            self.press("B", 20)
        if tutor:
            self.choose(here, HOME.index("tutor"))
            self.choose(0, awake.index(tutor))
            here = HOME.index("tutor")
        self.choose(here, HOME.index("train"))
        for name in awake:
            self.choose(0, SUBJECTS.index((train or {}).get(name, "sword")))
        self.wait(60)

    def back_out(self):
        """The last A press that closed a message may also have picked a unit up."""
        for _ in range(3):
            self.press("B")
        self.wait(30)

    def point(self, x, y):
        for _ in range(60):
            cx, cy = self.cursor()
            if (cx, cy) == (x, y):
                return
            self.press("R" if cx < x else "L" if cx > x else "D" if cy < y else "U", 5)
        raise AssertionError(f"the cursor never reached {x}, {y}")

    def command(self, number, x, y, choice):
        """Move a unit, then pick a command: 0 is the first, -1 the last (always Wait)."""
        self.back_out()
        self.point(*self.unit(number)["at"])
        self.press("A", 40)
        self.point(x, y)
        self.press("A", 110)
        for _ in range(abs(choice)):
            self.press("U" if choice < 0 else "D", 8)
        self.press("A", 60)

    def end_turn(self):
        self.log.append((self.turn, self.gate(), [(hex(u["id"]), u["at"], u["health"]) for u in self.units("blue")]))
        self.back_out()
        before = self.turn
        taken = {u["at"] for army in ARMIES for u in self.units(army) if not u["state"] & DEAD}
        x, y = self.cursor()
        spots = [(x + dx, y + dy) for d in range(1, 8) for dx, dy in ((d, 0), (0, -d), (-d, 0), (0, d))]
        self.point(*next(s for s in spots if s not in taken and 0 < s[0] < 31 and 0 < s[1] < 29))
        self.wait(10)
        self.press("A", 40)
        self.press("U")
        self.press("A", 60)
        going = self.take_control()
        assert not going or self.turn == before + 1, "the turn did not end"
        return going

    def close(self):
        self.process.stdin.close()
        self.process.wait()


def opening_matches_tuning(game):
    for group in ("player", "resident"):
        for unit in TUNING[group].values():
            found = game.unit(unit["id"])
            assert (found["at"], found["health"]) == (tuple(unit["at"]), unit["stats"][0]), unit["name"]
    assert "SCENE_HEAL" in game.seen, "Mirel never spoke"
    assert game.gate() == [TUNING["gate"]["health"]] * 2


def patching_and_loot(game):
    game.command(ODO, 16, 17, -1)
    game.command(TAMSIN, 11, 11, -1)
    game.command(JOSS, 12, 4, -1)
    game.end_turn()
    game.command(TAMSIN, 9, 12, 0)
    game.take_control()
    game.end_turn()
    before = game.gate()
    assert max(before) < TUNING["gate"]["health"], "the brigands should have hit the gate by turn 3"
    game.command(ODO, 16, 17, 0)
    assert game.gate() == [h + TUNING["gate"]["patch"] for h in before], "Patch should repair both halves"
    assert game.unit(ODO)["state"] & ACTED, "Patch should use up Odo's turn"
    while game.turn < 6:
        game.end_turn()
        if len(game.gate()) == 2 and max(game.gate()) < TUNING["gate"]["health"]:
            game.command(ODO, 16, 17, 0)
    assert "SACKED" in game.seen, "nobody stopped the raider, so the infirmary should be sacked"
    assert game.unit(0x0D)["health"] == TUNING["resident"]["mirel"]["stats"][0], "nobody should hurt Mirel"
    assert game.end_turn() is False, "the chapter should end after turn 6"
    # Since version 4, Odo patching alone wins the chapter but cannot save the gate.
    assert game.seen[-3:] == ["ENDING", "END_CACHE", "END_SACKED"], game.seen


def into_chapter_two(game):
    """After winning chapter 1: past the save menu, until chapter 2 can be played."""
    game.seen.clear()
    assert game.take_control() and (game.chapter, game.turn) == (2, 1), "chapter 2 should follow"


def chapter_two_remembers(game):
    patching_and_loot(game)
    before, gate, chests = game.at_ending
    into_chapter_two(game)
    full = {u["id"]: u["stats"][0] for u in TUNING["player"].values()}
    assert any(u["health"] < full[number] for number, u in before.items()), "nobody was hurt, so this shows nothing"
    for unit in game.units("blue"):
        old = before[unit["id"]]
        assert unit["state"] & DEAD == old["state"] & DEAD, unit
        assert unit["state"] & DEAD or unit["health"] == old["health"], (unit, old)
        assert unit["items"] == old["items"], (unit, old)
    assert game.gate() == gate, "each half of the gate should be as it was"
    assert len(set(chests)) == 2, "one chest was opened and one was not"
    assert game.chests() == chests, "chests should stay as they were left"

    # Switched off without suspending: Start opens the menu, and the chapter begins again unchanged.
    here = [(u["id"], u["at"], u["health"]) for u in game.units("blue")]
    game.send("x")
    game.wait(400)
    for _ in range(11):
        game.press("S", 9)
    game.wait(500)
    game.press("S", 120)
    into_chapter_two(game)
    assert [(u["id"], u["at"], u["health"]) for u in game.units("blue")] == here
    assert game.gate() == gate


def ladders_go_up(game):
    game.end_turn()
    assert "WARN_LADDER_EAST" in game.seen and game.terrain(*EAST_LADDER) != STAIRS
    game.end_turn()
    assert game.terrain(*EAST_LADDER) == STAIRS, "the ladder should be up on turn 3"
    assert sum(u["at"][0] > 25 for u in game.units("red")) == 1, "one enemy should be below it"
    game.end_turn()
    assert any(20 < u["at"][0] <= 25 and u["at"][1] < 18 for u in game.units("red")), "nobody climbed"


def ladders_idle_loses(game):
    alive = True
    while alive and game.turn < 9:
        alive = game.end_turn()
    assert not alive and "LADDERS_WON" not in game.seen, game.seen


def rooms_hold_something(game):
    game.command(ODO, 21, 14, 0)
    game.take_control()
    assert "SCENE_GUNDA" in game.seen and HAND_AXE in game.unit(ODO)["items"], "Gunda should give a hand axe"
    game.command(TAMSIN, 17, 14, -1)
    game.end_turn()
    game.command(TAMSIN, 22, 14, 0)
    game.take_control()
    assert "SCENE_FENN" in game.seen and VULNERARY in game.unit(TAMSIN)["items"], "Fenn should give a vulnerary"
    game.end_turn()
    game.command(TAMSIN, 20, 11, -1)
    game.end_turn()
    game.command(TAMSIN, 22, 8, -1)
    game.end_turn()
    game.command(TAMSIN, 22, 5, 0)
    game.take_control()
    assert "STORES" in game.seen and JAVELIN in game.unit(TAMSIN)["items"], "the storeroom should hold a javelin"


def suspend_and_switch_off(game):
    """Suspend, switch off and on, and press Start until the menu opens."""
    game.back_out()
    game.point(18, 14)
    game.wait(10)
    game.press("A", 40)
    game.press("U")
    game.press("U")
    game.press("A", 60)
    for _ in range(3):
        game.press("A", 120)
    game.send("x")
    game.wait(400)
    for _ in range(11):
        game.press("S", 9)
    game.wait(500)  # by now the opening pictures are running
    game.press("S", 120)
    game.press("S", 300)


def suspend_comes_back(game):
    game.command(ODO, 16, 17, -1)
    game.end_turn()
    suspend_and_switch_off(game)
    for _ in range(3):
        game.press("A", 200)
    assert game.turn == 2 and game.unit(ODO)["at"] == (16, 17), f"came back on turn {game.turn}"


def suspend_can_restart(game):
    game.end_turn()
    suspend_and_switch_off(game)
    game.seen.clear()
    game.press("D", 20)
    game.press("A", 300)
    game.press("A", 60)
    game.press("L", 20)  # the question starts on Cancel
    game.press("A", 600)
    game.take_control()
    assert game.seen[0] == "SCENE_HEAL", "the chapter should start over without the original story"
    opening_matches_tuning(game)


def doing_nothing_loses(game):
    alive = True
    while alive and game.turn < 7:
        alive = game.end_turn()
    assert not alive and "THRONE_LOST" in game.seen and "ENDING" not in game.seen, game.seen


def place(game, spots):
    """Put the first four units somewhere, without playing the turns to get there."""
    for i, spot in enumerate(spots):
        for offset, value in zip((0x10, 0x11), spot):
            game.send(f"p {ARMIES['blue'][0] + i * 0x48 + offset:x} {value:x}")


def throne_can_fall(game):
    place(game, [(23, 5), (24, 5), (22, 6), (23, 6)])  # out of everyone's way
    alive = True
    while alive and game.turn < 7:
        alive = game.end_turn()
    assert not alive and "THRONE_LOST" in game.seen, game.seen


def make_fragile(game):
    for i, u in enumerate(list(game.units("blue"))):
        if not u["state"] & DEAD:
            game.send(f"p {ARMIES['blue'][0] + i * 0x48 + 0x13:x} 1")


def lord_may_die(game):
    while not game.unit(TAMSIN)["state"] & DEAD:
        assert game.turn < 6, "Tamsin never died, so this run shows nothing"
        make_fragile(game)
        assert game.end_turn(), "the game ended before Tamsin died"


def losing_everyone_ends_it(game):
    joss = ARMIES["blue"][0] + 2 * 0x48  # beside the others, where the enemy will find him
    game.send(f"p {joss + 0x10:x} {12:x}")
    game.send(f"p {joss + 0x11:x} {11:x}")
    alive = True
    while alive and game.turn < 7:
        make_fragile(game)
        alive = game.end_turn()
    assert not alive and "ENDING" not in game.seen, "losing everyone should end the game"


def evening_reaches_the_battle(game):
    """All of Mirel's and Gunda's hours. One job more for each must be refused."""
    people = {u["id"]: u for u in game.units("blue")}
    full = {key: (u["id"], u["stats"][0]) for group in ("player", "asleep") for key, u in TUNING[group].items()}
    left = TUNING["skip_to_evening"]["health"]
    assert set(people) == {full[name][0] for name in [*left, "wren", "kesh"]}, "only Wren and Kesh were woken"
    # Wounds: Joss 13, Harrod 9, Wren 9, Kesh 8, Tamsin 7, Odo 5.
    for name, health in {**left, "wren": 18, "kesh": 9, "joss": 21, "harrod": 22}.items():
        assert people[full[name][0]]["health"] == health, name
    assert people[full["wren"][0]]["at"] == tuple(TUNING["asleep"]["wren"]["at"])
    assert game.gate() == [TUNING["gate"]["health"]] * 2 + [TUNING["barricade"]["health"]] * 2, "gate, then stairs"
    assert game.terrain(*WEST_GAP) == RUBBLE, "Gunda had no hour left for the west wall"
    assert sum(VULNERARY in u["items"] for u in people.values()) == 2


def training_teaches(game):
    """Tamsin is tutored in siegecraft and may patch; Odo learns axes for 5 more health."""
    assert game.unit(ODO)["health"] == TUNING["skip_to_evening"]["health"]["odo"] + 5
    game.command(ODO, 16, 16, -1)
    game.command(HARROD, 15, 16, -1)
    game.command(TAMSIN, 15, 17, 0)
    assert game.gate() == [TUNING["skip_to_evening"]["gate"][0] + TUNING["gate"]["patch"]], "Tamsin should patch"


def suspend_keeps_the_castle(game):
    """Chapter 2 on turn 3, with the wall mended, half the gate broken, and both ladders up."""
    game.end_turn()
    game.end_turn()
    game.wait(200)
    spots = [(15, 18), (16, 18), (6, 11), WEST_GAP, EAST_LADDER, (9, 12), (22, 5), *BARRICADES["stairs"]]
    before = [game.terrain(*spot) for spot in spots], [(u["id"], u["health"]) for u in game.units("blue")]
    suspend_and_switch_off(game)
    for _ in range(3):
        game.press("A", 200)
    assert (game.chapter, game.turn) == (2, 3)
    assert ([game.terrain(*spot) for spot in spots], [(u["id"], u["health"]) for u in game.units("blue")]) == before


def skills_count_when_attacked(game):
    """Harrod, tutored in lances, alone in the breach: 3 more damage and 6 more defense when attacked.
    Gunda fitted his lance to him, for 2 more damage."""
    place(game, [(23, 5), (10, 12), (24, 5), (23, 6)])
    while True:
        assert game.end_turn(), "no turn ended with a fight for Harrod, so this run shows nothing"
        data = game.read(BATTLE_TARGET, 0x64)
        attack, defense = struct.unpack_from("<HH", data, 0x5A)
        if struct.unpack_from("<I", data)[0] == CHARACTERS + (HARROD - 1) * 52 and attack != CANNOT_REACH:
            break
    power, armor = data[0x14], data[0x17]
    triangle = [1, 0, -1][game.read(BATTLE_ACTOR + 0x50, 1)[0]]  # sword, lance, axe
    assert attack == power + IRON_LANCE + triangle + TUNING["training"]["lance_d_attack"] + FIT, (attack, power)
    assert defense == armor + TUNING["training"]["lance_c_defense"], (defense, armor)


def toppling_stops_climbers(game):
    """The ladder goes up on turn 3 and is pushed down at once, so nobody comes until turn 5."""
    place(game, [(24, 16), (15, 7), (23, 5), (24, 5)])
    game.end_turn()
    game.end_turn()
    place(game, [(24, 16)])  # wherever the fighting has left her
    game.command(TAMSIN, 24, 16, 0)
    assert game.terrain(*EAST_LADDER) != STAIRS and game.unit(TAMSIN)["state"] & ACTED, "Topple should use her turn"
    game.end_turn()
    assert game.terrain(*EAST_LADDER) != STAIRS, "the ladder should stay down for two turns"
    assert not any(u["at"] == BELOW_EAST_LADDER for u in game.units("red")), "nobody should wait below it"
    game.end_turn()
    assert game.terrain(*EAST_LADDER) == STAIRS
    waiting = sorted(u["id"] for u in game.units("red") if u["at"][0] == 26)
    late = [TUNING["enemy"][who]["id"] for who in ("east_brigands", "east_mage")]
    assert waiting == late, "whoever could not come on turn 4 should come with the next"


def workers_build_on_each_other(game):
    """Fenn finds a steel axe for Odo, Gunda mends it, and she forges a sword for Joss from the salvage."""
    odo, joss = game.unit(ODO), game.unit(JOSS)
    assert (STEEL_AXE, 30) in zip(odo["items"], odo["uses"]), "the steel axe should be mended"
    assert IRON_SWORD in joss["items"]
    captain = game.unit(CAPTAIN)
    assert (captain["items"][1], captain["uses"][1]) == (STEEL_LANCE, TUNING["evening"]["battered_uses"])
    assert captain["state"] & DROPS, "the captain should drop the steel lance"


def loot_arrives_nearly_broken(game):
    """The captain, one hit from death, attacks and is killed by whoever strikes back."""
    slot = next(i for i, u in enumerate(game.units("red")) if u["id"] == CAPTAIN)
    while not any(STEEL_LANCE in u["items"] for u in game.units("blue")):
        assert game.turn < 6, "nobody killed the captain, so this run shows nothing"
        for offset, value in ((0x10, 14), (0x11, 14), (0x13, 1), (0x1E, IRON_LANCE_ID)):  # up close, no javelin
            game.send(f"p {ARMIES['red'][0] + slot * 0x48 + offset:x} {value:x}")
        assert game.end_turn()
    found = [n for u in game.units("blue") for item, n in zip(u["items"], u["uses"]) if item == STEEL_LANCE]
    assert found == [TUNING["evening"]["battered_uses"]], f"the steel lance came with {found} uses"


def medicine_goes_to_the_hurt(game):
    """Mirel heals Joss and Harrod, so Tamsin and Odo have the worst wounds left."""
    assert {u["id"] for u in game.units("blue") if VULNERARY in u["items"]} == {TAMSIN, ODO}


def barricade_stands_until_broken(game):
    assert [game.terrain(*spot) for spot in BARRICADES["west"]] == [BLOCKED] * 2
    assert game.terrain(*WEST_GAP) == RUBBLE, "it should leave a gap"
    traps = [i for i in range(8) if tuple(game.read(TRAPS + 8 * i, 2)) == BARRICADES["west"][0]]
    traps = [i for i in traps if game.read(TRAPS + 8 * i + 2, 1)[0] == 2]
    game.send(f"p {TRAPS + 8 * traps[0] + 3:x} 1")
    for i, u in enumerate(game.units("red")):
        if u["id"] == TUNING["enemy"]["south_brigands"]["id"]:
            game.send(f"p {ARMIES['red'][0] + i * 0x48 + 0x10:x} 5")
            game.send(f"p {ARMIES['red'][0] + i * 0x48 + 0x11:x} {11 if i % 2 else 10:x}")
    game.end_turn()
    assert [game.terrain(*spot) for spot in BARRICADES["west"]] == [RUBBLE, BLOCKED], "one hit should break one block"


def repaired_wall_holds(game):
    assert all(game.terrain(WEST_GAP[0], y) not in (RUBBLE, STAIRS) for y in (11, 12, 13)), "the breach should be shut"
    game.end_turn()
    assert "WARN_LADDER_WEST" in game.seen
    game.end_turn()
    game.wait(200)  # the west follows the east
    assert game.terrain(*WEST_GAP) == STAIRS, f"the west needs a ladder now, not {game.terrain(*WEST_GAP)}"


FROM_EVENING = {
    ladders_go_up: {},
    ladders_idle_loses: {},
    evening_reaches_the_battle: dict(
        mirel=["wren", "kesh", "heal", "strengthen"], gunda=["gate", "barricade stairs", "wall"], fenn=["medicine"]
    ),
    training_teaches: dict(tutor="tamsin", train={"tamsin": "siege", "odo": "axe"}),
    skills_count_when_attacked: dict(gunda=[("fit", "harrod")], tutor="harrod", train={"harrod": "lance"}),
    repaired_wall_holds: dict(gunda=["wall"]),
    suspend_keeps_the_castle: dict(gunda=["wall", "barricade stairs"]),
    toppling_stops_climbers: {},
    workers_build_on_each_other: dict(
        fenn=["rubble", ("battlefield", "axe", "odo")], gunda=[("mend", "odo"), ("forge", "sword", "joss")]
    ),
    loot_arrives_nearly_broken: dict(mirel=["heal"]),
    medicine_goes_to_the_hurt: dict(mirel=["heal"], fenn=["medicine"]),
    barricade_stands_until_broken: dict(gunda=["barricade west"]),
}


def run(test):
    game = Game(sys.argv[1], evening=FROM_EVENING.get(test))
    try:
        test(game)
        return f"pass {test.__name__}"
    except AssertionError as error:
        game.send(f"s {HERE / 'build' / (test.__name__ + '.ppm')}")
        return f"FAIL {test.__name__} - {error}\n  " + "\n  ".join(map(str, game.log))
    finally:
        game.close()


def main():
    tests = [
        opening_matches_tuning,
        patching_and_loot,
        rooms_hold_something,
        doing_nothing_loses,
        suspend_comes_back,
        suspend_can_restart,
        throne_can_fall,
        lord_may_die,
        losing_everyone_ends_it,
        chapter_two_remembers,
        *FROM_EVENING,
    ]
    if len(sys.argv) > 2:  # only the tests named
        tests = [test for test in tests if test.__name__ in sys.argv[2:]]
    with ThreadPoolExecutor() as pool:
        failed = False
        for done in as_completed(pool.submit(run, test) for test in tests):
            print(done.result(), flush=True)
            failed |= done.result().startswith("FAIL")
    sys.exit(failed)


if __name__ == "__main__":
    main()
