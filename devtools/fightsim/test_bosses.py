"""The five bosses, from docs/arena/BOSSES.md. Each bends one rule."""

import random
import unittest

import bosses
import mastery
import runs
import stages
from fight import Crits
from runs import Fighter


class Still:
    def __init__(self, die):
        self.die = die

    def random(self):
        return self.die

    choice = staticmethod(lambda options: options[0])


def fight(name, yours, rivals, roar=3, at=6, hp=60):
    """Plain fighters with 20 attack where you put them. The boss is the first rival, and the second one too for the Twins."""
    f = bosses.battle([Fighter(i) for i in range(len(yours))], at, name, 1, 3)
    f.units = f.units[: len(yours)] + [u for u in f.units if u.foe][: len(rivals)]
    for u, (x, y) in zip(f.units, (*yours, *rivals)):
        u.x, u.y, u.k, u.pow, u.df, u.res, u.hp, u.max, u.spd, u.mv, u.skl = x, y, "sword", 20, 0, 0, hp, hp, 0, 4, 0
        u.can = u.free = frozenset()
    f.mine, f.roar, f.crits, f.rnd, f.planner = len(yours), roar, Crits(luck=False), Still(0), False
    return f


class Everyone(unittest.TestCase):
    def test_who_can_turn_up_where(self):
        self.assertEqual(bosses.WHERE, {3: ("Beast Pit", "Collector"), 6: ("Collector", "Twins", "Favorite"), 9: ("Twins", "Favorite", "Old Champion")})

    def test_each_plays_to_the_end_and_brings_who_it_should(self):
        team = [Fighter(i) for i in range(4)]
        for at, names in bosses.WHERE.items():
            for name in names:
                f = bosses.battle(team, at, name, 1, 5)
                count = len(f.live(True))
                self.assertIn(count, {"Collector": (3, 4), "Beast Pit": (2,), "Twins": (2,), "Favorite": (4,), "Old Champion": (4, 5)}[name], name)
                q = f.play()
                self.assertFalse(q["unfinished"] and q["win"])

    def test_who_stands_beside_the_boss(self):
        for seed in range(20):
            twins = bosses.battle([Fighter(1)], 6, "Twins", 1, seed).live(True)
            self.assertEqual(len({u.k for u in twins}), 2, "weapons that cover each other")
            self.assertLess(abs(twins[0].max - twins[1].max), 6, "both captains")
            self.assertGreater(min(u.max for u in twins), 32)
            team = bosses.battle([Fighter(1)], 6, "Collector", 1, seed).live(True)
            self.assertEqual(len({u.k for u in team}), len(team))

    def test_a_tougher_boss_has_better_stats(self):
        for name in ("Collector", "Beast Pit", "Twins", "Favorite"):
            weak, strong = (bosses.battle([Fighter(1)], 6, name, tough, 5).live(True)[0] for tough in (.8, 1.4))
            self.assertLess((weak.max, weak.pow), (strong.max, strong.pow), name)

    def test_hiding_means_no_attack_for_that_many_turns(self):
        f = bosses.battle([Fighter(i) for i in range(3)], 6, "Favorite", 1, 5, hide=2)
        f.side(False)
        self.assertTrue(all(u.hp == u.max for u in f.live(True)))
        self.assertFalse(f.attacked)
        for bar in (None, 8):
            f = bosses.battle([Fighter(i) for i in range(3)], 6, "Favorite", 1, 5, hide=2, bar=bar)
            f.roar = 10
            f.side(False)
            f.mechanic.after_side(f, False)
            self.assertFalse(f.attacked, "nor an extra turn")


