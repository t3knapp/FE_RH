"""The shop and who carries what, in the real game: B5, B26, B28, B40, B53 and B98."""

import struct
import unittest

from building import BuildFight
from fighting import Fight
from resting import Rest, all_rows, coins, hold, item, pick, rack, set_coins, wait_page, wait_past
from test_consumables import PRICES
from test_packs import MIXED, NAMES, Offers

from game import TITLE, Game, symbol

BASICS = [
    *("Vulnerary 3", "Steel Sword 5", "Steel Lance 5", "Steel Axe 5", "Steel Bow 5"),
    *("Fire 5", "Lightning 5", "Flux 5", "Heal 5"),
]
STEEL = 0x03, 15
KILLING_EDGE, SILVER_SWORD = 0x0D, 0x04
CHEAPER = {5: 3, 10: 5, 20: 10, 35: 18}


class Shopping(unittest.TestCase):
    def shop(self, won: int = 1, seed: int = 1, money: int = 0, page: str = "") -> Rest:
        """page: go on to this one, such as Buy"""
        game = Rest.at("SHOP", won, seed)
        self.addCleanup(game.close)
        wait_page(game, "The shop")
        set_coins(game, money)
        if page:
            pick(game, page)
            wait_page(game, page)
        return game


class Buying(Shopping):
    def test_b53_the_basics_are_at_every_rest(self) -> None:
        for won in (1, 3, 4, 6, 7):
            with self.subTest(won=won):
                self.assertEqual(all_rows(self.shop(won, page="Buy")), BASICS)

    def test_b53_the_bigger_shop_before_bouts_3_6_and_9(self) -> None:
        for won in (2, 5, 8):
            with self.subTest(won=won):
                rows = all_rows(self.shop(won, page="Buy"))
                self.assertEqual(rows[4:], BASICS)
                consumable, price = rows[3].rsplit(" ", 1)
                self.assertEqual(int(price), PRICES[consumable])
                self.assertTrue(all(int(row.split()[-1]) in CHEAPER for row in rows[:3]))

    def test_b53_what_the_bigger_shop_adds_is_no_basic(self) -> None:
        for won in (2, 5, 8):
            for seed in range(1, 7):
                with self.subTest(won=won, seed=seed), Rest.at("SHOP", won, seed) as game:
                    pick(game, "Buy")
                    self.assertFalse(set(wait_page(game, "Buy").rows[:3]) & set(BASICS))

    def test_b53_costs_no_action_and_never_runs_out(self) -> None:
        game = self.shop(money=6, page="Buy")
        for _ in range(2):
            pick(game, "Vulnerary")
            pick(game, "rack")
            wait_page(game, "Buy")
        self.assertEqual((coins(game), rack(game)), (0, [item("VULNERARY")] * 2))
        self.assertEqual(all_rows(game), BASICS)

    def test_b26_paid_when_it_changes_hands(self) -> None:
        game = self.shop(money=9, page="Buy")
        pick(game, "Steel Axe")
        wait_page(game, "Who takes")
        self.assertEqual(coins(game), 9)
        pick(game, "Orsa")
        wait_page(game, "Buy")
        self.assertEqual(coins(game), 4)
        self.assertEqual([i for i, _ in game.unit("orsa").items], [item("AXE_STEEL")] * 2)

    def test_b26_too_dear_and_nothing_changes(self) -> None:
        game = self.shop(money=4, page="Buy")
        before = [u.items for u in game.units("blue")]
        pick(game, "Steel Axe")
        game.wait(20)
        self.assertEqual(wait_page(game).title, "Buy")
        self.assertEqual((coins(game), rack(game)), (4, []))
        self.assertEqual([u.items for u in game.units("blue")], before)

    def test_b26_going_back_costs_nothing(self) -> None:
        game = self.shop(money=9, page="Buy")
        pick(game, "Steel Axe")
        wait_page(game, "Who takes")
        game.press("B", 6)
        wait_page(game, "Buy")
        self.assertEqual(coins(game), 9)

    def test_what_is_not_a_basic_is_sold_once(self) -> None:
        game = self.shop(won=2, money=99, page="Buy")
        first = wait_page(game).rows[0]
        game.press("A", 6)
        pick(game, "rack")
        wait_page(game, "Buy")
        self.assertNotIn(first, all_rows(game))
        self.assertEqual(coins(game), 99 - int(first.split()[-1]))

    def test_b5_b40_the_same_shop_after_switching_off_and_for_the_same_seed(self) -> None:
        rows = [all_rows(self.shop(5, seed, page="Buy"))[:3] for seed in (3, 3, 4)]
        self.assertEqual(rows[0], rows[1])
        self.assertNotEqual(rows[0], rows[2])
        game = self.shop(5, 3)
        game.power_cycle()
        game.leave_title()
        pick(game, "Buy")
        wait_page(game, "Buy")
        self.assertEqual(all_rows(game)[:3], rows[0])


