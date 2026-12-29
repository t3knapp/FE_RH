"""Run: python3 -m unittest, from this folder."""

import unittest

from encore import Encore
from fight import Crits, Fight, Mechanic, compare, difference, random_matchup


def fight(*units, mechanic=None):
    """Units are (weapon, health, power, defense, skill, move, foe, x, y)."""
    return Fight(units, mechanic or Mechanic(), 1)


class Rules(unittest.TestCase):
    def test_winning_weapon_unbalances_then_sure_critical(self):
        f = fight(("axe", 20, 15, 5, 30, 4, False, 1, 1), ("lance", 40, 12, 5, 0, 4, True, 2, 1))
        you, foe = f.units
        f.blow(you, foe, False)
        self.assertEqual((foe.hp, foe.off), (30, True))
        self.assertEqual(f.forecast(you, 1, 1, foe)[0::2], (20, 100))
        f.blow(you, foe, False)
        self.assertEqual((foe.hp, foe.off, f.roar), (10, False, 4))

    def test_caught_between_two_unbalances(self):
        f = fight(
            ("bow", 20, 12, 5, 9, 4, False, 1, 1),
            ("bow", 20, 12, 5, 9, 4, False, 3, 1),
            ("lance", 40, 12, 5, 0, 4, True, 2, 1),
        )
        self.assertTrue(f.forecast(f.units[0], 1, 1, f.units[2])[3])
        self.assertFalse(f.forecast(f.units[0], 2, 2, f.units[2])[3])

    def test_brace_halves_and_keeps_balance(self):
        f = fight(("axe", 20, 15, 5, 30, 4, False, 1, 1), ("lance", 40, 12, 5, 0, 4, True, 2, 1))
        f.units[1].br = True
        f.blow(f.units[0], f.units[1], False)
        self.assertEqual((f.units[1].hp, f.units[1].off), (35, False))

    def test_one_hit_back_a_turn(self):
        f = fight(("lance", 30, 10, 5, 5, 4, False, 1, 1), ("lance", 90, 10, 5, 5, 4, True, 2, 1))
        you, foe = f.units
        f.act(you, (0, 1, 1, foe))
        after = you.hp
        f.act(you, (0, 1, 1, foe))
        self.assertLess(after, 30)
        self.assertEqual(you.hp, after)

    def test_crowd_saves_at_five(self):
        for roar, want in ((5, (0, 1)), (4, (1, 0))):
            f = fight(("bow", 1, 9, 0, 5, 4, False, 1, 1), ("axe", 20, 15, 5, 5, 4, True, 2, 1))
            f.roar = roar
            f.blow(f.units[1], f.units[0], False)
            self.assertEqual((f.dead, f.saved), want)

    def test_same_seed_same_fight(self):
        for m in (Mechanic(), Encore()):
            runs = [Fight(random_matchup(3), m, 5).play() for _ in range(2)]
            self.assertEqual(*runs)

    def test_both_sides_get_the_same_units(self):
        units = random_matchup(8)
        half = len(units) // 2
        self.assertEqual([u[:6] for u in units[:half]], [u[:6] for u in units[half:]])

    def test_encore_costs_roar_and_is_once_a_turn(self):
        f = fight(
            ("lance", 30, 10, 5, 5, 4, False, 1, 1),
            ("lance", 90, 10, 5, 5, 4, True, 2, 1),
            mechanic=Encore(),
        )
        f.side(False)
        before = f.units[1].hp
        f.mechanic.after_side(f, False)
        self.assertEqual((f.roar, f.notes["encores"]), (0, 1))
        self.assertLess(f.units[1].hp, before)

    def test_starting_roar_can_change(self):
        self.assertEqual(Fight(random_matchup(1), Encore(roar=0), 1).roar, 0)

    def test_result_reports_the_roar_left(self):
        f = Fight(random_matchup(1), Mechanic(), 1)
        self.assertEqual(f.play()["roar"], f.roar)


