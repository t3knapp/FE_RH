"""The arena classes, by the rules in the class library, docs/arena/classes. Each test names the class whose rule it checks."""

import unittest

import classes
from classes import ClassFight
from fight import Crits, Mechanic


class Dice(Mechanic):
    def __init__(self, luck=None):
        self.luck = luck

    def start(self, fight):
        fight.crits, fight.min_damage = self.luck, 0


def you(x, y, can=(), free=(), k="sword", hp=30, pw=10, skl=12, mv=5, df=2, spd=5, res=0):
    return (k, hp, pw, df, skl, mv, False, x, y, spd, res, can, free)


def foe(x, y, k="sword", hp=30, pw=12, skl=2, mv=4, df=2, spd=5, res=0):
    return (k, hp, pw, df, skl, mv, True, x, y, spd, res)


def fight(*units, luck=None, roar=3):
    """Skill 12 against 2 never grazes, and without luck nobody crits, so damage is certain."""
    f = ClassFight(units, Dice(luck), 1)
    f.roar = roar
    return f


def hit(f, a=0, b=1, trick="stay"):
    """Fighter a hits b from where they stand. Returns the damage. "stay" is no trick at all."""
    u, t = f.units[a], f.units[b]
    before = t.hp
    f.act(u, (0, u.x, u.y, t), trick)
    return before - t.hp


class PaidCrits(unittest.TestCase):
    """Tyler: "paid crits gen no roar for sure". A down still pays, and so does a crit nobody paid for."""

    def left(self, can, hp):
        f = fight(you(1, 3, can), foe(2, 3, hp=hp), foe(6, 6), roar=6)
        f.crits = Crits()
        f.units[1].off = True
        f.blow(f.units[0], f.units[1], False)
        return f.roar

    def test_only_the_down_pays(self):
        self.assertEqual(self.left((), 60), 3)
        self.assertEqual(self.left((), 5), 3 + 1)

    def test_a_hero_gets_one_more_for_the_down_only(self):
        self.assertEqual(self.left(("Hero",), 60), 3)
        self.assertEqual(self.left(("Hero",), 5), 3 + 2)


class Starters(unittest.TestCase):
    def test_blade_archer_swordmaster_and_sniper_raise_the_chance_to_crit(self):
        luck = Crits(off=30)
        chance = lambda can, mine="sword", x=2, k="sword": (lambda f: f.luck(*f.units))(fight(you(1, 3, can, k=mine), foe(x, 3, k), luck=luck))
        self.assertEqual(chance(()), 12)
        self.assertEqual(chance(("Blade",)), 22)
        self.assertEqual(chance(("Blade", "Swordmaster")), 37)
        self.assertEqual(chance(("Archer",), "bow", 3), 12)
        self.assertEqual(chance(("Archer", "Sniper"), "bow", 3), 22, "a sword cannot hit back from two tiles")
        self.assertEqual(chance(("Archer", "Sniper"), "bow", 3, k="bow"), 12)
        f = fight(you(1, 3, ("Archer",), k="bow"), foe(3, 3), luck=luck)
        f.units[1].hp -= 1
        self.assertEqual(f.luck(*f.units), 22)

    def test_no_crit_chance_passes_the_ceiling(self):
        f = fight(you(1, 3, ("Blade", "Swordmaster"), skl=40), foe(2, 3), luck=Crits(off=30))
        f.units[1].off = True
        self.assertEqual(f.luck(*f.units), 75)
        f.ceiling = None
        self.assertEqual(f.luck(*f.units), 95)

    def test_crusher_hits_the_untouched_harder(self):
        f = fight(you(1, 3, ("Crusher",)), foe(2, 3), you(3, 3))
        self.assertEqual(hit(f), 8 + 3)
        g = fight(you(1, 3, ("Crusher",)), foe(2, 3, df=1), you(2, 2))
        hit(g, 2)
        self.assertEqual(g.full(g.units[0], g.units[1]), 9)

    def test_shield_and_general_cover_whoever_stands_beside_them(self):
        def hurt(can=(), free=(), y=4, more=()):
            f = fight(you(1, 3), foe(2, 3), you(1, y, can, free), *more)
            return f.full(f.units[1], f.units[0])

        self.assertEqual(hurt(), 10)
        self.assertEqual(hurt(("Shield",)), 8)
        self.assertEqual(hurt(("Shield",), y=5), 10)
        self.assertEqual(hurt(("Shield",), more=[you(1, 2, ("Shield",))]), 8, "two don't add up")
        self.assertEqual(hurt(("Shield", "General")), 7)
        self.assertEqual(hurt(("Shield", "General"), ("General",)), 0)
        f = fight(you(1, 3, ("Shield", "General"), ("General",)), foe(2, 3))
        self.assertEqual(f.full(f.units[1], f.units[0]), 8, "nobody covers the General, who takes 2 less anyway")

    def test_spear_wants_a_teammate_on_the_other_side(self):
        for x, y, more in ((3, 3, 3), (2, 2, 0)):
            f = fight(you(1, 3, ("Spear",)), foe(2, 3), you(x, y))
            self.assertEqual(f.full(f.units[0], f.units[1]), 8 + more)

    def test_mage_burns_for_two_once(self):
        f = fight(you(1, 3, ("Mage",), k="magic"), foe(3, 3, mv=0), foe(6, 3, mv=0))
        self.assertEqual(hit(f), 10)
        f.side(True)
        self.assertEqual(f.units[1].hp, 18)
        f.side(True)
        self.assertEqual(f.units[1].hp, 18)

    def test_surgeon_heals_instead_of_attacking(self):
        f = fight(you(1, 3, ("Surgeon",), k="magic", pw=9), foe(6, 3), you(1, 4))
        f.units[2].hp = 10
        self.assertIn(f.units[2], f.options(f.units[0]))
        f.act(f.units[0], (0, 1, 3, f.units[2]))
        self.assertEqual((f.units[2].hp, f.units[0].gone, f.attacked), (19, True, False))
        _, x, y, _ = f.options(f.units[0])[f.units[2]]
        self.assertEqual(abs(x - 1) + abs(y - 4), 1, "from beside them")
        f.units[2].hp = 28
        f.act(f.units[0], (0, 1, 3, f.units[2]))
        self.assertEqual(f.units[2].hp, 30)


