"""A small arena fight simulator for comparing rules. See README.md in this folder."""

import argparse
import copy
import random
from multiprocessing import Pool
from statistics import mean, stdev

from record import Record

MAX_TURNS = 20
LOOKS = 3  # how many times the planner rolls the dice for each choice
W, H = 8, 7
PILLARS = {(3, 1), (4, 5), (0, 0), (7, 0), (0, 6), (7, 6)}
RANGE = {"bow": (2,), "magic": (1, 2)}  # everything else reaches one tile
TWICE = 4  # this much faster strikes twice
BEATS = {"sword": "axe", "axe": "lance", "lance": "sword"}
#         weapon   health power defense skill move
KINDS = [("axe", 26, 15, 5, 4, 4), ("sword", 21, 13, 4, 8, 5), ("lance", 22, 13, 5, 6, 4),
         ("bow", 17, 12, 3, 7, 4), ("lance", 28, 13, 7, 3, 3), ("sword", 18, 12, 3, 9, 6)]


class Unit:
    __slots__ = "k hp pow df skl mv foe x y spd res gone ans off br max".split()

    def __init__(s, k, hp, pw, df, skl, mv, foe, x, y, spd=0, res=0):
        s.spd, s.res = spd, res  # res stops magic, the way df stops the rest
        s.k, s.hp, s.pow, s.df, s.skl, s.mv, s.foe, s.x, s.y = k, hp, pw, df, skl, mv, foe, x, y
        s.gone, s.ans, s.off, s.br, s.max = False, True, False, False, hp


class Crits:
    """The crit rules in COMBAT.md. A fight without them plays like the stored Encore mockup, where the
    next blow on someone off balance is a sure crit for free and nobody crits by luck.

    luck: whether everyone has a chance equal to their skill, in percent. off: added on someone off balance.
    sure_cost: roar your side pays for a sure crit on them, whenever it can (None: never does).
    """

    def __init__(self, luck=True, off=30, sure_cost=3):
        self.luck, self.off, self.sure_cost = luck, off, sure_cost


