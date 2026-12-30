"""The five bosses of the big fights: can a typical team, a lone Warlord and a poorly built team beat each? Run: python3 bosses.py --help

The rules are docs/arena/BOSSES.md. Teams are those that really reach the fight in a run, with their wounds, with steel as the floor and
no weapon mastery. The yardstick is the ordinary big fight, by the same teams. Guesses and readings are marked *.

Left out: the arenas with their moving parts, gifts at 8 roar, finishing or sparing a captain, beast powers other than flying, the
Beastmaster, and the Old Champion's class powers, because the engine gives those to your side only. Their stats and weapon are real,
but their team is any four or five. Between two pairs of beasts your side can't move or heal, and roar drains by 2 a turn.
"""

import argparse
import json
import pathlib
import random
from multiprocessing import Pool
from statistics import mean
from typing import NamedTuple

import lives
import mastery
import runs
import stages
from beasts import BEASTS, GAINS
from chants import change
from classes import CAPTAIN, gap
from fight import BEATS, H, PILLARS, W, Crits, fights
from mastery import Drill, show
from pasts import BARE
from warlord import KINDS, pick

WHERE = {3: ("Beast Pit", "Collector"), 6: ("Collector", "Twins", "Favorite"), 9: ("Twins", "Favorite", "Old Champion")}
GRIP, MOST = {3: 1, 6: 2}, 5  # damage each weapon gives the Collector, and how many they hold
GATES = {0: ((6, 2), (6, 4)), 1: ((7, 2), (7, 4)), 2: ((3, 0), (3, 6))}  # * where each pair of beasts comes from, on this small board
DROPS = {"as written": (2, 1), "sooner": (1, 1), "two a turn": (2, 2), "sooner, two a turn": (1, 2)}  # the first of five turns with weapons, and how many each
CLAWS = 8  # * as strong as steel
DROP = 4  # * what your side thinks a weapon in the Collector's hands is worth to deny, where a healthy fighter is worth 20
# How tough each boss must be to be as hard as the ordinary big fight for typical teams. From --even-out,
# with 150 teams. The Old Champion isn't tuned
TOUGH = {
    ("Beast Pit", 3): 1.17,
    ("Collector", 3): 1.48,
    ("Collector", 6): 1.77,
    ("Twins", 6): 1.55,
    ("Favorite", 6): 1.71,
    ("Twins", 9): 1.46,
    ("Favorite", 9): 1.6,
}

GRAZES, MISSES = TOUGH, {
    ("Beast Pit", 3): 1.18,
    ("Collector", 3): 1.55,
    ("Collector", 6): 1.73,
    ("Twins", 6): 1.54,
    ("Favorite", 6): 1.65,
    ("Twins", 9): 1.52,
    ("Favorite", 9): 1.63,
}  # the same for hits that can miss


def use(rule):
    """Play by this rule from now on, against rivals tuned for it. A pool needs this as its initializer."""
    global TOUGH
    mastery.use(rule)
    TOUGH = GRAZES if rule == "grazes" else MISSES


def beside(s, x, y):
    """The free tiles closest to this one, itself first."""
    taken = {(u.x, u.y) for u in s.units if u.hp > 0} | PILLARS
    return sorted(((a, b) for a in range(W) for b in range(H) if (a, b) not in taken), key=lambda p: abs(p[0] - x) + abs(p[1] - y))