class Tricks(unittest.TestCase):
    def trapped(self, kind, can=("Trapper",), attacked=True, **who):
        f = fight(you(1, 3, can, mv=0), foe(5, 3, **who))
        f.act(f.units[0], (0, 1, 3, None), (kind, (3, 3)))
        f.units[0].ans, f.attacked = False, attacked
        f.side(True)
        return f, f.units[1]

    def test_trapper_spikes_hurt_and_a_snare_stops(self):
        f, r = self.trapped("spikes", mv=3)
        self.assertEqual((r.hp, r.x, f.roar, f.traps), (21, 2, 4, ()))
        f, r = self.trapped("snare", mv=3)
        self.assertEqual((r.hp, r.x), (27, 3))
        self.assertTrue(r.still)
        f.units[0].hp = 30
        f.side(True)
        self.assertEqual((r.x, r.still), (3, False), "held for one turn of theirs")

    def test_traps_and_fire_pay_on_the_rivals_turn_only_if_you_attacked(self):
        """CROWD.md, "The roar", version 1: hiding behind them earns nothing."""
        self.assertEqual([self.trapped("spikes", attacked=a, hp=9)[0].roar for a in (True, False)], [5, 3])
        for attacked, roar in ((True, 4), (False, 3)):
            f = fight(you(1, 3), foe(6, 3, hp=5), foe(6, 6))
            f.units[1].tr, f.attacked = {"burning": 2}, attacked
            f.side(True)
            self.assertEqual((f.units[1].hp, f.roar), (0, roar))

    def test_a_splash_from_hitting_back_never_pays(self):
        for reply, roar in ((False, 4), (True, 3)):
            f = fight(you(1, 3, ("Mage", "Sage"), k="magic"), foe(2, 3, hp=60), foe(3, 3, hp=1), foe(6, 6))
            f.theirs = f.attacked = True
            f.blow(f.units[0], f.units[1], reply)
            self.assertEqual((f.units[2].hp <= 0, f.roar), (True, roar))

    def test_traps_can_down_a_rival_and_disarm_one(self):
        f, r = self.trapped("spikes", hp=9)
        self.assertEqual((r.hp, f.roar), (0, 5))
        f, r = self.trapped("spikes", ("Trapper", "Rogue"))
        self.assertEqual(r.pow, 8)

    def test_three_traps_at_most_and_all_within_three_tiles(self):
        f = fight(you(1, 3, ("Trapper",)), foe(6, 3), foe(6, 4))
        for _ in range(5):
            f.units[0].gone = False
            f.act(f.units[0], (0, 1, 3, None))
        self.assertEqual(len(f.traps), 3)
        self.assertTrue(all(abs(x - 1) + abs(y - 3) <= 3 for x, y, *_ in f.traps))

    def test_enchanted_weapon(self):
        """Two hits, two harder, and each brings its trouble."""
        f = fight(you(1, 1, ("Enchanter",)), foe(3, 3, hp=60, mv=0), you(2, 3))
        f.do_trick(f.units[0], ("fire", 2))
        self.assertEqual([hit(f, 2, 1) for _ in range(3)], [10, 10, 8])
        self.assertIn("burning", f.units[1].tr)
        before, f.units[2].ans = f.units[1].hp, False
        f.side(True)
        self.assertEqual(before - f.units[1].hp, 5)

    def test_frost_stops_a_rival_for_a_turn_and_spark_jumps(self):
        f = fight(you(1, 1, ("Enchanter",)), foe(3, 3, hp=60, mv=4), you(2, 3, mv=0), foe(4, 4, hp=60, mv=0))
        f.do_trick(f.units[0], ("frost", 2))
        hit(f, 2, 1)
        self.assertEqual(f.reach(f.units[1]), [(3, 3)])
        f.units[2].ans = False
        f.side(True)
        self.assertGreater(len(f.reach(f.units[1])), 1)
        f.do_trick(f.units[0], ("spark", 2))
        f.units[2].left = 1
        hit(f, 2, 1)
        self.assertEqual(f.units[3].hp, 55)

    def test_curses(self):
        f = fight(you(1, 3, ("Hexer",), k="magic"), foe(2, 3), you(5, 5))
        hexer, r, friend = f.units
        f.do_trick(hexer, ("cracked", 1))
        self.assertEqual(f.full(friend, r), 13)
        f.do_trick(hexer, ("blinded", 1))
        self.assertEqual(f.full(r, friend), 5)
        g = fight(you(1, 3, ("Hexer",), k="magic", hp=99, df=9), foe(5, 5), you(5, 4, hp=1, mv=0))
        self.assertIs(g.best(g.units[1])[3], g.units[2])
        g.do_trick(g.units[0], ("lured", 1))
        self.assertIs(g.best(g.units[1])[3], None)
        _, x, y, _ = g.best(g.units[1])
        self.assertEqual(abs(x - 1) + abs(y - 3), 4, "walks its four tiles toward the Hexer")

    def test_a_curse_lasts_two_turns_and_the_third_trouble_undoes(self):
        f = fight(you(1, 3, ("Hexer",), k="magic", hp=99), foe(6, 3, mv=0))
        r = f.units[1]
        f.do_trick(f.units[0], ("cracked", 1))
        f.side(True)
        self.assertIn("cracked", r.tr)
        f.side(True)
        self.assertEqual(r.tr, {})
        for kind in classes.HEXES:
            f.do_trick(f.units[0], (kind, 1))
        self.assertEqual((r.hp, r.tr, f.roar), (16, {}, 5))


