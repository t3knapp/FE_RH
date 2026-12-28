"""Rules that breaking the code on purpose showed no other test was watching."""

import unittest

import tricks
import warlord
from encore import Encore
from fight import MAX_TURNS, Crits, Fight, Mechanic
from tricks import at
from test_tricks import state


def fight(*units, mechanic=None, dice=0.0):
    """Units are (weapon, health, power, defense, skill, move, foe, x, y, speed). dice: what every roll gives."""
    f = Fight(units, mechanic or Mechanic(), 1)
    f.rnd = type("Dice", (), {"random": lambda _: dice})()
    return f


def you(skill=5, move=4, x=1, y=1, hp=30):
    return ("sword", hp, 15, 5, skill, move, False, x, y)


def rival(skill=5, move=4, x=2, y=1, hp=90):
    return ("sword", hp, 15, 5, skill, move, True, x, y)


class Chances(unittest.TestCase):
    def test_solid_hit_chance(self):
        for mine, theirs, chance in ((5, 5, 65), (8, 5, 80), (5, 8, 50), (30, 0, 100), (0, 30, 20)):
            f = fight(you(mine), rival(theirs))
            self.assertEqual(f.forecast(f.units[0], 1, 1, f.units[1])[2], chance)


class Walking(unittest.TestCase):
    def test_distance_and_nobody_walks_through_rivals_or_pillars(self):
        f = fight(you(move=2, x=2, y=3), rival(x=3, y=3))
        tiles = f.reach(f.units[0])
        self.assertTrue({(0, 3), (1, 2), (3, 2), (2, 5)} <= set(tiles))
        self.assertFalse({(3, 3), (4, 3), (5, 3), (2, 6)} & set(tiles))
        f = fight(you(move=1, x=2, y=1), rival(x=6, y=6))
        self.assertNotIn((3, 1), f.reach(f.units[0]), "a pillar")

    def test_walks_through_friends_but_cannot_stop_there(self):
        f = fight(you(move=2, x=2, y=3), you(x=3, y=3), rival(x=6, y=6))
        tiles = f.reach(f.units[0])
        self.assertIn((4, 3), tiles)
        self.assertNotIn((3, 3), tiles)


class Turns(unittest.TestCase):
    def test_roar_stops_at_ten(self):
        f = fight(you(), rival(hp=5))
        f.roar = 10
        f.blow(*f.units, False)
        self.assertEqual(f.roar, 10)

    def test_moving_clears_off_balance(self):
        f = fight(you(), rival())
        f.units[0].off = True
        f.act(f.units[0], (0, 1, 2, None))
        self.assertFalse(f.units[0].off)

    def after_one_turn(self, *units):
        """The fight as your second turn starts."""
        f = fight(*units)
        sides = []

        def side(foe, real=f.side):
            sides.append(foe)
            if len(sides) == 3:
                raise StopIteration
            real(foe)

        f.side = side
        with self.assertRaises(StopIteration):
            f.play()
        return f

    def test_roar_fades_faster_if_you_did_not_attack(self):
        self.assertEqual(self.after_one_turn(you(move=0), rival(move=0, x=6, y=5)).roar, 1)
        self.assertEqual(self.after_one_turn(you(hp=90), rival()).roar, 2)

    def test_everyone_can_hit_back_again_each_turn(self):
        self.assertTrue(all(u.ans for u in self.after_one_turn(you(hp=90), rival()).units))

    def test_a_fight_nobody_ends_stops_at_the_limit_and_is_not_a_win(self):
        q = fight(you(move=0), rival(move=0, x=6, y=5)).play()
        self.assertEqual((q["win"], q["turns"], MAX_TURNS), (False, 20, 20))


class EncoreRules(unittest.TestCase):
    def after(self, mechanic, cheered=False, roar=3):
        f = fight(you(hp=90), rival(hp=900), mechanic=mechanic)
        f.roar, f.cheered = roar, cheered
        f.mechanic.after_side(f, False)
        return f

    def test_needs_enough_roar(self):
        self.assertEqual([self.after(Encore(need=4), roar=r).notes["encores"] for r in (3, 4)], [0, 1])

    def test_can_need_a_crit_or_kill_first(self):
        self.assertEqual([self.after(Encore(earned=True), c).notes["encores"] for c in (False, True)], [0, 1])

    def test_can_leave_them_off_balance(self):
        self.assertEqual([self.after(Encore(tired=t)).units[0].off for t in (False, True)], [False, True])

    def test_rivals_answer_exactly_once(self):
        f = self.after(Encore(answered=True))
        f.units[0].ans = False
        healths = []
        for _ in range(2):
            f.mechanic.after_side(f, True)
            healths.append(f.units[0].hp)
        self.assertEqual(healths, [70, 70], "10 from the hit back to the encore, 10 from their extra go")


class WarlordRules(unittest.TestCase):
    def test_uses_the_rules_in_the_design(self):
        f = fight(you(), rival(), mechanic=warlord.Rules())
        self.assertEqual((f.min_damage, f.mechanic.need, f.mechanic.cost), (0, 4, 3))
        self.assertIsInstance(f.crits, Crits)


class TricksRules(unittest.TestCase):
    def test_rival_walks_no_further_than_its_move(self):
        s = state(("bruiser", 0, 3), ("lance", 7, 3, 30, 10, 3))
        tricks.rivals(s)
        self.assertEqual(s.units[1].pos, at(4, 3))

    def test_spark_jumps_two_tiles_and_no_further(self):
        for x, hp in ((5, 25), (6, 30)):
            s = state(("bruiser", 2, 2), ("lance", 3, 2, 30, 10, 4), ("axe", x, 2, 30, 10, 4))
            tricks.element(s, 0, s.units[1], "spark")
            self.assertEqual(s.units[2].hp, hp)

    def test_no_more_than_three_traps(self):
        s = state(("trapper", 2, 2), ("lance", 6, 2, 30, 10, 4))
        for tile in (at(1, 1), at(1, 2), at(1, 3), at(2, 3)):
            tricks._do(s, 0, (at(2, 2), "snare", tile, None))
        self.assertEqual(len(s.traps), 3)

    def test_enchanted_weapon_can_hit_harder(self):
        s = state(("bruiser", 2, 2), ("lance", 3, 2, 30, 10, 4), edge=2)
        s.enchant(s.units[0], "fire", 0)
        s.act(0, "hit", s.units[1])
        self.assertEqual(s.units[1].hp, 18)


if __name__ == "__main__":
    unittest.main()
