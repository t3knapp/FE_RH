"""The Crowdpleaser, whose team lives off the roar: B100. docs/arena/CROWDPLEASER.md has the numbers.

Every bout here is one of a run. The noble, Orsa and Kesh have 20 health each, so a hit has to do 7 to count.
"""

import unittest

from building import SWORD_STEEL, BuildFight
from resting import all_rows, coins, find_stop, go_to, hold, item, pick, too_long, wait_page
from seeing import words
from test_classes import job
from test_run import MATE, RunTest

from game import DEAD, TITLE, UNIT, constant, symbol

OURS = ("lord", "orsa", "kesh")
HEALTH = 20
FULL = 10
SOLID = 8  # what the captain's sword does to them here
VULNERARY = 0x6C
MIDDLING = {"power": 5, "skill": 5, "speed": 5, "defense": 2, "resistance": 0}
CLASSES = 8  # where struct Mate says which


class Bar(RunTest):
    """A bout with only the captain, who stands beside Kesh. Orsa is on Kesh's other side, and the noble below."""

    house = "CROWDPLEASER"
    game: BuildFight

    def run_from(self, step: str, won: int = 0, house: str = "", past: int = 0, seed: int = 1) -> BuildFight:
        self.game = BuildFight()
        self.addCleanup(self.game.close)
        self.game.wait(TITLE)
        self.game.start_run(seed, step, won, past=past, house=house or self.house)
        return self.game

    def bout(self, roar: int = FULL, won: int = 0, animations: bool = False, **more: int | str) -> BuildFight:
        game = self.run_from("ROAD", won, house=str(more.get("house", "")), past=int(more.get("past", 0)))
        self.wait_for("ROAD")
        health = int(more.get("health", HEALTH))
        for who in OURS:
            game.set(who, health=health, max_health=health)
        for who, thing in more.items():
            if who in OURS:
                hold(game, who, (SWORD_STEEL, 30), (item(str(thing)), 5))
        game.wait_for_turn()
        self.front(animations)
        if roar != FULL:
            self.set_bar(roar)
        return game

    def front(self, animations: bool = False) -> None:
        """Everyone in their place, with plain numbers"""
        game = self.game
        if animations:  # there is only a scene for a class that the original gave this weapon
            game.write(game.unit_address("captain") + 4, game.read(game.unit_address("kesh") + 4, 4))
        else:
            game.animations_off()
        for unit in list(game.units("red"))[1:]:
            game.write(symbol("gUnitArrayRed") + (unit.slot - 0x81) * UNIT + 12, b"\5\0\0\0")
        for who in OURS:
            game.write(game.unit_address(who) + 0x28, bytes([181] * 8))
            game.set(who, **MIDDLING)
        game.plain(
            "captain", SWORD_STEEL, power=SOLID + 2 - game.call("GetItemMight", SWORD_STEEL), health=60, max_health=60
        )
        ground = game.terrain(*game.unit("kesh").at)
        gone = {u.at for u in game.units("red") if u.state & DEAD}
        x, y = next(
            (x, y)
            for y in range(2, 9)
            for x in range(3, 12)
            if all(
                game.terrain(x + dx, y + dy) == ground and (x + dx, y + dy) not in gone
                for dx in (-1, 0, 1, 2)
                for dy in (0, 1)
            )
        )
        corners = [(1, 1), (2, 1), (3, 1), (4, 1)]
        for who, at in zip((*OURS, "captain"), corners, strict=True):
            game.stand(who, at)
        self.places = {"kesh": (x, y), "orsa": (x - 1, y), "lord": (x, y + 1), "captain": (x + 1, y)}
        for who, at in self.places.items():
            game.stand(who, at)
        self.hold_captain()
        game.write(game.place("gDemand"), bytes(2))  # nothing else pays

    def hold_captain(self) -> None:
        """They stay beside Kesh. Else they walk to whoever isn't guarded."""
        unit = self.game.unit_address("captain")
        steps = self.game.read(self.game.u32(unit + 4) + 0x12, 1)[0]
        self.game.write(unit + 0x1D, bytes([256 - steps]))

    # ---------------------------------------------------------------- the bar

    @property
    def bar(self) -> int:
        """What there is. Everyone has to show the same."""
        shown = {u.health for u in self.game.units("blue") if not u.state & DEAD}
        self.assertEqual(shown, {self.game.roar}, "everyone's health is the roar")
        return self.game.roar

    def set_bar(self, roar: int) -> None:
        self.game.call("Crowd_Cheer", (roar - self.game.roar) & 0xFFFFFFFF)

    def attack(self, *dice: str, who: str = "kesh") -> None:
        self.game.attack(who, self.places[who], "captain", *dice)

    def aim(self, who: str = "kesh"):
        seen = self.game.aim(who, self.places[who], "captain")
        for _ in range(4):
            self.game.press("B", 30)
        return seen

    def pass_turn(self, *dice: str) -> None:
        self.game.pass_turn(*dice)

    def ends(self, *dice: str) -> None:
        """Our turn is over, and the run with it."""
        self.game.point(*self.game._empty_spot())
        self.game.press("A", 40)
        self.game.choose("End")
        self.game.dice(*dice)
        self.wait_for_the_end()

    def wait_for_the_end(self) -> None:
        for _ in range(150):
            if self.game.message == "BOUT_LOST":
                return
            self.game.wait(10)
        self.game.screenshot("bar_never_lost")
        self.fail(f"the run goes on with {self.game.roar} roar")

    def make(self, who: str, start: str, second: str = "", legend: str = "") -> None:
        self.game.write(self.game.mate(who) + CLASSES, bytes([job(start), job(second), job(legend)]))

    def use(self, who: str = "kesh") -> bool:
        """The second thing in their hands. FALSE if it can't be used"""
        self.game.walk(who, *self.places[who])
        self.game.choose("Item")
        self.game.press("D", 8)
        self.game.press("A", 30)
        self.game.press("A", 60)
        if self.game.find_proc("sProc_Menu"):
            for _ in range(5):
                self.game.press("B", 20)
            return False
        self.game.settle()
        return True

    def is_guarded(self, who: str) -> bool:
        return bool(self.game.call("Bar_IsGuarded", self.game.unit_address(who)))

    def heal(self, by: str, whom: str) -> None:
        self.game.walk(by, *self.places[by])
        self.game.choose("Heal")
        self.game.aim_at(whom)
        self.game.settle()