class Powers(unittest.TestCase):
    def test_swordmaster_crits_for_triple(self):
        for can, times in (((), 2), (("Swordmaster",), 3)):
            f = fight(you(1, 3, can), foe(2, 3, hp=60))
            f.units[1].off = True  # a sure crit under the stored rules
            self.assertEqual(hit(f), 8 * times)

    def test_swordmaster_legend_splashes_the_plain_hit(self):
        f = fight(you(1, 3, ("Swordmaster",), ("Swordmaster",)), foe(2, 3, hp=60), foe(2, 2), foe(4, 3))
        f.units[1].off = True
        hit(f)
        self.assertEqual([u.hp for u in f.units[1:]], [60 - 24, 22, 30])

    def test_assassin_goes_again_once_and_a_legend_every_time(self):
        for free, goes in ((), [True, False]), (("Assassin",), [True, True]):
            f = fight(you(1, 3, ("Assassin",), free), foe(2, 3, hp=1), foe(1, 2, hp=1), foe(6, 3))
            again = []
            for b in (1, 2):
                hit(f, 0, b)
                again.append(not f.units[0].gone)
            self.assertEqual(again, goes)

    def test_assassin_gains_nothing_from_hitting_back(self):
        f = fight(you(1, 3, ("Assassin",)), foe(2, 3, hp=1))
        f.act(f.units[1], (0, 2, 3, f.units[0]))
        self.assertLessEqual(f.units[1].hp, 0)
        f.units[1].hp = 30
        hit(f)
        self.assertTrue(f.units[0].gone)

    def test_hero_feeds_the_crowd_and_a_legend_feeds_on_it(self):
        f = fight(you(1, 3, ("Hero",)), foe(2, 3, hp=1), foe(6, 6))
        f.units[1].off = True
        hit(f)
        self.assertEqual(f.roar, 3 + 4, "a crit and a finish, each worth one more")
        f = fight(you(1, 3, ("Hero",), ("Hero",)), foe(2, 3), roar=8)
        self.assertEqual(f.full(*f.units), 8 + 3)

    def test_berserker(self):
        f = fight(you(1, 3, ("Berserker",)), foe(2, 3))
        f.units[0].hp -= 9
        self.assertEqual(f.full(*f.units), 8 + 2)
        for roar, left in ((8, 1), (7, 0)):
            f = fight(you(1, 3, ("Berserker",), ("Berserker",), hp=1), foe(2, 3, skl=30), roar=roar)
            f.act(f.units[1], (0, 2, 3, f.units[0]))
            self.assertEqual(max(0, f.units[0].hp), left)
            self.assertEqual(f.dead + f.saved, 1 - left)

    def test_warrior(self):
        f = fight(you(1, 3, ("Warrior",)), foe(2, 3), foe(1, 2), foe(6, 6))
        self.assertEqual(f.full(f.units[0], f.units[1]), 8 + 6)
        f = fight(you(1, 3, ("Warrior",), ("Warrior",)), foe(2, 3), foe(1, 2), foe(6, 6))
        hit(f)
        self.assertEqual([u.hp for u in f.units[1:]], [16, 16, 30])

    def test_great_knight(self):
        f = fight(you(1, 3, ("Great Knight",)), foe(5, 3), foe(6, 3))
        f.act(f.units[0], (0, 4, 3, f.units[1]), "stay")
        self.assertEqual([u.hp for u in f.units[1:]], [30 - 8 - 3, 30])
        f = fight(you(1, 3, ("Great Knight",), ("Great Knight",)), foe(5, 3), foe(6, 3), foe(5, 4))
        f.act(f.units[0], (0, 4, 3, f.units[1]), "stay")
        self.assertEqual([u.hp for u in f.units[1:]], [19, 19, 30])

    def test_paladin_rides_on_with_what_is_left(self):
        f = fight(you(1, 3, ("Paladin",), mv=6), foe(4, 3, mv=1, hp=60))
        f.act(f.units[0], (0, 3, 3, f.units[1]))
        u = f.units[0]
        self.assertGreater(abs(u.x - 4) + abs(u.y - 3), 2, "out of reach")
        self.assertLessEqual(abs(u.x - 3) + abs(u.y - 3), 4)
        f = fight(you(1, 3, ("Paladin",), ("Paladin",), mv=6), foe(4, 3, hp=60), foe(4, 5, hp=60))
        f.act(f.units[0], (0, 3, 3, f.units[1]))
        self.assertEqual([u.hp for u in f.units[1:]], [52, 52])

    def test_wyvern_lord(self):
        wall = [foe(3, y) for y in range(7) if (3, y) not in classes.PILLARS]
        f = fight(you(2, 3, ("Wyvern Lord",)), *wall)
        self.assertIn((5, 3), f.reach(f.units[0]))
        for free, hurt in ((), 15), (("Wyvern Lord",), 0):
            f = fight(you(1, 3, ("Wyvern Lord",), free), foe(3, 3, "bow"))
            self.assertEqual(f.full(f.units[1], f.units[0]), hurt)
        f = fight(you(1, 3, ("Wyvern Lord",), ("Wyvern Lord",)), foe(2, 3, skl=30))
        hit(f)
        self.assertEqual(f.units[0].hp, 30)
        self.assertTrue(f.units[1].ans, "still able to answer somebody else")

    def test_sniper_and_ranger(self):
        far = lambda k, x: ClassFight.in_range(fight(you(1, 1), foe(2, 2)), k, x)
        self.assertEqual([far("longbow", d) for d in (1, 2, 3, 4)], [False, True, True, False])
        self.assertEqual([far("farbow", d) for d in (1, 2, 9)], [False, True, True])
        f = fight(you(1, 3, ("Ranger",)), foe(2, 3))
        f.trouble(f.units[1], "held")
        self.assertEqual(f.full(*f.units), 12)
        f = fight(you(1, 3, ("Ranger",)), foe(2, 3, hp=60), you(2, 2))
        self.assertEqual([hit(f), hit(f), hit(f, 2), f.full(f.units[0], f.units[1])], [8, 8, 8, 12], "after a teammate's attack, not their own")
        f = fight(you(1, 3, ("Ranger",), ("Ranger",)), foe(2, 3), foe(1, 2))
        hit(f, 0, 1)
        hit(f, 0, 2)
        self.assertEqual([u.still for u in f.units[1:]], [True, False])

    def test_rogue_disarms_once_a_fight_and_a_legend_every_time(self):
        for free, second in ((), 12), (("Rogue",), 8):
            f = fight(you(1, 3, ("Rogue",), free), foe(2, 3), foe(1, 2))
            hit(f, 0, 1)
            hit(f, 0, 1)
            hit(f, 0, 2)
            self.assertEqual([u.pow for u in f.units[1:]], [8, second])
            self.assertEqual(f.units[1].k, "fists")

    def test_sage_spreads_half_the_hit_and_the_whole_trick(self):
        for free, others in ((), [25, 30]), (("Sage",), [25, 25]):
            f = fight(you(1, 3, ("Mage", "Sage"), free, k="magic"), foe(3, 3), foe(3, 2, hp=30), foe(3, 4, hp=30), foe(6, 3))
            hit(f)
            self.assertEqual([u.hp for u in f.units[1:]], [20, *others, 30])
            self.assertEqual(f.units[2].ember, 2)
        f = fight(you(1, 3, ("Hexer", "Sage"), k="magic"), foe(3, 3), foe(3, 2))
        f.do_trick(f.units[0], ("cracked", 1))
        self.assertTrue(all("cracked" in u.tr for u in f.units[1:]))

    def test_druid_drains(self):
        for free, hp in ((), 15), (("Druid",), 20):
            f = fight(you(1, 3, ("Druid",), free, k="magic"), foe(3, 3))
            f.units[0].hp = 10
            hit(f)
            self.assertEqual(f.units[0].hp, hp)
        f = fight(you(1, 3, ("Druid",), ("Druid",), k="magic"), foe(3, 3))
        hit(f)
        self.assertEqual(f.units[0].hp, 40)

    def test_mage_knight(self):
        f = fight(you(1, 3, ("Mage Knight",), k="magic"), foe(3, 3))
        self.assertEqual(hit(f), 10)
        self.assertEqual(len(f.units[1].tr), 1)
        f = fight(you(1, 3, ("Mage Knight",), ("Mage Knight",), k="magic"), foe(3, 3))
        f.units[1].tr = {"cracked": 1}
        self.assertEqual(hit(f), 15 + 14, "two more troubles at once undo a cracked rival")
        f.undo = 0
        f.units[0].stormed, f.units[1].hp, f.units[1].tr = False, 30, {}
        hit(f)
        self.assertEqual(len(f.units[1].tr), 2)

    def test_bishop(self):
        f = fight(you(1, 3, ("Surgeon", "Bishop"), k="magic"), foe(6, 3), you(1, 5), you(2, 2), you(1, 6))
        for u in f.units[2:]:
            u.hp = 10
        f.act(f.units[0], (0, 1, 3, f.units[2]))
        self.assertEqual([u.hp for u in f.units[2:]], [20, 20, 10])
        f = fight(you(1, 3, ("Surgeon", "Bishop"), k="magic"), foe(3, 3, hp=1), you(1, 5), you(1, 6), foe(6, 6))
        for u in (f.units[0], *f.units[2:4]):
            u.hp = 10
        hit(f)
        self.assertEqual([f.units[i].hp for i in (0, 2, 3)], [15, 15, 10])

    def test_bishop_legend_gets_one_teammate_up(self):
        f = fight(you(1, 3, ("Surgeon", "Bishop"), ("Bishop",), k="magic"), foe(6, 3, skl=30), you(5, 3, hp=1), you(5, 4, hp=1))
        for b in (2, 3):
            f.act(f.units[1], (0, 6, b + 1, f.units[b]))
        self.assertEqual(f.dead, 2)
        up = f.units[2]
        f.act(f.units[0], (0, 3, 3, up))
        self.assertEqual((up.hp, f.dead, f.dead + f.saved), (1, 1, 1))
        self.assertNotIn(f.units[3], f.options(f.units[0]))

    def test_valkyrie_encourages_one_teammate_beside_them(self):
        f = fight(you(1, 3, ("Surgeon", "Valkyrie"), k="magic"), foe(6, 3), you(1, 4), you(1, 2, pw=9), you(1, 6, pw=20))
        f.banner = 0  # the older rule
        f.act(f.units[0], (0, 1, 3, None))
        self.assertEqual([f.full(u, f.units[1]) for u in f.units[2:]], [11, 7, 18], "whatever they do, for the harder hitter in reach")
        f.side(True)
        self.assertEqual(f.full(f.units[2], f.units[1]), 8, "gone after the turn")
        f = fight(you(1, 3, ("Surgeon", "Valkyrie"), ("Valkyrie",), k="magic"), foe(6, 3), you(6, 5, hp=30))
        f.banner = 0
        f.units[2].hp = 9
        self.assertIn(f.units[2], f.options(f.units[0]))
        f.act(f.units[0], (0, 1, 3, None))
        self.assertEqual(f.units[2].boost, 3)

    def test_necromancer(self):
        f = fight(you(4, 3, ("Necromancer",), k="magic", mv=0), foe(5, 3), foe(5, 4), foe(1, 1, hp=99))
        for u in f.units[1:3]:
            u.hp = 0
        f.act(f.units[0], (0, 4, 3, f.units[1]))
        up = f.units[1]
        self.assertEqual((up.hp, up.foe, up.gone), (15, False, True))
        self.assertEqual(len(f.live(True)), 1)
        up.hp = 1
        f.units[3].x, f.units[3].y, f.units[3].skl = 6, 3, 30
        f.act(f.units[3], (0, 6, 3, up))
        self.assertLessEqual(up.hp, 0)
        self.assertEqual((f.dead, f.saved), (0, 0), "nobody mourns the raised")
        self.assertTrue(all(b is None or b.hp > 0 for b in f.options(f.units[0])), "once a fight")

    def test_necromancer_legend_raises_one_at_a_time(self):
        f = fight(you(4, 3, ("Necromancer",), ("Necromancer",), k="magic", mv=0), foe(5, 3), foe(5, 4), foe(1, 1, hp=99))
        dead = f.units[1:3]
        for u in dead:
            u.hp = 0
        raising = lambda: any(b is not None and b.hp <= 0 for b in f.options(f.units[0]))
        f.act(f.units[0], (0, 4, 3, dead[0]))
        self.assertFalse(raising())
        dead[0].hp = 0
        self.assertTrue(raising())


