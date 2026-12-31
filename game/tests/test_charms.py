"""Charms and trading places, in the real game: B49 and B99, and the small print of docs/arena/CHARMS.md.

The fight is [fight.tricks] in tables/trouble.toml. Everybody gets the same plain numbers, so that whatever differs is
the charm.
"""

import struct
import unittest
from typing import cast
from unittest import mock

from building import CHANTS
from fighting import Fight
from resting import Rest, hold, item, pick, rack, wait_page

from game import TITLE, constant, symbol

OURS = ("lord", "vey", "moth", "wick")
RIVALS = ("captain", "rival", "rival_brute", "rival_archer", "rival_blade")
PLAIN = {"max_health": 40, "health": 40, "power": 5, "skill": 5, "speed": 5, "defense": 2, "resistance": 2}
SWORD = 8  # what steel adds to power
HIT = 5 + SWORD - 2
RANKS = 0x28
UNSELECTABLE = 2
BIG_BOUT = 6
FRONT = (7, 1)  # nothing but sand around


def beside(at: tuple[int, int], dx: int, dy: int = 0) -> tuple[int, int]:
    return at[0] + dx, at[1] + dy


class Bout(unittest.TestCase):
    def begin(self, places: dict[str, tuple[int, int]], animations: bool = False) -> Fight:
        """Only these are there, each with a steel sword and nothing else."""
        self.game = cast(Fight, Fight.start("tricks", animations))
        self.addCleanup(self.game.close)
        self.game.is_captain("captain", False)
        self.game.remove(*(one for one in (*OURS, *RIVALS) if one not in places))
        for who in places:  # out of each other's way first
            x, y = self.game.unit(who).at
            self.game.write(self.game.u32(self.game.u32(symbol("gBmMapUnit")) + 4 * y) + x, b"\0")
        for who, at in places.items():
            self.game.stand(who, at)
            self.game.set(who, **PLAIN)
            self.game.write(self.game.unit_address(who) + RANKS, bytes([181] * 8))
            self.give(who)
        self.point_at_ease()
        return self.game

    def point_at_ease(self) -> None:
        self.game.press("D", 8)
        self.game.press("U", 8)

    def give(self, who: str, *things: str | tuple[str, int], weapon: str = "SWORD_STEEL") -> None:
        """A weapon and these, each with its uses or with one."""
        pairs = [(one, 1) if isinstance(one, str) else one for one in things]
        hold(self.game, who, (item(weapon), 15), *((item(name), uses) for name, uses in pairs))

    def lost(self, who: str) -> int:
        return PLAIN["health"] - self.health(who)

    def health(self, who: str) -> int:
        number = constant(f"PID_{who.upper()}")
        return next((u.health for u in self.game.units() if u.person == number and u.alive), 0)

    @property
    def roar(self) -> int:
        return self.game.read(self.game.place("gCrowd"), 1)[0]

    @roar.setter
    def roar(self, value: int) -> None:
        self.game.write(self.game.place("gCrowd"), bytes([value]))

    def target(self, who: str) -> None:
        """While choosing someone on the map: point at them and say yes."""
        self.target_at(self.game.unit(who).at)

    def target_at(self, at: tuple[int, int]) -> None:
        for _ in range(12):
            if self.pointed_at() == at:
                self.game.press("A", 30)
                return
            self.game.press("R", 12)
        raise AssertionError(f"nothing to point at on {at}")

    def pointed_at(self) -> tuple[int, int]:
        proc = self.game.find_proc("gProcScr_TargetSelection")
        assert proc, "nobody is being chosen"
        x, y = self.game.read(self.game.u32(proc + 0x30), 2)
        return x, y

    def wait_for_menu(self) -> None:
        for _ in range(60):
            if self.game.find_proc("sProc_Menu"):
                break
            self.game.wait(10)
        self.game.wait(20)

    def commands(self, who: str, at: tuple[int, int] | None = None) -> list[str]:
        self.game.walk(who, *(at or self.game.unit(who).at))
        return self.game.menu()

    def job(self, who: str, job: str) -> None:
        at = symbol("gClassData") + (constant(f"JOB_{job}") - 1) * 84
        self.game.write(self.game.unit_address(who) + 4, struct.pack("<I", at))