class Collector(unittest.TestCase):
    def test_a_weapon_lands_each_turn_from_2_to_6_marked_the_turn_before(self):
        f = fight("Collector", ((0, 3),), ((7, 3),))
        landed = []
        for f.turn in range(1, 9):
            f.dawn()
            landed.append(len(f.sand))
            self.assertEqual(f.mark is not None, f.turn < 6)
        self.assertEqual(landed, [0, 1, 2, 3, 4, 5, 5, 5])

    def test_weapons_can_land_sooner_or_two_at_a_time(self):
        for drops, expected in (("sooner", [1, 2, 3, 4, 5, 5, 5]), ("two a turn", [0, 2, 4, 6, 8, 10, 10]), ("sooner, two a turn", [2, 4, 6, 8, 10, 10, 10])):
            f = bosses.battle([Fighter(1)], 6, "Collector", 1, 3, drops=drops)
            landed = []
            for f.turn in range(1, 8):
                f.dawn()
                self.assertEqual(len({w[:2] for w in f.sand}), len(f.sand), "each on a tile of its own")
                landed.append(len(f.sand))
            self.assertEqual(landed, expected, drops)

    def test_roar_decides_whom_it_lands_near(self):
        for roar, mine in ((4, False), (5, True)):
            f = fight("Collector", ((0, 3),), ((7, 3),), roar=roar)
            x, y = f.place()
            self.assertEqual(x + abs(y - 3) < 7 - x + abs(y - 3), mine)

    def test_goes_for_the_nearest_weapon_first_and_hits_harder_with_it(self):
        for at, more in ((3, 1), (6, 2)):
            f = fight("Collector", ((1, 3),), ((5, 3),), at=at)
            f.sand = ((5, 2, "axe"), (3, 3, "axe"))
            f.side(True)
            boss = f.units[1]
            self.assertEqual(((boss.x, boss.y), boss.pow, len(f.held), len(f.sand)), ((5, 2), 20 + more, 1, 1))

    def test_each_weapon_can_count_for_more_and_your_side_knows(self):
        plain, more = (bosses.battle([Fighter(1)], 6, "Collector", 1, 3, grip=g) for g in (None, 6))
        self.assertEqual((plain.grip, more.grip), (2, 6))
        gaps = []
        for f in (plain, more):
            before = f.worth()
            f.held = ("axe",)
            gaps.append(before - f.worth())
        self.assertEqual(gaps, [bosses.DROP, bosses.DROP * 3])

    def test_the_crowd_can_pay_for_each_weapon_you_take(self):
        for prize, roar in ((0, 3), (1, 4)):
            f = bosses.battle([Fighter(1)], 6, "Collector", 1, 3, prize=prize)
            f.units, f.sand, f.roar = f.units[:2], ((2, 3, "axe"),), 3
            f.units[0].can = f.units[0].free = frozenset()
            f.act(f.units[0], (0, 2, 3, None))
            self.assertEqual((f.sand, f.roar), ((), roar))
            f.sand, boss = ((5, 3, "axe"),), f.boss
            boss.x, boss.y = 5, 3
            f.take(boss)
            self.assertEqual((f.sand, f.roar), ((), roar), "never for theirs")

    def test_a_weapon_picked_up_counts_for_the_blow_that_follows(self):
        f = fight("Collector", ((3, 2),), ((5, 2),))
        f.sand = ((4, 2, "axe"),)
        f.side(True)
        self.assertEqual(f.units[0].hp, 60 - 22)

    def test_five_at_most(self):
        f = fight("Collector", ((0, 3),), ((5, 3),))
        f.held = ("axe",) * 5
        f.sand = ((5, 2, "axe"),)
        f.side(True)
        self.assertEqual(len(f.held), 5)

    def test_you_take_it_by_ending_a_move_there(self):
        f = fight("Collector", ((1, 3),), ((7, 3),))
        f.sand = ((2, 3, "axe"),)
        f.act(f.units[0], (0, 2, 3, None))
        self.assertEqual(f.sand, ())

    def test_fights_with_whichever_beats_yours(self):
        f = fight("Collector", ((1, 3),), ((2, 3),))
        you, boss = f.units
        self.assertEqual((f.beats(boss, you), f.beats(you, boss)), (False, False))
        f.held = ("lance",)
        self.assertTrue(f.beats(boss, you))
        boss.k, f.held = "axe", ("lance",)
        self.assertFalse(f.beats(you, boss), "pulls out something a sword doesn't beat")

    def test_the_fallen_feed_them_and_a_critical_shakes_one_loose(self):
        f = fight("Collector", ((1, 3), (5, 3)), ((6, 3), (2, 3)), roar=3)
        f.units[3].hp = 1
        f.blow(f.units[0], f.units[3], False)
        self.assertEqual(f.sand, ((2, 3, "sword"),))
        boss = f.units[2]
        f.held, boss.pow, boss.off, f.roar = ("axe", "lance"), 24, True, 3
        f.blow(f.units[1], boss, False)
        self.assertEqual((f.held, boss.pow), (("axe",), 22))
        x, y, kind = f.sand[-1]
        self.assertEqual((abs(x - 6) + abs(y - 3), kind), (1, "lance"))