class Edges(unittest.TestCase):
    """Where each rule stops. All of these were rules that could be broken without another test noticing."""

    def test_hitting_back_earns_none_of_the_bonuses_of_your_turn(self):
        everything = ("Crusher", "Hero", "Warrior", "Great Knight")
        f = fight(you(1, 3, everything, ("Warrior", "Great Knight"), hp=99), foe(2, 3, hp=60), foe(3, 3), foe(1, 2), you(6, 6))
        for u in f.units[1:]:
            u.mv = 0
        f.side(True)
        self.assertEqual((f.units[1].hp, f.units[2].hp, f.units[3].hp, f.roar), (60 - 8 - 6, 30, 30, 3))

    def test_a_charge_reaches_two_tiles_past_its_target(self):
        f = fight(you(1, 3, ("Great Knight",), ("Great Knight",)), foe(2, 3), foe(3, 3), foe(4, 3), foe(5, 3))
        hit(f)
        self.assertEqual([u.hp for u in f.units[1:]], [22, 22, 22, 30])

    def test_raising_and_reviving_have_a_reach(self):
        for x, near in ((5, True), (6, False)):
            f = fight(you(2, 3, ("Necromancer",), k="magic", mv=0), foe(x, 3), foe(7, 5))
            f.units[1].hp = 0
            self.assertEqual(f.units[1] in f.options(f.units[0]), near)
        for x, near in ((4, True), (5, False)):
            f = fight(you(2, 3, ("Bishop",), ("Bishop",), k="magic", mv=0), foe(7, 5), you(x, 3))
            f.units[2].hp = 0
            self.assertEqual(f.units[2] in f.options(f.units[0]), near)

    def test_nobody_gets_up_where_someone_stands(self):
        f = fight(you(2, 3, ("Necromancer",), k="magic", mv=0), foe(4, 3), foe(4, 3))
        f.units[1].hp = 0
        self.assertNotIn(f.units[1], f.options(f.units[0]))

    def test_healing_has_a_reach(self):
        for can, x, near in ((("Surgeon",), 3, True), (("Surgeon",), 4, False), (("Surgeon", "Bishop"), 4, True), (("Surgeon", "Bishop"), 5, False)):
            f = fight(you(2, 3, can, k="magic", mv=0), foe(7, 5), you(x, 3))
            f.units[2].hp = 5
            self.assertEqual(f.units[2] in f.options(f.units[0]), near, (can, x))

    def test_fire_burns_twice_and_a_rangers_hold_lasts_once(self):
        f = fight(you(1, 3, ("Ranger",), ("Ranger",), mv=0), foe(6, 3, mv=0))
        f.element(f.units[1], "fire")
        for hp in (25, 20, 20):
            f.side(True)
            self.assertEqual(f.units[1].hp, hp)
        f.touch(*f.units)
        f.side(True)
        self.assertFalse(f.units[1].still)

    def test_draining_stops_at_what_the_rival_had_left(self):
        f = fight(you(1, 3, ("Druid",), ("Druid",), k="magic"), foe(3, 3, hp=4), foe(7, 5))
        f.units[0].hp = 10
        hit(f)
        self.assertEqual(f.units[0].hp, 14)
        f = fight(you(1, 3, ("Druid", "Sage"), ("Druid",), k="magic"), foe(3, 3), foe(3, 2, hp=3), foe(7, 5))
        f.units[0].hp = 10
        hit(f)
        self.assertEqual(f.units[0].hp, 23)

    def test_the_sage_reaches_the_weakest_neighbor(self):
        f = fight(you(1, 3, ("Sage",), k="magic"), foe(3, 3), foe(3, 2), foe(3, 4, hp=20))
        hit(f)
        self.assertEqual([u.hp for u in f.units[1:]], [20, 30, 15])

    def test_a_general_beside_a_shield_counts_as_the_general(self):
        f = fight(you(1, 3), foe(6, 3), you(1, 4, ("Shield",)), you(1, 2, ("Shield", "General")))
        self.assertEqual(f.full(f.units[1], f.units[0]), 7)

    def test_the_roar_stops_at_ten_and_a_level_nine_team_meets_the_last_circuit(self):
        f = fight(you(1, 3, ("Hero",)), foe(2, 3, hp=1), foe(6, 6), roar=9)
        hit(f)
        self.assertEqual(f.roar, 10)
        legend = classes.build("Blade", "Hero", "Assassin", "Hero")
        self.assertEqual(classes.fight_of(3, (legend,), 1).units[1].max, classes.matchup(3, (legend,), 8, 1)[1][1])
        self.assertEqual({sum(u[6] for u in classes.matchup(i, (legend, None, None, None), 8, 1)) for i in range(20)}, {4, 5})


