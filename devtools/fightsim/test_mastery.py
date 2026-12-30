"""Weapon mastery: +2 damage after 3 fights with a kind of weapon, a perk after 6. Steel is the floor, better weapons are won and wear out."""

import random
import unittest
from dataclasses import replace

import mastery
import runs
from fight import Crits
from mastery import Drill
from runs import Fighter

FINE, SILVER, BRAVE = 1, 2, 3
BLADE, HERO, CRUSHER = ("Blade", "Swordmaster", "Assassin", "Assassin"), ("Blade", "Hero", "Swordmaster", "Hero"), ("Crusher", "Berserker", "Warrior", "Warrior")


class Still:
    def __init__(self, die):
        self.die = die

    def random(self):
        return self.die


def fight(kind, step, yours, rivals, luck=False):
    """Plain fighters with 20 attack and nothing else, who all use this kind of weapon."""
    f = mastery.battle([Fighter(i) for i in range(len(yours))], 4, runs.CASES["thinks ahead"], 1, 3)
    f.units = f.units[: len(yours)] + [u for u in f.units if u.foe][: len(rivals)]
    for u, (x, y) in zip(f.units, (*yours, *rivals)):
        u.x, u.y, u.k, u.pow, u.df, u.res, u.hp, u.max, u.spd, u.mv, u.skl = x, y, "magic" if kind == "anima" else kind, 20, 5, 0, 90, 90, 0, 0, 0
        u.can = u.free = frozenset()
    f.mine, f.crits, f.rnd, f.trained = len(yours), Crits(luck=luck), Still(0), ((kind, step),) * len(yours)
    return f


class Steps(unittest.TestCase):
    def test_three_fights_give_two_damage_with_any_weapon(self):
        self.assertEqual([mastery.step(n) for n in (0, 2, 3, 5, 6, 9)], [0, 0, 1, 1, 2, 2])
        for kind in ("sword", "lance", "axe", "anima"):
            hits = [fight(kind, step, ((1, 1),), ((2, 1),)) for step in (0, 1, 2)]
            plain, one, two = (f.full(f.units[0], f.units[1]) for f in hits)
            self.assertEqual((one - plain, two - plain), (2, 2), kind)
            back, *others = (f.full(f.units[1], f.units[0]) for f in hits)
            self.assertEqual(others, [back] * 2, "rivals learn nothing")

    def test_a_sword_crits_more_under_the_ceiling(self):
        chance = lambda kind, step: (f := fight(kind, step, ((1, 1),), ((2, 1),), luck=True)).luck(*f.units)
        self.assertEqual([chance("sword", 1), chance("sword", 2), chance("axe", 2)], [0, 10, 0])
        f = fight("sword", 2, ((1, 1),), ((2, 1),), luck=True)
        f.units[0].skl = 74
        self.assertEqual(f.luck(*f.units), 75)

    def test_a_lance_hits_harder_only_when_hitting_back(self):
        for step, back in ((1, 17), (2, 22)):
            f = fight("lance", step, ((1, 1),), ((2, 1),))
            you, foe = f.units
            f.blow(you, foe, False)
            self.assertEqual(foe.hp, 90 - 17)
            f.blow(you, foe, True)
            self.assertEqual(foe.hp, 90 - 17 - back)

    def test_a_lance_can_run_through_to_the_rival_right_behind(self):
        """17 damage to the one in front, and half or all of a hit to the one behind. Not to anyone beside, and not when hitting back."""
        for perk, behind in (("back", 0), ("through, half", 8), ("through", 17)):
            f = fight("lance", 2, ((1, 2),), ((2, 2), (3, 2), (2, 3)))
            f.lance = perk
            you, front, back, beside = f.units
            f.blow(you, front, False)
            self.assertEqual([90 - u.hp for u in (front, back, beside)], [17, behind, 0], perk)
            f.blow(you, front, True)
            self.assertEqual(90 - back.hp, behind, perk)

    def test_a_lance_needs_the_second_step_to_run_through(self):
        f = fight("lance", 1, ((1, 2),), ((2, 2), (3, 2)))
        f.lance = "through"
        f.blow(f.units[0], f.units[1], False)
        self.assertEqual(f.units[2].hp, 90)

    def test_a_lance_that_runs_through_looks_for_a_line(self):
        """Only from (2, 2) are both rivals in a line."""
        f = fight("lance", 2, ((1, 4),), ((3, 2), (4, 2)))
        f.lance = "through"
        f.units[0].mv = 5
        self.assertEqual(f.options(f.units[0])[f.units[1]][1:3], (2, 2))

    def test_a_lance_can_strike_an_attacker_first_once(self):
        for perk, first in (("back", False), ("first", True)):
            f = fight("lance", 2, ((1, 2),), ((2, 2),))
            f.lance = perk
            you, foe = f.units
            foe.hp = 5
            f.act(foe, (0, 2, 2, you))
            self.assertEqual((foe.hp <= 0, you.hp == 90), (True, first), perk)
        f = fight("lance", 2, ((1, 2),), ((2, 2),))
        f.lance = "first"
        you, foe = f.units
        f.act(foe, (0, 2, 2, you))
        self.assertEqual((90 - foe.hp, 90 - you.hp), (17, 15), "one hit each, not two back")

    def test_nobody_strikes_first_from_out_of_reach_or_off_balance(self):
        for off, x in ((True, 2), (False, 3)):
            f = fight("lance", 2, ((1, 2),), ((x, 2),))
            f.lance = "first"
            you, foe = f.units
            foe.k, you.off, foe.hp = "bow" if x == 3 else "sword", off, 5
            f.act(foe, (0, x, 2, you))
            self.assertLess(you.hp, 90)

    def test_a_bow_ignores_up_to_three_defense(self):
        for step, defense, damage in ((1, 5, 17), (2, 5, 20), (2, 2, 22), (2, 0, 22)):
            f = fight("bow", step, ((1, 1),), ((3, 1),))
            f.units[1].df = defense
            self.assertEqual(f.full(*f.units), damage)

    def test_an_axe_shoves_the_rival_away_after_the_exchange(self):
        for step, place in ((1, (2, 2)), (2, (3, 2))):
            f = fight("axe", step, ((1, 2),), ((2, 2),))
            you, foe = f.units
            f.act(you, (0, 1, 2, foe))
            self.assertEqual(((foe.x, foe.y), foe.off, foe.ans), (place, False, False), "it still hit back first")
            self.assertLess(you.hp, 90)

    def test_a_shove_into_something_solid_unbalances(self):
        for yours, foe, more in (((2, 2), (3, 2), ((4, 2),)), ((1, 1), (2, 1), ()), ((6, 2), (7, 2), ())):  # someone, a pillar, the edge
            f = fight("axe", 2, (yours,), (foe, *more))
            you, b = f.units[:2]
            f.act(you, (0, *yours, b))
            self.assertEqual(((b.x, b.y), b.off), (foe, True))

    def test_without_mastery_it_plays_like_the_run_simulator(self):
        team, case = [Fighter(i) for i in range(3)], runs.CASES["thinks ahead"]
        for at in (1, 7):
            steel = [mastery.unit(f, at, case, i == 0) for i, f in enumerate(team)]
            self.assertEqual(mastery.battle(team, at, case, 1.2, 5, steps=0).play(), runs.battle(team, at, case, 1.2, 5, yours=steel).play())