class CritRules(unittest.TestCase):
    """COMBAT.md, "Crits": a base chance, +30 on someone off balance, and a sure crit for 3 roar."""

    def pair(self, dice, crits, roar=3):
        """You (skill 5, sure to land a solid hit) and an off balance rival."""
        f = fight(("sword", 30, 15, 5, 5, 4, False, 1, 1), ("sword", 90, 15, 5, -5, 4, True, 2, 1))
        f.crits, f.roar, f.units[1].off = crits, roar, True
        f.rnd = type("Dice", (), {"random": lambda _, d=iter(dice): next(d)})()
        return f, *f.units

    def test_chance_is_skill_plus_30_on_someone_off_balance(self):
        for off, die, hp in ((True, 0.34, 70), (True, 0.36, 80), (False, 0.04, 70), (False, 0.06, 80)):
            f, you, foe = self.pair((0, die), Crits(sure_cost=None))
            foe.off = off
            f.blow(you, foe, False)
            self.assertEqual((foe.hp, foe.off), (hp, False))

    def test_a_graze_is_never_a_crit(self):
        f, you, foe = self.pair((0.99, 0), Crits(sure_cost=None))
        foe.skl = 5
        f.blow(you, foe, False)
        self.assertEqual((foe.hp, f.roar), (85, 3))

    def test_sure_crit_costs_three_and_the_crit_earns_nothing(self):  # Tyler, 2026-12-29: "paid crits gen no roar for sure"
        f, you, foe = self.pair((0,), Crits())
        f.blow(you, foe, False)
        self.assertEqual((foe.hp, f.roar), (70, 0))

    def test_no_sure_crit_without_the_roar(self):
        f, you, foe = self.pair((0, 0.9), Crits(), roar=2)
        f.blow(you, foe, False)
        self.assertEqual((foe.hp, f.roar), (80, 2))

    def test_rivals_cannot_buy_one(self):
        f, you, foe = self.pair((0, 0.9), Crits())
        you.off, foe.skl = True, 30
        f.blow(foe, you, False)
        self.assertEqual((you.hp, f.roar), (20, 3))

    def test_hitting_back_can_crit_but_buys_and_earns_nothing(self):
        f, you, foe = self.pair((0, 0), Crits())
        f.blow(you, foe, True)
        self.assertEqual((foe.hp, f.roar), (70, 3))


class Matchups(unittest.TestCase):
    def test_teams_can_differ(self):
        units = random_matchup(8, same=False)
        yours, theirs = ([u[:6] for u in units if u[6] == foe] for foe in (False, True))
        self.assertNotEqual(yours, theirs)

    def test_rivals_can_outnumber_you(self):
        units = random_matchup(8, extra=1)
        self.assertEqual(sum(u[6] for u in units), sum(not u[6] for u in units) + 1)


class Planner(unittest.TestCase):
    def test_same_seed_same_fight(self):
        runs = [Fight(random_matchup(3), Encore(), 5, planner=True).play() for _ in range(2)]
        self.assertEqual(*runs)

    def test_weighing_choices_leaves_the_fight_alone(self):
        f = Fight(random_matchup(3), Encore(), 5, planner=True)
        look = lambda: ([[getattr(u, k) for k in u.__slots__] for u in f.units], f.roar, f.dead, dict(f.notes), f.rnd.getstate())
        before = look()
        f.choose(f.live(False))
        self.assertEqual(look(), before)

    def test_beats_the_simple_player(self):
        wins = {p: sum(Fight(random_matchup(i), Mechanic(), i, planner=p).play()["win"] for i in range(80)) for p in (True, False)}
        self.assertGreater(wins[True], wins[False] + 5)


class Difference(unittest.TestCase):
    def test_paired_difference_and_margin(self):
        results = {"a": [{"win": True}, {"win": True}], "b": [{"win": True}, {"win": False}]}
        gap, margin = difference(results, "a", "b", "win")
        self.assertEqual(gap, 0.5)
        self.assertAlmostEqual(margin, 0.98)

    def test_identical_rules_do_not_differ(self):
        results = compare({"a": Mechanic(), "b": Mechanic()}, 10)
        self.assertEqual(difference(results, "a", "b", "win"), (0, 0))


if __name__ == "__main__":
    unittest.main()
