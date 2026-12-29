"""The Chants: what is each one worth? The rules are in docs/arena/CHANTS.md.

Your side always thinks ahead about roar (see runs.RunFight), with a Chant and without it.
Arm Me is left out, because the healing and the weapons it throws in aren't designed yet.
"""

import runs
from classes import gap

NAMES = ("Shields Up", "Boo", "Switch", "Stagehands", "Showstopper", "Loyal Crowd", "Headliner", "Trap Gallery", "Underdogs", "Scars", "Season Tickets")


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
        pays, who = mine and s.outnumbered(), s.units.index(a)
        if mine and "Scars" in s.owned and a.hp * 2 < a.max and who not in s.scarred:
            s.scarred |= {who}
            s.cheer(1)
        out = super().blow(a, b, reply)
        if pays and b.hp <= 0:
            s.bonus("Underdogs")
        return out


def battle(team, fight, case, tough, seed, owned):
    f = runs.battle(team, fight, case, tough, seed, kind=ChantFight)
    f.owned = frozenset(owned)
    return f