class OneBar(Bar):
    def test_b100_a_run_starts_with_all_of_it(self) -> None:
        game = self.bout()
        self.assertEqual(self.bar, FULL)
        self.assertEqual({u.max_health for u in game.units("blue")}, {FULL})
        game.screenshot("bar_starts")

    def test_b100_other_houses_have_none(self) -> None:
        game = self.bout(house="STANDARD_BEARER")
        self.assertEqual({u.health for u in game.units("blue")}, {HEALTH})
        self.assertEqual(game.roar, 3)

    def test_b100_a_solid_hit_costs_2_on_anyone(self) -> None:
        for who in ("kesh", "lord"):
            with self.subTest(who):
                game = self.bout()
                if who == "lord":
                    game.stand("kesh", (self.places["kesh"][0] + 1, self.places["kesh"][1] + 1))
                    game.stand("lord", self.places["kesh"])
                    self.places["lord"] = self.places["kesh"]
                self.attack("hit", "hit", who=who)
                self.assertEqual(self.bar, FULL - 2)
                game.close()

    def test_b100_a_critical_costs_3_and_a_miss_nothing(self) -> None:
        self.bout()
        self.attack("hit", "miss")
        self.assertEqual(self.bar, FULL)
        self.pass_turn("crit", "miss")
        self.assertEqual(self.bar, FULL - 3 - 1)

    def test_b100_less_than_a_third_of_their_health_is_nothing(self) -> None:
        for damage, costs in ((6, 0), (7, 2)):
            with self.subTest(damage=damage):
                game = self.bout()
                game.set("kesh", defense=2 + SOLID - damage)
                self.assertEqual(self.aim()[1].damage, costs, "the forecast says so")
                self.attack("hit", "hit")
                self.assertEqual(self.bar, FULL - costs)
                game.close()

    def test_b100_the_third_goes_by_that_fighters_own_health(self) -> None:
        game = self.run_from("ROAD")
        self.wait_for("ROAD")
        for who in OURS:
            game.set(who, health=41, max_health=41)
        game.wait_for_turn()
        self.front()
        self.assertEqual(self.aim()[1].damage, 0, "8 is less than a third of 41")

    def test_b100_the_forecast_shows_what_it_costs(self) -> None:
        self.bout()
        ours, theirs = self.aim()
        self.assertEqual(theirs.damage, 2)
        self.assertGreater(ours.damage, 3, "rivals have health as ever")

    def test_b100_with_battle_scenes_too(self) -> None:
        game = self.bout(animations=True)
        self.game.aim("kesh", self.places["kesh"], "captain")
        game.dice("hit", "crit")
        game.press("A", 100)
        self.assertTrue(game.find_proc("gProc_ekrBattle"), "a scene")
        game.settle()
        self.assertEqual(self.bar, FULL - 3)
        game.wait(20)
        self.pass_turn("hit", "miss")
        self.assertEqual(self.bar, FULL - 3 - 2 - 1)

    def test_b100_each_new_turn_costs_1_or_2_if_nobody_attacked(self) -> None:
        self.bout()
        self.attack("miss", "miss")
        self.pass_turn("miss", "miss")
        self.assertEqual(self.bar, FULL - 1)
        self.pass_turn("miss", "miss")
        self.assertEqual(self.bar, FULL - 1 - 2)

    def test_b100_what_the_crowd_likes_fills_it(self) -> None:
        self.bout(roar=5)
        self.attack("crit", "miss")
        self.assertEqual(self.bar, 6)

    def test_b100_it_never_goes_over_10(self) -> None:
        self.bout()
        self.attack("crit", "miss")
        self.assertEqual(self.bar, FULL)

    def test_b100_it_survives_switching_off(self) -> None:
        game = self.bout()
        self.attack("hit", "hit")
        game.power_cycle()
        game.leave_title()
        game.wait_for_turn()
        self.assertEqual(self.bar, FULL - 2)
        self.pass_turn("hit", "miss")
        self.assertEqual(self.bar, FULL - 2 - 2 - 1)


