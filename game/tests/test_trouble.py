"""Troubles and the tricks that cause them, in the real game: B51, B91, B92 and B93.

The fight is [fight.tricks] in tables/trouble.toml. Vey is an Enchanter there and Moth a Hexer. All rivals have 40
health and no power.
"""

import unittest
from typing import cast

from fighting import TROUBLES, Fight

from game import SHOTS, constant, symbol

OURS = ("lord", "vey", "moth", "wick")
RIVALS = ("captain", "rival", "rival_brute", "rival_archer", "rival_blade")
HEALTH = 40
SNARE, SPIKES = 1, 2


class Tricks(unittest.TestCase):
    def begin(self, *who: str, animations: bool = False) -> Fight:
        """Only these are there."""
        self.game = cast(Fight, Fight.start("tricks", animations))
        self.addCleanup(self.game.close)
        self.game.is_captain("captain", False)
        self.game.remove(*(one for one in (*OURS, *RIVALS) if one not in who))
        return self.game

    def health(self, who: str) -> int:
        """0 for a rival who fell and left."""
        number = constant(f"PID_{who.upper()}")
        return next((u.health for u in self.game.units() if u.person == number and u.alive), 0)

    @property
    def roar(self) -> int:
        return self.game.read(self.game.place("gCrowd"), 1)[0]

    @roar.setter
    def roar(self, value: int) -> None:
        self.game.write(self.game.place("gCrowd"), bytes([value]))

    def wait(self, who: str) -> None:
        """Their turn, without going anywhere. What troubles did meanwhile is shown after it."""
        self.game.act(who, self.game.unit(who).at)
        self.game.settle()

    def pick(self, command: str, which: str, at: tuple[int, int]) -> None:
        """An enchantment or a curse, with the menu of whoever does it open."""
        self.game.choose(command)
        self.game.choose(which)
        for _ in range(12):
            if self.pointed_at() == at:
                self.game.press("A", 30)
                self.game.settle()
                return
            self.game.press("R", 12)
        raise AssertionError(f"nothing to point at on {at}")

    def pointed_at(self) -> tuple[int, int]:
        proc = self.game.find_proc("gProcScr_TargetSelection")
        assert proc, "nobody is choosing a target"
        target = self.game.u32(proc + 0x30)
        x, y = self.game.read(target, 2)
        return x, y

    def targets(self) -> set[tuple[int, int]]:
        found = set()
        for _ in range(12):
            found.add(self.pointed_at())
            self.game.press("R", 12)
        return found


