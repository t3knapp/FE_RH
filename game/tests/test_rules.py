"""The exchange of blows, in the real game: B80 to B87 and B90. Dice are set, rules never are."""

import unittest

from building import BuildTest
from fighting import Fight
from resting import item
from seeing import messages
from test_loot import IRON_LANCE, Loot

from game import symbol

SWORD_IRON, SWORD_STEEL, SWORD_KILLER = 0x01, 0x03, 0x0D
SWORD_BRAVE, LANCE_IRON, AXE_IRON, AXE_STEEL = 0x0B, 0x14, 0x1F, 0x20
BOW_IRON, FIRE, LIGHTNING, FLUX = 0x2D, 0x38, 0x3F, 0x45
RANKS = 0x28
EVERYONE = ("captain", "rival", "rival_brute", "rival_archer", "rival_blade")
PLAIN = {"power": 5, "skill": 5, "speed": 5, "defense": 2, "resistance": 0, "health": 40, "max_health": 40}


class Rules(unittest.TestCase):
    def duel(self, ours: int = SWORD_IRON, theirs: int = SWORD_IRON, **changes: dict[str, int]) -> Fight:
        """Kesh stands two steps from one rival with the same stats. Everyone else of theirs is gone."""
        fight = Fight.start("first")
        self.addCleanup(fight.close)
        fight.write(fight.place("gPasts") + 1, b"\0")  # Kesh and Wick would share two of them
        fight.remove(*(who for who in EVERYONE if who != "rival"))
        fight.stand("rival", (4, 7))
        fight.stand("kesh", (2, 7))
        for who, far in (("lord", (12, 2)), ("orsa", (12, 1)), ("wick", (13, 2))):
            fight.stand(who, far)
        for who, weapon in (("kesh", ours), ("rival", theirs)):
            fight.write(fight.unit_address(who) + RANKS, bytes([181] * 8))
            fight.carry(who, weapon)
            fight.set(who, **{**PLAIN, **changes.get(who, {})})
        return fight

    def attack(self, fight: Fight, *dice: str) -> None:
        fight.attack("kesh", (3, 7), "rival", *dice)

    def lost(self, fight: Fight, who: str) -> int:
        unit = fight.unit(who)
        return unit.max_health - unit.health


class Damage(Rules):
    def test_b80_power_plus_weapon_minus_defense(self) -> None:
        fight = self.duel()
        ours, theirs = fight.aim("kesh", (3, 7), "rival")
        self.assertEqual((ours.damage, theirs.damage), (5 + 5 - 2, 5 + 5 - 2))
        fight.strike("hit", "hit")
        self.assertEqual((self.lost(fight, "rival"), self.lost(fight, "kesh")), (8, 8))

    def test_b80_magic_goes_against_resistance(self) -> None:
        fight = self.duel(FIRE, rival={"defense": 9, "resistance": 1})
        self.assertEqual(fight.aim("kesh", (3, 7), "rival")[0].damage, 5 + 8 - 1)

    def test_b80_never_below_nothing(self) -> None:
        fight = self.duel(rival={"defense": 30})
        self.assertEqual(fight.aim("kesh", (3, 7), "rival")[0].damage, 0)
        fight.strike("hit", "miss")
        self.assertEqual(self.lost(fight, "rival"), 0)

    def test_b80_the_triangle_changes_the_aim_and_not_the_damage(self) -> None:
        fight = self.duel(SWORD_IRON, AXE_IRON)
        self.assertEqual(fight.aim("kesh", (3, 7), "rival")[0].damage, 8)


