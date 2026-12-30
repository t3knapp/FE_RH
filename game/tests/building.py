"""Fights where someone has a past, an epithet, some practice, or the team has Chants. For the tests of all four.

fight = self.duel(ours=AXE_STEEL)     Kesh stands two steps from one rival with the same numbers, everyone else is away
fight.past("SAILOR", big=True)        three on the team were sailors
fight.epithet("kesh", "OX")
"""

import struct
import unittest

from fighting import Fight

from game import DEAD, TITLE, UNIT, constant, symbol

SWORD_STEEL, LANCE_STEEL, AXE_STEEL, BOW_STEEL = 0x03, 0x16, 0x20, 0x2E
FIRE, HEAL = 0x38, 0x4B
KINDS = ("SWORD", "LANCE", "AXE", "BOW", "MAGIC")
RANKS = 0x28
PASTS = ("NONE", "SOLDIER", "SAILOR", "DUELIST", "THIEF", "BRAWLER", "PRIEST", "PERFORMER", "SCHOLAR")
EPITHETS = (
    *("NONE", "UNDYING", "OX", "GIANTSLAYER", "PEERLESS", "GHOST", "WALL", "REAPER"),
    *("EXECUTIONER", "SCAVENGER", "KIND", "CLOSER", "BELOVED"),
)
CHANTS = (
    *("NONE", "SHIELDS_UP", "BOO", "SWITCH", "ARM_ME", "STAGEHANDS", "SHOWSTOPPER", "LOYAL_CROWD", "HEADLINER"),
    *("TRAP_GALLERY", "UNDERDOGS", "SCARS", "SEASON_TICKETS"),
)
MATES, MATE = 24, 12  # in struct Run, and the size of one
OTHERS = ("captain", "rival_brute", "rival_archer", "rival_blade")
PLAIN = {"power": 5, "skill": 5, "speed": 5, "defense": 2, "resistance": 0, "health": 40, "max_health": 40}
CORNERS = {"lord": (12, 2), "orsa": (12, 1), "wick": (13, 2), "kesh": (13, 1)}


