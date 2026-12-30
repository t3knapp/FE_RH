"""Consumables, how kits, charms and the shop roll them, in the real game: B49, B53, B54 and docs/arena/CONSUMABLES.md.

The bouts are those of test_charms.py: only who is named is there, with the same plain numbers.
"""

import unittest
from pathlib import Path

from fighting import Fight
from resting import Rest, all_rows, coins, hold, item, pick, rack, set_coins, wait_page
from test_charms import FRONT, HIT, Bout, beside

from game import TITLE, symbol

BIG_BOUT = 6
NAMED = 9
CONSUMABLES, CHARM = 5, 6
TIERS = {
    3: ("Smelling Salts", "Caltrops", "Whetstone", "Pure Water"),
    5: ("Raw Steak", "Firebomb", "Firewater", "Bouquet", "Smoke Bomb"),
    10: ("Elixir", "Powder Keg", "Hoplon Shield"),
}
PRICES = {name: price for price, some in TIERS.items() for name in some}
FAR = (13, 8)


class Items(Bout):
    def use(self, who: str = "lord", at: tuple[int, int] | None = None) -> bool:
        """Their second thing, from the menu. FALSE if it is there but can't be used."""
        self.open(who, at)
        before = self.game.unit(who).items
        self.game.press("A", 30)
        choosing = self.game.find_proc("gProcScr_TargetSelection") or self.game.find_proc("sProc_Menu")
        if not choosing:
            self.game.settle()
            return self.game.unit(who).items != before
        return True

    def open(self, who: str = "lord", at: tuple[int, int] | None = None) -> None:
        """Up to the word Use."""
        self.game.walk(who, *(at or self.game.unit(who).at))
        self.game.choose("Item")
        self.game.press("D", 8)
        self.game.press("A", 30)

    def refuses(self, who: str = "lord") -> bool:
        """Use is gray: a press does nothing."""
        self.open(who)
        menu = self.game.find_proc("sProc_Menu")
        self.game.press("A", 30)
        return self.game.find_proc("sProc_Menu") == menu and self.game.side == 0

    def alone(self, thing: str, at: tuple[int, int] = (3, 8), animations: bool = False) -> Fight:
        fight = self.begin({"lord": at, "rival": (13, 1)}, animations)
        self.give("lord", thing)
        return fight

    def gone(self, who: str = "lord") -> bool:
        return len(self.game.unit(who).items) == 1


class Medicine(Items):
    def test_smelling_salts_clear_a_friend_or_oneself(self) -> None:
        for sick in ("lord", "wick"):
            with self.subTest(sick):
                fight = self.begin({"lord": (3, 8), "wick": (4, 8), "rival": (13, 1)})
                self.give("lord", "ANTITOXIN")
                fight.trouble(sick, "burning", "cracked", by="rival")
                fight.set_state(sick, "offBalance")
                self.assertTrue(self.use())
                self.target(sick)
                fight.settle()
                self.assertEqual((fight.troubles(sick), fight.state(sick, "offBalance")), (frozenset(), 0))
                self.assertTrue(self.gone())

    def test_smelling_salts_need_somebody_in_trouble(self) -> None:
        self.alone("ANTITOXIN")
        self.assertTrue(self.refuses())

    def test_raw_steak_heals_half(self) -> None:
        fight = self.alone("RAW_STEAK")
        fight.set("lord", health=5)
        self.use()
        self.assertEqual((self.health("lord"), self.gone()), (25, True))

    def test_an_elixir_heals_everything_once(self) -> None:
        fight = self.alone("ELIXIR")
        fight.set("lord", health=5)
        self.use()
        self.assertEqual((self.health("lord"), self.gone()), (40, True))


