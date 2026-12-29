"""What happened in a fight, beyond who won. Fights write to it as they are played; copies made for planning don't.

A result gets these, for your side:
    clean         1 if you won and nobody was lost for good
    health        percent of the team's full health still standing at the end
    fell          [{place, weapon, turn}], everyone who went down and stayed down when it happened
    team          [{weapon, damage, downs}], in the order of the team
    other damage  dealt to rivals by nobody in particular: traps, burning, someone raised from the dead
    moves         {name: times used}
"""

from collections import Counter
from dataclasses import dataclass, field
from statistics import mean


@dataclass
class Record:
    weapons: list  # of the team, as the fight began
    last: list  # everyone's health when it was last looked at
    foes: list  # who began as a rival
    damage: Counter = field(default_factory=Counter)  # by place, None for nobody in particular
    downs: Counter = field(default_factory=Counter)
    moves: Counter = field(default_factory=Counter)
    fell: list = field(default_factory=list)
    blows: Counter = field(default_factory=Counter)  # damage already given to someone since the last look, by target
    killer: dict = field(default_factory=dict)  # who downed whom since the last look
    struck: set = field(default_factory=set)  # everyone who has hit someone in the move being made, not back

    @classmethod
    def of(cls, units):
        return cls([u.k for u in units if not u.foe], [max(0, u.hp) for u in units], [u.foe for u in units])

    def used(self, move):
        self.moves[move] += 1

    def blow(self, a, b, before, hurt):
        """The fighter in place a hit the one in place b for hurt, who had this much health before."""
        dealt = min(before, hurt)
        if self.foes[b] and not self.foes[a]:
            self.damage[a] += dealt
            self.blows[b] += dealt
            if hurt >= before:
                self.killer[b] = a

    def look(self, fight, by=None):
        """Settle whatever changed since the last look. by: whose move it was, for damage no blow explains."""
        by = by if by is not None and not self.foes[by] else None
        for i, u in enumerate(fight.units):
            now = max(0, u.hp)
            if self.foes[i] and u.foe:
                rest = self.last[i] - now - self.blows[i]
                if rest > 0:
                    self.damage[by] += rest
                if self.last[i] and not now:
                    self.downs[self.killer.get(i, by)] += 1
            elif not self.foes[i] and self.last[i] and not now:
                self.fell.append({"place": i, "weapon": self.weapons[i], "turn": fight.turn})
            self.last[i] = now
        self.blows.clear()
        self.killer.clear()

    def results(self, fight):
        self.look(fight)
        won = bool(fight.live(False)) and not fight.live(True)
        mine = [u for u, foe in zip(fight.units, self.foes) if not foe]
        return {
            "clean": int(won and not fight.dead),
            "health": health(mine),
            "fell": self.fell,
            "team": [{"weapon": k, "damage": self.damage[i], "downs": self.downs[i]} for i, k in enumerate(self.weapons)],
            "other damage": self.damage[None],
            "moves": dict(self.moves),
        }


def health(units):
    """Percent of full health. Health drained past full counts as full, so it can't hide someone else's wounds."""
    return round(100 * sum(min(max(0, u.hp), u.max) for u in units) / sum(u.max for u in units))


def print_details(name, results, names=None):
    """Everything the main tables leave out, for one team or rule. names: what to call the places in the team."""
    n = len(results)
    turns = Counter(f["turn"] for q in results for f in q["fell"])
    fell = sum(turns.values())
    print(f"\n{name}: {n} fights, {mean(q['clean'] for q in results):.0%} clean wins, {mean(q['health'] for q in results):.0f}% health left")
    print(f"  down per fight {fell / n:.2f}, on turn " + ", ".join(f"{t}: {turns[t] / max(1, fell):.0%}" for t in sorted(turns)))
    everyone = [(names[i] if names else p["weapon"] if len({r["team"][i]["weapon"] for r in results if i < len(r["team"])}) == 1 else f"place {i + 1}", i)
                for i, p in enumerate(max((q["team"] for q in results), key=len))]
    whole = lambda rows: max(1, sum(q["other damage"] + sum(p["damage"] for p in q["team"]) for q in rows))
    for who, i in everyone:
        fought = [q for q in results if i < len(q["team"])]
        there = [q["team"][i] for q in fought]
        falls = sum(f["place"] == i for q in results for f in q["fell"])
        print(f"  {who:12} {sum(p['damage'] for p in there) / whole(fought):4.0%} of the damage, {mean(p['downs'] for p in there):.2f} downs, fell {falls / len(there):.2f} times a fight")
    other = sum(q["other damage"] for q in results)
    if other:
        print(f"  {'traps etc.':12} {other / whole(results):4.0%} of the damage")
    moves = sum((Counter(q["moves"]) for q in results), Counter())
    print("  used per fight: " + ", ".join(f"{move} {count / n:.2f}" for move, count in moves.most_common()))
