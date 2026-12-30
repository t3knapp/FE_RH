"""The seventeen challenges, each done and just missed, in the real game: B72. docs/arena/PROGRESSION.md"""

import struct
import unittest

from building import AXE_STEEL, BOW_STEEL, FIRE, HEAL, SWORD_STEEL, BuildFight
from resting import item, wait_page
from saving import CHALLENGES, bits
from test_packs import Offers
from test_unlocks import Unlocks

from game import DEAD, HOUSES, TITLE, UNIT, constant, symbol

HOUSE = 7  # in struct Run
HARM_FLOOR, HARM_SPLASH = 2, 3
OTHERS = ("brute", "blade", "archer", "guard", "caster", "runner")


class Challenges(Unlocks):
    """Kesh stands beside a captain who can hardly stand, in a bout of a run. Nobody else of theirs is left."""

    def setUp(self) -> None:
        self.earlier(0)

    def bout(self, won: int = 0, house: str = "") -> BuildFight:
        fight = self.run_bout(won)
        fight.write(fight.place("gRun") + HOUSE, bytes([HOUSES.index(house)]))
        return fight

    def does(self, fight: BuildFight, challenge: str, yes: bool = True) -> None:
        self.assertIn(challenge, CHALLENGES)
        self.assertEqual(challenge in fight.known().challenges, yes, challenge)

    def fall(self, fight: BuildFight, who: str, by: str = "", how: int = HARM_FLOOR) -> None:
        """They are there again afterwards, so that they can fall once more."""
        place = fight.unit_address(who)
        before = fight.read(place, UNIT)
        fight.call("Fighter_Falls", place, fight.unit_address(by) if by else 0, how)
        if fight.unit_address_of(0x81) <= place:
            fight.write(place, before)

    def rival(self, fight: BuildFight, near: str) -> str:
        """One of the others is up again, with 1 health, beside this one. Says who"""
        unit = next(self.dead(fight))
        people = {constant(f"PID_RIVAL_{kind.upper()}"): f"rival_{kind}" for kind in OTHERS}
        people[constant("PID_RIVAL")] = "rival"
        who = people[unit.person]
        fight.write(fight.unit_address_of(unit.slot) + 12, bytes(4))
        x, y = fight.unit(near).at
        taken = {u.at for u in fight.units() if not u.state & DEAD}
        spots = ((x + 1, y), (x, y + 1), (x - 1, y), (x, y - 1))
        fight.plain(who, 0, health=1)
        fight.stand(who, next(s for s in spots if s not in taken and fight.terrain(*s) == fight.terrain(x, y)))
        return who

    def dead(self, fight: BuildFight):
        return (unit for unit in fight.units("red") if unit.state & DEAD)

    def strike(self, fight: BuildFight, answer: str = "") -> None:
        """Kesh brings the captain down. answer: what becomes of them"""
        fight.is_captain("captain", bool(answer))
        fight.aim("kesh", fight.unit("kesh").at, "captain")
        fight.dice("hit")
        fight.press("A", 30)
        if answer:
            for _ in range(60):
                if fight.find_proc("sProc_Menu"):
                    break
                fight.wait(5)
            fight.choose(answer)

    def to_the_end(self, fight: BuildFight) -> None:
        for _ in range(100):
            if fight.day_is_on() or fight.message == "FREE":
                return
            fight.press("A", 10)
        raise AssertionError("the bout never ended")


