"""What the 10 starting tricks and the 18 class powers do in a fight, legends too: the classes behind B22, B23 and B57.

The fight is [fight.tricks] in tables/trouble.toml: rivals with 40 health and no power. Nobody there has a class of ours
until a test says so.
"""

import json
import unittest
from pathlib import Path
from typing import Any, cast

from fighting import Fight, Side
from seeing import movement, small_sprites

from game import SHOTS, constant, symbol

LIBRARY = json.loads((Path(__file__).parents[2] / "docs/arena/classes/data/classes.json").read_text())
CLASSES = {made["name"]: made for made in LIBRARY["classes"]}
OURS = ("lord", "vey", "moth", "wick")
RIVALS = ("captain", "rival", "rival_brute", "rival_archer", "rival_blade")
WEAPONS = {
    "Sword": "SWORD_STEEL",
    "Lance": "LANCE_STEEL",
    "Axe": "AXE_STEEL",
    "Bow": "BOW_STEEL",
    "Anima": "ANIMA_FIRE",
    "Light": "LIGHT_LIGHTNING",
    "Dark": "DARK_FLUX",
}
TRAINING = {kind: f"TRAINING_{kind.upper()}" for kind in WEAPONS}
MATES, MATE = 24, 12  # in struct Run
START, SECOND, LEGEND = 8, 9, 10  # in struct Mate
HEALTH = 40
Spot = tuple[int, int]


def job(name: str) -> int:
    return constant("JOB_" + name.upper().replace(" ", "_")) if name else 0


class Powers(unittest.TestCase):
    def begin(self, animations: bool = False, **places: Spot) -> Fight:
        """Only these are there, and the noble, who stands in a corner unless told otherwise."""
        self.game = cast(Fight, Fight.start("tricks", animations))
        self.addCleanup(self.game.close)
        places.setdefault("lord", (1, 8))
        self.game.is_captain("captain", False)
        self.game.remove(*(one for one in (*OURS, *RIVALS) if one not in places))
        for who in places:  # out of each other's way first
            self.game.stand(
                who, (13, 1 + (*OURS, *RIVALS).index(who) % 8) if who in OURS else (12, 1 + RIVALS.index(who))
            )
        for who, at in places.items():
            self.game.stand(who, at)
            self.game.set(who, speed=5, **({"max_health": HEALTH, "health": HEALTH, "power": 5} if who in OURS else {}))
        return self.game

    def _mate(self, who: str) -> int:
        return self.game.place("gRun") + MATES + (self.game.unit(who).slot - 1) * MATE

    def make(self, who: str, start: str, first: str = "", second: str = "", legend: str = "", weapon: str = "") -> None:
        """Someone with these classes and a weapon of theirs."""
        wears = first or start
        table = symbol("gClassData") + (job(wears) - 1) * 84
        address = self.game.unit_address(who)
        self.game.write(address + 4, table.to_bytes(4, "little"))
        self.game.write(address + 0x28, self.game.read(table + 0x2C, 8))
        self.game.carry(who, constant("ITEM_" + (weapon or WEAPONS[CLASSES[wears]["weapons"][0]])))
        self.grow(who, start, second, legend)

    def grow(self, who: str, start: str, second: str = "", legend: str = "") -> None:
        self.game.write(self._mate(who) + START, bytes([job(start), job(second), job(legend)]))

    def look(self, who: str, to: Spot, at: str) -> tuple[Side, Side]:
        """The forecast, and back again."""
        seen = self.game.aim(who, to, at)
        for _ in range(5):
            self.game.press("B", 30)
        return seen

    def without(self, who: str, to: Spot, at: str) -> tuple[Side, Side]:
        """The same forecast if they had no power of ours at all."""
        kept = self.game.read(self._mate(who) + START, 3)
        self.game.write(self._mate(who) + START, bytes(3))
        seen = self.look(who, to, at)
        self.game.write(self._mate(who) + START, kept)
        return seen

    def more_damage(self, who: str, to: Spot, at: str) -> int:
        return self.look(who, to, at)[0].damage - self.without(who, to, at)[0].damage

    def more_crit(self, who: str, to: Spot, at: str) -> int:
        return self.look(who, to, at)[0].crit - self.without(who, to, at)[0].crit

    def health(self, who: str) -> int:
        """0 for a rival who fell and left."""
        number = constant(f"PID_{who.upper()}")
        return next((u.health for u in self.game.units() if u.person == number and u.alive), 0)

    def lost(self, *who: str) -> list[int]:
        return [HEALTH - self.health(one) for one in who]

    @property
    def roar(self) -> int:
        return self.game.read(self.game.place("gCrowd"), 1)[0]

    @roar.setter
    def roar(self, value: int) -> None:
        self.game.write(self.game.place("gCrowd"), bytes([value]))

    @staticmethod
    def number(who: str) -> int:
        return constant(f"PID_{who.upper()}")

    def pass_quietly(self) -> None:
        """The rivals' turn, with nothing in their hands to attack with."""
        for unit in list(self.game.units("red")):
            self.game.write(self.game.unit_address_of(unit.slot) + 30, bytes(10))
        self.game.pass_turn()

    def spot(self, who: str, to: Spot) -> int | None:
        """What it costs them to get there, or None if they can't. They aren't sent."""
        game = self.game
        game.point(*game.unit(who).at)
        game.press("A", 40)
        cost = game.read(game.u32(game.u32(symbol("gBmMapMovement")) + 4 * to[1]) + to[0], 1)[0]
        game.press("B", 40)
        return cost if cost < 120 else None

    def commands(self, who: str, at: Spot | None = None) -> list[str]:
        self.game.walk(who, *(at or self.game.unit(who).at))
        shown = self.game.menu()
        for _ in range(3):
            self.game.press("B", 30)
        return shown

    def pick(self, who: str, command: str, at: Spot, which: str = "") -> None:
        """Choose a command from where they stand, and point at a tile."""
        self.game.walk(who, *self.game.unit(who).at)
        self.game.choose(command)
        if which:
            self.game.choose(which)
        for _ in range(12):
            proc = self.game.find_proc("gProcScr_TargetSelection")
            self.assertTrue(proc, "nobody is choosing a target")
            x, y = self.game.read(self.game.u32(proc + 0x30), 2)
            if (x, y) == at:
                self.game.press("A", 30)
                self.game.settle()
                return
            self.game.press("R", 12)
        self.fail(f"nothing to point at on {at}")

    def has_gone(self, who: str) -> bool:
        return bool(self.game.u32(self.game.unit_address(who) + 0x0C) & 2)


