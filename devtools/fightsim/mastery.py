"""Weapon mastery over whole runs, with steel as the floor: does it help, and whom? Run: python3 mastery.py --help

After 3 fights with a kind of weapon a fighter does 2 more damage with it, and after 6 they get that weapon's perk as well.
Here weapons are won one by one, belong to somebody and wear out, so changing to another kind is a real choice. runs.py only
adds the same attack to everyone. Tiers, odds and what lasts how long are from docs/arena/REWARDS.md. Guesses are marked *.

Left out: a perk for magic (none is proposed), swapping weapons during a fight, the shop, killer and trick weapons, charms.
"""

import argparse
import random
from dataclasses import replace
from math import sqrt
from multiprocessing import Pool
from statistics import mean, variance

import chants
import lives
import runs
import stages
from chants import change
from classes import DATA, PATHS, WEAPON, gap
from fight import H, PILLARS, W, Fight, Misses, fights
from warlord import survived

STEPS = (3, 6)  # fights with a kind before each step
HIT, KEEN, BACK, PIERCE = 2, 10, 5, 3  # * the first step's damage, then the perks: a sword's crit, a lance hitting back, defense a bow ignores
PERK = 2  # * what a fighter thinks a perk is worth, in damage, when picking a weapon
# What a lance's perk could be. "through" also hits the rival right behind, "first" strikes an attacker before they do
AXES = {"shove": 0, "+10 hit": 10, "+15 hit": 15, "+20 hit": 20}  # and an axe's: a shove, or more hit, which only counts when hits can miss
LANCES = ("back", "through, half", "through", "first")
STEEL = 3  # attack over the plain weapon that classes.py assumes
TIERS = (0, 2, 5, 6)  # attack over steel: steel, fine, silver, brave (* a second blow isn't played)
LASTS = 3  # fights a better weapon lasts
# In percent, for the reward of each fight: steel, fine, silver, brave
ODDS = ((70, 30, 0, 0), (55, 42, 3, 0), (40, 52, 8, 0), (28, 57, 15, 0), (18, 57, 23, 2), (10, 54, 32, 4), (5, 48, 40, 7), (0, 42, 48, 10))
PACK = .5  # * how often a win pays a pack of two weapons, one of three to pick from
MAGIC = ("anima", "light", "dark")
BRINGS = {c["name"]: tuple(w.lower() for w in c["weapons"] if w != "Staff") for c in DATA["classes"]}
# How tough the rivals of each fight are now that everyone has steel. From --tune
TOUGH = (.62, .76, 1.42, 1.17, 1.48, 1.67, 1.4, 1.29, 1.58)

GRAZES, MISSES = TOUGH, (.64, .83, 1.44, 1.23, 1.48, 1.67, 1.33, 1.26, 1.6)  # the same for hits that can miss. From --tune --rule misses
RULES = {"grazes": None, "misses": Misses(), "misses, always possible": Misses(sure=False)}


def use(rule):
    """Play by this rule from now on, against rivals tuned for it. A pool needs this as its initializer."""
    global TOUGH
    Fight.misses = RULES[rule]
    TOUGH = GRAZES if rule == "grazes" else MISSES
    chants.TOUGH.update(PERKS[rule != "grazes"])


def step(fights):
    return sum(fights >= need for need in STEPS)


def kinds(who, level):
    """What they can use, their first weapon first. A second class brings its power but no weapons."""
    return tuple(dict.fromkeys(BRINGS[who[0]] + (BRINGS[who[1]] if level >= 3 else ())))


def someone(f):
    return f.who or stages.someone(random.Random(f.seed))


def new_weapon(starter, first):
    return len(kinds((starter, first), 3)) > len(BRINGS[starter])