class Fixes(unittest.TestCase):
    """Rules that can be switched to try others. All but the longer enchantment are the library's now."""

    def test_warrior_and_general(self):
        f = fight(you(1, 3, ("Warrior", "General")), foe(2, 3), foe(1, 2), you(1, 4, ("Shield",)))
        self.assertEqual((f.full(f.units[0], f.units[1]), f.full(f.units[1], f.units[0])), (14, 6))
        f.swarm, f.sturdy = 2, 0
        self.assertEqual((f.full(f.units[0], f.units[1]), f.full(f.units[1], f.units[0])), (12, 8))

    def test_paladin_rides_all_the_way_again(self):
        for long in (False, True):
            f = fight(you(1, 3, ("Paladin",)), foe(5, 3, hp=60, mv=3))
            f.long_ride = long
            f.act(f.units[0], (0, 4, 3, f.units[1]))
            u = f.units[0]
            self.assertEqual(abs(u.x - 5) + abs(u.y - 3) > 4, long, "out of the rival's reach")

    def test_one_storm_a_turn(self):
        f = fight(you(1, 3, ("Mage Knight",), ("Mage Knight",), k="magic"), foe(3, 3, hp=99), foe(2, 5, hp=99))
        f.one_storm, f.undo = True, 0
        hit(f, 0, 1)
        for carry, later in (("first", 0), ("all", 1)):
            f.carry, f.units[1].tr, f.units[2].tr = carry, {}, {}
            hit(f, 0, 1)
            self.assertEqual(len(f.units[1].tr), later)
        f.side(True)
        self.assertFalse(f.units[0].stormed)

    def test_storm_of_two(self):
        for other, carried in (((3, 5), "spark"), ((6, 3), "frost")):
            f = fight(you(1, 3, ("Mage Knight",), ("Mage Knight",), k="magic"), foe(3, 3, hp=99), foe(*other, hp=99))
            f.storm, f.undo, seen = 2, 0, []
            f.element = lambda b, kind: seen.append(kind)
            hit(f, 0, 1)
            self.assertEqual(seen, ["fire", carried])

    def test_which_hits_of_a_mage_knight_carry(self):
        for carry, kinds in (("all", ["fire"] * 3), ("first", ["fire"]), ("fresh", ["fire", "frost", "fire"])):
            f, seen = fight(you(1, 3, ("Mage Knight",), k="magic"), foe(2, 3, hp=99)), []
            f.carry, f.element = carry, lambda b, kind: seen.append(kind)
            for _ in range(3):
                hit(f)
            self.assertEqual(seen, kinds, carry)
            f.side(True)
            seen.clear()
            hit(f)
            self.assertEqual(len(seen), 1, "again next turn")

    def test_a_lent_mage_knight_carries_once_each(self):
        f, seen = fight(you(1, 3, ("Mage Knight",), k="magic"), foe(3, 3, hp=99), you(2, 3), you(3, 2)), []
        f.shared, f.carry, f.element = frozenset({"Mage Knight"}), "first", lambda b, kind: seen.append(kind)
        for place in (0, 2, 2):
            hit(f, place, 1)
        self.assertEqual(len(seen), 2)

    def test_valkyrie_always_lifts_those_beside_them(self):
        f = fight(you(1, 3, ("Valkyrie",)), foe(6, 3), you(1, 4), you(1, 2), you(1, 6))
        f.banner = 3
        self.assertEqual([f.full(u, f.units[1]) for u in f.units[2:]], [11, 11, 8], "without acting first")
        self.assertEqual(f.full(f.units[0], f.units[1]), 8, "not themselves")
        f.act(f.units[0], (0, 1, 3, None))
        self.assertEqual(f.full(f.units[2], f.units[1]), 11, "and no more after acting")
        f.units[0].free = frozenset({"Valkyrie"})
        self.assertEqual(f.full(f.units[4], f.units[1]), 11)

    def test_lent_valkyrie(self):
        f = fight(you(1, 3, ("Valkyrie",)), foe(6, 3), you(2, 4), you(2, 5), you(1, 6))
        f.banner, f.shared = 3, frozenset({"Valkyrie"})
        self.assertEqual([f.full(u, f.units[1]) for u in (f.units[2], f.units[3], f.units[4])], [8, 11, 8], "diagonal to the Lord, beside one who borrows it, beside nobody")

    def test_longer_enchantment(self):
        f = fight(you(1, 3, ("Enchanter",), k="magic"), foe(6, 3), you(1, 4))
        f.charges = 3
        f.do_trick(f.units[0], ("fire", 2))
        self.assertEqual(f.units[2].left, 3)


