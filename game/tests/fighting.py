"""Attacking by script, with dice that are set beforehand. For any test that needs a blow struck.

with Fight.start("first") as fight:
    fight.stand("orsa", (5, 4)); fight.stand("rival", (6, 4))
    seen = fight.aim("orsa", (5, 4), "rival")      # the forecast
    fight.strike("hit", "miss")                    # hers lands, theirs doesn't
"""

import random
import struct
from dataclasses import dataclass

from game import CHARACTER, Game, constant, names, symbol

ACTOR, TARGET = "gBattleActor", "gBattleTarget"
FIGHTER = 16  # bytes in struct Fighter
MOST = 10  # MOST_FIGHTERS
STATES = ("offBalance", "braced", "hasHitBack", "disarmed", "held", "wounded", "owes", "snares")
STATE = {name: i for i, name in enumerate(STATES)}
# As in trouble.h: number, then where in struct Fighter how many turns are left stands, first bit and how many bits
TROUBLES = {
    "held": (0, 4, 0, 8),
    "burning": (1, 10, 0, 2),
    "frozen": (2, 10, 2, 2),
    "shocked": (3, 10, 4, 2),
    "cracked": (4, 10, 6, 2),
    "blinded": (5, 11, 0, 2),
    "lured": (6, 11, 2, 2),
}
STATS = {"max_health": 0x12, "health": 0x13, "power": 20, "skill": 21, "speed": 22, "defense": 23, "resistance": 24}


@dataclass
class Side:
    """One side of the forecast."""

    damage: int
    hit: int
    crit: int
    strikes: bool