class Tricks(Powers):
    def test_b22_a_blade_has_10_more_critical(self) -> None:
        self.begin(wick=(3, 4), rival=(4, 4))
        self.make("wick", "Blade")
        self.assertEqual(self.more_crit("wick", (3, 4), "rival"), 10)

    def test_b22_a_crusher_hits_harder_whom_nobody_has_hit_yet(self) -> None:
        game = self.begin(wick=(3, 4), lord=(4, 3), rival=(4, 4))
        self.make("wick", "Crusher")
        self.assertEqual(self.more_damage("wick", (3, 4), "rival"), 3)
        game.attack("lord", (4, 3), "rival", "miss", "miss")
        self.assertEqual(self.more_damage("wick", (3, 4), "rival"), 3, "a miss is no hit")
        game.pass_turn("miss", "miss")
        game.stand("rival", (4, 4))
        game.attack("lord", game.unit("lord").at, "rival", "hit", "miss")
        self.assertEqual(self.more_damage("wick", (3, 4), "rival"), 0)
        game.pass_turn("miss", "miss")
        game.stand("rival", (4, 4))
        game.set_state("rival", "braced", 0)
        self.assertEqual(self.more_damage("wick", (3, 4), "rival"), 3, "a new turn")

    def test_b22_only_a_crushers_first_strike_is_the_first(self) -> None:
        game = self.begin(wick=(3, 4), rival=(4, 4))
        self.make("wick", "Crusher")
        game.set("wick", speed=15)
        plain = self.without("wick", (3, 4), "rival")[0].damage
        game.attack("wick", (3, 4), "rival", "hit", "miss", "hit")
        self.assertEqual(self.lost("rival"), [2 * plain + 3])

    def test_b22_beside_a_shield_blows_do_2_less(self) -> None:
        game = self.begin(wick=(3, 4), moth=(2, 4), vey=(3, 5), rival=(4, 4))
        game.set("rival", power=15)
        self.make("wick", "Blade")
        before = self.look("wick", (3, 4), "rival")[1].damage
        self.make("moth", "Shield")
        self.assertEqual(self.look("wick", (3, 4), "rival")[1].damage, before - 2)
        self.make("vey", "Shield")
        self.assertEqual(self.look("wick", (3, 4), "rival")[1].damage, before - 2, "two don't add up")
        game.stand("moth", (2, 3))
        game.stand("vey", (2, 5))
        self.assertEqual(self.look("wick", (3, 4), "rival")[1].damage, before, "corners aren't beside")

    def test_b22_a_shield_doesnt_cover_themselves(self) -> None:
        game = self.begin(wick=(3, 4), rival=(4, 4))
        game.set("rival", power=15)
        self.make("wick", "Shield")
        self.assertEqual(self.look("wick", (3, 4), "rival")[1], self.without("wick", (3, 4), "rival")[1])

    def test_b22_a_spear_hits_harder_with_a_teammate_right_across(self) -> None:
        game = self.begin(wick=(3, 4), moth=(5, 4), rival=(4, 4))
        self.make("wick", "Spear")
        self.assertEqual(self.more_damage("wick", (3, 4), "rival"), 3)
        game.stand("moth", (4, 5))
        self.assertEqual(self.more_damage("wick", (3, 4), "rival"), 0)

    def test_b22_an_archer_aims_for_the_hurt(self) -> None:
        game = self.begin(wick=(2, 4), rival=(4, 4))
        self.make("wick", "Archer")
        self.assertEqual(self.more_crit("wick", (2, 4), "rival"), 0)
        game.set("rival", health=39)
        self.assertEqual(self.more_crit("wick", (2, 4), "rival"), 10)

    def test_b22_a_mages_hits_burn_a_little_as_the_next_turn_begins(self) -> None:
        game = self.begin(wick=(2, 4), rival=(4, 4))
        self.make("wick", "Mage")
        game.attack("wick", (2, 4), "rival", "hit")
        after = self.health("rival")
        game.pass_turn("miss", "miss")
        self.assertEqual(self.health("rival"), after - 2)
        game.pass_turn("miss", "miss")
        self.assertEqual(self.health("rival"), after - 2, "only once")

    def test_b22_a_mages_miss_burns_nobody(self) -> None:
        game = self.begin(wick=(2, 4), rival=(4, 4))
        self.make("wick", "Mage")
        game.attack("wick", (2, 4), "rival", "miss")
        game.pass_turn("miss", "miss")
        self.assertEqual(self.health("rival"), HEALTH)

    def test_b22_a_surgeon_heals_a_teammate_beside_them(self) -> None:
        game = self.begin(wick=(3, 4), moth=(4, 4), vey=(5, 4), rival=(12, 2))
        self.make("wick", "Surgeon")
        self.assertNotIn("Heal", self.commands("wick"), "nobody is hurt")
        game.set("vey", health=10)
        self.assertNotIn("Heal", self.commands("wick"), "too far")
        game.set("moth", health=10)
        self.pick("wick", "Heal", (4, 4))
        self.assertEqual((self.health("moth"), self.health("vey")), (20, 10), "5 and their power")
        self.assertTrue(self.has_gone("wick"))

    def test_b22_tricks_stay_after_promotions(self) -> None:
        for start, first, command in (
            ("Trapper", "Rogue", "Trap"),
            ("Enchanter", "Sage", "Enchant"),
            ("Hexer", "Druid", "Curse"),
        ):
            with self.subTest(start):
                self.begin(wick=(3, 4), rival=(5, 4))
                self.make("wick", start, first)
                self.assertIn(command, self.commands("wick"))
                self.grow("wick", "Blade")
                self.assertNotIn(command, self.commands("wick"))


class Swords(Powers):
    def test_b22_a_swordmaster_has_15_more_critical_and_triples(self) -> None:
        game = self.begin(wick=(3, 4), rival=(4, 4))
        self.make("wick", "Archer", "Swordmaster")
        self.assertEqual(self.more_crit("wick", (3, 4), "rival"), 15)
        plain = self.look("wick", (3, 4), "rival")[0].damage
        game.attack("wick", (3, 4), "rival", "hit crit", "miss")
        self.assertEqual(self.lost("rival"), [3 * plain])

    def test_b57_a_legendary_swordmasters_criticals_go_around(self) -> None:
        game = self.begin(wick=(3, 4), rival=(4, 4), rival_brute=(4, 5), rival_blade=(5, 4), rival_archer=(5, 5))
        self.make("wick", "Archer", "Swordmaster", "Hero", "Swordmaster")
        plain = [self.look("wick", (3, 4), "rival")[0].damage + more for more in (1, 2)]  # by defense: 3, 2 and 1
        game.set("rival_brute", defense=2)
        game.set("rival_blade", defense=1)
        game.attack("wick", (3, 4), "rival", "hit crit", "miss")
        self.assertEqual(self.lost("rival_brute", "rival_blade", "rival_archer"), [*plain, 0])

    def test_b57_without_a_critical_nothing_goes_around(self) -> None:
        game = self.begin(wick=(3, 4), rival=(4, 4), rival_brute=(4, 5))
        self.make("wick", "Archer", "Swordmaster", "Hero", "Swordmaster")
        game.attack("wick", (3, 4), "rival", "hit", "miss")
        self.assertEqual(self.lost("rival_brute"), [0])

    def test_b22_an_assassin_acts_again_after_downing_someone_once_a_turn(self) -> None:
        for legend in ("", "Assassin"):
            with self.subTest(legend=legend):
                game = self.begin(wick=(3, 4), rival=(4, 4), rival_brute=(3, 5), rival_blade=(12, 2))
                self.make("wick", "Archer", "Assassin", "Hero", legend)
                for who in ("rival", "rival_brute"):
                    game.set(who, health=1)
                game.attack("wick", (3, 4), "rival", "hit")
                self.assertFalse(self.has_gone("wick"))
                game.attack("wick", (2, 5), "rival_brute", "hit")
                self.assertEqual(self.has_gone("wick"), not legend)

    def test_b22_an_assassin_who_downs_nobody_is_done(self) -> None:
        game = self.begin(wick=(3, 4), rival=(4, 4))
        self.make("wick", "Archer", "Assassin")
        game.attack("wick", (3, 4), "rival", "hit", "miss")
        self.assertTrue(self.has_gone("wick"))

    def test_b22_a_heros_criticals_and_finishes_give_1_more_roar(self) -> None:
        paid: dict[str, list[int]] = {}
        for classes in (("Blade",), ("Blade", "Hero")):  # Wick is a Performer, who is paid for firsts of their own
            for case, health, dice in (("critical", HEALTH, "hit crit"), ("finish", 1, "hit")):
                game = self.begin(wick=(3, 4), rival=(4, 4), rival_blade=(12, 2))
                self.make("wick", *classes)
                self.roar = 2
                game.set("rival", health=health)
                game.attack("wick", (3, 4), "rival", dice, "miss")
                paid.setdefault(case, []).append(self.roar)
        for case, (plain, hero) in paid.items():
            self.assertEqual(hero, plain + 1, case)

    def test_b57_a_legendary_hero_fights_with_the_roar(self) -> None:
        self.begin(wick=(3, 4), rival=(4, 4))
        self.make("wick", "Archer", "Hero", "Assassin", "Hero")
        for roar, more in ((4, 0), (5, 0), (6, 1), (10, 5)):
            self.roar = roar
            self.assertEqual(self.more_damage("wick", (3, 4), "rival"), more, f"roar {roar}")