class BossFight(runs.RunFight):
    """What the bosses need from any fight. State is replaced, never changed, because planning copies fights."""

    hide = 0  # turns your side only keeps away
    begun = 0
    fallen = frozenset()  # the places of rivals and teammates seen to fall
    sand = ()  # loose weapons: (x, y, whatever says which)

    def dawn(s):
        """The start of your turn."""

    def side(s, foe):
        if not foe and s.begun != s.turn:
            s.begun = s.turn
            s.dawn()
        if not foe and s.turn <= s.hide:
            for u in s.live(False):
                foes = s.live(True)
                far = max(s.reach(u), key=lambda p: min((abs(p[0] - f.x) + abs(p[1] - f.y) for f in foes), default=0))
                s.go(u, (0, *far, None), *(("stay",) if not u.foe else ()))
            return
        super().side(foe)

    def look(s):
        """Notice who fell since the last look."""
        for i, u in enumerate(s.units):
            if u.hp <= 0 and i not in s.fallen:
                s.fallen |= {i}
                s.fell(i, u)

    def fell(s, i, u):
        pass

    def blow(s, a, b, reply):
        out = super().blow(a, b, reply)
        s.look()
        return out

    def harm(s, b, d, by=None):
        super().harm(b, d, by)
        s.look()

    def take(s, u):
        """u ends a move here."""

    def act(s, u, move, trick=None):
        super().act(u, move, trick)
        if u.hp > 0:
            s.take(u)

    def loose(s, x, y):
        return [w for w in s.sand if w[:2] == (x, y)]

    def pull(s, u, x, y):
        return super().pull(u, x, y) + (0 if u.foe or s.careless else s.dear * bool(s.loose(x, y)))

    dear = DROP  # what your side thinks a weapon is worth to deny, more if it counts for more
    careless = False  # does your side ignore loose weapons?


class Collector(BossFight):
    grip = 2
    prize = 0  # roar for each weapon your side takes
    held = ()  # what they picked up, the newest last
    mark = None  # where the next ones land
    first, each = DROPS["as written"]
    boss = property(lambda s: s.units[s.mine])

    def place(s, but=()):
        """* A random free tile nearer to one of yours, or nearer to the Collector."""
        boss, mine = s.boss, s.live(False)
        free = [p for p in beside(s, 0, 0) if p not in but]
        near = lambda p: (min(abs(p[0] - u.x) + abs(p[1] - u.y) for u in mine) - abs(p[0] - boss.x) - abs(p[1] - boss.y)) if mine else 0
        fit = [p for p in free if (near(p) < 0) == (s.roar >= 5) and near(p)]
        return s.rnd.choice(fit or free)

    def dawn(s):
        if s.boss.hp <= 0:
            s.mark = None
            return
        if s.turn == s.first == 1:
            s.mark = s.places()
        for p in s.mark or ():
            s.sand += ((*p, s.rnd.choice(("sword", "axe", "lance"))),)
        s.mark = s.places() if s.first - 1 <= s.turn < s.first + 4 else None

    def places(s):
        out = ()
        for _ in range(s.each):
            out += (s.place((*out, *(w[:2] for w in s.sand)) if s.each > 1 or s.first < 2 else ()),)
        return out

    def tiles(s, u):
        tiles = super().tiles(u)
        if u.foe and u is s.boss and len(s.held) < MOST:
            there = [p for p in tiles if s.loose(*p)]
            if there:
                return [min(there, key=lambda p: abs(p[0] - u.x) + abs(p[1] - u.y))]
        return tiles

    def take(s, u):
        here = s.loose(u.x, u.y)
        if not here or u.foe and u is not s.boss:
            return
        if u.foe:
            here = here[: MOST - len(s.held)]
            s.held += tuple(w[2] for w in here)
            u.pow += s.grip * len(here)
        else:
            s.cheer(s.prize * len(here))
        name = "grabbed" if u.foe else "taken"
        s.notes[name] = s.notes.get(name, 0) + len(here)
        s.sand = tuple(w for w in s.sand if w not in here)

    def fell(s, i, u):
        if u.k != "fists" and not u.raised:
            s.sand += ((u.x, u.y, "bow" if u.k.endswith("bow") else u.k),)

    def beats(s, a, b):
        if a.foe and a is s.boss:
            return BEATS.get(a.k) == b.k or any(BEATS.get(k) == b.k for k in s.held)
        if b.foe and b is s.boss:
            return BEATS.get(a.k) == b.k and all(BEATS.get(a.k) == k for k in s.held)
        return super().beats(a, b)

    def blow(s, a, b, reply):
        if a.foe and not reply:
            s.take(a)
        hurt, crit = super().blow(a, b, reply)
        if crit and b.foe and b is s.boss and b.hp > 0 and s.held:
            s.sand += ((*beside(s, b.x, b.y)[0], s.held[-1]),)
            s.held = s.held[:-1]
            b.pow -= s.grip
        return hurt, crit

    def worth(s):
        return super().worth() - (0 if s.careless else s.dear * len(s.held))