class BeastPit(unittest.TestCase):
    def test_two_more_on_turns_3_and_5_then_it_is_empty(self):
        f = bosses.battle([Fighter(1)], 3, "Beast Pit", 1, 5)
        seen = []
        for f.turn in range(1, 8):
            f.dawn()
            seen.append(len(f.live(True)))
        self.assertEqual(seen, [2, 2, 4, 4, 6, 6, 6])

    def test_the_last_pair_is_a_winged_and_a_horned_one(self):
        for seed in range(5):
            f = bosses.battle([Fighter(1)], 3, "Beast Pit", 1, seed)
            fliers = []
            for f.turn in (3, 5):
                f.dawn()
                fliers.append(["Wyvern Lord" in u.can for u in f.units[-2:]])
            last = f.units[-1]
            self.assertEqual((fliers, last.k, last.mv), ([[False, False], [True, False]], "axe", 5))

    def test_it_is_not_won_before_the_last_pair_is_down(self):
        f = bosses.battle([Fighter(1)], 3, "Beast Pit", 1, 5)
        for u in f.live(True):
            u.hp = 0
        self.assertFalse(f.over())
        for f.turn in (3, 5):
            f.dawn()
        self.assertFalse(f.over())
        for u in f.live(True):
            u.hp = 0
        self.assertTrue(f.over())

    def test_a_beast_comes_out_beside_a_blocked_gate(self):
        f = bosses.battle([Fighter(i) for i in range(2)], 3, "Beast Pit", 1, 5)
        for u, (x, y) in zip(f.units, bosses.GATES[1]):
            u.x, u.y = x, y
        f.turn = 3
        f.dawn()
        spots = [(u.x, u.y) for u in f.units if u.hp > 0]
        self.assertEqual(len(set(spots)), len(spots))


class Twins(unittest.TestCase):
    def test_one_gets_back_up_at_the_start_of_your_next_turn(self):
        f = fight("Twins", ((1, 3),), ((2, 3), (6, 3)))
        one = f.units[1]
        one.hp = 1
        f.blow(f.units[0], one, False)
        self.assertEqual((one.hp <= 0, f.roar, f.over()), (True, 4, False))
        f.turn = 2
        f.dawn()
        self.assertEqual(one.hp, 60)
        one.hp = 1
        f.blow(f.units[0], one, False)
        self.assertEqual(f.roar, 4, "only the first down pays")

    def test_a_first_down_by_hitting_back_was_the_first(self):
        f = fight("Twins", ((1, 3),), ((2, 3), (6, 3)))
        you, one = f.units[:2]
        for reply, f.turn in ((True, 1), (False, 2)):
            f.dawn()
            one.hp = 1
            f.blow(you, one, reply)
            self.assertEqual(f.roar, 3, "hitting back never pays, and the next down is not the first")

    def test_a_hero_earns_as_much_for_the_first_down_as_from_anyone(self):
        seen = []
        for name in ("Favorite", "Twins"):
            f = fight(name, ((1, 3),), ((2, 3), (6, 3)))
            f.units[0].can, f.units[1].hp = frozenset({"Hero"}), 1
            f.blow(f.units[0], f.units[1], False)
            seen.append(f.roar)
        self.assertEqual(seen, [5, 5])

    def test_both_down_before_that_wins(self):
        f = fight("Twins", ((2, 2),), ((2, 3), (3, 2)))
        for b in f.units[1:]:
            b.hp = 1
        f.blow(f.units[0], f.units[1], False)
        f.blow(f.units[0], f.units[2], True)
        self.assertTrue(f.over())

    def test_without_their_weapon_they_get_up_weaker(self):
        for take, weapon, power in ((False, "sword", 20), (True, "fists", 16)):
            f = fight("Twins", ((1, 3),), ((2, 3), (6, 3)))
            you, one = f.units[:2]
            one.hp = 1
            f.blow(you, one, False)
            (x, y, _), = f.sand
            self.assertEqual(abs(x - 2) + abs(y - 3), 1)
            if take:
                f.act(you, (0, x, y, None))
            f.turn = 2
            f.dawn()
            self.assertEqual((one.k, one.pow, f.sand), (weapon, power, ()))

    def test_whoever_stands_where_one_fell_does_not_stop_it(self):
        f = fight("Twins", ((1, 3),), ((2, 3), (6, 3)))
        you, one = f.units[:2]
        one.hp = 1
        f.blow(you, one, False)
        you.x = 2
        f.turn = 2
        f.dawn()
        self.assertEqual((one.hp, abs(one.x - 2) + abs(one.y - 3)), (60, 1))

    def test_thinking_ahead_knows_that_one_down_is_not_down(self):
        f = fight("Twins", ((1, 3),), ((2, 3), (6, 3)))
        before = f.worth()
        f.units[1].hp = 0
        self.assertLessEqual(f.worth(), before)