class MasterFight(runs.RunFight):
    trained = ()  # for each of yours, their weapon and its step
    lance, axe = "back", "shove"  # their perks, see LANCES and AXES
    landed = False  # has the one who is attacking hit?
    line = None  # look only at the tiles from which a lance runs through this rival

    def skill(s, u, kind=None):
        """u's step with the weapon in hand, or 0 if it isn't this kind."""
        i = s.units.index(u)
        held, at = s.trained[i] if i < len(s.trained) else (None, 0)
        return at * (kind is None or kind == held)

    def extra(s, a, b):
        return super().extra(a, b) + HIT * (s.skill(a) > 0) + BACK * (s.back and s.lance == "back" and s.skill(a, "lance") > 1)

    def guard(s, a, b):
        guard = super().guard(a, b)
        return guard - min(guard, PIERCE) * (s.skill(a, "bow") > 1)

    def chance(s, a, b):
        shown = super().chance(a, b)
        return min(100, shown + AXES[s.axe]) if s.skill(a, "axe") > 1 else shown

    def luck(s, a, b):
        s.extra_luck = KEEN * (s.skill(a, "sword") > 1)
        luck = super().luck(a, b)
        s.extra_luck = 0
        return luck

    def strike(s, u, x, y, b):
        s.landed = False
        super().strike(u, x, y, b)
        if s.landed and b is not None and u.hp > 0 and b.hp > 0 and s.axe == "shove" and s.skill(u, "axe") > 1 and gap(u, b) == 1:
            s.shove(u, b)

    # What a lance could do instead of hitting back harder

    def behind(s, x, y, b):
        """The rival right behind b, seen from there."""
        return next((f for f in s.live(True) if (f.x, f.y) == (2 * b.x - x, 2 * b.y - y)), None) if abs(b.x - x) + abs(b.y - y) == 1 else None

    def share(s, damage):
        return damage // 2 if s.lance == "through, half" else damage

    def runs_through(s, u):
        return s.lance.startswith("through") and not u.foe and s.skill(u, "lance") > 1

    def spread(s, a, b, hurt, crit, reply):
        out = super().spread(a, b, hurt, crit, reply)
        f = s.behind(a.x, a.y, b) if s.runs_through(a) and not reply else None
        if f:
            out[f] = max(out.get(f, 0), s.share(s.full(a, f)))  # never a graze or a critical
        return out

    def reach(s, u):
        tiles = super().reach(u)
        return [p for p in tiles if s.behind(*p, s.line)] if s.line else tiles

    def options(s, u):
        top = super().options(u)
        if s.line or not s.runs_through(u):
            return top
        for b in [b for b in top if b is not None and b.foe and b.hp > 0]:
            s.line = b
            move = super().options(u).get(b) if s.reach(u) else None
            s.line = None
            if move:
                f = s.behind(*move[1:3], b)
                more = s.share(s.full(u, f))
                lands = s.forecast(u, *move[1:3], b)[2] / 100 if s.misses else 1  # a graze runs through too
                v = round(move[0] + lands * (more + 15 * (more >= f.hp)), 6)
                if v > top[b][0]:
                    top[b] = (v, *move[1:])
        return top

    def blow(s, a, b, reply):
        if a.foe and not reply and s.lance == "first" and s.skill(b, "lance") > 1 and b.ans and not b.off and s.in_range(b.k, gap(a, b)):
            b.ans = False
            s.blow(b, a, True)
            if a.hp <= 0:
                return 0, False
        out = super().blow(a, b, reply)
        s.landed |= not a.foe and not reply and not s.missed
        return out

    def shove(s, u, b):
        """* One tile straight away, after the exchange. Against something solid they lose their balance instead, as COMBAT.md suggests."""
        to = x, y = 2 * b.x - u.x, 2 * b.y - u.y
        if 0 <= x < W and 0 <= y < H and to not in PILLARS and all((o.x, o.y) != to for o in s.units if o.hp > 0):
            b.x, b.y = to
        else:
            b.off, b.br = True, False


