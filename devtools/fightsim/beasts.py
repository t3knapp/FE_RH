"""The Beastmaster: a human Lord and three beasts who eat weapons. Run: python3 beasts.py --help

Rules and stats are written out from docs/arena/HOUSES.md, section 3. The Lord and the rivals come from classes.py, so a pack can be
compared with a team of people in the same fights. Everything marked * is a reading of a rule or a guess.

Left out: feeding from the Lord's hand, packs, pits, pasts, claws growing or forms changing during a fight, a disarmed rival's weapon.
"""

import argparse
import random
from multiprocessing import Pool
from statistics import mean

import classes
from classes import BOUT, EVEN, PLAIN, ClassFight, ClassRules, Gladiator, gap
from fight import BEATS, RANGE, fights, versus

#              fights as, level 1 health attack skill speed defense resistance, movement, growths in percent without health
BEASTS = {
    "Hound": ("sword", (15, 4, 4, 6, 1, 0), 6, (70, 60, 100, 40, 30)),
    "Spider": ("axe", (18, 4, 3, 3, 3, 0), 5, (80, 50, 50, 80, 40)),
    "Dead one": ("axe", (24, 5, 1, 1, 2, 0), 4, (100, 30, 30, 80, 60)),
    "Bones": ("sword", (16, 4, 5, 4, 2, 0), 5, (80, 90, 60, 40, 30)),
    "Eye": ("magic", (14, 4, 3, 3, 1, 4), 5, (100, 50, 50, 20, 80)),  # * reaches one or two tiles, like other magic
    "Winged": ("lance", (16, 4, 3, 5, 2, 0), 5, (80, 50, 80, 60, 30)),
    "Horned": ("axe", (20, 5, 2, 3, 3, 0), 6, (100, 30, 50, 80, 40)),
}
FORMS = ("Brute", "Shellcracker", "Pinner", "Frenzied", "Spitter", "Turncoat", "Venomous", "Runed", "Leech")
SAME = {"Winged": "Wyvern Lord", "Horned": "Great Knight", "Frenzied": "Swordmaster"}  # what already has a class's power
GAINS = {3: (4, 3, 1, 2, 2, 1), 6: (6, 4, 2, 4, 3, 1), 9: (5, 3, 1, 2, 2, 1)}  # health first
CLAWS = {1: 7, 3: 10, 6: 10, 9: 13}  # damage of claws that ate nothing or common, uncommon, uncommon and rare weapons
FAR = 2  # damage a Spitter loses on tiles only the form reaches
PACKS = {
    "Feeding Frenzy": (("Hound", "Bones", "Dead one"), "Frenzied", "Leech"),
    "Slow Death": (("Spider", "Dead one", "Eye"), "Pinner", "Venomous"),
    "Raid": (("Winged", "Winged", "Horned"), "Runed", "Shellcracker"),
}
VENOM = 3
ROOTED = 99  # stands for "can't move at all"
for _k in ("sword", "axe", "lance", "magic"):  # a Spitter's one more tile, and a legend's two
    for _more in (1, 2):
        RANGE[f"{_k}+{_more}"] = tuple(range(1, RANGE.get(_k, (1,))[-1] + _more + 1))


class Creature(Gladiator):
    __slots__ = "slow slowed poison risen dropped".split()

    def __init__(s, *a, **k):
        super().__init__(*a, **k)
        s.slow, s.slowed, s.poison = 0, 0, 0  # turns left, movement kept as 2 for half or ROOTED for none, turns left
        s.risen = s.dropped = False


