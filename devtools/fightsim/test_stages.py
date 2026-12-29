"""The eight stages of a run: who stands where, and that only loot or powers differ between the cases compared."""

import unittest

import classes
import stages


def sides(units):
    return [u for u in units if not u[6]], [u for u in units if u[6]]


class Stages(unittest.TestCase):
    def test_eight_that_grow(self):
        self.assertEqual(len(stages.STAGES), 8)
        self.assertEqual([s.level for s in stages.STAGES], [1, 2, 3, 4, 5, 6, 7, 9])
        self.assertEqual([s.team for s in stages.STAGES], [3, 3, 3, 4, 4, 4, 4, 4])

    def test_stats_match_the_library_where_it_has_them_and_climb_between(self):
        for key, build in classes.BUILDS.items():
            for level in (1, 3, 6, 9):
                self.assertEqual(stages.stats(key, level), build[f"level{level}"])
            for stat in ("hp", "pow", "spd"):
                climb = [stages.stats(key, level)[stat] for level in range(1, 10)]
                self.assertEqual(climb, sorted(climb))

    def test_a_level_between_promotions_gives_one_health_and_three_points(self):
        """As stats.md says. What a promotion adds must wait for the promotion."""
        for key in classes.BUILDS:
            for low, levels in ((1, (2,)), (3, (4, 5)), (6, (7, 8))):
                start = stages.stats(key, low)
                for level in levels:
                    now, up = stages.stats(key, level), level - low
                    self.assertEqual(now["hp"], start["hp"] + up)
                    points = sum(now[k] - start[k] for k in now if k != "hp")
                    self.assertEqual(points, 3 * up)

    def test_powers_a_step_behind_and_ahead(self):
        who = ("Blade", "Swordmaster", "Assassin", "Assassin")
        at = lambda level, step: stages.powers(who, level, step)
        self.assertEqual([at(1, s) for s in (-1, 0, 1)], [((), ()), (("Blade",), ()), (("Blade", "Swordmaster"), ())])
        self.assertEqual([at(5, s)[0] for s in (-1, 0, 1)], [("Blade",), ("Blade", "Swordmaster"), ("Blade", "Swordmaster", "Assassin")])
        self.assertEqual([at(7, s)[1] for s in (-1, 0, 1)], [(), (), ("Assassin",)])
        self.assertEqual([sorted(at(9, s)[1]) for s in (-1, 0, 1)], [[], ["Assassin"], ["Assassin", "Swordmaster"]])

    def test_only_the_noble_is_a_legend(self):
        """REWARDS.md: level 9 and two epithets, so one or two a run. The rest are champions who kept gaining levels."""
        key = ("Blade", "Swordmaster", "Assassin")
        champion = stages.stats(key, 9, legend=False)
        self.assertEqual(champion["hp"], stages.stats(key, 6)["hp"] + 3)
        self.assertEqual(sum(champion.values()), sum(stages.stats(key, 6).values()) + 12)
        self.assertEqual(stages.powers((*key, "Assassin"), 9, legend=False), stages.powers((*key, "Assassin"), 8))
        for seed in range(8):
            team = sides(stages.matchup(seed, stages.STAGES[7], stages.CASES["typical"], 1.2))[0]
            self.assertEqual([bool(u[-1]) for u in team], [True, False, False, False])


class Cases(unittest.TestCase):
    def units(self, seed, stage, case):
        return stages.matchup(seed, stage, stages.CASES[case], tough=1.2)

    def test_only_what_the_case_names_differs(self):
        for stage in stages.STAGES:
            for seed in range(8):
                mine, theirs = sides(self.units(seed, stage, "typical"))
                self.assertEqual(len(mine), stage.team)
                self.assertIn(len(theirs), (4, 5))
                for name, case in stages.CASES.items():
                    other, foes = sides(self.units(seed, stage, name))
                    self.assertEqual(foes, theirs)
                    self.assertEqual(len(other), stage.team - case.short)
                    for a, b in zip(mine, other):
                        self.assertEqual((a[1], *a[3:11]), (b[1], *b[3:11]), "stats but attack, and tiles")
                        self.assertEqual(b[2] - a[2], stage.gear[case.gear] - stage.gear["mid"])
                        if not case.powers:
                            self.assertEqual((a[0], a[11:]), (b[0], b[11:]), "weapon and powers, as a power can bring its own weapon")

    def test_gear_is_fixed_for_a_stage_with_mid_between_poor_and_good(self):
        for stage in stages.STAGES[1:]:
            self.assertLess(stage.gear["poor"], stage.gear["mid"])
            self.assertLess(stage.gear["mid"], stage.gear["good"])
        self.assertEqual(set(stages.STAGES[0].gear.values()), {0}, "nothing won yet")

    def test_saving_roar_buys_nothing(self):
        q = stages.play_one((3, 4, "saves roar", 1.2, False))
        self.assertFalse({"encore", "sure crit"} & set(q["moves"]))


class Report(unittest.TestCase):
    def test_a_win_needs_the_noble_alive(self):
        q = lambda win, noble, lost, saved=0: {"win": win, "first lost": noble, "lost": lost, "saved": saved, "health": 50}
        rows = [q(True, False, 0), q(True, False, 2, 1), q(True, True, 1), q(False, True, 4)]
        self.assertEqual(stages.summary(rows), {
            "won": .5, "clean": .25, "health": 50, "lost": 1, "saved": .5, "two lost": .5, "noble lost": .5})


if __name__ == "__main__":
    unittest.main()
