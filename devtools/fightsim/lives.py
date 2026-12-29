"""Past Lives on the class rules: what is each past worth, one at a time? Run: python3 lives.py --help

pasts.py plays them with plain fighters. This plays them with today's classes, roar rules and rivals. "Two" is what two who
share it get, "three" what the whole team gets on top. Fights are played with and without the past, by the same team against
the same rivals on the same tiles with the same dice. Scholar is about growth, so it needs whole runs: --runs.

Left out: Performer at three, because demands aren't simulated, and rivals picking weapons up. Guesses are marked *.
"""

import argparse
import random
from dataclasses import replace
from math import sqrt
from multiprocessing import Pool
from statistics import mean

import chants
import runs
import stages
from chants import change
from classes import gap
from fight import fights
from pasts import BARE
from stages import STAGES
from warlord import PROPOSED, survived

PASTS = ("Soldier", "Sailor", "Duelist", "Thief", "Brawler", "Priest", "Performer")
CHANGED = ("Duelist", "Priest")  # those with an earlier version still worth comparing: old=True
RETUNED = {"retuned": ("Duelist", "Brawler", "Priest"), "third round": ("Brawler", "Priest")}  # see share


class LifeFight(runs.RunFight):
    past, old = None, False
    third = False  # the third round: another bonus at three for Brawler and Priest
    guarded = False  # has a Priest's team paid roar since its turn began?
    keen, rage, heal = 20, 3, 2  # crit for each Duelist, damage for each hurt Brawler, health a Priest gives for each roar
    two = frozenset()  # the places of those who share it
    three = False  # do three or more share it?
    sand = ()  # loose weapons: (x, y, kind). State is replaced, never changed, because planning copies fights
    grabbed = lent = frozenset()  # places: who holds a loose weapon, and who has lent a blow this turn
    rose = False
    firsts = frozenset()  # what a Performer has been paid for

    def small(s, u, past):
        return s.past == past and s.units.index(u) in s.two

    def big(s, u, past):
        return s.past == past and s.three and not u.foe

    def hurting(s, u):
        return u.hp * 2 < u.max

    # Damage and luck

    def extra(s, a, b):
        i = s.units.index(a)
        rages = a.hp * 4 < a.max * 3 if s.third and s.three else s.small(a, "Brawler") and s.hurting(a)
        more = s.rage * (s.past == "Brawler" and rages) + 5 * (i in s.grabbed)
        return super().extra(a, b) + more + 2 * (s.small(a, "Soldier") and a.k == "lance" and bool(b.hit - {i}))

    def luck(s, a, b):
        if a.foe:
            return super().luck(a, b)
        sword = a.k == "sword"
        s.extra_luck = (s.keen * (s.small(a, "Duelist") and sword) + 10 * (s.big(a, "Duelist") and sword) + 20 * (s.units.index(a) in s.grabbed)
                        + 20 * (s.big(a, "Brawler") and s.hurting(a) and not s.third))
        luck = super().luck(a, b)
        s.extra_luck = 0
        return luck

    def full(s, a, b):
        d = super().full(a, b)
        return max(s.min_damage, d - 3) if a.foe and s.guarded else d

    def spared(s, b):
        return s.roar >= 5 - (s.old and s.big(b, "Priest"))

    # What a blow sets off

    def blow(s, a, b, reply):
        before, saved, armed, sand = b.hp, s.saved, b.k, len(s.sand)
        hurt, crit = super().blow(a, b, reply)
        s.grabbed -= {s.units.index(a)}
        if a.foe:
            if s.saved > saved and s.old and s.past == "Priest" and not s.rose and (s.three or s.small(b, "Priest")):
                b.hp, s.rose = max(1, b.max // 4), True
                s.kept -= {s.units.index(b)}
            return hurt, crit
        if s.paid and not reply:
            s.tithe(s.crits.sure_cost)
        if b.hp <= 0 < before and not b.bare and all(w[:2] != (b.x, b.y) for w in s.sand[sand:]):  # an undoing may have dropped it already
            s.fell(b, armed)
        if a.k == "axe" and not reply:
            s.splash(a, b, (hurt // 2 if s.big(a, "Sailor") else 0) + (max(0, hurt - before) if s.small(a, "Sailor") else 0))
        if crit and s.big(a, "Duelist") and a.k == "sword" and b.hp > 0 and not b.bare and (s.old or "disarm" not in s.used):
            s.used |= {"disarm"}
            s.fell(b, b.k)
            b.bare, b.k, b.pow = True, "fists", max(0, b.pow - BARE)
        if s.small(a, "Performer") and not reply and not s.theirs:
            s.perform("crit", crit and not s.paid)
            s.perform("down", b.hp <= 0)
        return hurt, crit

    def fell(s, b, weapon):
        """A rival's weapon lands on the sand."""
        s.sand += ((b.x, b.y, weapon),)

    def disarm(s, by, b):
        weapon, bare = b.k, b.bare
        super().disarm(by, b)
        if b.bare and not bare:
            s.fell(b, weapon)

    def harm(s, b, d, by=None):
        stood = b.hp > 0
        super().harm(b, d, by)
        if stood and b.hp <= 0:
            if not b.bare:
                s.fell(b, b.k)
            if by is not None and s.small(by, "Performer") and not s.back and not s.theirs:
                s.perform("down", True)

    def splash(s, a, b, amount):
        """Damage to whichever rival beside b has the least health."""
        near = [f for f in s.live(True) if f is not b and gap(f, b) == 1]
        if near and amount > 0:
            s.harm(min(near, key=lambda f: f.hp), amount, a)

    def perform(s, first, happened):
        if happened and first not in s.firsts:
            s.firsts |= {first}
            s.cheer(1)

    def act(s, u, move, trick=None):
        _, x, y, _ = move
        who = s.units.index(u)
        if not u.foe and who not in s.grabbed:
            loose = s.loose(u, x, y)
            if loose:
                s.sand = tuple(w for w in s.sand if w is not loose[0])
                s.grabbed |= {who}
        if s.past == "Performer" and who in s.two and not s.theirs and "undoing" not in s.firsts:
            s.undoer = True  # * their trick or their blow put the third trouble on
        super().act(u, move, trick)
        s.undoer = False

    def strike(s, u, x, y, b):
        super().strike(u, x, y, b)
        if b is not None:  # an attack, not a trick in its place
            for i, a in enumerate(s.units):
                if a.hp > 0 and a is not u and i not in s.lent and a.k == "lance" and s.big(a, "Soldier") and b.hp > 0 and gap(a, b) == 1:
                    s.lent |= {i}
                    s.blow(a, b, False)

    undoer = False

    def trouble(s, b, kind, turns=2):
        undone = s.undoer and b.hp > 0 and s.undo and len({**b.tr, kind: turns}) > 2
        super().trouble(b, kind, turns)
        if undone:
            s.perform("undoing", True)

    def loose(s, u, x, y):
        """Weapons a Thief could take from this tile."""
        if not (s.small(u, "Thief") or s.big(u, "Thief")):
            return []
        arm = 2 if s.three else 0
        return [w for w in s.sand if abs(w[0] - x) + abs(w[1] - y) <= arm]

    def pull(s, u, x, y):
        pull = super().pull(u, x, y)
        return pull + 6 * (not u.foe and bool(s.sand) and s.units.index(u) not in s.grabbed and bool(s.loose(u, x, y)))

    # A Priest heals for each roar your side pays

    def tithe(s, spent):
        if s.past != "Priest" or s.old:
            return
        s.guarded = s.third and s.three
        for i, u in enumerate(s.units):
            if not u.foe and u.hp > 0 and (s.three or i in s.two):
                u.hp = max(u.hp, min(u.max, u.hp + s.heal * spent))

    def pay(s, offer):
        super().pay(offer)
        s.tithe(offer[1])

    def side(s, foe):
        super().side(foe)
        if foe:
            s.lent, s.guarded = frozenset(), False


class LifeRules(runs.RunRules):
    """The plans that don't think ahead buy their encores in here, so this is where a Priest hears of it."""

    def after_side(self, fight, foe):
        encores = fight.notes["encores"]
        super().after_side(fight, foe)
        if fight.ahead is None and fight.notes["encores"] > encores:
            fight.tithe(self.cost)


def share(f, past, sharers, old=False):
    """old: True for the earlier version of a past, "retuned" and "third round" for those tried after the first results."""
    f.past, f.two, f.old = past, frozenset(sharers) if len(sharers) > 1 else frozenset(), old is True
    if old in ("retuned", "third round"):
        f.keen, f.rage, f.heal = 10, 5, 4
    f.third = old == "third round"
    f.three = len(sharers) > 2
    return f


def battle(team, fight, case, tough, seed, planner=True, past=None, sharers=(), old=False):
    f = share(runs.battle(team, fight, case, tough, seed, planner, LifeFight), past, sharers, old)
    f.mechanic = LifeRules(case.spends)
    return f


# With and without, one fight at a time

# Teams that want a past: the first three hold what it needs. Nobody is the same twice over
BLADE = ("Blade", "Swordmaster", "Hero", "Swordmaster"), ("Blade", "Assassin", "Swordmaster", "Swordmaster"), ("Blade", "Hero", "Swordmaster", "Hero")
SPEAR = ("Spear", "Great Knight", "Paladin", "Great Knight"), ("Shield", "General", "Great Knight", "General"), ("Spear", "Wyvern Lord", "Paladin", "Wyvern Lord")
AXE = chants.CRUSHER, chants.HERO, ("Crusher", "Berserker", "Hero", "Berserker")
TEAMS = {
    "swords": (*BLADE, None),
    "lances": (*SPEAR, None),
    "axes": (*AXE, None),
    "thieves": (("Blade", "Assassin", "Hero", "Assassin"), ("Trapper", "Assassin", "Rogue", "Assassin"), ("Spear", "Wyvern Lord", "Paladin", "Wyvern Lord"), None),
    "stage": (("Blade", "Swordmaster", "Hero", "Hero"), ("Hexer", "Sage", "Druid", "Sage"), ("Enchanter", "Mage Knight", "Sage", "Mage Knight"), None),
}
TOUGH = {
    "swords": (1.33, 1.71, 1.52),
    "lances": (1.21, 1.52, 1.4),
    "axes": (1.15, 1.46, 1.33),
    "thieves": (1.27, 1.65, 1.46),
    "stage": (1.27, 1.77, 1.52),
}
chants.TEAMS |= TEAMS
chants.TOUGH |= TOUGH
WANTS = {"Soldier": "lances", "Sailor": "axes", "Duelist": "swords", "Thief": "thieves", "Brawler": "axes", "Priest": "axes", "Performer": "stage"}
PLACES = chants.PLACES


def _play(job):
    seed, place, kind, past, count, old, plan = job
    case = runs.CASES[plan]
    rules = LifeRules(case.spends)
    f = LifeFight(chants.matchup(seed, place, kind, chants.TOUGH[kind][PLACES.index(place)]), rules, seed * 7 + 1, True)
    f.mine, f.keeps, f.safe, f.ahead = sum(not u.foe for u in f.units), case.keeps, case.safe, case.ahead
    return share(f, past, range(count), old).play()


def play(pool, place, kind, past, count, old, plan, n):
    return pool.map(_play, [(i, place, kind, past, count, old, plan) for i in range(n)], chunksize=1)


def print_pasts(pool, names, kinds, n, plans, version=None):
    print(f"{'':20}{'plan':14}{'team':10}{'stage':>6}{'won':>6}{'two':>14}{'three':>14}{'lost for good':>15}{'two':>14}{'three':>14}")
    plain = {}
    for past in names:
        for old in (version,) if version else (False, True) if past in CHANGED else (False,):
            for plan in plans:
                for kind in (WANTS[past] if k == "fit" else k for k in kinds):
                    cells = []
                    for place in PLACES:
                        if (plan, kind, place) not in plain:
                            plain[plan, kind, place] = play(pool, place, kind, None, 0, False, plan, n)
                        cells.append([plain[plan, kind, place]] + [play(pool, place, kind, past, count, old, plan, n) for count in (2, 3)[: 1 + (past != "Performer")]])
                    cells.append([sum(col, []) for col in zip(*cells)])
                    for stage, (base, *others) in zip([str(p + 1) for p in PLACES] + ["all"], cells):
                        won = [change(survived(o), survived(base)) for o in others] + [None] * (2 - len(others))
                        lost = [change([q["lost"] for q in o], [q["lost"] for q in base]) for o in others] + [None] * (2 - len(others))
                        show = lambda d, scale, digits: "-" if d is None else f"{d[0] * scale:+.{digits}f} ±{d[1] * scale:.{digits}f}"
                        print(f"{past + (' as before' if old is True else f' {old}' if old else ''):20}{plan:14}{kind:10}{stage:>6}{mean(survived(base)):6.0%}" + "".join(f"{show(d, 100, 1):>14}" for d in won)
                              + f"{mean(q['lost'] for q in base):15.2f}" + "".join(f"{show(d, 1, 2):>14}" for d in lost), flush=True)


# Whole runs

BREAKS = {"mild": (4, 8), "middle": (3, 6), "strong": (1, 4, 7)}


class Life:
    """A past over a run. sharers: how many share it, from the start and again whenever a recruit can fill in for one who died.

    past: Scholar, "random levels" (its control: as many levels as Scholars would gain, to anyone), another past, or None.
    size: the most fighters in the team, the noble included. warlord: the noble has the bonus for empty places.
    """

    def __init__(self, past, sharers, version="middle", size=runs.FULL, warlord=False):
        self.past, self.sharers, self.version, self.size, self.warlord = past, sharers, version, size, warlord

    def begin(self, team):
        return [replace(f, shares=i < self.sharers) for i, f in enumerate(team)]

    def mark(self, team, r):
        """* One in four people has any one past, two of eight. The roll shows three, and you take a match if you need one."""
        new = sum(f.shares is None for f in team)
        if not new:
            return team
        need = min(self.sharers - sum(bool(f.shares) for f in team), new, sum(r.random() < .25 for _ in range(3)))
        out = []
        for f in team:
            if f.shares is None:
                f = replace(f, shares=need > 0)
                need -= f.shares
            out.append(f)
        return out

    def study(self, team, fight, r):
        count = sum(bool(f.shares) for f in team)
        if self.past not in ("Scholar", "random levels") or fight not in BREAKS[self.version] or count < 2:
            return team
        gain = [count > 2 or bool(f.shares) for f in team]
        if self.past == "random levels":
            picked = r.sample(range(len(team)), sum(gain))
            gain = [i in picked for i in range(len(team))]
        return [replace(f, lessons=f.lessons + g) for f, g in zip(team, gain)]

    def battle(self, team, fight, case, tough, seed, planner):
        f = battle(team, fight, case, tough, seed, planner, self.past, [i for i, who in enumerate(team) if who.shares])
        return crown(f, len(team), fight) if self.warlord else f


def crown(f, size, fight):
    """The Warlord's bonus for empty places."""
    if size < runs.FULL:
        hp, power, speed, defense = PROPOSED[min(PROPOSED, key=lambda bout: abs(bout - fight))][3 - size]
        u = f.units[0]
        share = u.hp / u.max
        u.max, u.pow, u.spd, u.df = u.max + hp, u.pow + power, u.spd + speed, u.df + defense
        u.hp = max(1, round(u.max * share))
    return f


def _run(job):
    seed, options, scale = job
    return runs.play_run(seed, "thinks ahead", tuple(t * scale for t in runs.TOUGH), life=Life(*options))


ARMS = {
    "no past": (None, 0),
    **{f"Scholar {v}, {n}": ("Scholar", n, v) for v in BREAKS for n in (2, 3)},
    "random levels, 2": ("random levels", 2),
    "Brawler, 3": ("Brawler", 3),
    "Priest, 3": ("Priest", 3),
    "Duelist, 3": ("Duelist", 3),
    "Warlord pair, no past": (None, 0, "middle", 2, True),
    "Warlord pair, Scholar 2": ("Scholar", 2, "middle", 2, True),
    "Warlord trio, no past": (None, 0, "middle", 3, True),
    "Warlord trio, Scholar 3": ("Scholar", 3, "middle", 3, True),
}


def print_runs(pool, names, n):
    print(f"{'':26}{'finished':>10}{'against no past':>17}{'fights won':>12}{'against no past':>17}{'reached':>9}{'lost':>6}")
    base = {}
    for name in names:
        rows = pool.map(_run, [(i, ARMS[name], 1) for i in range(n)], chunksize=1)
        key = ARMS[name][3:]
        base.setdefault(key, rows)  # put "no past" first for each size of team
        done, won = (change([q[k] for q in rows], [q[k] for q in base[key]]) for k in ("finished", "won"))
        print(f"{name:26}{mean(q['finished'] for q in rows):10.0%}{f'{done[0] * 100:+.0f} ±{done[1] * 100:.0f}':>17}{mean(q['won'] for q in rows):12.1f}"
              f"{f'{won[0]:+.1f} ±{won[1]:.1f}':>17}{mean(q['reached'] for q in rows):9.1f}{mean(q['lost'] for q in rows):6.1f}", flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description="Play each past against the same fights, or the same runs, without it.")
    cli.add_argument("fights", nargs="?", type=fights, default=100, help="for each case at each stage, or runs for each arm with --runs")
    cli.add_argument("--only", choices=PASTS, nargs="+", default=PASTS)
    cli.add_argument("--teams", choices=("anyone", "fit"), nargs="+", default=("anyone", "fit"))
    cli.add_argument("--plan", choices=runs.CASES, nargs="+", default=("thinks ahead",), help="how your side pays roar")
    cli.add_argument("--version", choices=RETUNED, help="a version tried after the first results")
    cli.add_argument("--runs", action="store_true", help="whole runs instead, for Scholar and a few others")
    cli.add_argument("--arm", choices=ARMS, nargs="+", default=list(ARMS), help="with --runs. The first of each team size is what the others are compared with")
    cli.add_argument("--even-out", action="store_true", help="work out TOUGH again")
    args = cli.parse_args()
    if args.version:
        args.only = [past for past in args.only if past in RETUNED[args.version]]
    with Pool() as pool:
        if args.even_out:
            chants.print_tough(pool, TEAMS)
        elif args.runs:
            print_runs(pool, args.arm, args.fights)
        else:
            print_pasts(pool, args.only, args.teams, args.fights, args.plan, args.version)
