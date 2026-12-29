"""The Chants: what is each one worth? The rules are in docs/arena/CHANTS.md. Run: python3 chants.py --help

Every fight is played with and without one Chant, by the same team against the same rivals on the same tiles with the same dice.
Your side always thinks ahead about roar (see runs.RunFight), with it and without it. Teams are random, or built to want that Chant.
Arm Me is left out, because the healing and the weapons it throws in aren't designed yet.
"""

import argparse
import random
from math import sqrt
from multiprocessing import Pool
from statistics import mean, stdev

import runs
import stages
from classes import gap
from fight import fights
from stages import STAGES
from warlord import PROPOSED, survived

NAMES = ("Shields Up", "Boo", "Switch", "Stagehands", "Showstopper", "Loyal Crowd", "Headliner", "Trap Gallery", "Underdogs", "Scars", "Season Tickets")


# Teams that want a certain Chant: (starter, first class, second class, the one they are a legend of), None for anyone.
# "alone" and "pair" are a Warlord with nobody and with one helper, with the bonus for empty places
CRUSHER, HERO = ("Crusher", "Berserker", "Warrior", "Berserker"), ("Crusher", "Hero", "Berserker", "Hero")
TRAPPER = ("Trapper", "Rogue", "Ranger", "Rogue")
TEAMS = {
    "anyone": (None,) * 4,
    "alone": (None,),
    "pair": (None,) * 2,
    "wall": (("Shield", "General", "Paladin", "General"), ("Archer", "Sniper", "Ranger", "Sniper"), ("Mage", "Sage", "Druid", "Sage"), None),
    "tricksters": (("Hexer", "Sage", "Druid", "Sage"), ("Enchanter", "Sage", "Valkyrie", "Sage"), TRAPPER, None),
    "heavy": (CRUSHER, HERO, None, None),
    "trappers": (TRAPPER, ("Trapper", "Ranger", "Assassin", "Ranger"), None, None),
    "berserkers": (CRUSHER, HERO, ("Crusher", "Berserker", "Hero", "Berserker"), None),
}
WANTS = {"Boo": "alone", "Switch": "wall", "Stagehands": "tricksters", "Showstopper": "heavy", "Headliner": "pair", "Trap Gallery": "trappers",
         "Underdogs": "pair", "Scars": "berserkers"}  # the rest suit no team in particular
PLACES = (2, 5, 7)  # the big fights that end each circuit, 3, 6 and 9, in STAGES
TOUGH = {}


class ChantFight(runs.RunFight):
    owned = frozenset()
    booed = None  # the place of the rival who hits for half this turn
    scarred = frozenset()  # the places of those whose scars have paid
    paying = False

    # New moves. * They are bought after everyone has gone, never in the middle of a turn

    def offers(s):
        out = [] if "Season Tickets" in s.owned else super().offers()
        can = lambda name, cost: name in s.owned and name not in s.used and s.roar >= cost
        yours = [(i, u) for i, u in enumerate(s.units) if not u.foe and u.hp > 0]
        if can("Shields Up", 1):
            out += [("Shields Up", 1, i) for i, u in yours if not u.br]
        if can("Boo", 2):
            out += [("Boo", 2, i) for i, u in enumerate(s.units) if u.foe and u.hp > 0]
        if can("Switch", 1):
            out += [("Switch", 1, i, j) for i, u in yours for j, o in yours if i < j and gap(u, o) == 1]
        return out

    def pay(s, offer):
        s.note(offer[0])
        super().pay(offer)

    def note(s, name):
        """Count what a Chant does, for bought()."""
        s.notes[name] = s.notes.get(name, 0) + 1

    def shields_up(s, who):
        s.units[who].br = True

    def boo(s, who):
        s.booed = who

    def switch(s, one, other):
        a, b = s.units[one], s.units[other]
        a.x, a.y, b.x, b.y = b.x, b.y, a.x, a.y

    def full(s, a, b):
        d = super().full(a, b)
        halved = b.br or "blinded" in a.tr  # a hit is halved only once
        return (d + 1) // 2 if a.foe and not halved and s.booed is not None and a is s.units[s.booed] else d

    def side(s, foe):
        super().side(foe)
        if foe:
            s.booed = None

    # Prices

    def encore(s, who, move, crit):
        lord = "Headliner" in s.owned and who == 0
        if lord or "Stagehands" in s.owned and move[3] is None:
            s.note("Headliner" if lord else "Stagehands")
        super().encore(who, move, crit)

    def encore_cost(s, u, move):
        cost = 3
        if "Headliner" in s.owned:
            cost = 2 if u is s.units[0] else 4
        return min(cost, 2) if "Stagehands" in s.owned and move[3] is None else cost

    def forecast(s, a, x, y, b, reply=False):
        s.paying = "Showstopper" in s.owned and s.sure(a, b, reply)
        seen = super().forecast(a, x, y, b, reply)
        s.paying = False
        return seen

    def times(s, a):
        return 3 if s.paying else super().times(a)

    def spared(s, b):
        return s.roar >= 5 - ("Loyal Crowd" in s.owned)

    # New ways to earn

    def sprung(s):
        super().sprung()
        if "Trap Gallery" in s.owned:
            s.bonus("Trap Gallery")

    def bonus(s, name):
        if name not in s.used:
            s.used |= {name}
            s.note(name)
            s.cheer(1)

    def outnumbered(s):
        return "Underdogs" in s.owned and len(s.live(True)) > len(s.live(False))

    def harm(s, b, d, by=None):
        pays = s.outnumbered() and b.hp > 0
        super().harm(b, d, by)
        if pays and b.hp <= 0:
            s.bonus("Underdogs")

    def blow(s, a, b, reply):
        mine = not a.foe and not reply
        pays, who, saved = mine and s.outnumbered(), s.units.index(a), s.saved
        if mine and "Scars" in s.owned and a.hp * 2 < a.max and who not in s.scarred:
            s.scarred |= {who}
            s.note("Scars")
            s.cheer(1)
        out = super().blow(a, b, reply)
        if s.paid and mine and "Showstopper" in s.owned:
            s.note("Showstopper")
        if s.saved > saved and s.roar < 5:
            s.note("Loyal Crowd")
        if pays and b.hp <= 0:
            s.bonus("Underdogs")
        return out


