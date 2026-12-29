"""Things that must hold whatever rule is being tested: legal boards, repeatable runs, clear errors.

A new rule gets these checks by joining RULES.
"""

import pathlib
import subprocess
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
from fight import H, PILLARS, W, Fight

HERE = pathlib.Path(__file__).parent
RULES = {**encore.VARIANTS, **encore.CRIT_VARIANTS, "warlord": warlord.Rules(), "saving": pasts.Saving()}
SHARED = [{past: 3} for past in pasts.HOLDS] + [
    {a: 3, b: (1, 2), name: (1, 2)} for (a, b), name in ((sorted(p), name) for p, name in pasts.PAIRS.items())
]


def run(*args, **env):
    return subprocess.run([sys.executable, *args], cwd=HERE, capture_output=True, text=True, env=env or None)


def watched(kind):
    """The same fight, but it complains about anything illegal."""

    class Watched(kind):
        def act(s, u, move, *more):
            _, x, y, b = move
            assert u.hp > 0, "a fallen fighter acts"
            helping = isinstance(s, classes.ClassFight) and b is not None and not u.foe and (not b.foe or b.hp <= 0)
            assert b is None or helping or b.hp > 0 and s.in_range(u.k, abs(b.x - x) + abs(b.y - y)), "a target out of reach"
            super().act(u, move, *more)
            s.check()

        def blow(s, a, b, reply):
            assert a.hp > 0 and b.hp > 0, "a blow by or on the fallen"
            return super().blow(a, b, reply)

        def check(s):
            assert 0 <= s.roar <= 10, f"roar {s.roar}"
            tiles = [(u.x, u.y) for u in s.units if u.hp > 0]
            assert len(set(tiles)) == len(tiles), "two on one tile"
            assert all(0 <= x < W and 0 <= y < H and (x, y) not in PILLARS for x, y in tiles), "off the board"
            down = sum(u.hp <= 0 and not getattr(u, "raised", False) for u in s.units if not u.foe)
            assert down == s.dead + s.saved - getattr(s, "rose", False), "a fallen fighter nobody counted"

    return Watched


class LegalFights(unittest.TestCase):
    def test_every_rule(self):
        for name, rule in RULES.items():
            for seed in range(20):
                with self.subTest(name, seed=seed):
                    f = watched(Fight)(fight.random_matchup(seed, seed % 2 == 0, seed % 3), rule, seed, seed == 0)
                    f.play()
                    f.check()

    def test_every_past(self):
        for shared in SHARED:
            for seed in range(12):
                with self.subTest(shared, seed=seed):
                    bout = (1, 3, 6, 8)[seed % 4]
                    units = warlord.matchup(seed, bout, 4, warlord.PROPOSED, lord_kind=pasts.HOLDS[next(iter(shared))])
                    f = watched(pasts.PastFight)(units, warlord.Rules(), seed, seed == 0, shared)
                    f.play()
                    f.check()

    def test_every_chant_and_past_on_todays_classes(self):
        team, case = [runs.Fighter(i) for i in range(4)], runs.CASES["thinks ahead"]
        for name in chants.NAMES:
            with self.subTest(name):
                f = watched(chants.ChantFight)(chants.matchup(3, 5, chants.WANTS.get(name, "anyone"), 1.4), runs.RunRules(True), 3, True)
                f.mine, f.ahead, f.owned = sum(not u.foe for u in f.units), case.ahead, frozenset([name])
                f.play()
                f.check()
        for past in lives.PASTS:
            for old in (False, True):
                for seed in range(3):
                    with self.subTest(past, old=old, seed=seed):
                        f = watched(lives.LifeFight)(chants.matchup(seed, 5, lives.WANTS[past], 1.4), lives.LifeRules(True), seed, seed == 0)
                        f.mine = 4
                        lives.share(f, past, range(3), old).play()
                        f.check()

    def test_every_class(self):
        for level in classes.LEVELS:
            for i, who in enumerate(classes.everyone(level)):
                with self.subTest(who):
                    units = classes.matchup(i, (who, None, None, None), classes.BOUT[level], classes.EVEN[level] * 1.2)
                    f = watched(classes.ClassFight)(units, classes.ClassRules(), i, i % 15 == 0)
                    f.play()
                    f.check()

    def test_every_stage(self):
        for stage in stages.STAGES:
            for i, case in enumerate(stages.CASES.values()):
                with self.subTest(stage.name, case=case):
                    f = watched(classes.ClassFight)(stages.matchup(i, stage, case, 1.3), stages.StageRules(case.spends), i, i == 0)
                    f.play()
                    f.check()


