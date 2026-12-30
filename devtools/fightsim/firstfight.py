"""The first real fight, on its own floor, and how sturdy rivals should be in all nine. Run: python3 firstfight.py --help

Rivals can have more health and less attack than the tables of warlord.py say. How often does a hit that throws someone off
balance leave them standing, so that finishing them is worth a turn? And does whoever steps forward first live through the rivals' reply?

The first fight here has the fighters, weapons and floor of game/tables/foundation.toml and game/arenas/colonnade.toml. Its rivals pick the
best-looking hit. The real ones plan together, and are played by game/tests. Left out: pushing pillars. Guesses are marked *.
"""

import argparse
import pathlib
import tomllib
from contextlib import contextmanager
from multiprocessing import Pool
from statistics import mean

import classes
import fight
import mastery
import runs
from fight import Crits, Misses, fights
from record import Record

GAME = pathlib.Path(__file__).parents[2] / "game"
KINDS = {"SWORD": "sword", "LANCE": "lance", "AXE": "axe", "BOW": "bow"}
IRON = {"sword": 5, "axe": 8, "lance": 7, "bow": 6, "magic": 5}  # what a rival's plain weapon does by itself
STEEL = {"sword": 8, "axe": 11, "lance": 10, "bow": 9}  # and one of steel, which they get once their attack is this high
SURER = {"sword": 15, "axe": 10, "lance": 10, "bow": 15}  # hit that iron has over steel
RULE = (1.5, .75)  # health and attack, both times this
WIDE, HIGH = 15, 10
STONE = {(6, 3), (8, 3), (7, 4), (7, 5), (6, 7), (8, 7)} | {(x, y) for x in range(WIDE) for y in range(HIGH) if x in (0, WIDE - 1) or y in (0, HIGH - 1)}
KESH = 2
# The rivals of the first playtest, v0.2, and where they started: weapon, health, attack with the weapon, defense, skill, move, speed, resistance
WAS = [("sword", 16, 7, 2, 5, 6, 6, 1), ("lance", 13, 8, 3, 3, 5, 3, 0), ("axe", 15, 11, 2, 2, 5, 2, 0), ("bow", 10, 7, 1, 4, 5, 3, 0),
       ("sword", 12, 6, 1, 4, 5, 5, 0)]
WAS_AT = ((10, 4), (9, 5), (9, 3), (11, 3), (10, 6))


def sturdy(weapon, health, attack, shape):
    """What a rival's health and attack become. shape: (times the health, times the attack). A weapon always does its own damage."""
    return round(health * shape[0]), max(min(attack, IRON.get(weapon, 0)), round(attack * shape[1]))


def tables():
    """Your team, the rivals and where they start, as the game has them now."""
    data = tomllib.loads((GAME / "tables/foundation.toml").read_text())
    starts = tomllib.loads((GAME / "arenas/colonnade.toml").read_text())["starts"]
    stock = {c["name"]: c["base"] for c in classes.DATA["classes"]} | {name: c for name, c in data["class"].items() if "hp" in c}
    sides = []
    for side in ("blue", "red"):
        out = []
        for who, at in zip(data["fight"]["first"][side], starts[side]):
            job = data["person"][who["who"]]["class"]
            has = {**stock[job], **who}
            kind, metal = who["items"][0].split("_")
            might = (IRON if metal == "IRON" else STEEL)[KINDS[kind]]
            can = (job,) if side == "blue" and job in classes.PATHS else ()
            out.append((KINDS[kind], has["hp"], has["pow"] + might, has["def"], has["skl"], has["mov"], side == "red", *at, has["spd"], has["res"], can))
        sides.append(out)
    return sides


class Watched(mastery.MasterFight):
    """Counts what setting someone up was worth, and who steps forward on turn 1."""

    lead = None  # who has to attack first
    iron = False  # all rivals hold iron, whatever their attack
    front = frozenset()

    def chance(s, a, b):
        return min(100, super().chance(a, b) + SURER.get(a.k, 0) * (a.foe and (s.iron or a.pow < STEEL.get(a.k, 0))))

    def count(s, what, n=1):
        s.notes[what] = s.notes.get(what, 0) + n

    def blow(s, a, b, reply):
        trips, was, fresh = s.forecast(a, a.x, a.y, b, reply)[3], b.off, b.hp == b.max
        out = super().blow(a, b, reply)
        if s.record and not s.missed:
            who = "their" if a.foe else "your"
            s.count(f"{who} hits set up", trips)
            s.count(f"{who} set ups stand", trips and b.hp > 0)
            s.count(f"{who} hits on someone set up", was)
            if not a.foe and not reply:
                s.count("your first hits", fresh)
                s.count("your first hits stand", fresh and b.hp > 0)
        return out

    def go(s, u, move, *more, **name):
        super().go(u, move, *more, **name)
        if s.record and s.turn == 1 and not u.foe and s.attacked and move[3] is not None and u.hp > 0:
            s.front |= {s.units.index(u)}

    def side(s, foe):
        if s.record and not foe and s.turn == 1 and s.lead is not None:
            u = s.units[s.lead]
            moves = [m for m in s.options(u).values() if m[3] is not None]
            if moves:
                s.go(u, max(moves, key=lambda m: m[0]))
        super().side(foe)
        if s.record and foe and s.turn == 1:
            s.count("forward", len(s.front))
            s.count("forward fell", sum(s.units[i].hp <= 0 for i in s.front))