class Each(Tricks):
    """What each trouble does, whoever caused it."""

    def test_b51_held_and_frozen_stop_them_for_one_turn(self) -> None:
        for trouble in ("held", "frozen"):
            with self.subTest(trouble):
                game = self.begin("lord", "rival")
                game.stand("lord", (1, 1))
                game.stand("rival", (9, 8))
                game.trouble("rival", trouble)
                self.assertEqual(game.troubles("rival"), {trouble})
                game.end_turn()
                self.assertEqual(game.unit("rival").at, (9, 8), "stuck")
                self.assertEqual(game.troubles("rival"), set())
                game.end_turn()
                self.assertNotEqual(game.unit("rival").at, (9, 8), "free again")

    def test_b51_stuck_rivals_still_strike_who_is_beside_them_and_are_always_hit(self) -> None:
        game = self.begin("lord", "rival")
        game.stand("lord", (4, 4))
        game.stand("rival", (5, 4))
        game.set("rival", power=20, skill=31)
        game.set("lord", max_health=60, health=60)
        plain, _ = game.aim("lord", (4, 4), "rival")
        self.assertLess(plain.hit, 100)
        for _ in range(4):
            game.press("B", 40)
        game.trouble("rival", "frozen")
        ours, _ = game.aim("lord", (4, 4), "rival")
        self.assertEqual(ours.hit, 100)
        for _ in range(4):
            game.press("B", 40)
        game.pass_turn("hit", "miss")
        self.assertLess(self.health("lord"), 60)

    def test_b51_burning_hurts_as_their_next_two_turns_begin(self) -> None:
        game = self.begin("lord", "rival")
        game.stand("lord", (1, 1))
        game.stand("rival", (13, 8))
        game.trouble("rival", "burning")
        game.trouble("rival", "burning")  # doesn't add up
        self.assertEqual(self.health("rival"), HEALTH)
        for left in (35, 30, 30):
            game.stand("rival", (13, 8))
            game.end_turn()
            self.assertEqual(self.health("rival"), left)
        self.assertEqual(game.troubles("rival"), set())

    def test_b51_a_shock_jumps_to_the_nearest_of_their_own_and_no_further(self) -> None:
        game = self.begin("lord", "rival", "rival_brute", "rival_archer", "captain")
        game.stand("lord", (1, 1))
        game.stand("rival", (11, 4))
        game.stand("rival_brute", (11, 5))
        game.stand("rival_archer", (11, 6))  # two away from the first, and next to the second
        game.stand("captain", (5, 8))
        game.trouble("rival", "shocked")
        self.wait("lord")
        self.assertEqual(
            [self.health(who) for who in ("rival", "rival_brute", "rival_archer", "captain")], [40, 35, 40, 40]
        )
        self.assertEqual((game.troubles("rival"), game.troubles("rival_brute")), ({"shocked"}, {"shocked"}))
        self.assertEqual(game.troubles("rival_archer"), set())

    def test_b51_a_shock_with_nobody_near_goes_nowhere(self) -> None:
        game = self.begin("lord", "rival", "rival_brute")
        game.stand("lord", (1, 1))
        game.stand("rival", (11, 4))
        game.stand("rival_brute", (11, 7))
        game.trouble("rival", "shocked")
        self.wait("lord")
        self.assertEqual((self.health("rival"), self.health("rival_brute")), (40, 40))

    def test_b51_cracked_takes_five_more_from_every_hit_for_two_turns(self) -> None:
        game = self.begin("lord", "rival")
        game.stand("lord", (4, 4))
        damage = []
        game.trouble("rival", "cracked")
        for _ in range(3):
            game.stand("lord", (4, 4))
            game.stand("rival", (5, 4))
            game.set_state("rival", "braced", 0)
            ours, _ = game.aim("lord", (4, 4), "rival")
            damage.append(ours.damage)
            for _ in range(4):
                game.press("B", 40)
            game.stand("rival", (13, 8))
            game.end_turn()
        self.assertEqual([damage[0] - damage[2], damage[1] - damage[2]], [5, 5])

    def test_b51_blinded_hits_for_half(self) -> None:
        game = self.begin("lord", "rival")
        game.stand("rival", (5, 4))
        game.set("rival", power=20)
        _, before = game.aim("lord", (4, 4), "rival")
        for _ in range(4):
            game.press("B", 40)
        game.trouble("rival", "blinded")
        _, after = game.aim("lord", (4, 4), "rival")
        self.assertEqual(after.damage, (before.damage + 1) // 2)

    def test_b51_lured_goes_past_the_others_for_whoever_did_it(self) -> None:
        game = self.begin("lord", "moth", "rival")
        game.stand("rival", (9, 5))
        game.set("rival", power=20)
        game.stand("lord", (9, 7))
        game.set("lord", health=1)  # who could resist?
        game.stand("moth", (5, 2))
        game.trouble("rival", "lured", by="moth")
        game.pass_turn("miss", "miss")
        self.assertEqual(self.health("lord"), 1)
        x, y = game.unit("rival").at
        self.assertLess(abs(x - 5) + abs(y - 2), 7, "closer to Moth")

    def test_b51_a_lure_ends_with_whoever_did_it(self) -> None:
        game = self.begin("lord", "moth", "rival")
        game.stand("rival", (9, 5))
        game.set("rival", power=20, skill=31)
        game.stand("lord", (9, 7))
        game.stand("moth", (1, 1))
        game.set("lord", max_health=60, health=60)
        game.trouble("rival", "lured", by="moth")
        game.write(game.unit_address("moth") + 0x0C, b"\x05\0\0\0")
        game.pass_turn("hit", "miss")
        self.assertLess(self.health("lord"), 60)

    def test_b51_a_snare_an_enchanted_trap_and_a_blow_leave_the_same(self) -> None:
        """Three causes of held or frozen. Each stops the rival for the next turn of theirs, no longer."""
        game = self.begin("lord", "vey", "rival")
        game.stand("lord", (1, 1))
        game.stand("vey", (1, 8))
        game.stand("rival", (7, 3))  # one way out, over (7, 2)
        game.call("Trap_Hide", 7, 2, SNARE, game.unit_address("lord"))
        game.end_turn()
        self.assertEqual((game.unit("rival").at, game.troubles("rival")), ((7, 2), {"held"}))
        game.end_turn()
        self.assertEqual((game.unit("rival").at, game.troubles("rival")), ((7, 2), set()))
        game.end_turn()
        self.assertNotEqual(game.unit("rival").at, (7, 2))
        game.stand("rival", (7, 3))
        game.call("Trap_Hide", 7, 2, SPIKES, game.unit_address("lord"))
        game.call("Trap_Enchant", 7, 2, 2, game.unit_address("vey"))
        game.end_turn()
        self.assertEqual((game.unit("rival").at, game.troubles("rival")), ((7, 2), {"frozen"}))
        game.end_turn()
        self.assertEqual((game.unit("rival").at, game.troubles("rival")), ((7, 2), set()))
        game.end_turn()
        self.assertNotEqual(game.unit("rival").at, (7, 2))

    def test_b51_troubles_are_still_there_after_switching_off(self) -> None:
        game = self.begin("lord", "moth", "rival")
        game.stand("rival", (13, 8))
        game.trouble("rival", "burning", "lured", by="moth")
        game.trouble("moth", "cracked", "shocked", "blinded")
        self.wait("lord")
        game.power_cycle()
        game.leave_title()
        game.wait_for_turn()
        self.assertEqual(game.troubles("rival"), {"burning", "lured"})
        self.assertEqual(game.troubles("moth"), {"cracked", "shocked", "blinded"})

    def test_b51_a_captain_is_stopped_dead_only_once(self) -> None:
        game = self.begin("lord", "captain")
        game.stand("lord", (1, 8))
        game.is_captain("captain", True)
        after = []
        for _ in range(2):
            game.stand("captain", (7, 3))
            game.call("Trap_Hide", 7, 2, SNARE, game.unit_address("lord"))
            game.end_turn()
            after.append((game.unit("captain").at, game.troubles("captain")))
            game.end_turn()
            game.end_turn()
        self.assertEqual(after, [((7, 2), {"held"}), ((7, 2), set())])

    def test_b51_frost_on_our_turn_costs_a_captain_only_one_turn(self) -> None:
        game = self.begin("lord", "captain")
        game.is_captain("captain", True)
        stayed = []
        for _ in range(3):
            game.stand("lord", (1, 1))
            game.stand("captain", (9, 8))
            game.trouble("captain", "frozen", "frozen")  # two hits in one turn are no shorter than one
            self.assertEqual(game.troubles("captain"), {"frozen"}, "it still counts, until their turn")
            game.end_turn()
            stayed.append(game.unit("captain").at == (9, 8))
            self.assertEqual(game.troubles("captain"), set())
        self.assertEqual(stayed, [True, False, False])

    def test_b51_fire_can_finish_the_last_rival(self) -> None:
        game = self.begin("lord", "rival")
        game.stand("rival", (13, 8))
        game.set("rival", health=5)
        game.trouble("rival", "burning")
        game.point(*game._empty_spot())
        game.press("A", 40)
        game.choose("End")
        for _ in range(80):
            game.press("A", 12)
            if game.message == "BOUT_WON":
                return
        game.screenshot("never_won")
        self.fail(f"the bout never ended. Last words: {game.message}")

    def test_b51_fire_can_finish_one_of_ours_and_the_turn_goes_on(self) -> None:
        game = self.begin("lord", "moth", "rival")
        game.stand("rival", (13, 8))
        game.set("moth", health=5)
        game.trouble("moth", "burning")
        game.end_turn()
        self.assertEqual(self.health("moth"), 0)
        self.wait("lord")


class Curses(Tricks):
    def test_b91_a_curse_takes_the_whole_turn(self) -> None:
        for word, trouble in (("Crack", "cracked"), ("Blind", "blinded"), ("Lure", "lured")):
            with self.subTest(word):
                game = self.begin("lord", "moth", "rival")
                game.stand("rival", (8, 2))
                game.walk("moth", 6, 2)
                self.pick("Curse", word, (8, 2))
                self.assertEqual(game.troubles("rival"), {trouble})
                self.assertEqual(self.health("rival"), HEALTH)
                self.assertEqual(game.unit("moth").at, (6, 2))
                self.assertTrue(game.unit("moth").state & 2, "in place of attacking")

    def test_b91_a_curse_reaches_three_tiles(self) -> None:
        game = self.begin("lord", "moth", "rival", "rival_brute")
        game.stand("rival", (8, 2))
        game.stand("rival_brute", (5, 7))  # four away
        game.walk("moth", 5, 3)
        self.assertNotIn("Curse", game.menu(), "nobody within three")
        for _ in range(3):
            game.press("B", 30)
        game.walk("moth", 6, 2)
        game.choose("Curse")
        game.choose("Blind")
        self.assertEqual(self.targets(), {(8, 2)})

    def test_b91_only_a_hexer_curses_and_only_an_enchanter_enchants(self) -> None:
        game = self.begin(*OURS, "rival")
        game.stand("rival", (7, 1))
        for who, commands in (("lord", set()), ("vey", {"Enchant"}), ("moth", {"Curse"}), ("wick", set())):
            game.stand(who, (5, 1))
            game.walk(who, 5, 1)
            self.assertEqual(set(game.menu()) & {"Enchant", "Curse"}, commands, who)
            for _ in range(3):
                game.press("B", 30)
            game.stand(who, (1, 3 + game.unit(who).slot))

    def test_b91_backing_out_costs_nothing(self) -> None:
        game = self.begin("lord", "moth", "rival")
        game.stand("rival", (8, 2))
        game.walk("moth", 6, 2)
        game.choose("Curse")
        game.choose("Lure")
        game.press("B", 40)
        self.assertIn("Curse", game.menu())
        game.choose("Curse")
        game.press("B", 40)
        self.assertIn("Curse", game.menu())
        self.assertIn("Wait", game.menu())
        self.assertEqual(game.troubles("rival"), set())


class Enchantments(Tricks):
    def enchant(self, element: str) -> Fight:
        """On the noble's sword, with a rival beside them and one behind that."""
        game = self.begin("lord", "vey", "rival", "rival_brute")
        game.stand("lord", (4, 4))
        game.set("lord", max_health=60, health=60)
        game.stand("rival", (5, 5))
        game.stand("rival_brute", (6, 6))
        game.walk("vey", 3, 3)
        self.pick("Enchant", element, (4, 4))
        self.assertTrue(game.unit("vey").state & 2, "in place of attacking")
        return game

    def test_b91_two_hits_do_two_more_and_leave_the_trouble(self) -> None:
        for element, trouble in (("Fire", "burning"), ("Frost", "frozen"), ("Spark", "shocked")):
            with self.subTest(element):
                game = self.enchant(element)
                game.set("lord", speed=0)
                game.trouble("rival", "held")  # so that they are there next turn
                game.trouble("rival_brute", "held")
                ours, _ = game.aim("lord", (4, 5), "rival")
                game.strike("sure", "miss")
                self.assertIn(trouble, game.troubles("rival"))
                self.assertEqual(self.health("rival"), HEALTH - ours.damage)
                self.assertEqual(self.health("rival_brute"), HEALTH - (5 if element == "Spark" else 0))

                hits = [ours.damage]
                for _ in range(2):
                    game.set("rival", health=HEALTH)
                    game.call("Trouble_EndAll", game.unit_address("rival"))
                    game.trouble("rival", "held")
                    game.pass_turn("miss", "miss")
                    game.set_state("rival", "braced", 0)
                    game.set_state("rival", "offBalance", 0)
                    ours, _ = game.aim("lord", (4, 5), "rival")
                    hits.append(ours.damage)
                    game.strike("hit", "miss")
                    self.assertEqual(trouble in game.troubles("rival"), len(hits) == 2)
                self.assertEqual([hits[0] - hits[2], hits[1] - hits[2]], [2, 2])

    def test_b91_a_miss_uses_nothing_up(self) -> None:
        game = self.enchant("Fire")
        game.set("lord", speed=0)
        first, _ = game.aim("lord", (4, 5), "rival")
        game.strike("miss", "miss")
        self.assertEqual(game.troubles("rival"), set())
        game.set("rival", speed=0)
        game.stand("rival", (5, 5))
        game.trouble("rival", "held")
        game.end_turn()
        game.set_state("rival", "braced", 0)
        again, _ = game.aim("lord", (4, 5), "rival")
        self.assertEqual(again.damage, first.damage)

    def test_b91_a_trap_within_three_tiles_can_be_enchanted_and_goes_off_all_around(self) -> None:
        game = self.begin("lord", "vey", "wick", "rival", "rival_brute", "rival_archer")
        game.stand("lord", (1, 1))
        game.stand("wick", (1, 2))
        game.stand("rival", (7, 3))
        game.stand("rival_brute", (8, 2))
        game.stand("rival_archer", (9, 2))
        for who in ("rival_brute", "rival_archer"):
            game.trouble(who, "held")
        game.call("Trap_Hide", 7, 2, SPIKES, game.unit_address("wick"))
        game.call("Trap_Hide", 11, 6, SPIKES, game.unit_address("wick"))
        game.walk("vey", 5, 3)
        game.choose("Enchant")
        game.choose("Fire")
        self.assertEqual(self.targets(), {(5, 3), (7, 2)}, "not the far one, nor anyone too far away")
        for _ in range(3):
            if self.pointed_at() == (7, 2):
                break
            game.press("R", 12)
        game.press("A", 30)
        game.settle()
        game.stand("vey", (1, 3))
        self.assertEqual(game.troubles("rival"), set())
        game.end_turn()
        self.assertEqual(self.health("rival"), HEALTH - 9)
        self.assertIn("burning", game.troubles("rival"))
        self.assertIn("burning", game.troubles("rival_brute"), "right beside it")
        self.assertNotIn("burning", game.troubles("rival_archer"))
        self.assertEqual((self.health("lord"), game.troubles("wick")), (game.unit("lord").max_health, set()))

    def test_b91_a_trap_stays_enchanted_after_switching_off(self) -> None:
        game = self.begin("lord", "vey", "rival")
        game.stand("lord", (1, 1))
        game.stand("rival", (7, 3))
        game.call("Trap_Hide", 7, 2, SPIKES, game.unit_address("lord"))
        game.walk("vey", 5, 3)
        self.pick("Enchant", "Fire", (7, 2))
        game.power_cycle()
        game.leave_title()
        game.wait_for_turn()
        game.stand("vey", (1, 3))
        game.end_turn()
        self.assertIn("burning", game.troubles("rival"))


class Undone(Tricks):
    def test_b92_the_third_different_one_undoes_a_rival(self) -> None:
        game = self.begin("lord", "moth", "rival")
        game.write(game.place("gPasts") + 1, b"\0")  # two Performers would get one more roar
        game.stand("rival", (8, 2))
        game.trouble("rival", "cracked", "blinded", "cracked")
        self.assertEqual(game.troubles("rival"), {"cracked", "blinded"}, "the same twice counts once")
        self.roar = 3
        game.walk("moth", 6, 2)
        self.pick("Curse", "Lure", (8, 2))
        self.assertEqual(self.health("rival"), HEALTH - 14)
        self.assertEqual(game.troubles("rival"), set(), "they start clean")
        self.assertEqual(self.roar, 5)

    def test_b92_held_and_frozen_are_two(self) -> None:
        game = self.begin("lord", "rival")
        game.stand("rival", (13, 8))
        game.trouble("rival", "held", "frozen", "burning")
        self.wait("lord")
        self.assertEqual((self.health("rival"), game.troubles("rival")), (HEALTH - 14, set()))

    def test_b92_a_spark_can_undo_the_one_it_jumps_to(self) -> None:
        game = self.begin("lord", "rival", "rival_brute")
        game.stand("rival", (13, 8))
        game.stand("rival_brute", (12, 8))
        game.trouble("rival_brute", "held", "cracked")
        game.trouble("rival", "shocked")
        self.wait("lord")
        self.assertEqual((self.health("rival_brute"), game.troubles("rival_brute")), (HEALTH - 5 - 14, set()))
        self.assertEqual((self.health("rival"), game.troubles("rival")), (HEALTH, {"shocked"}))

    def test_b92_it_can_finish_the_last_rival(self) -> None:
        game = self.begin("lord", "moth", "rival")
        game.stand("rival", (8, 2))
        game.set("rival", health=14)
        game.trouble("rival", "cracked", "blinded")
        game.walk("moth", 6, 2)
        self.pick("Curse", "Lure", (8, 2))
        for _ in range(60):
            if game.message == "BOUT_WON":
                return
            game.press("A", 12)
        self.fail(f"the bout never ended. Last words: {game.message}")

    def test_b92_ours_never_come_undone(self) -> None:
        game = self.begin("lord", "moth", "rival")
        game.stand("rival", (13, 8))
        before = self.health("moth")
        game.trouble("moth", "held", "cracked", "blinded", "frozen")
        self.wait("lord")
        self.assertEqual(self.health("moth"), before)
        self.assertEqual(game.troubles("moth"), {"held", "cracked", "blinded", "frozen"})


class Growing(Tricks):
    def harm(self, won: int) -> list[int]:
        """Undoing, burning and spikes in the bout after so many wins of a run."""
        game = cast(Fight, Fight())
        self.addCleanup(game.close)
        game.wait(400)
        game.start_run(3, "READY", won)
        game.wait_for_turn()
        return [game.call("Harm_Now", constant(name)) for name in ("UNDONE_DAMAGE", "BURNING_DAMAGE", "SPIKES_DAMAGE")]

    def test_b93_fixed_damage_grows_with_the_circuit(self) -> None:
        self.assertEqual(self.harm(0), [14, 5, 9])
        self.assertEqual(self.harm(3), [21, 8, 14])
        self.assertEqual(self.harm(6), [28, 10, 18])

    def test_b93_a_rival_in_the_second_circuit_burns_for_more(self) -> None:
        game = cast(Fight, Fight())
        self.addCleanup(game.close)
        game.wait(400)
        game.start_run(3, "READY", 3)
        game.wait_for_turn()
        who = next(u for u in game.units("red") if u.alive)
        address = symbol("gUnitArrayRed") + (who.slot - 0x81) * 0x48
        game.call("Trouble_Give", address, TROUBLES["burning"][0], 0)
        game.point(*game._empty_spot())
        game.press("A", 40)
        game.choose("End")
        for _ in range(200):
            if game.side == 0x80 and game.read(address + 0x13, 1)[0] != who.health:
                break
            game.wait(3)
        self.assertEqual(game.read(address + 0x13, 1)[0], who.health - 8)


class Looks(Tricks):
    """What is on the screen. The pictures are in build/shots."""

    def test_b51_the_stat_screen_names_the_trouble(self) -> None:
        game = self.begin("lord", "vey", "rival", "rival_brute")
        game.stand("rival", (8, 4))
        game.stand("rival_brute", (8, 6))
        game.trouble("rival", "cracked")
        game.trouble("rival_brute", "cracked", "blinded")
        said = [game.call("Trouble_Name", game.unit_address(who)) for who in ("rival", "rival_brute")]
        self.assertTrue(all(said))
        for who, line in (("rival", "CRACKED"), ("rival_brute", "SEVERAL")):
            game.point(*game.unit(who).at)
            game.hold("r", 3)
            game.wait(60)
            game.screenshot(f"trouble_stats_{line.lower()}")
            game.press("B", 60)
        self.assertTrue(
            (SHOTS / "trouble_stats_several.png").exists() or (SHOTS / "trouble_stats_several.ppm").exists()
        )


if __name__ == "__main__":
    unittest.main()
