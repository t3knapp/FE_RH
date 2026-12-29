"""Past Lives: does each shared past help enough, but not too much? Run: python3 pasts.py --help

Every fight is played with and without the past, by the same people against the same rivals. The Lord is a
Warlord, so a team of two or three has the Lord's bonus and a team of four does not.

Left out, because the simulator has no such thing: Scholar, Performer, what three Priests give, wounds, the
crowd's gifts, and rivals picking a weapon back up. Everything marked * is a guess no document settles.
"""

import argparse
from multiprocessing import Pool
from statistics import mean, stdev

from fight import Crits, Fight, Unit, fights, versus
from record import print_details
from warlord import EVEN, LORD, PROPOSED, Rules, matchup, survived

BARE = 4  # * attack a rival loses with their weapon

#        the Lord's weapon, then two teammates to match (none: anyone will do)
HOLDS = {"Soldier": "lance", "Sailor": "axe", "Duelist": "sword", "Thief": None, "Brawler": None, "Priest": None}

# Two pasts in one fighter, while both are shared: a third effect of their own
PAIRS = {frozenset(("Duelist", "Thief")): "Cutpurse", frozenset(("Brawler", "Priest")): "Martyr", frozenset(("Soldier", "Sailor")): "Marine"}


def gap(a, b):
    return abs(a.x - b.x) + abs(a.y - b.y)


class Person(Unit):
    """small: pasts this fighter shares with somebody. big: pasts that three share, which help the whole team."""

    __slots__ = "small big hit_by lent bare grabbed again snatch".split()

    def __init__(s, *a):
        super().__init__(*a)
        s.small = s.big = s.hit_by = frozenset()
        s.lent = s.bare = s.grabbed = False
        s.again = s.snatch = False  # a Cutpurse has struck again this turn, or is about to