class Planning(unittest.TestCase):
    def test_thinking_ahead_changes_nothing(self):
        """The planner plays on copies, so a rule that keeps a fight's state on itself would be spoiled by it."""
        for name, rule in RULES.items():
            with self.subTest(name):
                f = Fight(fight.random_matchup(4), rule, 1, True)
                apart = ("units", "mechanic", "plan_rnd", "rnd")

                def shown():
                    kept = [vars(rule), {k: v for k, v in vars(f).items() if k not in apart}]
                    kept = [{k: str(vars(v) if isinstance(v, fight.Crits) else v) for k, v in d.items()} for d in kept]
                    return kept, f.rnd.getstate(), [[getattr(u, a) for a in fight.Unit.__slots__] for u in f.units]

                before = shown()
                f.choose(f.live(False))
                self.assertEqual(shown(), before)

    def test_nor_do_the_classes(self):
        """Every trick and power on one team, some of the way into a fight."""
        everything = tuple(classes.PATHS) + tuple({c for three in classes.PATHS.values() for c in three})
        units = [(*u[:11], everything, ()) if not u[6] else u for u in classes.matchup(3, (classes.build("Hexer"),) + (None,) * 3, 1, 2)]
        f = classes.ClassFight(units, classes.ClassRules(), 1, True)
        f.side(False)
        f.side(True)
        for u in f.units:
            u.gone, u.ans = False, True
        kept = lambda: ([[getattr(u, a) for a in fight.Unit.__slots__ + classes.Gladiator.__slots__] for u in f.units],
                        f.rnd.getstate(), f.roar, f.traps, dict(f.notes), f.dead, f.saved)
        before = kept()
        f.choose(f.live(False))
        self.assertEqual(kept(), before)


class Repeatable(unittest.TestCase):
    def test_same_results_in_every_process(self):
        """Whatever Python's hash seed, and with fresh processes, as on Windows and Macs."""
        code = """
import multiprocessing, fight, encore, tricks
if __name__ == "__main__":
    multiprocessing.set_start_method("spawn")
    print(fight.compare({"a": encore.Encore()}, 30))
    print([tricks.play(tricks.matchup(i, ("bruiser", *tricks.KIT)), tricks.Rules(), i, 30) for i in range(3)])
"""
        runs = [run("-c", code, PYTHONHASHSEED=seed) for seed in ("0", "1")]
        self.assertEqual([r.stderr for r in runs], ["", ""])
        self.assertEqual(runs[0].stdout, runs[1].stdout)


class Unfinished(unittest.TestCase):
    def test_a_fight_nobody_ends_says_so(self):
        still = [("sword", 30, 15, 5, 5, 0, False, 1, 1), ("sword", 30, 15, 5, 5, 0, True, 6, 5)]
        self.assertEqual(Fight(still, fight.Mechanic(), 1).play()["unfinished"], 1)
        self.assertEqual(Fight(fight.random_matchup(1), fight.Mechanic(), 1).play()["unfinished"], 0)

    def test_dirty_tricks_too(self):
        team = [tricks.Unit("plain", 24, 10, 0, tricks.at(1, 1), False), tricks.Unit("lance", 24, 10, 0, tricks.at(6, 5), True)]
        self.assertEqual(tricks.play(team, tricks.Rules(), 1, 5)["unfinished"], 1)
        ended = tricks.play(tricks.matchup(1, ("bruiser", *tricks.KIT)), tricks.Rules(), 1, 60)
        self.assertEqual(ended["unfinished"], 0)


