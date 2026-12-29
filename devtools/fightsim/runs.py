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
from fight import LOOKS, RANGE, TWICE, fights
from stages import STAGES, Case, StageRules

BIG = (3, 6, 9)  # the fights that end a circuit
FULL = 4
CASES = {name: case for name, case in stages.CASES.items() if not case.short}
CASES |= {"careful": Case(keeps=5), "careful or safe": Case(keeps=5, safe=True), "thinks ahead": Case(ahead=8)}
PURSE = (3, 5, 7)  # coins for a win in each circuit, plus one for each roar left
PRICE = {3: 10, 6: 10, 9: 20}  # * the shop before these fights sells one step up: steel, steel, a showpiece (TEAM.md)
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
    bought: bool = False  # holds good gear from the shop
    shares: bool | None = None  # has the past being tested, see lives.py. None: not settled yet
    # Only mastery.py uses these three
    who: tuple | None = None  # (starter, first, second, legend). None: whoever the seed says
    arms: tuple = ()  # weapons better than steel: (kind, tier, fights left)
    practice: tuple = ()  # (kind, fights fought with it)


# Between fights

def settle(team, standing):
    """The team after a fight. standing: the health each has left, 0 for someone the crowd saved, None for the dead."""
    return [
        replace(f, health=.5 if left == 0 else min(1, left + 1 / 3), hurt=left == 0)
        for f, left in zip(team, standing) if left is not None
    ]


def recruit(team, r, full=FULL):
    """One roll of three fills whatever is empty. * Who fits best isn't considered."""
    return team + [Fighter(r.randrange(10**9), recruit=True) for _ in range(min(3, full - len(team)))]


def patch_up(team):
    return [replace(f, health=1, hurt=False) for f in team]


def train(team, fight):
    """An extra level for the first in line who had none this circuit. * The noble goes first."""
    circuit = (fight + 2) // 3
    for i, f in enumerate(team):
        if f.taught < circuit:
            return [*team[:i], replace(f, lessons=f.lessons + 1, taught=circuit), *team[i + 1 :]]
    return team


def rest(team, fight, r, full=FULL):
    """The one rest action after a win, and what it was. * Healing is worth it from half a fighter's health missing,
    because BREAK.md measured someone at half health costing about as much as a lesson gives."""
    if len(team) < full:
        return recruit(team, r, full), "recruit"
    if sum(1 - f.health for f in team) >= .5:
        return patch_up(team), "patch up"
    return train(team, fight), "train"


def road(team, fight, r, had, full=FULL):
    """What the road paid. had: how many went into the fight. * A recruit after one ordinary fight in three and a lesson after one in six, as REWARDS.md's map has it.
    You name the reward of a big fight before it, so only a team that went in short asks for a recruit. Items are already in the gear of the next stage."""
    kind = r.random()
    if fight in BIG:
        kind = 0 if had < full else .4
    return recruit(team, r, full) if kind < 1 / 3 else train(team, fight) if kind < 1 / 2 else team


# Fights

ANYONE = -1