class Mischief(Items):
    def test_caltrops_hide_spikes(self) -> None:
        fight = self.alone("CALTROPS")
        self.assertTrue(self.use())
        self.target_at((4, 8))
        fight.settle()
        self.assertEqual(fight.call("Trap_At", 4, 8), 2)
        self.assertTrue(self.gone())

    def test_a_firebomb_burns_everyone_beside_them(self) -> None:
        fight = self.begin({
            "lord": beside(FRONT, -3), "wick": beside(FRONT, -1), "rival": FRONT,
            "rival_blade": beside(FRONT, 1), "captain": beside(FRONT, 2),
        })  # fmt: skip
        self.give("lord", "FIREBOMB")
        self.assertTrue(self.use())
        self.target("rival")
        fight.settle()
        burning = [who for who in ("lord", "wick", "rival", "rival_blade", "captain") if fight.troubles(who)]
        self.assertEqual(burning, ["wick", "rival", "rival_blade"])
        self.assertTrue(self.gone())

    def test_a_powder_keg_reaches_two_tiles(self) -> None:
        fight = self.begin({"lord": beside(FRONT, -3), "rival": FRONT, "rival_blade": beside(FRONT, 2)})
        self.give("lord", "POWDER_KEG")
        self.use()
        self.target("rival")
        fight.settle()
        self.assertEqual([fight.troubles(who) for who in ("rival", "rival_blade")], [{"burning"}] * 2)
        self.assertEqual(fight.troubles("lord"), frozenset())

    def test_nothing_to_throw_at(self) -> None:
        self.alone("FIREBOMB")
        self.assertTrue(self.refuses())

    def test_the_red_tiles_leave_with_the_question(self) -> None:
        fight = self.begin({"lord": beside(FRONT, -3), "rival": FRONT})
        self.give("lord", "FIREBOMB")
        self.use()
        shown = fight.read(symbol("gBG2TilemapBuffer"), 0x800)
        self.assertTrue(any(shown))
        self.target("rival")
        fight.settle()
        self.assertFalse(any(fight.read(symbol("gBG2TilemapBuffer"), 0x800)))


class LastRound(Items):
    def test_a_whetstone_gives_three_uses(self) -> None:
        for uses, after in ((5, 8), (13, 15)):
            with self.subTest(uses=uses):
                fight = self.alone("WHETSTONE")
                hold(fight, "lord", (item("SWORD_STEEL"), uses), (item("WHETSTONE"), 1))
                self.assertTrue(self.use())
                fight.press("A", 60)
                fight.settle()
                self.assertEqual(fight.unit("lord").items, [(item("SWORD_STEEL"), after)])

    def test_a_whetstone_needs_a_worn_weapon(self) -> None:
        self.alone("WHETSTONE")
        self.assertTrue(self.refuses())

    def test_firewater_costs_a_third_and_hits_4_harder(self) -> None:
        for health, after in ((40, 26), (5, 1)):
            with self.subTest(health=health):
                fight = self.begin({"lord": beside(FRONT, -1), "rival": FRONT})
                self.give("lord", "FIREWATER")
                fight.set("lord", health=health)
                self.use()
                self.assertEqual(self.health("lord"), after)
                fight.set("lord", health=40)
                fight.pass_turn("miss", "miss")
                self.assertEqual(fight.aim("lord", fight.unit("lord").at, "rival")[0].damage, HIT + 4)

    def felled(self, flowers: bool, roar: int = 3, weapon: str = "SWORD_STEEL") -> int:
        fight = self.begin({"lord": (3, 1), "wick": beside(FRONT, -1), "rival": FRONT, "captain": FAR})
        self.give("lord", "BOUQUET")
        self.give("wick", weapon=weapon)
        self.roar = roar
        if flowers:
            self.use()
        fight.set("rival", health=1)
        fight.attack("wick", beside(FRONT, -1), "rival", "hit")
        self.assertEqual(self.health("rival"), 0)
        return self.roar

    def test_a_bouquet_pays_2_more(self) -> None:
        self.assertEqual(self.felled(True), self.felled(False) + 2)

    def test_a_bouquet_does_not_add_to_a_show_off(self) -> None:
        plain = self.felled(False)
        self.assertEqual(self.felled(False, weapon="PEACOCK_SWORD"), plain + 1)
        self.assertEqual(self.felled(True, weapon="PEACOCK_SWORD"), plain + 2)

    def test_a_bouquet_wilts_with_the_turn(self) -> None:
        fight = self.begin({"lord": (3, 1), "wick": beside(FRONT, -1), "rival": FRONT, "captain": FAR})
        self.give("lord", "BOUQUET")
        self.use()
        self.assertEqual(fight.read(fight.place("sBouquet"), 1), b"\1")
        fight.pass_turn("miss", "miss")
        self.assertEqual(fight.read(fight.place("sBouquet"), 1), b"\0")


