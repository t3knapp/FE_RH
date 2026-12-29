"""The Beastmaster's beasts, food and forms. Rules: docs/arena/HOUSES.md, section 3. Run: python3 -m unittest test_beasts"""

import random
import unittest

import beasts
from fight import Crits, Mechanic


def beast(x, y, can=(), free=(), k="axe", hp=30, pw=12, mv=4, spd=5, skl=30):
    return (k, hp, pw, 4, skl, mv, False, x, y, spd, 0, ("beast", *can), free)


def foe(x, y, k="sword", hp=30, pw=14, df=4, mv=4, spd=5, res=0, skl=0):
    return (k, hp, pw, df, skl, mv, True, x, y, spd, res)


def fight(*units, roar=3, crits=None):
    f = beasts.BeastFight(units, Mechanic(), 1)
    f.roar, f.crits, f.undo = roar, crits, 0
    return f


def hit(f, a=0, b=1):
    a, b = f.units[a], f.units[b]
    before, b.ans = b.hp, False
    f.act(a, (0, a.x, a.y, b))
    a.gone = False
    return before - b.hp


class Kinds(unittest.TestCase):
    def test_hound_piles_on(self):
        f = fight(beast(1, 3, ("Hound",)), foe(2, 3), beast(3, 3))
        self.assertEqual(f.full(f.units[0], f.units[1]), 8)
        hit(f, 2)
        self.assertEqual(f.full(f.units[0], f.units[1]), 11)
        f = fight(beast(1, 3, ("Hound",)), foe(2, 3))
        hit(f)
        self.assertEqual(f.full(*f.units), 8, "not after its own attack")

    def test_spider_slows_those_beside_it(self):
        far = lambda f: max(abs(x - 4) + abs(y - 3) for x, y in f.reach(f.units[1]))
        self.assertEqual(far(fight(beast(1, 1, ("Spider",)), foe(4, 3))), 4)
        self.assertEqual(far(fight(beast(5, 3, ("Spider",)), foe(4, 3))), 2)
        self.assertEqual(far(fight(beast(5, 3, ("Spider",)), foe(4, 3, mv=1))), 0)

    def test_dead_one_gets_back_up_once(self):
        f = fight(beast(1, 3, ("Dead one",), hp=8, pw=1), foe(2, 3, pw=40, skl=30))
        f.units[0].max = 40
        f.act(f.units[1], (0, 2, 3, f.units[0]))
        self.assertEqual((f.units[0].hp, f.dead, f.saved), (10, 0, 0))
        f.units[0].hp = 1
        f.act(f.units[1], (0, 2, 3, f.units[0]))
        self.assertEqual((f.units[0].hp <= 0, f.dead), (True, 1))

    def test_bones_take_no_criticals(self):
        for can, luck in ((("Bones",), 0), ((), 30)):
            f = fight(beast(1, 3, can), foe(2, 3, skl=30), crits=Crits())
            self.assertEqual(f.luck(f.units[1], f.units[0]), luck)

    def test_winged_and_horned_use_the_class_powers(self):
        r = random.Random(1)
        self.assertIn("Wyvern Lord", beasts.beast(r, (1, "Winged", None, None, None), 3)[8])
        self.assertIn("Great Knight", beasts.beast(r, (1, "Horned", None, None, None), 3)[8])