class Favorite(unittest.TestCase):
    def test_left_alone_they_go_twice_on_turns_2_and_5(self):
        f = fight("Favorite", ((0, 0),), ((7, 6),), hp=10**6)
        twice = []
        for f.turn in range(1, 6):
            f.dawn()
            before = f.notes.get("double turns", 0)
            for u in f.units:
                u.gone, u.ans = False, True
            f.side(True)
            twice.append(f.notes.get("double turns", 0) - before)
        self.assertEqual(twice, [0, 1, 0, 0, 1])

    def test_the_second_go_is_part_of_the_same_turn(self):
        f = fight("Favorite", ((0, 3),), ((7, 3), (7, 5)), hp=200)
        boss, mate = f.units[1:]
        f.meter, boss.tr, mate.tr = 4, {"held": 1}, {"burning": 2}
        f.side(True)
        self.assertEqual(((boss.x, boss.y), boss.tr, mate.hp, mate.tr), ((7, 3), {}, 195, {"burning": 1}))
        self.assertEqual(f.notes["double turns"], 1)

    def test_what_moves_their_meter(self):
        f = fight("Favorite", ((1, 3), (1, 4)), ((2, 3), (2, 4)))
        you, other, boss, mate = f.units
        self.assertEqual(f.meter, 3)
        mate.hp = 1
        f.blow(you, mate, False)
        self.assertEqual(f.meter, 2)
        other.hp = 1
        f.blow(boss, other, False)
        self.assertEqual(f.meter, 3)
        you.off, f.crits, boss.skl = True, Crits(), 100
        f.blow(boss, you, False)
        self.assertEqual(f.meter, 4, "a critical")
        mate.hp = mate.skl = 100
        f.units[0].hp = 60
        f.blow(mate, f.units[0], False)
        self.assertEqual(f.meter, 5, "a teammate's critical counts too")

    def test_going_twice_costs_three_and_only_the_favorite_does(self):
        f = fight("Favorite", ((3, 3),), ((4, 3), (3, 4)), hp=200)
        f.meter, f.crits = 4, Crits(luck=False, off=0)  # a lucky crit would pay them
        f.units[0].ans = False
        f.side(True)
        self.assertEqual((f.units[0].hp, f.meter), (200 - 60, 1))


class OldChampion(unittest.TestCase):
    def test_it_is_the_best_fighter_who_is_not_the_noble(self):
        team = [Fighter(1, lessons=3), Fighter(2, lessons=1), Fighter(3, lessons=2)]
        self.assertEqual(bosses.best(team).seed, 3)
        self.assertIsNone(bosses.best(team[:1]))

    def test_they_come_exactly_as_they_were(self):
        who = Fighter(3, lessons=2, arms=(("sword", 2, 3), ("bow", 2, 3), ("axe", 2, 3), ("lance", 2, 3)))
        for tough in (.8, 1.3):
            boss = bosses.battle([Fighter(1)], 9, "Old Champion", tough, 5, champion=who).live(True)[0]
            made = mastery.unit(who, 9, runs.CASES["typical"], False)
            self.assertEqual((boss.k, boss.max, boss.pow, boss.df, boss.spd), (made[0], made[1], made[2], made[3], made[6]))

    def test_more_health_changes_only_the_champion_and_only_their_health(self):
        who = Fighter(3, lessons=2)
        plain, tough = (bosses.battle([Fighter(1)], 9, "Old Champion", 1, 5, champion=who, health=h).live(True) for h in (1, 2))
        self.assertEqual((tough[0].max, tough[0].hp), (plain[0].max * 2, plain[0].max * 2))
        self.assertEqual((tough[0].pow, tough[0].df), (plain[0].pow, plain[0].df))
        self.assertEqual([u.max for u in tough[1:]], [u.max for u in plain[1:]])

    def test_more_attack_changes_only_the_champion_too(self):
        plain, strong = (bosses.battle([Fighter(1)], 9, "Old Champion", 1, 5, champion=Fighter(3), attack=n).live(True) for n in (0, 6))
        self.assertEqual([b.pow - a.pow for a, b in zip(plain, strong)], [6] + [0] * (len(plain) - 1))
        self.assertEqual([u.max for u in plain], [u.max for u in strong])

    def test_no_other_boss_changes_with_the_champion(self):
        for name in ("Collector", "Beast Pit", "Twins", "Favorite"):
            plain, same = (bosses.battle([Fighter(1)], 6, name, 1, 5, **more).live(True)[0] for more in ({}, dict(health=2, attack=6)))
            self.assertEqual((same.max, same.pow), (plain.max, plain.pow), name)


