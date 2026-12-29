"""What a fight's result says beyond who won: see record.py."""

import unittest

import classes
import encore
import fight
import pasts
import tricks
import warlord
from fight import Crits, Fight, Mechanic
from tricks import at


def you(k="sword", x=1, y=1, hp=30, pw=15, move=4):
    return (k, hp, pw, 5, 5, move, False, x, y)


def rival(k="sword", x=2, y=1, hp=30, pw=15, move=0):
    return (k, hp, pw, 5, 5, move, True, x, y)


def solid(f):
    """Every hit lands solid and nobody crits by luck."""
    f.rnd = type("Dice", (), {"random": lambda _: 0.0})()
    return f


class Results(unittest.TestCase):
    def test_a_clean_win_loses_nobody_and_health_left_is_a_percentage(self):
        q = solid(Fight([you(), rival(hp=10)], Mechanic(), 1)).play()
        self.assertEqual((q["clean"], q["health"], q["fell"]), (1, 100, []))
        q = solid(Fight([you(hp=40), rival(hp=20, move=0)], Mechanic(), 1)).play()  # hit back for 10, then attacked for 10
        self.assertEqual((q["win"], q["clean"], q["health"]), (True, 1, 50))

    def test_a_win_that_loses_someone_is_not_clean_and_says_who_and_when(self):
        team = [you(hp=90, x=1), you("bow", x=2, y=2, hp=5, move=0), rival("axe", x=2, y=1, hp=30, move=0)]
        q = solid(Fight(team, Mechanic(), 1)).play()
        self.assertEqual(q["fell"], [{"place": 1, "weapon": "bow", "turn": 1}])
        self.assertEqual((q["win"], q["clean"], q["lost"]), (True, 0, 1))

    def test_health_above_full_counts_as_full(self):
        f = Fight([you(), you(x=1, y=3), rival()], Mechanic(), 1)
        f.units[0].hp, f.units[1].hp = 45, 15  # a legend can drain past full health
        self.assertEqual(f.record.results(f)["health"], 75)

    def test_a_lost_fight_is_never_clean(self):
        q = Fight([you(move=0), rival(x=6, y=5)], Mechanic(), 1).play()
        self.assertEqual((q["win"], q["clean"], q["health"]), (False, 0, 100))

    def test_damage_counts_only_health_that_was_there(self):
        q = solid(Fight([you(), rival(hp=7)], Mechanic(), 1)).play()
        self.assertEqual(q["team"], [{"weapon": "sword", "damage": 7, "downs": 1}])

    def test_a_hit_back_counts_for_whoever_gave_it(self):
        f = solid(Fight([you(hp=90), rival(hp=30)], Mechanic(), 1))
        f.go(f.units[1], (0, 2, 1, f.units[0]))
        self.assertEqual(f.record.results(f)["team"][0]["damage"], 10)
        self.assertEqual(f.record.results(f)["moves"], {"hit back": 1})

    def test_moves_used(self):
        f = solid(Fight([you(hp=90), rival(hp=200)], encore.Encore(crits=Crits()), 1))
        f.units[1].off = True
        f.go(f.units[0], (0, 1, 1, f.units[1]))
        self.assertEqual(f.record.results(f)["moves"], {"attack": 1, "sure crit": 1})
        f.roar = 3
        f.mechanic.after_side(f, False)
        self.assertEqual(f.record.results(f)["moves"]["encore"], 1)
        f.go(f.units[0], (0, 1, 1, None))
        self.assertEqual(f.record.results(f)["moves"]["brace"], 1)


