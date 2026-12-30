"""The arena classes: does any starter, promotion or pair of powers win too much or fall flat? Run: python3 classes.py --help

Stats come from the class library, docs/arena/classes/data/classes.json. Its rules are written out here. One fighter changes class while
the teammates, rivals, tiles and dice stay the same. Everything marked * is a reading of a rule or a guess.

Left out: weapons a promotion adds, staves other than healing, pits and fire, gear, pasts, houses, more than
one fight in a row.
"""

import argparse
import json
import pathlib
import random
from multiprocessing import Pool
from statistics import mean

from fight import H, PILLARS, RANGE, W, Crits, Fight, Unit, fights, versus
from pasts import BARE
from warlord import CAPTAIN, PROPOSED, RIVAL, Rules, fighter, pick

DATA = json.loads((pathlib.Path(__file__).parents[2] / "docs/arena/classes/data/classes.json").read_text())
PATHS = DATA["paths"]
BUILDS = {(b["starter"], b["first"], b["second"]): b for b in DATA["builds"]}
MOVE = {c["name"]: c["base"]["mov"] - 1 for c in DATA["classes"]}  # * a tile less, for a board this small
WEAPON = {"Blade": "sword", "Trapper": "sword", "Crusher": "axe", "Shield": "lance", "Spear": "lance", "Archer": "bow"}  # the rest use magic
PLAIN = 5  # damage of a plain weapon
LEVELS = (1, 3, 6, 9)
BOUT = {1: 1, 3: 3, 6: 6, 9: 8}  # whose rivals a level meets, in warlord.py's tables
# How much tougher rivals are, so that a team of random classes wins about 63%. From --even-out, then adjusted
EVEN = {1: 0.87, 3: 1.46, 6: 1.6, 9: 1.6}
# Rivals resist magic as your own classes do in the library: about 0.4 of defense with a weapon, 1.5 times it with magic
WARD = 0.4

CEILING = 75  # crit chance nobody passes without paying roar
KEEN = 10  # a Blade's extra crit chance
CRACK, FIRE, SPARK, UNDO = 5, 5, 5, 14  # from the Dirty Tricks set
EDGE = 2  # damage an enchanted weapon adds
SNARE, SPIKES, TRAPS, TRICK_RANGE = 3, 9, 3, 3
ELEMENTS = {"fire": "burning", "frost": "frozen", "spark": "shocked"}
HEXES = ("cracked", "blinded", "lured")
MOST_HEALTH = 63
RANGE.update(longbow=(2, 3), farbow=tuple(range(2, W + H)))  # a Sniper's, and * a legend sees the whole arena


def gap(a, b):
    return abs(a.x - b.x) + abs(a.y - b.y)


class Gladiator(Unit):
    """can: the starter whose trick, and the classes whose powers, this fighter has. free: those with no limit left."""

    __slots__ = "can free tr ember rode ench left boost bare raised lost used robbed again mercy downs hit held_one stormed last".split()

    def __init__(s, *a, can=(), free=()):
        super().__init__(*a)
        s.can, s.free = frozenset(can), frozenset(free)
        s.tr = {}  # {trouble: rivals' turns left}. Replaced, never changed, because planning copies fighters
        s.ench, s.left = None, 0
        s.ember = s.rode = s.boost = s.downs = 0
        s.last = None  # the element a Mage Knight last put on this fighter
        s.hit = frozenset()  # the places of those who hit this fighter this turn
        s.bare = s.raised = s.lost = s.used = s.robbed = s.again = s.mercy = s.stormed = s.held_one = False

    @property
    def still(s):
        return "held" in s.tr or "frozen" in s.tr


