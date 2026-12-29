"""Small fixed runs of every tool, against results saved in numbers.json.

A failure means a code change moved the balance numbers. If that was meant, save the new ones with
    python3 test_numbers.py --update
and say which results already reported need another run. If a rule or stat of the Warlord changed, also run
python3 warlord.py --even-out, because its rivals are tuned to the rules. The same goes for classes.py LEVEL --even-out.
"""

import json
import pathlib
import sys
import unittest

import chants
import classes
import encore
import fight
import lives
import pasts
import runs
import stages
import tricks
import warlord

SAVED = pathlib.Path(__file__).parent / "numbers.json"


def total(results):
    """Every counter a fight reports, summed, and the figure the Warlord and Past Lives tables print."""
    keys = sorted({k for q in results for k, v in q.items() if isinstance(v, int)})
    out = {k: sum(q.get(k, 0) for q in results) for k in keys}
    if "first lost" in out:
        out["won, first alive"] = sum(warlord.survived(results))
    return out


def measure():
    rules = {**encore.VARIANTS, **{f"crits: {k}": v for k, v in encore.CRIT_VARIANTS.items()}}
    out = {f"encore, {name}": total([fight.Fight(fight.random_matchup(i), rule, i).play() for i in range(40)]) for name, rule in rules.items()}
    out["encore, planner"] = total([fight.Fight(fight.random_matchup(i), encore.Encore(), i, True).play() for i in range(10)])
    for name, bonus in warlord.BONUSES.items():
        for size in (1, 2, 3, 4):
            out[f"warlord, {name}, {size}"] = total([
                fight.Fight(warlord.matchup(i, bout, size, bonus, tough=warlord.EVEN[bout]), warlord.Rules(), i, i == 0).play()
                for bout in warlord.LORD for i in range(8)
            ])
    pairs = {name: {a: 3, b: (1, 2), name: (1, 2)} for (a, b), name in ((sorted(p), name) for p, name in pasts.PAIRS.items())}
    for name, shared in {**{p: {p: 3} for p in pasts.HOLDS}, **pairs}.items():
        weapon = pasts.HOLDS[next(iter(shared))]
        out[f"pasts, {name}"] = total([
            pasts.PastFight(
                warlord.matchup(i, bout, 4, warlord.PROPOSED, weapon, mates=(weapon, weapon) if weapon else ()),
                pasts.Saving() if "Priest" in shared else warlord.Rules(), i, i == 0, shared,
            ).play() for bout in warlord.LORD for i in range(20)
        ])
    for level in classes.LEVELS:
        whos = classes.everyone(level)
        out[f"classes, level {level}"] = total([
            classes.fight_of(i, (whos[i * 7 % len(whos)], None, None, None), classes.EVEN[level], planner=i == 0).play() for i in range(40)
        ])
    for name in stages.CASES:
        out[f"stages, {name}"] = total([stages.play_one((i, place, name, None, i == 0)) for place in range(8) for i in range(6)])
    for name in ("typical", "saves roar"):
        rows = [runs.play_run(i, name, runs.TOUGH, i == 0) for i in range(12)]
        out[f"runs, {name}"] = {k: sum(q[k] for q in rows) for k in ("finished", "won", "reached", "lost", "saved")}
    for name in chants.NAMES:
        out[f"chants, {name}"] = total([chants._play((i, 5, chants.WANTS.get(name, "anyone"), (name,), None)) for i in range(3)])
    for past in lives.PASTS:
        out[f"lives, {past}"] = total([lives._play((i, 5, lives.WANTS[past], past, 3, False, "typical")) for i in range(3)])
    rows = [runs.play_run(i, "typical", runs.TOUGH, False, life=lives.Life("Scholar", 3)) for i in range(12)]
    out["lives, Scholar"] = {k: sum(q[k] for q in rows) for k in ("finished", "won", "reached", "lost", "saved")}
    for team in (("bruiser", "plain", "plain", "plain"), ("bruiser", *tricks.KIT)):
        out["tricks, " + " ".join(team)] = total([tricks.play(tricks.matchup(i, team, 1.4), tricks.Rules(), i, 40) for i in range(12)])
    return out


class Numbers(unittest.TestCase):
    maxDiff = None

    def test_nothing_moved_the_balance_numbers(self):
        self.assertEqual(measure(), json.loads(SAVED.read_text()), "see the top of test_numbers.py")


if __name__ == "__main__":
    if sys.argv[1:] == ["--update"]:
        SAVED.write_text(json.dumps(measure(), indent=1) + "\n")
    else:
        unittest.main()
