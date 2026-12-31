"""What beasts do in a fight: their tricks, their claws and the forms that food gives them. B63 to B65."""

import struct
import unittest
from typing import Any

import keeping
from keeping import BIG, KINDS, MIGHT, BeastFight, claws, diet, tier
from seeing import sprites
from test_bearer import Numbers

from game import constant, symbol

BEAST = constant("PID_RIVAL_BEAST")  # has no portrait. That of the class is used

AT, NEXT = (3, 4), (4, 4)
ELIXIR = 0x6D  # the original's, as it is
WATER = 0x15  # a kind of ground that nobody walks on, as pits are


class Claws(BeastFight):
    def test_b64_claws_are_as_strong_as_the_best_food(self) -> None:
        for kind in KINDS:
            game = self.begin(wick=AT, rival=NEXT)
            game.set("rival", defense=0, resistance=0)
            for eaten, might in MIGHT.items():
                with self.subTest(kind, tier=eaten):
                    self.beast("wick", kind, eaten)
                    self.assertEqual(self.look("wick", AT, "rival")[0].damage, 5 + might)
            game.close()

    def test_b64_the_bigger_beast_fights_the_same(self) -> None:
        for kind in KINDS:
            game = self.begin(wick=AT, rival=NEXT)
            self.beast("wick", kind, 2)
            small = self.look("wick", AT, "rival")
            self.beast("wick", kind, 2, big=True)
            self.assertEqual(self.look("wick", AT, "rival"), small, BIG[kind])
            game.close()

    def test_b63_claws_never_wear_out(self) -> None:
        game = self.begin(wick=AT, rival=NEXT)
        self.beast("wick", "Hound", 3)
        game.attack("wick", AT, "rival", "hit", "miss")
        self.assertEqual(game.unit("wick").items, [(claws("Hound"), 3)])


