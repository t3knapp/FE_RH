"""Whole runs of nine fights, with wounds, deaths, recruits and rests carried over. Run: python3 runs.py --help

The rules between fights are docs/arena/BREAK.md and RUN.md. Teams, gear and rivals come from stages.py. Guesses are marked *.
"""

import argparse
import random
from collections import Counter
from dataclasses import dataclass, replace
from math import sqrt
from multiprocessing import Pool
from statistics import mean

import stages
from classes import ClassFight
from fight import fights
from stages import STAGES, StageRules

BIG = (3, 6, 9)  # the fights that end a circuit
FULL = 4
CASES = {name: case for name, case in stages.CASES.items() if not case.short}
# How tough the rivals of each fight are. From --tune
TOUGH = (.57, .81, 1.36, 1.1, 1.36, 1.6, 1.31, 1.27, 1.53)


@dataclass(frozen=True)
class Fighter:
    seed: int  # who they are
    health: float = 1  # how much of it they start the next fight with
    hurt: bool = False  # the crowd saved them in the last fight
    lessons: int = 0  # levels beyond one a fight
    taught: int = 0  # the circuit of their last extra lesson
    recruit: bool = False


# Between fights

def settle(team, standing):
    """The team after a fight. standing: the health each has left, 0 for someone the crowd saved, None for the dead."""
    return [
        replace(f, health=.5 if left == 0 else min(1, left + 1 / 3), hurt=left == 0)
        for f, left in zip(team, standing) if left is not None
    ]


def recruit(team, r):
    """One roll of three fills whatever is empty. * Who fits best isn't considered."""
    return team + [Fighter(r.randrange(10**9), recruit=True) for _ in range(min(3, FULL - len(team)))]


def patch_up(team):
    return [replace(f, health=1, hurt=False) for f in team]


def train(team, fight):
    """An extra level for the first in line who had none this circuit. * The noble goes first."""
    circuit = (fight + 2) // 3
    for i, f in enumerate(team):
        if f.taught < circuit:
            return [*team[:i], replace(f, lessons=f.lessons + 1, taught=circuit), *team[i + 1 :]]
    return team


def rest(team, fight, r):
    """The one rest action after a win, and what it was. * Healing is worth it from half a fighter's health missing,
    because BREAK.md measured someone at half health costing about as much as a lesson gives."""
    if len(team) < FULL:
        return recruit(team, r), "recruit"
    if sum(1 - f.health for f in team) >= .5:
        return patch_up(team), "patch up"
    return train(team, fight), "train"


def road(team, fight, r, had):
    """What the road paid. had: how many went into the fight. * A recruit after one ordinary fight in three and a lesson after one in six, as REWARDS.md's map has it.
    You name the reward of a big fight before it, so only a team that went in short asks for a recruit. Items are already in the gear of the next stage."""
    kind = r.random()
    if fight in BIG:
        kind = 0 if had < FULL else .4
    return recruit(team, r) if kind < 1 / 3 else train(team, fight) if kind < 1 / 2 else team


# Fights

class RunFight(ClassFight):
    """Remembers whom the crowd saved."""

    kept = frozenset()  # replaced, never changed, because planning copies fights

    def blow(s, a, b, reply):
        saved, dead = s.saved, s.dead
        out = super().blow(a, b, reply)
        if s.saved > saved:
            s.kept |= {s.units.index(b)}
        elif s.dead > dead:  # someone can be saved, raised and killed in one fight
            s.kept -= {s.units.index(b)}
        return out

    def standing(s):
        """For settle(), once the fight is over."""
        return [u.hp / u.max if u.hp > 0 else 0 if i in s.kept else None for i, u in enumerate(s.units) if i < s.mine]


def member(f, fight, case, noble):
    """As the engine wants them. A recruit brings middling gear, or takes over what the dead left if that is better.

    * Only the noble becomes a legend, and only for the last fight: it takes two epithets, and recruits never bring one.
    """
    gear = next(s for s in reversed(STAGES) if s.fight <= fight).gear
    attack = max(gear["mid"], gear[case.gear]) if f.recruit else gear[case.gear]
    return stages.member(random.Random(f.seed), fight + f.lessons, case.powers, attack, noble and fight == 9)


def battle(team, fight, case, tough, seed, planner=True):
    yours = [member(f, fight, case, i == 0) for i, f in enumerate(team)]
    f = RunFight(stages.board(random.Random(seed), yours, fight, tough), StageRules(case.spends), seed * 7 + 1, planner)
    f.mine = len(team)
    for u, who in zip(f.units, team):
        u.hp = max(1, round(u.max * who.health))
    return f