class Fight(Game):
    def stand(self, who: str, at: tuple[int, int]) -> None:
        """Put someone on a tile. The picture follows once anything moves."""
        rows = self.u32(symbol("gBmMapUnit"))
        unit = self.unit(who)
        x, y = unit.at
        if self.read(self.u32(rows + 4 * y) + x, 1)[0] == unit.slot:  # someone else may have been put there since
            self.write(self.u32(rows + 4 * y) + x, b"\0")
        self.write(self.u32(rows + 4 * at[1]) + at[0], bytes([unit.slot]))
        self.write(self.unit_address(who) + 0x10, bytes(at))

    def set(self, who: str, **stats: int) -> None:
        for name, value in stats.items():
            self.write(self.unit_address(who) + STATS[name], bytes([value]))

    def carry(self, who: str, item: int, uses: int = 30) -> None:
        self.write(self.unit_address(who) + 30, bytes([item, uses]))

    def remove(self, *who: str) -> None:
        """Take someone out of the fight before it starts."""
        rows = self.u32(symbol("gBmMapUnit"))
        for name in who:
            x, y = self.unit(name).at
            self.write(self.u32(rows + 4 * y) + x, b"\0")
            self.write(self.unit_address(name), bytes(4) if self.unit(name).slot > 0x80 else self._down(name))

    def is_captain(self, who: str, yes: bool) -> None:
        """Captains kneel when they fall, and a menu waits for the player. Tests that only need someone to bring down
        make the captain an ordinary rival first."""
        traits = symbol("gCharacterData") + (constant(f"PID_{who.upper()}") - 1) * CHARACTER + 0x28
        self.send(f"o {traits:x} {(0x8000 if yes else 0).to_bytes(4, 'little').hex()}")

    def _down(self, who: str) -> bytes:
        address = self.unit_address(who)
        self.write(address + 0x0C, b"\x05\0\0\0")
        return self.read(address, 4)

    def _fighter(self, who: str) -> int:
        slot = self.unit(who).slot
        return self.place("gFighters") + ((slot & 0x3F) - 1 + (MOST if slot > 0x80 else 0)) * FIGHTER

    def state(self, who: str, what: str) -> int:
        return self.read(self._fighter(who) + STATE[what], 1)[0]

    def set_state(self, who: str, what: str, value: int = 1) -> None:
        self.write(self._fighter(who) + STATE[what], bytes([value]))

    # ---------------------------------------------------------------- troubles

    def troubles(self, who: str) -> frozenset[str]:
        """What is wrong with someone."""
        fighter = self.read(self._fighter(who), FIGHTER)
        return frozenset(name for name, (_, at, bit, size) in TROUBLES.items() if fighter[at] >> bit & (1 << size) - 1)

    def call(self, function: str, *numbers: int) -> int:
        """Call a function of ours or of the game, for what a script can't bring about. The game's routine for one frame is
        swapped for a few steps that do it. Says what the function answered."""
        code, data, main = 0x0203FF00, 0x0203FF40, symbol("gMainCallback")
        assert not any(self.read(code, 0x80)), "this memory should be free"
        old = self.u32(main)
        # push {r4, lr}; r4 = data; r0 to r3 and r4 from it; bl to the last bx r4; the answer goes behind them;
        # the old routine goes back; return
        steps = [0xB510, 0x4C09, 0x6820, 0x6861, 0x68A2, 0x68E3, 0x6924, 0xF000, 0xF808, 0x4C05, 0x6160, 0x69A0]
        steps += [0x69E1, 0x6001, 0xBC10, 0xBC02, 0x4708, 0x4720, 0, 0]
        four = (*numbers, 0, 0, 0, 0)[:4]
        self.write(data, struct.pack("<8I", *four, self._routine(function) | 1, 0, main, old))
        self.write(code, struct.pack("<20HI", *steps, data))
        self.write(main, struct.pack("<I", code | 1))
        for _ in range(60):  # some take more than one frame
            self.wait(2)
            if self.u32(main) == old:
                break
        assert self.u32(main) == old, "our steps never ran"
        answer = self.u32(data + 20)
        self.write(code, b"\0" * 0x80)
        return answer

    @staticmethod
    def _routine(name: str) -> int:
        """One of ours, or else the game's."""
        return names()["places"].get(name) or symbol(name)

    def trouble(self, who: str, *which: str, by: str = "lord") -> None:
        """Give someone troubles as a trap, a trick, a weapon or an item does. What follows is shown once someone has
        acted."""
        for name in which:
            self.call("Trouble_Give", self.unit_address(who), TROUBLES[name][0], self.unit_address(by))

    def dice(self, *strikes: str) -> None:
        self.write(symbol("gRNSeeds"), struct.pack("<3H", *seeds(strikes)))

    def forecast(self) -> tuple[Side, Side]:
        """What the box on the screen reads from: ours, theirs."""
        a, b = (self.read(symbol(name), 0x80) for name in (ACTOR, TARGET))
        sides = []
        for mine, other in ((a, b), (b, a)):
            attack, _, _, _, _, hit, _, _, crit = struct.unpack_from("<9h", mine, 0x5A)
            defense = struct.unpack_from("<h", other, 0x5C)[0]
            sides.append(Side(attack - defense, hit, crit, mine[0x48:0x4A] != b"\0\0"))
        return sides[0], sides[1]

    def aim(self, who: str, to: tuple[int, int], at: str) -> tuple[Side, Side]:
        """Walk, choose Attack and the first weapon, and point at someone."""
        self.walk(who, *to)
        self.choose("Attack")
        self.press("A", 30)
        slot = self.unit(at).slot
        for _ in range(8):
            if self.read(symbol(TARGET) + 0x0B, 1)[0] == slot:
                return self.forecast()
            self.press("R", 20)
        raise AssertionError(f"{who} can't reach {at} from {to}")

    def strike(self, *dice: str) -> None:
        """Say yes to the forecast, with the dice as told, and wait until the map is ours again."""
        self.dice(*dice)
        self.press("A", 30)
        self.settle()

    def attack(self, who: str, to: tuple[int, int], at: str, *dice: str) -> None:
        self.aim(who, to, at)
        self.strike(*dice)

    def settle(self) -> None:
        for _ in range(150):
            if self.message in ("BOUT_WON", "BOUT_LOST") or self.is_our_turn():
                return
            self.wait(10)
        self.screenshot("stuck")
        raise AssertionError("the exchange never ended")

    def pass_turn(self, *dice: str) -> None:
        """End the turn. The dice are for the rivals, in the order they strike."""
        self.point(*self._empty_spot())
        self.press("A", 40)
        self.choose("End")
        for _ in range(60):
            if self.side == 0x80:
                break
            self.press("A", 4)
        self.dice(*dice)
        self.wait_for_turn()


def seeds(strikes: tuple[str, ...]) -> tuple[int, int, int]:
    """Where the game's dice have to stand for these to come up next.

    hit, miss, crit: one strike that has to roll to hit. sure, sure crit: one that can't miss, so only its
    critical is rolled.
    """
    rnd = random.Random(1)
    while True:
        start = (rnd.getrandbits(16), rnd.getrandbits(16), rnd.getrandbits(16))
        rolls = _rolls(start)
        if all(_comes_up(kind, rolls) for kind in strikes):
            return start


def _rolls(state: tuple[int, int, int]):
    a, b, c = state
    while True:
        roll = ((b << 11) + (a >> 5) ^ (c * 2 & 0xFFFF | b >> 15)) & 0xFFFF
        a, b, c = roll, a, b
        yield roll * 100 >> 16


def _comes_up(kind: str, rolls) -> bool:
    if not kind.startswith("sure"):
        aim = (next(rolls) + next(rolls)) // 2
        if kind == "miss":
            return aim >= 93
        if aim >= 25:
            return False
    critical = next(rolls)
    return critical < 3 if kind.endswith("crit") else critical >= 76