class WithRelics(Challenges):
    def test_b72_vidofnir_a_fight_won_with_three_pasts_shared(self) -> None:
        for pasts, yes in ((("SAILOR", "SOLDIER"), False), (("SAILOR", "SOLDIER", "DUELIST"), True)):
            with self.subTest(pasts):
                fight = self.bout()
                fight.noble_was("SOLDIER")  # beside Orsa the sailor and Kesh the duelist
                for past in pasts:
                    fight.past(past)
                self.does(fight, "THREE_PASTS", False)
                self.win(fight)
                self.does(fight, "THREE_PASTS", yes)

    def test_b72_gleipnir_two_down_with_one_attack(self) -> None:
        for shared, yes in ((False, False), (True, True)):
            with self.subTest(shared):
                fight = self.bout()
                self.rival(fight, "captain")
                fight.plain("kesh", AXE_STEEL)
                if shared:
                    fight.past("SAILOR", big=True)  # every axe reaches a second one
                self.strike(fight)
                fight.wait(400)
                self.does(fight, "TWO_AT_ONCE", yes)

    def test_b72_gleipnir_not_with_two_attacks(self) -> None:
        fight = self.bout()
        second = self.rival(fight, "captain")
        self.fall(fight, second, "orsa", HARM_SPLASH)
        fight.write(fight.unit_address(second) + 12, bytes([DEAD | 1, 0, 0, 0]))
        self.strike(fight)
        self.to_the_end(fight)
        self.does(fight, "TWO_AT_ONCE", False)

    def test_b72_ivaldi_a_fight_won_with_the_roar_at_ten(self) -> None:
        for roar, yes in ((3, False), (10, True)):
            with self.subTest(roar):
                fight = self.bout()
                fight.roar = roar
                self.win(fight)
                self.does(fight, "FULL_ROAR", yes)

    def test_b72_latona_three_saved_by_the_crowd_in_a_run(self) -> None:
        fight = self.bout()
        fight.roar = 4
        self.fall(fight, "orsa")
        fight.roar = 5
        for who in ("orsa", "orsa"):
            self.fall(fight, who)
            self.does(fight, "SAVED_THREE", False)
        self.fall(fight, "orsa")
        self.does(fight, "SAVED_THREE")

    def test_b72_sieglinde_three_teammates_around_the_standard_bearer(self) -> None:
        fight = self.bout(house="STANDARD_BEARER")
        self.fourth(fight)
        x, y = fight.unit("captain").at
        near = [(x + dx, y + dy) for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1), (2, 0), (0, 2), (-2, 0), (0, -2))]
        rival = self.rival(fight, "captain")
        fight.stand("lord", (x, y))
        fight.stand("captain", (1, 1))
        for who, at in zip(("orsa", "kesh", "wick"), near, strict=False):
            fight.stand(who, at)
        self.fall(fight, rival, "orsa", HARM_SPLASH)
        self.fall(fight, rival, "orsa", HARM_SPLASH)
        self.fall(fight, rival, "lord", HARM_SPLASH)
        self.fall(fight, rival, "kesh", HARM_SPLASH)
        fight.stand("wick", (x + 3, y))
        self.fall(fight, rival, "wick", HARM_SPLASH)
        self.does(fight, "AROUND_NOBLE", False)
        fight.stand("wick", near[2])
        self.fall(fight, rival, "wick", HARM_SPLASH)
        self.does(fight, "AROUND_NOBLE")

    def test_b72_sieglinde_only_as_the_standard_bearer(self) -> None:
        fight = self.bout(house="WARLORD")
        self.fourth(fight)
        rival = self.rival(fight, "captain")
        x, y = fight.unit("captain").at
        fight.stand("lord", (x, y))
        fight.stand("captain", (1, 1))
        for who, at in (("orsa", (x + 1, y + 1)), ("kesh", (x - 1, y + 1)), ("wick", (x + 1, y - 1))):
            fight.stand(who, at)
            self.fall(fight, rival, who, HARM_SPLASH)
        self.does(fight, "AROUND_NOBLE", False)

    def fourth(self, fight: BuildFight) -> None:
        fight.call("Team_Add", constant("PID_WICK"), constant("JOB_TRAPPER"))

    def test_b72_the_dragonstone_four_foods_for_one_beast(self) -> None:
        self.earlier(20)
        fight = BuildFight()
        self.addCleanup(fight.close)
        fight.wait(TITLE)
        fight.start_run(1, "READY", 1, house="BEASTMASTER")
        fight.wait_for_turn()
        hound, spider = (fight.unit_address_of(u.slot) for u in list(fight.units("blue"))[1:3])
        for beast, food in (
            *((hound, SWORD_STEEL), (hound, BOW_STEEL), (hound, FIRE), (hound, SWORD_STEEL)),
            *((hound, item("DRAGONSTONE")), (spider, HEAL)),
        ):
            fight.call("Beast_Eats", beast, food | 20 << 8)
            self.does(fight, "FOUR_FOODS", False)
        fight.call("Beast_Eats", hound, HEAL | 20 << 8)
        self.does(fight, "FOUR_FOODS")