class ClassFight(Fight):
    """units: as for Fight, but your side's have can and free after them."""

    ceiling, undo = CEILING, UNDO
    extra_luck = 0  # crit chance your whole team gets from somewhere else, such as a past

    def __init__(s, units, mechanic, seed, planner=False):
        s.traps = ()  # (x, y, snare or spikes, whose)
        s.theirs = False  # is it the rivals' turn?
        s.back = False  # is one of yours hitting back?
        s.team_went = False  # has the shared extra go been taken this turn?
        super().__init__(units, mechanic, seed, planner)

    @staticmethod
    def unit(*u):
        return Gladiator(*u[:11], can=u[11] if len(u) > 11 else (), free=u[12] if len(u) > 12 else ())

    shared = frozenset()  # what a support Lord, always the first fighter, shares with the square around them
    # Working numbers of the class library. Change them here or with `changes` to try others
    either = True  # Hexers and Enchanters do a trick or attack, not both
    charges = 2  # hits an enchantment lasts
    swarm = 3  # damage a Warrior adds for each rival beside them
    sturdy = 2  # how much less a General is hurt
    long_ride = True  # a Paladin rides on with their full movement, not what is left of it
    one_storm = True  # a legendary Mage Knight carries more than one element only with the first hit each turn
    storm = 2  # how many elements that hit carries
    carry = "first"  # which hits of a Mage Knight carry an element: only the first each turn. "all": every one. "fresh": every one, but never the same twice running on one rival
    banner = 3  # damage a Valkyrie adds for whoever is beside them, always. 0: the older rule, 3 for one teammate after acting

    def near_lord(s, u, x=None, y=None):
        lord = s.units[0]
        x, y = (u.x, u.y) if x is None else (x, y)
        return bool(s.shared) and not u.foe and lord.hp > 0 and u is not lord and max(abs(x - lord.x), abs(y - lord.y)) <= 1

    def has(s, u, power):
        """Is this trick or power u's, or lent to them where they stand?"""
        return power in u.can or power in s.shared and s.near_lord(u)

    def powers(s, u, x, y):
        """All that u would have, standing there."""
        return u.can | s.shared if s.near_lord(u, x, y) else u.can

    # Who can stand and strike where

    around = False  # look only at tiles around the Lord

    def reach(s, u):
        tiles = s.tiles(u)
        return [p for p in tiles if s.near_lord(u, *p)] if s.around else tiles

    def tiles(s, u):
        if u.still:
            return [(u.x, u.y)]
        if "Wyvern Lord" in u.can:
            taken = {(o.x, o.y) for o in s.live(True) + s.live(False) if o is not u}
            return [(x, y) for x in range(W) for y in range(H) if abs(x - u.x) + abs(y - u.y) <= u.mv and (x, y) not in taken | PILLARS]
        tiles = super().reach(u)
        if "Wyvern Lord" in s.shared and not u.foe:  # over anything, if they land around the Lord
            taken = {(o.x, o.y) for o in s.units if o.hp > 0} | PILLARS | set(tiles)
            tiles += [(x, y) for x in range(W) for y in range(H) if abs(x - u.x) + abs(y - u.y) <= u.mv and (x, y) not in taken and s.near_lord(u, x, y)]
        return tiles

    def path(s, u, to):
        """The tiles u walks through to get there, without its own."""
        taken = {(o.x, o.y): o.foe for o in s.units if o.hp > 0 and o is not u}
        before, edge = {(u.x, u.y): None}, [(u.x, u.y)]
        while edge and to not in before:
            after = []
            for x, y in edge:
                for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if p not in before and p not in PILLARS and 0 <= p[0] < W and 0 <= p[1] < H and taken.get(p, u.foe) == u.foe:
                        before[p] = (x, y)
                        after.append(p)
            edge = after
        steps = []
        while to is not None and to != (u.x, u.y):
            steps.append(to)
            to = before.get(to)
        return steps[::-1]

    # Damage and luck

    def cover(s, b):
        """How much less b is hurt because of who stands beside them. None: not at all hurt."""
        if b.foe:
            return 0
        beside = [u for u in s.live(False) if u is not b and gap(u, b) == 1]
        if any("General" in u.free for u in beside):
            return None
        own = s.sturdy * s.has(b, "General")
        return own + max((3 if s.has(u, "General") else 2 if s.has(u, "Shield") else 0 for u in beside), default=0)

    def guard(s, a, b):
        """What b's defense or resistance takes off a hit by a."""
        return b.res if a.k == "magic" else b.df

    def extra(s, a, b):
        """More damage for one of yours, for whoever builds on these rules."""
        return 0

    def full(s, a, b):
        cover = s.cover(b)
        arrow = a.k.endswith("bow")
        if cover is None or arrow and "Wyvern Lord" in b.free:
            return 0
        more = a.boost + EDGE * (a.left > 0)
        if not a.foe:
            more += s.extra(a, b)
            if s.banner:
                more += s.banner * any("Valkyrie" in u.free or s.has(u, "Valkyrie") and gap(u, a) == 1 for u in s.live(False) if u is not a)
            more += 3 * (s.has(a, "Crusher") and not b.hit and not s.theirs)
            if s.has(a, "Spear") and gap(a, b) == 1:
                more += 3 * any((u.x, u.y) == (2 * b.x - a.x, 2 * b.y - a.y) for u in s.live(a.foe) if u is not a)
            if s.has(a, "Berserker"):
                more += max(0, a.max - a.hp) // 4
            if s.has(a, "Warrior"):
                more += s.swarm * sum(gap(a, f) == 1 for f in s.live(not a.foe))
            if s.has(a, "Great Knight"):
                more += a.rode
            if s.has(a, "Ranger"):
                more += 4 * (b.still or "lured" in b.tr or bool(b.hit - {s.units.index(a)}))
            if "Hero" in a.free:
                more += max(0, s.roar - 5)
        more += CRACK * ("cracked" in b.tr) + 5 * (arrow and s.has(b, "Wyvern Lord")) - cover
        d = max(s.min_damage, a.pow + more - s.guard(a, b))
        return (d + 1) // 2 if "blinded" in a.tr else d

    def luck(s, a, b):
        more = 0
        if not a.foe:
            helpless = not b.ans or b.off or not s.in_range(b.k, gap(a, b))
            more = KEEN * (s.has(a, "Blade")) + 15 * (s.has(a, "Swordmaster")) + 10 * (s.has(a, "Archer") and b.hp < b.max)
            more += 10 * (s.has(a, "Sniper") and helpless) + s.extra_luck
        luck = super().luck(a, b) + more
        return luck if s.ceiling is None else min(luck, s.ceiling)

    def times(s, a):
        return 3 if s.has(a, "Swordmaster") else 2

    def forecast(s, a, x, y, b, reply=False):
        was = a.x, a.y, a.rode
        if (x, y) != (a.x, a.y):
            a.x, a.y, a.rode = x, y, abs(x - a.x) + abs(y - a.y)
        seen = super().forecast(a, x, y, b, reply)
        a.x, a.y, a.rode = was
        return seen

    # What a hit sets off

    def cheer(s, n):
        """Roar you earn. Hitting back never pays, and the rivals' turn pays only if someone of yours attacked before it."""
        if s.back or s.theirs and not s.attacked:
            return
        s.roar = min(10, s.roar + n)
        s.cheered |= n > 0

    def harm(s, b, d, by=None):
        """Damage to a rival that isn't a blow. by: whoever dealt it with a hit, and so downs them."""
        if b.hp <= 0 or d <= 0:
            return
        if by:
            s.drain(by, min(d, b.hp))
            if s.record:
                s.record.blow(s.units.index(by), s.units.index(b), b.hp, d)
        b.hp -= d
        if b.hp <= 0:
            s.cheer(s.pays(b) * (1 + (by is not None and s.has(by, "Hero"))))
            if by:
                by.downs += 1
                s.bless(by)

    def bless(s, a):
        """A Bishop downed someone."""
        if s.has(a, "Bishop"):
            for f in s.live(False):
                if gap(f, a) <= 2:
                    f.hp = max(f.hp, min(f.max, f.hp + 5))

    def drain(s, a, dealt):
        if "Druid" in a.free:
            a.hp = max(a.hp, min(MOST_HEALTH, a.hp + dealt))
        elif s.has(a, "Druid"):
            a.hp = max(a.hp, min(a.max, a.hp + dealt // 2))

    def trouble(s, b, kind, turns=2):
        """Put a trouble on a rival. The third different one undoes them, as in Dirty Tricks."""
        if b.hp <= 0:
            return
        b.tr = {**b.tr, kind: turns}
        if s.undo and len(b.tr) > 2:
            b.tr = {}
            s.cheer(2)
            s.harm(b, s.undo)

    def element(s, b, kind):
        if kind == "spark":
            near = [f for f in s.live(True) if f is not b and gap(f, b) < 3]
            if near:
                f = min(near, key=lambda f: (gap(f, b), f.hp))
                s.harm(f, SPARK)
                s.trouble(f, "shocked")
        s.trouble(b, ELEMENTS[kind], 1 + s.theirs if kind == "frost" else 2)

    def disarm(s, by, b):
        if s.has(by, "Rogue") and not b.bare and b.hp > 0 and ("Rogue" in by.free or not by.robbed):
            b.bare, by.robbed = True, True
            b.k, b.pow = "fists", max(0, b.pow - BARE)  # Tyler: a disarmed archer can't keep shooting

    def touch(s, a, b):
        """Everything a's hit leaves on b besides damage."""
        if b.hp > 0 and s.has(a, "Mage"):
            b.ember = 2
        if s.has(a, "Mage Knight") and not (s.carry == "first" and a.stormed):
            if "Mage Knight" in a.free and not (s.one_storm and a.stormed):
                a.stormed = True
                jump = any(f is not b and gap(f, b) < 3 for f in s.live(True))
                for kind in ELEMENTS if s.storm > 2 else ("fire", "spark" if jump else "frost"):
                    s.element(b, kind)
            else:  # * spark if it can jump, frost for whoever can't already reach somebody, else fire
                a.stormed = True
                close = any(s.in_range(b.k, gap(u, b)) for u in s.live(False))
                jump = any(f is not b and gap(f, b) < 3 for f in s.live(True))
                liked = ["spark"] * jump + (["fire", "frost"] if close else ["frost", "fire"])
                b.last = next(kind for kind in liked if s.carry != "fresh" or kind != b.last)
                s.element(b, b.last)
        s.disarm(a, b)
        if "Ranger" in a.free and not a.held_one:
            a.held_one = True
            s.trouble(b, "held", 1 + s.theirs)

    def spread(s, a, b, hurt, crit, reply):
        """Whom else a's hit on b strikes, and for how much."""
        others = [f for f in s.live(True) if f is not b]
        beside = [f for f in others if gap(f, b) == 1]
        out = {}
        if crit and "Swordmaster" in a.free:
            out.update({f: s.full(a, f) for f in beside})
        if not reply and "Warrior" in a.free:
            out.update({f: s.full(a, f) for f in others if gap(f, a) == 1})
        if not reply and "Great Knight" in a.free and gap(a, b) == 1:  # * the rival they hit, and two tiles more behind
            dx, dy = b.x - a.x, b.y - a.y
            out.update({f: s.full(a, f) for f in others if (f.x, f.y) in ((b.x + dx, b.y + dy), (b.x + 2 * dx, b.y + 2 * dy))})
        if s.has(a, "Sage") and beside:  # * a legend's patch also takes half
            for f in beside if "Sage" in a.free else [min(beside, key=lambda f: f.hp)]:
                out[f] = max(out.get(f, 0), hurt // 2)
        return out

    def blow(s, a, b, reply):
        before, dead, saved, lost = b.hp, s.dead, s.saved, s.first_lost
        s.back = reply and not a.foe
        hurt, crit = super().blow(a, b, reply)
        if s.missed:
            s.back = False
            return hurt, crit
        if a.foe:
            if b.hp <= 0:
                b.lost = s.dead > dead
                stands = "Berserker" in b.free and s.roar >= 8
                if stands or b.raised:
                    s.dead, s.saved, s.first_lost, b.lost = dead, saved, lost, False
                if stands:
                    b.hp = 1
            return hurt, crit
        b.hit |= {s.units.index(a)}
        down = b.hp <= 0
        a.downs += down
        if down:
            s.bless(a)
        if s.has(a, "Hero") and not reply:
            s.cheer(int(crit and not s.paid) + (down and s.pays(b)))
        s.drain(a, min(before, hurt))
        out = s.spread(a, b, hurt, crit, reply)
        s.touch(a, b)
        kind = a.ench
        if a.left:
            a.left -= 1
            s.element(b, kind)
        for f, d in out.items():
            s.harm(f, d, a)
            f.hit |= {s.units.index(a)}
            if s.has(a, "Sage"):
                s.touch(a, f)
                if kind:
                    s.element(f, kind)
        if not a.left:
            a.ench = None
        s.back = False
        return hurt, crit

    # Tricks done on the side: traps, enchantments and curses

    def roads(s):
        """Tiles the rivals mean to cross, most crossed first, as things stand."""
        count = {}
        for r in s.live(True):
            if not r.still:
                _, x, y, _ = s.best(r)
                for p in s.path(r, (x, y)):
                    count[p] = count.get(p, 0) + 1
        return sorted(count, key=lambda p: (-count[p], p))

    def tricks(s, u, x, y, b):
        """What u could do on the side from there, the usual choice first: (kind, a unit's place or a tile)."""
        can = s.powers(u, x, y)
        near = lambda f: abs(f.x - x) + abs(f.y - y) <= TRICK_RANGE
        out = []
        if "Trapper" in can and sum(t[3] == s.units.index(u) for t in s.traps) < TRAPS:
            taken = {(f.x, f.y) for f in s.units if f.hp > 0 and f is not u} | {t[:2] for t in s.traps} | {(x, y)}
            tiles = [p for p in s.roads() if abs(p[0] - x) + abs(p[1] - y) <= TRICK_RANGE and p not in taken]
            out += [(kind, p) for p in tiles[:3] for kind in ("spikes", "snare")]
        if "Hexer" in can:
            foes = sorted((f for f in s.live(True) if near(f)), key=lambda f: (f is not b, -f.pow))[:3]
            out += [(kind, s.units.index(f)) for f in foes for kind in HEXES if kind not in f.tr]
        if "Enchanter" in can:
            far = "Valkyrie" in u.free
            friends = sorted((f for f in s.live(False) if f is not u and (far or near(f)) and not f.left), key=lambda f: (f.gone, -f.pow))[:3]
            out += [(kind, s.units.index(f)) for f in friends for kind in ELEMENTS]
        return out

    def do_trick(s, u, trick):
        kind, to = trick
        if s.record:
            s.record.used(kind)
        if kind in ("snare", "spikes"):
            s.traps += ((*to, kind, s.units.index(u)),)
            return
        f = s.units[to]
        if f.hp <= 0:
            return
        everyone = [f]
        beside = [o for o in s.live(f.foe) if o is not f and o is not u and gap(o, f) == 1]
        if s.has(u, "Sage") and beside:
            everyone += beside if "Sage" in u.free else [max(beside, key=lambda o: o.pow)]
        for f in everyone:
            if kind in HEXES:
                s.trouble(f, kind)
            else:
                f.ench, f.left = kind, s.charges

    walls = 2  # * how much your side likes a tile beside a Shield or General, or beside whom one protects

    def pull(s, u, x, y):
        if u.foe:
            return 0
        beside = [f for f in s.live(False) if f is not u and abs(f.x - x) + abs(f.y - y) == 1]
        wall = lambda f: bool((f.can | (s.shared if s.near_lord(f) else set())) & {"Shield", "General"})
        return 2 * s.near_lord(u, x, y) + s.walls * sum(wall(f) or wall(u) for f in beside) + 3 * (s.has(u, "Valkyrie") and any(s.banner or not f.gone for f in beside))

    # Instead of attacking: healing, and getting people up

    def helped(s, u, x, y, friend):
        """Whom u's healing from there reaches, aimed at this friend."""
        if s.has(u, "Bishop"):
            return [f for f in s.live(False) if f is not u and abs(f.x - x) + abs(f.y - y) <= 2]
        return [friend]

    def options(s, u):
        if u.foe:
            top = super().options(u)
            if "lured" in u.tr:  # * chases the nearest Hexer
                bait = [f for f in s.live(False) if s.has(f, "Hexer")]
                if bait:
                    b = min(bait, key=lambda f: gap(f, u))
                    x, y = min(s.reach(u), key=lambda p: abs(p[0] - b.x) + abs(p[1] - b.y))
                    return {b: top[b]} if b in top else {None: (0, x, y, None)}
            return top
        safe = [f for f in s.live(True) if f.ans] if "Wyvern Lord" in u.free else []
        for f in safe:
            f.ans = False
        top = super().options(u)
        for f in safe:
            f.ans = True
        lent = s.shared - u.can if u is not s.units[0] else frozenset()
        if "Sniper" in lent:  # one tile more with any weapon, from around the Lord
            plain = s.in_range
            s.in_range = lambda k, gap: plain(k, gap) or gap > 1 and plain(k, gap - 1)
            s.around = True
            more = super().options(u) if s.reach(u) else {}
            del s.in_range
            s.around = False
            top.update({b: m for b, m in more.items() if b is not None and (b not in top or m[0] > top[b][0])})
        if not (u.can | lent) & {"Surgeon", "Necromancer", "Bishop"}:
            return top
        tiles = {}
        foes = s.live(True)
        for x, y in s.reach(u):
            tiles[x, y] = -.6 * sum(abs(f.x - x) + abs(f.y - y) <= f.mv + (2 if f.k in ("bow", "magic") else 1) for f in foes)

        def offer(b, worth, far, power):
            fit = [(v + worth, x, y, b) for (x, y), v in tiles.items() if power in s.powers(u, x, y) and abs(b.x - x) + abs(b.y - y) <= far and (x, y) != (b.x, b.y)]
            if fit:
                top[b] = max(fit, key=lambda move: move[0])

        if "Surgeon" in u.can | lent:
            far = 99 if "Valkyrie" in u.free else 2 if s.has(u, "Bishop") else 1
            for f in s.live(False):
                if f is not u and f.hp < f.max:
                    offer(f, 20 + .8 * min(u.pow if "Surgeon" in u.can else 5, f.max - f.hp), far, "Surgeon")
        free = lambda f: all((o.x, o.y) != (f.x, f.y) for o in s.units if o.hp > 0)
        down = [f for f in s.units if f.hp <= 0 and free(f)]
        dead = [f for f in down if (f.foe or f.raised) and s.corpse(f)]
        busy = any(f.raised and f.hp > 0 for f in s.units)
        if "Necromancer" in u.can | lent and dead and not (busy if "Necromancer" in u.free else u.used or busy and "Necromancer" in s.shared):
            offer(max(dead, key=lambda f: f.pow + f.max / 2), 35, 3, "Necromancer")
        fallen = [f for f in down if not f.foe and not f.raised]
        if "Bishop" in u.free and fallen and not u.mercy:
            offer(max(fallen, key=lambda f: f.pow + f.max / 2), 40, 2, "Bishop")
        return top

    def corpse(s, f):
        """Could a Necromancer raise this fallen rival?"""
        return True

    def help(s, u, b):
        if b.hp > 0:
            for f in s.helped(u, u.x, u.y, b):
                f.hp = max(f.hp, min(f.max, f.hp + (u.pow if "Surgeon" in u.can else 5)))  # 5 + Pow, which is what the weapon makes it
            return
        b.hp, b.off, b.br, b.tr, b.ember = max(1, b.max // 2), False, False, {}, 0
        if b.foe or b.raised:
            b.foe, b.raised, b.gone, u.used = False, True, True, True
        else:
            u.mercy = True
            s.dead -= b.lost
            s.saved -= not b.lost
            if b is s.units[0] and b.lost:
                s.first_lost = False
            b.lost = False

    # A turn

    def act(s, u, move, trick=None):
        """trick: what to do on the side. None: the usual choice. A Paladin's can be "stay", to not ride on."""
        _, x, y, b = move
        if u.foe:
            return s.march(u, move)
        if s.either and b is not None and trick != "stay" and s.powers(u, x, y) & {"Hexer", "Enchanter"}:
            if trick is None:
                trick = "stay"
            else:
                b = None
            did = "attacks" if trick == "stay" else "tricks"
            s.notes[did] = s.notes.get(did, 0) + 1
        kind = b is not None and (not b.foe or b.hp <= 0)  # healing a friend, or getting someone up
        u.rode, u.downs = abs(x - u.x) + abs(y - u.y), 0
        rest = u.mv if s.long_ride else u.mv - u.rode
        u.x, u.y = x, y
        if trick is None:
            trick = next(iter(s.tricks(u, x, y, b)), None)
        if trick and trick != "stay":
            s.do_trick(u, trick)
        goes = s.has(u, "Assassin")
        if kind:
            u.off, u.br, u.gone = False, False, True
            s.help(u, b)
        elif b is not None and b.hp <= 0:  # the trick already downed them
            u.off, u.br, u.gone = False, True, True
        else:
            s.strike(u, x, y, b)
            if b is not None and u.hp > 0 and s.has(u, "Paladin") and trick != "stay" and s.live(True):
                s.ride_on(u, b, rest)
        u.rode = 0
        if not s.banner and s.has(u, "Valkyrie") and u.hp > 0:  # * whoever hits hardest of those yet to act
            near = [f for f in s.live(False) if f is not u and not f.gone and ("Valkyrie" in u.free or gap(f, u) == 1)]
            if near:
                max(near, key=lambda f: f.pow).boost = 3
        if u.downs and u.hp > 0 and goes and s.goes_again(u):
            u.gone = False

    def goes_again(s, u):
        """An Assassin's extra go. Shared, it is one a turn for whoever earns it first, the Lord among them."""
        if "Assassin" in u.free:
            return True
        if "Assassin" in u.can and not ("Assassin" in s.shared and u is s.units[0]):
            fresh, u.again = not u.again, True
        else:
            fresh, s.team_went = not s.team_went, True
        return fresh

    def strike(s, u, x, y, b):
        safe = b is not None and "Wyvern Lord" in u.free and b.ans
        if safe:
            b.ans = False
        super().act(u, (0, x, y, b))
        if safe:
            b.ans = True

    def ride_on(s, u, b, rest):
        """Move with what is left. A legend first looks for someone else to hit on the way."""
        speed, u.mv, u.rode = u.mv, max(0, rest), 0
        if "Paladin" in u.free:
            others = [m for t, m in s.options(u).items() if t is not None and t is not b and t.foe and t.hp > 0]
            if others:
                _, x, y, t = max(others, key=lambda m: m[0])
                if s.record:
                    s.record.used("ride on")
                s.strike(u, x, y, t)
                u.mv = speed
                return
        foes, friends = s.live(True), [f for f in s.live(False) if f is not u]

        def risk(p):
            near = [abs(f.x - p[0]) + abs(f.y - p[1]) for f in foes]
            return (sum(d <= f.mv + (2 if f.k in ("bow", "magic") else 1) for d, f in zip(near, foes)),
                    sum(abs(f.x - p[0]) + abs(f.y - p[1]) for f in friends), p != (u.x, u.y))

        u.x, u.y = min(s.reach(u), key=risk)
        u.mv = speed

    def sprung(s):
        """A rival stepped on a trap."""
        s.cheer(1)

    def march(s, u, move):
        """A rival's move, over whatever is hidden on the road."""
        _, x, y, b = move
        traps = {t[:2]: t for t in s.traps}
        if traps and (x, y) != (u.x, u.y):
            for p in s.path(u, (x, y)):
                if p not in traps:
                    continue
                _, _, kind, whose = traps[p]
                s.traps = tuple(t for t in s.traps if t[:2] != p)
                s.sprung()
                s.harm(u, SNARE if kind == "snare" else SPIKES)
                s.disarm(s.units[whose], u)
                if kind == "snare":
                    s.trouble(u, "held")
                if u.hp <= 0:
                    u.x, u.y, u.gone = *p, True
                    return
                if kind == "snare":
                    u.x, u.y = p
                    b = s.near_enough(u)
                    x, y = p
                    break
        super().act(u, (0, x, y, b))

    def near_enough(s, u):
        """Whom a rival stopped short can still hit from where it stands, if anyone."""
        fit = [f for f in s.live(False) if s.in_range(u.k, gap(f, u))]
        return min(fit, key=lambda f: f.hp - s.full(u, f), default=None)

    def side(s, foe):
        if not foe:
            return super().side(foe)
        s.theirs = True
        for u in s.units:
            u.boost = 0
        for f in s.live(True):
            if "burning" in f.tr:
                s.harm(f, FIRE)
            s.harm(f, f.ember)
            f.ember = 0
        super().side(foe)
        s.theirs = s.team_went = False
        for u in s.units:
            u.tr = {k: t - 1 for k, t in u.tr.items() if t > 1}
            u.hit, u.held_one, u.stormed, u.again = frozenset(), False, False, False

    def choose(s, ready):
        """The best move, then the best trick to go with it."""
        unit, move = super().choose(ready)
        more = s.tricks(unit, *move[1:])
        can = s.powers(unit, *move[1:3])
        if s.either and can & {"Hexer", "Enchanter"} and move[3] is not None and more:
            more = ["stay"] + more
        if "Paladin" in can and move[3] is not None and move[3].foe:
            more = [None, "stay"]
        if len(more) < 2:
            return unit, move
        seeds = [s.plan_rnd.random() for _ in range(3)]
        return unit, move, max(more, key=lambda trick: s.outlook(seeds, unit, move, trick))


# The fights

def person(r, stats, weapon, move, can=(), free=(), powers=True):
    """One of yours, in the order Gladiator wants, with the board left out."""
    if "Sniper" in can and powers:
        weapon = "farbow" if "Sniper" in free else "longbow"
    return (weapon, stats["hp"] + r.randint(-1, 1), stats["pow"] + PLAIN + r.randint(-1, 1), stats["def"], stats["skl"], move,
            stats["spd"], stats["res"], can if powers else (), free if powers else ())


def build(starter, first=None, second=None, legend=None):
    """A fighter as (level, starter, first, second, legend), whose level is as high as the choices made."""
    return (9 if legend else 6 if second else 3 if first else 1, starter, first, second, legend)


def everyone(level):
    """Every different fighter there is at a level."""
    if level == 1:
        return [build(s) for s in PATHS]
    if level == 3:
        return [build(s, a) for s, three in PATHS.items() for a in three]
    pairs = [(s, a, b) for s, three in PATHS.items() for a in three for b in three if a != b]
    return [build(*p) for p in pairs] if level == 6 else [build(*p, free) for p in pairs for free in p[1:]]


def recruit(r, who, powers=True, without=None):
    """powers: whether tricks and class powers work. without: "second" or "legend", to leave out just what that step added."""
    level, starter, first, second, legend = who
    first = first or PATHS[starter][0]
    stats = BUILDS[starter, first, second or next(c for c in PATHS[starter] if c != first)][f"level{level}"]
    can = tuple(c for c in who[1:4] if c)
    move = MOVE[(first if level > 1 else starter)]
    can = can[:2] if without == "second" else can
    return person(r, stats, WEAPON.get(starter, "magic"), move, can, (legend,) if legend and without != "legend" else (), powers)


def matchup(seed, team, bout, tough, off=(), without=None, ordinary=None, bonus=False, ward=WARD):
    """team: who fights on your side, None for a random fighter of the same level as the first. One to four of them.

    off: places in the team whose tricks and powers are switched off, leaving only their stats.
    without: what the first fighter lacks, see recruit. bonus: the first is a Warlord, stronger for each empty place.
    ward: the resistance of rivals who hold weapons, as a share of their defense.
    ordinary: meet this many ordinary gladiators, not a captain with three or four.
    """
    r = random.Random(seed)
    spots = [[(x, y) for x in cols for y in range(H) if (x, y) not in PILLARS] for cols in ((1, 2), (5, 6))]
    level = team[0][0] if team[0] else 1
    fill = [r.choice(everyone(level)) for _ in team]
    dice = [random.Random(seed * 31 + i) for i in range(len(team))]  # so a class never changes the luck of the others
    yours = [recruit(d, who or other, i not in off, None if i else without) for i, (d, who, other) in enumerate(zip(dice, team, fill))]
    if bonus and len(team) < 4:
        lord = list(yours[0])
        for i, extra in zip((1, 2, 6, 3), PROPOSED[bout][3 - len(team)]):
            lord[i] += extra
        yours[0] = tuple(lord)
    count = ordinary + 1 if ordinary else r.choice((4, 5))
    kinds = pick(r, count)
    theirs = [fighter(r, [round(v * tough) for v in (RIVAL if i else CAPTAIN)[bout]], k) for i, k in enumerate(kinds)]
    theirs = [(*f[:-1], round(f[3] * (1.5 if f[0] == "magic" else ward))) for f in theirs]
    tiles = r.sample(spots[0], 4), r.sample(spots[1], count)
    if ordinary:
        theirs, tiles = theirs[1:], (tiles[0], tiles[1][1:])
    return [(*f[:6], False, x, y, *f[6:]) for f, (x, y) in zip(yours, tiles[0])] + [
        (*f[:6], True, x, y, *f[6:]) for f, (x, y) in zip(theirs, tiles[1])]


class ClassRules(Rules):
    """COMBAT.md's rules, with nobody more precious than the rest."""

    def start(self, fight):
        super().start(fight)
        fight.precious = 0


def fight_of(seed, team, tough, changes=None, planner=True, bout=None, shared=None, **options):
    """shared: what the first fighter, as a support Lord, shares. () for a Lord who shares nothing."""
    f = ClassFight(matchup(seed, team, bout or BOUT[team[0][0]], tough, **options), ClassRules(), seed * 7 + 1, planner)
    if shared is not None:
        f.shared, f.precious = frozenset(shared), 40  # the run ends with the Lord
    for name, value in (changes or {}).items():
        setattr(f, name, value)
    return f


# The comparisons

def _play(job):
    seed, team, tough, changes, planner, options = job
    return fight_of(seed, team, tough, changes, planner, **options).play()


def play(pool, teams, n, tough=None, changes=None, planner=True, first=0, **options):
    """The results of each team over the same n fights: [[result, ...], ...]."""
    jobs = [(first + i, team, tough or EVEN[team[0][0]], changes, planner, options) for team in teams for i in range(n)]
    flat = pool.map(_play, jobs, chunksize=4)
    return [flat[i : i + n] for i in range(0, len(flat), n)]


def won(results):
    return [q["win"] for q in results]


def even_out(pool, level, n=240, target=0.6):
    """How tough rivals must be for a team of random fighters to win about 60%."""
    r = random.Random(level)
    whos = [r.choice(everyone(level)) for _ in range(n)]

    def rate(tough):
        jobs = [(i, (who, None, None, None), tough, None, True, {}) for i, who in enumerate(whos)]
        return mean(won(pool.map(_play, jobs, chunksize=4)))

    low, high = 0.5, 3
    for _ in range(6):
        middle = (low + high) / 2
        low, high = (middle, high) if rate(middle) > target else (low, middle)
    return round((low + high) / 2, 2)


def called(who):
    """A fighter's name, such as "Blade, Swordmaster + Assassin, legend Assassin"."""
    _, starter, first, second, legend = who
    return starter + (f", {first}" if first else "") + (f" + {second}" if second else "") + (f", legend {legend}" if legend else "")


def print_places(pool, whos, n, without, **options):
    """Each fighter in the same place of the same teams, against the average of them all, and what their powers add."""
    rows = {who: won(results) for who, results in zip(whos, play(pool, [(who, None, None, None) for who in whos], n, **options))}
    less = {"off": (0,)} if without == "all" else {"without": without}
    bare = dict(zip(whos, map(won, play(pool, [(who, None, None, None) for who in whos], n, **options, **less))))
    typical = [mean(row[i] for row in rows.values()) for i in range(n)]
    print(f"{'':48}{'won (against the average here)':>32}{'without ' + {'all': 'any powers', 'second': 'the second power', 'legend': 'the legend power'}[without]:>32}")
    for who, row in sorted(rows.items(), key=lambda item: -sum(item[1])):
        print(f"{called(who):48}{versus(row, typical):>32}{versus(bare[who], row):>32}")


def print_alone(pool, n):
    """How far someone has come: one fighter alone against the ordinary gladiators of the first circuit."""
    print(f"{'level':>6}" + "".join(f"{f'against {k}':>12}" for k in (1, 2, 3, 4)))
    for level in LEVELS:
        whos = random.Random(level).choices(everyone(level), k=n)
        rates = [mean(won(pool.map(_play, [(i, (who,), 1, None, True, {"bout": 1, "ordinary": k}) for i, who in enumerate(whos)]))) for k in (1, 2, 3, 4)]
        print(f"{level:>6}" + "".join(f"{rate:>12.0%}" for rate in rates), flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description="Put each class in the same place of the same teams, and see who wins more.")
    cli.add_argument("level", type=int, choices=LEVELS, nargs="?", default=1)
    cli.add_argument("fights", nargs="?", type=fights, default=100, help="for each fighter. 100 at level 1 takes about 2 minutes on 4 cores")
    cli.add_argument("--of", choices=PATHS, help="only what this starter becomes")
    cli.add_argument("--without", choices=("all", "second", "legend"), default="all", help="compare with the same fighter missing this")
    cli.add_argument("--no-ceiling", action="store_true", help="crit chances may pass 75%%")
    cli.add_argument("--undo", type=int, default=UNDO, help="damage of a third trouble, 0 for none")
    cli.add_argument("--ward", type=float, default=WARD, help="resistance of rivals who hold weapons, as a share of their defense")
    cli.add_argument("--tough", type=float, help="multiply the rivals' stats by this, instead of evening fights out")
    cli.add_argument("--alone", action="store_true", help="one fighter at each level against ordinary gladiators of the first circuit")
    cli.add_argument("--even-out", action="store_true", help="work out this level's EVEN again, about a minute and a half")
    args = cli.parse_args()
    with Pool() as pool:
        if args.even_out:
            print({args.level: even_out(pool, args.level)})
        elif args.alone:
            print_alone(pool, args.fights)
        else:
            whos = [who for who in everyone(args.level) if args.of in (None, who[1])]
            changes = {"undo": args.undo, "ceiling": None if args.no_ceiling else CEILING}
            print_places(pool, whos, args.fights, args.without, tough=args.tough, changes=changes, ward=args.ward)