def battle(team, fight, case, tough, seed, owned):
    f = runs.battle(team, fight, case, tough, seed, kind=ChantFight)
    f.owned = frozenset(owned)
    return f


# With and without

def matchup(seed, place, kind, tough):
    stage, team = STAGES[place], TEAMS[kind]
    if len(team) > 2:
        team = team[: stage.team]
    yours = [stages.member(random.Random(seed * 31 + i), stage.level, 0, stage.gear["mid"], i == 0, who) for i, who in enumerate(team)]
    if len(team) < 3:
        lord = list(yours[0])
        for i, extra in zip((1, 2, 6, 3), PROPOSED[min(PROPOSED, key=lambda bout: abs(bout - stage.fight))][3 - len(team)]):
            lord[i] += extra
        yours[0] = tuple(lord)
    return stages.board(random.Random(seed), yours, stage.fight, tough)


def _play(job):
    seed, place, kind, owned, tough = job
    units = matchup(seed, place, kind, tough or TOUGH[kind][PLACES.index(place)])
    f = ChantFight(units, runs.RunRules(True), seed * 7 + 1, True)
    f.mine, f.ahead, f.owned = sum(not u.foe for u in f.units), runs.CASES["thinks ahead"].ahead, frozenset(owned)
    return f.play()


def play(pool, place, kind, owned, n, tough=None, first=0):
    return pool.map(_play, [(first + i, place, kind, owned, tough) for i in range(n)], chunksize=1)


def even_out(pool, kind, place, target=.65, n=48):
    """How tough the rivals must be for this team to win this often without a Chant, so there is room to do better and worse."""
    low, high, seen = .4, 2.4, {}
    for _ in range(5):
        middle = round((low + high) / 2, 2)
        seen[middle] = mean(survived(play(pool, place, kind, (), n, middle, first=10_000)))
        low, high = (middle, high) if seen[middle] > target else (low, middle)
    return min(reversed(seen), key=lambda t: abs(seen[t] - target))


def print_tough(pool, kinds):
    for kind in kinds:
        print(f'    "{kind}": {tuple(even_out(pool, kind, place) for place in PLACES)},', flush=True)


def change(a, b):
    """The average of a minus b over the same fights, and its 95% margin."""
    d = [x - y for x, y in zip(a, b)]
    return mean(d), 1.96 * stdev(d) / sqrt(len(d))


def bought(rows, name):
    """How often a fight it did something: moves and discounted encores bought, triple crits, people saved at 4, or times it paid."""
    return mean(q.get(name, 0) for q in rows)


def print_chants(pool, names, kinds, n):
    """kinds: "anyone", or "fit" for the team that wants each Chant."""
    print(f"{'':16}{'team':12}{'stage':>6}{'won':>6}{'change':>14}{'lost for good':>15}{'change':>16}{'roar left':>11}{'change':>14}{'used a fight':>14}")
    plain = {}
    for name in names:
        for kind in kinds:
            kind = WANTS.get(name) if kind == "fit" else kind
            if kind is None:
                continue
            with_it, without = [], []
            for place in PLACES:
                if (kind, place) not in plain:
                    plain[kind, place] = play(pool, place, kind, (), n)
                rows = play(pool, place, kind, (name,), n)
                with_it.append(rows)
                without.append(plain[kind, place])
            cells = list(zip([str(p + 1) for p in PLACES] + ["all"], with_it + [sum(with_it, [])], without + [sum(without, [])]))
            for stage, a, b in cells:
                won, dead, roar = change(survived(a), survived(b)), change([q["lost"] for q in a], [q["lost"] for q in b]), change([q["roar"] for q in a], [q["roar"] for q in b])
                print(f"{name:16}{kind:12}{stage:>6}{mean(survived(b)):6.0%}{f'{won[0] * 100:+.1f} ±{won[1] * 100:.1f}':>14}{mean(q['lost'] for q in b):15.2f}{f'{dead[0]:+.2f} ±{dead[1]:.2f}':>16}"
                      f"{mean(q['roar'] for q in b):11.1f}{f'{roar[0]:+.1f} ±{roar[1]:.1f}':>14}{bought(a, name):14.2f}", flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description="Play each Chant against the same fights without it, at an early, a middle and a late stage.")
    cli.add_argument("fights", nargs="?", type=fights, default=100, help="for each Chant and team at each stage")
    cli.add_argument("--only", choices=NAMES, nargs="+", default=NAMES)
    cli.add_argument("--teams", choices=("anyone", "fit"), nargs="+", default=("anyone", "fit"))
    cli.add_argument("--even-out", action="store_true", help="work out TOUGH again")
    args = cli.parse_args()
    with Pool() as pool:
        if args.even_out:
            print_tough(pool, TEAMS)
        else:
            print_chants(pool, args.only, args.teams, args.fights)
