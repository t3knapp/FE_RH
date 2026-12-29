"""The pasts in the Past Lives design, one check per bonus that the simulator has."""

import unittest

from fight import Crits, Fight, Mechanic
from pasts import PastFight
from warlord import PROPOSED, Rules, matchup


class Dice:
    """Always the same roll, from 0 to 1. 0 always hits and always crits when there is any chance."""

    def __init__(self, roll):
        self.random = lambda: roll


def fight(shared, *units, roll=0.0, crits=None, new=False):
    f = PastFight(units, Mechanic(), 1, False, shared)
    f.rnd, f.crits, f.new = Dice(roll), crits, new
    return f


def you(k, x, y, hp=50, pw=15, skl=0):
    return (k, hp, pw, 5, skl, 4, False, x, y)


def foe(k, x, y, hp=90, pw=15):
    return (k, hp, pw, 5, 0, 4, True, x, y)


def hit(f, who, target):
    u, b = f.units[who], f.units[target]
    f.act(u, (0, u.x, u.y, b))


class Pasts(unittest.TestCase):
    def test_nothing_shared_plays_like_the_plain_fight(self):
        for seed in range(6):
            units = matchup(seed, 6, 3, PROPOSED)
            self.assertEqual(Fight(units, Rules(), seed).play(), PastFight(units, Rules(), seed).play())

    def test_two_soldiers_hit_harder_after_a_teammate(self):
        f = fight({"Soldier": 2}, you("lance", 1, 2), you("bow", 3, 2), foe("lance", 2, 2))
        a, b, r = f.units
        self.assertEqual(f.full(a, r), 10)
        f.blow(b, r, False)
        self.assertEqual(f.full(a, r), 12)

    def test_three_soldiers_lend_one_strike_each_a_turn(self):
        f = fight({"Soldier": 3}, you("lance", 2, 3), you("axe", 1, 2), you("axe", 3, 2), foe("axe", 2, 2), crits=Crits(False, 0, None))
        hit(f, 1, 3)
        self.assertEqual(f.units[3].hp, 90 - 10 - 12)
        hit(f, 2, 3)
        self.assertTrue(f.units[0].lent)
        self.assertEqual(f.units[3].hp, 90 - 10 - 12 - 10)

    def test_a_soldier_out_of_reach_lends_nothing(self):
        f = fight({"Soldier": 3}, you("lance", 5, 4), you("axe", 1, 2), you("axe", 3, 2), foe("axe", 2, 2))
        hit(f, 1, 3)
        self.assertEqual(f.units[3].hp, 80)

    def test_two_sailors_carry_leftover_damage(self):
        f = fight({"Sailor": 2}, you("axe", 1, 2), you("bow", 1, 5), foe("axe", 2, 2, hp=4), foe("axe", 3, 2))
        hit(f, 0, 2)
        self.assertEqual(f.units[3].hp, 90 - 6)

    def test_three_sailors_hit_a_second_rival_for_half(self):
        f = fight({"Sailor": 3}, you("axe", 1, 2), you("bow", 1, 5), you("bow", 1, 6), foe("axe", 2, 2), foe("axe", 3, 2))
        hit(f, 0, 3)
        self.assertEqual((f.units[3].hp, f.units[4].hp), (80, 85))

    def test_two_duelists_crit_more_with_swords_only(self):
        f = fight({"Duelist": 2}, you("sword", 1, 2), you("bow", 1, 5), foe("axe", 2, 2), crits=Crits())
        self.assertEqual([f.luck(u, f.units[2]) for u in f.units[:2]], [10, 0])

    def test_three_duelists_disarm_with_a_crit(self):
        f = fight({"Duelist": 3}, you("sword", 1, 2), you("bow", 1, 5), you("bow", 1, 6), foe("sword", 2, 2), crits=Crits())
        hit(f, 0, 3)
        self.assertEqual((f.units[3].pow, f.sand), (11, ((2, 2, "sword"),)))

    def test_a_disarmed_rival_only_has_their_fists(self):
        """One tile of reach, stopped by defense even if they cast, and no part in the weapon triangle."""
        for weapon in ("bow", "magic", "axe"):
            f = fight({"Duelist": 3}, you("sword", 1, 2), you("lance", 3, 2), you("bow", 1, 6), foe(weapon, 2, 2), crits=Crits())
            hit(f, 0, 3)
            rival = f.units[3]
            self.assertEqual([f.in_range(rival.k, d) for d in (1, 2)], [True, False], weapon)
            self.assertEqual(f.full(rival, f.units[0]), 11 - 5, weapon)
            rival.off = False
            self.assertFalse(f.forecast(f.units[0], 2, 1, rival)[3], "a sword no longer beats their axe")
            self.assertFalse(f.forecast(rival, 3, 3, f.units[1])[3], "nor does their axe beat a lance")

    def test_thieves_crit_more_on_the_first_hit_with_a_loose_weapon(self):
        f = fight({"Thief": 2}, you("sword", 1, 2), you("bow", 1, 5), foe("sword", 2, 2), crits=Crits())
        f.sand = ((1, 2, "sword"),)
        hit(f, 0, 2)
        self.assertEqual((f.units[2].hp, f.sand, f.units[0].grabbed), (70, (), False))

    def test_only_three_thieves_reach_two_tiles(self):
        for count, left in ((2, 1), (3, 0)):
            f = fight({"Thief": count}, you("sword", 1, 2), you("bow", 1, 5), you("bow", 1, 6), foe("sword", 2, 2))
            f.sand = ((1, 4, "sword"),)
            hit(f, 0, 3)
            self.assertEqual(len(f.sand), left)

    def test_the_stronger_duelist_and_thief(self):
        team = you("sword", 1, 2), you("bow", 1, 5), you("bow", 1, 6), foe("axe", 2, 2)
        f = fight({"Duelist": 3}, *team, crits=Crits(), new=True)
        self.assertEqual([f.luck(u, f.units[3]) for u in f.units[:2]], [30, 0])
        f = fight({"Thief": 3}, *team, crits=Crits(), new=True)
        f.sand = ((1, 4, "lance"),)
        hit(f, 0, 3)
        self.assertEqual((f.units[3].hp, f.sand), (90 - 2 * 15, ()))

    def test_a_priest_the_crowd_spares_gets_up_once(self):
        f = fight({"Priest": 2}, you("sword", 1, 2, hp=8), you("bow", 1, 5), foe("axe", 2, 2), new=True)
        u, b = f.units[0], f.units[2]
        f.roar = 5
        f.blow(b, u, False)
        self.assertEqual((u.hp, f.saved, f.dead), (2, 1, 0))
        f.blow(b, u, False)
        self.assertLessEqual(u.hp, 0)

    def test_a_priest_below_the_line_stays_down(self):
        f = fight({"Priest": 2}, you("sword", 1, 2, hp=8), you("bow", 1, 5), foe("axe", 2, 2), new=True)
        f.roar = 4
        f.blow(f.units[2], f.units[0], False)
        self.assertEqual(f.dead, 1)

    def test_brawlers_are_stronger_under_half_health(self):
        f = fight({"Brawler": 3}, you("sword", 1, 2), you("bow", 1, 5), you("bow", 1, 6), foe("axe", 2, 2), crits=Crits())
        u, b = f.units[0], f.units[3]
        self.assertEqual((f.full(u, b), f.luck(u, b)), (10, 0))
        u.hp = 24
        self.assertEqual((f.full(u, b), f.luck(u, b)), (13, 20))

    def test_the_crowd_spares_priests_at_four(self):
        f = fight({"Priest": 2}, you("sword", 1, 2), you("bow", 1, 5), you("bow", 1, 6), foe("axe", 2, 2))
        f.roar = 4
        self.assertEqual([f.spared(u) for u in f.units[:3]], [True, True, False])

    def test_a_cutpurse_takes_the_weapon_and_strikes_again_once(self):
        team = you("sword", 1, 2), you("bow", 1, 5), foe("sword", 2, 2)
        f = fight({"Duelist": 2, "Thief": 2, "Cutpurse": 2}, *team, crits=Crits(), new=True)
        hit(f, 0, 2)
        self.assertEqual((f.units[2].hp, f.units[2].pow, f.sand), (90 - 20 - 30, 11, ()))

    def test_a_martyr_strikes_back_on_getting_up(self):
        f = fight({"Priest": 2, "Martyr": 2}, you("sword", 1, 2, hp=8), you("bow", 1, 5), foe("axe", 2, 2), new=True)
        f.roar = 5
        f.blow(f.units[2], f.units[0], False)
        self.assertEqual((f.units[0].hp, f.units[2].hp), (2, 80))

    def test_a_marine_lance_carries_leftover_damage(self):
        for name, left in (("Marine", 84), (None, 90)):
            shared = {"Sailor": 2, **({name: 2} if name else {})}
            f = fight(shared, you("lance", 1, 2), you("bow", 1, 5), foe("axe", 2, 2, hp=4), foe("axe", 3, 2))
            hit(f, 0, 2)
            self.assertEqual(f.units[3].hp, left)


if __name__ == "__main__":
    unittest.main()