def unit(f, fight, case, noble, kind=None):
    """As the engine wants them, holding their best weapon of this kind (None: whichever hits hardest)."""
    kind = kind or Drill(steps=0).pick(f, fight)
    tier = max((t for k, t, _ in f.arms if k == kind), default=0)
    made = stages.member(random.Random(f.seed), fight + f.lessons, case.powers, STEEL + TIERS[tier], noble and fight == 9, someone(f))
    bow = made[0] if made[0].endswith("bow") else "bow"  # a Sniper's reaches further
    return ("magic" if kind in MAGIC else bow if kind == "bow" else kind, *made[1:])


def battle(team, fight, case, tough, seed, planner=True, steps=2, drill=None):
    drill = drill or Drill(steps)
    held = [drill.pick(f, fight) for f in team]
    yours = [unit(f, fight, case, i == 0, kind) for i, (f, kind) in enumerate(zip(team, held))]
    f = runs.battle(team, fight, case, tough, seed, planner, MasterFight, yours)
    f.trained = tuple((kind, drill.step(who, kind)) for who, kind in zip(team, held))
    return f


class Drill:
    """Practice and weapons over a run, with the methods play_run asks a past for. One for each run.

    steps: how many count, 0 for no mastery. switch: may anyone leave their first weapon? practiced: recruits come with the first step
    from fight 4 on. packs: are weapons won at all? size: the most fighters. warlord: the noble has the bonus for empty places. classes: "new" for a first class that brings another weapon wherever there is one, "same" for one that doesn't.
    head: how many fights of practice a new class's weapon comes with.
    """

    def __init__(self, steps=2, switch=True, practiced=False, classes=None, packs=True, size=runs.FULL, warlord=False, head=0):
        self.steps, self.switch, self.practiced, self.classes = steps, switch, practiced, classes
        self.packs, self.size, self.warlord, self.head = packs, size, warlord, head
        self.fight, self.luck = 0, None
        self.log = []  # for each fight: (fighter, their weapon, its step, is it their first kind?, attack over steel, could they use another?), and their health

    def step(self, f, kind):
        return min(self.steps, step(self.practice(f, kind)))

    def practice(self, f, kind):
        """Fights with this kind, and the head start if it isn't what they began with."""
        return dict(f.practice).get(kind, 0) + self.head * (kind != BRINGS[someone(f)[0]][0])

    def worth(self, f, kind, arms):
        """Damage this kind adds over the next few fights, as long as a good weapon lasts. * A fighter looks no further ahead."""
        best = sorted((w for w in arms if w[0] == kind), key=lambda w: -w[1])
        tiers = [TIERS[tier] for _, tier, left in best for _ in range(left)][:LASTS]
        had = self.practice(f, kind)
        steps = [min(self.steps, step(had + i)) for i in range(LASTS)]
        return sum(tiers) + sum(HIT * (at > 0) + PERK * (at > 1 and kind not in MAGIC) for at in steps)

    def usable(self, f, fight):
        return kinds(someone(f), fight + f.lessons)[: None if self.switch else 1]

    def pick(self, f, fight):
        return max(self.usable(f, fight), key=lambda kind: self.worth(f, kind, f.arms))  # the first weapon if several do as well

    # What play_run asks for

    def dress(self, f):
        """Settle who they are."""
        starter, first, second, best = someone(f)
        fit = [c for c in PATHS[starter] if new_weapon(starter, c) == (self.classes == "new")]
        if self.classes and fit and first not in fit:
            r = random.Random(f.seed + 1)
            first = r.choice(fit)
            second = r.choice([c for c in PATHS[starter] if c != first])
            best = r.choice((first, second))
        return replace(f, who=(starter, first, second, best))

    def begin(self, team):
        return [f if f.who else self.dress(f) for f in team]

    def battle(self, team, fight, case, tough, seed, planner):
        f = battle(team, fight, case, tough, seed, planner, drill=self)
        if self.warlord:
            lives.crown(f, len(team), fight)
        row = []
        for who, (kind, at) in zip(team, f.trained):
            tier = max((t for k, t, _ in who.arms if k == kind), default=0)
            row.append((who.seed, kind, at, kind == BRINGS[who.who[0]][0] if who.who else True, TIERS[tier], len(self.usable(who, fight)) > 1))
        self.log.append((row, [who.health for who in team]))
        return f

    def study(self, team, fight, r):
        """What a fight leaves: practice, and wear on the weapon."""
        self.luck = r.random() if self.luck is None else self.luck
        self.fight = fight
        out = []
        for f in team:
            kind, had = self.pick(f, fight), dict(f.practice)
            had[kind] = had.get(kind, 0) + 1
            arms = sorted(f.arms, key=lambda w: (w[0] != kind, -w[1]))
            if arms and arms[0][0] == kind:
                arms[0] = (*arms[0][:2], arms[0][2] - 1)
            out.append(replace(f, practice=tuple(had.items()), arms=tuple(w for w in arms if w[2])))
        return out

    def mark(self, team, r):
        """After a win: recruits get their weapons, and there may be a pack. * The rolls hang on the run and the fight alone, so every version of a run is offered alike."""
        r, at = random.Random(f"{self.luck} {self.fight}"), self.fight + 1
        pack, rolls = r.random() < PACK and self.packs, [[(r.random(), r.random()) for _ in range(2)] for _ in range(3)]
        out = []
        for f in team:
            if f.recruit and not f.practice and not f.arms and not f.who:
                f = self.arrive(self.dress(f), at)
            elif f.recruit and not f.practice and not f.arms:
                f = self.arrive(f, at)
            out.append(f)
        return self.unpack(out, at, rolls) if pack else out

    def arrive(self, f, at):
        """* One fine weapon of a kind they use from fight 4 on, as "mid gear", and with practiced the first step in their first weapon."""
        if at < 4 or not self.packs:
            return f
        kind = random.Random(f.seed + 2).choice(self.usable(f, at))
        return replace(f, arms=((kind, 1, LASTS),), practice=((BRINGS[someone(f)[0]][0], STEPS[0]),) * self.practiced)

    def unpack(self, team, at, rolls):
        """Take the pack of three that adds most, each weapon to whoever gains most by it."""
        can = sorted({kind for f in team for kind in kinds(someone(f), at + f.lessons)})
        best, most = team, 0
        for pack in rolls:
            now, gain = team, 0
            for what, how in pack:
                kind = can[int(what * len(can))]
                tier = next(t for t in range(4) if how * 100 < sum(ODDS[at - 2][: t + 1]))
                if not tier:
                    continue
                top = lambda f, arms: max(self.worth(f, k, arms) for k in self.usable(f, at))
                gains = [top(f, (*f.arms, (kind, tier, LASTS))) - top(f, f.arms) for f in now]
                i = max(range(len(now)), key=gains.__getitem__)
                if gains[i] > 0:
                    now = [*now[:i], replace(now[i], arms=(*now[i].arms, (kind, tier, LASTS))), *now[i + 1 :]]
                    gain += gains[i]
            if gain > most:
                best, most = now, gain
        return best