class BeastPit(BossFight):
    waiting = ()  # pairs still behind the gates

    def dawn(s):
        if s.waiting and s.turn >= 7 - 2 * len(s.waiting):  # turns 3 and 5
            pair, s.waiting = s.waiting[0], s.waiting[1:]
            s.units = list(s.units)
            for one, gate in zip(pair, GATES[2 - len(s.waiting)]):
                x, y = beside(s, *gate)[0]
                s.units.append(s.unit(*one[:6], True, x, y, *one[6:]))
                if s.record:
                    s.record.last.append(one[1])
                    s.record.foes.append(True)

    def over(s):
        return super().over() and not (s.waiting and s.live(False))

    def worth(s):
        return super().worth() - 30 * bool(s.waiting and not s.live(True))


class Twins(BossFight):
    known = frozenset()  # those who have been down before
    pair = property(lambda s: (s.mine, s.mine + 1))

    def pays(s, b):
        return int(s.units.index(b) not in s.known)

    def corpse(s, f):
        return s.units.index(f) not in s.pair  # * the rules don't say, and it would end the fight early

    def fell(s, i, u):
        s.known |= {i}
        if i in s.pair and u.k != "fists":
            s.sand += ((*beside(s, u.x, u.y)[u.hp <= 0 and beside(s, u.x, u.y)[0] == (u.x, u.y)], i),)

    def take(s, u):
        if not u.foe:
            took = s.loose(u.x, u.y)
            s.sand = tuple(w for w in s.sand if w not in took)
            s.notes["taken"] = s.notes.get("taken", 0) + len(took)

    def dawn(s):
        for i in s.pair:
            if i >= len(s.units):
                continue
            u = s.units[i]
            if u.hp > 0:
                continue
            u.x, u.y = beside(s, u.x, u.y)[0]
            u.hp, u.off, u.br, u.tr, u.ember = u.max, False, False, {}, 0
            if u.k != "fists" and not any(w[2] == i for w in s.sand):
                u.k, u.pow, u.bare = "fists", max(0, u.pow - BARE), True
            s.sand = tuple(w for w in s.sand if w[2] != i)
            s.fallen -= {i}
            s.notes["rises"] = s.notes.get("rises", 0) + 1
            if s.record:
                s.record.last[i] = u.hp

    def worth(s):
        """One down is worth nothing by itself, except for the weapon you can take."""
        down = [s.units[i] for i in s.pair if i < len(s.units) and s.units[i].hp <= 0]
        return super().worth() - 20 * (len(down) == 1)


class Favorite(BossFight):
    meter = 3
    twice = False  # is there another go to come this turn?

    def dawn(s):
        if s.turn > 1:
            s.meter += 1

    def fell(s, i, u):
        if not u.raised:
            s.meter = max(0, s.meter + (-1 if u.foe else 1))

    def blow(s, a, b, reply):
        out = super().blow(a, b, reply)
        s.meter += a.foe and out[1]
        return out

    def side(s, foe):
        if foe and s.meter >= 4 and s.units[s.mine].hp > 0:
            s.meter -= 3
            s.twice = True
        super().side(foe)
        s.twice = False

    def act(s, u, move, trick=None):
        super().act(u, move, trick)
        if s.twice and u.foe and u is s.units[s.mine]:
            s.twice = False
            if u.hp > 0:
                u.gone = False
                s.notes["double turns"] = s.notes.get("double turns", 0) + 1


class BossRules(runs.RunRules):
    def after_side(self, fight, foe):
        if not foe and fight.turn <= fight.hide:
            return
        if fight.live(True):  # between two pairs of beasts there is nobody to pay for
            super().after_side(fight, foe)