class Aim(Rules):
    def test_b81_the_chance_to_hit(self) -> None:
        fight = self.duel(kesh={"skill": 4, "speed": 6}, rival={"skill": 7, "speed": 3})
        ours, theirs = fight.aim("kesh", (3, 7), "rival")
        self.assertEqual((ours.hit, theirs.hit), (90 + 8 - 6, 90 + 14 - 12))

    def test_b81_a_heavy_weapon_slows_nobody(self) -> None:
        fight = self.duel(ours=AXE_STEEL, rival={"skill": 0})
        fight.write(fight.unit_address("kesh") + 0x1A, b"\xf8")  # as frail as can be
        self.assertEqual(fight.aim("kesh", (3, 7), "rival")[1].hit, 90 + 15 - 10)

    def test_b81_between_0_and_100(self) -> None:
        fight = self.duel(kesh={"skill": 30, "speed": 31}, rival={"skill": 0, "speed": 0})
        fight.carry("rival", AXE_STEEL)
        ours, theirs = fight.aim("kesh", (3, 7), "rival")
        self.assertEqual((ours.hit, theirs.hit), (100, 0))

    def test_b81_a_miss_does_nothing(self) -> None:
        fight = self.duel(SWORD_IRON, AXE_IRON, kesh={"skill": 0}, rival={"speed": 7})
        self.attack(fight, "miss", "miss")
        self.assertEqual((self.lost(fight, "rival"), self.lost(fight, "kesh")), (0, 0))
        self.assertEqual(fight.state("rival", "offBalance"), 0)

    def test_b81_nobody_misses_someone_off_balance_or_held(self) -> None:
        for trouble in ("offBalance", "held"):
            with self.subTest(trouble):
                fight = self.duel(kesh={"skill": 0}, rival={"speed": 31})
                self.assertEqual(fight.aim("kesh", (3, 7), "rival")[0].hit, 90 - 62)
                fight.press("B", 30)
                fight.press("B", 30)
                fight.press("B", 30)
                fight.press("B", 30)
                fight.set_state("rival", trouble)
                self.assertEqual(fight.aim("kesh", (3, 7), "rival")[0].hit, 100)


class Twice(Rules):
    def test_b82_four_faster_strikes_twice(self) -> None:
        for faster, strikes in ((3, 1), (4, 2)):
            with self.subTest(faster):
                fight = self.duel(kesh={"speed": 5 + faster})
                self.attack(fight, "hit", "miss", "hit")
                self.assertEqual(self.lost(fight, "rival"), 8 * strikes)

    def test_b82_only_the_attacker(self) -> None:
        fight = self.duel(rival={"speed": 20})
        self.attack(fight, "hit", "hit", "hit")
        self.assertEqual(self.lost(fight, "kesh"), 8)

    def test_brave_weapons_strike_twice_but_hit_back_once(self) -> None:
        fight = self.duel(SWORD_BRAVE, SWORD_BRAVE)
        damage = fight.aim("kesh", (3, 7), "rival")[0].damage
        fight.strike("hit", "hit", "hit")
        self.assertEqual((self.lost(fight, "rival"), self.lost(fight, "kesh")), (2 * damage, damage))


class HittingBack(Rules):
    def test_b83_once_during_the_other_sides_turn(self) -> None:
        fight = self.duel()
        self.attack(fight, "hit", "hit")
        self.assertEqual(self.lost(fight, "kesh"), 8)
        fight.stand("orsa", (5, 6))
        theirs = fight.aim("orsa", (4, 6), "rival")[1]
        self.assertFalse(theirs.strikes, "they have hit back already")
        fight.strike("miss", "hit")
        self.assertEqual(self.lost(fight, "orsa"), 0)
        fight.set("rival", power=0)
        fight.pass_turn("miss", "miss")
        self.assertTrue(fight.aim("orsa", (4, 6), "rival")[1].strikes, "a new turn, a new chance")

    def test_b83_a_miss_counts_too(self) -> None:
        fight = self.duel()
        self.attack(fight, "hit", "miss")
        fight.stand("orsa", (5, 6))
        self.assertFalse(fight.aim("orsa", (4, 6), "rival")[1].strikes)

    def test_b83_not_off_balance(self) -> None:
        fight = self.duel()
        fight.set_state("rival", "offBalance")
        self.assertFalse(fight.aim("kesh", (3, 7), "rival")[1].strikes)
        fight.strike("sure")
        self.assertEqual(self.lost(fight, "kesh"), 0)
        self.assertEqual(fight.unit("rival").items[0][0], SWORD_IRON, "and they keep their weapon")

    def test_b83_not_out_of_reach(self) -> None:
        fight = self.duel(theirs=BOW_IRON)
        self.assertFalse(fight.aim("kesh", (3, 7), "rival")[1].strikes)

    def test_a_forecast_leaves_nothing_behind(self) -> None:
        fight = self.duel(SWORD_IRON, AXE_IRON)
        fight.set_state("rival", "braced")
        fight.aim("kesh", (3, 7), "rival")
        self.assertEqual([fight.state("rival", s) for s in ("offBalance", "braced", "hasHitBack")], [0, 1, 0])