class Forms(unittest.TestCase):
    def test_brute(self):
        f = fight(beast(1, 3, ("Brute",)), foe(2, 3))
        self.assertEqual(f.full(*f.units), 11)
        f = fight(beast(1, 3, ("Brute",), ("Brute",)), foe(2, 3), foe(1, 2), foe(5, 5))
        hit(f)
        self.assertEqual([u.hp for u in f.units[1:]], [19, 19, 30])

    def test_shellcracker(self):
        for free, dealt in (((), 12 - 5), (("Shellcracker",), 12)):
            f = fight(beast(1, 3, ("Shellcracker",), free), foe(2, 3, df=9))
            self.assertEqual(f.full(*f.units), dealt)

    def test_pinner(self):
        for free, tiles in (((), 2), (("Pinner",), 0)):
            f = fight(beast(1, 3, ("Pinner",), free), foe(2, 3, mv=5, hp=60))
            hit(f)
            far = lambda: max(abs(x - 2) + abs(y - 3) for x, y in f.reach(f.units[1]))
            self.assertEqual(far(), tiles)
            f.units[1].gone = True
            f.side(True)
            self.assertGreater(far(), 3, "for one turn")

    def test_frenzied(self):
        who = beasts.beast(random.Random(1), (3, "Bones", "Frenzied", None, None), 5)
        f = fight((*who[:6], False, 1, 3, *who[6:]), foe(2, 3), crits=Crits())
        self.assertEqual((f.times(f.units[0]), f.luck(*f.units) - who[4]), (3, 15))

    def test_spitter(self):
        r = random.Random(1)
        for kind, legend, reach in (("Hound", None, (1, 2)), ("Hound", "Spitter", (1, 2, 3)), ("Eye", None, (1, 2, 3))):
            k = beasts.beast(r, (9, kind, "Spitter", "Brute", legend), 5)[0]
            f = fight(beast(1, 3, ("Spitter",), k=k), foe(3, 3, k="axe", res=2))
            self.assertEqual(tuple(g for g in range(6) if f.in_range(k, g)), reach)
            self.assertEqual(f.beats(*f.units), kind == "Hound", "still in the triangle")
            self.assertEqual(f.full(*f.units), 10 if kind == "Eye" else 8 - 2, "weaker on the extra tile")
            f.units[1].x = 4 if kind == "Eye" else 2
            self.assertEqual(f.full(*f.units), 10 - 2 if kind == "Eye" else 8)

    def test_turncoat(self):
        for k in ("sword", "axe", "lance"):
            f = fight(beast(1, 3, ("Turncoat",)), foe(2, 3, k=k))
            self.assertTrue(f.beats(*f.units))
            self.assertFalse(f.beats(*f.units[::-1]))
        self.assertFalse(f.beats(*fight(beast(1, 3, ("Turncoat",)), foe(2, 3, k="bow")).units))

    def test_legendary_turncoat_is_not_hit_back(self):
        for k, free, back in (("sword", ("Turncoat",), False), ("fists", ("Turncoat",), True), ("sword", (), True)):
            f = fight(beast(1, 3, ("Turncoat",), free), foe(2, 3, k=k, hp=99, skl=60))
            f.units[1].br = True  # so that the triangle can't knock them off balance
            f.act(f.units[0], (0, 1, 3, f.units[1]))
            self.assertEqual(f.units[0].hp < 30, back, (k, free))

    def test_venom(self):
        f = fight(beast(1, 3, ("Venomous",), mv=0), foe(6, 3, hp=30, mv=0))
        f.touch(*f.units)
        f.touch(*f.units)
        left = []
        for _ in range(3):
            f.side(True)
            f.units[1].gone = False
            left.append(f.units[1].hp)
        self.assertEqual(left, [27, 24, 24])

    def test_legendary_venom_spreads(self):
        for free, poison in (((), [2, 0, 0]), (("Venomous",), [2, 2, 0])):
            f = fight(beast(1, 3, ("Venomous",), free), foe(2, 3), foe(3, 3), foe(5, 3))
            hit(f)
            self.assertEqual([u.poison for u in f.units[1:]], poison)

    def test_runed(self):
        f = fight(beast(1, 3, ("Runed",)), foe(2, 3, df=9, res=1), foe(3, 3, k="magic"))
        self.assertEqual(f.full(*f.units[:2]), 11)
        self.assertEqual(f.full(f.units[2], f.units[0]), 14)
        f.units[0].free = frozenset({"Runed"})
        self.assertEqual((f.full(f.units[2], f.units[0]), f.full(f.units[1], f.units[0])), (7, 10))

    def test_leech(self):
        for free, hp in (((), [14, 10, 10]), (("Leech",), [14, 14, 10])):
            f = fight(beast(1, 3, ("Leech",), free), foe(2, 3), beast(1, 6), (*beast(3, 6)[:11], ("Surgeon",), ()))
            for u in f.units[:1] + f.units[2:]:
                u.hp = 10
            self.assertEqual(hit(f), 8)
            self.assertEqual([f.units[i].hp for i in (0, 2, 3)], hp, "beasts only")


