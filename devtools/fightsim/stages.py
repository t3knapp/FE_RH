"""A run in eight stages: a typical team at each, with poor or good gear, and weaker or stronger powers. Run: python3 stages.py --help

The team, the rivals, the tiles and the dice are the same in every case. Only what the case names changes.
A fight counts as won only if the noble lives, because losing them ends the run.

GEAR IS A STAND-IN. Item packs aren't designed yet, so better gear is just more attack here. To swap in real
items, change GEAR and where matchup() adds it. Everything else marked * is a guess too.
"""

import argparse
import random
from multiprocessing import Pool
from statistics import mean
from typing import NamedTuple

from classes import BUILDS, DATA, MOVE, PATHS, WARD, WEAPON, ClassFight, person
from fight import H, PILLARS, Crits, fights, versus
from record import print_details
from warlord import CAPTAIN, RIVAL, Rules, fighter, pick, survived


# * Attack over a plain weapon, stage by stage. A step from iron to steel is 3. Mid is what a recruit arrives with.
GEAR = {"poor": (0,) * 8, "mid": (0, 1, 1, 2, 2, 3, 3, 4), "good": (0, 3, 3, 4, 5, 6, 6, 8)}


class Stage(NamedTuple):
    name: str
    fight: int
    level: int
    team: int
    gear: dict


# One level a fight, and promotions at 3, 6 and 9, as REWARDS.md has it. * The fourth fighter comes by fight 4.
STAGES = tuple(Stage(*row, {kind: steps[i] for kind, steps in GEAR.items()}) for i, row in enumerate((
    ("1  first fight", 1, 1, 3),
    ("2  still untrained", 2, 2, 3),
    ("3  Governor's Games, first class", 3, 3, 3),
    ("4  the city, a full team", 4, 4, 4),
    ("5  before the second class", 5, 5, 4),
    ("6  the Festival, second class", 6, 6, 4),
    ("7  the capital, fights 7 and 8", 7, 7, 4),
    ("8  the last fight, one legend", 9, 9, 4),
)))
# * Rivals between two bouts of warlord.py are on a straight line between them, and the last fight uses bout 8.
# How much tougher the rivals are at each stage, so that the typical team wins about 80%. From --even-out
EVEN = (.65, .75, 1.16, 1.25, 1.19, 1.5, 1.38, 1.41)

GROWTH = {c["name"]: c["growth"] for c in DATA["classes"]}


class Case(NamedTuple):
    """powers: -1 lacks the newest one, 1 has the next one early. short: how many are missing from the team.

    keeps: roar that must be left after paying, unless paying ends the fight. safe: or unless nobody could fall next turn.
    ahead: pays for an encore or a sure crit only when that looks better after the rivals' reply, counting each roar left as
    worth this much (a healthy fighter is worth 20). Only runs.py and chants.py play by these three.
    """

    gear: str = "mid"
    powers: int = 0
    spends: bool = True
    short: int = 0
    keeps: int = 0
    safe: bool = False
    ahead: float | None = None


CASES = {
    "typical": Case(),
    "poor gear": Case("poor"),
    "good gear": Case("good"),
    "weaker powers": Case(powers=-1),
    "stronger powers": Case(powers=1),
    "both low": Case("poor", -1),
    "both high": Case("good", 1),
    "saves roar": Case(spends=False),
    "one short": Case(short=1),
}


def between(table, x):
    """The numbers at x, on a straight line between the nearest two rows of the table."""
    low = max((k for k in table if k <= x), default=min(table))
    high = min((k for k in table if k >= x), default=max(table))
    part = (x - low) / (high - low) if high > low else 0
    return [round(a + (b - a) * part) for a, b in zip(table[low], table[high])]


def stats(build, level, legend=True):
    """A build's average stats at any level. The library has 1, 3, 6 and 9, each with the gains of its promotion.

    A level after that gives 1 health and three points, shared out by the growths of the class they are now.
    """
    at = max(k for k in (1, 3, 6, 9)[: 3 + legend] if k <= level)
    out, up = dict(BUILDS[build][f"level{at}"]), level - at
    out["hp"] += up
    share = {k: v * up / 100 for k, v in GROWTH[build[0 if at == 1 else 1 if at == 3 else 2]].items() if k != "hp"}
    points = {k: int(v) for k, v in share.items()}
    for k in sorted(share, key=lambda k: points[k] - share[k])[: 3 * up - sum(points.values())]:
        points[k] += 1  # whole points, and the closest to one more come first
    return {k: v + points.get(k, 0) for k, v in out.items()}


def powers(who, level, step=0, legend=True):
    """(tricks and class powers, those without limits), step promotions ahead of the level. legend: whether they earned that one."""
    starter, first, second, best = who
    ladder = [((), ()), ((starter,), ()), ((starter, first), ()), ((starter, first, second), ()),
              ((starter, first, second), (best,)), ((starter, first, second), (first, second))]
    return ladder[1 + (level >= 3) + (level >= 6) + (level >= 9 and legend) + step]


def someone(d):
    """A random (starter, first, second, the one of those two that would be the legend)."""
    starter = d.choice(list(PATHS))
    first, second = d.sample(PATHS[starter], 2)
    return starter, first, second, d.choice((first, second))


def member(d, level, step, gear, legend, who=None):
    """A random fighter of yours at this level, the same one for the same dice d. gear: attack on top. who: someone particular instead."""
    rolled = someone(d)
    who = who or rolled
    can, free = powers(who, level, step, legend)
    unit = person(d, stats(who[:3], level, legend), WEAPON.get(who[0], "magic"), MOVE[who[1] if level >= 3 else who[0]], can, free)
    return (*unit[:2], unit[2] + gear, *unit[3:])