class Spending(Bar):
    def test_b100_an_encore_costs_2(self) -> None:
        game = self.bout(roar=3)
        game.act("kesh", self.places["kesh"])
        game.order("Encore")
        game.press("A", 60)
        game.settle()
        self.assertEqual(self.bar, 1)

    def test_b100_nothing_can_be_bought_with_the_last_2(self) -> None:
        game = self.bout(roar=2)
        game.set_state("captain", "offBalance")
        game.chants("SHIELDS_UP")
        game.act("orsa", self.places["orsa"])
        game.order("Encore")
        self.assertTrue(game.find_proc("sProc_Menu"), "it says why not")
        for _ in range(4):
            game.press("B", 20)
        game.order("Chant", "Shields Up")
        for _ in range(3):
            game.press("A", 20)
        for _ in range(5):
            game.press("B", 20)
        game.walk("kesh", *self.places["kesh"])
        self.assertNotIn("Sure crit", game.menu())
        self.assertEqual(self.bar, 2)

    def sure_crit(self, *dice: str) -> None:
        game = self.game
        game.set_state("captain", "offBalance")
        game.walk("kesh", *self.places["kesh"])
        game.choose("Sure crit")
        game.press("A", 30)
        game.strike(*dice)

    def test_b100_a_sure_critical_costs_2(self) -> None:
        self.bout()
        self.sure_crit("hit", "miss")
        self.assertEqual(self.bar, FULL - 2)

    def test_b100_chants_cost_no_less_than_2(self) -> None:
        game = self.bout()
        game.chants("SWITCH", "SHIELDS_UP")
        game.act("kesh", self.places["kesh"])
        game.set_state("kesh", "braced", 0)
        game.order("Chant", "Shields Up")
        game.aim_at("kesh")
        game.settle()
        self.assertEqual((self.bar, game.state("kesh", "braced")), (FULL - 2, 1))

    def test_b100_chants_that_make_no_sense_here_are_left_out(self) -> None:
        left_out = {"Loyal Crowd", "Scars", "Season Tickets", "Headliner", "Stagehands"}
        met: set[str] = set()
        for seed in range(1, 9):
            game = self.run_from("CHANT", seed=seed)
            met |= set(all_rows(game))
            game.close()
        self.assertGreater(len(met), 4)
        self.assertFalse(met & left_out)

    def test_b100_all_roar_leaves_1_and_nobody_answers(self) -> None:
        game = self.bout(roar=6)
        game.carry("kesh", item("LIGHT_IVALDI"))
        plain = self.aim()[0].damage
        game.walk("kesh", *self.places["kesh"])
        game.choose("All roar")
        game.press("A", 30)
        ours, theirs = game.forecast()
        self.assertEqual((ours.damage, theirs.strikes), (plain + 5 * 3, False))
        game.strike("hit")
        self.assertEqual(self.bar, 1)

    def test_b100_a_captain_can_be_spared_for_2_but_not_with_the_last(self) -> None:
        for roar, spared in ((1, False), (6, True)):
            with self.subTest(roar=roar):
                game = self.bout(roar=roar)
                game.is_captain("captain", True)
                game.set("captain", health=1)
                self.game.aim("kesh", self.places["kesh"], "captain")
                game.dice("hit")
                game.press("A", 30)
                for _ in range(100):
                    if game.find_proc("sProc_Menu"):
                        break
                    game.wait(10)
                game.choose("Spare them")
                count = game.read(game.place("gSparedCount"), 1)[0]
                self.assertEqual(count, int(spared))
                if spared:
                    self.assertEqual(self.bar, roar + 1 - 2)
                else:
                    self.assertEqual(game.menu(), ["Finish them", "Spare them"], "still asking")
                game.close()