class Mending(Shopping):
    def test_b53_as_good_as_new_for_half(self) -> None:
        game = self.shop(won=2, money=5)
        hold(game, "orsa", (item("AXE_STEEL"), 2))
        pick(game, "Mend")
        self.assertEqual(wait_page(game, "Mend").rows, ["Steel Axe 2 of 15 3"])
        game.press("A", 6)
        wait_page(game, "The shop")
        self.assertEqual((coins(game), game.unit("orsa").items), (2, [(item("AXE_STEEL"), 15)]))

    def test_b26_mending_too_dear(self) -> None:
        game = self.shop(won=2, money=2)
        hold(game, "orsa", (item("AXE_STEEL"), 2))
        pick(game, "Mend")
        wait_page(game, "Mend")
        game.press("A", 10)
        self.assertEqual((coins(game), game.unit("orsa").items), (2, [(item("AXE_STEEL"), 2)]))

    def test_only_the_bigger_shop_mends(self) -> None:
        self.assertNotIn("Mend", all_rows(self.shop(won=1)))


class Carrying(Shopping):
    def test_b28_a_third_weapon_needs_room(self) -> None:
        game = self.shop(money=9)
        hold(game, "kesh", STEEL, (KILLING_EDGE, 20))
        pick(game, "Buy")
        wait_page(game, "Buy")
        pick(game, "Steel Sword")
        wait_page(game, "Who takes")
        pick(game, "Kesh")
        self.assertEqual(wait_page(game, "makes room").rows, ["Steel Sword", "Killing Edge"])
        pick(game, "Killing")
        wait_page(game, "Buy")
        self.assertEqual(game.unit("kesh").items, [STEEL, STEEL])
        self.assertEqual((rack(game), coins(game)), ([KILLING_EDGE], 4))

    def test_b28_nobody_gets_what_they_cannot_use(self) -> None:
        game = self.shop(money=9, page="Buy")
        pick(game, "Steel Axe")
        pick(game, "Kesh")
        game.wait(20)
        self.assertIn("Can't use", wait_page(game, "Who takes").about[1])
        self.assertEqual((coins(game), len(game.unit("kesh").items)), (9, 1))

    def test_b28_the_rack_holds_four(self) -> None:
        game = self.shop(money=30, page="Buy")
        for _ in range(4):
            pick(game, "Vulnerary")
            pick(game, "rack")
            wait_page(game, "Buy")
        pick(game, "Vulnerary")
        pick(game, "rack")
        game.wait(20)
        self.assertIn("full", wait_page(game, "Who takes").about[1])
        self.assertEqual((coins(game), len(rack(game))), (30 - 12, 4))

    def test_b98_a_new_vulnerary_fills_up_the_old_one(self) -> None:
        game = self.shop(money=9)
        hold(game, "kesh", STEEL, (item("VULNERARY"), 1))
        pick(game, "Buy")
        wait_page(game, "Buy")
        pick(game, "Vulnerary")
        pick(game, "Kesh")
        wait_page(game, "Buy")
        self.assertEqual((game.unit("kesh").items, coins(game)), ([STEEL, (item("VULNERARY"), 3)], 6))
        pick(game, "Vulnerary")
        pick(game, "Kesh")
        game.wait(20)
        self.assertIn("full one", wait_page(game, "Who takes").about[1])
        self.assertEqual(coins(game), 6)

    def test_moving_things_around(self) -> None:
        game = self.shop()
        hold(game, "kesh", STEEL, (KILLING_EDGE, 20))
        pick(game, "Hands and rack")
        wait_page(game, "Hands and rack")
        pick(game, "Killing Edge")
        pick(game, "Noble")
        wait_page(game, "Hands and rack")
        self.assertEqual(game.unit("lord").items, [STEEL, (KILLING_EDGE, 20)])
        self.assertEqual(game.unit("kesh").items, [STEEL])
        pick(game, "Killing Edge")
        pick(game, "rack")
        wait_page(game, "Hands and rack")
        self.assertEqual((rack(game), game.unit("lord").items), ([KILLING_EDGE], [STEEL]))
        pick(game, "Killing Edge")
        pick(game, "Kesh")
        wait_page(game, "Hands and rack")
        self.assertEqual((rack(game), len(game.unit("kesh").items)), ([], 2))

    def test_with_nothing_at_all_there_is_nothing_to_move(self) -> None:
        game = self.shop()
        for who in ("lord", "orsa", "kesh"):
            hold(game, who)
        before = [(u.person, u.job, u.stats, u.items) for u in game.units("blue")]
        pick(game, "Hands and rack")
        game.wait(20)
        self.assertEqual(wait_page(game).title, "The shop")
        self.assertEqual([(u.person, u.job, u.stats, u.items) for u in game.units("blue")], before)

    def test_two_full_hands_swap(self) -> None:
        game = self.shop()
        hold(game, "kesh", STEEL, (KILLING_EDGE, 20))
        hold(game, "lord", STEEL, (SILVER_SWORD, 9))
        pick(game, "Hands and rack")
        wait_page(game, "Hands and rack")
        pick(game, "Killing Edge")
        pick(game, "Noble")
        pick(game, "Silver")
        wait_page(game, "Hands and rack")
        self.assertEqual(game.unit("lord").items, [STEEL, (KILLING_EDGE, 20)])
        self.assertEqual(game.unit("kesh").items, [STEEL, (SILVER_SWORD, 9)])