class SupportLord(unittest.TestCase):
    """The Lord stands at 3, 3 and is always the first unit. HOUSES.md, the Banner."""

    def led(self, power, *others, **lord):
        f = fight(you(3, 3, (power,), hp=99, **lord), *others)
        f.shared = frozenset((power,))
        return f

    def test_the_square_has_corners_and_moves_with_the_blow(self):
        for x, y, more in ((4, 4, 3), (3, 4, 3), (5, 3, 0), (4, 5, 0)):
            f = self.led("Warrior", you(x, y), foe(x + 1, y))
            self.assertEqual(f.full(f.units[1], f.units[2]), 8 + more, (x, y))
        f = self.led("Warrior", you(1, 5), foe(5, 4))
        self.assertEqual(f.forecast(f.units[1], 4, 4, f.units[2])[0], 11, "counted from where they will stand")
        f.units[0].hp = 0
        self.assertEqual(f.forecast(f.units[1], 4, 4, f.units[2])[0], 8, "gone with the Lord")

    def test_the_general_is_covered_back(self):
        f = self.led("General", you(3, 4), foe(4, 3))
        self.assertEqual([f.full(f.units[2], u) for u in f.units[:2]], [5, 5], "3 less from each other, 2 less from themselves")

    def test_one_extra_go_a_turn_for_the_whole_team(self):
        f = self.led("Assassin", you(3, 4), foe(4, 3, hp=1), foe(4, 4, hp=1), foe(7, 5))
        hit(f, 1, 3)
        self.assertFalse(f.units[1].gone)
        hit(f, 0, 2)
        self.assertTrue(f.units[0].gone)
        f.side(True)
        self.assertFalse(f.team_went)

    def test_each_teammate_raises_one_but_one_stands_at_a_time(self):
        f = self.led("Necromancer", you(2, 3, mv=0), you(3, 2, mv=0), foe(4, 4), foe(4, 5), foe(7, 5), mv=0)
        dead = f.units[3:5]
        for u in dead:
            u.hp = 0
        raising = lambda u: any(b is not None and b.hp <= 0 for b in f.options(u))
        self.assertEqual([raising(u) for u in f.units[:3]], [True] * 3)
        f.act(f.units[1], (0, 2, 3, dead[0]))
        self.assertEqual([raising(u) for u in f.units[:3]], [False] * 3)
        dead[0].hp = 0
        self.assertEqual([raising(u) for u in f.units[:3]], [True, False, True])
        f.units[2].y = 1
        self.assertFalse(raising(f.units[2]), "too far from the Lord")

    def test_rogue_sniper_wyvern_and_surgeon_as_lent(self):
        f = self.led("Rogue", you(3, 4), foe(4, 3), foe(4, 4))
        hit(f, 0, 2)
        hit(f, 1, 3)
        self.assertEqual([u.k for u in f.units[2:]], ["fists"] * 2)
        f = self.led("Sniper", you(4, 3, mv=0), foe(6, 3), foe(7, 5), k="bow")
        self.assertIn(f.units[2], f.options(f.units[1]))
        self.assertNotIn(f.units[3], f.options(f.units[1]))
        f.units[0].x = 1
        self.assertNotIn(f.units[2], f.options(f.units[1]))
        wall = [foe(2, y) for y in range(7)]
        f = self.led("Wyvern Lord", you(1, 3), *wall)
        reach = f.reach(f.units[1])
        self.assertIn((3, 4), reach)
        self.assertNotIn((5, 3), reach)
        f = self.led("Surgeon", you(3, 4, mv=0), you(3, 5), foe(7, 5))
        f.units[2].hp = 10
        self.assertIn(f.units[2], f.options(f.units[1]))
        f.act(f.units[1], (0, 3, 4, f.units[2]))
        self.assertEqual(f.units[2].hp, 15)

    def test_a_shared_trick_and_trick_or_attack(self):
        f = self.led("Hexer", you(4, 3), foe(5, 3), foe(7, 5))
        self.assertTrue(f.tricks(f.units[1], 4, 3, f.units[2]))
        self.assertFalse(f.tricks(f.units[1], 5, 5, f.units[2]))
        f.either = True
        self.assertEqual(hit(f, 1, 2, ("cracked", 2)), 0)
        self.assertIn("cracked", f.units[2].tr)
        self.assertEqual(hit(f, 1, 2, None), 13)


