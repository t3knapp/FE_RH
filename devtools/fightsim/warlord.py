"""The Warlord house: is every team size worth playing? Run: python3 warlord.py --help

Each fight is played by the Lord alone and with one, two and three teammates, against the same rivals.
"""

import argparse
import random
from multiprocessing import Pool
from statistics import mean

from encore import Encore
from fight import H, PILLARS, Crits, Fight, fights, versus
from record import print_details

#           health attack speed defense skill. Health to defense for your side are GROWTH.md's table;
#           skill and everything marked * are guesses, because no document says.
LORD = {1: (17, 9, 4, 2, 4), 3: (23, 14, 7, 5, 6), 6: (32, 21, 13, 9, 9), 8: (40, 26, 16, 12, 11)}
MATE = {**LORD, 8: (34, 23, 14, 10, 10)}  # * by bout 8 a run has one legend, and it is the Lord
# The rivals are the design thread's own guesses, behind the table in HOUSES.md. Their skill is a guess here.
RIVAL = {1: (20, 10, 4, 3, 4), 3: (20, 10, 4, 3, 4), 6: (26, 14, 7, 6, 6), 8: (30, 19, 10, 8, 9)}
CAPTAIN = {1: (26, 13, 6, 5, 6), 3: (26, 13, 6, 5, 6), 6: (36, 18, 10, 8, 8), 8: (45, 23, 13, 10, 11)}

#        weapon   health attack speed defense skill resistance, added to the above *, then move
KINDS = {
    "sword": ("sword", (-1, -1, 2, -1, 1, 0), 5),
    "axe": ("axe", (2, 2, -1, 0, -1, 0), 4),
    "lance": ("lance", (0, 0, 0, 1, 0, 0), 4),
    "heavy": ("lance", (4, 0, -2, 3, -1, -1), 3),
    "bow": ("bow", (-3, 0, 0, -1, 1, 0), 4),
    "mage": ("magic", (-4, -1, 0, -2, 0, 3), 4),
}
# How much tougher rivals must be for an ordinary Lord with a full team to win, and survive, about 80% of
# fights when played well. From --even-out. Over 500 to 800 fights each, these win 82%, 80%, 80% and 78%.
# Stats are whole numbers, so 0.01 more can cost 10 points, and nothing lands on 80% exactly.
EVEN = {1: 0.65, 3: 1.08, 6: 1.2, 8: 1.07}
SHOOTERS = ("bow", "mage")
TYPES = {
    "mixed": tuple(KINDS),
    "Iron Wall": ("heavy", "heavy", "lance", "axe"),
    "The Pack": ("sword",),
    "Long Reach": ("bow", "bow", "mage", "heavy"),
    "Casters": ("mage", "mage", "mage", "lance"),
}
LORD_KINDS = ("sword", "axe", "lance", "bow")

#          health, attack, speed, defense for one, two and three empty places
STEP = (3, 2, 1, 1)


def places(scale, *worth):
    return tuple(tuple(int(s * scale * w) for s in STEP) for w in worth)


WRITTEN = {bout: places(1, 1, 2, 3) for bout in LORD}
NO_BONUS = {bout: places(0, 1, 2, 3) for bout in LORD}
PROPOSED = {bout: places(2 if bout >= 6 else 1, 1, 2, 2.5) for bout in LORD}  # champion from bout 6


