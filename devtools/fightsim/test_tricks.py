"""Rules of the Dirty Tricks set: docs/arena/DIRTY_TRICKS.md and its playable copy."""

import random
import unittest

from tricks import ROLES, Rules, State, Unit, at, matchup, play, rivals, trouble


def state(*units, **rules):
    """Units are (role, x, y) for yours and (role, x, y, health, power, move) for rivals."""
    made = []
    for role, x, y, *stats in units:
        made.append(Unit(role, *(stats or ROLES[role]), at(x, y), bool(stats)))
    return State(made, Rules(**rules))


class Tricks(unittest.TestCase):
    def test_three_different_troubles_undo_a_rival(self):
        s = state(("hexer", 1, 1), ("lance", 3, 2, 30, 10, 4))
        foe = s.units[1]
        for k in ("cracked", "blinded", "cracked"):
            trouble(s, 0, foe, k)
        self.assertEqual((foe.hp, len(foe.tr)), (30, 2))
        trouble(s, 0, foe, "lured")
        self.assertEqual((foe.hp, foe.tr, s.roar), (16, {}, 5))

    def test_crack_adds_five_and_the_hexer_gets_that_glory(self):
        s = state(("bruiser", 2, 2), ("hexer", 1, 1), ("lance", 3, 2, 30, 10, 4))
        s.act(1, "crack", s.units[2])
        s.act(0, "hit", s.units[2])
        self.assertEqual((s.units[2].hp, s.units[0].glory, s.units[1].glory), (15, 10, 5))

    def test_blind_and_brace_each_halve_a_hit(self):
        s = state(("bruiser", 2, 2), ("lance", 3, 2, 30, 10, 4))
        trouble(s, 0, s.units[1], "blinded")
        s.act(0, "brace")
        rivals(s)
        self.assertEqual(s.units[0].hp, 28 - 3)

    def test_enchanted_weapon_lasts_two_hits(self):
        s = state(("bruiser", 2, 2), ("enchanter", 1, 2), ("lance", 3, 2, 90, 10, 4))
        s.act(1, "fire", s.units[0])
        s.act(0, "hit", s.units[2])
        self.assertIn("burning", s.units[2].tr)
        self.assertEqual(s.units[0].left, 1)
        rivals(s)
        self.assertEqual(s.units[2].hp, 90 - 10 - 5)
        s.act(0, "hit", s.units[2])
        self.assertEqual((s.units[0].left, s.units[0].ench), (0, None))

    def test_spark_jumps_to_a_rival_nearby(self):
        s = state(("bruiser", 2, 2), ("lance", 3, 2, 30, 10, 4), ("axe", 4, 3, 30, 10, 4))
        s.enchant(s.units[0], "spark", 0)
        s.act(0, "hit", s.units[1])
        self.assertEqual((s.units[1].hp, s.units[2].hp), (20, 25))
        self.assertIn("shocked", s.units[2].tr)

    def test_snare_stops_a_rival_and_spikes_do_not(self):
        for trap, pos, hp, hurt in (("snare", at(4, 2), 27, 0), ("spikes", at(3, 2), 21, 10)):
            s = state(("bruiser", 2, 2), ("trapper", 1, 3), ("lance", 6, 2, 30, 10, 4))
            s.act(1, trap, at(4, 2))
            rivals(s)
            self.assertEqual((s.units[2].pos, s.units[2].hp, 28 - s.units[0].hp), (pos, hp, hurt))
            self.assertEqual((s.traps, s.roar), ([], 3))

    def test_frozen_rival_stays_but_still_hits_neighbors(self):
        s = state(("bruiser", 2, 2), ("lance", 3, 2, 30, 10, 4), ("axe", 6, 2, 30, 10, 4))
        for foe in s.units[1:]:
            trouble(s, 0, foe, "frozen")
        rivals(s)
        self.assertEqual((s.units[0].hp, s.units[2].pos), (18, at(6, 2)))
        self.assertNotIn("frozen", s.units[2].tr)

    def test_lured_rival_chases_the_hexer(self):
        s = state(("bruiser", 4, 2), ("hexer", 2, 4), ("lance", 5, 2, 30, 10, 6))
        trouble(s, 1, s.units[2], "lured")
        rivals(s)
        self.assertEqual((s.units[0].hp, s.units[1].hp), (28, 8))

    def test_fallen_die_for_good_only_below_five(self):
        for roar, lost in ((5, 0), (4, 1)):
            s = state(("bruiser", 2, 2), ("lance", 3, 2, 30, 99, 4))
            s.roar = roar
            rivals(s)
            self.assertEqual(s.lost, lost)


class Playing(unittest.TestCase):
    def test_same_seed_same_fight(self):
        runs = [play(matchup(3, ("bruiser", "trapper", "enchanter", "hexer")), Rules(), 3, looks=40) for _ in range(2)]
        self.assertEqual(*runs)

    def test_every_team_meets_the_same_rivals_from_the_same_tiles(self):
        a, b = (matchup(5, t) for t in (("bruiser", "trapper", "plain", "plain"), ("bruiser", "plain", "plain", "hexer")))
        look = lambda m, foe: [(u.role, u.hp, u.power, u.pos) for u in m if u.foe == foe]
        self.assertEqual(look(a, True), look(b, True))
        self.assertEqual([u.pos for u in a], [u.pos for u in b])

    def test_more_thinking_plays_better(self):
        team = ("bruiser", "plain", "plain", "hexer")
        value = {n: sum(play(matchup(i, team, tough=1.3), Rules(), i, looks=n)["left"] for i in range(10)) for n in (3, 80)}
        self.assertGreater(value[80], value[3])


if __name__ == "__main__":
    unittest.main()
