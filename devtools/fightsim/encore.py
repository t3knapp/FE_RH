"""Is an encore too good, above all on turn one? Run: python3 encore.py [matchups]"""

import sys

from fight import Mechanic, compare, print_flips, print_table


class Encore(Mechanic):
    """Spend roar to send in someone who has already gone.

    turns: the turns it may be used on. cost: roar it takes. need: roar you must have.
    earned: only after a critical or a kill this turn. tired: whoever takes it ends off balance.
    answered: the rivals get an extra go too, right after theirs.
    """

    def __init__(self, first=1, last=99, cost=3, need=3, earned=False, tired=False, answered=False):
        self.first, self.last, self.cost, self.need = first, last, cost, need
        self.earned, self.tired, self.answered = earned, tired, answered

    def start(self, fight):
        fight.notes.update({"encores": 0, "on turn 1": 0})
        fight.owed = False

    def again(self, fight, foe):
        moves = [(fight.best(u), u) for u in fight.live(foe)]
        move, unit = max(moves, key=lambda m: m[0][0])
        if move[3] is None:
            return None
        fight.act(unit, move)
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
    "fix: costs 5": Encore(cost=5, need=5),
    "fix: needs roar 5, costs 3": Encore(need=5),
    "fix: only after a critical or kill": Encore(earned=True),
    "fix: ends off balance": Encore(tired=True),
    "fix: rivals get one back": Encore(answered=True),
    "fix: after a critical, rivals get one back": Encore(earned=True, answered=True),
}

if __name__ == "__main__":
    results = compare(VARIANTS, int(sys.argv[1]) if len(sys.argv) > 1 else 5000)
    print_table(results, extra=("encores", "on turn 1"))
    print()
    print_flips(results, "turn 1, then never", "never")
    print_flips(results, "every chance", "not turn 1, then every chance")