# Whole runs

ARMS = {
    "no mastery": dict(steps=0),
    "+2 only": dict(steps=1),
    "+2 and perks": {},
    "practiced recruits": dict(practiced=True),
    "no mastery, first weapon only": dict(steps=0, switch=False),
    "mastery, first weapon only": dict(switch=False),
    "no mastery, new weapon": dict(steps=0, classes="new"),
    "no mastery, same weapon": dict(steps=0, classes="same"),
    "mastery, new weapon": dict(classes="new"),
    "mastery, same weapon": dict(classes="same"),
    "head start": dict(head=3),
    "head start of 2": dict(head=2),
    "head start, new weapon": dict(head=3, classes="new"),
    "head start, same weapon": dict(head=3, classes="same"),
}


def _run(job):
    seed, name, tough = job
    drill = Drill(**ARMS[name])
    out = runs.play_run(seed, "thinks ahead", tough, life=drill)
    return {**out, "log": drill.log, "team": None}


def play(pool, name, n, harder=1, first=0):
    """harder: rivals from fight 4 on, when mastery starts, this much tougher."""
    tough = tuple(t * (harder if i > 2 else 1) for i, t in enumerate(TOUGH))
    return pool.map(_run, [(first + i, name, tough) for i in range(n)], chunksize=1)