def rivals(r, kinds, fight, tough, captains=1):
    """Fighters of these kinds as strong as that fight of a run has them, the captains first."""
    rows = [between(table, fight) for table in (CAPTAIN, RIVAL)]
    out = [list(fighter(r, [round(v * tough) for v in rows[i >= captains]], k)) for i, k in enumerate(kinds)]
    for f in out:
        f[-1] = round(f[3] * (1.5 if f[0] == "magic" else WARD))  # resistance as in classes.py
    return out


def board(r, yours, fight, tough):
    """Everyone on their tiles, against the rivals of that fight of a run."""
    count = r.choice((4, 5))
    return seat(r, yours, rivals(r, pick(r, count), fight, tough))


def seat(r, yours, theirs):
    """Everyone on random tiles of their own side."""
    spots = [[(x, y) for x in cols for y in range(H) if (x, y) not in PILLARS] for cols in ((1, 2), (5, 6))]
    tiles = r.sample(spots[0], 4), r.sample(spots[1], len(theirs))
    return [(*f[:6], foe, x, y, *f[6:]) for foe, side in ((False, yours), (True, theirs)) for f, (x, y) in zip(side, tiles[foe])]


def matchup(seed, stage, case, tough):
    """The noble is always the first unit, and is of a random class like everyone else. * At level 9 only the noble is a legend,
    because that takes two epithets and REWARDS.md aims for one or two a run."""
    yours = [member(random.Random(seed * 31 + i), stage.level, case.powers, stage.gear[case.gear], i == 0) for i in range(stage.team - case.short)]
    return board(random.Random(seed), yours, stage.fight, tough)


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
    seed, place, name, tough, planner = job
    case = CASES[name]
    return ClassFight(matchup(seed, STAGES[place], case, tough or EVEN[place]), StageRules(case.spends), seed * 7 + 1, planner).play()


def play(pool, place, case, n, tough=None, planner=True, first=0):
    return pool.map(play_one, [(first + i, place, case, tough, planner) for i in range(n)], chunksize=2)


def even_out(pool, place, n=60, target=0.8):
    """Halve in on the target, then play more fights at the three closest and keep the best."""
    low, high = 0.5, 2.5
    seen = {}
    rate = lambda tough, n, first: mean(survived(play(pool, place, "typical", n, tough, first=first)))
    for _ in range(6):
        middle = round((low + high) / 2, 2)
        seen[middle] = rate(middle, n, 10_000)
        low, high = (middle, high) if seen[middle] > target else (low, middle)
    near = sorted(seen, key=lambda t: abs(seen[t] - target))[:3]
    more = {t: (seen[t] + 2 * rate(t, 2 * n, 20_000)) / 3 for t in near}
    best = min(near, key=lambda t: abs(more[t] - target))
    return best, round(more[best], 2)


def summary(results):
    """lost and saved are per win. Fights where the noble died don't count as won, so nobody lost there is the noble."""
    wins = [q for q, alive in zip(results, survived(results)) if alive]
    per_win = lambda key: mean(key(q) for q in wins) if wins else 0
    return {
        "won": len(wins) / len(results),
        "clean": sum(not q["lost"] for q in wins) / len(results),
        "health": mean(q["health"] for q in results),
        "lost": per_win(lambda q: q["lost"]),
        "saved": per_win(lambda q: q["saved"]),
        "two lost": per_win(lambda q: q["lost"] > 1),
        "noble lost": mean(q["first lost"] for q in results),
    }


def print_stage(pool, place, cases, n, planner, details):
    stage = STAGES[place]
    print(f"\n{stage.name}: level {stage.level}, team of {stage.team}")
    print(f"  {'':16}{'won':>16}{'clean win':>16}{'health left':>13}{'lost per win':>14}{'saved':>7}{'2+ lost':>9}{'noble lost':>12}")
    base = None
    for case in cases:
        rows = play(pool, place, case, n, planner=planner)
        base = base or rows
        q = summary(rows)
        clean = lambda rows: [q["clean"] for q in rows]
        print(f"  {case:16}{versus(list(survived(rows)), list(survived(base))):>16}{versus(clean(rows), clean(base)):>16}{q['health']:12.0f}%"
              f"{q['lost']:14.2f}{q['saved']:7.2f}{q['two lost']:9.0%}{q['noble lost']:12.0%}", flush=True)
        if details:
            print_details(case, rows, ["the noble", *(f"teammate {i}" for i in range(1, stage.team))])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description="Play a typical team at eight stages of a run, with better and worse gear and powers.")
    cli.add_argument("fights", nargs="?", type=fights, default=100, help="for each case at each stage")
    cli.add_argument("--stage", type=int, choices=range(1, 9), nargs="+", default=list(range(1, 9)))
    cli.add_argument("--case", choices=CASES, nargs="+", default=list(CASES), help="the first one is what the others are compared with")
    cli.add_argument("--simple", action="store_true", help="your side takes the best-looking hit and never thinks ahead")
    cli.add_argument("--details", action="store_true", help="also who fell and when, damage and downs per fighter, and moves used")
    cli.add_argument("--even-out", action="store_true", help="work out EVEN again")
    args = cli.parse_args()
    with Pool() as pool:
        if args.even_out:
            for stage in args.stage:
                tough, won = even_out(pool, stage - 1)
                print(f"stage {stage}: {tough} ({won:.0%} won)", flush=True)
        else:
            print("Gear is a stand-in: better gear is only more attack. In brackets, against the first case in the same fights.")
            for stage in args.stage:
                print_stage(pool, stage - 1, args.case, args.fights, not args.simple, args.details)
