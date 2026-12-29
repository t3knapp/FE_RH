"""The Chants, by the rules in docs/arena/CHANTS.md."""

import unittest

import chants
import runs
from fight import Crits
from runs import Fighter


class Still:
    """Dice that always say the same: low is a solid hit and a lucky crit."""

    def __init__(self, die):
        self.die = die

    def random(self):
        return self.die


def fight(*owned, roar=6, yours=((1, 1),), rivals=((2, 1),), hp=90, luck=False):
    f = chants.battle([Fighter(i) for i in range(len(yours))], 4, runs.CASES["thinks ahead"], 1, 3, owned)
    f.units = f.units[: len(yours)] + [u for u in f.units if u.foe][: len(rivals)]
    for u, (x, y) in zip(f.units, (*yours, *rivals)):
        u.x, u.y, u.k, u.pow, u.df, u.res, u.hp, u.max, u.spd, u.mv, u.skl = x, y, "sword", 20, 0, 0, hp, 90, 0, 0, 0
        if not u.foe:
            u.can = u.free = frozenset()
    f.mine, f.roar, f.crits = len(yours), roar, Crits(luck=luck)
    f.rnd = Still(0)
    return f


def names(f):
    return {name for name, *_ in f.offers()}


class Bought(unittest.TestCase):
    """The new moves and the changed prices."""

    def test_nothing_new_without_a_chant_and_an_encore_costs_three(self):
        f = fight(yours=((1, 1), (1, 2)))
        self.assertEqual({(name, cost) for name, cost, *_ in f.offers()}, {("encore", 3)})

    def test_an_encore_always_needs_four(self):
        for owned in ((), ("Stagehands",), ("Headliner",)):
            self.assertNotIn("encore", names(fight(*owned, roar=3)))
            self.assertIn("encore", names(fight(*owned, roar=4)))

    def test_one_of_each_a_turn(self):
        f = fight("Shields Up", "Boo", "Switch", yours=((1, 1), (1, 2)), roar=10)
        for name in ("encore", "Shields Up", "Boo", "Switch"):
            f.pay(next(o for o in f.offers() if o[0] == name))
            self.assertNotIn(name, names(f))
        f.side(True)
        f.roar = 10
        self.assertEqual(names(f), {"encore", "Shields Up", "Boo", "Switch"})

    def test_shields_up_braces_someone_for_one(self):
        f = fight("Shields Up", roar=1)
        offer, = f.offers()
        f.pay(offer)
        self.assertEqual((f.units[0].br, f.roar), (True, 0))
        self.assertEqual(f.offers(), [], "already braced")

    def test_boo_halves_one_rival_for_their_next_turn_and_never_twice(self):
        for braced, blinded in ((False, False), (True, False), (False, True)):
            f = fight("Boo", roar=2, luck=False)
            you, foe = f.units
            f.pay(f.offers()[0])
            you.br = braced
            foe.tr = {"blinded": 2} if blinded else {}
            self.assertEqual(f.forecast(foe, foe.x, foe.y, you)[0], 10)
            self.assertEqual(f.roar, 0)
        f.side(True)
        foe.tr = {}
        self.assertEqual(f.forecast(foe, foe.x, foe.y, you)[0], 20, "only that turn")

    def test_switch_trades_two_neighbors_for_one(self):
        f = fight("Switch", roar=1, yours=((1, 1), (1, 2), (1, 4)))
        offer, = f.offers()
        f.pay(offer)
        self.assertEqual([(u.x, u.y) for u in f.units[:3]], [(1, 2), (1, 1), (1, 4)])
        self.assertEqual(f.roar, 0)

    def test_stagehands_only_for_moves_and_tricks(self):
        costs = {(move[1][3] is not None, cost) for name, cost, *move in fight("Stagehands").offers()}
        self.assertEqual(costs, {(True, 3), (False, 2)})

    def test_headliner(self):
        f = fight("Headliner", yours=((1, 1), (1, 2)), rivals=((2, 1), (2, 2)))
        self.assertEqual({(who, cost) for name, cost, who, *_ in f.offers()}, {(0, 2), (1, 4)})

    def test_the_biggest_discount_counts_and_they_never_add_up(self):
        f = fight("Headliner", "Stagehands", yours=((1, 1), (1, 2)))
        self.assertEqual({cost for name, cost, who, move, *_ in f.offers() if move[3] is None}, {2})

    def test_season_tickets_take_encores_away(self):
        self.assertEqual(names(fight("Season Tickets", roar=10)), set())


