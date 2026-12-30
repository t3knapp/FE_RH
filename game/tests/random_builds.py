#!/usr/bin/env python3
"""One attack each by many builds put together by chance: classes, legends, charms, relics, names, practice, pasts,
Chants and troubles, on the attacker, on two teammates beside them and on the rival. Every join from the third on runs
this.

FE8_ROM=path/to/game.gba python3 game/tests/random_builds.py [how many, 200] [the first seed, 0]

It checks that the first strike does what the forecast said (B87), and that what follows leaves the fight in order.
Needs a finished build.
"""

import random
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

from building import CHANTS, dress_up
from fighting import TROUBLES
from random_fights import CHARMS, GONE, Oddity
from resting import hold, item
from test_classes import CLASSES, HEALTH, WEAPONS, Powers

from game import symbol

SPOTS = {"wick": (3, 4), "moth": (2, 4), "vey": (3, 3), "rival": (4, 4), "rival_blade": (5, 4), "rival_brute": (4, 3)}
ON_FOOT = ("Sword", "Lance", "Axe", "Anima", "Light", "Dark")  # what strikes from the next tile
RELICS = {
    "Sword": ("SWORD_AUDHULMA", "SWORD_SIEGLINDE", "SWORD_BRAVE", "PEACOCK_SWORD", "FINE_SWORD"),
    "Lance": ("LANCE_SIEGMUND", "LANCE_VIDOFNIR", "LANCE_BRAVE", "SALT_LANCE"),
    "Axe": ("AXE_GARM", "AXE_BRAVE", "TORCH_AXE", "GILDED_AXE", "AXE_DEVIL"),
    "Anima": ("ANIMA_EXCALIBUR", "FROSTBITE", "ANIMA_ELFIRE"),
    "Light": ("LIGHT_IVALDI", "LIGHT_AURA", "FLASH"),
    "Dark": ("DARK_GLEIPNIR", "DIRGE", "DARK_NOSFERATU"),
}
HITS, CRITICAL, MISSED = 4, 1, 2  # bytes of a struct BattleHit, and its attributes
HARD_HIT = 60


class Builds(Powers):
    def build(self, seed: int) -> str:
        dice = self.dice = random.Random(seed)
        game = self.begin(False, **SPOTS)
        for who in ("wick", "moth", "vey"):
            self.somebody(who)
        dress_up(game, dice)
        self.roar = dice.randrange(11)
        for who in ("rival", "rival_blade", "rival_brute"):
            game.set(who, max_health=HARD_HIT, health=HARD_HIT, power=dice.randrange(12), defense=dice.randrange(6))
        for who in ("wick", "moth", "vey"):
            game.set(who, health=dice.randrange(15, HEALTH + 1), power=dice.randrange(5, 20), speed=dice.randrange(12))
        self.ills = [(who, dice.choice(list(TROUBLES))) for who in ("wick", "rival") for _ in range(dice.randrange(3))]
        for who, what in self.ills:
            game.trouble(who, what, by="rival" if who == "wick" else "moth")
        game.set_state("rival", "offBalance", dice.randrange(2))
        game.set_state("rival", "braced", dice.randrange(2))
        return self.attack()

    def somebody(self, who: str) -> None:
        dice = self.dice
        while True:
            start = dice.choice([made for made in CLASSES.values() if made["kind"] == "starter"])
            first, second = dice.sample(start["promotes_to"], 2)
            kinds = [kind for kind in CLASSES[first]["weapons"] if kind in ON_FOOT]
            if kinds:
                break
        kind = dice.choice(kinds)
        weapon = dice.choice((WEAPONS[kind], *RELICS[kind]))
        self.make(who, start["name"], first, second, dice.choice(("", first, second)), weapon)
        charm = dice.choice(list(CHARMS))
        hold(self.game, who, (item(weapon), 9), (CHARMS[charm], 1))
        self.builds = [*getattr(self, "builds", []), f"{who}: {start['name']}/{first}/{second} {weapon} {charm}"]

    def attack(self) -> str:
        game, dice = self.game, self.dice
        game.walk("wick", *SPOTS["wick"])
        offered = game.menu()
        command = "Sure crit" if "Sure crit" in offered and dice.random() < 0.5 else "Attack"
        if command not in offered:
            return "can't attack"
        game.choose(command)
        game.press("A", 30)
        slot = game.unit("rival").slot
        for _ in range(8):
            if game.read(symbol("gBattleTarget") + 0x0B, 1)[0] == slot:
                break
            game.press("R", 20)
        else:
            return "can't reach"
        ours, _ = game.forecast()
        kind = dice.choice(("hit", "crit", "miss"))
        game.dice(kind)
        game.press("A", 4)
        for _ in range(40):
            if game.u32(symbol("gBattleHitArray")):
                break
            game.wait(1)
        data = game.read(symbol("gBattleHitArray"), HITS)
        critical, missed, damage = data[0] & CRITICAL, data[0] & MISSED, int.from_bytes(data[3:4], signed=True)
        most = 3 * ours.damage + 2 if critical else ours.damage
        least = 2 * ours.damage - 1 if critical else ours.damage
        if command == "Sure crit" and not critical:
            raise Oddity("paid, and no critical")
        if missed and ours.hit >= 100:
            raise Oddity("a sure hit missed")
        if not missed and not min(least, HARD_HIT) <= damage <= most:
            raise Oddity(f"said {ours}, and did {damage}{' by a critical' if critical else ''}")
        self.afterwards()
        return "critical" if critical else "miss" if missed else "hit"

    def afterwards(self) -> None:
        """Wherever the turn has got to: somebody may choose something, ride on, or be done."""
        game = self.game
        for _ in range(80):
            if game.message.startswith("BOUT_") or game.is_our_turn():
                break
            game.press("B", 15)
        else:
            raise Oddity("frozen")
        places = Counter(u.at for u in game.units() if not u.state & GONE)
        if places and max(places.values()) > 1:
            raise Oddity(f"two on one tile: {places}")
        for unit in game.units():
            if not unit.state & GONE and not 0 < unit.health <= unit.max_health:
                raise Oddity(f"{unit}")
        if not self.roar <= 10:
            raise Oddity(f"roar {self.roar}")


def build(seed: int) -> tuple[int, str, bool, str]:
    trial = Builds()
    try:
        return seed, trial.build(seed), True, ""
    except (Oddity, AssertionError) as wrong:
        trial.game.screenshot(f"build_{seed}")
        game = trial.game
        extra = [CHANTS[n] for n in game.read(game.place("gChants"), 3)]
        return seed, str(wrong), False, f"{trial.builds} {getattr(trial, 'ills', '')} {extra}"
    finally:
        trial.doCleanups()


def main() -> None:
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    first = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    seen: Counter[str] = Counter()
    fine = True
    with ProcessPoolExecutor(4) as pool:
        for seed, ending, good, what in pool.map(build, range(first, first + count)):
            if not good:
                print(f"FAILED {seed}: {ending}. See build_{seed}.png\n    {what}", flush=True)
            seen[ending if good else "FAILED"] += 1
            fine &= good
    print(", ".join(f"{what} {n}" for what, n in seen.most_common()))
    sys.exit(not fine)


if __name__ == "__main__":
    main()