class Training(Shopping):
    def test_b28_no_weapon_and_no_coins(self) -> None:
        game = self.shop(money=4)
        hold(game, "kesh")
        hold(game, "orsa", (item("SWORD_STEEL"), 9))
        pick(game, "Go on")
        wait_past(game, "SHOP")
        self.assertEqual(game.unit("kesh").items[0][0], item("TRAINING_SWORD"))
        self.assertIn(item("TRAINING_AXE"), [i for i, _ in game.unit("orsa").items])
        self.assertEqual(game.unit("lord").items, [STEEL])

    def test_with_coins_for_steel_it_asks_first(self) -> None:
        game = self.shop(money=5)
        hold(game, "kesh")
        pick(game, "Go on")
        self.assertIn("Kesh", wait_page(game, "Without").about[0])
        pick(game, "Back")
        wait_page(game, "The shop")
        self.assertEqual(game.unit("kesh").items, [])
        pick(game, "Go on")
        wait_page(game, "Without")
        pick(game, "Go on")
        wait_past(game, "SHOP")
        self.assertEqual(game.unit("kesh").items[0][0], item("TRAINING_SWORD"))

    def test_b28_three_weaker_than_steel_and_never_breaks(self) -> None:
        might = {}
        for name in ("SWORD", "LANCE", "AXE", "BOW"):
            with Game.start("empty") as game:
                for kind in ("TRAINING_" + name, name + "_STEEL"):
                    might[kind] = game.read(symbol("gItemData") + item(kind) * 36 + 0x15, 1)[0]
            self.assertEqual(might["TRAINING_" + name], might[name + "_STEEL"] - 3)

    def test_b28_a_training_weapon_fights(self) -> None:
        with Fight.start("first") as fight:
            fight.remove("captain", "rival_brute", "rival_archer", "rival_blade")
            fight.stand("rival", (4, 7))
            fight.stand("kesh", (2, 7))
            fight.carry("kesh", item("TRAINING_SWORD"), 0)
            before = fight.unit("rival").health
            fight.attack("kesh", (3, 7), "rival", "hit", "miss")
            self.assertLess(fight.unit("rival").health, before)
            self.assertEqual(fight.unit("kesh").items, [(item("TRAINING_SWORD"), 0)])


if __name__ == "__main__":
    unittest.main()


class NothingTwice(unittest.TestCase):
    def test_b94_the_first_chants_are_never_the_same_one_twice(self) -> None:
        for house in ("WARLORD", "CROWDPLEASER"):
            for seed in range(1, 9):
                with self.subTest(house=house, seed=seed), Rest() as game:
                    game.wait(TITLE)
                    game.start_run(seed, "CHANT", 0, house=house)
                    rows = wait_page(game).rows
                    self.assertEqual((len(rows), len(set(rows))), (3, 3))

    def test_b97_odds_and_ends_are_two_weapons(self) -> None:
        """And never the same one twice, also for people who can only use light magic"""
        game = Offers()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.start_run(1, "REWARD", 3)
        wait_page(game)
        for who in ("lord", "orsa", "kesh"):
            game.write(game.unit_address(who) + 0x28, bytes([0, 0, 0, 0, 0, 0, 1, 0]))
        found = [pack.things for seed in range(1, 30) for pack in game.roll(seed, 3) if pack.name == NAMES[MIXED]]
        self.assertGreater(len(found), 5)
        for things in found:
            self.assertEqual(len({thing for thing, _ in things}), 2, things)

    def test_b53_the_shop_never_has_the_same_weapon_twice(self) -> None:
        """Even for people who can only use swords, and those only badly"""
        game = BuildFight()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.start_run(1, "REST", 8)
        wait_page(game)
        for who in ("lord", "orsa", "kesh"):
            game.write(game.unit_address(who) + 0x28, bytes([1, 0, 0, 0, 0, 0, 0, 0]))
        scratch = 0x0203FE00
        for seed in range(1, 9):
            game.write(game.place("gRun"), struct.pack("<I", seed))
            game.call("Rest_Dice", 6, 0)
            game.write(scratch, bytes(32))
            found = []
            for i in range(12):
                one = game.call("Gear_RollStock", 1, scratch, i) & 0xFFFF
                game.write(scratch + 2 * i, struct.pack("<H", one))
                found.append(one & 0xFF)
            weapons = [one for one in found if one]
            self.assertTrue(weapons)
            self.assertEqual(len(set(weapons)), len(weapons), weapons)
        game.write(scratch, bytes(32))