class Shared:
    """The Crowdpleaser: roar is the whole team's life and nobody has health of their own. Working numbers from the house's first simulation.

    * Berserkers, Druids and Bishops keep their usual powers, which mostly do nothing here. Nothing guards but a Shield or General.
    """

    SOLID, CRIT, COST, LIFE = 2, 3, 2, 7  # what hits and purchases cost, and what a point is worth to a planner (*)

    def encore_cost(s, u, move):
        return s.COST

    def blow(s, a, b, reply):
        if not a.foe or b.raised:
            return super().blow(a, b, reply)
        graze = s.forecast(a, a.x, a.y, b, reply)[1]
        b.hp = 10**6
        hurt, crit = super().blow(a, b, reply)
        b.hp = b.max
        cost = s.CRIT if crit else s.SOLID if hurt > graze and hurt * 5 >= b.max else 0
        if cost:
            cost -= any(gap(u, b) == 1 and u.can & {"Shield", "General"} for u in s.live(False) if u is not b)
            cost += a is s.units[s.mine] and len(getattr(s, "held", ())) >= 3
        s.roar -= cost
        s.empty()
        return hurt, crit

    def empty(s):
        if s.roar <= 0:
            s.roar, s.first_lost = 0, True
            for u in s.units:
                if not u.foe:
                    u.hp = 0

    def dawn(s):
        s.empty()
        super().dawn()

    def worth(s):
        return super().worth() + (s.LIFE - s.ahead) * s.roar


FIGHTS = {"Collector": Collector, "Beast Pit": BeastPit, "Twins": Twins, "Favorite": Favorite, "Old Champion": BossFight, "ordinary": BossFight}
CROWD = {name: type(f"Shared{kind.__name__}", (Shared, kind), {}) for name, kind in FIGHTS.items()}


# Who they are

def beast(r, kind, fight, tough):
    """* A level a fight, growing as beasts.py has it, and claws as strong as steel."""
    weapon, stats, move, growth = BEASTS[kind]
    stats = [v + (fight - 1) * g / 100 + sum(gain[i] for at, gain in GAINS.items() if fight >= at) for i, (v, g) in enumerate(zip(stats, (100, *growth)))]
    hp, pw, skl, spd, df, res = (round(v * tough) for v in stats)
    return (weapon, hp, pw + round(CLAWS * tough), df, skl, move - 1, spd, res, ("Wyvern Lord",) if kind == "Winged" else ())


def best(team):
    """The Old Champion a winning team leaves: the highest level, never the noble. * Downs over the run aren't counted."""
    return max(team[1:], key=lambda f: f.lessons, default=None)


def their_team(r, name, fight, tough, champion=None):
    """Who stands there when it begins."""
    if name == "Beast Pit":
        return [beast(r, r.choice([k for k in BEASTS if k not in ("Winged", "Horned")]), fight, tough) for _ in range(2)]
    if name == "Twins":
        return stages.rivals(r, r.sample(("sword", "axe", "lance"), 2), fight, tough, captains=2)  # * weapons that cover each other
    if name == "Collector":
        return stages.rivals(r, r.sample([k for k in KINDS if k != "heavy"], r.choice((3, 4))), fight, tough)  # * the Collector may be any of them
    theirs = stages.rivals(r, pick(r, 4 if name == "Favorite" else r.choice((4, 5))), fight, tough)
    if champion:
        u = mastery.unit(champion, 9, runs.CASES["typical"], False)
        theirs[0] = u[:8]
    return theirs


