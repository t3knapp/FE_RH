"""Beasts for the tests: what they are, what they have eaten and what they became. See docs/arena/HOUSES.md.

class SomeTest(BeastFight):
    game = self.begin(wick=(3, 4), rival=(4, 4))
    self.beast("wick", "Hound", tier=3, forms=("BRUTE",))       Wick is a Hound now, with rare claws
"""

from typing import Any

import test_classes

from game import HOUSES, Game, constant, symbol

FORMS = ("", "BRUTE", "SHELLCRACKER", "PINNER", "FRENZIED", "SPITTER", "TURNCOAT", "NASTY", "RUNED", "LEECH")
KINDS = ("Hound", "Spider", "Dead one", "Bones", "Eye", "Winged", "Horned")
BIG = {
    "Hound": "Great Hound",
    "Spider": "Great Spider",
    "Dead one": "Great Dead",
    "Bones": "Great Bones",
    "Eye": "Great Eye",
    "Winged": "Great Winged",
    "Horned": "Great Horned",
}
CLAWS = {
    "Hound": "FANGS",
    "Spider": "STINGER",
    "Dead one": "ROTTEN_CLAWS",
    "Bones": "BONE_BLADE",
    "Eye": "EVIL_GLARE",
    "Winged": "TALONS",
    "Horned": "HORNS",
}
MIGHT = {1: 7, 2: 10, 3: 13, 4: 14, 5: 16}  # by the tier of the best thing they ate
COMMON, UNCOMMON, RARE, LEGENDARY, RELIC = range(1, 6)
HOUSE = 7  # in struct Run
MATES, MATE, BELLY, START, SPARE = 24, 12, 4, 8, 11  # in struct Mate
TROUBLES = ("", "held", "burning", "frozen", "shocked", "cracked", "blinded", "lured")


def job(name: str) -> int:
    return constant("JOB_" + name.upper().replace(" ", "_"))


def claws(kind: str) -> int:
    return constant("ITEM_" + CLAWS[kind])


def kind_of(number: int) -> str:
    """By the number of a class. "" for a person's"""
    return next((kind for kind in KINDS if number in (job(kind), job(BIG[kind]))), "")


def mate(game: Game, who: str) -> int:
    return game.place("gRun") + MATES + (game.unit(who).slot - 1) * MATE


def diet(game: Game, who: str) -> dict[str, Any]:
    """What the run remembers of a beast"""
    data = game.read(mate(game, who), MATE)
    first, second, third = data[BELLY : BELLY + 3]
    return {
        "belly": [FORMS[n] for n in (first & 15, first >> 4, second & 15) if n],
        "forms": [FORMS[n] for n in (second >> 4, third & 15) if n],
        "legend": third >> 4 & 3,
        "stone": bool(third >> 6),
        "borrowed": FORMS[data[SPARE] & 15],
        "trouble": TROUBLES[data[SPARE] >> 4],
    }


def feed(
    game: Game,
    who: str,
    belly: tuple[str, ...] = (),
    forms: tuple[str, ...] = (),
    legend: int = 0,
    trouble: str = "",
    borrowed: str = "",
    stone: bool = False,
) -> None:
    """Writes down what they have eaten, the last first, and what became of it. legend: the first or second form"""
    b = [*map(FORMS.index, belly), 0, 0, 0]
    f = [*map(FORMS.index, forms), 0, 0]
    game.write(
        mate(game, who) + BELLY, bytes([b[0] | b[1] << 4, b[2] | f[0] << 4, f[1] | legend << 4 | (64 if stone else 0)])
    )
    game.write(mate(game, who) + SPARE, bytes([FORMS.index(borrowed) | TROUBLES.index(trouble) << 4]))


def tier(game: Game, who: str) -> int:
    """Of their claws"""
    return game.unit(who).items[0][1]


class BeastFight(test_classes.Powers):
    """[fight.tricks], in the house of the Beastmaster"""

    def begin(self, animations: bool = False, **places: test_classes.Spot):
        game = super().begin(animations, **places)
        game.write(game.place("gRun") + HOUSE, bytes([HOUSES.index("BEASTMASTER")]))
        self.make("lord", "Blade")
        return game

    def beast(self, who: str, kind: str, tier: int = COMMON, big: bool = False, **eaten: Any) -> None:
        """Keeps their numbers, which begin() made plain"""
        game = self.game
        table = symbol("gClassData") + (job(BIG[kind] if big else kind) - 1) * 84
        address = game.unit_address(who)
        game.write(address + 4, table.to_bytes(4, "little"))
        game.write(address + 0x28, game.read(table + 0x2C, 8))
        game.write(address + 30, bytes([claws(kind), tier]).ljust(10, b"\0"))
        game.write(mate(game, who), bytes(MATE))
        game.write(mate(game, who) + START, bytes([job(kind)]))
        feed(game, who, **eaten)

    def lay(self, item: str, at: test_classes.Spot, uses: int = 20, kind: int = 0, owner: int = 0) -> None:
        """Something on the sand"""
        self.game.write(self.game.place("gSand") + 13 * 8, bytes([constant(f"ITEM_{item}"), uses, *at, kind, owner]))

    def lies(self) -> list[int]:
        """What is on the sand"""
        return [item for item in self.game.read(self.game.place("gSand"), 14 * 8)[::8] if item]

    def hand(self, slot: int, at: test_classes.Spot, ends: bool = True) -> None:
        """The noble feeds whoever stands there the thing in that slot. Everything before it has to be food as well.
        ends: that was their turn"""
        game = self.game
        game.walk("lord", *game.unit("lord").at)
        game.choose("Feed")
        for _ in range(slot):
            game.press("D", 6)
        game.screenshot("feed_what")
        game.press("A", 30)
        game.screenshot("feed_whom")
        for _ in range(4):
            proc = game.find_proc("gProcScr_TargetSelection")
            self.assertTrue(proc, "nobody is choosing a target")
            if tuple(game.read(game.u32(proc + 0x30), 2)) == at:
                game.press("A", 60)
                if ends:
                    game.settle()
                return
            game.press("R", 12)
        self.fail(f"nobody to feed on {at}")