class Weapons(unittest.TestCase):
    def test_a_first_class_brings_its_weapons_and_a_second_does_not(self):
        self.assertEqual([mastery.kinds(HERO, level) for level in (2, 3, 6)], [("sword",), ("sword", "axe"), ("sword", "axe")])
        self.assertEqual(mastery.kinds(("Blade", "Swordmaster", "Hero", "Hero"), 6), ("sword",))
        self.assertEqual(mastery.kinds(("Surgeon", "Necromancer", "Bishop", "Bishop"), 3), ("light", "dark"), "staves aren't weapons")

    def test_steel_is_the_floor_and_a_better_weapon_hits_harder(self):
        attack = lambda f: mastery.unit(f, 1, runs.CASES["typical"], False)[2]
        poor = runs.member(Fighter(5), 1, runs.CASES["typical"], False)[2]
        self.assertEqual(attack(Fighter(5)), poor + 3)
        f = Fighter(5, who=BLADE)
        self.assertEqual([attack(replace(f, arms=(("sword", tier, 3),))) - attack(f) for tier in (FINE, SILVER, BRAVE)], [2, 5, 6])
        self.assertEqual(attack(replace(f, arms=(("axe", SILVER, 3),))), attack(f), "can't use it")

    def test_switching_costs_the_mastery(self):
        """A step up doesn't beat a practiced sword, silver does."""
        drill = Drill()
        kind = lambda fights, tier, d=drill: d.pick(Fighter(1, who=HERO, practice=(("sword", fights),), arms=(("axe", tier, 3),)), 7)
        self.assertEqual([kind(0, FINE), kind(3, FINE), kind(6, FINE), kind(6, SILVER)], ["axe", "sword", "sword", "axe"])
        self.assertEqual(kind(6, FINE, Drill(steps=0)), "axe")
        self.assertEqual(kind(0, BRAVE, Drill(switch=False)), "sword")

    def test_a_new_class_can_come_with_practice_in_its_weapon(self):
        """A head start of 3 is the first step at once, and the second after three more fights. The first weapon gets none."""
        f = lambda fights: Fighter(1, who=HERO, practice=(("axe", fights),))
        self.assertEqual([Drill(head=3).step(f(n), "axe") for n in (0, 2, 3)], [1, 1, 2])
        self.assertEqual(Drill(head=3).step(f(0), "sword"), 0)
        self.assertEqual(Drill().step(f(0), "axe"), 0)

    def test_a_head_start_makes_a_better_new_weapon_worth_it(self):
        kind = lambda head: Drill(head=head).pick(Fighter(1, who=HERO, practice=(("sword", 3),), arms=(("axe", FINE, 3),)), 4)
        self.assertEqual((kind(0), kind(3)), ("sword", "axe"))

    def test_the_log_says_who_had_a_choice(self):
        for who, choice in ((HERO, True), (BLADE, False)):
            drill = Drill()
            drill.battle([Fighter(1, who=who)], 4, runs.CASES["typical"], 1, 1, False)
            self.assertEqual(drill.log[0][0][0][5], choice)

    def test_a_ranger_with_a_sword_hits_from_beside(self):
        who = ("Archer", "Ranger", "Sniper", "Ranger")
        make = lambda arms: mastery.unit(Fighter(1, who=who, arms=arms), 7, runs.CASES["typical"], False)[0]
        self.assertEqual([make((("sword", SILVER, 3),)), make((("bow", SILVER, 3),))], ["sword", "longbow"])