class Tricks(BeastFight):
    def test_b63_a_hound_goes_for_whom_a_teammate_attacked(self) -> None:
        game = self.begin(wick=AT, lord=(4, 3), vey=(5, 4), rival=NEXT)
        self.beast("wick", "Hound")
        before = self.look("wick", AT, "rival")[0].damage
        game.attack("lord", (4, 3), "rival", "miss", "miss")
        self.assertEqual(self.look("wick", AT, "rival")[0].damage, before + 3)

    def test_b63_a_hound_gains_nothing_from_its_own(self) -> None:
        game = self.begin(wick=AT, rival=NEXT)
        self.beast("wick", "Hound")
        before = self.look("wick", AT, "rival")[0].damage
        game.attack("wick", AT, "rival", "miss", "miss")
        game.write(game.unit_address("wick") + 12, bytes(4))
        self.assertEqual(self.look("wick", AT, "rival")[0].damage, before)

    def _steps(self, who: str) -> int:
        """The furthest that someone can go"""
        game = self.game
        game.point(*game.unit(who).at)
        game.press("A", 40)
        rows = game.u32(symbol("gBmMapMovement"))
        costs = [cost for y in range(10) for cost in game.read(game.u32(rows + 4 * y), 15)]
        game.press("B", 40)
        return max(cost for cost in costs if cost < 120)

    def test_b63_rivals_beside_a_spider_lose_2_steps(self) -> None:
        self.begin(wick=(7, 5), rival=(8, 5))
        self.make("wick", "Blade")
        free = self._steps("rival")
        for big in (False, True):
            self.beast("wick", "Spider", big=big)
            self.assertEqual(self._steps("rival"), free - 2)
        self.game.stand("wick", (6, 5))
        self.assertEqual(self._steps("rival"), free, "not from two tiles away")

    def test_b63_a_dead_one_gets_up_once_a_fight(self) -> None:
        for animations in (False, True):
            with self.subTest(animations=animations):
                game = self.begin(animations, wick=AT, rival=NEXT)
                self.beast("wick", "Dead one")
                game.set("rival", power=30, speed=20)
                for health in (10, 0):
                    game.set("wick", health=3)
                    game.set_state("rival", "hasHitBack", 0)
                    game.write(game.unit_address("wick") + 12, bytes(4))
                    game.attack("wick", AT, "rival", "miss", "hit")
                    game.screenshot(f"dead_one_{health}_{animations}")
                    self.assertEqual(self.health("wick"), health)
                game.close()

    def test_b63_it_can_be_seen_and_moved_once_it_got_up(self) -> None:
        for animations in (False, True):
            with self.subTest(animations=animations):
                game = self.begin(animations, wick=AT, rival=NEXT)
                self.beast("wick", "Dead one")
                game.set("wick", health=3)
                game.set("rival", power=30, skill=31, speed=20)
                game.pass_turn()
                self.assertEqual(self.health("wick"), 10, "it was struck down, and got up")
                game.screenshot(f"dead_one_after_{animations}")
                self.assertFalse(game.unit("wick").state & 1, "hidden")
                self.assertIn("Wait", self.commands("wick"))
                game.close()

    def test_b63_it_gets_up_from_harm_that_is_no_blow_too(self) -> None:
        game = self.begin(wick=AT, rival=(12, 2))
        self.beast("wick", "Dead one")
        game.set("wick", health=3)
        game.call("Harm_Later", game.unit_address("wick"), 0, 9, 2)
        game.act("lord", game.unit("lord").at)
        game.settle()
        self.assertEqual(self.health("wick"), 10)

    def test_b63_no_criticals_against_bones(self) -> None:
        game = self.begin(wick=AT, rival=NEXT)
        game.set("rival", skill=31)
        self.make("wick", "Blade")
        self.assertGreater(self.look("wick", AT, "rival")[1].crit, 0)
        self.beast("wick", "Bones")
        self.assertEqual(self.look("wick", AT, "rival")[1].crit, 0)

    def test_b63_an_eye_attacks_from_two_tiles_and_hits_resistance(self) -> None:
        game = self.begin(wick=AT, rival=(5, 4))
        self.beast("wick", "Eye")
        game.set("rival", defense=9, resistance=1)
        ours, theirs = self.look("wick", AT, "rival")
        self.assertEqual(ours.damage, 5 + 7 - 1)
        self.assertFalse(theirs.strikes)

    def _pit(self, column: int) -> None:
        rows = self.game.u32(symbol("gBmMapTerrain"))
        for y in range(1, 9):
            self.game.write(self.game.u32(rows + 4 * y) + column, bytes([WATER]))

    def test_b63_an_eye_floats_over_pits_and_never_stops_there(self) -> None:
        self.begin(wick=AT, rival=(12, 2))
        self._pit(4)
        self.make("wick", "Blade")
        self.assertIsNone(self.spot("wick", (5, 4)))
        self.beast("wick", "Eye")
        self.assertEqual(self.spot("wick", (5, 4)), 2)
        self.assertIsNone(self.spot("wick", (4, 4)))

    def test_b63_an_eye_does_not_fly_over_rivals(self) -> None:
        self.begin(wick=(1, 1), rival=(2, 1), rival_brute=(1, 2), rival_blade=(12, 2))
        self.beast("wick", "Eye")
        self.assertIsNone(self.spot("wick", (3, 1)))

    def test_b63_winged_fly_and_arrows_hurt_them(self) -> None:
        game = self.begin(wick=(1, 1), rival=(2, 1), rival_brute=(1, 2), rival_blade=(12, 2), rival_archer=(4, 6))
        self.beast("wick", "Winged")
        self.assertEqual(self.spot("wick", (3, 1)), 2)
        for who in ("rival", "rival_brute"):
            game.stand(who, (12, 3 + (who == "rival")))
        for who in ("rival", "rival_brute", "rival_blade"):
            game.write(game.unit_address(who) + 30, bytes(10))
        game.stand("wick", (4, 5))
        flying = self.look("wick", (4, 5), "rival_archer")
        self.assertFalse(flying[1].strikes)
        game.set("rival_archer", power=10)
        harm = {}
        for name in ("Bones", "Winged"):
            self.beast("wick", name)
            game.stand("wick", (4, 4))
            game.set("wick", health=40)
            game.pass_turn("hit")
            harm[name] = 40 - self.health("wick")
            game.stand("rival_archer", (4, 6))
        self.assertEqual(harm["Winged"], harm["Bones"] + 5)

    def test_b63_horned_hit_harder_for_every_tile(self) -> None:
        self.begin(wick=(1, 4), rival=(6, 4))
        self.beast("wick", "Horned")
        far = self.look("wick", (5, 4), "rival")[0].damage
        self.game.stand("wick", (5, 4))
        self.assertEqual(far, self.look("wick", (5, 4), "rival")[0].damage + 4)