class Brace(Rules):
    def test_b84_halves_the_next_hit_rounded_up_and_keeps_your_balance(self) -> None:
        fight = self.duel(SWORD_IRON, AXE_IRON, kesh={"power": 6})
        fight.set_state("rival", "braced")
        self.assertEqual(fight.aim("kesh", (3, 7), "rival")[0].damage, 5)
        fight.strike("hit", "miss")
        self.assertEqual(self.lost(fight, "rival"), 5)
        self.assertEqual((fight.state("rival", "offBalance"), fight.state("rival", "braced")), (0, 0))

    def test_b84_only_the_next_hit(self) -> None:
        fight = self.duel(kesh={"speed": 9})
        fight.set_state("rival", "braced")
        self.attack(fight, "hit", "miss", "hit")
        self.assertEqual(self.lost(fight, "rival"), 4 + 8)

    def test_b84_a_miss_leaves_the_brace_up(self) -> None:
        fight = self.duel()
        fight.set_state("rival", "braced")
        self.attack(fight, "miss", "miss")
        self.assertEqual(fight.state("rival", "braced"), 1)

    def test_b84_a_critical_is_halved_too(self) -> None:
        fight = self.duel()
        fight.set_state("rival", "braced")
        self.attack(fight, "crit", "miss")
        self.assertEqual(self.lost(fight, "rival"), 8)

    def test_b84_a_fighter_braces_in_place_of_attacking(self) -> None:
        fight = self.duel(theirs=LANCE_IRON)
        fight.act("kesh", (3, 7), "Wait")
        self.assertEqual(fight.state("kesh", "braced"), 1)
        fight.pass_turn("hit", "miss")
        self.assertEqual(self.lost(fight, "kesh"), 5)  # power 5, an iron lance's 7, less 2, is 10
        self.assertEqual(fight.state("kesh", "offBalance"), 0)
        self.assertEqual(fight.state("kesh", "braced"), 0)

    def test_b84_it_lasts_until_your_next_turn(self) -> None:
        fight = self.duel()
        fight.act("lord", (12, 2), "Wait")
        fight.pass_turn("miss", "miss")
        self.assertEqual(fight.state("lord", "braced"), 0)

    def test_b84_attacking_is_not_bracing(self) -> None:
        fight = self.duel()
        self.attack(fight, "miss", "miss")
        self.assertEqual(fight.state("kesh", "braced"), 0)


class Shown(Rules):
    """The second strike has a line of its own when its numbers differ from the first."""

    def second(self, fight: Fight) -> tuple[int, ...]:
        return tuple(fight.read(fight.place("gSecondStrike"), 4))

    def test_b84_the_forecast_tells_the_second_strike_apart(self) -> None:
        fight = self.duel(kesh={"speed": 9})
        fight.set_state("rival", "braced")
        first = fight.aim("kesh", (3, 7), "rival")[0]
        self.assertEqual((first.damage, first.hit, first.crit), (4, 90, 5))
        self.assertEqual(self.second(fight), (2, 8, 90, 5))

    def test_b86_the_second_strike_is_an_ordinary_one(self) -> None:
        fight = self.duel(kesh={"speed": 12, "skill": 0}, rival={"speed": 8})
        fight.set_state("rival", "offBalance")
        first = fight.aim("kesh", (3, 7), "rival")[0]
        self.assertEqual((first.damage, first.hit, first.crit), (8, 100, 30))
        self.assertEqual(self.second(fight), (2, 8, 74, 0))