class BuildFight(Fight):
    def past(self, name: str, big: bool = False) -> None:
        """So many share it, as if it had been counted when the bout began."""
        bit = 1 << (PASTS.index(name) - 1)
        for at in (1, 2) if big else (1,):  # shared, big
            place = self.place("gPasts") + at
            self.write(place, bytes([self.read(place, 1)[0] | bit]))

    def noble_was(self, name: str) -> None:
        self.write(self.place("gPasts"), bytes([PASTS.index(name)]))

    def mate(self, who: str) -> int:
        return self.place("gRun") + MATES + (self.unit(who).slot - 1) * MATE

    def epithet(self, who: str, name: str) -> None:
        self.write(self.mate(who) + 2, bytes([EPITHETS.index(name)]))

    def epithets(self, who: str) -> list[str]:
        """Those they have for good"""
        return [EPITHETS[n] for n in self.read(self.mate(who) + 2, 2) if n and n < 0x80]

    def earned(self, who: str) -> list[str]:
        """Those that they get once this bout is won"""
        return [EPITHETS[n & 0x7F] for n in self.read(self.mate(who) + 2, 2) if n >= 0x80]

    def practice(self, who: str, kind: str, fights: int) -> None:
        n = KINDS.index(kind)
        self.write(self.mate(who) + 4 + n // 2, bytes([fights << (n % 2 * 4)]))

    def practiced(self, who: str) -> dict[str, int]:
        data = self.read(self.mate(who) + 4, 3)
        fights = {kind: data[i // 2] >> (i % 2 * 4) & 15 for i, kind in enumerate(KINDS)}
        return {kind: n for kind, n in fights.items() if n}

    def chants(self, *names: str) -> None:
        self.write(self.place("gChants"), bytes(CHANTS.index(name) for name in names).ljust(3, b"\0"))

    def owned(self) -> list[str]:
        return [CHANTS[n] for n in self.read(self.place("gChants"), 3) if n]

    @property
    def roar(self) -> int:
        return self.read(self.place("gCrowd"), 1)[0]

    @roar.setter
    def roar(self, number: int) -> None:
        self.write(self.place("gCrowd"), bytes([number]))

    def health(self, who: str) -> int:
        return self.unit(who).health

    def plain(self, who: str, weapon: int, **changes: int) -> None:
        """The same middling numbers for everyone, and one weapon."""
        self.write(self.unit_address(who) + RANKS, bytes([181] * 8))
        self.write(self.unit_address(who) + 30, bytes(10))
        self.carry(who, weapon)
        self.set(who, **{**PLAIN, **changes})
        if self.unit(who).slot > 0x80:
            self.is_captain(who, False)

    def map_menu(self) -> list[str]:
        self.point(*self._empty_spot())
        self.press("A", 40)
        return self.menu()

    def order(self, *commands: str) -> None:
        """From the map's menu, and on through what each opens"""
        self.map_menu()
        for command in commands:
            self.choose(command)

    def aim_at(self, who: str) -> None:
        """Move from one possible target to the next until the cursor is on this one, and take them."""
        for _ in range(10):
            if self.cursor() == self.unit(who).at:
                self.press("A", 40)
                return
            self.press("R", 12)
        raise AssertionError(f"{who} can't be picked")

    def call(self, function: str, *numbers: int) -> int:
        """Call one of our own functions between two frames, and say what it answered. For what no button does yet."""
        code, main = 0x0203FF00, symbol("gMainCallback")
        old = self.u32(main)
        # push {r4, lr}; r4 = where the numbers are; r0, r1, r2 from there; r3 = ours; call it; keep the answer there;
        # the old routine back in its place; return
        steps = (0xB510, 0x4C07, 0x6820, 0x6861, 0x68A2, 0x68E3, 0xF000, 0xF807, 0x6020, 0x6921, 0x6962, 0x6011)
        back = (0xBC10, 0xBC02, 0x4708, 0x4718)
        data = code + 0x40
        words = [*numbers, *(0,) * (3 - len(numbers)), self.place(function) | 1, old, main]
        self.write(code, struct.pack("<16H", *steps, *back) + struct.pack("<I", data))
        self.write(data, struct.pack("<6I", *words))
        self.write(main, struct.pack("<I", code | 1))
        self.wait(2)
        assert self.u32(main) == old, "our steps never ran"
        answer = self.u32(data)
        self.write(code, bytes(0x80))
        return answer


class BuildTest(unittest.TestCase):
    def begin(self, *rivals: str, animations: bool = False) -> BuildFight:
        """The first fight with nobody near anyone, and only these rivals"""
        fight = BuildFight.start("first", animations)
        self.addCleanup(fight.close)
        fight.remove(*(who for who in (*OTHERS, "rival") if who not in rivals))
        for who, corner in CORNERS.items():
            fight.stand(who, corner)
        return fight

    def duel(
        self,
        ours: int = SWORD_STEEL,
        theirs: int = SWORD_STEEL,
        more: tuple[str, ...] = (),
        animations: bool = False,
        **changes: dict[str, int],
    ) -> BuildFight:
        fight = self.begin("rival", *more, animations=animations)
        fight.stand("rival", (4, 7))
        fight.stand("kesh", (2, 7))
        fight.plain("kesh", ours, **changes.get("kesh", {}))
        fight.plain("rival", theirs, **changes.get("rival", {}))
        return fight

    def attack(self, fight: BuildFight, *dice: str) -> None:
        fight.attack("kesh", (3, 7), "rival", *dice)

    def aim(self, fight: BuildFight):
        """Our side of the forecast, and the hand is off again"""
        seen = fight.aim("kesh", (3, 7), "rival")
        for _ in range(4):
            fight.press("B", 30)
        return seen

    def difference(self, fight: BuildFight, change, side: int = 0) -> tuple[int, int, int]:
        """What change does to damage, hit and critical, in the forecast of the same attack"""
        before = self.aim(fight)[side]
        change()
        after = self.aim(fight)[side]
        return after.damage - before.damage, after.hit - before.hit, after.crit - before.crit

    def run_bout(self, won: int = 0, past: int = 0) -> BuildFight:
        """The noble, Orsa and Kesh in a bout of a run, against one captain who can hardly stand. Kesh is by them."""
        fight = BuildFight()
        self.addCleanup(fight.close)
        fight.wait(TITLE)
        fight.start_run(1, "READY", won, past=past)
        fight.wait_for_turn()
        fight.animations_off()
        captain, *others = fight.units("red")
        for unit in others:
            fight.write(symbol("gUnitArrayRed") + (unit.slot - 0x81) * UNIT + 12, b"\5\0\0\0")
        assert captain.person == person_of("captain")
        for who in ("lord", "orsa", "kesh"):
            fight.plain(who, SWORD_STEEL)
        fight.plain("captain", 0, health=1)
        x, y = fight.unit("kesh").at
        taken = {u.at for u in fight.units()}
        spots = ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))
        fight.stand("captain", next(s for s in spots if fight.terrain(*s) == fight.terrain(x, y) and s not in taken))
        return fight

    def win(self, fight: BuildFight, *dice: str) -> None:
        """Kesh brings the captain down, and the day begins."""
        fight.aim("kesh", fight.unit("kesh").at, "captain")
        fight.dice(*(dice or ("hit",)))
        fight.press("A", 30)
        for _ in range(100):
            if fight.day_is_on():
                return
            fight.press("A", 10)
        raise AssertionError("the bout never ended")

    def is_down(self, fight: BuildFight, who: str) -> bool:
        return not any(u.person == person_of(who) and not u.state & DEAD and u.health for u in fight.units())


def person_of(who: str) -> int:
    return constant(f"PID_{who.upper()}")