def dead_by(log, fight):
    """How many had died when this fight began. Only the dead leave a team."""
    rows = [{who[0] for who in row} for row, _ in log[:fight]]
    return sum(len(a - b) for a, b in zip(rows, rows[1:]))


def standing(q):
    """How a run stood when fight 4 began, the first that mastery can touch: "ahead" with nobody dead, "behind", or None if it was over."""
    return None if len(q["log"]) < 4 else "behind" if dead_by(q["log"], 4) else "ahead"


def show(d, scale=100, digits=0):
    return f"{d[0] * scale:+.{digits}f} ±{d[1] * scale:.{digits}f}"


def apart(xs, ys):
    """The gap between the averages of two separate groups, and its 95% margin."""
    return mean(xs) - mean(ys), 1.96 * sqrt(variance(xs) / len(xs) + variance(ys) / len(ys))


def print_runs(pool, names, n, harder, first=0):
    """Every arm against the first one. Groups are by how the first arm's run stood, so mastery has no say in who is in which."""
    base = None
    print(f"{'':32}{'finished':>9}{'change':>9}{'fights won':>12}{'change':>12}{'lost':>6} | finished when ahead or behind at fight 4, change, and gap between the changes")
    for name in names:
        rows = play(pool, name, n, harder if base else 1, first)
        base = base or rows
        done, won = (change([q[k] for q in rows], [q[k] for q in base]) for k in ("finished", "won"))
        cells, gains = [], []
        for group in ("ahead", "behind"):
            pairs = [(q["finished"], b["finished"]) for q, b in zip(rows, base) if standing(b) == group]
            gains.append([a - b for a, b in pairs])
            cells.append(f"{group} ({len(pairs)}) " + (f"{mean(a for a, _ in pairs):.0%} {show(change(*zip(*pairs)))}" if len(pairs) > 1 else "-"))
        print(f"{name:32}{mean(q['finished'] for q in rows):9.0%}{show(done):>9}{mean(q['won'] for q in rows):12.1f}{show(won, 1, 1):>12}{mean(q['lost'] for q in rows):6.1f} | "
              + ", ".join(cells) + (f", {show(apart(*gains))}" if min(map(len, gains)) > 1 else ""), flush=True)
        at = [[who for q in rows if len(q["log"]) > i for who in q["log"][i][0]] for i in range(9)]
        some = lambda key, team: [v for who in team if (v := key(who)) is not None]
        each = lambda key: " ".join(f"{mean(some(key, team)):>4.0%}" if some(key, team) else "   -" for team in at)
        print(f"{'':8}fights 1 to 9: first step {each(lambda w: w[2] > 0)} | perk {each(lambda w: w[2] > 1)} | left their first weapon {each(lambda w: not w[3])}"
              f" | of those with a choice {each(lambda w: not w[3] if w[5] else None)}"
              f" | attack over steel " + " ".join(f"{mean(w[4] for w in team):.1f}" if team else "-" for team in at)
              + " | won " + " ".join(f"{mean(q['wins'][i] for q in rows if len(q['wins']) > i):.0%}" if team else "-" for i, team in enumerate(at)), flush=True)


# One fight at a time, to weigh the perks