class BeastFight(ClassFight):
    @staticmethod
    def unit(*u):
        return Creature(*u[:11], can=u[11] if len(u) > 11 else (), free=u[12] if len(u) > 12 else ())

    meal = 1 / 3  # share of full health a weapon off the sand heals. 0: beasts don't eat in a fight
    sand = ()  # tiles with a fallen rival's weapon

    # What beasts do to damage

    def beats(s, a, b):
        ka, kb = a.k.split("+")[0], b.k.split("+")[0]
        if "Turncoat" in a.can and kb in BEATS:
            return True
        return BEATS.get(ka) == kb and "Turncoat" not in b.can

    def guard(s, a, b):
        if a.k.startswith("magic") or "Runed" in a.can:
            return b.res
        return b.df if "Shellcracker" not in a.can else 0 if "Shellcracker" in a.free else b.df - b.df // 2

    def extra(s, a, b):
        spat = "+" in a.k and gap(a, b) not in RANGE.get(a.k.split("+")[0], (1,))
        return -FAR * spat + 3 * ("Brute" in a.can) + 3 * ("Hound" in a.can and not s.theirs and bool(b.hit - {s.units.index(a)}))

    def full(s, a, b):
        d = super().full(a, b)
        return (d + 1) // 2 if a.k == "magic" and "Runed" in b.free else d

    def luck(s, a, b):
        return 0 if "Bones" in b.can else super().luck(a, b)

    # What their hits leave behind

    def touch(s, a, b):
        super().touch(a, b)
        if "Venomous" in a.can:
            for f in [b] + [f for f in s.live(True) if "Venomous" in a.free and f is not b and gap(f, b) == 1]:
                f.poison = 2
        if b.hp <= 0:
            return
        if "Pinner" in a.can:
            b.slow, b.slowed = 1 + s.theirs, ROOTED if "Pinner" in a.free else 2

    def spread(s, a, b, hurt, crit, reply):
        out = super().spread(a, b, hurt, crit, reply)
        if not reply and "Brute" in a.free:
            out.update({f: s.full(a, f) for f in s.live(True) if f is not b and gap(f, a) == 1})
        return out

    def drain(s, a, dealt):
        super().drain(a, dealt)
        if "Leech" in a.can:
            for f in [f for f in s.live(False) if "beast" in f.can] if "Leech" in a.free else [a]:
                f.hp = max(f.hp, min(f.max, f.hp + dealt // 2))

    def strike(s, u, x, y, b):
        quiet = b is not None and "Turncoat" in u.free and b.k in BEATS and b.ans
        if quiet:
            b.ans = False
        super().strike(u, x, y, b)
        if quiet:
            b.ans = True

    def blow(s, a, b, reply):
        before = s.dead, s.saved, s.first_lost
        out = super().blow(a, b, reply)
        if b.hp <= 0 and "Dead one" in b.can and not b.risen:  # * at once, where it fell
            s.dead, s.saved, s.first_lost = before
            b.hp, b.risen, b.lost = max(1, b.max // 4), True, False
        return out

    # Moving

    def tiles(s, u):
        if not u.foe:
            return super().tiles(u)
        speed = u.mv
        if u.slow:
            u.mv = speed // 2 if u.slowed == 2 else 0
        if any("Spider" in f.can and gap(f, u) == 1 for f in s.live(False)):
            u.mv = max(0, u.mv - 2)
        out = super().tiles(u)
        u.mv = speed
        return out

    # Eating

    def litter(s):
        """Put the weapons of rivals who fell since the last look on the sand."""
        for f in s.units:
            if f.foe and f.hp <= 0 and not f.dropped:
                f.dropped = True
                if f.k != "fists":
                    s.sand += ((f.x, f.y),)

    def bite(s, u):
        """What a weapon would heal this beast."""
        return min(int(u.max * s.meal), max(0, u.max - u.hp)) if "beast" in u.can else 0

    def options(s, u):
        if not u.foe:
            s.litter()
        return super().options(u)

    def pull(s, u, x, y):
        return super().pull(u, x, y) + (.8 * s.bite(u) if not u.foe and (x, y) in s.sand else 0)  # * worth as much as healing by hand

    def act(s, u, move, trick=None):
        if not u.foe:
            s.litter()
            tile = move[1:3]
            if tile in s.sand and "beast" in u.can and s.meal:
                healed = s.bite(u)
                u.hp += healed
                s.sand = tuple(t for t in s.sand if t != tile)
                s.notes["eaten"] = s.notes.get("eaten", 0) + 1
                s.notes["healed"] = s.notes.get("healed", 0) + healed
        super().act(u, move, trick)

    def side(s, foe):
        if foe:
            for f in s.live(True):
                if f.poison:
                    f.poison -= 1
                    s.harm(f, VENOM)
        super().side(foe)
        if foe:
            for u in s.units:
                u.slow = max(0, u.slow - 1)


# The fights

def beast(r, who, claws):
    """who: (level, kind, first form, second form, legend), like a person in classes.py."""
    level, kind, first, second, legend = who
    weapon, stats, move, growth = BEASTS[kind]
    stats = [v + (level - 1) * g / 100 + sum(gain[i] for at, gain in GAINS.items() if level >= at) for i, (v, g) in enumerate(zip(stats, (100, *growth)))]
    hp, pw, skl, spd, df, res = (int(v + .5) for v in stats)
    names = [SAME.get(p, p) for p in who[1:4] if p]
    if "Spitter" in names:
        weapon += "+2" if legend == "Spitter" else "+1"
    return (weapon, hp + r.randint(-1, 1), pw + claws + r.randint(-1, 1), df, skl, move - 1, spd, res,
            ("beast", *names), (SAME.get(legend, legend),) if legend else ())


def grown(r, level, kind=None, first=None, second=None):
    """A beast of this level, with whatever isn't given picked at random."""
    kind = kind or r.choice(list(BEASTS))
    a = r.choice(FORMS)
    b = r.choice([f for f in FORMS if f != (first or a)])
    return level, kind, (first or a) if level >= 3 else None, (second or b) if level >= 6 else None, None


def matchup(seed, level, tough, pack=None, claws=None, arms=PLAIN):
    """A random Lord with three random people, or in the same fight with a pack of three: each a (kind, first form, second form)
    with None for a random one. An empty pack is people. arms: damage of the weapon every person of yours holds, the Lord too."""
    r = random.Random(seed * 17 + level)
    lord = r.choice(classes.everyone(level))
    units = classes.matchup(seed, (lord, None, None, None), BOUT[level], tough)
    for i, want in enumerate(pack or (), 1):
        dice = random.Random(seed * 53 + i)
        b = beast(dice, grown(dice, level, *want), CLAWS[level] if claws is None else claws)
        units[i] = (*b[:6], *units[i][6:9], *b[6:])
    units = [u if u[6] or "beast" in u[11] else (*u[:2], u[2] + arms - PLAIN, *u[3:]) for u in units]
    return units


def fight_of(seed, level, tough=None, pack=None, claws=None, arms=PLAIN, meal=None, planner=True):
    f = BeastFight(matchup(seed, level, tough or EVEN[level], pack, claws, arms), ClassRules(), seed * 7 + 1, planner)
    f.precious = 40  # the run ends with the Lord
    if meal is not None:
        f.meal = meal
    return f


def _play(job):
    seed, level, options = job
    return fight_of(seed, level, **options).play()


def play(pool, level, n, first=0, **options):
    return pool.map(_play, [(first + i, level, options) for i in range(n)], chunksize=4)


def won(results):
    """Won with the Lord alive."""
    return [q["win"] and not q["first lost"] for q in results]


ANY = ((None, None, None),) * 3


def sweeps(level, what):
    """{name: options for play} for one question."""
    if what == "food":
        return {"no eating": {"pack": ANY, "meal": 0}, "a sixth": {"pack": ANY, "meal": 1 / 6}, "a third": {"pack": ANY}}
    if what == "kinds":
        return {k: {"pack": ((k, None, None), *ANY[1:])} for k in BEASTS}
    if what == "forms":
        return {f: {"pack": ((None, f, None), *ANY[1:])} for f in FORMS}
    if what == "packs":
        return {name: {"pack": tuple((k, a, b) for k in kinds)} for name, (kinds, a, b) in PACKS.items()}
    return {"three people": {}, "three beasts": {"pack": ANY}, "with rare claws": {"pack": ANY, "claws": 13}}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description="A Lord with three beasts, in the same fights as a Lord with three people.")
    cli.add_argument("level", type=int, choices=(1, 3, 6), nargs="?", default=1)
    cli.add_argument("fights", nargs="?", type=fights, default=100, help="for each row")
    cli.add_argument("--compare", choices=("people", "food", "kinds", "forms", "packs"), default="people", help="what the rows are")
    cli.add_argument("--claws", type=int, help="damage of the beasts' claws, instead of what the level gives them")
    cli.add_argument("--arms", type=int, default=PLAIN, help="damage of the weapons your people hold, 5 for plain ones")
    cli.add_argument("--tough", type=float, help="multiply the rivals' stats by this, instead of the usual for the level")
    args = cli.parse_args()
    if args.level == 1 and args.compare == "forms":
        cli.error("beasts have no form before level 3")
    with Pool() as pool:
        rows = {name: play(pool, args.level, args.fights, **{"claws": args.claws, "arms": args.arms, "tough": args.tough, **options}) for name, options in sweeps(args.level, args.compare).items()}
    typical = [mean(row[i] for row in map(won, rows.values())) for i in range(args.fights)]
    base = typical if args.compare in ("kinds", "forms", "packs") else won(next(iter(rows.values())))
    print(f"{'':20}{'won, against ' + ('the average here' if base is typical else 'the first row'):>40}{'lost':>7}{'turns':>7}{'eaten':>7}")
    for name, row in rows.items():
        print(f"{name:20}{versus(won(row), base):>40}{mean(q['lost'] for q in row):>7.2f}{mean(q['turns'] for q in row):>7.1f}{mean(q.get('eaten', 0) for q in row):>7.2f}")