class WithChants(Challenges):
    def test_b72_shields_up_a_big_fight_where_nobody_falls(self) -> None:
        for won, falls, yes in ((2, False, True), (1, False, False), (2, True, False)):
            with self.subTest(won=won, falls=falls):
                fight = self.bout(won)
                if falls:
                    fight.roar = 9
                    self.fall(fight, "orsa")
                self.win(fight)
                self.does(fight, "NOBODY_FELL", yes)

    def test_b72_shields_up_not_when_the_edge_took_someone(self) -> None:
        """The Crowdpleaser's people fall out of the bout, and nobody falls."""
        fight = self.bout(2, "CROWDPLEASER")
        fight.call("Bar_BoutBegins")
        fight.call("Bar_FallsOut", fight.unit_address("orsa"))
        fight.roar = 5
        self.win(fight)
        self.does(fight, "NOBODY_FELL", False)

    def test_b72_arm_me_the_last_blow_with_a_weapon_off_the_sand(self) -> None:
        for found, yes in ((True, True), (False, False)):
            with self.subTest(found):
                fight = self.bout()
                x, y = fight.unit("kesh").at
                fight.plain("kesh", 0 if found else AXE_STEEL)
                if found:
                    fight.write(fight.place("gSand"), bytes([AXE_STEEL, 15, x, y, 0, 0]))
                    fight.walk("kesh", x, y)
                    fight.choose("Take")
                    fight.choose("Attack")
                    fight.press("A", 30)
                    fight.dice("hit")
                    fight.press("A", 30)
                else:
                    self.strike(fight)
                self.to_the_end(fight)
                self.does(fight, "OFF_THE_SAND", yes)

    def test_b72_season_tickets_a_big_fight_without_spending_roar(self) -> None:
        for won, pays, yes in ((2, False, True), (1, False, False), (2, True, False)):
            with self.subTest(won=won, pays=pays):
                fight = self.bout(won)
                if pays:
                    fight.call("Crowd_Pay", 1)
                self.win(fight)
                self.does(fight, "NO_ROAR_SPENT", yes)

    def test_b72_season_tickets_not_with_all_the_roar_in_one_spell(self) -> None:
        fight = self.bout(2)
        fight.roar = 5
        fight.plain("kesh", item("LIGHT_IVALDI"))
        fight.write(fight.unit_address("kesh") + 0x28, bytes([181] * 8))
        fight.walk("kesh", *fight.unit("kesh").at)
        fight.choose("All roar")
        fight.press("A", 30)
        fight.dice("hit")
        fight.press("A", 30)
        self.to_the_end(fight)
        self.does(fight, "NO_ROAR_SPENT", False)


class WithMercy(Challenges):
    def test_b72_broken_chain_every_captain_of_a_circuit_spared(self) -> None:
        for won, before, answer, yes in (
            (2, "", "Spare them", True),
            (2, "", "Finish them", False),
            (2, "finished", "Spare them", False),
            (1, "", "Spare them", False),
        ):
            with self.subTest(won=won, before=before, answer=answer):
                fight = self.bout(won)
                fight.roar = 6
                if before:
                    fight.call("Tell_captain_finished", 0)
                self.strike(fight, answer)
                self.to_the_end(fight)
                self.does(fight, "ALL_SPARED", yes)

    def test_b72_five_captains_spared_over_any_number_of_runs(self) -> None:
        for spared, yes in ((3, False), (4, True)):
            with self.subTest(spared):
                self.earlier(0, spared=spared)
                fight = self.bout()
                fight.roar = 6
                self.strike(fight, "Spare them")
                self.to_the_end(fight)
                self.assertEqual(fight.known().spared, spared + 1)
                self.does(fight, "FIVE_SPARED", yes)
                fight.power_cycle()
                self.leave_and_wait(fight)
                self.assertEqual(fight.known().spared, spared + 1, "not again")

    def leave_and_wait(self, fight: BuildFight) -> None:
        fight.leave_title()
        fight.wait(60)