class Always(unittest.TestCase):
    def test_showstopper_triples_only_a_crit_you_paid_for(self):
        for owned, off, hurt in (((), True, 40), (("Showstopper",), True, 60), (("Showstopper",), False, 40)):
            f = fight(*owned, luck=True)
            you, foe = f.units
            you.skl = 20
            foe.off = off
            self.assertEqual(f.blow(you, foe, False)[0], hurt)

    def test_loyal_crowd_saves_at_four(self):
        for owned, roar, saved in (((), 4, 0), (("Loyal Crowd",), 4, 1), (("Loyal Crowd",), 3, 0)):
            f = fight(*owned, roar=roar, hp=5)
            f.blow(f.units[1], f.units[0], False)
            self.assertEqual(f.saved, saved)

    def test_trap_gallery_pays_one_more_for_the_first_trap_each_turn(self):
        for owned, attacked, roar in (((), True, 5), (("Trap Gallery",), True, 6), (("Trap Gallery",), False, 3)):
            f = fight(*owned, roar=3, yours=((1, 3),), rivals=((5, 3), (5, 2)))
            f.traps, f.attacked = ((4, 3, "spikes", 0), (4, 2, "spikes", 0)), attacked
            for u in f.units[1:]:
                u.mv = 1
                f.theirs = True
                f.march(u, (0, 4, u.y, None))
            self.assertEqual(f.roar, roar)

    def test_underdogs_pay_one_more_for_the_first_down_while_outnumbered(self):
        four = ((2, 1), (1, 2), (0, 1), (5, 5))
        for owned, rivals, roar in (((), four, 2), (("Underdogs",), four, 3), (("Underdogs",), four[:2], 3), (("Underdogs",), four[:1], 1)):
            f = fight(*owned, roar=0, rivals=rivals, hp=5)
            f.units[0].hp = 90
            for foe in f.units[1:3]:
                f.blow(f.units[0], foe, False)
            self.assertEqual(f.roar, roar, (owned, len(rivals)))
        f = fight("Underdogs", roar=0, rivals=four, hp=5)
        f.blow(f.units[0], f.units[1], True)
        self.assertEqual(f.roar, 0, "hitting back never pays")

    def test_scars_pay_once_a_fight_for_each_fighter_under_half(self):
        f = fight("Scars", roar=0, yours=((1, 1), (1, 2)), rivals=((2, 1),))
        a, b, foe = f.units
        foe.hp = 200
        f.blow(a, foe, False)
        self.assertEqual(f.roar, 0, "healthy")
        a.hp = b.hp = 44
        f.blow(a, foe, True)
        self.assertEqual(f.roar, 0, "hitting back is no attack")
        for u in (a, a, b):
            f.blow(u, foe, False)
        self.assertEqual(f.roar, 2)


class Planning(unittest.TestCase):
    def test_looking_ahead_changes_nothing(self):
        f = fight("Shields Up", "Boo", "Switch", "Scars", "Underdogs", yours=((1, 1), (1, 2)), roar=7)
        f.rnd = __import__("random").Random(1)
        was = [(u.x, u.y, u.hp, u.br) for u in f.units], f.roar, f.used, f.scarred, f.booed
        for offer in [None, *f.offers()]:
            f.after(offer, [1, 2])
        self.assertEqual(([(u.x, u.y, u.hp, u.br) for u in f.units], f.roar, f.used, f.scarred, f.booed), was)

    def test_owning_nothing_plays_like_the_run_simulator(self):
        team = [Fighter(i) for i in range(3)]
        case = runs.CASES["thinks ahead"]
        self.assertEqual(chants.battle(team, 3, case, 1.2, 5, ()).play(), runs.battle(team, 3, case, 1.2, 5).play())


class Fair(unittest.TestCase):
    """With and without must differ in the Chant alone, and the team that wants it must hold what it wants."""

    def test_the_stages_are_the_big_fight_of_each_circuit(self):
        self.assertEqual([chants.STAGES[p].fight for p in chants.PLACES], [3, 6, 9])

    def test_the_same_seed_is_the_same_fight_and_the_team_that_wants_it_has_the_class(self):
        for name, kind in chants.WANTS.items():
            for place in chants.PLACES:
                units = chants.matchup(5, place, kind, 1)
                self.assertEqual(units, chants.matchup(5, place, kind, 1), name)
        has = lambda kind, power: sum(power in u[11] for u in chants.matchup(5, 7, kind, 1) if not u[6])
        self.assertGreaterEqual(has("berserkers", "Berserker"), 3)
        self.assertGreaterEqual(has("trappers", "Trapper"), 2)

    def test_a_small_team_gets_the_warlords_bonus(self):
        lord = lambda kind: chants.matchup(5, 4, kind, 1)[0]
        self.assertGreater(lord("alone")[1], lord("pair")[1])
        self.assertGreater(lord("pair")[1], lord("anyone")[1])


class WholeRuns(unittest.TestCase):
    def test_a_chant_is_owned_from_fight_three_on(self):
        team, case = [Fighter(1), Fighter(2)], runs.CASES["thinks ahead"]
        own = chants.Own("Boo")
        self.assertEqual([set(own(team, fight, case, 1, 1, True).owned) for fight in (2, 3, 9)], [set(), {"Boo"}, {"Boo"}])

    def test_season_tickets_double_the_coins_for_roar(self):
        class Told:
            def __init__(self, **more):
                self.more = more

            def play(self):
                return {"win": True, "roar": 6, **self.more}

            def standing(self):
                return [1, 1, 1]

        coins = lambda **more: runs.play_run(1, "typical", (1, 1), battle=lambda *_: Told(**more))["coins"]
        self.assertEqual([coins(), coins(ticket=2)], [2 * (3 + 6), 2 * (3 + 12)])
        self.assertEqual([fight(*owned).result().get("ticket", 1) for owned in ((), ("Season Tickets",))], [1, 2])


if __name__ == "__main__":
    unittest.main()