class ClearErrors(unittest.TestCase):
    def test_an_encore_cannot_cost_more_than_it_needs(self):
        with self.assertRaises(ValueError):
            encore.Encore(cost=5, need=3)

    def test_too_few_fights_or_an_unknown_past(self):
        for args in (["encore.py", "1"], ["encore.py", "0"], ["warlord.py", "1"], ["tricks.py", "1"], ["pasts.py", "Soldier", "1"],
                     ["pasts.py", "Scholar"], ["pasts.py", "Soldier+Scholar"], ["classes.py", "4"], ["classes.py", "3", "1"], ["stages.py", "1"], ["pasts.py", "Soldier+Soldier"], ["pasts.py", "Soldier+Thief+Priest"]):
            with self.subTest(args):
                out = run(*args)
                self.assertEqual(out.returncode, 2)
                self.assertIn("error:", out.stderr)
                self.assertNotIn("Traceback", out.stderr)


class Pairs(unittest.TestCase):
    def test_a_pair_whose_weapons_clash_is_refused(self):
        """Nobody can hold a sword and a lance, so one past of the two would measure as worthless."""
        for pair in ("Soldier+Duelist", "Duelist+Sailor"):
            out = run("pasts.py", pair, "2")
            self.assertEqual(out.returncode, 2, pair)
            self.assertIn("error:", out.stderr)

    def test_the_two_who_share_both_hold_the_weapon_either_needs(self):
        self.assertEqual([pasts.arms(p.split("+")) for p in ("Duelist+Thief", "Thief+Duelist", "Brawler+Priest", "Soldier+Sailor")],
                         ["sword", "sword", None, "lance"])

    def test_they_hold_it_in_the_fights_too(self):
        for pair, weapon in (("Duelist+Thief", "sword"), ("Thief+Duelist", "sword"), ("Soldier+Sailor", "lance")):
            options = pasts.weapons(pair.split("+"), same=False)
            for seed in range(20):
                units = warlord.matchup(seed, 3, 4, warlord.PROPOSED, **options)
                self.assertEqual([u[0] for u in units[1:3]], [weapon] * 2)

    def test_a_past_that_does_nothing_alone_says_so(self):
        out = run("pasts.py", "Soldier+Sailor", "2", "--sizes", "3")
        self.assertIn("Sailor does nothing", out.stdout)


class CommandLines(unittest.TestCase):
    def test_they_run_and_show_margins(self):
        for args in (["encore.py", "4"], ["encore.py", "4", "--crits"], ["warlord.py", "2", "--simple"],
                     ["tricks.py", "2", "--looks", "8"], ["pasts.py", "Soldier", "2", "--same", "--sizes", "2"],
                     ["classes.py", "6", "2", "--of", "Blade", "--without", "second"],
                     ["stages.py", "2", "--stage", "8", "--case", "typical", "poor gear"], ["runs.py", "2", "--case", "typical", "--simple"],
                     ["chants.py", "2", "--only", "Boo", "--teams", "fit"], ["lives.py", "2", "--only", "Performer", "--teams", "fit"]):
            with self.subTest(args):
                out = run(*args)
                self.assertEqual((out.returncode, out.stderr), (0, ""))
                self.assertRegex(out.stdout, "±|margin")

    def test_details_say_who_did_what(self):
        for args in (["encore.py", "4"], ["warlord.py", "2", "--simple", "--only", "proposed"], ["tricks.py", "2", "--looks", "8"],
                     ["pasts.py", "Soldier", "2", "--sizes", "2"], ["stages.py", "2", "--stage", "1", "--case", "typical"]):
            with self.subTest(args):
                out = run(*args, "--details")
                self.assertEqual((out.returncode, out.stderr), (0, ""))
                for words in ("clean wins", "down per fight", "of the damage", "used per fight"):
                    self.assertIn(words, out.stdout)

    def test_dirty_tricks_shows_fights_that_never_ended(self):
        self.assertIn("unfinished", run("tricks.py", "2", "--looks", "8").stdout)


if __name__ == "__main__":
    unittest.main()