@contextmanager
def floor(wide, high, stone):
    """Fights on this floor instead of the simulator's small one."""
    was = fight.W, fight.H, set(fight.PILLARS)

    def lay(w, h, s):
        for module in (fight, classes):
            module.W, module.H = w, h
        fight.PILLARS.clear()  # everyone shares this one set
        fight.PILLARS.update(s)

    lay(wide, high, stone)
    try:
        yield
    finally:
        lay(*was)


def first(seed, before=False, shape=(1, 1), lead=None):
    """One first fight, to play. before: against the rivals of v0.2, where they started, with this shape."""
    ours, theirs = tables()
    if before:
        theirs = [(k, *sturdy(k, hp, attack, shape), *more[:3], True, *at, *more[3:]) for (k, hp, attack, *more), at in zip(WAS, WAS_AT)]
    f = Watched([*ours, *theirs], runs.RunRules(True), seed * 7 + 1, True)
    f.misses, f.crits = Misses(), Crits()
    f.mine, f.ahead, f.lead, f.iron = len(ours), runs.CASES["thinks ahead"].ahead, lead, True
    return f


def _first(job):
    seed, options = job
    with floor(WIDE, HIGH, STONE):
        return first(seed, **options).play()


def play_first(pool, n, **options):
    return pool.map(_first, [(i, options) for i in range(n)], chunksize=2)


def share(rows, part, whole):
    of = sum(q.get(whole, 0) for q in rows)
    return sum(q.get(part, 0) for q in rows) / of if of else 0


HEAD = f"{'':34}{'won':>6}{'clean':>7}{'lost':>6}{'turns':>7}{'most':>6}{'set up stands':>15}{'per fight':>11}{'first hit stands':>18}{'forward falls':>15}{'peak roar':>11}"


def line(name, rows):
    """most: turns in all but the longest tenth of fights. set up stands: a hit that throws a rival off balance leaves them standing. first hit
    stands: the same for the first hit a rival takes. forward falls: whoever attacked on turn 1 is down before turn 2."""
    turns = sorted(q["turns"] for q in rows)
    print(f"{name:34}{mean(q['win'] and not q['first lost'] for q in rows):6.0%}{mean(q['clean'] for q in rows):7.0%}{mean(q['lost'] for q in rows):6.2f}{mean(turns):7.1f}"
          f"{turns[int(len(turns) * .9)]:6}{share(rows, 'your set ups stand', 'your hits set up'):15.0%}{mean(q.get('your hits set up', 0) for q in rows):11.1f}"
          f"{share(rows, 'your first hits stand', 'your first hits'):18.0%}{share(rows, 'forward fell', 'forward'):15.0%}{mean(q['peak'] for q in rows):11.1f}", flush=True)


# All nine fights, for the typical teams that reach them


class Diary(mastery.Drill):
    """Remembers the team that came to each fight."""

    def battle(self, team, fight, *rest):
        self.teams = [*getattr(self, "teams", ()), team]
        return super().battle(team, fight, *rest)


def _road(seed):
    diary = Diary(steps=0)
    runs.play_run(seed, "typical", mastery.TOUGH, life=diary)
    return diary.teams


def arrivals(pool, n):
    """For each of the nine fights, the teams that got there out of n runs. Without mastery, as mastery.py tunes rivals."""
    roads = pool.map(_road, range(50_000, 50_000 + n), chunksize=1)
    return [[teams[i] for teams in roads if len(teams) > i] for i in range(9)]


def _nine(job):
    team, number, tough, shape, seed = job
    drill, case = mastery.Drill(steps=0), runs.CASES["typical"]
    yours = [mastery.unit(f, number, case, i == 0, drill.pick(f, number)) for i, f in enumerate(team)]
    f = runs.battle(team, number, case, tough, seed, True, Watched, yours)
    f.ahead = runs.CASES["thinks ahead"].ahead
    for u in f.units:
        if u.foe:
            u.hp, u.pow = sturdy(u.k, u.hp, u.pow, shape)
            u.max = u.hp
    f.record = Record.of(f.units)
    return f.play()


def play_nine(pool, teams, number, shape=(1, 1), tough=None):
    """Fight number, once for each of these teams, with the same dice for every shape."""
    return pool.map(_nine, [(team, number, tough or mastery.TOUGH[number - 1], shape, 60_000 + i) for i, team in enumerate(teams)], chunksize=1)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description="Is setting a rival up worth a turn, and does whoever steps forward live?")
    cli.add_argument("fights", nargs="?", type=fights, default=100, help="for each row of the first fight, and the runs whose teams play all nine")
    cli.add_argument("--nine", action="store_true", help="all nine fights of a run, with and without the rule")
    cli.add_argument("--shape", type=float, nargs=2, metavar=("HEALTH", "ATTACK"), default=RULE, help="times the health and the attack of rivals")
    args = cli.parse_args()
    mastery.use("misses")
    with Pool(initializer=mastery.use, initargs=("misses",)) as pool:
        print(HEAD)
        if args.nine:
            for number, teams in enumerate(arrivals(pool, args.fights), 1):
                line(f"fight {number}, as it was", play_nine(pool, teams, number))
                line(f"fight {number}, sturdy", play_nine(pool, teams, number, tuple(args.shape)))
        else:
            for name, lead in (("", None), (", Kesh goes first", KESH)):
                line(f"v0.2{name}", play_first(pool, args.fights, before=True, lead=lead))
                line(f"sturdy, old starts{name}", play_first(pool, args.fights, before=True, shape=tuple(args.shape), lead=lead))
                line(f"as the game is now{name}", play_first(pool, args.fights, lead=lead))