def fighter(r, stats, kind):
    """(weapon, health, attack, defense, skill, move, speed, resistance), a little different each time."""
    weapon, shape, move = KINDS[kind]
    hp, pw, spd, df, skl = (a + b for a, b in zip(stats, shape))
    res = max(0, stats[3] // 3 + shape[5])  # *
    return weapon, hp + r.randint(-1, 1), pw + r.randint(-1, 1), max(0, df), max(0, skl), move, max(0, spd), res


def pick(r, size):
    """Any kinds, but at most two who shoot, as TEAMS.md says of scratch teams."""
    while True:
        kinds = [r.choice(list(KINDS)) for _ in range(size)]
        if sum(k in SHOOTERS for k in kinds) < 3:
            return kinds


def matchup(seed, bout, size, bonus, lord_kind=None, foes="mixed", tough=1, mates=()):
    """The Lord is always the first unit. Rivals are a captain and three or four ordinary gladiators.

    foes: one of TYPES. tough: every stat of the rivals is multiplied by this.
    mates: the kinds of the first teammates, instead of random ones.
    """
    r = random.Random(seed)
    spots = [[(x, y) for x in cols for y in range(H) if (x, y) not in PILLARS] for cols in ((1, 2), (5, 6))]
    kind = r.choice(LORD_KINDS)
    lord = list(fighter(r, LORD[bout], lord_kind or kind))
    kinds = pick(r, 3)
    team = [lord] + [fighter(r, MATE[bout], k) for k in (*mates, *kinds[len(mates):])]
    count = r.choice((4, 5))
    kinds = pick(r, count) if foes == "mixed" else [r.choice(TYPES[foes]) for _ in range(count)]
    rivals = [
        fighter(r, [round(v * tough) for v in (RIVAL if i else CAPTAIN)[bout]], k) for i, k in enumerate(kinds)
    ]
    tiles = [r.sample(spots[0], 4), r.sample(spots[1], count)]
    if size < 4:
        for i, extra in zip((1, 2, 6, 3), bonus[bout][3 - size]):
            lord[i] += extra
    return [
        (*f[:6], foe, x, y, *f[6:])
        for foe, side in ((False, team[:size]), (True, rivals))
        for f, (x, y) in zip(side, tiles[foe])
    ]


class Rules(Encore):
    """COMBAT.md as it stands: base crits, sure ones for 3 roar, encore from roar 4, armor can stop a blow."""

    def __init__(self):
        super().__init__(need=4, crits=Crits())

    def start(self, fight):
        super().start(fight)
        fight.min_damage = 0
        fight.precious = 40  # the run ends with the Lord


def _play(job):
    seed, bout, bonus, sizes, simple, options = job
    return [
        Fight(matchup(seed, bout, n, bonus, **options), Rules(), seed * 7 + 1, not simple).play() for n in sizes
    ]


def play(pool, bout, bonus, n, sizes=(1, 2, 3, 4), simple=False, **options):
    """Results for each team size, Lord included, over the same n fights."""
    rows = pool.map(_play, [(i, bout, bonus, sizes, simple, options) for i in range(n)], chunksize=4)
    return list(zip(*rows))


def survived(results):
    """Whether each fight was won with the Lord alive. Anything else loses the bout or ends the run."""
    return [q["win"] and not q["first lost"] for q in results]


def goes_on(results):
    return mean(survived(results))


def even_out(pool, bout, n=120, target=0.8, sure=400):
    """A rough search, then a longer look at the numbers around where it ends. Returns the closest to the target."""
    low, high = 0.5, 1.6
    for _ in range(5):
        middle = (low + high) / 2
        good = goes_on(play(pool, bout, NO_BONUS, n, sizes=(4,), tough=middle)[0]) > target
        low, high = (middle, high) if good else (low, middle)
    middle = round((low + high) / 2, 2)
    near = [round(middle + step / 100, 2) for step in range(-2, 3)]
    rates = {t: goes_on(play(pool, bout, NO_BONUS, sure, sizes=(4,), tough=t)[0]) for t in near}
    return min(near, key=lambda t: abs(rates[t] - target))


BONUSES = {"no-bonus": NO_BONUS, "written": WRITTEN, "proposed": PROPOSED}


def print_house(pool, name, bonus, n, tough, details=False, **options):
    print(f"\n{name}: won with the Lord alive (against a full team, in the same fights) / won at all")
    print(f"{'bout':>6}" + "".join(f"{t:>21}" for t in ("alone", "with one", "with two", "with three")))
    for bout in LORD:
        results = play(pool, bout, bonus, n, tough=tough[bout], **options)
        cells = [f"{versus(survived(v), survived(results[-1]))} /{mean(q['win'] for q in v):4.0%}" for v in results]
        print(f"{bout:>6}" + "".join(f"{c:>21}" for c in cells), flush=True)
        if details:
            for size, rows in enumerate(results, 1):
                print_details(f"bout {bout}, team of {size}", rows, ["the Lord", *(f"teammate {i}" for i in range(1, size))])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description="Play the Warlord at every team size, early to late in a run.")
    cli.add_argument("fights", nargs="?", type=fights, default=200)
    cli.add_argument("--only", choices=BONUSES, help="just one bonus")
    cli.add_argument("--foes", choices=TYPES, default="mixed", help="the kind of rival team")
    cli.add_argument("--as-written", action="store_true", help="rivals as the documents have them, not evened out")
    cli.add_argument("--simple", action="store_true", help="your side takes the best-looking hit and never thinks ahead")
    cli.add_argument("--even-out", action="store_true", help="work out EVEN again, about 5 minutes on 4 cores")
    cli.add_argument("--details", action="store_true", help="also who fell and when, damage and downs per fighter, and moves used")
    args = cli.parse_args()
    with Pool() as pool:
        if args.even_out:
            print({bout: even_out(pool, bout) for bout in LORD})
        else:
            tough = dict.fromkeys(LORD, 1) if args.as_written else EVEN
            for name, bonus in BONUSES.items():
                if args.only in (None, name):
                    print_house(pool, name, bonus, args.fights, tough, args.details, simple=args.simple, foes=args.foes)