class TheEnd(Bar):
    def test_b100_a_hit_on_anyone_can_end_the_run(self) -> None:
        game = self.bout(roar=2)
        game.stand("lord", (1, 1))
        self.ends("hit", "miss")
        self.assertEqual((game.roar, game.turn), (0, 1), "and not only the turn after it")
        game.screenshot("bar_empty")

    def test_b100_so_can_the_turn_itself(self) -> None:
        self.bout(roar=2)
        self.ends("miss", "miss")

    def test_b100_so_can_a_falling_pillar(self) -> None:
        game = self.bout(roar=2)
        x, y = self.places["orsa"]
        rows = game.place("gMarkedRows")
        game.write(rows + 4 * y, (1 << x).to_bytes(4, "little"))
        self.ends("miss", "miss")
        self.assertEqual((game.roar, game.turn), (0, 1), "and not only the turn after it")

    def test_b100_a_new_run_follows(self) -> None:
        game = self.bout(roar=1)
        self.ends("hit", "miss")
        for _ in range(60):
            if not game.map_is_up():
                break
            game.press("A", 15)
        game.leave_title()
        self.wait_for("HOUSE")
        self.assertEqual(self.won, 0)

    def test_b100_the_last_point_is_still_life(self) -> None:
        self.bout(roar=4)
        self.attack("hit", "hit")
        self.pass_turn("miss", "miss")
        self.assertEqual(self.bar, 1)

    def test_b100_no_cheer_brings_it_back(self) -> None:
        game = self.bout(roar=2)
        game.aim("kesh", self.places["kesh"], "captain")
        game.dice("crit", "hit")
        game.press("A", 30)
        self.wait_for_the_end()

    def test_b100_a_captain_who_owes_holds_back_once(self) -> None:
        game = self.bout(roar=3)
        game.set_state("captain", "owes")
        self.attack("miss", "crit")
        self.assertEqual((self.bar, game.state("captain", "owes")), (3, 0))

    def test_b100_latona_saves_the_team_once_a_circuit(self) -> None:
        self.bout(roar=2, lord="STAFF_LATONA")
        self.attack("miss", "hit")
        self.assertEqual(self.bar, 2, "that hit cost nothing")
        self.ends("hit", "miss")

    def test_b100_latona_is_there_when_something_else_held_off_the_first_strike(self) -> None:
        for other in ("undying", "owes"):
            with self.subTest(other):
                game = self.bout(roar=2, lord="STAFF_LATONA")
                game.set("captain", speed=20)
                if other == "undying":
                    game.epithet("kesh", "UNDYING")
                else:
                    game.set_state("captain", "owes")
                self.attack("miss", "miss")
                self.pass_turn("hit", "miss", "hit")  # theirs, ours and theirs again
                self.assertEqual(self.bar, 2 - 1, "only the turn")
                game.close()

    def test_b100_latona_saves_it_from_the_turn_too(self) -> None:
        self.bout(roar=2, lord="STAFF_LATONA")
        self.pass_turn("miss", "miss")
        self.assertEqual(self.bar, 2)