class Axes(Powers):
    def test_b22_a_berserker_hits_harder_for_every_4_health_lost(self) -> None:
        game = self.begin(wick=(3, 4), rival=(4, 4))
        self.make("wick", "Archer", "Berserker")
        for left, more in ((40, 0), (37, 0), (36, 1), (9, 7)):
            game.set("wick", health=left)
            self.assertEqual(self.more_damage("wick", (3, 4), "rival"), more, f"{left} left")

    def test_b57_a_legendary_berserker_cant_fall_while_the_crowd_roars(self) -> None:
        for roar in (9, 8):
            with self.subTest(roar=roar):
                game = self.begin(wick=(3, 4), rival=(4, 4))
                self.make("wick", "Archer", "Berserker", "Hero", "Berserker")
                game.set("wick", health=5)
                game.set("rival", power=30, speed=20)
                self.roar = roar
                game.attack("wick", (3, 4), "rival", "miss", "hit")
                self.assertEqual((self.health("wick"), game.state("wick", "wounded")), (1, 0))

    def test_b57_nor_by_fire_or_stones(self) -> None:
        for roar, left in ((8, 1), (7, 0)):
            with self.subTest(roar=roar):
                game = self.begin(wick=(3, 4), rival=(12, 2))
                self.make("wick", "Archer", "Berserker", "Hero", "Berserker")
                game.set("wick", health=5)
                self.roar = roar
                game.call("Harm_Later", game.unit_address("wick"), 0, 9, 4)
                game.act("lord", (1, 8))
                game.settle()
                self.assertEqual(self.health("wick"), left)

    def test_b57_a_legendary_warrior_hits_those_beside_them_with_a_bow_too(self) -> None:
        for weapon, at in (("AXE_STEEL", "rival_blade"), ("BOW_STEEL", "rival")):
            with self.subTest(weapon):
                game = self.begin(wick=(3, 4), rival=(5, 4), rival_blade=(4, 4), rival_brute=(3, 5))
                self.make("wick", "Archer", "Warrior", "Ranger", "Warrior", weapon=weapon)
                for rival in ("rival", "rival_blade", "rival_brute"):
                    game.set(rival, defense=0)
                damage = self.look("wick", (3, 4), at)[0].damage
                game.attack("wick", (3, 4), at, "hit", "miss")
                for rival, lost in zip(
                    ("rival_blade", "rival_brute"), self.lost("rival_blade", "rival_brute"), strict=True
                ):
                    self.assertAlmostEqual(lost, damage, delta=2, msg=rival)  # what kind of weapon they hold counts

    def test_b57_a_quieter_crowd_doesnt_hold_them_up(self) -> None:
        game = self.begin(wick=(3, 4), rival=(4, 4))
        self.make("wick", "Archer", "Berserker", "Hero", "Berserker")
        game.set("wick", health=5)
        game.set("rival", power=30)
        self.roar = 7
        game.attack("wick", (3, 4), "rival", "miss", "hit")
        self.assertEqual(self.health("wick"), 0)

    def test_b22_a_warrior_hits_harder_for_each_rival_beside_them(self) -> None:
        self.begin(wick=(3, 4), rival=(4, 4), rival_brute=(3, 5), rival_blade=(4, 5))
        self.make("wick", "Blade", "Warrior")
        self.assertEqual(self.more_damage("wick", (3, 4), "rival"), 6)
        self.assertEqual(self.more_damage("wick", (4, 3), "rival"), 3)

    def test_b57_a_legendary_warrior_hits_everyone_around_them(self) -> None:
        game = self.begin(wick=(3, 4), rival=(4, 4), rival_brute=(3, 5), rival_blade=(3, 3), rival_archer=(5, 4))
        self.make("wick", "Blade", "Warrior", "Hero", "Warrior")
        for who in RIVALS[1:]:
            game.set(who, defense=2)
        hit = self.look("wick", (3, 4), "rival_brute")[0].damage
        game.attack("wick", (3, 4), "rival_brute", "hit", "miss")
        self.assertEqual(self.lost("rival_brute", "rival", "rival_blade", "rival_archer"), [hit, hit, hit, 0])