class Triangle(Rules):
    def test_b85_who_beats_whom(self) -> None:
        def aim(ours: int, theirs: int) -> int:
            fight = self.duel(ours, theirs, kesh={"skill": 0}, rival={"speed": 12})
            hit = fight.aim("kesh", (3, 7), "rival")[0].hit
            fight.close()
            return hit

        # Each beats the next, and the last beats the first
        for ring in ((SWORD_IRON, AXE_IRON, LANCE_IRON), (FIRE, LIGHTNING, FLUX)):
            for i, weapon in enumerate(ring):
                with self.subTest(weapon):
                    even, win, lose = (aim(weapon, ring[(i + step) % 3]) for step in (0, 1, 2))
                    self.assertEqual((win - even, lose - even), (15, -15))


class OffBalance(Rules):
    def test_b86_the_winning_weapon(self) -> None:
        for theirs, falls in ((AXE_IRON, 1), (SWORD_IRON, 0), (LANCE_IRON, 0)):
            with self.subTest(theirs):
                fight = self.duel(SWORD_IRON, theirs)
                self.attack(fight, "hit", "miss")
                self.assertEqual(fight.state("rival", "offBalance"), falls)

    def test_b86_between_two_enemies(self) -> None:
        for friend, falls in (((5, 7), 1), ((4, 6), 0)):
            with self.subTest(friend):
                fight = self.duel()
                fight.stand("wick", friend)
                self.attack(fight, "hit", "miss")
                self.assertEqual(fight.state("rival", "offBalance"), falls)

    def test_b86_between_them_from_afar(self) -> None:
        fight = self.duel(BOW_IRON)
        fight.stand("wick", (4, 6))
        fight.stand("orsa", (4, 8))
        fight.attack("kesh", (2, 7), "rival", "hit")
        self.assertEqual(fight.state("rival", "offBalance"), 1)

    def test_b86_where_you_came_from_does_not_count(self) -> None:
        """Kesh starts on one side and walks to the other. Kesh can't be on both."""
        fight = self.duel()
        fight.stand("kesh", (5, 7))
        fight.attack("kesh", (3, 7), "rival", "hit", "miss")
        self.assertEqual(fight.state("rival", "offBalance"), 0)

    def test_b86_it_starts_once_the_exchange_is_over(self) -> None:
        fight = self.duel(SWORD_IRON, AXE_IRON, kesh={"skill": 0, "speed": 16}, rival={"speed": 12})
        self.attack(fight, "hit", "hit", "miss")  # nobody misses someone off balance, so this one wasn't yet
        self.assertEqual(self.lost(fight, "rival"), 8)
        self.assertEqual(self.lost(fight, "kesh"), 5 + 8 - 2, "they still hit back")
        self.assertEqual(fight.state("rival", "offBalance"), 1)

    def test_b86_the_next_blow_is_likelier_to_be_a_critical(self) -> None:
        fight = self.duel()
        fight.set_state("rival", "offBalance")
        self.assertEqual(fight.aim("kesh", (3, 7), "rival")[0].crit, 5 + 30)

    def test_b86_it_ends_when_they_are_hit(self) -> None:
        fight = self.duel(kesh={"speed": 16}, rival={"speed": 12})
        fight.set_state("rival", "offBalance")
        self.attack(fight, "sure", "miss")
        self.assertEqual(self.lost(fight, "rival"), 8, "the second strike is an ordinary one, and can miss")
        self.assertEqual(fight.state("rival", "offBalance"), 0)

    def test_b86_it_ends_when_they_move(self) -> None:
        fight = self.duel()
        fight.set_state("kesh", "offBalance")
        fight.act("kesh", (2, 6), "Wait")
        self.assertEqual(fight.state("kesh", "offBalance"), 0)
        fight.set_state("rival", "offBalance")
        fight.pass_turn("miss", "miss")
        self.assertNotEqual(fight.unit("rival").at, (4, 7))
        self.assertEqual(fight.state("rival", "offBalance"), 0)

    def test_b86_looking_at_the_menu_is_not_moving(self) -> None:
        fight = self.duel()
        fight.set_state("kesh", "offBalance")
        fight.walk("kesh", 2, 6)
        for _ in range(3):
            fight.press("B", 30)
        self.assertEqual(fight.state("kesh", "offBalance"), 1)

    def test_b86_rivals_do_it_too(self) -> None:
        fight = self.duel(AXE_IRON, SWORD_IRON)
        fight.pass_turn("hit", "miss")
        self.assertEqual(self.lost(fight, "kesh"), 8)
        self.assertEqual(fight.state("kesh", "offBalance"), 1)

    def test_b86_hitting_back_does_it_too(self) -> None:
        fight = self.duel(AXE_IRON, SWORD_IRON)
        self.attack(fight, "miss", "hit")
        self.assertEqual(fight.state("kesh", "offBalance"), 1)

    def test_b86_a_suspended_fight_remembers(self) -> None:
        fight = self.duel(SWORD_IRON, AXE_IRON)
        self.attack(fight, "hit", "miss")
        fight.power_cycle()
        fight.leave_title()
        fight.wait_for_turn()
        self.assertEqual((fight.state("rival", "offBalance"), fight.state("rival", "hasHitBack")), (1, 1))