HIT = {"sword": 75, "lance": 70, "axe": 65, "bow": 70, "longbow": 70, "farbow": 70, "magic": 90, "fists": 75}  # steel, Fire, and * bare hands
# How often a shown chance really hits: the game averages two rolls of 0 to 99
REAL = [sum((a + b) // 2 < shown for a in range(100) for b in range(100)) / 100 for shown in range(101)]


def lands(shown):
    return REAL[shown]


class Misses:
    """Hits can miss, by Fire Emblem's own chance (B81 in docs/DESIGN.md). Without it a bad roll is a graze for half damage.

    sure: does a hit on someone off balance, held or frozen always land, and a critical paid for?
    Left out: luck, terrain, and better hit from better weapons.
    """

    def __init__(self, sure=True):
        self.sure = sure


class Fight:
    """One fight. Every extra rule lives in the mechanic, which the fight calls at set moments.

    planner: your side plays out each choice through the rivals' reply, instead of taking the best-looking hit.
    """

    unit = Unit
    misses = None  # see Misses
    missed = False  # did the last blow miss?

    def __init__(s, units, mechanic, seed, planner=False):
        s.units = [s.unit(*u) for u in units]
        s.mechanic, s.rnd, s.planner = mechanic, random.Random(seed), planner
        s.plan_rnd = random.Random(seed + 1)  # apart, so planning never changes the real dice
        s.roar, s.turn, s.dead, s.saved = 3, 1, 0, 0
        s.attacked = False  # has your team attacked this turn?
        s.cheered = False  # has your team earned roar this turn?
        s.notes = {}  # anything a mechanic wants to count
        s.crits = None  # see Crits
        s.paid = False  # was the last blow a crit bought with roar? That earns nothing for being a crit
        s.min_damage = 1
        s.precious = 0  # what the planner thinks that fighter's life is worth, over anyone else's
        s.first_lost = False  # did the first fighter on your side die for good?
        s.record = Record.of(s.units)  # what happens, for the result. None in the copies planning makes
        mechanic.start(s)

    def live(s, foe):
        return [u for u in s.units if u.hp > 0 and u.foe == foe]

    def reach(s, u):
        occ = {(o.x, o.y): o.foe for o in s.units if o.hp > 0 and o is not u}
        seen, edge = {(u.x, u.y): True}, [(u.x, u.y)]  # a dict, so ties always break the same way
        for _ in range(u.mv):
            nxt = []
            for x, y in edge:
                for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if p in seen or p in PILLARS or not (0 <= p[0] < W and 0 <= p[1] < H) or occ.get(p, u.foe) != u.foe:
                        continue
                    seen[p] = True
                    nxt.append(p)
            edge = nxt
        return [p for p in seen if p not in occ]

    def caught(s, a, x, y, b):
        """Is b between two of its enemies, with a standing on x, y?"""
        near = {(u.x, u.y) for u in s.units if u.hp > 0 and u.foe != b.foe and u is not a} | {(x, y)}
        return ((b.x + 1, b.y) in near and (b.x - 1, b.y) in near) or ((b.x, b.y + 1) in near and (b.x, b.y - 1) in near)

    def in_range(s, k, gap):
        return gap in RANGE.get(k, (1,))

    def beats(s, a, b):
        """Does a win the weapon triangle against b?"""
        return BEATS.get(a.k) == b.k

    def full(s, a, b):
        """Damage of a plain solid hit."""
        return max(s.min_damage, a.pow - (b.res if a.k == "magic" else b.df))

    def sure(s, a, b, reply=False):
        """Would a's blow on b be a sure crit?"""
        if s.crits is None or not b.off:
            return b.off
        cost = s.crits.sure_cost
        return not a.foe and not reply and cost is not None and s.roar >= cost

    def luck(s, a, b):
        """Chance in percent that a solid hit crits, when it isn't sure to."""
        return a.skl * s.crits.luck + s.crits.off * b.off if s.crits else 0

    def times(s, a):
        """How many times its normal damage a's crit deals."""
        return 2

    def chance(s, a, b):
        """The chance to hit the game would show."""
        return max(0, min(100, HIT[a.k] + 2 * a.skl - 2 * b.spd + 15 * s.beats(a, b) - 15 * s.beats(b, a)))

    def forecast(s, a, x, y, b, reply=False):
        """Solid damage, graze damage, chance of a solid hit, and whether it knocks b off balance.

        The damage counts a sure crit, but not a lucky one.
        """
        sure = s.sure(a, b, reply)
        full = s.full(a, b)
        dmg, graze = full * s.times(a) if sure else full, (full + 1) // 2
        if s.misses:
            graze = 0
            pct = 100 if s.misses.sure and (sure or b.off or getattr(b, "still", False)) else lands(s.chance(a, b))
        else:
            pct = 100 if sure else max(20, min(100, 65 + 5 * (a.skl - b.skl)))
        if b.br:
            dmg, graze = (dmg + 1) // 2, (graze + 1) // 2
        trips = not b.off and not b.br and (s.beats(a, b) or s.caught(a, x, y, b))
        return dmg, graze, pct, trips

    def spared(s, b):
        """Would the crowd save this fighter of yours?"""
        return s.roar >= 5

    def pays(s, b):
        """Roar for downing this rival."""
        return 1

    def blow(s, a, b, reply):
        """a strikes b. Returns the damage and whether it was a crit."""
        before, sure, luck = b.hp, s.sure(a, b, reply), s.luck(a, b)
        crit = sure
        dmg, graze, pct, trips = s.forecast(a, a.x, a.y, b, reply)
        solid = s.rnd.random() * 100 < pct
        s.paid = bool(sure and s.crits)
        if s.paid:
            s.roar -= s.crits.sure_cost
        elif solid and not crit and luck and s.rnd.random() * 100 < luck:
            full = s.full(a, b)
            crit, dmg = True, full * s.times(a) // (2 if b.br else 1)
        hurt = dmg if solid else graze
        s.missed = bool(s.misses) and not solid
        if s.misses:
            name = f"{'their' if a.foe else 'your'} {'misses' if s.missed else 'hits'}"
            s.notes[name] = s.notes.get(name, 0) + 1
        b.hp -= hurt
        if s.record:
            s.record.blow(s.units.index(a), s.units.index(b), before, hurt)
            if not reply:
                s.record.struck.add(s.units.index(a))
            if not a.foe:
                for used, name in ((sure and s.crits, "sure crit"), (reply, "hit back")):
                    if used:
                        s.record.used(name)
        if s.missed:
            return 0, False
        b.br = False
        b.off = False
        if b.hp > 0 and solid and trips:
            b.off = True
        if not a.foe:
            gain = 0 if reply else int(crit and not s.paid) + (b.hp <= 0 and s.pays(b))
            s.roar = min(10, s.roar + gain)
            s.cheered |= gain > 0
        if b.hp <= 0 and not b.foe:
            if s.spared(b):
                s.saved += 1
            else:
                s.dead += 1
                s.first_lost |= b is s.units[0]
        return hurt, crit and solid

    def pull(s, u, x, y):
        """Anything that makes this tile better to stand on, for rules that need it."""
        return 0

    def options(s, u):
        """The best-looking way to hit each rival in reach, and to brace: {rival or None: move}.

        A move is a score, a tile, and whom to hit (None: brace there).
        """
        foes = s.live(not u.foe)
        top = {}
        for x, y in s.reach(u):
            d = [abs(f.x - x) + abs(f.y - y) for f in foes]
            danger = sum(g <= f.mv + RANGE.get(f.k, (1,))[-1] for g, f in zip(d, foes))
            pull = s.pull(u, x, y)
            v = -min(d) - danger * .3 + pull
            if None not in top or v > top[None][0]:
                top[None] = (v, x, y, None)
            for g, b in zip(d, foes):
                if not s.in_range(u.k, g):
                    continue
                dmg, graze, pct, trips = s.forecast(u, x, y, b)
                sure, luck = s.sure(u, b), s.luck(u, b) / 100
                blows = 2 if u.spd - b.spd >= TWICE else 1
                v = 20 + pull + blows * (pct * dmg + (100 - pct) * graze) / 100 - danger * .6
                v += (15 * pct / 100 if dmg * blows >= b.hp else 0) + (5 * pct / 100 if trips else 0) + (6 if sure else 0)
                if luck and not sure:
                    v += pct * luck * (dmg + (15 if dmg < b.hp <= dmg * 2 else 0)) / 100
                if graze < b.hp and b.ans and not b.off and s.in_range(b.k, g) and not (trips and pct > 60):
                    back = s.full(b, u)
                    v -= back * .6 + (12 if back >= u.hp else 0)
                v = round(v, 6)  # so equal moves tie, whatever order the sums were done in
                if b not in top or v > top[b][0]:
                    top[b] = (v, x, y, b)
        return top

    def best(s, u):
        return max(s.options(u).values(), key=lambda move: move[0])

    def act(s, u, move):
        _, u.x, u.y, b = move
        u.off = u.br = False
        u.gone = True
        if b is None:
            u.br = True
            return
        if not u.foe:
            s.attacked = True
        s.blow(u, b, False)
        if b.hp > 0 and b.ans and not b.off and s.in_range(b.k, abs(b.x - u.x) + abs(b.y - u.y)):
            b.ans = False
            s.blow(b, u, True)
        if u.spd - b.spd >= TWICE and u.hp > 0 and b.hp > 0:
            s.blow(u, b, False)

    def go(s, u, move, *more, name=None):
        """act, written down. name: what to call it, instead of brace, attack or help."""
        if s.record:
            s.record.look(s)
            s.record.struck.clear()
        b, mine = move[3], not u.foe
        helps = b is not None and (not b.foe or b.hp <= 0)
        s.act(u, move, *more)
        if s.record:
            if mine:  # a trick can take the place of the attack, or down its target first
                s.record.used(name or ("help" if helps else "attack" if s.units.index(u) in s.record.struck else "brace"))
            s.record.look(s, s.units.index(u))

    def side(s, foe):
        while s.live(not foe):
            ready = [u for u in s.live(foe) if not u.gone]
            if not ready:
                return
            if s.planner and not foe:
                s.go(*s.choose(ready))
                continue
            c = [(s.best(u), i, u) for i, u in enumerate(ready)]
            m, _, u = max(c, key=lambda t: (t[0][0], -t[1]))
            s.go(u, m)

    def copy(s):
        f = copy.copy(s)
        f.record = None
        f.units, f.notes = [copy.copy(u) for u in s.units], dict(s.notes)
        return f

    def worth(s):
        """How good things look for your side. Someone lost for good counts double."""
        side = lambda foe: sum(10 + 10 * u.hp / u.max for u in s.live(foe))
        return side(False) - side(True) - 10 * s.dead - s.precious * s.first_lost + 30 * ((not s.live(True)) - (not s.live(False)))

    def choose(s, ready):
        """Play every option of every ready fighter through the rivals' reply. Returns (unit, move)."""
        seeds = [s.plan_rnd.random() for _ in range(LOOKS)]
        return max(((u, move) for u in ready for move in s.options(u).values()), key=lambda choice: s.outlook(seeds, *choice))

    def outlook(s, seeds, unit, move, *more):
        """How good things look, over these dice, after this move and the rivals' reply. more: anything else act takes."""
        _, x, y, target = move
        total = 0
        for seed in seeds:
            f = s.copy()
            f.planner, f.rnd = False, random.Random(seed)
            f.act(f.units[s.units.index(unit)], (0, x, y, target and f.units[s.units.index(target)]), *more)
            for foe in (False, True):
                if not f.over():
                    f.side(foe)
                if not f.over():
                    f.mechanic.after_side(f, foe)
            total += f.worth()
        return total

    def over(s):
        return not s.live(True) or not s.live(False)

    def play(s):
        while True:
            for foe in (False, True):
                s.side(foe)
                if not s.over():
                    s.mechanic.after_side(s, foe)
                if s.over():
                    return s.result()
            if s.turn >= MAX_TURNS:
                return s.result()
            s.turn += 1
            s.roar = max(0, s.roar - 1 - (not s.attacked))
            s.attacked = s.cheered = False
            for u in s.units:
                u.gone, u.ans = False, True

    def result(s):
        won = bool(s.live(False)) and not s.live(True)
        return {"win": won, "lost": s.dead, "saved": s.saved, "turns": s.turn, "roar": s.roar, "unfinished": int(not s.over()), "first lost": int(s.first_lost), **s.notes, **(s.record.results(s) if s.record else {})}


class Mechanic:
    """The base rules with nothing added. Subclass it and override what you need.

    Keep plain values (numbers, unit positions in fight.units) on the fight or in fight.notes, never a
    unit itself: the planner plays on copies.
    """

    def start(self, fight):
        pass

    def after_side(self, fight, foe):
        """Called when a side has moved everyone and both sides still stand."""


def random_team(r, size):
    return [
        (k, hp + r.randint(-2, 2), p + r.randint(-1, 1), d + r.randint(-1, 1), s + r.randint(-1, 1), m)
        for k, hp, p, d, s, m in (r.choice(KINDS) for _ in range(size))
    ]


def random_matchup(seed, same=True, extra=0):
    """3 or 4 random fighters a side, on random tiles within reach.

    same: both sides get the same ones. extra: how many more random fighters the rivals bring.
    """
    r = random.Random(seed)
    yours = random_team(r, r.choice((3, 4)))
    theirs = (yours if same else random_team(r, len(yours))) + random_team(r, extra)
    units = []
    for foe, cols, team in ((False, (1, 2), yours), (True, (5, 6), theirs)):
        spots = [(x, y) for x in cols for y in range(H) if (x, y) not in PILLARS]
        units += [(*t, foe, x, y) for t, (x, y) in zip(team, r.sample(spots, len(team)))]
    return units


def _play_all(job):
    seed, mechanics, same, extra, planner = job
    units = random_matchup(seed, same, extra)
    return [Fight(units, m, seed * 7 + 1, planner).play() for m in mechanics]


def compare(mechanics, n, same=True, extra=0, planner=False):
    """Play n matchups once per mechanic, with the same units, tiles and dice seed.

    mechanics: {name: Mechanic}. Returns {name: [result, ...]}, in the same matchup order for each.
    """
    with Pool() as pool:
        jobs = [(i, list(mechanics.values()), same, extra, planner) for i in range(n)]
        rows = pool.map(_play_all, jobs, chunksize=20)
    return {name: [row[i] for row in rows] for i, name in enumerate(mechanics)}


def difference(results, a, b, key):
    """Average of a minus b over the same matchups, and its 95% margin."""
    d = [x[key] - y[key] for x, y in zip(results[a], results[b])]
    return mean(d), 1.96 * stdev(d) / len(d) ** 0.5


def versus(a, b):
    """The average of a, and how far that is from b over the same fights, with its 95% margin, in percent."""
    d = [x - y for x, y in zip(a, b)]
    return f"{mean(a):.0%} ({mean(d) * 100:+.0f} ±{196 * stdev(d) / len(d) ** 0.5:.0f})"


def fights(text):
    """For argparse: a margin of error needs at least two fights."""
    if not text.isdecimal() or int(text) < 2:
        raise argparse.ArgumentTypeError("give a whole number of fights, 2 or more")
    return int(text)


def print_table(results, extra=()):
    """extra: names of counters from fight.notes to average in columns of their own."""
    n = len(next(iter(results.values())))
    width = max(map(len, results)) + 2
    print(f"{n} matchups. Margin of error on a win rate: about {98 / n ** 0.5:.1f} points\n")
    print(f"{'':{width}}{'win':>7}{'lost per fight':>16}{'lost per win':>14}{'end roar':>10}{'turns':>7}{'unfinished':>12}{'clean win':>11}{'health left':>13}" + "".join(f"{e:>16}" for e in extra))
    for name, v in results.items():
        wins = [q for q in v if q["win"]]
        lost = sum(q["lost"] for q in wins) / max(1, len(wins))
        print(
            f"{name:{width}}{len(wins) / n:7.1%}{mean(q['lost'] for q in v):16.2f}{lost:14.2f}{mean(q['roar'] for q in v):10.1f}{sum(q['turns'] for q in v) / n:7.2f}{mean(q['unfinished'] for q in v):12.1%}{mean(q['clean'] for q in v):11.1%}{mean(q['health'] for q in v):12.0f}%"
            + "".join(f"{sum(q.get(e, 0) for q in v) / n:16.2f}" for e in extra)
        )


def print_flips(results, a, b):
    """How often a and b ended the same matchup differently."""
    pairs = [(x["win"], y["win"]) for x, y in zip(results[a], results[b])]
    up, down = (sum(p == q for p in pairs) / len(pairs) for q in ((True, False), (False, True)))
    print(f"{a} / {b}: loss into win {up:.1%}, win into loss {down:.1%}, same {1 - up - down:.1%}")