class RunFight(ClassFight):
    """Remembers whom the crowd saved and how high roar went, and can be careful about paying it."""

    kept = frozenset()  # replaced, never changed, because planning copies fights
    peak = keeps = 0
    safe = False
    ahead = None  # see Case
    buyer = ANYONE  # with ahead: the place of whoever may pay for a sure crit now, or None
    used = frozenset()  # what your side bought this turn, each thing once

    def sure(s, a, b, reply=False):
        if not super().sure(a, b, reply):
            return False
        if s.ahead is not None:
            return s.buyer == ANYONE or s.units.index(a) == s.buyer
        crit = s.full(a, b) * s.times(a)
        return s.may_pay(s.crits.sure_cost, s.live(True) == [b] and ((crit + 1) // 2 if b.br else crit) >= b.hp)

    def may_pay(s, cost, ends):
        return not s.keeps or ends or s.roar - cost >= s.keeps or s.safe and s.nobody_can_fall()

    def nobody_can_fall(s):
        """Not even if every rival near enough hits the same one of yours. * Lucky crits and pillars in the way don't count."""
        def most(r, u):
            near = abs(r.x - u.x) + abs(r.y - u.y) <= (0 if r.still else r.mv) + max(RANGE.get(r.k, (1,)))
            return near * s.full(r, u) * (1 + (r.spd - u.spd >= TWICE))

        return all(sum(most(r, u) for r in s.live(True)) < u.hp for u in s.live(False))

    # Thinking ahead about roar

    def worth(s):
        return super().worth() + (s.ahead or 0) * s.roar

    def could_buy(s, u, b):
        """Could u pay for a sure crit on b, now or with a second strike?"""
        if b is None or not b.foe or b.hp <= 0 or s.crits is None or s.crits.sure_cost is None:
            return False
        return s.roar >= s.crits.sure_cost and (b.off or u.spd - b.spd >= TWICE)

    def outlook(s, seeds, unit, move, *more):
        if s.ahead is None:
            return super().outlook(seeds, unit, move, *more)
        was, seen = s.buyer, []
        for s.buyer in (s.units.index(unit), None) if s.could_buy(unit, move[3]) and was == ANYONE else (None if was == ANYONE else was,):
            seen.append(super().outlook(seeds, unit, move, *more))
        s.buyer = was
        return max(seen)

    def choose(s, ready):
        if s.ahead is None:
            return super().choose(ready)
        s.buyer = ANYONE
        unit, move, *more = super().choose(ready)
        s.buyer = None
        if s.could_buy(unit, move[3]):
            seeds, seen = s.dice(), {}
            for s.buyer in (None, s.units.index(unit)):
                seen[s.buyer] = s.outlook(seeds, unit, move, *more)
            s.buyer = max(seen, key=seen.get)
        return unit, move, *more

    def dice(s, n=LOOKS):
        return [s.plan_rnd.random() for _ in range(n)]

    def encore_cost(s, u, move):
        return 3

    def offers(s):
        """What your side could buy after everyone has gone: (what, its cost, and what pay needs). Targets are places, so an offer fits a copy."""
        out = []
        if s.roar >= 4 and "encore" not in s.used:
            s.buyer = ANYONE
            for i, u in enumerate(s.units):
                if u.foe or u.hp <= 0:
                    continue
                for v, x, y, b in s.options(u).values():
                    move = (v, x, y, None if b is None else s.units.index(b))
                    cost = s.encore_cost(u, move)
                    s.roar -= cost
                    out += [("encore", cost, i, move, crit) for crit in ((False, True) if s.could_buy(u, b) else (False,))]
                    s.roar += cost
            s.buyer = None
        return out

    def pay(s, offer):
        name, cost, *more = offer
        s.roar -= cost
        s.used |= {name}
        getattr(s, name.lower().replace(" ", "_"))(*more)

    def encore(s, who, move, crit):
        v, x, y, b = move
        s.notes["encores"] = s.notes.get("encores", 0) + 1
        s.buyer = who if crit else None
        s.go(s.units[who], (v, x, y, None if b is None else s.units[b]), name="encore")

    def after(s, offer, seeds):
        """How good things look, over these dice, after buying this (None: nothing) and the rivals' turn."""
        total = 0
        for seed in seeds:
            f = s.copy()
            f.planner, f.rnd = False, random.Random(seed)
            if offer:
                f.pay(offer)
            if not f.over():
                f.side(True)
            total += f.worth()
        return total

    def spend(s):
        """Buy the best thing on offer for as long as something beats saving. A second, longer look keeps one lucky look from deciding."""
        while not s.over():
            seeds = s.dice()
            best = max(s.offers(), key=lambda offer: s.after(offer, seeds), default=None)
            seeds = s.dice(2 * LOOKS)
            if best is None or s.after(best, seeds) <= s.after(None, seeds):
                return
            s.pay(best)

    def side(s, foe):
        super().side(foe)
        if foe:
            s.used = frozenset()

    def result(s):
        return {**super().result(), "peak": max(s.peak, s.roar)}

    def blow(s, a, b, reply):
        saved, dead = s.saved, s.dead
        s.peak = max(s.peak, s.roar)  # before a sure crit takes some
        out = super().blow(a, b, reply)
        s.peak = max(s.peak, s.roar)
        if s.saved > saved:
            s.kept |= {s.units.index(b)}
        elif s.dead > dead:  # someone can be saved, raised and killed in one fight
            s.kept -= {s.units.index(b)}
        return out

    def standing(s):
        """For settle(), once the fight is over."""
        return [u.hp / u.max if u.hp > 0 else 0 if i in s.kept else None for i, u in enumerate(s.units) if i < s.mine]


class RunRules(StageRules):
    def after_side(self, fight, foe):
        fight.peak = max(fight.peak, fight.roar)
        if fight.ahead is not None:
            if fight.planner and not foe:  # not in the copies that planning plays
                fight.spend()
            return
        if foe or not fight.keeps:
            return super().after_side(fight, foe)
        f = fight.copy()  # paid, and with the encore where it would go
        f.roar -= self.cost
        (_, x, y, b), u = max(((f.best(u), u) for u in f.live(False)), key=lambda m: m[0][0])
        ends = b is not None and f.live(True) == [b] and f.forecast(u, x, y, b)[1] >= b.hp  # even a graze would do
        u.x, u.y = x, y
        if f.roar >= f.keeps or ends or f.safe and f.nobody_can_fall():
            super().after_side(fight, foe)


def member(f, fight, case, noble):
    """As the engine wants them. A recruit brings middling gear, or takes over what the dead left if that is better.

    * Only the noble becomes a legend, and only for the last fight: it takes two epithets, and recruits never bring one.
    """
    gear = next(s for s in reversed(STAGES) if s.fight <= fight).gear
    attack = max(gear[case.gear], gear["mid"] if f.recruit else 0, gear["good"] if f.bought else 0)
    return stages.member(random.Random(f.seed), fight + f.lessons, case.powers, attack, noble and fight == 9)


def battle(team, fight, case, tough, seed, planner=True, kind=RunFight, yours=None):
    """yours: the team as the engine wants it, if not by member."""
    yours = yours or [member(f, fight, case, i == 0) for i, f in enumerate(team)]
    return ready(kind(stages.board(random.Random(seed), yours, fight, tough), RunRules(case.spends), seed * 7 + 1, planner), team, case)


def ready(f, team, case):
    """The fight, with the wounds the team brings and how it pays roar."""
    f.mine, f.keeps, f.safe, f.ahead = len(team), case.keeps, case.safe, case.ahead
    for u, who in zip(f.units, team):
        u.hp = max(1, round(u.max * who.health))
    return f


def play_run(seed, name, tough, planner=True, battle=None, shop=False, life=None):
    """tough: for each of the nine fights. With fewer, the run stops before the next one, and team says who got there.

    shop: coins buy good gear, a set at a time. The noble gets the first, and what the dead held goes to the next in line.
    life: a past the team shares, see lives.Life, or anything else with the same methods.
    """
    play = battle or (life.battle if life else globals()["battle"])
    full = {"full": life.size} if life else {}
    luck = random.Random(seed + 1)  # apart, so a past never changes who else turns up
    r = random.Random(seed)
    team = [Fighter(r.randrange(10**9)) for _ in range(3)][: life and life.size]
    if life:
        team = life.begin(team)
    out = {"finished": False, "won": 0, "reached": 0, "ended": "free", "sizes": [], "wins": [], "lost": 0, "saved": 0, "health": [], "rests": Counter(), "team": None,
           "roar": [], "peak": [], "coins": 0}
    sets = 0
    for fight in range(1, len(tough) + 1):
        out["reached"] = fight
        while shop and fight in PRICE and out["coins"] >= PRICE[fight] and sets < FULL:
            out["coins"] -= PRICE[fight]
            sets += 1
        team = [replace(f, bought=i < sets) for i, f in enumerate(team)]
        out["sizes"].append(len(team))
        out["health"].append(mean(f.health for f in team))
        f = play(team, fight, CASES[name], tough[fight - 1], r.randrange(10**9), planner)
        q = f.play()
        won, left = q["win"], f.standing()
        out["peak"].append(q.get("peak", 0))
        out["lost"] += left[1:].count(None)
        out["saved"] += sum(h == 0 for h in left)
        out["wins"].append(bool(won and left[0] is not None))
        if left[0] is None:
            out["ended"] = "the noble died"
            return out
        out["won"] += won
        if won:
            out["roar"].append(q.get("roar", 0))
            out["coins"] += (PURSE[(fight - 1) // 3] + q.get("roar", 0) * q.get("ticket", 1)) * (fight < 9)  # the last one pays in freedom
        team = settle(team, left)
        if life:
            team = life.study(team, fight, luck)
        if fight == 9:
            out["finished"] = bool(won)
            out["ended"] = "free" if won else "lost the last fight"
        elif won:
            team = road(team, fight, r, out["sizes"][-1], **full)
            team, did = rest(team, fight, r, **full)
            out["rests"][did] += 1
            if life:
                team = life.mark(team, luck)
    out["team"] = team
    return out


# Tables

def _run(job):
    return play_run(*job)


def play(pool, name, n, tough=TOUGH, planner=True, first=0, shop=False):
    return pool.map(_run, [(first + i, name, tough, planner, None, shop) for i in range(n)], chunksize=1)


def _arrive(job):
    return play_run(*job[:1], "typical", *job[1:3], life=job[3])["team"]


def arrivals(jobs, fight, planner=True, map=map, life=None):
    """The typical teams that reach this fight, as they are then. jobs: (seed, how tough each fight before it was)."""
    return [team for team in map(_arrive, [(seed, tuple(tough[: fight - 1]), planner, life) for seed, tough in jobs]) if team]


def _wins(job):
    team, fight, tough, seed, life = job
    f = (life.battle if life else battle)(team, fight, CASES["typical"], tough, seed, True)
    return bool(f.play()["win"] and f.standing()[0] is not None)


def tune(pool, fight, target, tough, n=240, life=None):
    """How tough this fight must be for the typical teams that reach it to win this often. tough: the fights before it."""
    jobs = [(50_000 + i, tough) for i in range(n)]
    teams = arrivals(jobs, fight, map=lambda f, xs: pool.map(f, xs, chunksize=1), life=life)
    low, high = .3, 2.5
    seen = {}
    for _ in range(7):
        middle = round((low + high) / 2, 2)
        seen[middle] = mean(pool.map(_wins, [(team, fight, middle, 60_000 + i, life) for i, team in enumerate(teams)], chunksize=2))
        low, high = (middle, high) if seen[middle] > target else (low, middle)
    best = min(reversed(seen), key=lambda t: abs(seen[t] - target))  # the last tried is the closest, if several do as well
    return best, seen[best], len(teams)


def print_builds(pool, names, n, tough, planner, shop=False):
    print(f"{'':16}{'finished':>12}{'noble died':>12}{'lost the last':>15}{'fights won':>12}{'lost':>7}{'saved':>7}   rests, and wins of each fight reached")
    for name in names:
        rows = play(pool, name, n, tough, planner, shop=shop)
        done = mean(q["finished"] for q in rows)
        rests = sum((q["rests"] for q in rows), Counter())
        each = [[q["wins"][i] for q in rows if len(q["wins"]) > i] for i in range(9)]
        print(f"{name:16}{f'{done:.0%} ±{196 * sqrt(done * (1 - done) / n):.0f}':>12}{mean(q['ended'] == 'the noble died' for q in rows):12.0%}"
              f"{mean(q['ended'] == 'lost the last fight' for q in rows):15.0%}{mean(q['won'] for q in rows):12.1f}{mean(q['lost'] for q in rows):7.1f}{mean(q['saved'] for q in rows):7.1f}   "
              + ", ".join(f"{what} {rests[what] / n:.1f}" for what in ("recruit", "patch up", "train"))
              + " | " + " ".join(f"{mean(w):.0%}" if w else "-" for w in each), flush=True)
        left, tops = [r for q in rows for r in q["roar"]] or [0], [p for q in rows for p in q["peak"]]
        print(f"{'':16}roar left after a win {mean(left):.1f}, at 5 or more {mean(r >= 5 for r in left):.0%}. Fights where it reached "
              + ", ".join(f"{k}: {mean(p >= k for p in tops):.0%}" for k in (6, 7, 8)) + f". Coins at the end {mean(q['coins'] for q in rows):.0f}", flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description="Play whole runs of nine fights and count how many finish.")
    cli.add_argument("runs", nargs="?", type=fights, default=200, help="for each build")
    cli.add_argument("--case", choices=CASES, nargs="+", default=list(CASES))
    cli.add_argument("--scale", type=float, default=1, help="every rival this much tougher")
    cli.add_argument("--shop", action="store_true", help="coins buy good gear before fights 3, 6 and 9")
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
            print_builds(pool, args.case, args.runs, tuple(t * args.scale for t in TOUGH), not args.simple, args.shop)