def battle(team, fight, name, tough, seed, case="thinks ahead", warlord=False, hide=0, careless=False, champion=None, planner=True, bar=None, drops="as written", grip=None, prize=0, health=1, attack=0):
    """name: a boss, or "ordinary" for the usual big fight. bar: the life a Crowdpleaser's team walks in with, instead of health.
    drops: how the Collector's weapons land, see DROPS. grip: what each adds to their damage, prize: the roar you get for taking one. health, attack: how many times their own health the Old Champion has, and how much more attack."""
    case = runs.CASES[case]._replace(ahead=runs.CASES["thinks ahead"].ahead)
    yours = [mastery.unit(f, fight, case, i == 0) for i, f in enumerate(team)]
    if bar:
        team = runs.patch_up(team)
    r = random.Random(seed)
    if name == "ordinary":
        units = stages.board(r, yours, fight, tough)
    else:
        theirs = their_team(r, name, fight, tough, champion)
        if name == "Old Champion":
            kind, hp, power, *rest = theirs[0]
            theirs[0] = (kind, round(hp * health), power + attack, *rest)
        units = stages.seat(r, yours, theirs)
    f = (CROWD if bar else FIGHTS)[name](units, BossRules(True), seed * 7 + 1, planner)
    runs.ready(f, team, case)
    if name == "Beast Pit":
        for u, (x, y) in zip(f.live(True), GATES[0]):
            u.x, u.y = x, y
        some = [k for k in BEASTS if k not in ("Winged", "Horned")]
        f.waiting = tuple(tuple(beast(r, kind, fight, tough) for kind in kinds) for kinds in ((r.choice(some), r.choice(some)), ("Winged", "Horned")))
    if bar:
        f.roar, f.crits = bar, Crits(sure_cost=Shared.COST)
    f.grip = grip or GRIP.get(fight, 2)
    f.hide, f.careless = hide, careless
    if name == "Collector":
        f.first, f.each = DROPS[drops]
        f.prize = prize
        f.dear = DROP * f.grip // GRIP.get(fight, 2) + prize * f.ahead
    return lives.crown(f, len(team), fight) if warlord else f


# The teams that reach a big fight

class Kind(NamedTuple):
    case: str = "typical"
    drill: dict = {}
    warlord: bool = False
    bar: int | None = None


TEAMS = {
    "typical": Kind(),
    "lone Warlord": Kind(drill=dict(size=1, warlord=True), warlord=True),
    "Crowdpleaser": Kind(bar=8),  # * about what that house's teams walk in with, in its own simulation. The people are a typical team's
    "poorly built": Kind("weaker powers", dict(packs=False)),  # * nothing better than steel, and a promotion behind
}


def _arrive(job):
    seed, kind, fight = job
    team = TEAMS[kind]
    drill = Drill(steps=0, **team.drill)
    return runs.play_run(seed, team.case, mastery.TOUGH[: fight - 1], life=drill)["team"]


def arrivals(pool, kind, fight, n):
    """The first n teams of this kind to reach the fight, and how many runs that took."""
    out, tried = [], 0
    while len(out) < n and tried < 40 * n:
        out += [t for t in pool.map(_arrive, [(70_000 + tried + i, kind, fight) for i in range(n)], chunksize=1) if t]
        tried += n
    return out[:n], round(min(n, len(out)) / max(1, len(out)) * tried)


def as_units(team, fight):
    """What game/tests/measure_bosses.py needs to know of a team."""
    return [mastery.unit(f, fight, runs.CASES["typical"], i == 0) for i, f in enumerate(team)]


def _champion(seed):
    out = runs.play_run(seed, "typical", mastery.TOUGH, life=Drill(steps=0))
    return best(out["team"]) if out["finished"] else None


def champions(pool, n):
    out, seed = [], 90_000
    while len(out) < n:
        out += [f for f in pool.map(_champion, range(seed, seed + 4 * n), chunksize=1) if f]
        seed += 4 * n
    return out[:n]


def _fight(job):
    team, seed, args = job
    q = battle(team, *args[:3], seed, **args[3]).play()
    return {**q, "through": bool(q["win"] and not q["first lost"])}


def play(pool, teams, fight, name, tough, champs=None, first=0, **options):
    """Each team once. The same seeds for every boss."""
    return pool.map(_fight, [(team, first + i, (fight, name, tough, {**options, **({"champion": champs[i % len(champs)]} if champs else {})})) for i, team in enumerate(teams)], chunksize=1)


def through(rows):
    return mean(q["through"] for q in rows)


def match(pool, teams, fight, name, target, n=5, **options):
    """How tough this boss must be for these teams to win this often."""
    low, high, seen = .4, 2.4, {}
    for i in range(n + 2):
        middle = round((low + high) / 2, 2)
        if middle not in seen:
            seen[middle] = through(play(pool, teams, fight, name, middle, first=500_000, **options))
        low, high = (middle, high) if seen[middle] > target else (low, middle)
    best = min(reversed(seen), key=lambda t: abs(seen[t] - target))
    return best, seen[best]


