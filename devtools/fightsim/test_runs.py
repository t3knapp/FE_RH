"""Whole runs: what carries over from one fight to the next. The rules are in docs/arena/BREAK.md and RUN.md."""

import random
import unittest

import runs
from runs import Fighter


def team(*health):
    return [Fighter(seed=i, health=h) for i, h in enumerate(health)]


class Between(unittest.TestCase):
    def test_everyone_heals_a_third_and_the_dead_are_gone(self):
        after = runs.settle(team(1, 1, 1, 1), [.9, .3, None, .5])
        self.assertEqual([f.seed for f in after], [0, 1, 3])
        for f, health in zip(after, (1, .3 + 1 / 3, .5 + 1 / 3)):
            self.assertAlmostEqual(f.health, health)

    def test_whoever_the_crowd_saved_starts_at_half_and_the_free_healing_does_not_help(self):
        after = runs.settle(team(1, 1), [1, 0])
        self.assertEqual((after[1].health, after[1].hurt), (.5, True))
        self.assertEqual([(f.health, f.hurt) for f in runs.patch_up(after)], [(1, False)] * 2)
        later = runs.settle(after, [1, .5])
        self.assertFalse(later[1].hurt, "fine again after that one fight")

    def test_one_roll_of_three_fills_every_gap(self):
        r = random.Random(1)
        self.assertEqual(len(runs.recruit(team(1), r)), 4)
        self.assertEqual(len(runs.recruit(team(1, 1, 1), r)), 4)
        full = team(1, 1, 1, 1)
        self.assertEqual(runs.recruit(full, r), full)
        new = runs.recruit(team(1, .5), r)[2:]
        self.assertEqual([(f.health, f.lessons, f.recruit) for f in new], [(1, 0, True)] * 2)

    def test_one_extra_lesson_each_circuit_the_noble_first(self):
        t = team(1, 1)
        for lessons in ((1, 0), (1, 1), (1, 1)):
            t = runs.train(t, fight=2)
            self.assertEqual(tuple(f.lessons for f in t), lessons)
        self.assertEqual([f.lessons for f in runs.train(t, fight=3)], [1, 1], "still the first circuit")
        self.assertEqual([f.lessons for f in runs.train(t, fight=4)], [2, 1])

    def test_a_rest_fills_gaps_first_then_heals_then_trains(self):
        r = random.Random(1)
        choice = lambda *health: runs.rest(team(*health), 2, r)[1]
        self.assertEqual([choice(1, 1, .4), choice(1, 1, 1, .4), choice(1, 1, .9, .9)], ["recruit", "patch up", "train"])


class Fielded(unittest.TestCase):
    def test_level_health_and_gear(self):
        typical, good, poor = (runs.CASES[c] for c in ("typical", "good gear", "poor gear"))
        old, taught, new = Fighter(5), Fighter(5, lessons=1), Fighter(5, recruit=True)
        at = lambda f, fight, case=typical: runs.member(f, fight, case, False)
        self.assertEqual(at(taught, 4)[1], at(old, 5)[1], "a lesson is a level")
        self.assertEqual(at(new, 5), at(old, 5), "a recruit comes at the team's level with middling gear")
        self.assertGreater(at(new, 5, poor)[2], at(old, 5, poor)[2], "better than what a poor team has")
        self.assertEqual(at(new, 5, good)[2], at(old, 5, good)[2], "and takes over the gear of the dead")

    def test_a_fight_starts_with_the_health_they_have(self):
        f = runs.battle(team(1, .5, .25), 4, runs.CASES["typical"], 1.2, 3)
        mine = [u for u in f.units if not u.foe]
        self.assertEqual([u.hp for u in mine], [round(u.max * h) for u, h in zip(mine, (1, .5, .25))])
        self.assertEqual({u.foe for u in f.units}, {True, False})

    def test_who_died_matches_what_the_fight_counted(self):
        seen = set()
        for seed in range(30):
            f = runs.battle(team(1, 1, 1, 1), 5, runs.CASES["saves roar"], 1.4, seed, planner=False)
            q = f.play()
            states = f.standing()
            self.assertEqual(states.count(None), q["lost"], seed)
            self.assertEqual(states[0] is None, q["first lost"])
            seen |= {None if s is None else s == 0 for s in states}
        self.assertEqual(seen, {None, True, False}, "someone died, someone was saved and someone stood")


class WholeRuns(unittest.TestCase):
    def outcome(self, *fights):
        """A run whose fights go as told: (won, how each fighter stands)."""
        script = iter(fights)

        class Told:
            def __init__(self, team):
                self.won, self.states = next(script)
                self.states = (self.states + [1] * 4)[: len(team)]

            def play(self):
                return {"win": self.won}

            def standing(self):
                return self.states

        return runs.play_run(1, "typical", (1,) * 9, battle=lambda team, *_: Told(team))

    def test_nine_wins_finish(self):
        q = self.outcome(*[(True, [1])] * 9)
        self.assertEqual((q["finished"], q["won"], q["ended"]), (True, 9, "free"))

    def test_the_nobles_death_ends_it_even_in_a_win(self):
        q = self.outcome((True, [1]), (True, [None]))
        self.assertEqual((q["finished"], q["reached"], q["ended"]), (False, 2, "the noble died"))

    def test_a_loss_the_noble_survives_pays_nothing_and_the_run_goes_on(self):
        q = self.outcome((False, [0, None, None]), *[(True, [1])] * 8)
        self.assertEqual((q["finished"], q["won"]), (True, 8))
        self.assertEqual(q["sizes"][:2], [3, 1], "no reward and no rest, so nobody new")

    def test_but_not_the_last_one(self):
        q = self.outcome(*[(True, [1])] * 8, (False, [0]))
        self.assertEqual((q["finished"], q["reached"], q["ended"]), (False, 9, "lost the last fight"))

    def test_tuning_meets_the_teams_that_get_that_far(self):
        """They arrive with the wounds, lessons and recruits of the fights before, not fresh."""
        arrived = runs.arrivals([(s, (.5, .6, .9)) for s in range(12)], 4, planner=False)
        self.assertTrue(arrived)
        self.assertTrue(any(f.lessons for team in arrived for f in team))
        self.assertTrue(any(len(team) == 4 for team in arrived))
        full = runs.play_run(0, "typical", (.5, .6, .9) + (1,) * 6, planner=False)
        if full["reached"] > 3:
            self.assertEqual(len(runs.arrivals([(0, (.5, .6, .9))], 4, planner=False)[0]), full["sizes"][3])

    def test_the_same_seed_is_the_same_run(self):
        play = lambda: runs.play_run(3, "typical", (.6,) * 9, planner=False)
        self.assertEqual(play(), play())


if __name__ == "__main__":
    unittest.main()
