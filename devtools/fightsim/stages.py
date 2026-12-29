"""A run in eight stages: a typical team at each, with poor or good loot, and weaker or stronger powers. Run: python3 stages.py --help

The team, the rivals, the tiles and the dice are the same in every case. Only loot or powers change.

LOOT IS A STAND-IN. Item packs aren't designed yet, so a better weapon is just more attack here. To swap in
real items, change BONUS and weapon(). Everything else marked * is a guess too.
"""

import argparse
import random
from multiprocessing import Pool
from statistics import mean
from typing import NamedTuple

from classes import BUILDS, MOVE, PATHS, WARD, WEAPON, ClassFight, person
from fight import H, PILLARS, Crits, fights, versus
from record import print_details
from warlord import CAPTAIN, RIVAL, Rules, fighter, pick


class Stage(NamedTuple):
    """odds: chance that a weapon won by now is uncommon, and rare, from REWARDS.md's table for the fight before."""

    name: str
    fight: int
    level: int
    team: int
    odds: tuple


# One level a fight, and promotions at 3, 6 and 9, as REWARDS.md has it. * The fourth fighter comes by fight 4.
STAGES = (
    Stage("1  first fight", 1, 1, 3, (0, 0)),
    Stage("2  still untrained", 2, 2, 3, (.25, 0)),
    Stage("3  Governor's Games, first class", 3, 3, 3, (.35, 0)),
    Stage("4  the city, a full team", 4, 4, 4, (.4, .05)),
    Stage("5  before the second class", 5, 5, 4, (.45, .1)),
    Stage("6  the Festival, second class", 6, 6, 4, (.5, .15)),
    Stage("7  the capital, fights 7 and 8", 7, 7, 4, (.55, .2)),
    Stage("8  the last fight, legends", 9, 9, 4, (.55, .4)),
)
BONUS = {"common": 0, "uncommon": 3, "rare": 6}  # * attack over a plain weapon, as iron, steel and a step short of silver
# How much tougher the rivals are at each stage, so that the typical team wins about 80%. From --even-out
EVEN = (1,) * 8

#          rolls for each fighter's weapon (0: plain, 1: typical, 3: the best of three), a step of powers, spends roar
CASES = {
    "typical": (1, 0, True),
    "poor loot": (0, 0, True),
    "good loot": (3, 0, True),
    "weaker powers": (1, -1, True),
    "stronger powers": (1, 1, True),
    "both low": (0, -1, True),
    "both high": (3, 1, True),
    "saves roar": (1, 0, False),
}


def between(table, x):
    """The numbers at x, on a straight line between the nearest two rows of the table."""
    low = max((k for k in table if k <= x), default=min(table))
    high = min((k for k in table if k >= x), default=max(table))
    part = (x - low) / (high - low) if high > low else 0
    return [round(a + (b - a) * part) for a, b in zip(table[low], table[high])]


def stats(build, level):
    """A build's stats at any level. The library has 1, 3, 6 and 9."""
    names = BUILDS[build]["level1"]
    table = {at: [BUILDS[build][f"level{at}"][name] for name in names] for at in (1, 3, 6, 9)}
    return dict(zip(names, between(table, level)))


def powers(who, level, step=0):
    """(tricks and class powers, those without limits). step: -1 lacks the newest one, 1 has the next one early."""
    starter, first, second, legend = who
    ladder = [((), ()), ((starter,), ()), ((starter, first), ()), ((starter, first, second), ()),
              ((starter, first, second), (legend,)), ((starter, first, second), (first, second))]
    return ladder[1 + (level >= 3) + (level >= 6) + (level >= 9) + step]


def weapon(rolls, odds):
    """The attack that loot adds. rolls: numbers from 0 to 1, the best one counts."""
    best = max(rolls, default=0)
    return BONUS["rare" if best > 1 - odds[1] else "uncommon" if best > 1 - sum(odds) else "common"]


def matchup(seed, stage, loot, step, tough):
    """The noble is always the first unit, and is of a random class like everyone else."""
    r = random.Random(seed)
    spots = [[(x, y) for x in cols for y in range(H) if (x, y) not in PILLARS] for cols in ((1, 2), (5, 6))]
    yours = []
    for i in range(stage.team):
        d, luck = random.Random(seed * 31 + i), random.Random(seed * 37 + i)  # apart, so loot never changes who someone is
        starter = d.choice(list(PATHS))
        first, second = d.sample(PATHS[starter], 2)
        who = (starter, first, second, d.choice((first, second)))
        can, free = powers(who, stage.level, step)
        unit = list(person(d, stats(who[:3], stage.level), WEAPON.get(starter, "magic"), MOVE[first if stage.level >= 3 else starter], can, free))
        unit[2] += weapon([luck.random() for _ in range(3)][:loot], stage.odds)
        yours.append(unit)
    count = r.choice((4, 5))
    kinds = pick(r, count)
    rows = [between(table, stage.fight) for table in (CAPTAIN, RIVAL)]
    theirs = [list(fighter(r, [round(v * tough) for v in rows[i > 0]], k)) for i, k in enumerate(kinds)]
    for f in theirs:
        f[-1] = round(f[3] * (1.5 if f[0] == "magic" else WARD))  # resistance as in classes.py
    tiles = r.sample(spots[0], 4), r.sample(spots[1], count)
    return [(*f[:6], foe, x, y, *f[6:]) for foe, side in ((False, yours), (True, theirs)) for f, (x, y) in zip(side, tiles[foe])]