chants.TEAMS |= {"bows": (("Archer", "Sniper", "Ranger", "Sniper"), ("Archer", "Ranger", "Sniper", "Ranger"), ("Archer", "Warrior", "Sniper", "Warrior"), None)}
TEAMS = {"sword": "swords", "lance": "lances", "axe": "axes", "bow": "bows"}  # three who hold the weapon, and one of any kind
chants.TOUGH["bows"] = (1.21, 1.65, 1.52)  # from chants.even_out
# How tough rivals are for these teams, with grazes and with misses. * Only PLACES were evened out for misses
PERKS = ({kind: chants.TOUGH[kind] for kind in TEAMS.values()},
         {"swords": (1.33, 1.61, 1.52), "lances": (1.21, 1.52, 1.33), "axes": (1.15, 1.46, 1.33), "bows": (1.21, 1.55, 1.46)})
PLACES = (5, 7)  # fights 6 and 9. The stand-in gear there is about steel already


def _fight(job):
    seed, place, kind, at, perk = job
    units = chants.matchup(seed, place, TEAMS[kind], chants.TOUGH[TEAMS[kind]][chants.PLACES.index(place)])
    f = MasterFight(units, runs.RunRules(True), seed * 7 + 1, True)
    f.mine, f.ahead, f.trained = sum(not u.foe for u in f.units), runs.CASES["thinks ahead"].ahead, ((kind, at),) * 3
    if perk in LANCES:
        f.lance = perk
    else:
        f.axe = perk
    return f.play()


def print_perks(pool, names, n, every=False):
    """every: with each perk a lance or an axe could have, not only the usual one."""
    could = {"lance": LANCES, "axe": tuple(AXES)}
    print(f"{'':16}{'won':>5}{'+2 adds':>12}{'the perk adds':>15}{'both':>12}{'lost for good':>15}{'both':>14}")
    for kind, perk in ((kind, perk) for kind in names for perk in (could.get(kind, LANCES[:1])[: None if every else 1])):
        none, one, two = (pool.map(_fight, [(i, place, kind, at, perk) for place in PLACES for i in range(n)], chunksize=1) for at in (0, 1, 2))
        won = [list(survived(rows)) for rows in (none, one, two)]
        print(f"{perk if every else kind:16}{mean(won[0]):5.0%}{show(change(won[1], won[0])):>12}{show(change(won[2], won[1])):>15}{show(change(won[2], won[0])):>12}"
              f"{mean(q['lost'] for q in none):15.2f}{show(change([q['lost'] for q in two], [q['lost'] for q in none]), 1, 2):>14}", flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description="Play whole runs with and without weapon mastery.")
    cli.add_argument("runs", nargs="?", type=fights, default=200, help="for each arm")
    cli.add_argument("--arm", choices=ARMS, nargs="+", default=list(ARMS), help="the first one is what the others are compared with")
    cli.add_argument("--harder", type=float, default=1, help="rivals from fight 4 on this much tougher, for every arm but the first")
    cli.add_argument("--perks", action="store_true", help="fights 6 and 9 on their own, with three who hold each weapon")
    cli.add_argument("--choices", action="store_true", help="with --perks, lances and axes only, with each perk they could have")
    cli.add_argument("--tune", type=float, nargs=2, metavar=("ORDINARY", "BIG"), help="work out TOUGH without mastery, for these win rates")
    cli.add_argument("--rule", choices=RULES, default="grazes", help="what a bad roll does")
    args = cli.parse_args()
    use(args.rule)
    with Pool(initializer=use, initargs=(args.rule,)) as pool:
        if args.tune:
            tough = []
            for fight in range(1, 10):
                best, won, teams = runs.tune(pool, fight, args.tune[fight in runs.BIG], tough, life=Drill(steps=0))
                tough.append(best)
                print(f"fight {fight}: {best} ({won:.0%} of the {teams} teams that got there)", flush=True)
        elif args.perks:
            print_perks(pool, ["lance", "axe"] if args.choices else TEAMS, args.runs, args.choices)
        else:
            print_runs(pool, args.arm, args.runs, args.harder)
