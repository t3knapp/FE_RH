"""Speed, armor, magic and the Warlord house. Rules: docs/arena/COMBAT.md, GROWTH.md and HOUSES.md."""

import unittest

import warlord
from fight import Fight, Mechanic

SOLID = type("Dice", (), {"random": lambda _: 0.0})()


def fight(*units):
    f = Fight(units, Mechanic(), 1)
    f.rnd = SOLID
    return f


class Speed(unittest.TestCase):
    def strike(self, faster_by):
        f = fight(
            ("sword", 50, 15, 5, 5, 4, False, 1, 1, 4 + faster_by),
            ("sword", 90, 15, 5, 5, 4, True, 2, 1, 4),
        )
        you, foe = f.units
        f.act(you, (0, 1, 1, foe))
        return you.hp, foe.hp

    def test_four_faster_strikes_twice_around_one_hit_back(self):
        self.assertEqual(self.strike(4), (40, 70))

    def test_three_faster_strikes_once(self):
        self.assertEqual(self.strike(3), (40, 80))

    def test_no_second_strike_if_the_hit_back_downs_you(self):
        f = fight(("sword", 5, 15, 5, 5, 4, False, 1, 1, 9), ("sword", 90, 15, 5, 5, 4, True, 2, 1, 0))
        f.act(f.units[0], (0, 1, 1, f.units[1]))
        self.assertEqual(f.units[1].hp, 80)


class ArmorAndMagic(unittest.TestCase):
    def test_armor_can_stop_a_blow_completely(self):
        f = fight(("sword", 20, 5, 0, 5, 4, False, 1, 1), ("sword", 20, 5, 9, 5, 4, True, 2, 1))
        f.min_damage = 0
        f.blow(*f.units, False)
        self.assertEqual(f.units[1].hp, 20)

    def test_magic_is_stopped_by_resistance_not_defense(self):
        f = fight(("magic", 20, 10, 0, 5, 4, False, 1, 1), ("sword", 30, 5, 9, 5, 4, True, 2, 1, 0, 2))
        f.blow(*f.units, False)
        self.assertEqual(f.units[1].hp, 22)

    def test_magic_reaches_one_or_two_tiles_and_bows_only_two(self):
        self.assertEqual([[f.in_range(k, d) for d in (1, 2, 3)] for f in [fight()] for k in ("sword", "bow", "magic")],
                         [[True, False, False], [False, True, False], [True, True, False]])


class House(unittest.TestCase):
    def test_bonus_counts_empty_places(self):
        for size in (1, 2, 3, 4):
            plain = warlord.matchup(5, 1, size, warlord.NO_BONUS)[0]
            lord = warlord.matchup(5, 1, size, warlord.WRITTEN)[0]
            empty = 4 - size
            gained = [lord[i] - plain[i] for i in (1, 2, 9, 3)]
            self.assertEqual(gained, [3 * empty, 2 * empty, empty, empty])

    def test_proposed_bonus_doubles_at_champion_and_halves_the_last_place(self):
        self.assertEqual(warlord.PROPOSED[3], ((3, 2, 1, 1), (6, 4, 2, 2), (7, 5, 2, 2)))
        self.assertEqual(warlord.PROPOSED[6], ((6, 4, 2, 2), (12, 8, 4, 4), (15, 10, 5, 5)))

    def test_every_size_meets_the_same_rivals_with_the_same_lord(self):
        teams = [warlord.matchup(5, 3, size, warlord.NO_BONUS) for size in (1, 2, 3, 4)]
        for size, units in zip((1, 2, 3, 4), teams):
            self.assertEqual(sum(not u[6] for u in units), size)
            self.assertEqual(units[0][:6], teams[0][0][:6])
            self.assertEqual([u for u in units if u[6]], [u for u in teams[0] if u[6]])

    def test_four_or_five_rivals_and_never_three_who_shoot(self):
        for seed in range(50):
            foes = [u for u in warlord.matchup(seed, 1, 1, warlord.WRITTEN) if u[6]]
            self.assertIn(len(foes), (4, 5))
            self.assertLess(sum(u[0] in ("bow", "magic") for u in foes), 3)

    def test_toughness_scales_rivals_only(self):
        plain, hard = (warlord.matchup(5, 3, 4, warlord.NO_BONUS, tough=t) for t in (1, 1.5))
        self.assertEqual([u for u in plain if not u[6]], [u for u in hard if not u[6]])
        self.assertTrue(all(b[1] > a[1] and b[2] > a[2] for a, b in zip(plain, hard) if a[6]))

    def test_rival_team_types_only_field_their_own(self):
        for name, kinds in warlord.TYPES.items():
            weapons = {warlord.KINDS[k][0] for k in kinds}
            foes = [u for u in warlord.matchup(7, 6, 1, warlord.WRITTEN, foes=name) if u[6]]
            self.assertLessEqual({u[0] for u in foes}, weapons)

    def test_run_is_over_only_if_the_lord_dies_for_good(self):
        for roar, over in ((4, 1), (5, 0)):
            f = fight(("sword", 1, 5, 0, 5, 4, False, 1, 1), ("sword", 20, 15, 0, 5, 4, True, 2, 1))
            f.roar = roar
            f.blow(f.units[1], f.units[0], False)
            self.assertEqual(f.result()["first lost"], over)

    def test_a_precious_lord_counts_when_judging_a_position(self):
        f = fight(("sword", 1, 5, 0, 5, 4, False, 1, 1), ("sword", 20, 15, 0, 5, 4, True, 2, 1))
        f.first_lost = True
        before = f.worth()
        f.precious = 40
        self.assertEqual(f.worth(), before - 40)


if __name__ == "__main__":
    unittest.main()
