"""Past Lives on the class rules. "Two" is what two sharing gives them, "three" what three sharing gives the team."""

import random
import unittest

import lives
import runs
from fight import Crits
from runs import Fighter


class Still:
    def __init__(self, die):
        self.die = die

    def random(self):
        return self.die


def fight(past, count, yours, rivals, roar=3, luck=False, k="sword", old=False, hp=90):
    f = lives.battle([Fighter(i) for i in range(len(yours))], 4, runs.CASES["thinks ahead"], 1, 3, past=past, sharers=range(count), old=old)
    f.units = f.units[: len(yours)] + [u for u in f.units if u.foe][: len(rivals)]
    for u, (x, y) in zip(f.units, (*yours, *rivals)):
        u.x, u.y, u.k, u.pow, u.df, u.res, u.hp, u.max, u.spd, u.mv, u.skl = x, y, k, 20, 0, 0, hp, 90, 0, 0, 0
        if not u.foe:
            u.can = u.free = frozenset()
    f.mine, f.roar, f.crits, f.rnd = len(yours), roar, Crits(luck=luck), Still(0)
    return f


TEAM = ((1, 1), (1, 2), (1, 3), (2, 2))


class Each(unittest.TestCase):
    def test_duelist_two_gives_the_sharers_twenty_more_to_crit_with_a_sword(self):
        f = fight("Duelist", 2, TEAM, ((3, 2),), luck=True)
        foe = f.units[-1]
        self.assertEqual([f.luck(u, foe) for u in f.units[:4]], [20, 20, 0, 0])
        f.units[0].k = "axe"
        self.assertEqual(f.luck(f.units[0], foe), 0)
        f.units[1].skl = 70
        self.assertEqual(f.luck(f.units[1], foe), 75, "the ceiling holds")

    def test_duelist_three_gives_everyone_ten_and_a_crit_disarms(self):
        for old, bare in ((False, [True, False]), (True, [True, True])):
            f = fight("Duelist", 3, TEAM, ((3, 2), (2, 3)), luck=True, old=old)
            you, one, two = f.units[3:]
            self.assertEqual([f.luck(u, one) for u in f.units[:4]], [30, 30, 30, 10])
            f.blow(you, one, False)
            f.blow(you, two, False)
            self.assertEqual([one.bare, two.bare], bare, "once a turn for the whole team, unless played as before")
            self.assertEqual((one.k, one.pow), ("fists", 16))
            f.side(True)
            two.hp = 90  # they walked into hits back
            f.blow(you, two, False)
            self.assertTrue(two.bare, "again the next turn")

    def test_soldier(self):
        f = fight("Soldier", 2, TEAM, ((3, 2),), k="lance")
        foe = f.units[-1]
        self.assertEqual(f.full(f.units[0], foe), 20)
        f.blow(f.units[3], foe, False)
        self.assertEqual([f.full(u, foe) for u in f.units[:3]], [22, 22, 20])
        f = fight("Soldier", 3, ((1, 1), (1, 2), (3, 3), (2, 2)), ((3, 2),), k="lance", hp=200)
        f.units[-1].ans = False
        f.act(f.units[3], (0, 2, 2, f.units[-1]))
        self.assertEqual(f.units[-1].hp, 200 - 20 - 22, "the one beside them strikes too")

    def test_sailor(self):
        for count, left in ((0, 90), (2, 70), (3, 60)):
            f = fight("Sailor", count, TEAM, ((2, 1), (3, 1)), k="axe")
            f.units[4].hp, f.units[0].pow = 20, 40
            f.blow(f.units[0], f.units[4], False)
            self.assertEqual(f.units[5].hp, left - (10 if count == 3 else 0), count)

    def test_thief(self):
        for count, sand, more in ((2, (1, 1), True), (2, (1, 0), False), (3, (1, 0), True)):
            f = fight("Thief", count, TEAM, ((2, 1),))
            f.sand, f.rnd = ((*sand, "axe"),), Still(.5)  # solid, and no crit
            f.act(f.units[0], (0, 1, 1, f.units[-1]))
            self.assertEqual((90 - f.units[-1].hp, f.sand == ()), (25 if more else 20, more))

    def test_every_way_to_lose_a_weapon_leaves_it_on_the_sand(self):
        f = fight("Thief", 2, TEAM, ((3, 2),))
        f.units[3].can = frozenset(["Rogue"])
        f.blow(f.units[3], f.units[-1], False)
        self.assertEqual((f.units[-1].bare, f.sand), (True, ((3, 2, "sword"),)))
        f.units[-1].hp = 1
        f.blow(f.units[0], f.units[-1], False)
        self.assertEqual(len(f.sand), 1, "bare hands drop nothing")
        f = fight("Thief", 2, TEAM, ((3, 2),), hp=5)
        f.harm(f.units[-1], 9)  # a splash, a trap, fire or an undoing
        self.assertEqual(f.sand, ((3, 2, "sword"),))

    def test_a_blow_whose_undoing_downs_its_target_drops_one_weapon(self):
        f = fight("Thief", 2, TEAM, ((3, 2),), hp=30)
        you, foe = f.units[3:]
        foe.tr = {"cracked": 2, "blinded": 2}
        you.ench, you.left = "fire", 1
        f.blow(you, foe, False)
        self.assertEqual((foe.hp <= 0, f.sand), (True, ((3, 2, "sword"),)))

    def test_soldiers_strike_along_only_with_an_attack(self):
        f = fight("Soldier", 3, ((1, 1), (1, 2), (3, 3), (2, 2)), ((3, 2),), k="lance", hp=200)
        f.units[3].can = frozenset(["Hexer"])
        f.act(f.units[3], (0, 2, 2, f.units[-1]), ("cracked", 4))
        self.assertEqual((f.attacked, f.units[-1].hp), (False, 200))

    def test_a_performers_splash_can_be_the_first_down_and_a_trick_the_first_undoing(self):
        f = fight("Performer", 2, TEAM, ((3, 2), (4, 2)), k="magic", hp=60)
        f.units[0].can, f.units[5].hp = frozenset(["Mage", "Sage"]), 1
        f.blow(f.units[0], f.units[4], False)
        self.assertEqual((f.units[5].hp <= 0, f.roar), (True, 3 + 2))
        f = fight("Performer", 2, ((2, 2), (1, 1)), ((3, 2),), hp=60)
        f.units[0].can, f.units[-1].tr = frozenset(["Hexer"]), {"burning": 2, "blinded": 2}
        f.act(f.units[0], (0, 2, 2, None), ("cracked", 2))
        self.assertEqual(f.roar, 3 + 3)

    def test_brawler(self):
        f = fight("Brawler", 2, TEAM, ((3, 2),), luck=True)
        foe = f.units[-1]
        for u in f.units[:4]:
            u.hp = 44
        self.assertEqual([f.full(u, foe) for u in f.units[:3]], [23, 23, 20])
        self.assertEqual(f.luck(f.units[3], foe), 0)
        f = fight("Brawler", 3, TEAM, ((3, 2),), luck=True, hp=44)
        self.assertEqual(f.luck(f.units[3], f.units[-1]), 20)

    def test_priest_heals_two_for_each_roar_spent(self):
        for count, healed in ((0, [0] * 4), (2, [6, 6, 0, 0]), (3, [6] * 4)):
            f = fight("Priest", count, TEAM, ((3, 2),), roar=5, hp=50)
            f.units[-1].off = True
            f.blow(f.units[3], f.units[-1], False)
            self.assertEqual([u.hp - 50 for u in f.units[:4]], healed, "a sure crit")
            f = fight("Priest", count, TEAM, ((6, 5),), roar=5, hp=50)
            f.pay(next(o for o in f.offers() if o[0] == "encore"))
            self.assertEqual([u.hp - 50 for u in f.units[:4]], healed, "an encore")
        f = fight("Priest", 2, TEAM, ((3, 2),), roar=5, hp=89)
        f.units[-1].off, f.units[1].hp = True, 0
        f.blow(f.units[3], f.units[-1], False)
        self.assertEqual([u.hp for u in f.units[:2]], [90, 0], "never past full, and only those who stand")

    def test_priest_as_before_gets_the_first_one_saved_back_up(self):
        for count, roar, hp in ((2, 5, 22), (2, 4, 0), (3, 4, 22)):
            f = fight("Priest", count, TEAM, ((2, 1),), roar=roar, old=True, hp=5)
            f.blow(f.units[-1], f.units[0], False)
            self.assertEqual(max(0, f.units[0].hp), hp, (count, roar))

    def test_the_retuned_numbers(self):
        f = fight("Duelist", 3, TEAM, ((3, 2),), luck=True, old="retuned")
        self.assertEqual([f.luck(u, f.units[-1]) for u in f.units[:4]], [20, 20, 20, 10])
        f = fight("Brawler", 3, TEAM, ((3, 2),), luck=True, hp=44, old="retuned")
        self.assertEqual([f.full(u, f.units[-1]) for u in f.units[:4]], [25, 25, 25, 20])
        self.assertEqual(f.luck(f.units[3], f.units[-1]), 20)
        f = fight("Priest", 2, TEAM, ((3, 2),), roar=5, hp=50, old="retuned")
        f.units[-1].off = True
        f.blow(f.units[3], f.units[-1], False)
        self.assertEqual([u.hp - 50 for u in f.units[:4]], [12, 12, 0, 0])

    def test_brawler_third_round_gives_the_whole_team_attack_below_three_quarters(self):
        for count, hp, damage in ((3, 67, [25] * 4), (3, 68, [20] * 4), (2, 44, [25, 25, 20, 20]), (2, 67, [20] * 4)):
            f = fight("Brawler", count, TEAM, ((3, 2),), luck=True, hp=hp, old="third round")
            self.assertEqual([f.full(u, f.units[-1]) for u in f.units[:4]], damage, (count, hp))
            self.assertEqual(f.luck(f.units[3], f.units[-1]), 0, "no crit bonus any more")

    def test_priest_third_round_also_guards_the_team_until_its_next_turn(self):
        for count, hurt in ((3, 17), (2, 20)):
            f = fight("Priest", count, TEAM, ((3, 2),), roar=10, hp=50, old="third round")
            you, foe = f.units[3:]
            self.assertEqual(f.full(foe, you), 20, "nothing paid yet")
            foe.off = True
            f.blow(you, foe, False)
            self.assertEqual((f.units[0].hp, f.units[3].hp), (62, 62 if count == 3 else 50))
            self.assertEqual([f.full(foe, u) for u in f.units[:4]], [hurt] * 4)
            foe.hp, foe.off = 50, True
            f.blow(you, foe, False)
            self.assertEqual(f.full(foe, you), hurt, "spending twice doesn't add up")
            self.assertEqual(f.full(you, foe), 20, "and it guards only your side")
            f.side(True)
            self.assertEqual(f.full(foe, you), 20, "your next turn")

    def test_performer_pays_once_each_a_fight_on_your_turn(self):
        f = fight("Performer", 2, TEAM, ((3, 2), (2, 3)), roar=0, luck=True, hp=200)
        a, b, c, d, foe, other = f.units
        a.skl = b.skl = c.skl = 100
        f.blow(c, foe, False)
        self.assertEqual(f.roar, 1, "not one of them")
        f.blow(a, foe, False)
        self.assertEqual(f.roar, 3)
        f.blow(b, foe, False)
        self.assertEqual(f.roar, 4, "the first crit has paid")
        foe.hp = 1
        f.blow(a, foe, False)
        self.assertEqual(f.roar, 7, "a crit, a down, and one more for the first down")
        f = fight("Performer", 2, TEAM, ((3, 2),), roar=3)
        f.units[-1].off = True
        f.blow(f.units[0], f.units[-1], False)
        self.assertEqual(f.roar, 0, "a crit you paid for is no first crit")
        f = fight("Performer", 2, TEAM, ((3, 2),), roar=3, hp=1)
        f.blow(f.units[0], f.units[-1], True)
        self.assertEqual(f.roar, 3, "hitting back never pays")

    def test_nothing_shared_plays_like_the_run_simulator(self):
        team, case = [Fighter(i) for i in range(3)], runs.CASES["thinks ahead"]
        for past in lives.PASTS:
            self.assertEqual(lives.battle(team, 3, case, 1.2, 5, past=past, sharers=()).play(), runs.battle(team, 3, case, 1.2, 5).play())