class OtherHarm(Bar):
    def test_b100_a_pillar_costs_2(self) -> None:
        game = self.bout()
        x, y = self.places["orsa"]
        game.write(game.place("gMarkedRows") + 4 * y, (1 << x).to_bytes(4, "little"))
        self.pass_turn("miss", "miss")
        self.assertEqual(self.bar, FULL - 2 - 2)

    def test_b100_a_small_burn_costs_nothing(self) -> None:
        for health, costs in ((20, 0), (15, 2)):  # a turn of it does 5 in the first circuit
            with self.subTest(health=health):
                game = self.bout(health=health)
                game.trouble("orsa", "burning", by="captain")
                self.pass_turn("miss", "miss")
                self.assertEqual(self.bar, FULL - 2 - costs)
                game.close()

    def test_b100_a_devil_weapon_costs_1_a_swing_and_never_the_last(self) -> None:
        for roar, left in ((FULL, FULL - 1), (1, 1)):
            with self.subTest(roar=roar):
                game = self.bout(roar=roar)
                game.carry("kesh", item("AXE_DEVIL"))
                self.attack("hit", "miss")
                self.assertEqual(self.bar, left)
                game.close()

    def test_b100_firewater_costs_2(self) -> None:
        game = self.bout(kesh="FIREWATER")
        before = self.aim()[0].damage
        self.assertTrue(self.use())
        self.assertEqual(self.bar, FULL - 2)
        self.pass_turn("miss", "miss")
        self.assertEqual(self.aim()[0].damage, before + 4)
        game.close()
        self.bout(roar=2, kesh="FIREWATER")
        self.assertFalse(self.use(), "not with the last 2")


