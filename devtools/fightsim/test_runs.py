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

    def test_the_road_pays_a_recruit_one_time_in_three_and_a_lesson_one_in_six(self):
        r = random.Random(1)
        paid = [runs.road(team(1, 1), 2, r, 2) for _ in range(1200)]
        self.assertAlmostEqual(sum(len(t) == 4 for t in paid) / 1200, 1 / 3, delta=.05)
        self.assertAlmostEqual(sum(t[0].lessons for t in paid) / 1200, 1 / 6, delta=.05)

    def test_a_big_fights_reward_is_named_before_anyone_falls(self):
        """A team of four can't have asked for a recruit, so someone who dies there costs the rest action."""
        r = random.Random(1)
        for fight in (3, 6):
            for _ in range(20):
                self.assertEqual([len(runs.road(team(1, 1, 1), fight, r, had)) for had in (4, 3)], [3, 4])
                self.assertEqual(runs.road(team(1, 1, 1), fight, r, 4)[0].lessons, 1)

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


    def test_saved_then_raised_then_killed_is_dead(self):
        f = runs.battle(team(1, 1), 4, runs.CASES["typical"], 1.2, 3)
        u, foe = f.units[0], next(x for x in f.units if x.foe)
        foe.pow = 200
        f.rnd = type("Dice", (), {"random": lambda _: 0.0})()
        f.roar = 9
        f.blow(foe, u, False)
        self.assertEqual(f.standing()[0], 0)
        u.hp, f.roar = 5, 0  # a Bishop got them up
        f.blow(foe, u, False)
        self.assertIsNone(f.standing()[0])

    def test_only_the_noble_is_a_legend_and_only_in_the_last_fight(self):
        free = lambda fight, noble: bool(runs.member(Fighter(5, lessons=2), fight, runs.CASES["typical"], noble)[-1])
        self.assertEqual([free(8, True), free(9, True), free(9, False)], [False, True, False])


class Roar(unittest.TestCase):
    """When each plan pays: freely, never, or carefully, which keeps 5 so the crowd still saves people."""

    def fight(self, plan, roar, *rivals, hp=90, off=True):
        f = runs.battle(team(1), 4, runs.CASES[plan], 1, 3)
        f.units = f.units[: 1 + len(rivals)]
        u = f.units[0]
        u.x, u.y, u.k, u.pow, u.hp, u.max, u.can, u.free = 1, 1, "sword", 20, hp, 90, frozenset(), frozenset()
        for b, (x, y, health) in zip(f.units[1:], rivals):
            b.x, b.y, b.k, b.pow, b.df, b.hp, b.max, b.spd, b.mv, b.off = x, y, "sword", 20, 0, health, 90, 0, 0, off
        f.roar = roar
        return f

    def test_a_sure_crit(self):
        for plan, roar, health, buys in (("typical", 3, 90, True), ("saves roar", 9, 90, False), ("careful", 7, 90, False), ("careful", 8, 90, True),
                                         ("careful", 3, 40, True), ("careful", 3, 41, False)):
            with self.subTest(plan, roar=roar, health=health):
                f = self.fight(plan, roar, (2, 1, health), hp=20)
                self.assertEqual(f.sure(f.units[0], f.units[1]), buys)

    def test_ending_the_fight_means_the_last_rival(self):
        f = self.fight("careful", 3, (2, 1, 10), (1, 2, 90))
        self.assertFalse(f.sure(f.units[0], f.units[1]))

    def test_an_encore(self):
        for plan, roar, health, buys in (("typical", 4, 90, True), ("saves roar", 9, 90, False), ("careful", 7, 90, False), ("careful", 8, 90, True),
                                         ("careful", 4, 10, True), ("careful", 4, 11, False)):
            with self.subTest(plan, roar=roar, health=health):
                f = self.fight(plan, roar, (2, 1, health), hp=20, off=False)
                f.mechanic.after_side(f, False)
                self.assertEqual(f.notes["encores"], int(buys))

    def test_careful_or_safe_also_pays_when_nobody_could_fall_next_turn(self):
        blow = 20 - runs.battle(team(1), 4, runs.CASES["typical"], 1, 3).units[0].df
        for hp, buys in ((blow, False), (blow + 1, True)):
            f = self.fight("careful or safe", 4, (2, 1, 90), hp=hp)
            self.assertEqual(f.sure(f.units[0], f.units[1]), buys, hp)
        f = self.fight("careful or safe", 4, (2, 1, 90), (1, 2, 90), hp=blow + 1)
        self.assertFalse(f.sure(f.units[0], f.units[1]), "two of them together could")
        f = self.fight("careful or safe", 4, (2, 1, 90), (6, 5, 90), hp=blow + 1)
        self.assertTrue(f.sure(f.units[0], f.units[1]), "the other is out of reach")

    def test_an_encore_is_safe_only_if_it_is_where_it_ends(self):
        """The encore itself can walk someone into reach."""
        for far, buys in (((4, 1), False), ((2, 1), True)):
            f = self.fight("careful or safe", 4, (*far, 90), hp=1, off=False)
            f.units[0].mv = 4
            f.units[1].pow = f.units[0].df + (5 if buys is False else 0)
            f.mechanic.after_side(f, False)
            self.assertEqual(f.notes["encores"], int(buys), far)

    def test_thinking_ahead_pays_only_for_what_helps(self):
        """It pays to win or to stay alive, and keeps 5 when that is what saves somebody."""
        for hp, buys in ((5, 1), (90, 0)):  # the rival would down the noble, or walk into a hit back that ends the fight for free
            f = self.fight("thinks ahead", 4, (2, 1, 10), hp=hp, off=False)
            f.mechanic.after_side(f, False)
            self.assertEqual((f.notes["encores"], f.over()), (buys, bool(buys)))
        f = self.fight("thinks ahead", 5, (2, 1, 90), hp=5, off=False)
        f.units[0].mv = 0
        f.mechanic.after_side(f, False)
        self.assertEqual(f.notes["encores"], 0, "they are about to fall, and 5 saves them")
        for health, roar in ((40, 4), (90, 5)):  # a win, or a noble who falls next turn unless the crowd saves them
            f = self.fight("thinks ahead", 5 if health > 40 else 6, (2, 1, health), hp=5)
            f.units[0].mv = 0
            u, move, *more = f.choose([f.units[0]])
            f.go(u, move, *more)
            self.assertEqual(f.roar >= 5, health > 40)

    def test_the_highest_roar_of_a_fight_is_kept(self):
        f = self.fight("saves roar", 6, (2, 1, 5), off=False)
        f.rnd = type("Dice", (), {"random": lambda _: 0.0})()
        f.blow(f.units[0], f.units[1], False)
        top = f.roar
        f.roar = 0
        self.assertGreater(top, 6)
        self.assertEqual(f.result()["peak"], top)