class Scholar(unittest.TestCase):
    team = [Fighter(i, shares=i < 2) for i in range(4)]

    def levels(self, team, fight, version="middle"):
        return [f.lessons for f in lives.Life("Scholar", 2, version).study(team, fight, random.Random(1))]

    def test_two_sharing_gain_a_level_at_the_set_breaks_and_three_give_it_to_all(self):
        three = [Fighter(i, shares=i < 3) for i in range(4)]
        self.assertEqual(self.levels(self.team, 3), [1, 1, 0, 0])
        self.assertEqual(self.levels(three, 6), [1, 1, 1, 1])
        self.assertEqual(self.levels(self.team, 4), [0] * 4)
        self.assertEqual(self.levels(self.team[1:], 3), [0] * 3, "one alone shares it with nobody")
        self.assertEqual([[f for f in range(1, 9) if any(self.levels(self.team, f, v))] for v in ("mild", "middle", "strong")], [[4, 8], [3, 6], [1, 4, 7]])

    def test_it_does_not_use_up_the_lesson(self):
        after = lives.Life("Scholar", 2, "middle").study(self.team, 3, random.Random(1))
        self.assertEqual(runs.train(after, 3)[0].lessons, 2)

    def test_the_control_gives_as_many_levels_to_anyone(self):
        after = lives.Life("random levels", 2, "middle").study(self.team, 3, random.Random(1))
        self.assertEqual(sum(f.lessons for f in after), 2)

    def test_recruits_come_without_and_only_fill_the_places_of_those_who_shared(self):
        life = lives.Life("Scholar", 2, "middle")
        new = [Fighter(9, recruit=True, shares=None) for _ in range(2)]
        got = [sum(f.shares for f in life.mark(self.team[:1] + new, random.Random(i))) for i in range(400)]
        self.assertEqual(set(got), {1, 2}, "never more than two")
        self.assertAlmostEqual(sum(g == 2 for g in got) / 400, 1 - .75 ** 3, delta=.08)

    def test_a_run_without_the_past_is_the_usual_run(self):
        easy = (.5,) * 9
        for seed in (1, 2, 3):
            one, other = (runs.play_run(seed, "typical", easy, False, life=life) for life in (None, lives.Life(None, 0)))
            for out in (one, other):
                out["team"] = out["team"] and [runs.replace(f, shares=None) for f in out["team"]]
            self.assertEqual(one, other)
            self.assertGreater(one["reached"], 3)


if __name__ == "__main__":
    unittest.main()