def print_match(pool, teams):
    for fight, names in WHERE.items():
        target = through(play(pool, teams["typical", fight], fight, "ordinary", mastery.TOUGH[fight - 1], first=500_000))
        print(f"fight {fight}: ordinary rivals {mastery.TOUGH[fight - 1]}, {target:.0%} won", flush=True)
        for name in names:
            if name != "Old Champion":
                tough, won = match(pool, teams["typical", fight], fight, name, target)
                print(f'    ("{name}", {fight}): {tough},  # {won:.0%}', flush=True)


COUNTS = ("grabbed", "taken", "rises", "double turns")


def print_bosses(pool, teams, champs, tough=None, **options):
    """Every boss against the ordinary big fight, by the same teams."""
    tough = tough or TOUGH
    print(f"{'':14}{'fight':>6}  {'':14}{'won':>5}{'against ordinary':>18}{'noble died':>12}{'lost':>6}{'turns':>7}   per fight")
    for (kind, fight), who in teams.items():
        base = None
        for name in ("ordinary", *WHERE[fight]):
            strength = mastery.TOUGH[fight - 1] if name in ("ordinary", "Old Champion") else tough[name, fight]
            team = TEAMS[kind]
            rows = play(pool, who, fight, name, strength, champs if name == "Old Champion" else None, case=team.case, warlord=team.warlord, bar=team.bar, **options)
            base = base or rows
            print(f"{kind:14}{fight:>6}  {name:14}{through(rows):5.0%}{show(change([q['through'] for q in rows], [q['through'] for q in base])):>18}{mean(q['first lost'] for q in rows):12.0%}"
                  f"{mean(q['lost'] for q in rows):6.1f}{mean(q['turns'] for q in rows):7.1f}   "
                  + ", ".join(f"{what} {mean(q.get(what, 0) for q in rows):.1f}" for what in COUNTS if any(what in q for q in rows)), flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description="Play each boss with the teams that really reach that fight, against the ordinary big fight.")
    cli.add_argument("teams", nargs="?", type=fights, default=200, help="of each kind for each big fight")
    cli.add_argument("--kind", choices=TEAMS, nargs="+", default=list(TEAMS))
    cli.add_argument("--fight", type=int, choices=WHERE, nargs="+", default=list(WHERE))
    cli.add_argument("--hide", type=int, default=0, help="turns your side only keeps away")
    cli.add_argument("--careless", action="store_true", help="your side ignores loose weapons")
    cli.add_argument("--drops", choices=DROPS, default="as written", help="how the Collector's weapons land")
    cli.add_argument("--grip", type=int, help="damage each weapon gives the Collector")
    cli.add_argument("--prize", type=int, default=0, help="roar for each weapon your side takes")
    cli.add_argument("--attack", type=int, default=0, help="how much more attack the Old Champion has")
    cli.add_argument("--health", type=float, default=1, help="how many times their own health the Old Champion has")
    cli.add_argument("--even-out", action="store_true", help="work out TOUGH again, for the rules as written")
    cli.add_argument("--save", type=pathlib.Path, metavar="FILE", help="only write the typical teams there, for game/tests/measure_bosses.py")
    cli.add_argument("--rule", choices=mastery.RULES, default="grazes", help="what a bad roll does")
    args = cli.parse_args()
    use(args.rule)
    with Pool(initializer=use, initargs=(args.rule,)) as pool:
        teams = {}
        for kind in ["typical"] if args.even_out else args.kind:
            for fight in WHERE if args.even_out else args.fight:
                teams[kind, fight], runs_played = arrivals(pool, kind, fight, args.teams)
                print(f"{len(teams[kind, fight])} teams, {kind}, reached fight {fight} in {runs_played} runs", flush=True)
        if args.save:
            args.save.write_text(json.dumps({fight: [as_units(team, fight) for team in who] for (kind, fight), who in teams.items() if kind == "typical"}))
        elif args.even_out:
            print_match(pool, teams)
        else:
            print_bosses(pool, teams, champions(pool, 40) if 9 in args.fight else [], hide=args.hide, careless=args.careless, drops=args.drops, grip=args.grip, prize=args.prize, health=args.health, attack=args.attack)