def play_run(seed, name, tough, planner=True, battle=None):
    """tough: for each of the nine fights. With fewer, the run stops before the next one, and team says who got there."""
    play = battle or globals()["battle"]
    r = random.Random(seed)
    team = [Fighter(r.randrange(10**9)) for _ in range(3)]
    out = {"finished": False, "won": 0, "reached": 0, "ended": "free", "sizes": [], "wins": [], "lost": 0, "saved": 0, "health": [], "rests": Counter(), "team": None}
    for fight in range(1, len(tough) + 1):
        out["reached"] = fight
        out["sizes"].append(len(team))
        out["health"].append(mean(f.health for f in team))
        f = play(team, fight, CASES[name], tough[fight - 1], r.randrange(10**9), planner)
        won, left = f.play()["win"], f.standing()
        out["lost"] += left[1:].count(None)
        out["saved"] += sum(h == 0 for h in left)
        out["wins"].append(bool(won and left[0] is not None))
        if left[0] is None:
            out["ended"] = "the noble died"
            return out
        out["won"] += won
        team = settle(team, left)
        if fight == 9:
            out["finished"] = bool(won)
            out["ended"] = "free" if won else "lost the last fight"
        elif won:
            team = road(team, fight, r, out["sizes"][-1])
            team, did = rest(team, fight, r)
            out["rests"][did] += 1
    out["team"] = team
    return out


# Tables

def _run(job):
    return play_run(*job)


def play(pool, name, n, tough=TOUGH, planner=True, first=0):
    return pool.map(_run, [(first + i, name, tough, planner) for i in range(n)], chunksize=1)


def _arrive(job):
    return play_run(job[0], "typical", job[1], job[2])["team"]


def arrivals(jobs, fight, planner=True, map=map):
    """The typical teams that reach this fight, as they are then. jobs: (seed, how tough each fight before it was)."""
    return [team for team in map(_arrive, [(seed, tuple(tough[: fight - 1]), planner) for seed, tough in jobs]) if team]


def _wins(job):
    team, fight, tough, seed = job
    f = battle(team, fight, CASES["typical"], tough, seed)
    return bool(f.play()["win"] and f.standing()[0] is not None)


def tune(pool, fight, target, tough, n=240):
    """How tough this fight must be for the typical teams that reach it to win this often. tough: the fights before it."""
    jobs = [(50_000 + i, tough) for i in range(n)]
    teams = arrivals(jobs, fight, map=lambda f, xs: pool.map(f, xs, chunksize=1))
    low, high = .3, 2.5
    seen = {}
    for _ in range(7):
        middle = round((low + high) / 2, 2)
        seen[middle] = mean(pool.map(_wins, [(team, fight, middle, 60_000 + i) for i, team in enumerate(teams)], chunksize=2))
        low, high = (middle, high) if seen[middle] > target else (low, middle)
    best = min(reversed(seen), key=lambda t: abs(seen[t] - target))  # the last tried is the closest, if several do as well
    return best, seen[best], len(teams)


def print_builds(pool, names, n, tough, planner):
    print(f"{'':16}{'finished':>12}{'noble died':>12}{'lost the last':>15}{'fights won':>12}{'lost':>7}{'saved':>7}   rests, and wins of each fight reached")
    for name in names:
        rows = play(pool, name, n, tough, planner)
        done = mean(q["finished"] for q in rows)
        rests = sum((q["rests"] for q in rows), Counter())
        each = [[q["wins"][i] for q in rows if len(q["wins"]) > i] for i in range(9)]
        print(f"{name:16}{f'{done:.0%} ±{196 * sqrt(done * (1 - done) / n):.0f}':>12}{mean(q['ended'] == 'the noble died' for q in rows):12.0%}"
              f"{mean(q['ended'] == 'lost the last fight' for q in rows):15.0%}{mean(q['won'] for q in rows):12.1f}{mean(q['lost'] for q in rows):7.1f}{mean(q['saved'] for q in rows):7.1f}   "
              + ", ".join(f"{what} {rests[what] / n:.1f}" for what in ("recruit", "patch up", "train"))
              + " | " + " ".join(f"{mean(w):.0%}" if w else "-" for w in each), flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description="Play whole runs of nine fights and count how many finish.")
    cli.add_argument("runs", nargs="?", type=fights, default=200, help="for each build")
    cli.add_argument("--case", choices=CASES, nargs="+", default=list(CASES))
    cli.add_argument("--scale", type=float, default=1, help="every rival this much tougher")
    cli.add_argument("--simple", action="store_true", help="your side takes the best-looking hit and never thinks ahead")
    cli.add_argument("--tune", type=float, nargs=2, metavar=("ORDINARY", "BIG"), help="work out TOUGH for these win rates, such as .95 .8")
    cli.add_argument("--after", type=int, choices=range(9), default=0, help="with --tune, keep TOUGH up to this fight")
    args = cli.parse_args()
    with Pool() as pool:
        if args.tune:
            tough = list(TOUGH[: args.after])
            for fight in range(args.after + 1, 10):
                best, won, teams = tune(pool, fight, args.tune[fight in BIG], tough)
                tough.append(best)
                print(f"fight {fight}: {best} ({won:.0%} of the {teams} teams that got there)", flush=True)
        else:
            print_builds(pool, args.case, args.runs, tuple(t * args.scale for t in TOUGH), not args.simple)