class Crowdpleaser(unittest.TestCase):
    """Roar as the team's life, with the working numbers: a solid hit costs 2, a critical 3, a graze or a scratch nothing."""

    def make(self, name="Favorite", bar=8, at=6, **more):
        f = bosses.battle([Fighter(1), Fighter(2)], at, name, 1, 3, bar=bar)
        for u in f.units:
            u.k, u.pow, u.df, u.res, u.hp, u.max, u.spd, u.skl, u.can, u.free = "sword", 20, 0, 0, 60, 60, 0, 0, frozenset(), frozenset()
        f.rnd, f.crits = Still(0), Crits(luck=False, off=0, sure_cost=2)
        for k, v in more.items():
            setattr(f, k, v)
        return f

    def hit(self, f, **foe):
        you, a = f.units[0], f.units[2]
        for k, v in foe.items():
            setattr(a, k, v)
        f.blow(a, you, False)
        return f.roar

    def test_what_a_hit_costs(self):
        self.assertEqual(self.hit(self.make()), 6)
        self.assertEqual(self.hit(self.make(rnd=Still(.99))), 8, "a graze")
        self.assertEqual(self.hit(self.make(), pow=11), 8, "under a fifth of their health")
        self.assertEqual(self.hit(self.make(crits=Crits()), skl=100), 5, "a critical")
        f = self.make()
        self.hit(f)
        self.assertEqual(f.units[0].hp, 60, "nobody has health of their own")

    def test_an_empty_bar_ends_it(self):
        f = self.make(bar=2)
        self.hit(f)
        self.assertEqual((f.roar, f.over(), f.result()["win"], f.result()["first lost"]), (0, True, False, 1))

    def test_running_dry_between_turns_ends_it_too(self):
        f = self.make()
        f.roar = 0
        self.assertFalse(f.over())
        f.dawn()
        self.assertTrue(f.over(), "before anyone moves")

    def test_a_shield_beside_them_takes_one_off(self):
        f = self.make()
        f.units[1].can = frozenset({"Shield"})
        (f.units[0].x, f.units[0].y), (f.units[1].x, f.units[1].y) = (1, 2), (1, 3)
        self.assertEqual(self.hit(f), 7)

    def test_from_three_weapons_on_the_collector_costs_one_more(self):
        self.assertEqual([self.hit(self.make("Collector", held=("axe",) * n)) for n in (2, 3)], [6, 5])

    def test_an_extra_turn_costs_two(self):
        f = self.make()
        self.assertEqual(f.encore_cost(f.units[0], None), 2)


class Teams(unittest.TestCase):
    def test_a_lone_warlord_gets_the_bonus_for_empty_places(self):
        plain, crowned = (bosses.battle([Fighter(4)], 6, "Twins", 1, 5, warlord=w).units[0] for w in (False, True))
        self.assertGreater((crowned.max, crowned.pow), (plain.max, plain.pow))

    def test_a_poorly_built_team_has_only_steel_and_is_a_promotion_behind(self):
        r = random.Random(1)
        drill = mastery.Drill(steps=0, packs=False)
        team = drill.mark(drill.study([Fighter(1), Fighter(2)], 5, r), r)
        self.assertEqual([f.arms for f in team], [(), ()])
        self.assertEqual(bosses.TEAMS["poorly built"].case, "weaker powers")
        self.assertEqual(stages.CASES["weaker powers"].powers, -1)


if __name__ == "__main__":
    unittest.main()