class Eating(unittest.TestCase):
    def fallen(self, *more, **k):
        f = fight(beast(1, 3, hp=30), foe(3, 3), foe(7, 3, hp=60), *more)
        f.units[0].hp, f.units[1].hp = 5, 0
        for name, value in k.items():
            setattr(f, name, value)
        return f

    def test_heals_a_third_and_is_gone(self):
        f = self.fallen()
        f.act(f.units[0], (0, 3, 3, None))
        self.assertEqual((f.units[0].hp, f.sand, f.notes["eaten"]), (15, (), 1))
        f.act(f.units[0], (0, 3, 3, None))
        self.assertEqual(f.units[0].hp, 15)

    def test_can_still_attack(self):
        f = self.fallen()
        f.units[2].x = 4
        f.act(f.units[0], (0, 3, 3, f.units[2]))
        self.assertEqual((f.units[2].hp < 60, f.notes["eaten"]), (True, 1))

    def test_not_past_full_health(self):
        f = self.fallen()
        f.units[0].hp = 28
        f.act(f.units[0], (0, 3, 3, None))
        self.assertEqual(f.units[0].hp, 30)

    def test_who_does_not_eat(self):
        f = self.fallen(meal=0)
        f.act(f.units[0], (0, 3, 3, None))
        self.assertEqual(f.units[0].hp, 5)
        f = self.fallen()
        f.units[0].can = frozenset({"Blade"})
        f.act(f.units[0], (0, 3, 3, None))
        self.assertEqual((f.units[0].hp, f.sand), (5, ((3, 3),)), "people leave it there")

    def test_a_hurt_beast_goes_for_it(self):
        f = self.fallen()
        self.assertEqual(f.best(f.units[0])[1:3], (3, 3))


class Packs(unittest.TestCase):
    def test_stats_grow_as_written(self):
        r = random.Random()
        r.randint = lambda a, b: 0
        self.assertEqual(beasts.beast(r, (1, "Hound", None, None, None), 3)[:8], ("sword", 15, 7, 1, 4, 5, 6, 0))
        # two levels: +2 health, 1.4 attack, 1.2 skill, 2 speed, .8 defense, .6 resistance, then the form's gains
        self.assertEqual(beasts.beast(r, (3, "Hound", "Brute", None, None), 5)[:8], ("sword", 21, 13, 4, 6, 5, 10, 2))

    def test_only_the_three_change(self):
        people, pack = beasts.matchup(5, 6, 1.6), beasts.matchup(5, 6, 1.6, beasts.ANY)
        self.assertEqual([i for i, (a, b) in enumerate(zip(people, pack)) if a != b], [1, 2, 3])
        self.assertTrue(all("beast" in u[11] for u in pack[1:4]))
        self.assertEqual([u[7:9] for u in people], [u[7:9] for u in pack])

    def test_better_weapons_are_for_people(self):
        plain, silver = (beasts.matchup(5, 6, 1.6, beasts.ANY[:2], arms=arms) for arms in (5, 13))
        self.assertEqual([b[2] - a[2] for a, b in zip(plain, silver)][:5], [8, 0, 0, 8, 0], "the Lord and the last person")

    def test_the_forms_asked_for(self):
        for seed in range(10):
            for u in beasts.matchup(seed, 6, 1, (("Bones", "Leech", "Pinner"),) * 3)[1:4]:
                self.assertEqual(u[11], ("beast", "Bones", "Leech", "Pinner"))

    def test_whole_fights_run(self):
        for level in (1, 3, 6):
            for seed in range(4):
                a, b = (beasts.fight_of(seed, level, pack=beasts.ANY, planner=seed == 0).play() for _ in range(2))
                self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
