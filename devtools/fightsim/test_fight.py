"""Run: python3 -m unittest, from this folder."""

import unittest

from encore import Encore
from fight import Fight, Mechanic, random_matchup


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


if __name__ == "__main__":
    unittest.main()