class Numbers(Bout):
    def forecast(self, charm: str, **change: int) -> int:
        self.begin({"lord": beside(FRONT, -1), "rival": FRONT})
        self.give("lord", charm)
        return self.game.aim("lord", beside(FRONT, -1), "rival")[0].damage

    def test_b49_a_charm_counts_only_while_carried(self) -> None:
        fight = self.begin({"lord": beside(FRONT, -1), "wick": (3, 8), "rival": FRONT})
        fight.write(fight.place("gSparedCount"), b"\2")
        self.give("wick", "BROKEN_CHAIN")
        self.assertEqual(fight.aim("lord", beside(FRONT, -1), "rival")[0].damage, HIT)

    def test_broken_chain_counts_spared_captains_up_to_three(self) -> None:
        for spared, more in ((0, 0), (2, 2), (5, 3)):
            with self.subTest(spared=spared):
                fight = self.begin({"lord": beside(FRONT, -1), "rival": FRONT})
                fight.write(fight.place("gSparedCount"), bytes([spared]))
                self.give("lord", "BROKEN_CHAIN")
                ours, theirs = fight.aim("lord", beside(FRONT, -1), "rival")
                self.assertEqual((ours.damage, theirs.damage), (HIT + more, HIT - more))

    def test_beggars_bowl_wants_a_nearly_broken_weapon(self) -> None:
        for uses, more in ((4, 0), (3, 5), (1, 5)):
            with self.subTest(uses=uses):
                fight = self.begin({"lord": beside(FRONT, -1), "rival": FRONT})
                hold(fight, "lord", (item("SWORD_STEEL"), uses), (item("BEGGARS_BOWL"), 1))
                self.assertEqual(fight.aim("lord", beside(FRONT, -1), "rival")[0].damage, HIT + more)

    def test_red_ribbon_pays_a_critical_and_takes_the_answer(self) -> None:
        fight = self.begin({"lord": beside(FRONT, -1), "rival": FRONT})
        self.give("lord", "RED_RIBBON")
        self.roar = 5
        fight.attack("lord", beside(FRONT, -1), "rival", "crit", "miss")
        with_ribbon = self.roar
        fight = self.begin({"lord": beside(FRONT, -1), "rival": FRONT})
        self.roar = 5
        fight.attack("lord", beside(FRONT, -1), "rival", "crit", "miss")
        self.assertEqual(with_ribbon, self.roar + 1)

    def test_red_ribbon_never_hits_back(self) -> None:
        for charm, answers in ((), True), (("RED_RIBBON",), False):
            fight = self.begin({"lord": beside(FRONT, -1), "rival": FRONT})
            self.give("lord", *charm)
            fight.pass_turn("hit", "hit")
            self.assertEqual(self.lost("rival") > 0, answers)

    def test_cracked_mirror_answers_the_first_hit_once_a_fight(self) -> None:
        fight = self.begin({"lord": beside(FRONT, -1), "rival": FRONT})
        self.give("lord", "CRACKED_MIRROR", "RED_RIBBON")  # so that nothing else hurts them
        fight.pass_turn("hit")
        self.assertGreater(self.lost("lord"), 0)
        self.assertEqual(self.lost("rival"), self.lost("lord"))
        fight.pass_turn("hit")
        self.assertGreater(self.lost("lord"), self.lost("rival"))

    def test_thrown_rose_after_an_encore(self) -> None:
        fight = self.begin({"lord": beside(FRONT, -1), "wick": (3, 8), "rival": FRONT})
        self.give("lord", "THROWN_ROSE")
        self.roar = 9
        fight.attack("lord", beside(FRONT, -1), "rival", "miss", "miss")
        fight.point(*fight._empty_spot())
        fight.press("A", 40)
        fight.choose("Encore")
        self.target("lord")
        fight.wait(60)
        fight.wait_for_turn()
        ours = fight.aim("lord", beside(FRONT, -1), "rival")[0]
        self.assertEqual((ours.damage, ours.hit), (HIT + 4, 100))
        fight.press("B", 20)

    def test_the_yoke_takes_half(self) -> None:
        for yoke, health, wick, lord in ((True, 40, (HIT + 1) // 2, True), (False, 40, 0, False), (True, 3, 0, False)):
            with self.subTest(yoke=yoke, health=health):
                fight = self.begin({"lord": beside(FRONT, -1), "wick": beside(FRONT, -2), "rival": FRONT})
                fight.set("lord", defense=1)
                self.give("wick", *(["YOKE"] if yoke else []))
                fight.set("wick", health=health, defense=30)  # so that the rival goes for the lord
                fight.pass_turn("hit", "miss")
                self.assertEqual(health - self.health("wick"), wick)
                self.assertEqual(self.lost("lord") < HIT, lord)
                if lord:
                    self.assertEqual(self.lost("lord") + wick, HIT + 1, "the two halves are the whole")

    def test_ember_ring_drinks_fire(self) -> None:
        for charm, change in ((), -1), (("EMBER_RING",), 1):
            fight = self.begin({"lord": (2, 8), "rival": (12, 1)})
            self.give("lord", *charm)
            fight.set("lord", health=20)
            fight.trouble("lord", "burning", by="rival")
            fight.set("rival", speed=0)
            fight.pass_turn()
            self.assertEqual((self.health("lord") > 20) - (self.health("lord") < 20), change)


class Hopping(Bout):
    def hit(self, charm: str = "RABBITS_FOOT", weapon: str = "SWORD_STEEL", **more: tuple[int, int]) -> Fight:
        fight = self.begin({"lord": beside(FRONT, -1), "rival": FRONT, **more})
        self.give("lord", charm)
        self.give("rival", weapon=weapon)
        fight.pass_turn("hit", "miss")
        return fight

    def test_rabbits_foot_hops_away_and_is_back_on_balance(self) -> None:
        """A lance knocks a sword off balance"""
        self.hit("YOKE", "LANCE_STEEL")
        self.assertEqual(self.game.state("lord", "offBalance"), 1, "without the foot")
        fight = self.hit(weapon="LANCE_STEEL")
        at = fight.unit("lord").at
        rival = fight.unit("rival").at
        self.assertEqual(abs(at[0] - rival[0]) + abs(at[1] - rival[1]), 2)
        self.assertEqual(fight.state("lord", "offBalance"), 0)
        self.assertGreater(self.lost("lord"), 0)

    def test_not_from_further_away(self) -> None:
        fight = self.begin({"lord": beside(FRONT, -2), "rival": FRONT})
        self.give("lord", "RABBITS_FOOT")
        self.give("rival", weapon="BOW_STEEL")
        fight.pass_turn("hit")
        self.assertEqual(fight.unit("lord").at, beside(FRONT, -2))

    def test_never_onto_a_marked_tile(self) -> None:
        fight = self.begin({"lord": beside(FRONT, -1), "rival": FRONT})
        self.give("lord", "RABBITS_FOOT")
        fight.write(fight.place("gMarkedRows"), struct.pack("<24I", *[0xFFFFFFFF] * 24))
        fight.wait(2)
        x, y = beside(FRONT, -1)
        fight.pass_turn("hit", "miss")
        self.assertEqual(fight.unit("lord").at, (x, y))

    def test_it_is_the_one_who_was_hit_who_hops(self) -> None:
        """What walks on the screen, not only where they end up"""
        fight = self.begin({"lord": beside(FRONT, -1), "rival": FRONT})
        self.give("lord", "RABBITS_FOOT")
        walkers, wait = set(), fight.wait

        def watch(frames: int) -> None:
            for _ in range(frames):
                wait(1)
                if hop := fight.find_proc("sHopSteps"):
                    unit, mover = fight.u32(hop + 0x2C), fight.u32(hop + 0x30)
                    if mover >> 24 == 2:  # until then nobody walks yet, and the place holds something old
                        walkers.add((unit, fight.u32(mover + 0x2C)))

        with mock.patch.object(fight, "wait", watch):
            fight.pass_turn("hit", "miss")
        lord = fight.unit_address("lord")
        self.assertEqual(walkers, {(lord, lord)})

    def test_no_room_no_hop(self) -> None:
        """In a corner, with a friend on the one side and the rival, who walked there, on the other"""
        fight = self.begin({"lord": (1, 1), "wick": (1, 2), "rival": (5, 1)})
        self.give("lord", "RABBITS_FOOT")
        fight.set("wick", defense=30)
        fight.pass_turn("hit", "miss")
        self.assertGreater(self.lost("lord"), 0)
        self.assertEqual((fight.unit("lord").at, fight.unit("rival").at), ((1, 1), (2, 1)))

    def test_once_a_turn(self) -> None:
        fight = self.begin({"lord": (6, 8), "rival": (7, 8), "rival_blade": (9, 8)})
        self.give("lord", "RABBITS_FOOT", "RED_RIBBON")
        fight.pass_turn("hit", "hit")
        x, y = fight.unit("lord").at
        self.assertGreaterEqual(self.lost("lord"), 2 * (HIT - 1), "both came")
        self.assertEqual(abs(x - 6) + abs(y - 8), 1)


class Swapping(Bout):
    def test_b99_trading_places_is_an_action(self) -> None:
        fight = self.begin({"lord": (3, 5), "wick": (4, 5), "rival": (13, 1)})
        for who in ("lord", "wick"):
            fight.set_state(who, "offBalance")
        self.assertIn("Swap", self.commands("lord"))
        fight.choose("Swap")
        self.target("wick")
        fight.settle()
        self.assertEqual((fight.unit("lord").at, fight.unit("wick").at), ((4, 5), (3, 5)))
        self.assertEqual([fight.state(who, "offBalance") for who in ("lord", "wick")], [0, 0])
        self.assertTrue(fight.unit("lord").state & UNSELECTABLE)
        fight.act("wick", (3, 6))  # who was moved has their turn yet
        self.assertEqual(fight.unit("wick").at, (3, 6))

    def test_b99_nobody_to_trade_with(self) -> None:
        for change in ("far", "held", "frozen"):
            with self.subTest(change):
                fight = self.begin({"lord": (3, 5), "wick": (6, 5) if change == "far" else (4, 5), "rival": (13, 1)})
                if change != "far":
                    fight.trouble("wick", change, by="rival")
                self.assertNotIn("Swap", self.commands("lord"))

    def test_b99_back_out(self) -> None:
        fight = self.begin({"lord": (3, 5), "wick": (4, 5), "rival": (13, 1)})
        self.commands("lord")
        fight.choose("Swap")
        fight.press("B", 30)
        self.assertIn("Swap", fight.menu())

    def test_long_tether_reaches_three_tiles_and_leaves_the_action(self) -> None:
        fight = self.begin({"lord": (3, 8), "wick": (6, 8), "rival": (7, 8)})
        self.give("lord", "LONG_TETHER")
        self.commands("lord")
        fight.choose("Swap")
        self.target("wick")
        fight.wait(20)
        self.assertEqual((fight.unit("lord").at, fight.unit("wick").at), ((6, 8), (3, 8)))
        self.assertIn("Attack", fight.menu())
        self.assertNotIn("Swap", fight.menu(), "once a turn")
        fight.choose("Attack")
        fight.press("A", 30)
        fight.strike("hit", "miss")
        self.assertEqual(self.lost("rival"), HIT)

    def test_long_tether_only_instead_of_walking(self) -> None:
        self.begin({"lord": (3, 5), "wick": (6, 5), "rival": (13, 1)})
        self.give("lord", "LONG_TETHER")
        self.assertNotIn("Swap", self.commands("lord", (3, 4)))


class Hands(Bout):
    def test_spare_hand_heals_and_still_attacks_once_a_fight(self) -> None:
        fight = self.begin({"lord": beside(FRONT, -1), "wick": beside(FRONT, -2), "rival": FRONT})
        hold(fight, "lord", (item("SWORD_STEEL"), 15), (item("STAFF_HEAL"), 15), (item("SPARE_HAND"), 1))
        fight.set("wick", health=10)
        for turn in range(2):
            with self.subTest(turn=turn):
                self.commands("lord")
                fight.choose("Staff")
                fight.press("A", 30)
                self.target("wick")
                if turn == 0:
                    for _ in range(60):
                        if fight.find_proc("sProc_Menu"):
                            break
                        fight.wait(10)
                    fight.wait(20)
                    self.assertNotIn("Staff", fight.menu(), "not twice")
                    sprite = fight.call("GetUnitSpriteHideFlag", fight.unit_address("wick"))
                    self.assertEqual(sprite, 0, "the one healed is still to be seen")
                    fight.choose("Attack")
                    fight.press("A", 30)
                    fight.strike("hit", "miss")
                    self.assertEqual(self.lost("rival"), HIT)
                    fight.pass_turn("miss", "miss")
                    fight.set("wick", health=10)
                else:
                    fight.settle()
                    self.assertFalse(fight.find_proc("sProc_Menu"), "that was their action")

    def test_spare_hand_after_a_trick(self) -> None:
        fight = self.begin({"moth": beside(FRONT, -1), "rival": FRONT, "lord": (3, 8)})
        self.give("moth", "SPARE_HAND")
        self.commands("moth")
        fight.choose("Curse")
        fight.choose("Crack")
        self.target("rival")
        self.wait_for_menu()
        self.assertEqual(fight.troubles("rival"), {"cracked"})
        self.assertNotIn("Curse", fight.menu())
        self.assertIn("Attack", fight.menu())

    def test_a_free_curse_that_undoes_hurts_before_the_attack(self) -> None:
        fight = self.begin({"moth": beside(FRONT, -1), "rival": FRONT, "lord": (3, 8)})
        self.give("moth", "SPARE_HAND")
        fight.trouble("rival", "burning", "shocked", by="lord")
        self.commands("moth")
        fight.choose("Curse")
        fight.choose("Crack")
        self.target("rival")
        self.wait_for_menu()
        self.assertEqual(self.lost("rival"), 14)
        self.assertNotIn("Curse", fight.menu())
        fight.choose("Attack")
        fight.press("A", 30)
        fight.dice("miss", "miss")
        fight.press("A", 70)
        fight.power_cycle()
        fight.leave_title()
        fight.wait_for_turn()
        self.assertEqual(self.lost("rival"), 14, "nothing is lost with the power")

    def test_a_free_trick_makes_no_encore_cheaper(self) -> None:
        for attacks, roar in (True, 8 - 3), (False, 8 - 2):
            with self.subTest(attacks=attacks):
                fight = self.begin({"moth": beside(FRONT, -1), "rival": FRONT, "lord": (3, 8)})
                self.give("moth", "SPARE_HAND")
                fight.write(fight.place("gChants"), bytes([CHANTS.index("STAGEHANDS"), 0, 0]))
                fight.act("moth", beside(FRONT, -1))
                self.roar = 8
                fight.point(*fight._empty_spot())
                fight.press("A", 40)
                fight.choose("Encore")
                self.target("moth")
                fight.wait(60)
                fight.wait_for_turn()
                self.commands("moth")
                fight.choose("Curse")
                fight.choose("Crack")
                self.target("rival")
                self.wait_for_menu()
                self.assertEqual(self.roar, 8 - 3, "not before the turn is over")
                if attacks:
                    fight.choose("Attack")
                    fight.press("A", 30)
                    fight.strike("miss", "miss")
                else:
                    fight.choose("Wait")
                    fight.settle()
                self.assertEqual(self.roar, roar)

    def test_tall_plume_reaches_with_the_other_staves(self) -> None:
        for staff in ("STAFF_RESTORE", "STAFF_BARRIER"):
            for charm in ("", "TALL_PLUME"):
                with self.subTest(staff, charm=charm):
                    fight = self.begin({"lord": (3, 5), "wick": (4, 6), "rival": (13, 1)})
                    self.give("lord", *([charm] if charm else []), weapon=staff)
                    fight.trouble("wick", "cracked", by="rival")
                    (self.assertIn if charm else self.assertNotIn)("Staff", self.commands("lord"))

    def test_tall_plume_heals_around_the_corner(self) -> None:
        for charm, reaches in ((), False), (("TALL_PLUME",), True):
            fight = self.begin({"lord": (3, 5), "wick": (4, 6), "rival": (13, 1)})
            hold(fight, "lord", (item("STAFF_HEAL"), 15), *((item(one), 1) for one in charm))
            fight.set("wick", health=10)
            self.assertEqual("Staff" in self.commands("lord"), reaches)
            if reaches:
                fight.choose("Staff")
                fight.press("A", 30)
                self.target("wick")
                fight.settle()
                self.assertGreater(self.health("wick"), 10)

    def test_grave_candle_raises_at_full_health(self) -> None:
        fight = self.begin({"lord": (3, 5), "wick": (4, 6), "rival": (13, 1)})
        ask = [fight.unit_address(who) for who in ("lord", "wick")]
        self.assertEqual(fight.call("Charm_RaisedHealth", *ask, 7), 7)
        self.give("lord", "GRAVE_CANDLE")
        self.assertEqual(fight.call("Charm_RaisedHealth", *ask, 7), 40)


class Between(unittest.TestCase):
    """What charms do between two fights"""

    def at(self, step: str, *args: object, **more: object) -> Rest:
        game = Rest.at(step, *args, **more)  # type: ignore[arg-type]
        self.addCleanup(game.close)
        return game

    def test_b49_a_charm_is_a_prize_to_name(self) -> None:
        game = Rest()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.start_run(1, "NAME", 2, BIG_BOUT)
        self.assertIn("A charm", wait_page(game).rows)

    def test_unfinished_book_raises_four_stats(self) -> None:
        for charm, more in ((), 3), (("UNFINISHED_BOOK",), 4):
            game = self.at("SHOP")
            hold(game, "lord", (item("SWORD_STEEL"), 15), *((item(one), 1) for one in charm))
            at = game.unit_address("lord")
            before = game.read(at + 20, 5)
            level = game.read(at + 8, 1)[0]
            cast(Fight, game).call = Fight.call.__get__(game)  # type: ignore[method-assign]
            game.call("Level_Reach", at, level + 1)  # type: ignore[attr-defined]
            after = game.read(at + 20, 5)
            self.assertEqual(sum(after) - sum(before), more)
            self.assertLessEqual(max(b - a for a, b in zip(before, after, strict=True)), 1)

    def test_big_belt_holds_a_third_weapon(self) -> None:
        sword, axe, lance = ((item(f"{kind}_STEEL"), 15) for kind in ("SWORD", "AXE", "LANCE"))
        for belt, kept in (True, 4), (False, 3):
            game = self.at("SHOP")
            charm = (item("BIG_BELT" if belt else "YOKE"), 1)
            hold(game, "lord", sword, axe, lance, charm)
            cast(Fight, game).call = Fight.call.__get__(game)  # type: ignore[method-assign]
            game.call("Gear_Tidy")  # type: ignore[attr-defined]
            held = sum(one[0] != 0 for one in game.unit("lord").items)
            self.assertEqual((held, len(rack(game))), (kept, 4 - kept))

    def test_what_makes_room_says_all_it_does(self) -> None:
        game = self.at("SHOP")
        hold(game, "lord", (item("SWORD_STEEL"), 15), (item("LONG_TETHER"), 1))
        hold(game, "orsa", (item("SWORD_STEEL"), 15), (item("SPARE_HAND"), 1))
        pick(game, "Hands")
        wait_page(game, "Hands")
        while "Long Tether" not in wait_page(game).row:
            game.press("D", 6)
        game.press("A", 20)
        pick(game, "Orsa")
        seen = wait_page(game, "room")
        self.assertEqual(seen.about, ["Once a fight: heal, do a trick or", "use an item, and still attack."])
        self.assertIn("They swap.", seen.beside)

    def test_big_belt_gone_and_the_power_too(self) -> None:
        game = self.at("SHOP")
        three = [(item(f"{kind}_STEEL"), 15) for kind in ("SWORD", "AXE", "LANCE")]
        hold(game, "lord", *three, (item("BIG_BELT"), 1))
        hold(game, "orsa", three[0])
        game.write(game.place("gRun") + 14, bytes(three[0]) * 4)
        pick(game, "Hands")
        wait_page(game, "Hands")
        while "Big Belt" not in wait_page(game).row:
            game.press("D", 6)
        game.press("A", 20)
        pick(game, "Orsa")
        wait_page(game, "Who takes it")
        game.power_cycle()
        game.leave_title()
        wait_page(game, "Who takes it")
        self.assertEqual([one[0] for one in game.unit("lord").items], [three[0][0], three[1][0]])
        pick(game, "Leave it")
        wait_page(game, "The shop")
        self.assertEqual(len(game.unit("lord").items), 2)

    def test_big_belt_gone_the_third_weapon_is_too(self) -> None:
        for rack_is_full in (False, True):
            with self.subTest(rack_is_full=rack_is_full):
                game = self.at("SHOP")
                three = [(item(f"{kind}_STEEL"), 15) for kind in ("SWORD", "AXE", "LANCE")]
                hold(game, "lord", *three, (item("BIG_BELT"), 1))
                hold(game, "orsa", three[0])
                if rack_is_full:
                    game.write(game.place("gRun") + 14, bytes(three[0]) * 4)
                pick(game, "Hands")
                wait_page(game, "Hands")
                while "Big Belt" not in wait_page(game).row:
                    game.press("D", 6)
                game.press("A", 20)
                pick(game, "Orsa")
                game.wait(30)
                self.assertEqual(len(game.unit("lord").items), 2)
                if rack_is_full:
                    self.assertEqual(wait_page(game, "Who takes it").rows[0], "Noble", "it is asked about")
                else:
                    self.assertEqual(rack(game), [three[2][0]])