class Guards(Bar):
    """Healing never fills the bar. The next hit on whoever is healed costs nothing."""

    def test_b100_medicine_guards_from_the_next_hit(self) -> None:
        for thing in ("VULNERARY", "RAW_STEAK", "ELIXIR"):
            with self.subTest(thing):
                game = self.bout(roar=6)
                hold(game, "kesh", (SWORD_STEEL, 30), (VULNERARY if thing == "VULNERARY" else item(thing), 3))
                game.stand("orsa", (1, 1))
                game.stand("lord", (2, 1))
                self.assertTrue(self.use())
                self.assertEqual(self.bar, 6, "healing never fills it")
                game.screenshot(f"bar_guarded_{thing.lower()}")
                self.pass_turn("hit", "miss")
                self.assertEqual(self.bar, 6 - 2, "only the turn")
                game.close()

    def test_b100_it_works_with_a_full_bar_too(self) -> None:
        game = self.bout()
        hold(game, "kesh", (SWORD_STEEL, 30), (VULNERARY, 3))
        self.assertTrue(self.use())
        self.pass_turn("miss", "miss")
        self.assertFalse(self.use(), "one at a time")
        self.assertEqual(self.aim()[1].damage, 0, "the forecast knows")
        self.attack("hit", "hit")
        self.assertEqual(self.bar, FULL - 2)

    def test_b100_a_guard_holds_for_one_hit(self) -> None:
        game = self.bout()
        hold(game, "kesh", (SWORD_STEEL, 30), (VULNERARY, 3))
        game.stand("orsa", (1, 1))
        game.stand("lord", (2, 1))
        self.use()
        self.pass_turn("hit", "miss")
        self.attack("miss", "hit")
        self.assertEqual(self.bar, FULL - 2 - 2)

    def test_b100_looking_at_the_forecast_uses_nothing_up(self) -> None:
        game = self.bout()
        hold(game, "kesh", (SWORD_STEEL, 30), (VULNERARY, 3))
        self.use()
        self.pass_turn("miss", "miss")
        for _ in range(2):
            self.assertEqual(self.aim()[1].damage, 0)

    def test_b100_a_guard_survives_switching_off(self) -> None:
        game = self.bout()
        hold(game, "kesh", (SWORD_STEEL, 30), (VULNERARY, 3))
        self.use()
        game.power_cycle()
        game.leave_title()
        game.wait_for_turn()
        self.hold_captain()
        self.pass_turn("miss", "miss")
        self.assertEqual(self.aim()[1].damage, 0)

    def test_b100_a_surgeon_guards_a_teammate(self) -> None:
        self.bout()
        self.make("orsa", "Surgeon")
        self.heal("orsa", "kesh")
        self.assertEqual(self.bar, FULL)
        self.assertEqual(self.aim()[1].damage, 0)

    def test_b100_so_does_a_staff(self) -> None:
        for animations in (False, True):
            with self.subTest(animations=animations):
                game = self.bout(animations=animations)
                game.carry("orsa", item("STAFF_HEAL"))
                game.walk("orsa", *self.places["orsa"])
                game.choose("Staff")
                game.press("A", 30)
                game.aim_at("kesh")
                game.settle()
                self.assertEqual(self.bar, FULL)
                self.assertEqual(self.aim()[1].damage, 0)
                game.close()

    def test_b100_staves_that_reach_far_do_too(self) -> None:
        """With a full bar, and not on whoever is guarded already."""
        for staff in ("PHYSIC", "FORTIFY"):
            with self.subTest(staff):
                game = self.bout()
                game.write(game.unit_address("orsa") + 0x14, bytes([20]))  # power, for the reach
                game.carry("orsa", item("STAFF_" + staff))
                game.walk("orsa", *self.places["orsa"])
                game.choose("Staff")
                game.press("A", 30)
                if staff == "PHYSIC":
                    game.aim_at("kesh")
                else:
                    game.press("A", 30)
                game.settle()
                self.assertEqual(self.bar, FULL)
                self.assertTrue(self.is_guarded("kesh"))
                self.assertEqual(self.is_guarded("lord"), staff == "FORTIFY")
                at = game.unit_address("orsa")
                game.call("Bar_Guard", at)  # asked like this, the list has them in it too
                can = game.call("CanUnitUseItem", at, item("STAFF_" + staff) | 5 << 8)
                self.assertEqual(can, int(staff == "PHYSIC"), "the noble is left, or nobody")
                game.close()

    def test_b100_a_druids_own_attack_guards_them(self) -> None:
        self.bout()
        self.make("kesh", "Mage", "Druid")
        self.attack("hit", "miss")
        self.assertEqual(self.bar, FULL)
        self.pass_turn("hit", "miss")
        self.assertEqual(self.bar, FULL - 1)

    def test_b100_a_weapon_that_drinks_guards_for_the_next_hit(self) -> None:
        for animations in (False, True):
            with self.subTest(animations=animations):
                game = self.bout(roar=6, animations=animations)
                game.carry("kesh", item("SWORD_RUNESWORD"))
                game.stand("orsa", (1, 1))
                game.stand("lord", (2, 1))
                self.attack("hit", "hit")
                self.assertEqual(self.bar, 4, "not in the same exchange")
                self.pass_turn("hit", "miss")
                self.assertEqual(self.bar, 4 - 1)
                game.close()

    def test_b100_a_bishop_guards_everyone_near(self) -> None:
        self.bout()
        self.make("orsa", "Surgeon", "Bishop")
        self.heal("orsa", "kesh")
        for who in ("kesh", "lord"):
            self.assertTrue(self.is_guarded(who), who)


