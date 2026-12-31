"""Chants, in the real game: B94. The twelve and their limits are in docs/arena/CHANTS.md."""

from __future__ import annotations

import unittest
from unittest import mock

from building import CHANTS, BuildFight, BuildTest
from resting import Rest, all_rows, coins, pick, say_yes, set_coins, too_long, wait_page, wait_past
from saving import Record, bits

from game import TITLE, Game

SILVER = {0x04, 0x17, 0x22, 0x30}


def owned(game: Rest) -> list[str]:
    return [CHANTS[n] for n in game.read(game.place("gChants"), 3) if n]


class Moves(BuildTest):
    def spent(self, roar: int = 8) -> BuildFight:
        """Kesh has gone, beside the noble"""
        fight = self.duel()
        fight.stand("kesh", (12, 3))
        fight.act("kesh", (12, 3))
        fight.set_state("kesh", "braced", 0)
        fight.roar = roar
        return fight

    def test_b94_the_menu_has_only_the_moves_that_are_owned(self) -> None:
        fight = self.duel()
        self.assertNotIn("Chant", fight.map_menu())
        fight.press("B", 30)
        fight.chants("BOO", "SCARS")
        fight.order("Chant")
        self.assertEqual(fight.menu(), ["Boo", "What they do"])

    def test_b94_shields_up_braces_someone_who_has_gone(self) -> None:
        fight = self.spent()
        fight.chants("SHIELDS_UP")
        fight.order("Chant", "Shields Up")
        fight.aim_at("kesh")
        self.assertEqual((fight.state("kesh", "braced"), fight.roar), (1, 7))
        self.assertTrue(fight.is_our_turn())
        fight.set_state("kesh", "braced", 0)
        fight.order("Chant", "Shields Up")  # once a turn: the box says why, and nothing is paid
        self.assertEqual((fight.state("kesh", "braced"), fight.roar), (0, 7))

    def test_b94_boo_halves_what_a_rival_does_in_their_next_turn(self) -> None:
        fight = self.duel()
        full = self.aim(fight)[1].damage
        fight.chants("BOO")
        fight.roar = 8
        fight.order("Chant", "Boo")
        fight.aim_at("rival")
        self.assertEqual(fight.roar, 6)
        fight.pass_turn("hit", "miss")
        self.assertEqual(fight.health("kesh"), 40 - (full + 1) // 2)
        self.assertEqual(fight.aim("kesh", fight.unit("kesh").at, "rival")[1].damage, full)

    def test_b94_switch_swaps_two_neighbors(self) -> None:
        fight = self.duel()
        fight.chants("SWITCH")
        fight.roar = 8
        lord, wick = fight.unit("lord").at, fight.unit("wick").at
        fight.order("Chant", "Switch")
        fight.aim_at("lord")
        fight.aim_at("wick")
        fight.wait(30)
        self.assertEqual((fight.unit("lord").at, fight.unit("wick").at), (wick, lord))
        self.assertEqual(fight.roar, 7)
        fight.act("wick", (lord[0] - 1, lord[1]))  # the map knows it too
        self.assertEqual(fight.unit("wick").at, (lord[0] - 1, lord[1]))

    def test_b94_arm_me_brings_a_weapon_next_turn_once_a_fight(self) -> None:
        fight = self.duel(rival={"power": 0})
        fight.stand("rival", (4, 2))
        fight.chants("ARM_ME")
        fight.roar = 6
        fight.order("Chant", "Arm Me")
        fight.press("A", 40)
        self.assertEqual(fight.roar, 4)
        fight.wait(60)
        fight.press("A", 60)  # the crowd says what it throws
        self.assertFalse(SILVER & set(fight.read(fight.place("gSand"), 14 * 8)[::8]))
        fight.pass_turn("miss", "miss")
        self.assertTrue(SILVER & set(fight.read(fight.place("gSand"), 14 * 8)[::8]))
        fight.roar = 6
        fight.order("Chant", "Arm Me")
        self.assertEqual(fight.roar, 6)

    def test_b94_a_move_costs_what_there_is(self) -> None:
        fight = self.duel()
        fight.chants("BOO")
        fight.roar = 1
        fight.order("Chant", "Boo")
        self.assertEqual(fight.roar, 1)


class Cheaper(BuildTest):
    def encore(self, who: str, *chants: str, roar: int = 8) -> BuildFight:
        fight = self.duel()
        fight.chants(*chants)
        fight.act(who, fight.unit(who).at)
        fight.roar = roar
        fight.point(*fight.unit(who).at)
        fight.press("A", 40)
        fight.choose("Encore")
        fight.settle()
        return fight

    def test_b94_headliner_makes_the_noble_cheap_and_others_dear(self) -> None:
        self.assertEqual(self.encore("lord", "HEADLINER").roar, 8 - 2)
        self.assertEqual(self.encore("kesh", "HEADLINER").roar, 8 - 4)

    def test_b94_an_encore_still_wants_four(self) -> None:
        fight = self.duel()
        fight.chants("HEADLINER")
        fight.act("lord", fight.unit("lord").at)
        fight.roar = 3
        fight.point(*fight.unit("lord").at)
        fight.press("A", 40)
        fight.choose("Encore")
        self.assertEqual(fight.roar, 3)

    def test_b94_stagehands_pay_back_if_there_is_no_attack(self) -> None:
        fight = self.encore("kesh", "STAGEHANDS")
        fight.act("kesh", (2, 6))
        self.assertEqual(fight.roar, 8 - 2)
        fight = self.encore("kesh", "STAGEHANDS")
        self.attack(fight, "miss", "miss")
        self.assertEqual(fight.roar, 8 - 3)

    def test_b94_only_the_bigger_discount_counts(self) -> None:
        for who, first, at in (("lord", 8 - 2, (11, 2)), ("kesh", 8 - 4, (2, 6))):
            with self.subTest(who):
                fight = self.encore(who, "HEADLINER", "STAGEHANDS")
                self.assertEqual(fight.roar, first)
                fight.act(who, at)
                self.assertEqual(fight.roar, 8 - 2)

    def test_b94_showstopper_makes_a_sure_critical_three_times_as_hard(self) -> None:
        fight = self.duel()
        fight.chants("SHOWSTOPPER")
        fight.set_state("rival", "offBalance")
        fight.roar = 5
        damage = self.aim(fight)[0].damage
        fight.walk("kesh", 3, 7)
        fight.choose("Sure crit")
        fight.press("A", 30)
        fight.strike("miss")
        self.assertEqual((40 - fight.health("rival"), fight.roar), (3 * damage, 2))

    def test_b94_a_critical_by_luck_stays_as_it_is(self) -> None:
        fight = self.duel()
        fight.chants("SHOWSTOPPER")
        damage = fight.aim("kesh", (3, 7), "rival")[0].damage
        fight.strike("hit crit", "miss")
        self.assertEqual(40 - fight.health("rival"), 2 * damage)

    def test_b94_the_loyal_crowd_saves_at_four(self) -> None:
        for chant, lives in (("LOYAL_CROWD", True), ("BOO", False)):
            with self.subTest(chant):
                fight = self.duel(kesh={"health": 1})
                fight.chants(chant)
                fight.roar = 4
                self.attack(fight, "miss", "hit")
                self.assertEqual(fight.state("kesh", "wounded"), int(lives))


class Earning(BuildTest):
    def test_b94_trap_gallery_pays_two_for_the_first_trap_each_turn(self) -> None:
        for chant, pays in (("TRAP_GALLERY", 2), ("BOO", 1)):
            with self.subTest(chant):
                fight = self.duel()
                fight.chants(chant)
                fight.roar = 3
                rival, wick = fight.unit_address("rival"), fight.unit_address("wick")
                fight.write(0x0203FF80, rival.to_bytes(4, "little") + wick.to_bytes(4, "little"))
                seen = []
                for _ in range(2):
                    before = fight.roar
                    fight.call("Tell_trap_sprung", 0x0203FF80)
                    seen.append(fight.roar - before)
                self.assertEqual(seen, [pays, 1])

    def test_b94_underdogs_get_one_more_while_outnumbered(self) -> None:
        for chant, gone, pays in (("UNDERDOGS", (), 2), ("UNDERDOGS", ("rival_brute",), 1), ("BOO", (), 1)):
            with self.subTest(chant, gone=gone):
                fight = self.duel(more=("rival_blade", "rival_brute", "rival_archer", "captain"), rival={"health": 1})
                fight.chants(chant)
                fight.remove(*gone)
                if gone:  # four against four
                    pass
                fight.roar = 3
                self.attack(fight, "hit")
                self.assertEqual(fight.roar - 3, pays)

    def test_b94_scars_pay_for_the_first_attack_while_hurt(self) -> None:
        fight = self.duel(kesh={"health": 19})
        fight.chants("SCARS")
        fight.roar = 3
        self.attack(fight, "miss", "miss")
        self.assertEqual(fight.roar, 4)
        fight.pass_turn("miss", "miss")
        fight.stand("kesh", (2, 7))
        fight.roar = 3
        self.attack(fight, "miss", "miss")
        self.assertEqual(fight.roar, 3, "once a fight")

    def test_b94_season_tickets_pay_coins_and_end_encores(self) -> None:
        purse = []
        for chant in ("SEASON_TICKETS", "BOO"):
            fight = self.run_bout()
            fight.chants(chant)
            fight.roar = 4
            before = coins(fight)
            self.win(fight)
            purse.append(coins(fight) - before)
            roar = fight.roar
        self.assertEqual(purse[0] - purse[1], roar)
        fight = self.duel()
        fight.chants("SEASON_TICKETS")
        fight.act("lord", fight.unit("lord").at)
        fight.roar = 9
        self.assertNotIn("Encore", fight.map_menu())


class Getting(unittest.TestCase):
    def rest(self, step: str, won: int, seed: int = 1) -> Rest:
        game = Rest.at(step, won=won, seed=seed)
        self.addCleanup(game.close)
        return game

    def test_b94_the_first_of_three_is_free(self) -> None:
        game = self.rest("CHANT", 0)
        rows = all_rows(game)
        self.assertEqual(len(set(rows)), 3)
        game.press("A", 6)
        say_yes(game)
        wait_past(game, "CHANT")
        self.assertEqual(len(owned(game)), 1)

    def test_b94_the_free_ones_are_never_rare(self) -> None:
        dear = ("Shields Up", "Underdogs", "Loyal Crowd")
        for seed in range(1, 9):
            rows = all_rows(self.rest("CHANT", 0, seed))
            self.assertFalse([row for row in rows if any(name in row for name in dear)])

    def test_b94_the_bigger_shop_sells_two(self) -> None:
        self.assertFalse([r for r in all_rows(self.rest("SHOP", 1)) if "Chants" in r])
        game = self.rest("SHOP", 2)
        set_coins(game, 40)
        pick(game, "Chants")
        self.assertEqual(wait_page(game, "Chants").count, 2)
        price = int(wait_page(game).row.split()[-1])
        self.assertIn(price, (8, 12, 16, 20))
        game.press("A", 10)
        wait_page(game)
        self.assertEqual((len(owned(game)), coins(game)), (1, 40 - price))
        self.assertEqual(wait_page(game, "Chants").count, 1, "it is gone from the shop")

    def test_b94_a_fourth_takes_the_place_of_another(self) -> None:
        game = self.rest("SHOP", 2)
        game.write(game.place("gChants"), bytes([1, 10, 7]))  # what is offered may be none of these
        set_coins(game, 40)
        pick(game, "Chants")
        wait_page(game, "Chants")
        game.press("A", 10)
        self.assertEqual(wait_page(game, "place").count, 3)
        self.assertEqual((owned(game), coins(game)), ([CHANTS[1], CHANTS[10], CHANTS[7]], 40), "not yet")
        pick(game, "Underdogs")
        wait_page(game, "Chants")
        self.assertEqual(len(owned(game)), 3)
        self.assertNotIn("UNDERDOGS", owned(game))
        self.assertLess(coins(game), 40)

    def test_b94_the_shop_never_sells_what_is_owned(self) -> None:
        for seed in range(1, 6):
            game = self.rest("SHOP", 2, seed)
            chants = game.place("gChants")
            wait_page(game)
            offered = game.read(chants + 3, 2)
            self.assertEqual(len(set(offered)), 2)
            game.write(chants, bytes([*offered, 0, 0, 0, 0]))  # they have these two, and the same dice roll again
            pick(game, "Chants")
            wait_page(game, "Chants")
            again = game.read(chants + 3, 2)
            self.assertTrue(all(again))
            self.assertFalse(set(offered) & set(again))

    def test_b94_not_enough_coins(self) -> None:
        game = self.rest("SHOP", 2)
        set_coins(game, 3)
        pick(game, "Chants")
        wait_page(game, "Chants")
        game.press("A", 10)
        self.assertEqual((owned(game), coins(game)), ([], 3))


if __name__ == "__main__":
    unittest.main()


class Chants(BuildTest):
    def test_b94_quiet_chants_have_a_command_too(self) -> None:
        fight = self.run_bout()
        fight.chants("SCARS", "UNDERDOGS")
        self.assertIn("Chant", fight.map_menu())
        fight.choose("Chant")
        self.assertEqual(fight.menu(), ["What they do"])
        fight.choose("What they do")
        self.assertEqual(wait_page(fight, "Chants").rows, ["Scars", "Underdogs"])
        fight.press("B", 60)
        fight.wait(60)
        self.assertTrue(fight.is_our_turn())

    def test_b94_the_menu_says_what_each_costs(self) -> None:
        fight = self.run_bout()
        fight.chants("BOO", "SWITCH", "ARM_ME")
        fight.roar = 5
        fight.map_menu()
        fight.choose("Chant")
        self.assertEqual(fight.menu(), ["Boo", "Switch", "Arm Me", "What they do"])
        fight.screenshot("fixes3_chant_costs")

    def test_b94_a_quiet_chant_says_when_it_pays(self) -> None:
        fight = self.duel()
        fight.chants("SCARS")
        fight.set("kesh", health=10)
        fight.roar = 3
        fight.aim("kesh", (3, 7), "rival")
        fight.dice("hit", "miss")
        fight.press("A", 30)
        said = set()
        for _ in range(60):
            said.add(fight.message)
            fight.wait(5)
        self.assertIn("CHANT_PAID", said)
        self.assertEqual(fight.roar, 4)


class AskedAgain(unittest.TestCase):
    def begin(self, **more: int) -> Rest:
        record = Record(done=bits(("FREEDOM",)), ended=1, won=1, runs=1, told=(0xFFFFFFFF,) * 4)
        with mock.patch.object(Game, "record", record):
            game = Rest()
            self.addCleanup(game.close)
            game.wait(TITLE)
            game.start_run(1, "CHANT", 0)
        return game

    def chants(self, game: Game) -> int:
        return game.read(game.place("gChants"), 1)[0]

    def test_b94_one_press_picks_no_chant(self) -> None:
        game = self.begin()
        first = wait_page(game, "Your first Chant")
        game.press("D", 6)
        second = wait_page(game).row
        about = wait_page(game).about
        game.press("A", 6)
        seen = wait_page(game, "Sure?")
        self.assertEqual(seen.about, about)
        self.assertEqual(too_long(game), [])
        game.screenshot("fixes5_sure")
        self.assertEqual(self.chants(game), 0)
        pick(game, "No")
        seen = wait_page(game, "Your first Chant")
        self.assertEqual((seen.rows, seen.row), (first.rows, second))
        game.press("A", 6)
        wait_page(game, "Sure?")
        game.press("B", 6)
        wait_page(game, "Your first Chant")
        self.assertEqual(self.chants(game), 0)
        game.press("A", 6)
        wait_page(game, "Sure?")
        pick(game, "Yes")
        wait_past(game, "CHANT")
        self.assertNotEqual(self.chants(game), 0)

    def test_b48_one_press_picks_no_quarters(self) -> None:
        game = self.begin()
        for title in ("Your first Chant", "Sure?"):
            wait_page(game, title)
            game.press("A", 6)
        wait_page(game, "quarters")
        pick(game, "Infirmary")
        wait_page(game, "Sure?")
        self.assertEqual(game.read(game.place("gQuarters"), 1), b"\0")
        game.screenshot("fixes5_sure_quarters")
        pick(game, "No")
        self.assertIn("Infirmary", wait_page(game, "quarters").row)
        game.press("A", 6)
        pick(game, "Yes")
        wait_past(game, "QUARTERS")
        self.assertEqual(game.read(game.place("gQuarters"), 1), b"\3")