class PastFight(Fight):
    """shared: {past: who shares it}, as a count from the Lord down, or as places in the team. The big bonus comes on top of the small one.
    A name from PAIRS works the same way."""

    unit = Person
    new = True  # Duelist, Thief and Priest as proposed after the first runs, not as first written

    def __init__(s, units, mechanic, seed, planner=False, shared=None):
        s.sand = ()  # loose weapons: (x, y, kind). Never changed in place, because planning copies the fight
        s.rose = False  # has the crowd's favor already put someone back on their feet?
        super().__init__(units, mechanic, seed, planner)
        yours = [u for u in s.units if not u.foe]
        for past, who in (shared or {}).items():
            who = range(who) if isinstance(who, int) else who
            for i in who:
                yours[i].small |= {past}
            if len(who) >= 3:
                for u in yours:
                    u.big |= {past}

    def hurting(s, a):
        return a.hp * 2 < a.max

    def count(s, pair):
        s.notes[pair] = s.notes.get(pair, 0) + 1

    def holds(s, a, weapon):
        """Does a's weapon count as this one? A Marine's lance and axe each count as both."""
        return a.k == weapon or "Marine" in a.small and {a.k, weapon} == {"lance", "axe"}

    def full(s, a, b):
        more = 3 * ("Brawler" in a.small and s.hurting(a))
        more += 5 * (s.new and a.grabbed)
        more += 2 * ("Soldier" in a.small and s.holds(a, "lance") and bool(b.hit_by - {s.units.index(a)}))
        return max(s.min_damage, a.pow + more - (b.res if a.k == "magic" else b.df))

    def luck(s, a, b):
        more = (20 if s.new else 10) * ("Duelist" in a.small and a.k == "sword") + 20 * a.grabbed
        more += 10 * (s.new and "Duelist" in a.big and a.k == "sword")
        return super().luck(a, b) + more + 20 * ("Brawler" in a.big and s.hurting(a))

    def spared(s, b):
        return s.roar >= 5 - ("Priest" in (b.big if s.new else b.small))

    def drop(s, b):
        if not b.bare:
            s.sand += ((b.x, b.y, b.k),)

    def splash(s, b, amount):
        """Damage to whichever rival beside b has the least health."""
        near = [f for f in s.live(True) if f is not b and gap(f, b) == 1]
        if near and amount > 0:
            f = min(near, key=lambda f: f.hp)
            f.hp -= amount
            if f.hp <= 0:
                s.drop(f)
                s.roar = min(10, s.roar + 1)
                s.cheered = True

    def blow(s, a, b, reply):
        before, saved = b.hp, s.saved
        hurt, crit = super().blow(a, b, reply)
        if s.new and s.saved > saved and "Priest" in b.small | b.big and not s.rose:
            b.hp, s.rose = max(1, b.max // 4), True
            if "Martyr" in b.small and s.in_range(b.k, 1):
                s.count("Martyr")
                for f in [f for f in s.live(True) if gap(f, b) == 1]:
                    s.blow(b, f, True)
        a.grabbed = False
        if b.hp <= 0:
            s.drop(b)
        if not a.foe:
            b.hit_by |= {s.units.index(a)}
            if s.holds(a, "axe") and not reply:
                s.splash(b, (hurt // 2 if "Sailor" in a.big else 0) + (max(0, hurt - before) if "Sailor" in a.small else 0))
            cut = "Cutpurse" in a.small
            if crit and a.k == "sword" and cut and not reply and not a.again:
                a.snatch = not b.bare
            if crit and a.k == "sword" and ("Duelist" in a.big or cut) and b.hp > 0 and not b.bare:
                s.drop(b)
                b.bare, b.k, b.pow = True, "fists", max(0, b.pow - BARE)  # fists reach one tile and are outside the triangle
        return hurt, crit

    def loose(s, u, x, y):
        """Weapons a Thief could take from this tile."""
        if u.foe or "Thief" not in u.small | u.big:
            return []
        arm = 2 if "Thief" in u.big else 0
        fits = lambda k: k == u.k or s.new
        return [w for w in s.sand if fits(w[2]) and abs(w[0] - x) + abs(w[1] - y) <= arm]

    def pull(s, u, x, y):
        return 6 if s.sand and not u.grabbed and s.loose(u, x, y) else 0

    def act(s, u, move):
        _, x, y, b = move
        if not u.grabbed:
            loose = s.loose(u, x, y)
            if loose:
                s.sand = tuple(w for w in s.sand if w is not loose[0])
                u.grabbed = True
        super().act(u, move)
        if u.snatch:
            u.snatch, u.again = False, True
            near = [f for f in s.live(True) if gap(f, u) == 1]
            if u.hp > 0 and near:
                s.sand = s.sand[:-1]  # the weapon that just came loose
                u.grabbed = True
                s.count("Cutpurse")
                s.blow(u, b if b in near else min(near, key=lambda f: f.hp), False)
        if b is not None and not u.foe:
            for a in s.live(False):
                if a is not u and s.holds(a, "lance") and "Soldier" in a.big and not a.lent and b.hp > 0 and gap(a, b) == 1:
                    a.lent = True
                    s.blow(a, b, False)

    def side(s, foe):
        if not foe:
            if not any(u.gone for u in s.units if not u.foe):  # a new turn, not the planner finishing this one
                for u in s.units:
                    u.lent = u.again = False
                    u.hit_by = frozenset()
        super().side(foe)


class Saving(Rules):
    """The same rules, but your side never spends roar, so the crowd is more often there to spare someone."""

    def start(self, fight):
        super().start(fight)
        fight.crits = Crits(sure_cost=None)

    def after_side(self, fight, foe):
        pass


def lag(bout):
    """What one class step is worth, in the order of a unit: health, attack, defense, skill and speed."""
    now, then = LORD[bout], LORD[{1: 1, 3: 1, 6: 3, 8: 6}[bout]]
    hp, pw, spd, df, skl = (a - b for a, b in zip(now, then))
    return (0, hp, pw, df, skl, 0, 0, 0, 0, spd, 0)


def _play(job):
    seed, bout, size, cases, options, new, harder, behind, save = job
    units = matchup(seed, bout, size, PROPOSED, tough=EVEN[bout] * harder, **options)
    if behind:  # the first teammate, in the cases with a big bonus, has had this many bouts less to grow
        weak = list(units)
        weak[1] = tuple(v - d if d else v for v, d in zip(units[1], lag(bout)))
    out = []
    for shared in cases:
        f = PastFight(weak if behind and shared else units, Saving() if save else Rules(), seed * 7 + 1, True, shared)
        f.new = new
        out.append(f.play())
    return out


def play(pool, bout, size, cases, n, new=True, harder=1.0, behind=False, save=False, **options):
    """The results of each case, over the same n fights."""
    return list(zip(*pool.map(_play, [(i, bout, size, cases, options, new, harder, behind, save) for i in range(n)], chunksize=2)))


def arms(names):
    """The weapon for teammates who share all of these pasts. An error if no single one lets them all work."""
    needs = list(dict.fromkeys(HOLDS[n] for n in names if HOLDS[n]))
    if len(needs) > 1 and frozenset(names) not in PAIRS:
        raise ValueError(f"nobody can hold a {' and a '.join(needs)}, so one of these pasts would do nothing")
    return needs[0] if needs else None


def weapons(names, same):
    """Options for matchup. The Lord holds the first past's weapon. The two who share a pair always hold theirs,
    since their effect is what is being measured; for a single past, same decides."""
    weapon = arms(names)
    return {"lord_kind": HOLDS[names[0]], "mates": (weapon, weapon) if weapon and (same or len(names) == 2) else ()}


def print_cases(pool, title, cases, n, sizes, new, harder, behind, save, details=False, **options):
    print(f"\n{title}")
    print(f"{'bout':>5}{'team':>5}" + "".join(f"{'+'.join(f'{k} {v if isinstance(v, int) else len(v)}' for k, v in c.items()) or 'nobody shares':>28}" for c in cases))
    total = {}
    for size in sizes:
        fit = [c for c in cases if all((v if isinstance(v, int) else max(v) + 1) <= size for v in c.values())]
        for bout in LORD:
            results = play(pool, bout, size, fit, n, new, harder, behind, save, **options)
            rows = [tuple(survived(r)) for r in results]
            total.setdefault(size, []).append(rows)
            print(f"{bout:>5}{size:>5}{mean(rows[0]):>28.0%}" + "".join(f"{versus(r, rows[0]):>28}" for r in rows[1:]), flush=True)
            if details:
                for case, r in zip(fit, results):
                    print_details(f"bout {bout}, team of {size}, {' + '.join(case) or 'nobody shares'}", r, ["the Lord", *(f"teammate {i}" for i in range(1, size))])
        rows = [sum(col, ()) for col in zip(*total[size])]
        print(f"{'all':>5}{size:>5}{mean(rows[0]):>28.0%}" + "".join(f"{versus(r, rows[0]):>28}" for r in rows[1:]), flush=True)
        if len(cases) > 4 and len(rows) == len(cases):
            for name, last in (("both", 3), ("with the pair's own effect", 4)):
                d = [r[last] - r[1] - r[2] + r[0] for r in zip(*rows)]
                print(f"{name}, beyond the two apart: {mean(d) * 100:+.1f} ±{196 * stdev(d) / len(d) ** 0.5:.1f}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description="Play each past against the same fights without it.")
    cli.add_argument("past", help="one past, or two joined by + to see whether they add up to more than their sum")
    cli.add_argument("fights", nargs="?", type=fights, default=150)
    cli.add_argument("--same", action="store_true", help="the first two teammates hold the past's weapon too. Always so for a pair")
    cli.add_argument("--first", action="store_true", help="Duelist, Thief and Priest as first written")
    cli.add_argument("--behind", action="store_true", help="whoever shares a past brings a first teammate one class step behind")
    cli.add_argument("--save", action="store_true", help="your side never spends roar on encores and sure crits")
    cli.add_argument("--harder", type=float, default=1.06, help="rivals this much tougher than usual, so a good past has room to show")
    cli.add_argument("--sizes", type=int, nargs="+", default=[2, 3, 4])
    cli.add_argument("--details", action="store_true", help="also who fell and when, damage and downs per fighter, and moves used")
    args = cli.parse_args()
    names = args.past.split("+")
    if len(names) > 2 or len(set(names)) < len(names) or not set(names) <= set(HOLDS):
        cli.error(f"give one or two different ones of these, joined by +: {', '.join(HOLDS)}")
    try:
        options = weapons(names, args.same)
    except ValueError as clash:
        cli.error(clash)
    if len(names) == 1:
        cases = [{}, {names[0]: 2}, {names[0]: 3}]
    else:
        big, small = names
        mates = (1, 2)  # the Lord has only one past, so the two who share both are the teammates
        cases = [{}, {big: 3}, {small: mates}, {big: 3, small: mates}]
        pair = PAIRS.get(frozenset(names))
        if pair:
            cases.append({**cases[-1], pair: mates})
        if HOLDS[big] and HOLDS[small]:
            print(f"The two who share both hold a {HOLDS[big]}, so without the pair's effect {small} does nothing.")
            print("Its gain over the two apart then includes switching that past on.")
    with Pool() as pool:
        print_cases(pool, f"{args.past}, {args.fights} fights a row", cases, args.fights, args.sizes, not args.first, args.harder, args.behind, args.save, args.details, **options)
