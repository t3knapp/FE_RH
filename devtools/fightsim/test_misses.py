"""Hit and miss, B81: Fire Emblem's own chance to hit, and a miss does nothing. Grazes stay the default, for the older numbers."""

import random
import unittest
from unittest import mock

import bosses
import mastery
import runs
from fight import Crits, Fight, Misses, lands
from runs import Fighter
from test_mastery import Still, fight


class Chance(unittest.TestCase):
    def pct(self, k, skl, spd, against="fists", **foe):
        """The shown chance of this weapon, with this skill, against this speed."""
        f = fight(k, 0, ((1, 1),), ((2, 1),))
        you, b = f.units
        you.skl, b.spd, b.k, f.misses = skl, spd, against, Misses()
        for name, value in foe.items():
            setattr(b, name, value)
        return f.chance(you, b)

    def test_weapon_hit_plus_twice_skill_minus_twice_speed(self):
        for k, hit in (("sword", 75), ("lance", 70), ("axe", 65), ("bow", 70), ("longbow", 70), ("farbow", 70), ("magic", 90)):
            self.assertEqual(self.pct(k, 0, 0), hit, k)
        self.assertEqual(self.pct("sword", 6, 4), 75 + 12 - 8)

    def test_the_triangle_is_worth_fifteen_either_way(self):
        self.assertEqual([self.pct("sword", 0, 0, k) for k in ("axe", "lance", "sword", "bow")], [90, 60, 75, 75])

    def test_never_below_0_or_above_100(self):
        self.assertEqual((self.pct("axe", 0, 60), self.pct("sword", 30, 0)), (0, 100))

    def test_the_game_rolls_twice_and_averages(self):
        self.assertEqual((lands(0), lands(100)), (0, 100))
        self.assertAlmostEqual(lands(50), 50.5, places=6)
        self.assertAlmostEqual(lands(75), 87.75, delta=.6)
        self.assertAlmostEqual(lands(25), 12.75, delta=.6)

    def test_someone_off_balance_held_or_frozen_is_always_hit_unless_switched_off(self):
        for trouble in ({"off": True}, {"tr": {"held": 1}}, {"tr": {"frozen": 1}}):
            f = fight("sword", 0, ((1, 1),), ((2, 1),))
            f.crits = None if "off" not in trouble else Crits(luck=False, sure_cost=None)
            you, b = f.units
            b.spd = 60
            for name, value in trouble.items():
                setattr(b, name, value)
            f.misses = Misses()
            self.assertEqual(f.forecast(you, 1, 1, b)[2], 100, trouble)
            f.misses = Misses(sure=False)
            self.assertEqual(f.forecast(you, 1, 1, b)[2], 0, trouble)

    def test_a_paid_critical_hits_unless_switched_off(self):
        for sure, pct in ((True, 100), (False, 0)):
            f = fight("sword", 0, ((1, 1),), ((2, 1),))
            you, b = f.units
            f.roar, b.off, b.spd, f.misses = 5, True, 60, Misses(sure=sure)
            self.assertEqual(f.forecast(you, 1, 1, b)[2], pct)


