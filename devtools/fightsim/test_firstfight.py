import random
import unittest
from multiprocessing import Pool

import classes
import fight
import firstfight
import mastery
from firstfight import HIGH, STONE, WIDE, Watched, first, floor, sturdy, tables
from fight import Misses


class Shape(unittest.TestCase):
    def test_health_and_attack_change_by_the_shape(self):
        self.assertEqual(sturdy("sword", 20, 12, (1.5, .75)), (30, 9))

    def test_a_weapon_always_does_its_own_damage(self):
        self.assertEqual(sturdy("axe", 15, 9, (1.5, .5)), (22, 8))
        self.assertEqual(sturdy("axe", 15, 7, (1.5, .5))[1], 7, "and is never made stronger")

    def test_as_it_was_changes_nothing(self):
        for weapon, health, attack in (("sword", 16, 7), ("bow", 10, 5), ("magic", 9, 3)):
            self.assertEqual(sturdy(weapon, health, attack, (1, 1)), (health, attack))


class Floor(unittest.TestCase):
    def test_the_small_board_comes_back(self):
        before = fight.W, fight.H, set(fight.PILLARS), classes.W, classes.H
        with self.assertRaises(ValueError), floor(WIDE, HIGH, STONE):
            self.assertEqual((fight.W, classes.H), (WIDE, HIGH))
            raise ValueError
        self.assertEqual((fight.W, fight.H, set(fight.PILLARS), classes.W, classes.H), before)

    def test_everyone_starts_on_open_sand(self):
        spots = [unit[7:9] for side in tables() for unit in side]
        self.assertEqual(len(spots), 9)
        self.assertEqual(len(set(spots) - STONE), 9)

    def test_the_game_follows_the_rule(self):
        """The rivals in the game's tables are those of v0.2, made sturdy."""
        for old, now in zip(firstfight.WAS, tables()[1]):
            health, attack = sturdy(*old[:3], firstfight.RULE)
            self.assertLessEqual(abs(now[1] - health), 1, now)
            self.assertEqual(now[2], attack, now)


class Counting(unittest.TestCase):
    def fight(self, rival_health, trips):
        """Your lance, or your sword, hits a lone rival with a sword."""
        units = [("lance" if trips else "sword", 20, 10, 0, 30, 4, False, 1, 1, 5, 0, ()), ("sword", rival_health, 1, 0, 0, 4, True, 2, 1, 5, 0)]
        f = Watched(units, fight.Mechanic(), 1)
        f.misses, f.rnd = Misses(), random.Random(1)
        f.blow(f.units[0], f.units[1], False)
        return f.notes

    def test_rivals_of_the_first_fight_hit_as_often_as_iron_does(self):
        with floor(WIDE, HIGH, STONE):
            f = first(1, before=True)
        axe, noble = f.units[6], f.units[0]
        plain = mastery.MasterFight.chance(f, axe, noble)
        self.assertEqual((axe.k, f.chance(axe, noble)), ("axe", plain + 10))

    def test_a_set_up_that_leaves_them_standing(self):
        notes = self.fight(30, True)
        self.assertEqual((notes["your hits set up"], notes["your set ups stand"]), (1, 1))

    def test_a_set_up_that_fells_them(self):
        notes = self.fight(10, True)
        self.assertEqual((notes["your hits set up"], notes["your set ups stand"]), (1, 0))

    def test_a_plain_hit_is_no_set_up(self):
        self.assertEqual(self.fight(30, False)["your hits set up"], 0)


class Whole(unittest.TestCase):
    def test_the_same_fight_twice_and_whoever_must_go_first_does(self):
        seen = []
        for _ in range(2):
            with floor(WIDE, HIGH, STONE):
                f = first(3, lead=firstfight.KESH)
                seen.append(f.play())
                self.assertIn("forward", seen[-1])
        self.assertEqual(*seen)

    def test_nine_fights_have_a_team_each(self):
        with Pool(1, initializer=mastery.use, initargs=("misses",)) as pool:
            teams = firstfight.arrivals(pool, 1)
            self.assertTrue(teams[0])
            rows = firstfight.play_nine(pool, teams[0], 1, firstfight.RULE)
        self.assertIn("win", rows[0])


if __name__ == "__main__":
    unittest.main()