class Tuning(unittest.TestCase):
    """With fights that go one way, so only the search and who arrives are tested."""

    def setUp(self):
        self.real, self.met = runs.battle, []

        def battle(team, fight, case, tough, seed, planner=True):
            self.met.append((fight, tough))
            return type("Told", (), {"play": lambda _: {"win": tough < 1.2}, "standing": lambda _: [1 if tough < 1.2 else None] + [1] * (len(team) - 1)})()

        runs.battle = battle

    def tearDown(self):
        runs.battle = self.real

    def test_a_team_arrives_after_every_fight_before(self):
        arrived = runs.arrivals([(1, (.5, .6, .7))], 4)
        self.assertEqual(self.met, [(1, .5), (2, .6), (3, .7)])
        self.assertEqual(len(arrived), 1)
        self.assertEqual(runs.arrivals([(1, (.5, 2, .7))], 4), [], "the noble died on the way")

    def test_it_finds_where_wins_turn_to_losses(self):
        pool = type("Pool", (), {"map": lambda _, f, xs, chunksize=1: [f(x) for x in xs]})()
        best, won, teams = runs.tune(pool, 3, .5, [.5, .5], n=4)
        self.assertAlmostEqual(best, 1.2, delta=.05)
        self.assertEqual(teams, 4)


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

    def test_what_a_rest_and_the_road_give_is_kept(self):
        q = self.outcome((True, [1, None, None]), *[(True, [1])] * 8)
        self.assertEqual(q["sizes"][:2], [3, 4], "one roll filled three places")
        self.assertEqual(sum(q["rests"].values()), 8, "one after every win but the last")
        self.assertGreater(max(f.lessons for f in runs.play_run(1, "typical", (1,) * 4, battle=self.easy)["team"]), 0)

    def test_the_run_takes_the_road_with_the_size_it_went_in_with(self):
        seen, real = [], runs.road
        runs.road = lambda team, fight, r, had: seen.append((fight, had)) or real(team, fight, r, had)
        try:
            self.outcome(*[(True, [1])] * 2, (True, [1, 1, 1, None]), *[(True, [1])] * 6)
        finally:
            runs.road = real
        self.assertEqual(seen[2], (3, 4))

    def paid(self, roar, shop=False, wins=(True,) * 9):
        """A run of nine fights that end with this much roar, and who had bought gear in each."""
        seen, script = [], iter(wins)

        def battle(team, *_):
            seen.append([f.bought for f in team])
            won = next(script)
            return type("Told", (), {"play": lambda _: {"win": won, "roar": roar, "peak": roar}, "standing": lambda _: [1] * len(team)})()

        return runs.play_run(1, "typical", (1,) * 9, battle=battle, shop=shop), seen

    def test_a_win_pays_its_purse_and_a_coin_for_each_roar_left(self):
        q, seen = self.paid(4)
        self.assertEqual(q["coins"], 3 * 3 + 3 * 5 + 2 * 7 + 8 * 4, "the last fight pays in freedom")
        self.assertFalse(any(map(any, seen)), "no shop")
        self.assertEqual((q["roar"], q["peak"]), ([4] * 9, [4] * 9))
        self.assertEqual(self.paid(4, wins=(False,) + (True,) * 8)[0]["coins"], 2 * 3 + 3 * 5 + 2 * 7 + 7 * 4, "a loss pays nothing")

    def test_the_shop_sells_good_gear_before_the_big_fights_the_noble_first(self):
        q, seen = self.paid(2, shop=True)  # 10 coins before fight 3, so one steel
        self.assertEqual([sum(s) for s in seen[:3]], [0, 0, 1])
        self.assertTrue(seen[2][0])
        self.assertEqual(sum(seen[5]), 2, "5 + 7 + 7 more, so one more steel")
        self.assertEqual(q["coins"], 10 - 10 + 19 - 10 + 7 + 9 + 9 - 20)
        self.assertEqual(sum(seen[8]), 3, "a showpiece costs 20")

    def test_bought_gear_is_as_good_as_good_gear(self):
        at = lambda f, case: runs.member(f, 5, runs.CASES[case], False)
        self.assertEqual(at(Fighter(5, bought=True), "typical"), at(Fighter(5), "good gear"))

    @staticmethod
    def easy(team, *_):
        return type("Told", (), {"play": lambda _: {"win": True}, "standing": lambda _: [1] * len(team)})()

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