class Protection(Items):
    def test_pure_water_halves_magic_for_two_turns(self) -> None:
        for turns in (0, 1, 2):
            with self.subTest(turns=turns):
                fight = self.begin({"lord": beside(FRONT, -1), "rival": FRONT})
                self.give("lord", "PUREWATER", weapon="STAFF_HEAL")
                self.give("rival", weapon="ANIMA_FIRE")
                self.use()
                before = 40
                for _ in range(turns + 1):
                    before = self.health("lord")
                    fight.pass_turn("hit")
                hurt = before - self.health("lord")
                self.assertEqual(hurt < HIT // 2 + 2, turns < 2, hurt)

    def test_a_hoplon_shield_stops_criticals(self) -> None:
        fight = self.begin({"lord": beside(FRONT, -1), "rival": FRONT})
        self.give("lord", "HOPLON_SHIELD")
        self.give("rival", weapon="SWORD_KILLER")
        self.assertGreater(fight.aim("lord", beside(FRONT, -1), "rival")[1].crit, 0)
        for _ in range(4):
            fight.press("B", 20)
        self.use()
        fight.pass_turn("miss", "miss")
        self.assertEqual(fight.aim("lord", fight.unit("lord").at, "rival")[1].crit, 0)

    def smoke(self, weapon: str, at: tuple[int, int]) -> Fight:
        """The lord throws it, and wick stands in it with this weapon."""
        fight = self.begin({"lord": (3, 8), "wick": (4, 8), "rival": at})
        self.give("lord", "SMOKE_BOMB")
        self.give("wick", weapon=weapon)
        self.give("rival", weapon=weapon)
        self.use()
        return fight

    def test_nobody_shoots_or_casts_out_of_smoke(self) -> None:
        for weapon, at in (
            ("BOW_STEEL", (6, 8)),
            ("ANIMA_FIRE", (6, 8)),
            ("ANIMA_FIRE", (5, 8)),
            ("LANCE_JAVELIN", (6, 8)),
        ):
            with self.subTest(weapon, at=at):
                self.smoke(weapon, at)
                self.assertNotIn("Attack", self.commands("wick"))

    def test_nobody_is_put_to_sleep_through_smoke(self) -> None:
        for smoky in (False, True):
            with self.subTest(smoky=smoky):
                fight = self.begin({"lord": (3, 8), "wick": (4, 8), "rival": (6, 8)})
                self.give("lord", "SMOKE_BOMB")
                self.give("wick", weapon="STAFF_SLEEP")
                fight.set("wick", power=20)
                if smoky:
                    self.use()
                (self.assertNotIn if smoky else self.assertIn)("Staff", self.commands("wick"))

    def test_a_blade_does_not_mind(self) -> None:
        for weapon in ("SWORD_STEEL", "LANCE_JAVELIN"):
            self.smoke(weapon, (5, 8))
            self.assertIn("Attack", self.commands("wick"))

    def test_nor_into_it_and_it_clears_with_our_next_turn(self) -> None:
        fight = self.smoke("BOW_STEEL", (6, 8))
        self.assertTrue(fight.call("Smoke_Covers", 4, 7) & 0xFF)
        self.assertFalse(fight.call("Smoke_Covers", 5, 8) & 0xFF)
        fight.set("rival", speed=0)
        fight.pass_turn("hit")
        self.assertEqual((self.lost("wick"), self.lost("lord")), (0, 0))
        self.assertFalse(fight.call("Smoke_Covers", 4, 7) & 0xFF)

    def test_no_answer_with_magic_out_of_smoke(self) -> None:
        fight = self.begin({"lord": (3, 8), "wick": (4, 8), "rival": (5, 8)})
        self.give("lord", "SMOKE_BOMB")
        self.give("wick", weapon="SWORD_STEEL")
        self.give("rival", weapon="ANIMA_FIRE")
        self.use()
        self.assertFalse(fight.aim("wick", (4, 8), "rival")[1].strikes)


class Rolls(unittest.TestCase):
    def rest(self, step: str, won: int, seed: int = 1, prize: int = 0) -> Rest:
        """prize: what the big bout pays"""
        game = Rest()
        self.addCleanup(game.close)
        game.wait(TITLE)
        if prize:
            game.start_run(seed, "LEVEL", won, BIG_BOUT)
            wait_page(game, "Growing")
            game.write(game.place("gRun") + NAMED, bytes([prize]))
            game.press("A", 6)
        else:
            game.start_run(seed, step, won, 0)
        return game

    def test_b49_three_kits_each_a_vulnerary_and_something_else(self) -> None:
        for seed in range(1, 7):
            rows = wait_page(self.rest("REWARD", 3, seed, CONSUMABLES), "Choose").rows
            first, second = zip(*(row.split(", ") for row in rows), strict=True)
            self.assertEqual(first, ("Vulnerary",) * 3)
            self.assertEqual(len(set(second) & set(PRICES)), 3, second)

    def test_b49_a_kit_is_handed_out(self) -> None:
        game = self.rest("REWARD", 3, 1, CONSUMABLES)
        second = wait_page(game, "Choose").rows[0].split(", ")[1]
        game.press("A", 6)
        self.assertIn("Vulnerary", wait_page(game, "Who takes").about[0])
        pick(game, "rack")
        self.assertIn(second, wait_page(game, "Who takes").about[0])
        pick(game, "rack")
        game.wait(60)
        self.assertEqual(len(rack(game)), 2)

    def test_b49_three_charms_that_someone_can_use(self) -> None:
        for seed in range(1, 7):
            game = self.rest("REWARD", 3, seed, CHARM)
            rows = wait_page(game, "Choose").rows
            self.assertEqual(len(set(rows)), 3)
            self.assertFalse(set(rows) & {"Tall Plume", "Grave Candle"}, "nobody here heals or raises")
            game.press("A", 6)
            pick(game, "Orsa")
            game.wait(40)
            self.assertEqual(len(game.unit("orsa").items), 2)

    def test_b53_the_bigger_shop_rolls_a_consumable(self) -> None:
        seen = set()
        for won in (2, 5, 8):
            for seed in (1, 2, 3):
                game = self.rest("SHOP", won, seed)
                pick(game, "Buy")
                wait_page(game, "Buy")
                name, price = all_rows(game)[3].rsplit(" ", 1)
                self.assertEqual(int(price), PRICES[name])
                seen.add(name)
        self.assertGreater(len(seen), 2)

    def test_b53_buying_one(self) -> None:
        game = self.rest("SHOP", 2)
        set_coins(game, 20)
        pick(game, "Buy")
        wait_page(game, "Buy")
        name, price = all_rows(game)[3].rsplit(" ", 1)
        pick(game, name)
        pick(game, "Orsa")
        wait_page(game, "Buy")
        self.assertEqual(coins(game), 20 - int(price))
        self.assertNotIn(f"{name} {price}", all_rows(game))


class Words(Items):
    def test_every_rule_fits_its_box(self) -> None:
        """96 dots beside the item list, 216 on the pages between bouts"""
        fight = self.alone("FIREBOMB")
        spare = 0x0203FE00
        words = Path(__file__).parent.parent / "text"
        for file in ("charms.txt", "consumables.txt"):
            name = ""
            for line in (words / file).read_text().splitlines():
                if line.startswith("#"):
                    name = line.strip("# ")
                    continue
                if not name.startswith(("USE_", "RULE_")):
                    continue
                fight.write(spare, line.encode() + b"\0")
                wide = fight.call("GetStringTextLen", spare)
                with self.subTest(name, line=line):
                    self.assertLessEqual(wide, 96 if name.startswith("USE_") else 216)
