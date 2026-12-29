"""Dirty Tricks: is each trickster worth a place on the team? Run: python3 tricks.py --help

A port of the playable copy: no luck, no misses and no hitting back, so it has its own engine. Your side
searches for a good turn by playing it out through the rivals' reply. Rivals walk the shortest road, as there.
"""

import argparse
import random
from collections import Counter
from itertools import product
from multiprocessing import Pool
from statistics import mean

from fight import fights, versus
from record import health, print_details

W, H = 8, 7
MAX_TURNS = 15
PILLARS = {(3, 1), (4, 5), (0, 0), (7, 0), (0, 6), (7, 6)}


def at(x, y):
    return y * W + x


def _open(x, y):
    return 0 <= x < W and 0 <= y < H and (x, y) not in PILLARS


TILES = [at(x, y) for y in range(H) for x in range(W) if _open(x, y)]
NEXT = {
    at(x, y): [at(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if _open(x + a, y + b)]
    for y in range(H) for x in range(W)
}
GAP = [[abs(p % W - q % W) + abs(p // W - q // W) for q in range(W * H)] for p in range(W * H)]
NEAR = {p: [q for q in TILES if GAP[p][q] < 4] for p in TILES}

#         health power move. plain is an ordinary fighter: the mockup's rival spear.
ROLES = {"bruiser": (28, 10, 4), "plain": (24, 10, 4), "trapper": (20, 5, 5), "enchanter": (18, 4, 4), "hexer": (18, 4, 4)}
RIVALS = {"lance": (24, 10, 4), "axe": (30, 13, 3), "captain": (28, 12, 4), "bow": (18, 9, 3)}
KIT = {"trapper": ("snare", "spikes"), "enchanter": ("fire", "frost", "spark"), "hexer": ("crack", "blind", "lure")}
TROUBLE = {"fire": "burning", "frost": "frozen", "spark": "shocked", "crack": "cracked", "blind": "blinded", "lure": "lured"}


class Rules:
    """The numbers of the set, and the changes to try."""

    def __init__(self, undo=14, crack=5, burn=5, spark=5, snare=3, spikes=9, traps=3, hits=2, **changes):
        self.undo, self.crack, self.burn, self.spark = undo, crack, burn, spark
        self.snare, self.spikes, self.traps, self.hits = snare, spikes, traps, hits
        self.edge = changes.pop("edge", 0)  # an enchanted weapon also hits this much harder
        self.share = changes.pop("share", False)  # an enchantment also lands on friends beside the one you pick
        assert not changes, changes


class Unit:
    __slots__ = "role hp power move pos foe max ench left by guard tr glory downs dealt".split()

    def __init__(u, role, hp, power, move, pos, foe):
        u.role, u.hp, u.power, u.move, u.pos, u.foe, u.max = role, hp, power, move, pos, foe, hp
        u.ench, u.left, u.by, u.guard, u.tr, u.glory = None, 0, None, False, {}, 0
        u.downs = u.dealt = 0  # glory also counts damage prevented

    def copy(u):
        c = Unit.__new__(Unit)
        c.role, c.hp, c.power, c.move, c.pos, c.foe, c.max = u.role, u.hp, u.power, u.move, u.pos, u.foe, u.max
        c.ench, c.left, c.by, c.guard, c.glory = u.ench, u.left, u.by, u.guard, u.glory
        c.tr, c.downs, c.dealt = u.tr.copy(), u.downs, u.dealt
        return c


class State:
    """units: yours, then theirs. traps: (tile, snare or spikes, enchantment, trapper, enchanter)."""

    def __init__(s, units, rules):
        s.units, s.rules = units, rules
        s.roar, s.turn, s.lost, s.traps = 3, 1, 0, []
        s.used = []  # every trick your side has done, by name
        s.fell = []  # as in record.py

    def copy(s):
        c = State.__new__(State)
        c.units, c.rules = [u.copy() for u in s.units], s.rules
        c.roar, c.turn, c.lost, c.traps = s.roar, s.turn, s.lost, s.traps[:]
        c.used, c.fell = s.used[:], s.fell[:]
        return c

    def live(s, foe):
        return [u for u in s.units if u.hp > 0 and u.foe == foe]

    def over(s):
        return not s.live(True) or not s.live(False)

    def cheer(s, n):
        s.roar = max(0, min(10, s.roar + n))

    def enchant(s, friend, k, by):
        friend.ench, friend.left, friend.by = k, s.rules.hits, by

    def act(s, i, k, to=None):
        """Fighter i does k to a unit or a tile. The caller checks reach."""
        a, r = s.units[i], s.rules
        s.used.append(k + " on a trap" if k in KIT["enchanter"] and not isinstance(to, Unit) else k)
        if k == "brace":
            a.guard = True
        elif k == "hit":
            harm(s, i, to, a.power + (r.edge if a.left else 0))
            if a.left:
                k, by = a.ench, a.by
                a.left -= 1
                if not a.left:
                    a.ench = None
                if to.hp > 0 or k == "spark":
                    element(s, by, to, k)
        elif k in ("snare", "spikes"):
            s.traps.append((to, k, None, i, None))
        elif k in ("crack", "blind", "lure"):
            trouble(s, i, to, TROUBLE[k])
        elif isinstance(to, Unit):
            for f in s.live(False) if r.share else (to,):
                if GAP[f.pos][to.pos] < 2:
                    s.enchant(f, k, i)
        else:
            s.traps = [(*t[:2], k, t[3], i) if t[0] == to else t for t in s.traps]


def harm(s, by, b, d):
    if b.hp < 1:
        return
    if "cracked" in b.tr:
        extra = s.rules.crack
        s.units[b.tr["cracked"][0]].glory += min(extra, b.hp)
        s.units[b.tr["cracked"][0]].dealt += min(extra, b.hp)
        d += extra
        s.units[by].glory += max(0, min(d, b.hp) - extra)
        s.units[by].dealt += max(0, min(d, b.hp) - extra)
    else:
        s.units[by].glory += min(d, b.hp)
        s.units[by].dealt += min(d, b.hp)
    b.hp = max(0, b.hp - d)
    if b.hp < 1:
        b.tr = {}
        s.cheer(1)
        s.units[by].downs += 1


def trouble(s, by, b, k):
    if b.hp < 1:
        return
    b.tr[k] = (by, 2)
    if len(b.tr) > 2:
        team = {q[0] for q in b.tr.values()}
        b.tr = {}
        d = min(s.rules.undo, b.hp)
        b.hp -= d
        for n, i in enumerate(sorted(team)):
            s.units[i].glory += int(d / len(team) + 0.5)
            s.units[i].dealt += d // len(team) + (n < d % len(team))
        s.cheer(2)
        if b.hp < 1:
            s.cheer(1)
            s.units[by].downs += 1


def element(s, by, b, k):
    trouble(s, by, b, TROUBLE[k])
    if k == "spark":
        close = [f for f in s.live(True) if f is not b and GAP[f.pos][b.pos] < 3]
        if close:
            f = min(close, key=lambda f: (GAP[f.pos][b.pos], f.hp))
            harm(s, by, f, s.rules.spark)
            trouble(s, by, f, "shocked")


def reach(s, u, move):
    """{tile: (steps, tile before)}, nearest first, and the tiles others stand on."""
    taken = {o.pos: o.foe for o in s.units if o.hp > 0 and o is not u}
    seen, edge, n = {u.pos: (0, None)}, [u.pos], 0
    while edge and n < move:
        n += 1
        after = []
        for p in edge:
            for q in NEXT[p]:
                if q not in seen and taken.get(q, u.foe) == u.foe:
                    seen[q] = (n, p)
                    after.append(q)
        edge = after
    return seen, taken


def stops(s, u):
    seen, taken = reach(s, u, u.move)
    return [p for p in seen if p not in taken]


def road(s, r):
    """The tiles a rival means to walk, its own first, and whom it will hit."""
    foes, want = s.live(False), 2 if r.role == "bow" else 1
    if "lured" in r.tr and s.units[r.tr["lured"][0]].hp > 0:
        foes = [s.units[r.tr["lured"][0]]]
    if "frozen" in r.tr:
        return [r.pos], next((p for p in foes if GAP[p.pos][r.pos] == want), None)
    seen, taken = reach(s, r, 30)
    best = None
    for p in foes:
        gap = GAP[p.pos]
        for q, (n, _) in seen.items():
            if gap[q] == want and q not in taken and (best is None or n * 100 + p.hp < best[0]):
                best = (n * 100 + p.hp, q, p)
    if best:
        end = best[1]
    else:
        gap = GAP[min(foes, key=lambda p: GAP[p.pos][r.pos]).pos]
        end = min((q for q in seen if q not in taken), key=lambda q: gap[q])
    path = []
    while end is not None:
        path.append(end)
        end = seen[end][1]
    path.reverse()
    cut = path[: r.move + 1]
    while len(cut) > 1 and cut[-1] in taken:
        cut.pop()
    return cut, best[2] if best and len(cut) == len(path) else None


def spring(s, r, t):
    tile, k, ench, by, enchanter = t
    s.traps.remove(t)
    s.cheer(1)
    harm(s, by, r, s.rules.snare if k == "snare" else s.rules.spikes)
    near = [r] + [f for f in s.live(True) if f is not r and GAP[f.pos][r.pos] == 1] if ench else []
    if k == "snare":
        trouble(s, by, r, "held")
    for f in near:
        element(s, enchanter, f, ench)
    return k == "snare"


def rivals(s):
    """The rivals' whole turn, and the start of your next one."""
    stuck = set()
    for r in s.units:
        if not r.foe or r.hp < 1 or s.over():
            continue
        r.tr.pop("held", None)
        if "burning" in r.tr:
            harm(s, r.tr["burning"][0], r, s.rules.burn)
            if r.hp < 1:
                continue
        path, target = road(s, r)
        stop = False
        for p in path[1:]:
            r.pos = p
            t = next((t for t in s.traps if t[0] == p), None)
            if t and (spring(s, r, t) or r.hp < 1 or "frozen" in r.tr):
                stop = True
                break
        if stop or r.hp < 1:
            continue
        if "frozen" in r.tr:
            stuck.add(id(r))
        if target and GAP[target.pos][r.pos] == (2 if r.role == "bow" else 1):
            d = r.power
            if "blinded" in r.tr:
                d = (d + 1) // 2
                s.units[r.tr["blinded"][0]].glory += r.power - d
            if target.guard:
                d = (d + 1) // 2
            target.hp = max(0, target.hp - d)
            if target.hp < 1:
                s.fell.append({"place": s.units.index(target), "weapon": target.role, "turn": s.turn})
                s.lost += s.roar < 5
    if s.over():
        return
    for r in s.live(True):
        r.tr = {
            k: (by, t - (k != "held")) for k, (by, t) in r.tr.items()
            if k == "held" or (t > 1 and not (k == "frozen" and id(r) in stuck))
        }
    s.turn += 1
    s.cheer(-1)
    for u in s.units:
        u.guard = False


def worth(s, later):
    """How good things look for your side. later: how much unfinished business counts, such as set traps."""
    score = 0.4 * s.roar - 10 * s.lost
    for u in s.units:
        if u.hp > 0:
            score += (10 + u.hp * 0.4) * (-1 if u.foe else 1) + later * (len(u.tr) + 1.5 * u.left)
    return score + later * 1.5 * len(s.traps) + 60 * ((not s.live(True)) - (not s.live(False)))


def _choice(s, i, r, roads):
    """A random but sensible thing for fighter i to do: (tile, trick, its target, whom to hit)."""
    u = s.units[i]
    tiles = stops(s, u)
    foes = s.live(True)
    beside = [p for p in tiles if any(GAP[p][f.pos] == 1 for f in foes)]
    tile = r.choice(beside if beside and r.random() < 0.7 else tiles)
    trick = to = None
    if u.role in KIT and r.random() < 0.95:
        trick = r.choice(KIT[u.role])
        if u.role == "trapper":
            likely = [p for p in roads if GAP[p][tile] < 4]
            to = r.choice(likely if likely and r.random() < 0.85 else NEAR[tile])
        elif u.role == "hexer":
            to = s.units.index(r.choice(foes))
        else:
            to = r.choice([j for j, f in enumerate(s.units) if f.hp > 0 and not f.foe] + ["trap"] * 2)
    hit = [s.units.index(f) for f in foes if GAP[tile][f.pos] == 1]
    return tile, trick, to, r.choice(hit) if hit else None


def _do(s, i, choice):
    """Carry out a choice, leaving out whatever other fighters' moves have made impossible."""
    u, (tile, k, to, target) = s.units[i], choice
    if tile != u.pos and tile in stops(s, u):
        u.pos = tile
    if k in ("snare", "spikes"):
        busy = any(f.hp > 0 and f.pos == to for f in s.units) or any(t[0] == to for t in s.traps)
        if len(s.traps) < s.rules.traps and not busy and GAP[u.pos][to] < 4:
            s.act(i, k, to)
    elif to == "trap":
        close = [t[0] for t in s.traps if GAP[t[0]][u.pos] < 4]
        if close:
            s.act(i, k, close[-1])
    elif k and s.units[to].hp > 0 and GAP[s.units[to].pos][u.pos] < 4:
        s.act(i, k, s.units[to])
    foe = target is not None and s.units[target]
    if not foe or foe.hp < 1 or GAP[foe.pos][u.pos] != 1:
        close = [f for f in s.live(True) if GAP[f.pos][u.pos] == 1]
        foe = min(close, key=lambda f: f.hp) if close else None
    s.act(i, "hit", foe) if foe else s.act(i, "brace")


def think(s, r, looks, later):
    """Look for a good turn: some random plans, then small changes to the best one. Returns the state after it."""
    mine = [i for i, u in enumerate(s.units) if u.hp > 0 and not u.foe]
    roads = sorted({p for f in s.live(True) for p in road(s, f)[0][1:]})
    best = None
    for n in range(looks):
        if best is None or n < looks // 4:
            order = r.sample(mine, len(mine))
            plan = {i: _choice(s, i, r, roads) for i in mine}
        else:
            order, plan = best[1][:], dict(best[2])
            for i in r.sample(mine, min(len(mine), r.choice((1, 1, 2)))):
                plan[i] = _choice(s, i, r, roads)
            if r.random() < 0.4:
                r.shuffle(order)
        c = s.copy()
        for i in order:
            if not c.live(True):
                break
            _do(c, i, plan[i])
        if not c.over():
            rivals(c)
        score = worth(c, later)
        if best is None or score >= best[0]:
            best = (score, order, plan, c)
    return best[3]


def matchup(seed, team, tough=1):
    """Four random rivals and four tiles for your team. The first of the team is always there."""
    r = random.Random(seed)
    kinds = [r.choice(list(RIVALS)) for _ in range(4)]
    if kinds.count("bow") > 2:
        kinds[0] = "lance"
    foes = [[round(v * tough) + r.randint(-1, 1) for v in RIVALS[k][:2]] + [RIVALS[k][2]] for k in kinds]
    spots = [[p for p in TILES if p % W in cols] for cols in ((0, 1, 2), (5, 6, 7))]
    mine, theirs = r.sample(spots[0], 4), r.sample(spots[1], 4)
    return [Unit(k, *ROLES[k], p, False) for k, p in zip(team, mine)] + [
        Unit(k, *f, p, True) for k, f, p in zip(kinds, foes, theirs)
    ]


def play(units, rules, seed, looks=200, later=1):
    s, r = State(units, rules), random.Random(seed)
    while not s.over() and s.turn <= MAX_TURNS:
        s = think(s, r, looks, later)
    mine = [u for u in s.units if not u.foe]
    return {
        "win": not s.live(True), "lost": s.lost, "turns": s.turn, "roar": s.roar,
        "unfinished": int(not s.over()),
        "left": sum(u.hp for u in mine) - sum(u.hp for u in s.units if u.foe),
        "clean": int(not s.live(True) and not s.lost), "health": health(mine), "fell": s.fell, "other damage": 0,
        "team": [{"weapon": u.role, "damage": u.dealt, "downs": u.downs} for u in mine], "moves": dict(Counter(s.used)),
        "used": s.used,
        "glory": {u.role: u.glory for u in mine},
    }


def _play(job):
    seed, team, rules, tough, looks = job
    return play(matchup(seed, team, tough), rules, seed, looks)


def show_team(pool, team, rules, n, tough, looks, base=None, details=False):
    """Prints a row and returns who won. base: who won with another team, in the same fights, to compare with."""
    results = pool.map(_play, [(i, team, rules, tough, looks) for i in range(n)], chunksize=1)
    glory = ", ".join(f"{role} {mean(q['glory'][role] for q in results):.0f}" for role in results[0]["glory"])
    wins = [q["win"] for q in results]
    print(
        f"{' + '.join(team):44}{versus(wins, base or wins):>16}{mean(q['lost'] for q in results):10.2f}"
        f"{mean(q['turns'] for q in results):8.1f}{mean(q['unfinished'] for q in results):12.0%}{mean(q['clean'] for q in results):11.0%}{mean(q['health'] for q in results):12.0f}%   {glory}", flush=True,
    )
    if details:
        print_details(" + ".join(team), results)
    return wins


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description="Swap each trickster for a plain fighter, in every combination.")
    cli.add_argument("fights", nargs="?", type=fights, default=40)
    cli.add_argument("--tough", type=float, default=1.4, help="rivals' health and power are multiplied by this")
    cli.add_argument("--looks", type=int, default=500, help="turns your side tries before picking one. 60 plays carelessly")
    cli.add_argument("--edge", type=int, default=0, help="extra damage from an enchanted weapon")
    cli.add_argument("--hits", type=int, default=2, help="how many hits an enchantment lasts")
    cli.add_argument("--share", action="store_true", help="enchantments also land on friends beside the one picked")
    cli.add_argument("--details", action="store_true", help="also who fell and when, damage and downs per fighter, and moves used")
    args = cli.parse_args()
    rules = Rules(edge=args.edge, hits=args.hits, share=args.share)
    print("won: in brackets, against three plain fighters in the same fights\n")
    print(f"{'':44}{'won':>16}{'lost':>10}{'turns':>8}{'unfinished':>12}{'clean win':>11}{'health left':>13}   glory")
    base = None
    with Pool() as pool:
        for chosen in product((False, True), repeat=3):
            team = ("bruiser",) + tuple(t if on else "plain" for on, t in zip(chosen, KIT))
            wins = show_team(pool, team, rules, args.fights, args.tough, args.looks, base, args.details)
            base = base or wins