class WithPeople(Challenges):
    def test_b72_dunmar_comes_with_the_first_freedom(self) -> None:
        fight = self.bout(won=8)
        self.does(fight, "FREEDOM", False)
        self.strike(fight)
        self.to_the_end(fight)
        self.does(fight, "FREEDOM")

    def test_b72_the_last_one_standing(self) -> None:
        for gone, yes in ((("orsa",), False), (("orsa", "lord"), True)):
            with self.subTest(gone):
                fight = self.bout()
                fight.roar = 9
                for who in gone:
                    self.fall(fight, who)
                self.win(fight)
                self.does(fight, "LAST_STANDING", yes)

    def test_b72_the_darling_met_three_demands_in_a_run(self) -> None:
        fight = self.bout()
        for bout in range(3):
            self.does(fight, "THREE_DEMANDS", False)
            fight.call("Tell_demand_met", 0)
            self.does(fight, "THREE_DEMANDS", bout == 2)
            fight.call("Tell_demand_met", 0)  # a second one in the same bout counts no further
            self.does(fight, "THREE_DEMANDS", bout == 2)
            fight.call("Trials_BoutBegins")

    def test_b72_a_met_demand_is_told(self) -> None:
        """First blood by turn 2, in a bout whose crowd asks for that"""
        fight = self.bout()
        fight.write(fight.place("gDemand"), b"\1")
        before = fight.read(fight.place("gTrials"), 40)
        self.strike(fight)
        fight.wait(120)
        self.assertNotEqual(before, fight.read(fight.place("gTrials"), 40))

    def test_b72_a_beaten_beast_joins_the_list(self) -> None:
        for name in ("Winged", "Horned"):
            with self.subTest(name):
                fight = self.bout()
                job = symbol("gClassData") + 84 * (constant(f"JOB_{name.upper()}") - 1)
                fight.write(fight.unit_address("captain") + 4, struct.pack("<I", job))
                self.win(fight)
                self.does(fight, f"BEAT_{name.upper()}")
                self.does(fight, "BEAT_HORNED" if name == "Winged" else "BEAT_WINGED", False)

    def test_b72_legends_come_with_fight_six(self) -> None:
        for won, yes in ((4, False), (5, True)):
            with self.subTest(won):
                fight = self.bout(won)
                self.win(fight)
                self.does(fight, "FIGHT_SIX", yes)


class Kept(Challenges):
    def test_b72_it_is_open_for_good_even_if_the_run_is_lost(self) -> None:
        fight = self.bout()
        fight.roar = 9
        for _ in range(3):
            self.fall(fight, "orsa")
        self.lose(fight)
        self.leave_title(fight)
        self.does(fight, "SAVED_THREE")
        fight.power_cycle()
        fight.start_run()
        self.does(fight, "SAVED_THREE")

    def test_b72_a_fixed_fight_opens_nothing(self) -> None:
        fight = BuildFight.start("first")
        self.addCleanup(fight.close)
        fight.roar = 9
        for _ in range(3):
            self.fall(fight, "kesh")
        self.assertEqual(fight.known().done, 0)

    def test_b72_what_a_challenge_opens_can_turn_up(self) -> None:
        for challenge, relic in (("FULL_ROAR", "LIGHT_IVALDI"), ("SAVED_THREE", "STAFF_LATONA")):
            with self.subTest(challenge):
                self.assertTrue(bits((challenge,)))
                self.assertNotIn(item(relic), self.relics(()))
                self.assertIn(item(relic), self.relics((challenge,)))

    def relics(self, done: tuple[str, ...]) -> set[int]:
        self.earlier(0, done)
        with Offers.at("REWARD", won=1, prize="PACK") as game:
            wait_page(game)
            for who, kinds in (("lord", (0, 1, 2, 3)), ("orsa", (4, 5)), ("kesh", (6, 7))):
                game.teach(who, *kinds)
            packs = [game.roll(seed, 5, True, bout=8)[2] for seed in range(120)]
        return {thing for pack in packs if pack.name == "Relic" for thing, _ in pack.things}


if __name__ == "__main__":
    unittest.main()