class Steps(unittest.TestCase):
    def test_what_a_step_added_can_be_left_out(self):
        import random
        who = classes.build("Blade", "Swordmaster", "Assassin", "Assassin")
        self.assertEqual(classes.recruit(random.Random(1), who, without="legend")[-2:], (who[1:4], ()))
        self.assertEqual(classes.recruit(random.Random(1), classes.build("Blade", "Hero", "Assassin"), without="second")[-2:], (("Blade", "Hero"), ()))

    def test_ordinary_gladiators_and_the_warlord(self):
        who = classes.build("Blade")
        self.assertEqual(sum(u[6] for u in classes.matchup(2, (who,), 1, 1, ordinary=3)), 3)
        plain, lord = (classes.matchup(2, (who, None), 1, 1, bonus=b)[0] for b in (False, True))
        self.assertEqual([b - a for a, b in zip(plain[1:5], lord[1:5])], [6, 4, 2, 0])


    def test_rivals_resist_magic_in_proportion(self):
        for ward in (0.4, 1):
            rivals = [u for i in range(9) for u in classes.matchup(i, (classes.build("Mage"),), 6, 1, ward=ward) if u[6]]
            self.assertEqual({u[10] - round(u[3] * (1.5 if u[0] == "magic" else ward)) for u in rivals}, {0})


class Library(unittest.TestCase):
    def test_every_fighter_has_the_librarys_stats_and_powers(self):
        import random
        self.assertEqual([len(classes.everyone(n)) for n in classes.LEVELS], [10, 30, 60, 120])
        u = classes.recruit(random.Random(1), classes.build("Blade", "Swordmaster", "Assassin", "Assassin"))
        stats = classes.BUILDS["Blade", "Swordmaster", "Assassin"]["level9"]
        self.assertAlmostEqual(u[2], stats["pow"] + 5, delta=1)
        self.assertEqual((u[0], u[3], u[4], *u[-2:]), ("sword", stats["def"], stats["skl"], ("Blade", "Swordmaster", "Assassin"), ("Assassin",)))
        bare = classes.recruit(random.Random(1), classes.build("Blade", "Swordmaster"), False)
        self.assertEqual(bare[-2:], ((), ()))

    def test_changing_one_fighter_changes_nothing_else(self):
        teams = [classes.matchup(5, (classes.build(s), None, None, None), 1, 1) for s in ("Blade", "Hexer")]
        self.assertNotEqual(teams[0][0], teams[1][0])
        self.assertEqual(teams[0][1:], teams[1][1:])


if __name__ == "__main__":
    unittest.main()