class Between(unittest.TestCase):
    def test_a_fight_is_practice_and_wears_the_weapon_out(self):
        drill = Drill()
        team = [Fighter(1, who=BLADE, arms=(("sword", FINE, 2), ("sword", SILVER, 1)))]
        team = drill.study(team, 1, random.Random(1))
        self.assertEqual((team[0].practice, team[0].arms), ((("sword", 1),), (("sword", FINE, 2),)))
        for at in (2, 3):
            team = drill.study(team, at, random.Random(1))
        self.assertEqual((team[0].practice, team[0].arms), ((("sword", 3),), ()))

    def test_each_kind_is_practiced_apart(self):
        f = Fighter(1, who=HERO, practice=(("sword", 2),), arms=(("axe", BRAVE, 1),))
        team = Drill().study([f], 4, random.Random(1))
        self.assertEqual(dict(team[0].practice), {"sword": 2, "axe": 1})

    def test_packs_go_to_someone_who_can_use_them_and_get_better_later(self):
        drill, early, late = Drill(), [], []
        for seed in range(300):
            for at, out in ((1, early), (8, late)):
                r, d = random.Random(seed), Drill()
                team = d.study([Fighter(1, who=BLADE), Fighter(2, who=CRUSHER)], at, r)
                team = d.mark(team, r)
                out += [w for f in team for w in f.arms]
                for f, kind in zip(team, ("sword", "axe")):
                    self.assertLessEqual({w[0] for w in f.arms}, {kind, "bow"} if at == 8 else {kind})
        self.assertEqual({w[1] for w in early} - {FINE}, set())
        self.assertGreater(sum(w[1] > FINE for w in late), len(late) / 2)
        self.assertGreater(len(early), 50)

    def test_recruits_start_from_nothing_unless_told_otherwise(self):
        for practiced, fights in ((False, 0), (True, 3)):
            d = Drill(practiced=practiced)
            r = random.Random(1)
            old = d.study([Fighter(1, who=BLADE)], 5, r)
            new = d.mark(old + [Fighter(2, recruit=True, who=BLADE)], r)[1]
            self.assertEqual(dict(new.practice).get("sword", 0), fights)
            self.assertEqual([w[1:] for w in new.arms][:1], [(FINE, 3)], "middling gear")

    def test_everyone_can_be_made_to_take_a_new_weapon_or_not(self):
        for choice, has in (("new", True), ("same", False)):
            for seed in range(60):
                f, = Drill(classes=choice).begin([Fighter(seed)])
                start, first, second, best = f.who
                paths = mastery.PATHS[start]
                options = {len(mastery.kinds((start, c, None, None), 3)) > 1 for c in paths}
                self.assertEqual(len(mastery.kinds(f.who, 3)) > 1, has if has in options else not has)
                self.assertTrue(first != second and {first, second} <= set(paths) and best in (first, second))

    def test_the_same_run_until_mastery_counts(self):
        """A run without steps and one whose steps nobody has reached yet meet the same fights."""
        easy = (.5,) * 3
        for seed in (1, 2):
            a, b = (runs.play_run(seed, "typical", easy, False, life=Drill(steps=steps, switch=False)) for steps in (0, 2))
            self.assertEqual((a["wins"], a["lost"], a["roar"]), (b["wins"], b["lost"], b["roar"]))
            self.assertEqual(a["reached"], 3)

    def test_a_run_is_behind_once_somebody_died_before_fight_4(self):
        row = lambda *seeds: ([(seed, "sword", 0, True, 0) for seed in seeds], [1] * len(seeds))
        full, hurt, late = [row(1, 2, 3)] * 4, [row(1, 2, 3), row(1, 2, 3, 4), row(1, 2, 4), row(1, 2, 4, 5)], [row(1, 2, 3)] * 4 + [row(1, 2)]
        self.assertEqual([mastery.standing({"log": log}) for log in (full, hurt, late, full[:3])], ["ahead", "behind", "ahead", None])
        self.assertEqual(mastery.dead_by(late, 5), 1)


if __name__ == "__main__":
    unittest.main()