class Forms(BeastFight):
    def gains(self, kind: str = "Bones", at: tuple[int, int] = AT, **eaten: Any) -> tuple[int, int, int]:
        """What it changes in the forecast against the rival: damage, critical, and what the rival does back"""
        self.beast("wick", kind)
        before = self.look("wick", at, "rival")
        self.beast("wick", kind, **eaten)
        after = self.look("wick", at, "rival")
        return tuple(
            getattr(after[side], what) - getattr(before[side], what)
            for side, what in ((0, "damage"), (0, "crit"), (1, "damage"))
        )

    def test_b65_a_brute_hits_3_harder(self) -> None:
        self.begin(wick=AT, rival=NEXT)
        self.assertEqual(self.gains(forms=("BRUTE",)), (3, 0, 0))
        self.assertEqual(self.gains(forms=("LEECH", "BRUTE")), (3, 0, 0), "as its second form too")

    def test_b57_a_legendary_brute_hits_everyone_beside_it(self) -> None:
        for legend in (0, 1):
            game = self.begin(wick=AT, rival=NEXT, rival_brute=(2, 4), rival_blade=(3, 6))
            self.beast("wick", "Bones", forms=("BRUTE", "LEECH"), legend=legend)
            game.attack("wick", AT, "rival", "hit", "miss")
            hurt = self.lost("rival", "rival_brute", "rival_blade")
            self.assertGreater(hurt[0], 0)
            self.assertEqual(hurt[1] > 0, bool(legend))
            self.assertEqual(hurt[2], 0)
            game.close()

    def test_b65_a_shellcracker_ignores_half_the_defense(self) -> None:
        game = self.begin(wick=AT, rival=NEXT)
        game.set("rival", defense=9, resistance=6)
        self.assertEqual(self.gains(forms=("SHELLCRACKER",)), (4, 0, 0))
        self.assertEqual(self.gains(forms=("SHELLCRACKER",), legend=1), (9, 0, 0), "a legend ignores all of it")

    def test_b65_a_pinner_halves_their_next_steps(self) -> None:
        for legend, steps in ((0, 2), (1, 0)):
            with self.subTest(legend=legend):
                game = self.begin(wick=(7, 5), rival=(8, 5))
                self.beast("wick", "Bones", forms=("PINNER",), legend=legend)
                game.attack("wick", (7, 5), "rival", "hit", "miss")
                game.set("rival", power=0)
                game.stand("wick", (1, 1))
                rows = game.u32(symbol("gBmMapMovement"))
                game.point(*game.unit("rival").at)
                game.press("A", 40)
                costs = [cost for y in range(10) for cost in game.read(game.u32(rows + 4 * y), 15)]
                game.press("B", 40)
                self.assertEqual(max(c for c in costs if c < 120), steps)
                game.close()

    def test_b65_frenzied_is_a_swordmasters_critical(self) -> None:
        game = self.begin(wick=AT, rival=NEXT)
        self.assertEqual(self.gains(forms=("FRENZIED",)), (0, 15, 0))
        self.beast("wick", "Bones", forms=("FRENZIED",))
        damage = self.look("wick", AT, "rival")[0].damage
        game.set("rival", health=60, max_health=60)
        game.attack("wick", AT, "rival", "hit crit", "miss")
        self.assertEqual(60 - self.health("rival"), 3 * damage)

    def test_b57_a_legendary_frenzy_spreads(self) -> None:
        game = self.begin(wick=AT, rival=NEXT, rival_brute=(5, 4))
        self.beast("wick", "Bones", forms=("FRENZIED",), legend=1)
        game.set("rival", health=60, max_health=60)
        game.attack("wick", AT, "rival", "hit crit", "miss")
        self.assertGreater(self.lost("rival_brute")[0], 0)

    def test_b65_a_spitter_reaches_further_for_less(self) -> None:
        for kind, near in (("Bones", 1), ("Eye", 2)):
            for legend, reach in ((0, near + 1), (1, near + 2)):
                with self.subTest(kind, legend=legend):
                    game = self.begin(wick=AT, rival=(3 + near, 4))
                    self.beast("wick", kind, forms=("SPITTER",), legend=legend)
                    here = self.look("wick", AT, "rival")[0].damage
                    game.stand("rival", (3 + reach, 4))
                    self.assertEqual(self.look("wick", AT, "rival")[0].damage, here - 2)
                    game.stand("rival", (4 + reach, 4))
                    self.assertNotIn("Attack", self.commands("wick", AT))
                    game.close()

    def test_b65_a_spitter_can_strike_from_there(self) -> None:
        for animations in (False, True):
            game = self.begin(animations, wick=AT, rival=(5, 4))
            self.beast("wick", "Hound", forms=("SPITTER",))
            game.attack("wick", AT, "rival", "hit")
            self.assertGreater(self.lost("rival")[0], 0)
            game.close()

    def test_b65_a_turncoat_always_wins_the_triangle(self) -> None:
        for weapon in ("SWORD_STEEL", "LANCE_STEEL", "AXE_STEEL"):
            for kind in ("Bones", "Spider", "Winged", "Eye"):
                with self.subTest(kind, weapon=weapon):
                    game = self.begin(wick=AT, rival=NEXT)
                    game.carry("rival", constant(f"ITEM_{weapon}"))
                    game.write(game.unit_address("rival") + 0x28, bytes([181] * 8))
                    game.set("rival", skill=0, speed=20)
                    self.beast("wick", kind, forms=("TURNCOAT",))
                    ours, theirs = self.look("wick", AT, "rival")
                    self.beast("wick", "Eye")
                    even = self.look("wick", AT, "rival")
                    self.assertEqual(theirs.hit, even[1].hit - 15)
                    self.assertTrue(theirs.strikes)
                    self.beast("wick", kind, forms=("TURNCOAT",), legend=1)
                    self.assertFalse(self.look("wick", AT, "rival")[1].strikes, "a legend isn't hit back")
                    game.close()

    def test_b65_a_turncoat_has_nothing_on_bows_and_magic(self) -> None:
        game = self.begin(wick=AT, rival=NEXT)
        game.carry("rival", constant("ITEM_ANIMA_FIRE"))
        game.write(game.unit_address("rival") + 0x28, bytes([181] * 8))
        self.assertEqual(self.gains(forms=("TURNCOAT",), legend=1), (0, 0, 0))
        self.assertTrue(self.look("wick", AT, "rival")[1].strikes)

    def test_b65_nasty_leaves_the_trouble_it_ate_once_a_turn(self) -> None:
        for legend in (0, 1):
            with self.subTest(legend=legend):
                game = self.begin(wick=AT, rival=NEXT, rival_brute=(2, 4), rival_blade=(12, 2))
                self.beast("wick", "Bones", forms=("NASTY",), trouble="blinded", legend=legend)
                game.attack("wick", AT, "rival", "hit", "miss")
                self.assertEqual(game.troubles("rival"), {"blinded"})
                game.write(game.unit_address("wick") + 12, bytes(4))
                game.attack("wick", AT, "rival_brute", "hit", "miss")
                self.assertEqual(game.troubles("rival_brute"), {"blinded"} if legend else frozenset())
                self.pass_quietly()
                game.stand("wick", AT)
                game.stand("rival_brute", (2, 4))
                game.attack("wick", AT, "rival_brute", "hit", "miss")
                self.assertIn("blinded", game.troubles("rival_brute"), "again on the next turn")
                game.close()

    def test_b65_runed_hits_resistance(self) -> None:
        game = self.begin(wick=AT, rival=NEXT)
        game.set("rival", defense=9, resistance=2)
        self.assertEqual(self.gains(forms=("RUNED",)), (7, 0, 0))

    def test_b57_magic_does_half_to_a_runed_legend(self) -> None:
        game = self.begin(wick=AT, rival=NEXT)
        game.carry("rival", constant("ITEM_ANIMA_FIRE"))
        game.write(game.unit_address("rival") + 0x28, bytes([181] * 8))
        game.set("rival", power=10)
        self.beast("wick", "Bones", forms=("RUNED",))
        whole = self.look("wick", AT, "rival")[1].damage
        self.beast("wick", "Bones", forms=("RUNED",), legend=1)
        self.assertEqual(self.look("wick", AT, "rival")[1].damage, (whole + 1) // 2)
        game.carry("rival", constant("ITEM_LANCE_STEEL"))
        self.assertEqual(self.gains(forms=("RUNED",), legend=1)[2], 0)

    def test_b65_a_leech_heals_half_and_a_legend_the_pack_too(self) -> None:
        for legend in (0, 1):
            game = self.begin(wick=AT, vey=(1, 7), lord=(1, 8), rival=NEXT)
            self.beast("vey", "Hound")
            self.beast("wick", "Bones", forms=("LEECH",), legend=legend)
            for who in ("wick", "vey", "lord"):
                game.set(who, health=10)
            game.attack("wick", AT, "rival", "hit", "miss")
            healed = self.lost("rival")[0] // 2
            self.assertEqual(self.health("wick"), 10 + healed)
            self.assertEqual(self.health("vey"), 10 + (healed if legend else 0))
            self.assertEqual(self.health("lord"), 10, "the noble is no beast")
            game.close()


class Eating(BeastFight):
    def no_pasts(self) -> None:
        """Wick and Vey are both Thieves here, and what a Thief takes hits harder once."""
        self.game.write(self.game.place("gPasts") + 1, bytes(2))

    def test_b63_b64_it_eats_what_its_move_ends_on(self) -> None:
        game = self.begin(wick=(2, 4), rival=(12, 2))
        self.beast("wick", "Hound")
        game.set("wick", health=10)
        self.lay("SWORD_SILVER", AT)
        game.act("wick", AT)
        game.settle()
        self.assertEqual(self.lies(), [])
        self.assertEqual(self.health("wick"), 10 + 14, "a third of 40")
        self.assertEqual(game.unit("wick").items, [(claws("Hound"), 3)])
        self.assertEqual(diet(game, "wick")["belly"], ["BRUTE"])

    def test_b63_it_can_eat_and_attack_in_the_same_turn(self) -> None:
        game = self.begin(wick=(2, 4), rival=NEXT)
        self.beast("wick", "Hound")
        self.lay("AXE_KILLER", AT)
        self.no_pasts()
        game.walk("wick", *AT)
        self.assertIn("Eat", game.menu())
        self.assertNotIn("Take", game.menu())
        game.screenshot("eat_command")
        game.choose("Eat")
        game.wait(60)
        self.assertEqual(tier(game, "wick"), 3)
        self.assertNotIn("Eat", game.menu())
        game.choose("Attack")
        game.press("A", 30)
        self.assertEqual(game.forecast()[0].damage, 5 + MIGHT[3] - 3)

    def test_b63_worse_food_never_makes_claws_worse(self) -> None:
        game = self.begin(wick=(2, 4), rival=(12, 2))
        self.beast("wick", "Hound", 4)
        self.lay("SWORD_STEEL", AT)
        game.act("wick", AT)
        self.assertEqual(tier(game, "wick"), 4)

    def test_b63_it_leaves_what_is_no_food_and_what_is_the_nobles(self) -> None:
        for item, owner in (("VULNERARY", 0), ("SWORD_STEEL", 1)):
            with self.subTest(item):
                game = self.begin(wick=(2, 4), rival=(12, 2))
                self.beast("wick", "Hound")
                self.lay(item, AT, uses=3, owner=owner)
                game.walk("wick", *AT)
                self.assertFalse({"Eat", "Take"} & set(game.menu()))
                game.choose("Wait")
                game.settle()
                self.assertEqual(self.lies(), [constant(f"ITEM_{item}")])
                self.assertEqual(len(game.unit("wick").items), 1)
                game.close()

    def test_b63_beasts_neither_trade_nor_drop_their_claws(self) -> None:
        game = self.begin(wick=AT, lord=(2, 4), vey=(3, 3), rival=NEXT)
        for who in ("wick", "vey"):
            self.beast(who, "Hound")
        for who in ("wick", "vey", "lord"):
            self.assertNotIn("Trade", self.commands(who))
        game.set("rival", power=30)
        game.set("wick", health=1)
        game.attack("wick", AT, "rival", "miss", "hit")
        self.assertEqual(self.health("wick"), 0)
        self.assertEqual(self.lies(), [])

    def test_b63_the_noble_feeds_a_beast_beside_them(self) -> None:
        game = self.begin(wick=AT, lord=(2, 4), rival=(12, 2))
        self.beast("wick", "Spider")
        game.set("wick", health=10)
        lord = game.unit_address("lord")
        steel, killer = constant("ITEM_SWORD_STEEL"), constant("ITEM_LANCE_KILLER")
        game.write(lord + 30, bytes([steel, 20, killer, 20]).ljust(10, b"\0"))
        self.hand(1, AT)
        self.assertEqual(game.unit("lord").items, [(steel, 20)])
        self.assertEqual((self.health("wick"), tier(game, "wick")), (24, 3))
        self.assertEqual(diet(game, "wick")["belly"], ["FRENZIED"])
        self.assertTrue(game.unit("lord").state & 2, "it costs their attack")

    def test_b63_only_the_beastmaster_and_only_beside(self) -> None:
        game = self.begin(wick=AT, lord=(1, 4), rival=(12, 2))
        self.beast("wick", "Spider")
        two = bytes([constant("ITEM_SWORD_STEEL"), 30, constant("ITEM_SWORD_STEEL"), 30])
        game.write(game.unit_address("lord") + 30, two.ljust(10, b"\0"))  # their last weapon isn't food
        self.assertNotIn("Feed", self.commands("lord"))
        self.assertIn("Feed", self.commands("lord", (2, 4)))
        self.assertNotIn("Feed", self.commands("wick"))
        game.screenshot("feed")

    def test_b63_medicine_goes_to_a_beast_too(self) -> None:
        for item, uses, health, left in (("VULNERARY", 3, 24, 2), ("ELIXIR", 1, 40, 0)):
            with self.subTest(item):
                game = self.begin(wick=AT, lord=(2, 4), rival=(12, 2))
                self.beast("wick", "Spider")
                game.set("wick", health=10)
                game.write(
                    game.unit_address("lord") + 30,
                    bytes([ELIXIR if item == "ELIXIR" else constant(f"ITEM_{item}"), uses]).ljust(10, b"\0"),
                )
                self.hand(0, AT)
                self.assertEqual(self.health("wick"), health)
                self.assertEqual([n for _, n in game.unit("lord").items], [left] if left else [])
                self.assertEqual(diet(game, "wick")["belly"], [])
                game.close()

    def test_b63_a_raw_steak_heals_half_and_costs_nothing(self) -> None:
        game = self.begin(wick=AT, lord=(2, 4), rival=(12, 2))
        self.beast("wick", "Spider")
        game.set("wick", health=10)
        game.write(game.unit_address("lord") + 30, bytes([constant("ITEM_RAW_STEAK"), 1]).ljust(10, b"\0"))
        self.hand(0, AT, ends=False)
        self.assertEqual((self.health("wick"), game.unit("lord").items), (30, []))
        self.assertFalse(game.unit("lord").state & 2, "the noble can still act")
        self.assertIn("Wait", game.menu())
        game.screenshot("steak")

    def test_b49_a_spare_hand_gives_the_first_medicine_for_free(self) -> None:
        game = self.begin(wick=AT, lord=(2, 4), rival=(12, 2))
        self.beast("wick", "Spider")
        game.set("wick", health=10)
        things = bytes([constant("ITEM_VULNERARY"), 3, constant("ITEM_SPARE_HAND"), 1])
        game.write(game.unit_address("lord") + 30, things.ljust(10, b"\0"))
        self.hand(0, AT, ends=False)
        self.assertEqual((self.health("wick"), game.unit("lord").items[0][1]), (24, 2))
        self.assertFalse(game.unit("lord").state & 2, "the noble can still act")
        self.assertIn("Wait", game.menu())
        self.assertNotIn("Feed", game.menu(), "no second item in the same turn")

    def test_b49_a_tall_plume_feeds_across_a_corner(self) -> None:
        game = self.begin(wick=(3, 5), lord=(2, 4), rival=(12, 2))
        self.beast("wick", "Spider")
        game.set("wick", health=10)
        things = bytes([constant("ITEM_VULNERARY"), 3, constant("ITEM_TALL_PLUME"), 1])
        game.write(game.unit_address("lord") + 30, things.ljust(10, b"\0"))
        self.hand(0, (3, 5))
        self.assertEqual(self.health("wick"), 24)

    def test_b65_eating_in_a_fight_changes_no_form(self) -> None:
        game = self.begin(wick=(2, 4), rival=(12, 2))
        self.beast("wick", "Hound", forms=("LEECH",))
        self.lay("AXE_HAMMER", AT)
        game.act("wick", AT)
        self.assertEqual(diet(game, "wick")["forms"], ["LEECH"])
        self.assertEqual(diet(game, "wick")["borrowed"], "")

    def test_b96_the_dragonstone_lends_the_form_of_each_meal(self) -> None:
        game = self.begin(wick=(2, 4), rival=NEXT)
        self.beast("wick", "Bones", 5, forms=("LEECH",), stone=True)
        self.no_pasts()
        before = self.look("wick", AT, "rival")[0]
        for item, form, more in (("SWORD_STEEL", "BRUTE", 3), ("SWORD_KILLER", "FRENZIED", 0)):
            self.lay(item, (3, 4))
            game.write(game.unit_address("wick") + 12, bytes(4))
            game.stand("wick", (2, 4))
            game.act("wick", AT)
            game.settle()
            game.write(game.unit_address("wick") + 12, bytes(4))
            self.assertEqual(diet(game, "wick")["borrowed"], form)
            self.assertEqual(diet(game, "wick")["forms"], ["LEECH"])
            self.assertEqual(self.look("wick", AT, "rival")[0].damage, before.damage + more)

    def test_b63_the_thief_in_a_dead_one_bites_harder_after_a_meal(self) -> None:
        game = self.begin(wick=(2, 4), rival=NEXT)
        self.beast("wick", "Spider")
        before = self.look("wick", AT, "rival")[0].damage
        game.write(game.place("gPasts") + 1, bytes([1 << 3, 1 << 3]))  # three Thieves
        self.lay("SWORD_STEEL", AT)
        game.walk("wick", *AT)
        game.choose("Eat")
        game.wait(60)
        game.choose("Attack")
        game.press("A", 30)
        self.assertGreater(game.forecast()[0].damage, before)


if __name__ == "__main__":
    unittest.main()


class BeastStats(BeastFight, Numbers):
    def test_b63_what_a_beast_ate_is_on_its_stat_screen(self) -> None:
        self.begin(wick=(3, 4), lord=(1, 4), rival=(12, 2))
        self.beast("wick", "Hound", belly=("BRUTE", "SHELLCRACKER"), forms=("BRUTE",))
        self.assertEqual(self.shown("wick", "beast"), [True, True, True])
        self.beast("wick", "Hound")
        self.assertEqual(self.shown("wick", "beast_hungry"), [True, True, False])


class Portrait(keeping.BeastFight):
    def test_b63_a_beast_has_no_broken_face_beside_its_claws(self) -> None:
        for kind in ("Hound", "Spider", "Dead one", "Bones", "Eye", "Winged", "Horned"):
            with self.subTest(kind):
                game = self.begin(wick=(3, 4), rival=(4, 4))
                self.beast("wick", kind)
                game.walk("wick", 3, 4)
                game.write(game.unit_address("wick"), struct.pack("<I", symbol("gCharacterData") + (BEAST - 1) * 52))
                game.choose("Attack")
                game.wait(30)
                game.screenshot(f"fixes5_claws_{kind[:4]}")
                face = game.u32(symbol("gFaces"))
                self.assertTrue(face, "the game closes one when the window goes")
                self.assertTrue(game.u32(face + 0x30) & 1 << 14, "it is drawn")
                self.assertEqual([s for s in sprites(game) if s[2] >= 0x300 and s[2] < 0x380 and s[1] < 160], [])
                game.press("B", 20)
                self.assertIn("Attack", game.menu())
                game.close()

    def test_people_keep_their_faces(self) -> None:
        game = self.begin(wick=(3, 4), rival=(4, 4))
        game.walk("wick", 3, 4)
        game.choose("Attack")
        game.wait(30)
        self.assertFalse(game.u32(game.u32(symbol("gFaces")) + 0x30) & 1 << 14)