class Critical(Rules):
    def test_b87_double_damage(self) -> None:
        fight = self.duel()
        self.attack(fight, "crit", "crit")
        self.assertEqual((self.lost(fight, "rival"), self.lost(fight, "kesh")), (16, 16))

    def test_b87_skill_plus_the_weapon(self) -> None:
        fight = self.duel(SWORD_KILLER, kesh={"skill": 7})
        ours, theirs = fight.aim("kesh", (3, 7), "rival")
        self.assertEqual((ours.crit, theirs.crit), (7 + 20, 5))

    def test_b87_never_above_75(self) -> None:
        fight = self.duel(SWORD_KILLER, kesh={"skill": 25})
        fight.set_state("rival", "offBalance")
        self.assertEqual(fight.aim("kesh", (3, 7), "rival")[0].crit, 75)


class Disarmed(Rules):
    def test_b90_four_less_attack(self) -> None:
        fight = self.duel()
        fight.set_state("kesh", "disarmed")
        fight.set_state("rival", "disarmed")
        ours, theirs = fight.aim("kesh", (3, 7), "rival")
        self.assertEqual((ours.damage, theirs.damage), (4, 4))

    def test_b90_an_archer_cannot_shoot(self) -> None:
        fight = self.duel(BOW_IRON, BOW_IRON)
        fight.walk("kesh", 3, 6)
        self.assertIn("Attack", fight.menu())
        for _ in range(3):
            fight.press("B", 30)
        fight.set_state("kesh", "disarmed")
        fight.walk("kesh", 3, 6)
        self.assertNotIn("Attack", fight.menu())

    def test_b90_nor_hit_back(self) -> None:
        fight = self.duel(BOW_IRON, BOW_IRON)
        fight.set_state("rival", "disarmed")
        self.assertFalse(fight.aim("kesh", (3, 6), "rival")[1].strikes)
        fight.strike("hit")
        self.assertEqual(self.lost(fight, "kesh"), 0)
        self.assertEqual(fight.unit("rival").items[0][0], BOW_IRON)

    def test_b90_rivals_who_cannot_shoot_do_not(self) -> None:
        fight = self.duel(theirs=BOW_IRON)
        fight.set_state("rival", "disarmed")
        fight.pass_turn("hit")
        self.assertEqual(self.lost(fight, "kesh"), 0)


class Growth(Rules):
    def test_a_fight_teaches_nothing_by_itself(self) -> None:
        """Levels come from winning bouts. The original's experience would add its own."""
        fight = self.duel(rival={"health": 1})
        address = fight.unit_address("kesh")
        fight.write(address + 9, b"\x63")
        self.attack(fight, "hit")
        self.assertEqual(fight.read(address + 8, 2), b"\x01\x63")


if __name__ == "__main__":
    unittest.main()


