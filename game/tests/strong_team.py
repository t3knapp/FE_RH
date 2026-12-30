#!/usr/bin/env python3
"""How far does a strong team outgrow an ordinary one? The computer player of measure.py leads both in the real game.

FE8_ROM=path/to/game.gba python3 game/tests/strong_team.py [bouts of each, 24] [bout number, 3 5 8]

Both teams have the same four people with the same classes and numbers, meet the same rivals and have the same dice. The
ordinary one has steel swords and four different pasts. The strong one is the critical team of the third playtest: a big
team of Duelists with Slim Swords. Bout 3 is the Collector's, the others are melees. Needs the build that
"measure.py path/to/game.gba runs 1" leaves behind.
"""

import os
import random
import struct
import subprocess
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import measure
from bland_team import Bland
from building import BuildFight
from measure import Pilot, add_up
from random_fights import Oddity
from test_classes import CLASSES, job
from test_teams import BIG

from game import TITLE, constant, symbol

PEOPLE = (  # who, first class, second class, and at level 3: health, power, skill, speed, defense, resistance
    ("lord", "Blade", "Swordmaster", "Hero", (24, 9, 9, 9, 4, 3)),
    ("orsa", "Blade", "Hero", "Swordmaster", (25, 10, 6, 7, 5, 2)),
    ("kesh", "Blade", "Swordmaster", "Assassin", (24, 9, 9, 10, 3, 2)),
    ("tully", "Blade", "Assassin", "Swordmaster", (22, 8, 8, 10, 3, 3)),
)
GROWTH = (2, 1.1, 0.8, 0.9, 0.8, 0.4)  # a level
LEVELS = {3: 3, 5: 5, 8: 8}  # at that bout
SECOND = 6  # the level that brings a second class


class Strong(Pilot, Bland, BuildFight):  # type: ignore[misc, override]  # two players in one. The first one decides
    def dress(self, bout: int, strong: bool = False) -> None:
        Bland.dress(self, 4 if bout <= 3 else bout)  # adds the fourth
        level = LEVELS[bout]
        for who, start, first, second, numbers in PEOPLE:
            assert first in CLASSES[start]["promotes_to"] and second in CLASSES[start]["promotes_to"], who
            table, at = symbol("gClassData") + (job(first) - 1) * 84, self.unit_address(who)
            health, *stats = (round(n + g * (level - 3)) for n, g in zip(numbers, GROWTH, strict=True))
            self.write(at + 4, table.to_bytes(4, "little"))
            self.write(at + 8, bytes([level]))
            self.write(at + 0x12, bytes([health, health, *stats]))
            self.write(at + 0x28, b"\x1f" * 4)
            sword = constant("ITEM_SWORD_SLIM" if strong else "ITEM_SWORD_STEEL")
            self.write(at + 0x1E, struct.pack("<5H", sword | 30 << 8, 0, 0, 0, 0))
            self.write(self.mate(who) + 2, bytes(5))
            self.write(self.mate(who) + 8, bytes([job(start), job(second) if level >= SECOND else 0, 0]))
        self.write(self.place("gPasts") + 1, b"\0\0")
        if strong:
            self.past("DUELIST", big=True)


def fight(work: tuple[int, int, bool]) -> tuple[int, bool, dict[str, object]]:
    bout, seed, strong = work
    game = Strong()
    try:
        game.wait(TITLE)
        game.start_run(seed + 1, "READY", bout - 1, BIG if bout % 3 == 0 else BIG // 2 + seed % 3)
        game.wait_for_turn()
        game.animations_off()
        game.dress(bout, strong)
        dice = random.Random(seed)
        game.write(symbol("gRNSeeds"), struct.pack("<3H", *(dice.getrandbits(16) for _ in range(3))))
        return bout, strong, {"seed": seed, **game.bout()}
    except (Oddity, AssertionError) as wrong:
        game.screenshot(f"strong_{bout}_{seed}_{strong}")
        return bout, strong, {"seed": seed, "wrong": str(wrong)[:300]}
    finally:
        game.close()


def main() -> None:
    many = int(sys.argv[1]) if len(sys.argv) > 1 else 24
    bouts = [int(n) for n in sys.argv[2:]] or list(LEVELS)
    found = defaultdict(list)
    with ProcessPoolExecutor(4) as pool:
        for bout, strong, result in pool.map(
            fight, [(b, s, t) for b in bouts for s in range(many) for t in (False, True)]
        ):
            found[bout, strong].append(result)
    for (bout, strong), results in found.items():
        add_up(f"bout {bout}, {'critical team' if strong else 'ordinary team'}", results)


if __name__ == "__main__":
    if os.environ.get("ROAR_MEASURES"):
        main()
    else:  # inside the build that has the player in it
        inside = measure.PLACE / "tree/game/tests"
        (inside / "strong_team.py").write_text(Path(__file__).read_text())
        env = {**os.environ, "ROAR_MEASURES": "1"}
        sys.exit(
            subprocess.run([sys.executable, inside / "strong_team.py", *sys.argv[1:]], cwd=inside, env=env).returncode
        )