class Lances(Powers):
    def test_b22_beside_a_general_blows_do_3_less_and_to_them_2(self) -> None:
        game = self.begin(wick=(3, 4), moth=(2, 4), vey=(3, 5), rival=(4, 4))
        game.set("rival", power=20)
        self.make("wick", "Blade")
        before = self.look("wick", (3, 4), "rival")[1].damage
        self.make("moth", "Blade", "General")
        self.assertEqual(self.look("wick", (3, 4), "rival")[1].damage, before - 3)
        self.make("vey", "Shield")
        self.assertEqual(self.look("wick", (3, 4), "rival")[1].damage, before - 3, "in place of the Shield's 2")
        self.make("moth", "Blade")
        self.make("vey", "Blade")
        self.make("wick", "Blade", "General")
        self.assertEqual(
            self.look("wick", (3, 4), "rival")[1].damage, self.without("wick", (3, 4), "rival")[1].damage - 2
        )

    def test_b57_beside_a_legendary_general_nobody_can_be_hurt(self) -> None:
        game = self.begin(wick=(3, 4), moth=(2, 4), rival=(4, 4))
        game.set("rival", power=20)
        self.make("wick", "Blade")
        self.make("moth", "Blade", "General", "Paladin", "General")
        self.assertEqual(self.look("wick", (3, 4), "rival")[1].damage, 0)
        game.attack("wick", (3, 4), "rival", "miss", "hit crit")
        self.assertEqual(self.health("wick"), HEALTH)
        game.stand("rival", (2, 5))
        self.assertGreater(self.look("moth", (2, 4), "rival")[1].damage, 0, "not they themselves")

    def test_b22_a_great_knight_hits_harder_for_each_tile_ridden(self) -> None:
        self.begin(wick=(1, 4), rival=(5, 4))
        self.make("wick", "Blade", "Great Knight")
        self.assertEqual(self.more_damage("wick", (4, 4), "rival"), 3)
        self.game.stand("wick", (4, 4))
        self.assertEqual(self.more_damage("wick", (4, 4), "rival"), 0)

    def test_b57_a_legendary_great_knight_runs_through_the_line(self) -> None:
        game = self.begin(wick=(1, 4), rival=(3, 4), rival_brute=(4, 4), rival_blade=(5, 4), rival_archer=(3, 5))
        self.make("wick", "Blade", "Great Knight", "Paladin", "Great Knight")
        for who in RIVALS[1:]:
            game.set(who, defense=2)
        hit = self.look("wick", (2, 4), "rival")[0].damage
        game.attack("wick", (2, 4), "rival", "hit", "miss")
        self.assertEqual(self.lost("rival", "rival_brute", "rival_blade", "rival_archer"), [hit, hit // 2, hit // 2, 0])

    def test_b22_a_paladin_rides_on_after_attacking(self) -> None:
        game = self.begin(wick=(1, 4), rival=(4, 4))
        self.make("wick", "Blade", "Paladin")
        game.aim("wick", (3, 4), "rival")
        game.dice("hit", "miss")
        game.press("A", 30)
        self.ride(2, 8)
        self.assertNotIn("Attack", game.menu())
        game.choose("Wait")
        game.settle()
        self.assertEqual(game.unit("wick").at, (2, 8))
        self.assertTrue(self.has_gone("wick"))

    def ride(self, x: int, y: int) -> None:
        """They were told to attack, and now they move again."""
        for _ in range(60):
            if self.game.find_proc("gProcScr_PlayerPhase") and self.game.is_our_turn():
                break
            self.game.wait(10)
        self.game.point(x, y)
        self.game.press("A", 30)
        for _ in range(30):
            if self.game.find_proc("sProc_Menu"):
                return
            self.game.wait(10)
        self.fail("they can't ride there")

    def test_b22_a_paladin_who_waits_is_done(self) -> None:
        game = self.begin(wick=(1, 4), rival=(4, 4))
        self.make("wick", "Blade", "Paladin")
        game.act("wick", (3, 4))
        game.settle()
        self.assertTrue(self.has_gone("wick"))

    def test_b22_the_last_rival_down_ends_it_without_another_ride(self) -> None:
        game = self.begin(wick=(1, 4), rival=(4, 4))
        self.make("wick", "Blade", "Paladin")
        game.set("rival", health=1)
        game.attack("wick", (3, 4), "rival", "hit")
        self.assertEqual(game.message, "BOUT_WON")

    def test_b57_a_legendary_paladin_hits_someone_else_on_the_way(self) -> None:
        game = self.begin(wick=(1, 4), rival=(4, 4), rival_brute=(4, 7))
        self.make("wick", "Blade", "Paladin", "Great Knight", "Paladin")
        game.aim("wick", (3, 4), "rival")
        game.dice("miss", "miss")
        game.press("A", 30)
        self.ride(3, 4)
        self.assertNotIn("Attack", game.menu(), "not the same one again")
        game.press("B", 40)
        self.ride(3, 7)
        game.choose("Attack")
        game.press("A", 30)
        game.strike("hit", "miss")
        self.assertGreater(self.lost("rival_brute")[0], 0)
        self.assertTrue(self.has_gone("wick"), "and then they are done")

    def test_b22_a_wyvern_lord_flies_over_rivals_and_pillars(self) -> None:
        for first, second in (("Wyvern Lord", ""), ("Paladin", "Wyvern Lord")):
            with self.subTest(first):
                game = self.begin(wick=(1, 4), rival=(6, 4), rival_brute=(1, 3), rival_blade=(1, 5))
                self.make("wick", "Blade", first, second)
                moves = CLASSES[first]["base"]["mov"]
                game.stand("wick", (8 - moves, 4))
                self.assertEqual(self.spot("wick", (8, 4)), moves, "straight on over a rival and a pillar")
                game.act("wick", (8, 4))
                self.assertEqual(game.unit("wick").at, (8, 4))

    def test_b22_nobody_lands_on_a_pillar(self) -> None:
        game = self.begin(wick=(6, 4), rival=(12, 2))
        self.make("wick", "Blade", "Wyvern Lord")
        self.assertIsNone(self.spot("wick", (7, 4)), "it isn't blue either")
        self.assertIsNone(self.spot("wick", (6, 0)), "nor is the wall around the arena")
        with self.assertRaises(AssertionError):
            game.walk("wick", 7, 4)

    def test_b22_arrows_hit_a_wyvern_lord_5_harder(self) -> None:
        game = self.begin(wick=(2, 4), rival_archer=(4, 4))
        game.set("rival_archer", power=10)
        self.make("wick", "Blade", "Wyvern Lord", weapon="LANCE_JAVELIN")
        seen = self.look("wick", (2, 4), "rival_archer")[1].damage
        might = game.read(symbol("gItemData") + game.unit("rival_archer").items[0][0] * 36 + 0x15, 1)[0]
        self.assertEqual(seen, 10 + might - game.unit("wick").stats[3] + 5, "no more than that, though they fly")
        self.assertGreater(seen, 0)

    def test_b57_arrows_are_harmless_to_a_legendary_wyvern_lord_and_nobody_hits_back(self) -> None:
        game = self.begin(wick=(2, 4), rival_archer=(4, 4), rival=(3, 5))
        game.set("rival_archer", power=20)
        self.make("wick", "Blade", "Wyvern Lord", "Paladin", "Wyvern Lord")
        _, back = self.look("wick", (3, 4), "rival")
        self.assertFalse(back.strikes)
        game.remove("rival")
        game.pass_turn("hit crit")
        self.assertEqual(self.health("wick"), HEALTH)


class Bows(Powers):
    def test_b22_a_sniper_shoots_one_tile_further(self) -> None:
        for first, second in (("Sniper", ""), ("Ranger", "Sniper")):
            with self.subTest(first):
                game = self.begin(wick=(1, 4), rival=(4, 4))
                self.make("wick", "Blade", first, second, weapon="BOW_STEEL")
                game.attack("wick", (1, 4), "rival", "hit")
                self.assertGreater(self.lost("rival")[0], 0)

    def test_b22_not_two_and_not_with_a_sword(self) -> None:
        game = self.begin(wick=(1, 4), rival=(5, 4))
        self.make("wick", "Blade", "Sniper")
        self.assertNotIn("Attack", self.commands("wick"))
        game.stand("rival", (3, 4))
        self.make("wick", "Blade", "Ranger", "Sniper", weapon="SWORD_STEEL")
        self.assertNotIn("Attack", self.commands("wick"))

    def test_b22_a_sniper_is_surer_of_whoever_cant_hit_back(self) -> None:
        game = self.begin(wick=(2, 4), rival=(4, 4), rival_archer=(2, 6))
        self.make("wick", "Crusher", "Sniper")
        self.assertEqual(self.more_crit("wick", (2, 4), "rival"), 10)
        self.assertEqual(self.more_crit("wick", (2, 4), "rival_archer"), 0)
        game.set_state("rival_archer", "hasHitBack")
        self.assertEqual(self.more_crit("wick", (2, 4), "rival_archer"), 10)

    def test_b57_a_legendary_sniper_shoots_five_tiles_far(self) -> None:
        game = self.begin(wick=(1, 1), rival=(4, 3))
        self.make("wick", "Blade", "Sniper", "Ranger", "Sniper")
        game.attack("wick", (1, 1), "rival", "hit")
        self.assertGreater(self.lost("rival")[0], 0)

    def test_b22_a_ranger_hunts_the_stuck_the_lured_and_whom_others_attacked(self) -> None:
        for trouble in ("held", "frozen", "lured", "cracked"):
            with self.subTest(trouble):
                game = self.begin(wick=(2, 4), rival=(4, 4))
                self.make("wick", "Blade", "Ranger", weapon="BOW_STEEL")
                game.trouble("rival", trouble)
                self.assertEqual(self.more_damage("wick", (2, 4), "rival"), 0 if trouble == "cracked" else 4)
        game = self.begin(wick=(2, 4), lord=(4, 3), rival=(4, 4))
        self.make("wick", "Blade", "Ranger", weapon="BOW_STEEL")
        self.assertEqual(self.more_damage("wick", (2, 4), "rival"), 0)
        game.attack("lord", (4, 3), "rival", "miss", "miss")
        self.assertEqual(self.more_damage("wick", (2, 4), "rival"), 4, "an attack that missed counts")
        game.trouble("rival", "held")
        self.assertEqual(self.more_damage("wick", (2, 4), "rival"), 4, "never twice")

    def test_b57_a_legendary_rangers_first_hit_each_turn_holds(self) -> None:
        game = self.begin(wick=(2, 4), rival=(4, 4))
        self.make("wick", "Blade", "Ranger", "Sniper", "Ranger", weapon="BOW_STEEL")
        game.attack("wick", (2, 4), "rival", "hit")
        self.assertEqual(game.troubles("rival"), {"held"})


class Loose(Powers):
    def test_b22_a_rogue_knocks_a_weapon_loose_once_a_fight(self) -> None:
        for legend in ("", "Rogue"):
            with self.subTest(legend=legend):
                game = self.begin(wick=(3, 4), rival=(4, 4), rival_brute=(3, 5))
                self.make("wick", "Blade", "Rogue", "Ranger", legend)
                game.attack("wick", (3, 4), "rival", "hit", "miss")
                self.assertEqual(game.state("rival", "disarmed"), 1)
                state = game.unit_address("wick") + 0x0C
                game.write(state, (game.u32(state) & ~2).to_bytes(4, "little"))  # as after an encore
                game.attack("wick", (3, 4), "rival_brute", "hit", "miss")
                self.assertEqual(game.state("rival_brute", "disarmed"), int(bool(legend)))

    def test_b22_a_rogues_trap_does_it_too(self) -> None:
        game = self.begin(wick=(1, 1), rival=(9, 6))
        self.make("wick", "Trapper", "Rogue")
        game.set("rival", health=HEALTH)
        for y in (5, 6, 7):
            game.call("Trap_Hide", 8, y, 1, game.unit_address("wick"))
        game.call("Trap_Hide", 9, 5, 1, game.unit_address("wick"))
        game.end_turn()
        self.assertEqual(game.state("rival", "disarmed"), 1)


class Magic(Powers):
    def test_b22_a_sages_hits_reach_the_weakest_neighbor_with_half(self) -> None:
        game = self.begin(wick=(2, 4), rival=(4, 4), rival_brute=(4, 5), rival_blade=(5, 4))
        self.make("wick", "Mage", "Sage")
        game.set("rival_blade", health=30)
        hit = self.look("wick", (2, 4), "rival")[0].damage
        game.attack("wick", (2, 4), "rival", "hit")
        self.assertEqual((self.lost("rival", "rival_brute"), self.health("rival_blade")), ([hit, 0], 30 - hit // 2))
        self.pass_quietly()
        self.assertEqual(self.health("rival_blade"), 30 - hit // 2 - 2, "and the whole trick: they burn too")

    def test_b57_a_legendary_sage_covers_a_patch(self) -> None:
        game = self.begin(wick=(2, 4), rival=(4, 4), rival_brute=(4, 5), rival_blade=(5, 4), rival_archer=(4, 3))
        self.make("wick", "Hexer", "Sage", "Druid", "Sage")
        hit = self.look("wick", (2, 4), "rival")[0].damage
        game.attack("wick", (2, 4), "rival", "hit")
        self.assertEqual(self.lost("rival", "rival_brute", "rival_blade", "rival_archer"), [hit, *[hit // 2] * 3])

    def test_b22_a_sages_tricks_spread(self) -> None:
        game = self.begin(wick=(2, 4), rival=(4, 4), rival_brute=(4, 5))
        self.make("wick", "Hexer", "Sage")
        self.pick("wick", "Curse", (4, 4), "Crack")
        self.assertEqual((game.troubles("rival"), game.troubles("rival_brute")), ({"cracked"}, {"cracked"}))
        game = self.begin(wick=(2, 4), moth=(4, 4), vey=(4, 5), rival=(12, 2))
        self.make("wick", "Enchanter", "Sage")
        self.pick("wick", "Enchant", (4, 4), "Fire")
        for who in ("moth", "vey"):
            self.assertEqual(self.enchanted(who), (1, 2), who)

    def enchanted(self, who: str) -> tuple[int, int]:
        """Which element, and for how many hits."""
        packed = self.game.read(self.game._fighter(who) + 14, 1)[0]
        return packed & 3, packed >> 2 & 3

    def test_b22_a_druid_heals_for_half_the_damage(self) -> None:
        game = self.begin(wick=(2, 4), rival=(4, 4))
        self.make("wick", "Hexer", "Druid")
        game.set("wick", health=10)
        game.attack("wick", (2, 4), "rival", "hit")
        self.assertEqual(self.health("wick"), 10 + self.lost("rival")[0] // 2)
        self.assertGreater(self.health("wick"), 12)

    def test_b57_a_legendary_druid_heals_for_all_of_it_past_full_health(self) -> None:
        game = self.begin(wick=(2, 4), rival=(4, 4))
        self.make("wick", "Hexer", "Druid", "Sage", "Druid")
        game.set("wick", health=38)
        game.attack("wick", (2, 4), "rival", "hit")
        dealt = self.lost("rival")[0]
        self.assertEqual(self.health("wick"), 38 + dealt)
        self.assertGreater(38 + dealt, HEALTH)
        game.call("Tell_bout_end", 0)
        self.assertEqual((self.health("wick"), game.unit("wick").max_health), (HEALTH, HEALTH), "gone with the bout")

    def test_b57_health_beyond_full_is_gone_once_it_is_lost(self) -> None:
        game = self.begin(wick=(2, 4), rival=(4, 4))
        self.make("wick", "Hexer", "Druid", "Sage", "Druid")
        game.attack("wick", (2, 4), "rival", "hit")
        self.assertGreater(self.health("wick"), HEALTH)
        game.call("Harm_Later", game.unit_address("wick"), 0, 30, 4)
        game.act("lord", (1, 8))
        game.settle()
        self.assertLess(self.health("wick"), HEALTH)
        self.assertEqual(game.unit("wick").max_health, HEALTH)

    def test_b57_a_druid_stops_at_63(self) -> None:
        game = self.begin(wick=(2, 4), rival=(4, 4))
        self.make("wick", "Hexer", "Druid", "Sage", "Druid")
        game.set("wick", health=60, max_health=60)
        game.attack("wick", (2, 4), "rival", "hit")
        self.assertEqual(self.health("wick"), 63)

    def test_b22_a_mage_knights_first_hit_each_turn_carries_an_element(self) -> None:
        for which, trouble in (("", "burning"), ("Frost", "frozen"), ("Spark", "shocked")):
            with self.subTest(which):
                game = self.begin(wick=(2, 4), rival=(4, 4))
                self.make("wick", "Hexer", "Mage Knight")
                if which:
                    game.walk("wick", 2, 4)
                    game.choose("Element")
                    game.choose(which)
                    game.wait(20)
                    for _ in range(3):
                        game.press("B", 30)
                hit = self.without("wick", (2, 4), "rival")[0].damage
                game.attack("wick", (2, 4), "rival", "hit")
                self.assertEqual(game.troubles("rival"), {trouble})
                self.assertEqual(self.lost("rival"), [hit], "no more damage than usual")

    def test_b57_a_legendary_mage_knight_carries_two(self) -> None:
        game = self.begin(wick=(2, 4), rival=(4, 4))
        self.make("wick", "Hexer", "Mage Knight", "Sage", "Mage Knight")
        game.walk("wick", 2, 4)
        game.choose("Element")
        game.choose("Fire")
        game.wait(20)
        game.choose("Frost")
        game.wait(20)
        for _ in range(3):
            game.press("B", 30)
        game.attack("wick", (2, 4), "rival", "hit")
        self.assertEqual(game.troubles("rival"), {"burning", "frozen"})


class Care(Powers):
    def test_b22_a_bishops_healing_reaches_everyone_within_2_tiles(self) -> None:
        game = self.begin(wick=(3, 4), moth=(4, 4), vey=(3, 6), lord=(1, 7), rival=(12, 2))
        self.make("wick", "Surgeon", "Bishop")
        for who in ("moth", "vey", "lord"):
            game.set(who, health=10)
        self.pick("wick", "Heal", (4, 4))
        self.assertEqual([self.health(who) for who in ("moth", "vey", "lord")], [20, 20, 10])

    def test_b22_a_bishop_who_downs_a_rival_heals_everyone_near_by_5(self) -> None:
        game = self.begin(wick=(2, 4), moth=(2, 6), vey=(3, 6), rival=(4, 4), rival_blade=(12, 2))
        self.make("wick", "Mage", "Bishop")
        for who in ("wick", "moth", "vey"):
            game.set(who, health=10)
        game.set("rival", health=1)
        game.attack("wick", (2, 4), "rival", "hit")
        self.assertEqual([self.health(who) for who in ("wick", "moth", "vey")], [15, 15, 10])

    def test_b57_a_legendary_bishop_gets_a_teammate_back_up_once_a_fight(self) -> None:
        game = self.begin(wick=(2, 4), moth=(3, 4), rival=(4, 4))
        self.make("wick", "Surgeon", "Bishop", "Valkyrie", "Bishop")
        self.assertNotIn("Get up", self.commands("wick"))
        game.set("moth", health=1)
        game.set("rival", power=20)
        self.roar = 10
        self.make("moth", "Blade", weapon="SWORD_STEEL")
        game.attack("moth", (3, 4), "rival", "miss", "hit")
        self.assertEqual(self.health("moth"), 0)
        game.stand("rival", (9, 4))
        self.pick("wick", "Get up", (3, 4))
        self.assertEqual((self.health("moth"), game.unit("moth").at), (HEALTH // 2, (3, 4)))
        self.assertEqual(game.state("moth", "wounded"), 0)
        self.assertTrue(self.has_gone("wick"))
        self.pass_quietly()
        self.assertNotIn("Get up", self.commands("wick"))

    def test_b22_beside_a_valkyrie_teammates_hit_3_harder(self) -> None:
        game = self.begin(wick=(3, 4), moth=(2, 4), vey=(3, 5), rival=(4, 4))
        self.make("wick", "Blade")
        before = self.look("wick", (3, 4), "rival")[0].damage
        self.make("moth", "Mage", "Valkyrie")
        self.assertEqual(self.look("wick", (3, 4), "rival")[0].damage, before + 3)
        self.make("vey", "Mage", "Valkyrie")
        self.assertEqual(self.look("wick", (3, 4), "rival")[0].damage, before + 3, "two don't add up")
        game.stand("vey", (4, 8))
        game.stand("wick", (2, 6))
        self.assertEqual(self.more_damage("moth", (2, 4), "rival"), 0, "not they themselves")

    def test_b57_a_legendary_valkyrie_reaches_everyone(self) -> None:
        self.begin(wick=(3, 4), moth=(1, 1), rival=(4, 4))
        self.make("wick", "Blade")
        before = self.look("wick", (3, 4), "rival")[0].damage
        self.make("moth", "Mage", "Valkyrie", "Bishop", "Valkyrie")
        self.assertEqual(self.look("wick", (3, 4), "rival")[0].damage, before + 3)

    def down(self, who: str, by: str, at: Spot) -> None:
        self.game.set(who, health=1)
        self.game.attack(by, at, who, "hit")
        self.assertEqual(self.health(who), 0)

    def ours(self) -> list[tuple[int, Spot, int]]:
        return [
            (u.person, u.at, u.health)
            for u in self.game.units("blue")
            if u.alive and u.person in map(self.number, RIVALS)
        ]

    def test_b22_a_necromancer_raises_a_fallen_rival_once_a_fight(self) -> None:
        game = self.begin(wick=(2, 5), lord=(3, 4), rival=(4, 4), rival_blade=(12, 2), rival_brute=(12, 8))
        self.make("wick", "Hexer", "Necromancer")
        self.assertNotIn("Raise", self.commands("wick"))
        self.down("rival", "lord", (3, 4))
        self.pick("wick", "Raise", (4, 4))
        raised = self.ours()
        self.assertEqual(raised, [(constant("PID_RIVAL"), (4, 4), HEALTH // 2)])
        self.assertTrue(self.has_gone("wick"))
        self.assertTrue(self.has_gone("rival"), "they move from the next turn on")
        game.screenshot("raised")
        self.pass_quietly()
        self.assertIn("Wait", self.commands("rival"))
        self.assertNotIn("Raise", self.commands("wick"))

    def test_b57_a_legendary_necromancer_raises_one_at_a_time(self) -> None:
        game = self.begin(wick=(4, 6), lord=(3, 4), rival=(4, 4), rival_blade=(3, 3), rival_brute=(12, 8))
        self.make("wick", "Hexer", "Necromancer", "Druid", "Necromancer")
        self.down("rival", "lord", (3, 4))
        self.pick("wick", "Raise", (4, 4))
        self.pass_quietly()
        game.stand("rival_blade", (4, 5))
        game.stand("lord", (3, 5))
        game.stand("wick", (4, 7))
        self.down("rival_blade", "lord", (3, 5))
        self.assertNotIn("Raise", self.commands("wick"), "one still stands")
        game.set("rival", health=0)
        game.write(game.unit_address("rival"), bytes(4))
        self.pick("wick", "Raise", (4, 5))
        self.assertEqual([person for person, _, _ in self.ours()], [constant("PID_RIVAL_BLADE")])

    def test_b22_the_raised_are_gone_with_the_bout(self) -> None:
        game = self.begin(wick=(2, 5), lord=(3, 4), rival=(4, 4), rival_blade=(12, 2))
        self.make("wick", "Hexer", "Necromancer")
        self.down("rival", "lord", (3, 4))
        self.pick("wick", "Raise", (4, 4))
        self.assertEqual(len(self.ours()), 1)
        game.call("Tell_bout_end", 0)
        self.assertEqual(self.ours(), [])

    def raised(self) -> Fight:
        """A rival fights for us, and it is their turn to move."""
        game = self.begin(wick=(2, 5), lord=(3, 4), rival=(4, 4), rival_blade=(12, 2), rival_brute=(12, 8))
        self.make("wick", "Hexer", "Necromancer")
        self.down("rival", "lord", (3, 4))
        self.pick("wick", "Raise", (4, 4))
        self.pass_quietly()
        self.assertEqual(len(self.ours()), 1)
        return game

    def test_b22_the_raised_leave_what_lies_on_the_sand(self) -> None:
        game = self.raised()
        thing = constant("ITEM_SWORD_SILVER")
        game.call("Sand_Drop", 6, 4, thing | 20 << 8, 0, 3)
        self.assertNotIn("Take", self.commands("rival"))
        game.stand("rival", (5, 5))
        self.assertNotIn("Take", self.commands("rival"))
        game.act("rival", (6, 4))
        game.settle()
        held = [item for unit in game.units("blue") for item, _ in unit.items]
        self.assertNotIn(thing, held)
        self.assertIn(thing, game.read(game.place("gSand"), 60), "it is still there")

    def test_b22_a_captain_still_owes_once_the_raised_fell(self) -> None:
        game = self.raised()
        game.set_state("rival_brute", "owes", 1)
        game.set("rival_brute", power=30)
        game.set("rival", health=1)
        game.stand("wick", (1, 1))
        game.stand("rival_brute", (4, 5))
        game.carry("rival_brute", constant("ITEM_AXE_STEEL"))
        game.pass_turn("hit", "hit")
        self.assertEqual(self.ours(), [])
        self.assertEqual(game.state("rival_brute", "owes"), 1)

    def test_b22_the_crowd_gives_the_raised_no_names(self) -> None:
        game = self.raised()
        game.remove("rival_brute")
        game.stand("rival_blade", (5, 4))
        game.set("rival_blade", health=1)
        game.set("rival", power=20, health=5)
        before = game.read(game.place("gRun") + MATES + 4 * MATE, MATE)
        game.attack("rival", (4, 4), "rival_blade", "hit")
        self.assertEqual(game.message, "BOUT_WON")
        self.assertEqual(game.read(game.place("gRun") + MATES + 4 * MATE, MATE), before)

    def test_b22_whoever_was_raised_falls_for_good_and_the_crowd_says_nothing(self) -> None:
        game = self.begin(wick=(2, 5), lord=(3, 4), rival=(4, 4), rival_blade=(6, 5), rival_brute=(12, 8))
        self.make("wick", "Hexer", "Necromancer")
        self.down("rival", "lord", (3, 4))
        self.pick("wick", "Raise", (4, 4))
        self.roar = 10
        game.set("rival", health=1)
        game.set("rival_blade", power=30)
        game.stand("wick", (1, 1))
        game.stand("lord", (1, 7))
        game.pass_turn("hit", "hit", "hit")
        self.assertEqual(self.ours(), [])


class FromNobody(Powers):
    """Against an ordinary gladiator of circuit 1: 20 health, 10 attack, 4 speed, 3 defense in GROWTH.md, and then
    what road.h makes of every rival's health and attack."""

    HEALTH, ATTACK = 30, 8

    def gladiator(self, kind: str = "Axe") -> None:
        """With a weapon of the same kind, so that neither has the better of it."""
        might = 5  # of every training weapon
        self.game.carry("rival", constant("ITEM_" + TRAINING[kind]))
        self.game.set(
            "rival", max_health=self.HEALTH, health=self.HEALTH, power=self.ATTACK - might, speed=4, defense=3, skill=4
        )

    def test_b58_an_untrained_fighter_loses_one_on_one(self) -> None:
        """Six of the ten. A Hexer is even with them, and the Crusher, Shield and Spear get by since rivals hit softer
        than GROWTH.md was written for: docs/QUESTIONS.md."""
        lost = []
        for name in (made for made in CLASSES if CLASSES[made]["kind"] == "starter"):
            base = CLASSES[name]["base"]
            game = self.begin(wick=(2, 4), rival=(12, 2))
            kind = CLASSES[name]["weapons"][0]
            self.make("wick", name, weapon=TRAINING[kind])
            self.gladiator(kind)
            game.set("wick", max_health=base["hp"], health=base["hp"], power=base["pow"], speed=base["spd"])
            game.set("wick", defense=base["def"], skill=base["skl"])
            game.stand("rival", (4 if kind == "Bow" else 3, 4))
            ours, _ = self.look("wick", (2, 4), "rival")
            hits = -(-self.HEALTH // ours.damage)
            taken = -(-base["hp"] // (self.ATTACK - base["def"]))
            if hits > taken:
                lost.append(name)
        self.assertGreater(len(lost), 5, lost)

    def test_b58_a_legend_downs_them_in_one_hit(self) -> None:
        game = self.begin(wick=(2, 4), rival=(3, 4), rival_blade=(12, 2))
        self.make("wick", "Crusher", "Warrior", "Berserker", "Warrior", weapon="AXE_STEEL")
        self.gladiator()
        game.set("wick", max_health=43, health=43, power=26, speed=15, defense=11)
        game.attack("wick", (2, 4), "rival", "hit", "miss")
        self.assertEqual(self.health("rival"), 0)


class Shared(Powers):
    def test_b96_flight_is_for_moves_that_end_around_the_holder(self) -> None:
        for holder, to, can in (((4, 1), (3, 1), True), ((2, 2), (3, 1), True), ((2, 2), (5, 1), False)):
            with self.subTest(holder=holder, to=to):
                game = self.begin(wick=(1, 1), moth=holder, rival=(2, 1), rival_brute=(1, 2))
                self.make("wick", "Blade")
                self.make("moth", "Spear", "Wyvern Lord", weapon="SWORD_SIEGLINDE")
                self.assertEqual(self.spot("wick", to) is not None, can)
                if can:
                    game.act("wick", to)
                    self.assertEqual(game.unit("wick").at, to)

    def test_b96_and_whoever_can_walk_there_still_can(self) -> None:
        self.begin(wick=(1, 1), moth=(2, 2), rival=(12, 2))
        self.make("wick", "Blade")
        self.make("moth", "Spear", "Wyvern Lord", weapon="SWORD_SIEGLINDE")
        self.assertEqual(self.spot("wick", (5, 1)), 4)

    def test_b96_one_extra_action_a_turn_for_the_whole_team(self) -> None:
        places: dict[str, Any] = {"wick": (3, 4), "vey": (3, 6), "moth": (2, 5)}
        for first, second in (("wick", "vey"), ("moth", "vey"), ("wick", "moth")):
            with self.subTest(first=first, second=second):
                game = self.begin(**places, rival=(4, 4), rival_brute=(4, 6), rival_blade=(12, 2))
                self.make("moth", "Blade", "Assassin", weapon="SWORD_SIEGLINDE")
                self.make("wick", "Blade")
                self.make("vey", "Blade")
                for who, rival in ((first, "rival"), (second, "rival_brute")):
                    at = game.unit(who).at
                    game.stand(rival, (at[0] + 1, at[1]))
                    game.set(rival, health=1)
                    game.attack(who, at, rival, "hit")
                self.assertEqual((self.has_gone(first), self.has_gone(second)), (False, True))

    def test_b96_and_one_element(self) -> None:
        game = self.begin(wick=(3, 4), vey=(3, 6), moth=(2, 5), rival=(4, 4), rival_brute=(4, 6))
        self.make("moth", "Mage", "Mage Knight", weapon="SWORD_SIEGLINDE")
        self.make("wick", "Blade")
        self.make("vey", "Blade")
        game.attack("wick", (3, 4), "rival", "hit", "miss")
        game.attack("vey", (3, 6), "rival_brute", "hit", "miss")
        self.assertEqual((game.troubles("rival"), game.troubles("rival_brute")), ({"burning"}, frozenset()))

    def test_b96_sieglinde_shares_her_holders_newest_power(self) -> None:
        game = self.begin(wick=(3, 4), moth=(2, 3), rival=(4, 4))
        self.make("wick", "Mage")
        before = self.look("wick", (3, 4), "rival")[0].crit
        self.make("moth", "Shield", "Hero", "Swordmaster", "Swordmaster", weapon="SWORD_SIEGLINDE")
        self.assertEqual(self.look("wick", (3, 4), "rival")[0].crit, before + 15, "in the tiles around them")
        game.stand("moth", (1, 4))
        self.assertEqual(self.look("wick", (3, 4), "rival")[0].crit, before, "not two tiles away")

    def test_b96_only_the_newest(self) -> None:
        self.begin(wick=(3, 4), moth=(2, 3), rival=(4, 4))
        self.make("wick", "Mage")
        before = self.look("wick", (3, 4), "rival")[0].crit
        self.make("moth", "Shield", "Swordmaster", "Hero", weapon="SWORD_SIEGLINDE")
        self.assertEqual(self.look("wick", (3, 4), "rival")[0].crit, before)


class Nobody(Powers):
    def test_b22_in_a_fight_from_the_tables_nobody_has_a_power(self) -> None:
        self.begin(wick=(3, 4), rival=(4, 4))
        self.make("wick", "Blade")
        plain = self.without("wick", (3, 4), "rival")
        self.game.write(self._mate("wick") + START, bytes(3))
        self.assertEqual(self.look("wick", (3, 4), "rival"), plain)

    def test_b57_pictures_of_the_new_commands(self) -> None:
        game = self.begin(wick=(3, 4), moth=(4, 4), rival=(3, 6), rival_blade=(12, 2))
        self.make("wick", "Surgeon", "Necromancer", "Bishop", "Bishop")
        game.set("moth", health=10)
        game.walk("wick", 3, 4)
        self.assertIn("Heal", game.menu())
        game.screenshot("power_menu")
        game.choose("Heal")
        game.screenshot("power_heal")
        self.assertTrue((SHOTS / "power_heal.png").exists())


class Raised(Powers):
    def test_b22_nobody_gets_up_on_the_tile_whoever_raises_them_stands_on(self) -> None:
        """Found by random_circuits.py: whoever is acting isn't on the game's map of who stands where."""
        game = self.begin(wick=(2, 4), lord=(3, 4), rival=(4, 4), rival_blade=(12, 2), rival_brute=(12, 8))
        self.make("wick", "Hexer", "Necromancer")
        game.set("rival", health=1)
        game.attack("lord", (3, 4), "rival", "hit")
        game.stand("lord", (1, 8))
        game.walk("wick", 4, 4)
        game.choose("Raise")
        game.press("A", 60)
        game.wait(60)
        places = [unit.at for unit in game.units() if unit.alive]
        self.assertEqual(sum(unit.alive for unit in game.units("blue")), 3)
        self.assertEqual(len(set(places)), len(places), places)


class SecondClasses(Powers):
    def test_b23_a_second_paladin_rides_half_as_far(self) -> None:
        for classes, far in ((("Paladin",), 7), (("Paladin", "Hero", "Paladin"), 7), (("Hero", "Paladin"), None)):
            with self.subTest(classes):
                game = self.begin(wick=(3, 4), rival=(4, 4), rival_brute=(13, 8))
                self.make("wick", "Blade", *classes)
                moves = game.read(symbol("gClassData") + (constant(f"JOB_{classes[0].upper()}") - 1) * 84 + 0x12, 1)[0]
                game.aim("wick", (3, 4), "rival")
                game.dice("hit", "miss")
                game.press("A", 30)
                for _ in range(60):
                    if game.find_proc("gProcScr_PlayerPhase") and game.is_our_turn():
                        break
                    game.wait(10)
                game.wait(30)
                self.assertEqual(max(movement(game).values()), far or moves // 2)

    def test_b23_a_second_assassin_acts_again_once_a_fight(self) -> None:
        for classes, second_time in ((("Assassin",), True), (("Hero", "Assassin"), False)):
            with self.subTest(classes):
                game = self.begin(wick=(3, 4), rival=(4, 4), rival_brute=(8, 8), rival_blade=(13, 1))
                self.make("wick", "Blade", *classes)
                for who in ("rival", "rival_brute"):
                    game.set(who, health=1)
                game.attack("wick", (3, 4), "rival", "hit")
                self.assertFalse(self.has_gone("wick"))
                self.pass_quietly()
                x, y = game.unit("wick").at
                game.stand("rival_brute", (x + 1, y))
                game.attack("wick", (x, y), "rival_brute", "hit")
                self.assertEqual(self.has_gone("wick"), not second_time)

    def test_b23_a_second_swordmasters_criticals_double(self) -> None:
        for classes, times in ((("Hero", "Swordmaster"), 2), (("Hero", "Swordmaster", "Swordmaster"), 3)):
            with self.subTest(classes):
                game = self.begin(wick=(3, 4), rival=(4, 4))
                self.make("wick", "Archer", *classes)
                self.assertEqual(self.more_crit("wick", (3, 4), "rival"), 15)
                plain = self.look("wick", (3, 4), "rival")[0].damage
                game.attack("wick", (3, 4), "rival", "hit crit", "miss")
                self.assertEqual(self.lost("rival"), [times * plain])

    def test_b23_a_second_necromancer_raises_only_someone_beside_them(self) -> None:
        for classes, far in ((("Necromancer",), True), (("Druid", "Necromancer"), False)):
            with self.subTest(classes):
                game = self.begin(wick=(2, 5), lord=(3, 4), rival=(4, 4), rival_blade=(12, 2))
                self.make("wick", "Hexer", *classes)
                game.set("rival", health=1)
                game.attack("lord", (3, 4), "rival", "hit")
                self.assertEqual("Raise" in self.commands("wick"), far)
                game.stand("wick", (4, 5))
                self.assertIn("Raise", self.commands("wick"))

    def test_b57_a_legendary_sniper_shoots_five_tiles(self) -> None:
        for x, reached in ((6, True), (7, False)):
            with self.subTest(x):
                self.begin(wick=(1, 1), rival=(x, 1))
                self.make("wick", "Blade", "Sniper", "Ranger", "Sniper")
                self.assertEqual("Attack" in self.commands("wick"), reached)

    def test_b57_the_tiles_a_legendary_sniper_can_hit(self) -> None:
        game = self.begin(wick=(1, 1), rival=(13, 8))
        self.make("wick", "Blade", "Sniper", "Ranger", "Sniper")
        game.point(1, 1)
        game.press("A", 40)
        rows = game.u32(symbol("gBmMapRange"))
        shown = {(x, y) for y in range(10) for x, n in enumerate(game.read(game.u32(rows + 4 * y), 15)) if n}
        # The arena is bare here, so every tile they can walk to counts
        moves = game.read(symbol("gClassData") + (constant("JOB_SNIPER") - 1) * 84 + 0x12, 1)[0]
        meant = {(x, y) for x in range(15) for y in range(10) if abs(x - 1) + abs(y - 1) <= moves + 5}
        meant -= {(x, y) for x, y in meant if not (0 < x < 14 and 0 < y < 9)}
        self.assertEqual({(x, y) for x, y in shown if 0 < x < 14 and 0 < y < 9}, meant)
        game.screenshot("fixes3_sniper_tiles")

    def test_b22_what_a_mages_burn_looks_like(self) -> None:
        """It had no mark, so nobody saw that it was there."""
        game = self.begin(wick=(2, 4), rival=(4, 4))
        self.make("wick", "Mage")
        game.attack("wick", (2, 4), "rival", "hit")
        self.assertTrue(game.call("Trouble_PutMarks", game.unit_address("rival")))
        game.screenshot("fixes3_singed")


class Told(Powers):
    def test_b22_a_weapon_knocked_loose_is_told(self) -> None:
        game = self.begin(wick=(3, 4), rival=(4, 4))
        self.make("wick", "Blade", "Rogue")
        game.aim("wick", (3, 4), "rival")
        game.dice("hit", "miss")
        game.press("A", 4)
        said = set()
        for _ in range(60):
            game.wait(5)
            said.add(game.message)
        self.assertIn("KNOCKED_LOOSE", said)


class Charge(Powers):
    def test_b57_who_else_a_charge_hits_is_marked(self) -> None:
        for legend, marked in (("Great Knight", {(4, 4), (5, 4)}), ("", set())):
            with self.subTest(legend):
                game = self.begin(wick=(1, 4), rival=(3, 4), rival_brute=(4, 4), rival_blade=(5, 4))
                self.make("wick", "Blade", "Great Knight", "Paladin", legend)
                game.aim("wick", (2, 4), "rival")
                game.wait(20)
                corners = set(small_sprites(game))
                found = {(x, 4) for x in (4, 5, 6) if {(16 * x, 64), (16 * x + 8, 72)} <= corners}
                self.assertEqual(found, marked)
                game.screenshot(f"fixes4_charge_{len(legend)}")