class Forecast(BuildTest):
    def test_b9_the_forecast_says_why_nobody_hits_back(self) -> None:
        fight = self.begin("rival")
        fight.plain("lord", 0x03)
        fight.stand("rival", (10, 2))
        fight.plain("rival", 0x03)
        fight.set_state("rival", "offBalance")
        _, theirs = fight.aim("lord", (11, 2), "rival")
        self.assertFalse(theirs.strikes)
        self.assertEqual(fight.message, "OFF_BALANCE_FORECAST")
        fight.screenshot("fixes2_off_balance")

    def test_b9_it_says_so_too_when_a_second_strike_needs_the_same_line(self) -> None:
        """They take turns, each long enough to read."""
        fight = self.begin("rival")
        fight.plain("lord", 0x03)
        fight.set("lord", speed=20)
        fight.stand("rival", (10, 2))
        fight.plain("rival", 0x03)
        fight.set_state("rival", "offBalance")
        fight.aim("lord", (11, 2), "rival")
        fight.screenshot("fixes2_off_balance_second")
        fight.wait(100)
        fight.screenshot("fixes2_off_balance_twice")
        self.assertEqual(fight.message, "OFF_BALANCE_FORECAST")


class Criticals(BuildTest):
    def test_b87_forty_is_the_most_before_level_6(self) -> None:
        fight = self.run_bout()
        at = fight.unit("kesh").at
        fight.set("kesh", skill=31)
        fight.past("DUELIST", big=True)
        fight.set_state("captain", "offBalance")
        for level, most in ((1, 40), (3, 40), (5, 40), (6, 75), (9, 75)):
            fight.write(fight.unit_address("kesh") + 8, bytes([level]))
            self.assertEqual(fight.aim("kesh", at, "captain")[0].crit, most, f"level {level}")
            for _ in range(4):
                fight.press("B", 30)

    def test_b88_a_paid_critical_is_still_certain(self) -> None:
        fight = self.run_bout()
        fight.set_state("captain", "offBalance")
        fight.roar = 5
        fight.walk("kesh", *fight.unit("kesh").at)
        fight.choose("Sure crit")
        fight.press("A", 30)
        self.assertEqual(fight.forecast()[0].crit, 100)

    def test_b87_the_ceiling_is_ours_alone(self) -> None:
        fight = self.run_bout()
        fight.plain("captain", SWORD_STEEL, skill=31, health=40)
        fight.set_state("kesh", "offBalance")
        fight.write(symbol("gPlaySt") + 0x0F, b"\x80")
        fight.call("BattleGenerateSimulation", fight.unit_address("captain"), fight.unit_address("kesh"), 0xFFFFFFFF, 0)
        self.assertGreater(fight.forecast()[0].crit, 40)


class TheirTurn(Loot):
    def look(self, theirs: int, weapon: int, **more: int) -> set[str]:
        self.begin()
        self.only("lord", "captain", "rival")
        self.game.stand("captain", (12, 3))
        self.game.stand("rival", (5, 5))
        self.game.carry("rival", weapon)
        self.game.set("lord", speed=8)
        self.game.set("rival", speed=theirs, **more)
        self.game.aim("lord", (4, 5), "rival")
        return messages(self.game, 210)

    def test_b80_the_forecast_says_who_strikes_twice_on_their_turn(self) -> None:
        iron, brave = IRON_LANCE, item("LANCE_BRAVE")
        for speed, weapon, line in ((20, iron, "2"), (8, iron, ""), (8, brave, "2"), (20, brave, "4")):
            with self.subTest(speed=speed, weapon=weapon):
                said = {one for one in self.look(speed, weapon) if one.startswith("THEIR_TURN")}
                self.game.screenshot(f"fixes5_their_turn_{speed}_{weapon}")
                self.assertEqual(said, {f"THEIR_TURN_{line}"} if line else set())

    def test_b80_and_so_they_do(self) -> None:
        self.look(20, IRON_LANCE, power=5, skill=31)
        self.game.press("B", 20)
        self.game.press("B", 20)
        self.game.press("B", 20)
        self.game.press("B", 20)
        self.game.set("lord", health=50, max_health=50, defense=0)
        self.game.stand("lord", (4, 5))
        _, theirs = self.game.aim("lord", (4, 5), "rival")
        for _ in range(4):
            self.game.press("B", 20)
        self.game.pass_turn("hit", "miss", "hit")
        self.assertEqual(self.game.unit("lord").health, 50 - 2 * theirs.damage)