class Miss(unittest.TestCase):
    def make(self, kind="sword", step=0, **more):
        f = fight(kind, step, ((1, 1),), ((2, 1),))
        f.misses, f.rnd = Misses(), Still(.999)
        for u in f.units:
            u.spd = 20
        for k, v in more.items():
            setattr(f, k, v)
        return f

    def test_a_miss_does_no_damage_and_a_hit_does_it_all(self):
        for die, hurt in ((.999, 0), (0, 15)):
            f = self.make(rnd=Still(die))
            f.blow(*f.units, False)
            self.assertEqual(90 - f.units[1].hp, hurt)

    def test_a_miss_leaves_brace_and_off_balance_as_they_were(self):
        f = self.make(misses=Misses(sure=False), crits=None)
        b = f.units[1]
        b.br = b.off = True
        f.blow(*f.units, False)
        self.assertEqual((b.br, b.off), (True, True))

    def test_a_miss_sets_off_no_powers(self):
        f = self.make("magic")
        you, b = f.units
        you.can, you.ench, you.left = frozenset({"Mage", "Mage Knight", "Rogue", "Druid", "Sage"}), "fire", 2
        you.hp = 40
        f.blow(you, b, False)
        self.assertEqual((b.tr, b.ember, b.bare, b.hit, you.left, you.hp), ({}, 0, False, frozenset(), 2, 40))

    def test_an_axe_that_misses_shoves_nobody(self):
        f = self.make("axe", 2)
        you, b = f.units
        f.act(you, (0, 1, 1, b))
        self.assertEqual((b.x, b.y, b.off), (2, 1, False))

    def test_a_miss_can_still_be_hit_back(self):
        f = self.make()
        rolls = iter((.999, 0, 0))
        f.rnd = mock.Mock(random=lambda: next(rolls))
        f.act(f.units[0], (0, 1, 1, f.units[1]))
        self.assertEqual((f.units[1].hp, f.units[0].hp), (90, 75))

    def test_a_paid_critical_that_misses_is_still_paid(self):
        f = self.make(roar=5, misses=Misses(sure=False))
        f.units[1].off = True
        f.blow(*f.units, False)
        self.assertEqual((f.roar, f.units[1].hp), (2, 90))

    def test_misses_are_counted_for_each_side(self):
        f = self.make()
        f.blow(*f.units, False)
        f.rnd = Still(0)
        f.blow(*f.units[::-1], True)
        self.assertEqual({k: v for k, v in f.notes.items() if "hit" in k or "miss" in k}, {"your misses": 1, "their hits": 1})


class Axes(unittest.TestCase):
    def test_an_axe_perk_can_add_hit_instead_of_shoving(self):
        for perk, step, chance, place in (("shove", 2, 65, 3), ("+10 hit", 2, 75, 2), ("+15 hit", 2, 80, 2), ("+20 hit", 2, 85, 2), ("+15 hit", 1, 65, 2)):
            f = fight("axe", step, ((1, 2),), ((2, 2),))
            f.misses, f.axe = Misses(), perk
            you, b = f.units
            b.k = "fists"
            self.assertEqual((f.chance(you, b), f.chance(b, you)), (chance, 75), perk)
            f.act(you, (0, 1, 2, b))
            self.assertEqual(b.x, place, perk)

    def test_only_axes_get_it(self):
        f = fight("sword", 2, ((1, 2),), ((2, 2),))
        f.misses, f.axe = Misses(), "+20 hit"
        f.units[1].k = "fists"
        self.assertEqual(f.chance(*f.units), 75)


class Planning(unittest.TestCase):
    def test_a_hit_that_cannot_land_promises_nothing_behind_either(self):
        """Two rivals in a line, the one in front too fast to hit. Running through is worth no more than any other lance."""
        value = {}
        for perk in ("back", "through"):
            f = fight("lance", 2, ((2, 3),), ((3, 3), (4, 3)))
            f.misses, f.lance = Misses(), perk
            you, front, _ = f.units
            front.spd = 60
            value[perk] = f.options(you)[front][0]
        self.assertEqual(value["back"], value["through"])


class Tools(unittest.TestCase):
    def test_grazes_stay_the_default(self):
        self.assertIsNone(Fight.misses)

    def test_a_tool_can_play_by_either_rule_and_goes_back(self):
        team = [Fighter(i) for i in range(3)]
        play = lambda: (mastery.battle(team, 5, runs.CASES["typical"], 1, 4).play(), bosses.battle(team, 6, "Twins", 1, 4).play())
        before, tough = play(), (mastery.TOUGH, bosses.TOUGH)
        try:
            bosses.use("misses")
            now = play()
            self.assertTrue(all(any("hits" in k for k in q) for q in now))
            self.assertNotEqual((mastery.TOUGH, bosses.TOUGH), tough, "rivals tuned for it")
            bosses.use("misses, always possible")
            self.assertFalse(Fight.misses.sure)
        finally:
            bosses.use("grazes")
        self.assertEqual((play(), (mastery.TOUGH, bosses.TOUGH)), (before, tough))


if __name__ == "__main__":
    unittest.main()