class ClassFights(unittest.TestCase):
    def fight(self, can, *foes):
        return solid(classes.ClassFight([(*you(x=1, y=3), 5, 0, can, can), *foes], Mechanic(), 1))

    def test_a_paladins_second_attack_is_counted(self):
        f = self.fight(("Paladin",), rival(x=4, y=3, hp=60), rival(x=4, y=5, hp=60))
        f.units[0].mv = 6
        f.go(f.units[0], (0, 3, 3, f.units[1]))
        q = f.record.results(f)
        self.assertEqual(q["moves"], {"attack": 1, "ride on": 1})
        self.assertEqual(q["team"][0]["damage"], sum(u.max - u.hp for u in f.units[1:]))

    def test_a_trick_is_counted(self):
        f = self.fight(("Enchanter",), rival(x=2, y=3, hp=60))
        f.go(f.units[0], (0, 1, 3, None), ("fire", 0))
        self.assertEqual(f.record.results(f)["moves"], {"fire": 1, "brace": 1})

    def test_a_trick_instead_of_an_attack_is_no_attack(self):
        f = self.fight(("Hexer",), rival(x=2, y=3, hp=60))
        f.go(f.units[0], (0, 1, 3, f.units[1]), ("cracked", 1))
        self.assertEqual(f.record.results(f)["moves"], {"cracked": 1, "brace": 1})
        self.assertEqual(f.units[1].hp, 60)

    def test_a_hit_back_downs_someone_spikes_had_hurt(self):
        f = self.fight((), rival(x=5, y=3, hp=19, move=4))
        f.traps = ((3, 3, "spikes", 0),)
        f.go(f.units[1], (0, 2, 3, f.units[0]))
        q = f.record.results(f)
        self.assertEqual((q["team"][0]["damage"], q["team"][0]["downs"], q["other damage"]), (10, 1, 9))

    def test_what_a_hit_back_spreads_is_the_hitters(self):
        f = self.fight(("Sage",), rival(x=2, y=3, hp=60), rival(x=3, y=3, hp=60))
        f.go(f.units[1], (0, 2, 3, f.units[0]))
        q = f.record.results(f)
        self.assertLess(f.units[2].hp, 60)
        self.assertEqual((q["team"][0]["damage"], q["other damage"]), (sum(u.max - u.hp for u in f.units[1:]), 0))

    def test_every_point_is_counted_once(self):
        for seed in range(24):
            f = classes.fight_of(seed, (None,) * 4, 1.3, bout=(1, 3, 6, 8)[seed % 4], planner=False)
            began = [u for u in f.units if u.foe]
            q = f.play()
            if all(u.foe for u in began):  # nobody raised one of them
                self.assertEqual(sum(p["damage"] for p in q["team"]) + q["other damage"], sum(u.max - max(0, u.hp) for u in began), seed)
                self.assertLessEqual(sum(p["downs"] for p in q["team"]), len(began))


class WholeFights(unittest.TestCase):
    def fights(self):
        for seed in range(12):
            yield Fight(fight.random_matchup(seed), encore.Encore(crits=Crits()), seed, seed == 0)
            bout = (1, 3, 6, 8)[seed % 4]
            units = warlord.matchup(seed, bout, 4, warlord.PROPOSED, mates=("lance", "axe"))
            yield pasts.PastFight(units, warlord.Rules(), seed, seed == 0, {"Soldier": 3, "Sailor": 3, "Priest": 3})

    def test_every_point_and_every_down_is_someones(self):
        """These fights have no damage that isn't a blow or its leftovers, so the sums must match the rivals' health."""
        for f in self.fights():
            q = f.play()
            foes = [u for u in f.units if u.foe]
            self.assertEqual(sum(p["damage"] for p in q["team"]), sum(u.max - max(0, u.hp) for u in foes))
            self.assertEqual(sum(p["downs"] for p in q["team"]), sum(u.hp <= 0 for u in foes))
            self.assertEqual(q["other damage"], 0)
            self.assertGreaterEqual(len(q["fell"]), sum(u.hp <= 0 for u in f.units if not u.foe))

    def test_recording_changes_nothing(self):
        for f in self.fights():
            g = f.copy()
            g.rnd, g.plan_rnd = [type(r)() for r in (f.rnd, f.plan_rnd)]
            g.rnd.setstate(f.rnd.getstate())
            g.plan_rnd.setstate(f.plan_rnd.getstate())
            self.assertIsNone(g.record, "a copy, as the planner uses, keeps no record")
            seen, bare = f.play(), g.play()
            self.assertEqual({k: seen[k] for k in bare}, bare)


class DirtyTricks(unittest.TestCase):
    def test_the_same_facts(self):
        for seed in range(6):
            units = tricks.matchup(seed, ("bruiser", *tricks.KIT), 1)
            q = tricks.play(units, tricks.Rules(), seed, 40)
            self.assertEqual(q["clean"], int(q["win"] and not q["lost"]))
            self.assertTrue(0 <= q["health"] <= 100)
            self.assertEqual([p["weapon"] for p in q["team"]], ["bruiser", *tricks.KIT])
            self.assertEqual(sum(q["moves"].values()), len(q["used"]))
            if q["win"]:
                self.assertEqual(sum(p["damage"] for p in q["team"]), sum(u.max for u in units if u.foe), "not what was prevented")
                self.assertEqual(sum(p["downs"] for p in q["team"]), 4)

    def test_who_fell_and_when(self):
        s = tricks.State([tricks.Unit("plain", 5, 10, 4, at(2, 2), False), tricks.Unit("lance", 24, 10, 4, at(3, 2), True)], tricks.Rules())
        tricks.rivals(s)
        self.assertEqual(s.fell, [{"place": 0, "weapon": "plain", "turn": 1}])


if __name__ == "__main__":
    unittest.main()
