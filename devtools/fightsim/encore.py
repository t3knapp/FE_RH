"""Is an encore too good, above all on turn one? Run: python3 encore.py --help"""

import argparse

from fight import Crits, Mechanic, compare, difference, fights, print_flips, print_table
from record import print_details


class Encore(Mechanic):
    """Spend roar to send in someone who has already gone.

    turns: the turns it may be used on. cost: roar it takes. need: roar you must have.
    earned: only after a critical or a kill this turn. tired: whoever takes it ends off balance.
    answered: the rivals get an extra go too, right after theirs. roar: what the fight starts with.
    crits: the new crit rules, or None for those of the stored mockup.
    """

    def __init__(self, first=1, last=99, cost=3, need=3, earned=False, tired=False, answered=False, roar=3, crits=None):
        if need < cost:
            raise ValueError(f"an encore that costs {cost} roar cannot need only {need}")
        self.first, self.last, self.cost, self.need = first, last, cost, need
        self.earned, self.tired, self.answered = earned, tired, answered
        self.roar, self.crits = roar, crits

    def start(self, fight):
        fight.notes.update({"encores": 0, "on turn 1": 0})
        fight.owed = False
        fight.roar, fight.crits = self.roar, self.crits

    def again(self, fight, foe):
        moves = [(fight.best(u), u) for u in fight.live(foe)]
        move, unit = max(moves, key=lambda m: m[0][0])
        if move[3] is None:
            return None
        fight.go(unit, move, name="encore")
        return unit

    def after_side(self, fight, foe):
        if foe:
            if fight.owed:
                fight.owed = False
                self.again(fight, True)
            return
        if not self.first <= fight.turn <= self.last or fight.roar < self.need:
            return
        if self.earned and not fight.cheered:
            return
        before = fight.roar
        fight.roar -= self.cost
        unit = self.again(fight, False)
        if unit is None:
            fight.roar = before
            return
        fight.notes["encores"] += 1
        fight.notes["on turn 1"] += fight.turn == 1
        fight.owed = self.answered
        if self.tired and unit.hp > 0:
            unit.off = True


VARIANTS = {
    "never": Mechanic(),
    "turn 1, then never": Encore(last=1),
    "not turn 1, then every chance": Encore(first=2),
    "every chance": Encore(),
    "fix: start with no roar": Encore(roar=0),
    "fix: costs 5": Encore(cost=5, need=5),
    "fix: needs roar 4, costs 3": Encore(need=4),
    "fix: needs roar 5, costs 3": Encore(need=5),
    "fix: only after a critical or kill": Encore(earned=True),
    "fix: ends off balance": Encore(tired=True),
    "fix: rivals get one back": Encore(answered=True),
    "fix: after a critical, rivals get one back": Encore(earned=True, answered=True),
}

NO_SURE, SURE = Crits(sure_cost=None), Crits()
CRIT_VARIANTS = {
    "neither": Encore(last=0, crits=NO_SURE),
    "sure crits": Encore(last=0, crits=SURE),
    "encore turn 1, then never": Encore(last=1, crits=NO_SURE),
    "encore not turn 1, then every chance": Encore(first=2, crits=NO_SURE),
    "encore every chance": Encore(crits=NO_SURE),
    "encore needs roar 4": Encore(need=4, crits=NO_SURE),
    "encore needs roar 5": Encore(need=5, crits=NO_SURE),
    "both, encore needs 3": Encore(crits=SURE),
    "both, encore needs 4": Encore(need=4, crits=SURE),
    "both, encore needs 5": Encore(need=5, crits=SURE),
}

if __name__ == "__main__":
    cli = argparse.ArgumentParser(description="Compare encore rules over random matchups.")
    cli.add_argument("matchups", nargs="?", type=fights, default=5000)
    cli.add_argument("--unlike", action="store_true", help="the two sides get different random fighters")
    cli.add_argument("--extra", type=int, default=0, help="how many more fighters the rivals bring")
    cli.add_argument("--planner", action="store_true", help="your side thinks ahead (about 40 times slower)")
    cli.add_argument("--crits", action="store_true", help="the new crit rules, with and without paying for sure ones")
    cli.add_argument("--details", action="store_true", help="also who fell and when, damage and downs per fighter, and moves used")
    args = cli.parse_args()
    variants = CRIT_VARIANTS if args.crits else VARIANTS
    pairs = [("turn 1, then never", "never"), ("every chance", "not turn 1, then every chance")]
    if args.crits:
        pairs = [("encore turn 1, then never", "neither"), ("encore needs roar 5", "neither"), ("sure crits", "neither")]
    results = compare(variants, args.matchups, same=not args.unlike, extra=args.extra, planner=args.planner)
    print_table(results, extra=("encores", "on turn 1"))
    print()
    for a, b in pairs:
        for key in ("win", "lost"):
            gap, margin = difference(results, a, b, key)
            print(f"{a} minus {b}, {key}: {gap:+.3f} (margin {margin:.3f})")
        print_flips(results, a, b)
    if args.details:
        for name, rows in results.items():
            print_details(name, rows)