class StageRules(Rules):
    """The Warlord's rules: losing the noble ends the run. spends: whether your side ever pays roar."""

    def __init__(self, spends):
        super().__init__()
        self.spends = spends

    def start(self, fight):
        super().start(fight)
        if not self.spends:
            fight.crits = Crits(sure_cost=None)

    def after_side(self, fight, foe):
        if self.spends:
            super().after_side(fight, foe)


def play_one(job):
    seed, place, case, tough, planner = job
    loot, step, spends = CASES[case]
    return ClassFight(matchup(seed, STAGES[place], loot, step, tough or EVEN[place]), StageRules(spends), seed * 7 + 1, planner).play()


def play(pool, place, case, n, tough=None, planner=True, first=0):
    return pool.map(play_one, [(first + i, place, case, tough, planner) for i in range(n)], chunksize=2)


def even_out(pool, place, n=100, target=0.8):
    """Win rates over a spread of toughness, in the same fights, then where a line through the nearest ones meets the target."""
    low, high = 0.5, 2.5
    seen = {}
    for _ in range(6):
        middle = round((low + high) / 2, 2)
        seen[middle] = mean(q["win"] for q in play(pool, place, "typical", n, middle, first=10_000))
        low, high = (middle, high) if seen[middle] > target else (low, middle)
    near = sorted(seen, key=lambda t: abs(seen[t] - target))[:3]
    more = {t: mean(q["win"] for q in play(pool, place, "typical", 2 * n, t, first=20_000)) for t in near}
    return min(near, key=lambda t: abs((seen[t] + 2 * more[t]) / 3 - target))


def per_win(results, key):
    """The average of something over the fights you won."""
    wins = [key(q) for q in results if q["win"]]
    return mean(wins) if wins else 0


def print_stage(pool, place, cases, n, planner, details):
    print(f"\n{STAGES[place].name}: level {STAGES[place].level}, team of {STAGES[place].team}")
    print(f"  {'':18}{'won':>16}{'clean win':>16}{'health left':>13}{'down per win':>14}{'saved':>7}{'lost':>6}{'noble lost':>12}")
    base = None
    for case in cases:
        rows = play(pool, place, case, n, planner=planner)
        base = base or rows
        won, clean = ([q[key] for q in rows] for key in ("win", "clean"))
        cells = [versus(won, [q["win"] for q in base]), versus(clean, [q["clean"] for q in base])]
        lost, saved = per_win(rows, lambda q: q["lost"]), per_win(rows, lambda q: q["saved"])
        print(f"  {case:18}{cells[0]:>16}{cells[1]:>16}{mean(q['health'] for q in rows):12.0f}%{lost + saved:14.2f}{saved:7.2f}{lost:6.2f}"
              f"{mean(q['first lost'] for q in rows):12.0%}", flush=True)
        if details:
            print_details(case, rows, ["the noble", *(f"teammate {i}" for i in range(1, STAGES[place].team))])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description="Play a typical team at eight stages of a run, with better and worse loot and powers.")
    cli.add_argument("fights", nargs="?", type=fights, default=100, help="for each case at each stage")
    cli.add_argument("--stage", type=int, choices=range(1, 9), nargs="+", default=list(range(1, 9)))
    cli.add_argument("--case", choices=CASES, nargs="+", default=list(CASES), help="the first one is what the others are compared with")
    cli.add_argument("--simple", action="store_true", help="your side takes the best-looking hit and never thinks ahead")
    cli.add_argument("--details", action="store_true", help="also who fell and when, damage and downs per fighter, and moves used")
    cli.add_argument("--even-out", action="store_true", help="work out EVEN again")
    args = cli.parse_args()
    with Pool() as pool:
        if args.even_out:
            print({stage: even_out(pool, stage - 1) for stage in args.stage})
        else:
            print("Loot is a stand-in: a better weapon is only more attack. In brackets, against the first case in the same fights.")
            for stage in args.stage:
                print_stage(pool, stage - 1, args.case, args.fights, not args.simple, args.details)