class Builds(Bar):
    def test_b100_a_berserker_goes_by_what_is_missing_from_the_bar(self) -> None:
        self.bout()
        self.make("kesh", "Blade", "Berserker")
        full = self.aim()[0].damage
        self.set_bar(4)
        self.assertEqual(self.aim()[0].damage, full + HEALTH * 6 // 10 // 4)

    def test_b100_a_legendary_berserker_costs_1_less_with_8_roar(self) -> None:
        self.bout()
        self.make("kesh", "Blade", "Berserker", "Berserker")
        self.assertEqual(self.aim()[1].damage, 1)
        self.set_bar(7)
        self.assertEqual(self.aim()[1].damage, 2)

    def test_b100_a_shield_and_a_general_take_off_twice_as_much(self) -> None:
        for name, second, whose, off in (("Shield", "", "orsa", 4), ("Blade", "General", "kesh", 4)):
            for damage, costs in ((6 + off, 0), (7 + off, 2)):
                with self.subTest(name, second=second, damage=damage):
                    game = self.bout()
                    self.make(whose, name, second)
                    game.set("captain", power=damage + 2 - game.call("GetItemMight", SWORD_STEEL))
                    self.assertEqual(self.aim()[1].damage, self.costs_of(damage - off))
                    self.assertEqual(self.costs_of(damage - off), costs)
                    game.close()

    @staticmethod
    def costs_of(damage: int) -> int:
        return 2 if damage * 3 >= HEALTH else 0

    def test_b100_brawlers_go_by_the_bar(self) -> None:
        game = self.bout()
        game.past("BRAWLER", big=True)
        full = self.aim()[0].damage
        self.set_bar(7)
        self.assertEqual(self.aim()[0].damage, full + 5, "under three quarters")

    def test_b100_priests_guard_for_the_roar_that_is_spent(self) -> None:
        for big, guarded in ((False, 1), (True, 2)):
            with self.subTest(big=big):
                game = self.bout()
                game.past("PRIEST", big=big)
                game.noble_was("PRIEST")
                game.act("kesh", self.places["kesh"])
                game.order("Encore")
                game.press("A", 60)
                game.settle()
                self.assertEqual(self.bar, FULL - 2, "it fills nothing")
                self.assertEqual(sum(self.is_guarded(who) for who in OURS), guarded)
                game.close()

    def test_b100_the_undying_shrug_off_what_would_empty_it(self) -> None:
        game = self.bout(roar=2)
        game.epithet("kesh", "UNDYING")
        self.attack("miss", "hit")
        self.assertEqual(self.bar, 2)

    def test_b100_a_mirror_gives_back_the_whole_hit(self) -> None:
        self.bout(kesh="CRACKED_MIRROR")
        self.attack("miss", "hit")
        self.assertEqual(self.game.unit("captain").health, 60 - SOLID)

    def test_b100_the_gift_waits_until_8_is_won_back(self) -> None:
        game = self.bout()
        self.attack("miss", "miss")
        self.pass_turn("miss", "miss")
        self.assertEqual(self.bar, 9)
        self.assertFalse(any(game.read(game.place("gThrown"), 2)), "nobody earned it")
        self.set_bar(7)
        game.set("captain", health=60)
        self.attack("crit", "miss")
        self.assertEqual(self.bar, 8)
        self.assertTrue(any(game.read(game.place("gThrown"), 2)))


class BetweenBouts(Bar):
    def test_b100_it_stays_where_it_was(self) -> None:
        game = self.bout()
        self.attack("miss", "hit")
        self.win()
        self.wait_for("LEVEL")
        wait_page(game)
        self.assertEqual(game.roar, FULL - 2)
        for unit in game.units("blue"):
            self.assertEqual((unit.health, unit.max_health), (HEALTH + 1, HEALTH + 1), "their own, and a level")
        self.assertEqual(coins(game), constant("PURSE_1"), "no coins for roar")
        game.power_cycle()
        game.leave_title()
        self.wait_for("ROAD")
        self.assertEqual(game.roar, FULL - 2)
        self.to_fight()
        self.assertEqual(self.bar, FULL - 2)

    def test_b100_the_closing_words_name_only_the_purse(self) -> None:
        game = self.bout()
        for unit in list(game.units("red")):
            game.write(symbol("gUnitArrayRed") + (unit.slot - 0x81) * UNIT + 12, b"\5\0\0\0")
        game.act("lord", game.unit("lord").at)
        game.wait(180)
        game.screenshot("bar_won")
        self.assertEqual(words(game), f"The bout is yours. Purse {constant('PURSE_1')}. The roar stays.")

    def test_b100_only_patching_up_fills_it(self) -> None:
        for roar, after in ((3, 7), (8, 10)):
            with self.subTest(roar=roar):
                game = self.bout(roar=roar)
                self.win()
                self.wait_for("REST")
                while "Recruit" not in all_rows(game):  # who picks a class comes first
                    pick(game, all_rows(game)[0])
                    game.wait(20)
                seen = go_to(game, "Patch")
                self.assertIn(str(roar), " ".join(seen.beside))
                self.assertIn("4", seen.about[0])
                game.screenshot("bar_rest")
                pick(game, "Patch")
                self.assertIn(f"{after}/10", wait_page(game).rows[0])
                game.screenshot("bar_patched")
                self.to_fight()
                self.assertEqual(self.bar, after)
                game.close()

    def test_b100_the_house_can_be_picked(self) -> None:
        game = self.run_from("")
        seen = wait_page(game, "house")
        self.assertIn("The Crowdpleaser", seen.rows)
        pick(game, "Crowdpleaser")
        for title in ("Who are", "weapon", ""):
            wait_page(game, title)
            game.press("A", 6)
        self.wait_for("FIGHTERS")
        wait_page(game, "Take two")
        for _ in range(2):
            game.press("A", 6)
        pick(game, "my team")
        self.leave("FIGHTERS")
        self.wait_for("CHANT")
        game.press("A", 6)
        self.to_fight()
        self.assertEqual(self.bar, FULL)
        self.assertEqual(self.field(MATE[0]), 0)

    def test_b100_the_yoke_is_never_offered(self) -> None:
        game = self.run_from("REST", won=1)
        wait_page(game)
        self.assertFalse(game.call("Charm_Fits", item("YOKE")))


if __name__ == "__main__":
    unittest.main()


class NoHealth(Bar):
    def test_b100_no_page_shows_health(self) -> None:
        for step, prize in (("LEVEL", ""), ("REWARD", "RECRUIT")):
            with self.subTest(step):
                stop = find_stop(1, 1, prize) if prize else 0
                self.game = game = BuildFight()
                game.wait(TITLE)
                game.start_run(1, step, 1, stop, house=self.house)
                seen = wait_page(game)
                for _ in range(seen.count):
                    seen = wait_page(game)
                    self.assertNotIn("Health", " ".join([*seen.rows, *seen.about, *seen.beside]))
                    self.assertEqual(too_long(game), [])
                    game.press("D", 6)
                game.screenshot(f"fixes4_no_health_{step.lower()}")
                game.close()

    def test_b1_whoever_is_on_offer_has_their_health(self) -> None:
        for house, says in (("STANDARD_BEARER", "Health"), ("BEASTMASTER", "Health"), ("CROWDPLEASER", "Shrugs off")):
            with self.subTest(house):
                game = self.run_from("FIGHTERS", house=house)
                seen = wait_page(game)
                words = next(line for line in seen.beside if says in line)
                self.assertGreater(int(words.split()[-1]), 0, words)
                self.assertEqual(too_long(game), [])
                game.screenshot(f"fixes4_on_offer_{house.lower()}")
                game.close()

    def test_b100_a_staff_talks_of_guarding(self) -> None:
        game = self.bout()
        game.call("GetStringFromIndex", 0x4AF)
        self.assertEqual(game.message, "BAR_STAFF_HEAL")
