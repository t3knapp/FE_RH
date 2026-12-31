"""What the crowd names people for, in the real game: B25. The twelve are in docs/arena/TEAM.md."""

import unittest
from typing import Any

from building import AXE_STEEL, HEAL, SWORD_STEEL, BuildFight, BuildTest
from resting import all_rows, pick, wait_page

SOON = 0x80

LEVEL = 8  # in the game's own unit
HARD_TO_DROP = {"health": 60, "max_health": 60}


class Deeds(BuildTest):
    """Each deed gives its own name, and what is nearly it gives none."""

    def beats(self, *dice: str, ours: int = SWORD_STEEL, change=None, **numbers: Any) -> set[str]:
        """What Kesh earns by one attack on the rival, who is down after it"""
        fight = self.duel(ours, **numbers)
        if change:
            change(fight)
        self.attack(fight, *(dice or ("hit",)))
        self.assertTrue(self.is_down(fight, "rival"))
        return set(fight.earned("kesh"))

    def common(self, fight: BuildFight) -> None:
        """Nobody is alone or outgrown. Only two deeds a bout are kept for each, and rarer ones push out the common."""
        fight.stand("orsa", (3, 5))
        for who in ("kesh", "rival"):
            fight.write(fight.unit_address(who) + LEVEL, b"\1")

    def test_b25_the_undying_downs_someone_while_nearly_dead(self) -> None:
        for health, named in ((13, True), (14, False)):
            with self.subTest(health):
                earned = self.beats(kesh={"health": health}, rival={"health": 1})
                self.assertEqual("UNDYING" in earned, named)

    def test_b25_the_ox_downs_an_unhurt_rival_in_one_attack(self) -> None:
        for health, named in ((11, True), (10, False)):
            with self.subTest(health):
                earned = self.beats(change=self.common, rival={"health": health, "max_health": 11})
                self.assertEqual("OX" in earned, named)

    def test_b25_giantslayer_downs_someone_two_levels_higher(self) -> None:
        for level, named in ((3, True), (2, False)):
            with self.subTest(level):

                def grow(fight: BuildFight, level: int = level) -> None:
                    self.common(fight)
                    fight.write(fight.unit_address("kesh") + LEVEL, b"\1")
                    fight.write(fight.unit_address("rival") + LEVEL, bytes([level]))

                self.assertEqual("GIANTSLAYER" in self.beats(change=grow, rival={"health": 1}), named)

    def test_b25_a_captain_in_a_run_can_be_two_levels_higher(self) -> None:
        fight = self.run_bout(won=2)
        captain, kesh = (fight.read(fight.unit_address(who) + LEVEL, 1)[0] for who in ("captain", "kesh"))
        self.assertGreaterEqual(captain, 3 + 2)
        self.assertEqual(kesh, 1)

    def test_b25_the_peerless_wins_with_nobody_else_near(self) -> None:
        for spot, named in (((3, 4), True), ((3, 5), False)):
            with self.subTest(spot):
                earned = self.beats(change=lambda fight, at=spot: fight.stand("orsa", at), rival={"health": 1})
                self.assertEqual("PEERLESS" in earned, named)

    def test_b25_the_ghost_attacks_three_times_unharmed(self) -> None:
        for last, named in (("miss", True), ("hit", False)):
            with self.subTest(last):
                fight = self.duel(rival=HARD_TO_DROP)
                for back in ("miss", "miss", last):
                    fight.stand("kesh", (2, 7))
                    self.attack(fight, "hit", back)
                    if back == "miss" and fight.earned("kesh") == []:
                        fight.pass_turn("miss", "miss")
                self.assertEqual("GHOST" in fight.earned("kesh"), named)

    def test_b25_the_wall_takes_five_hits(self) -> None:
        fight = self.duel(kesh=HARD_TO_DROP, rival={"power": 0})
        for n in range(1, 4):  # one when she attacks, one when the rival does
            fight.stand("kesh", (2, 7))
            self.attack(fight, "miss", "hit")
            self.assertEqual("WALL" in fight.earned("kesh"), 2 * n - 1 >= 5)
            fight.pass_turn("hit", "miss")
            self.assertEqual("WALL" in fight.earned("kesh"), 2 * n >= 5)

    def test_b25_the_reaper_downs_two_in_one_turn(self) -> None:
        fight = self.duel(more=("rival_blade", "rival_brute"), rival={"health": 1})
        fight.stand("rival_blade", (2, 5))
        fight.plain("rival_blade", SWORD_STEEL, health=1)
        self.attack(fight, "hit")
        self.assertNotIn("REAPER", fight.earned("kesh"))
        fight.pass_turn("miss", "hit")  # theirs, and hers back
        self.assertTrue(self.is_down(fight, "rival_blade"))
        self.assertIn("REAPER", fight.earned("kesh") + self.all_earned(fight))

    def all_earned(self, fight: BuildFight) -> list[str]:
        return [name for who in ("lord", "orsa", "wick") for name in fight.earned(who)]

    def test_b25_the_executioner_finishes_a_captain(self) -> None:
        for answer, named in (("Finish them", True), ("Spare them", False)):
            with self.subTest(answer):
                fight = self.duel(more=("captain",))
                fight.stand("captain", (4, 7))
                fight.stand("rival", (12, 8))
                fight.plain("captain", SWORD_STEEL, health=1)
                fight.is_captain("captain", True)
                fight.roar = 5
                fight.aim("kesh", (3, 7), "captain")
                fight.dice("hit")
                fight.press("A", 30)
                for _ in range(60):
                    if fight.find_proc("sProc_Menu"):
                        break
                    fight.wait(10)
                fight.choose(answer)
                fight.settle()
                self.assertEqual("EXECUTIONER" in fight.earned("kesh"), named)

    def test_b25_the_kind_heals_two_who_are_nearly_dead(self) -> None:
        for second, named in ((13, True), (14, False)):
            with self.subTest(second):
                fight = self.begin("rival")
                fight.stand("kesh", (12, 3))  # beside the noble. Orsa and Wick are not far
                fight.plain("kesh", HEAL)
                fight.stand("orsa", (11, 3))
                fight.set("lord", health=13, max_health=40)
                fight.set("orsa", health=second, max_health=40)
                for who in ("lord", "orsa"):
                    fight.walk("kesh", 12, 3)
                    fight.choose("Staff")
                    fight.press("A", 30)
                    fight.aim_at(who)
                    fight.settle()
                    self.assertGreater(fight.health(who), second)
                    if who == "lord":
                        fight.pass_turn()
                self.assertEqual("KIND" in fight.earned("kesh"), named)


class WonBouts(BuildTest):
    def test_b25_the_name_comes_with_the_win_and_stays(self) -> None:
        fight = self.run_bout()
        for i, who in enumerate(("lord", "orsa")):
            fight.stand(who, self.far(fight, i))
        self.win(fight)
        wait_page(fight, "Growing")
        self.assertEqual(fight.earned("kesh"), [])
        self.assertIn("PEERLESS", fight.epithets("kesh"))

    def test_b25_the_scavenger_wins_with_a_weapon_from_the_sand(self) -> None:
        fight = self.run_bout()
        x, y = fight.unit("kesh").at
        fight.write(fight.unit_address("kesh") + 30, bytes(10))
        fight.write(fight.place("gSand"), bytes([AXE_STEEL, 15, x, y, 0, 0]))
        fight.write(fight.unit_address("kesh") + 0x28, bytes([181] * 8))
        fight.stand("orsa", next(s for s in ((x, y + 1), (x, y - 1), (x - 1, y), (x + 1, y)) if self.free(fight, s)))
        fight.walk("kesh", x, y)
        fight.choose("Take")
        fight.choose("Attack")
        fight.press("A", 30)
        fight.dice("hit")
        fight.press("A", 30)
        self.to_day(fight)
        self.assertIn("SCAVENGER", fight.epithets("kesh"))

    def far(self, fight: BuildFight, which: int) -> tuple[int, int]:
        """Somewhere more than two tiles from Kesh"""
        x, y = fight.unit("kesh").at
        spots = [(a, b) for a in range(1, 13) for b in range(1, 9) if abs(a - x) + abs(b - y) > 3]
        return [spot for spot in spots if self.free(fight, spot)][which]

    def free(self, fight: BuildFight, spot: tuple[int, int]) -> bool:
        return fight.terrain(*spot) == fight.terrain(*fight.unit("kesh").at) and spot not in {
            u.at for u in fight.units()
        }

    def to_day(self, fight: BuildFight) -> None:
        for _ in range(100):
            if fight.day_is_on():
                return
            fight.press("A", 10)
        raise AssertionError("the bout never ended")

    def test_b25_the_closer_strikes_the_last_blow_three_times_running(self) -> None:
        for before, named in ((2, True), (1, False)):
            with self.subTest(before):
                fight = self.run_bout()
                x, y = fight.unit("kesh").at  # someone close by, or they are Peerless too, and that is one of two
                spots = ((x, y + 1), (x, y - 1), (x - 1, y), (x + 1, y))
                fight.stand("orsa", next(s for s in spots if self.free(fight, s)))
                fight.write(fight.mate("kesh") + 7, bytes([before]))
                self.win(fight)
                self.assertEqual("CLOSER" in fight.epithets("kesh"), named)
                self.assertEqual(fight.read(fight.mate("kesh") + 7, 1)[0], before + 1)

    def test_b25_nobody_has_more_than_two(self) -> None:
        fight = self.run_bout()
        fight.write(fight.mate("kesh") + 2, bytes([1, 2]))
        self.win(fight)
        self.assertEqual(fight.epithets("kesh"), ["UNDYING", "OX"])

    def test_b25_the_beloved_is_saved_by_the_crowd(self) -> None:
        for roar, named in ((6, ["BELOVED"]), (2, [])):
            with self.subTest(roar):
                fight = self.duel(kesh={"health": 1})
                fight.roar = roar
                self.attack(fight, "miss", "hit")
                self.assertEqual(fight.earned("kesh"), named)


class Skills(BuildTest):
    def skill(self, name: str, ours: int = SWORD_STEEL, side: int = 0, **numbers: Any) -> tuple[int, int, int]:
        """What an epithet of Kesh's does to the forecast. side 1: to what the rival does back"""
        fight = self.duel(ours, **numbers)
        return self.difference(fight, lambda: fight.epithet("kesh", name), side)

    def test_b25_the_undying_survives_one_blow_a_bout(self) -> None:
        fight = self.duel(kesh={"health": 3})
        fight.epithet("kesh", "UNDYING")
        fight.roar = 0
        self.attack(fight, "miss", "hit")
        self.assertEqual(fight.health("kesh"), 1)
        fight.pass_turn("hit")
        self.assertTrue(self.is_down(fight, "kesh"))

    def test_b25_armor_never_stops_the_ox(self) -> None:
        self.assertEqual(self.skill("OX", rival={"defense": 30}), (5, 0, 0))
        self.assertEqual(self.skill("OX", rival={"defense": 2}), (0, 0, 0))

    def test_b25_giantslayer_hits_the_healthier_harder(self) -> None:
        self.assertEqual(self.skill("GIANTSLAYER", kesh={"health": 39}), (4, 0, 0))
        self.assertEqual(self.skill("GIANTSLAYER"), (0, 0, 0))

    def test_b25_the_peerless_fights_best_alone(self) -> None:
        self.assertEqual(self.skill("PEERLESS"), (0, 0, 15))
        fight = self.duel()
        fight.stand("orsa", (3, 5))
        self.assertEqual(self.difference(fight, lambda: fight.epithet("kesh", "PEERLESS")), (0, 0, 0))

    def test_b25_the_ghost_is_harder_to_hit(self) -> None:
        self.assertEqual(self.skill("GHOST", side=1, kesh={"speed": 15}), (0, -15, 0))

    def test_b25_the_wall_shrugs_off_every_hit_but_the_first(self) -> None:
        fight = self.duel(kesh=HARD_TO_DROP)
        fight.epithet("kesh", "WALL")
        first = fight.aim("kesh", (3, 7), "rival")[1].damage
        fight.strike("miss", "hit")
        self.assertEqual(fight.health("kesh"), 60 - first)
        fight.pass_turn("hit", "miss")
        self.assertEqual(fight.health("kesh"), 60 - first - (first - 3))
        fight.stand("kesh", (2, 7))
        self.assertEqual(fight.aim("kesh", (3, 7), "rival")[1].damage, first, "a new turn")

    def test_b25_the_reaper_hits_back_at_everyone(self) -> None:
        for name, hits in (("REAPER", 2), ("NONE", 1)):
            with self.subTest(name):
                sure = {**HARD_TO_DROP, "skill": 60}
                fight = self.duel(more=("rival_blade", "rival_brute"), rival={"health": 1}, kesh=sure)
                fight.epithet("kesh", name)
                for who, at in (("rival_blade", (3, 5)), ("rival_brute", (1, 7))):
                    fight.stand(who, at)
                    fight.plain(who, SWORD_STEEL, **HARD_TO_DROP)
                self.attack(fight, "hit")
                fight.pass_turn("miss", "hit", "miss", "hit")
                hurt = sum(fight.health(who) < 60 for who in ("rival_blade", "rival_brute"))
                self.assertEqual(hurt, hits)

    def test_b25_captains_fear_the_executioner(self) -> None:
        for boss, less in ((True, -15), (False, 0)):
            with self.subTest(boss):
                fight = self.duel(kesh={"speed": 15})
                fight.is_captain("rival", boss)
                seen = self.difference(fight, lambda f=fight: f.epithet("kesh", "EXECUTIONER"), side=1)
                self.assertEqual(seen, (0, less, 0))

    def test_b25_the_scavenger_hits_harder_with_what_lay_there(self) -> None:
        seen = []
        for name in ("SCAVENGER", "NONE"):
            fight = self.duel()
            fight.epithet("kesh", name)
            fight.write(fight.unit_address("kesh") + 30, bytes(10))
            fight.write(fight.place("gSand"), bytes([SWORD_STEEL, 15, 3, 7, 0, 0]))
            fight.walk("kesh", 3, 7)
            fight.choose("Take")
            fight.choose("Attack")
            fight.press("A", 30)
            seen.append(fight.forecast()[0].damage)
        self.assertEqual(seen[0], seen[1] + 3)

    def test_b25_whom_the_kind_heals_is_tougher_for_a_turn(self) -> None:
        damage = []
        for name in ("KIND", "NONE"):
            fight = self.begin("rival")
            fight.plain("kesh", HEAL)
            fight.epithet("kesh", name)
            fight.stand("kesh", (12, 3))
            fight.plain("lord", SWORD_STEEL, health=5)
            fight.stand("rival", (10, 2))
            fight.plain("rival", SWORD_STEEL)
            fight.walk("kesh", 12, 3)
            fight.choose("Staff")
            fight.press("A", 30)
            fight.aim_at("lord")
            fight.settle()
            damage.append(fight.aim("lord", (11, 2), "rival")[1].damage)
        self.assertEqual(damage[0], damage[1] - 2)

    def test_b25_the_closer_hits_harder_near_the_end(self) -> None:
        self.assertEqual(self.skill("CLOSER"), (3, 0, 0))
        fight = self.duel(more=("rival_blade", "rival_brute"))
        self.assertEqual(self.difference(fight, lambda: fight.epithet("kesh", "CLOSER")), (0, 0, 0))

    def test_b25_the_beloveds_first_down_pays_one_more(self) -> None:
        fight = self.duel(more=("rival_blade",), rival={"health": 1})
        fight.epithet("kesh", "BELOVED")
        fight.roar = 3
        self.attack(fight, "hit")
        self.assertEqual(fight.roar, 5)
        fight.pass_turn("miss")
        fight.stand("rival_blade", (4, 7))
        fight.stand("kesh", (2, 7))
        fight.plain("rival_blade", SWORD_STEEL, health=1)
        fight.roar = 3
        fight.attack("kesh", (3, 7), "rival_blade", "hit")
        self.assertEqual(fight.roar, 4)


class Pages(BuildTest):
    def test_b24_the_page_of_the_team_is_on_the_maps_menu(self) -> None:
        fight = self.duel()
        fight.epithet("kesh", "OX")
        fight.practice("kesh", "SWORD", 4)
        fight.chants("BOO")
        fight.order("Guide", "Team")
        seen = wait_page(fight, "team")
        self.assertTrue(any("Kesh" in row for row in seen.rows), seen)
        self.assertTrue(any("Chants" in row for row in seen.rows), seen)
        while "Kesh" not in seen.row:
            fight.press("D", 5)
            seen = wait_page(fight, "team")
        self.assertIn("the Ox", " ".join(seen.about + seen.beside))
        fight.press("A", 10)
        seen = wait_page(fight)
        rows = " ".join(seen.rows)
        self.assertIn("Undying", rows)
        for _ in range(3):
            fight.press("B", 60)
        self.assertTrue(fight.is_our_turn())

    def test_b24_deeds_that_build_up_say_how_far_they_are(self) -> None:
        fight = self.duel(more=("rival_blade",), rival={"health": 1})
        fight.stand("rival_blade", (12, 8))
        self.attack(fight, "hit")
        fight.write(fight.mate("kesh") + 7, b"\2")
        units = fight.unit_address("kesh"), fight.unit_address("lord")
        heal = 0x0203FF80
        fight.write(heal, b"".join(unit.to_bytes(4, "little") for unit in units) + b"\1")
        fight.call("Tell_healed", heal)
        fight.write(fight.place("sFeats") + 2 * 4, bytes([fight.read(fight.place("sFeats") + 2 * 4, 1)[0] | 3 << 2]))
        fight.order("Guide", "Team")
        wait_page(fight, "team")
        pick(fight, "Kesh")
        wait_page(fight, "Deeds")
        rows = {" ".join(row.split()) for row in all_rows(fight)}
        for row in ("the Ghost 1 of 3", "the Wall 3 of 5", "the Closer 2 of 3", "the Kind 1 of 2", "the Reaper 1 of 2"):
            self.assertIn(row, rows)


if __name__ == "__main__":
    unittest.main()


class Names(BuildTest):
    def names(self, fight) -> dict[str, list[str]]:
        return {who: fight.epithets(who) for who in ("lord", "orsa", "kesh") if fight.epithets(who)}

    def deed(self, fight, who: str, *numbers: int) -> None:
        fight.write(fight.mate(who) + 2, bytes(n | SOON for n in numbers).ljust(2, b"\0"))

    def test_b25_one_name_a_bout_for_the_rarest_deed(self) -> None:
        fight = self.run_bout()
        self.deed(fight, "orsa", 6, 2)  # the Wall and the Ox
        self.deed(fight, "lord", 7)
        self.win(fight)
        self.assertEqual(self.names(fight), {"orsa": ["WALL"]})
        self.assertEqual([fight.earned(who) for who in ("lord", "orsa", "kesh")], [[], [], []])

    def test_b25_the_same_deed_goes_to_whoever_has_fewer_names(self) -> None:
        fight = self.run_bout()
        fight.write(fight.mate("lord") + 2, bytes([2, 1 | SOON]))
        self.deed(fight, "orsa", 1)
        self.win(fight)
        self.assertEqual(self.names(fight), {"lord": ["OX"], "orsa": ["UNDYING"]})

    def test_b25_a_rarer_deed_takes_the_place_of_a_common_one(self) -> None:
        fight = self.duel(more=("rival_blade",))
        fight.stand("rival_blade", (12, 8))
        self.deed(fight, "kesh", 2, 3)
        fight.set("kesh", health=10)
        fight.set("rival", health=1)
        self.attack(fight, "hit")
        self.assertIn("UNDYING", fight.earned("kesh"))
        self.assertEqual(len(fight.earned("kesh")), 2)

    def test_b25_no_name_in_the_bout_right_after(self) -> None:
        for named_last, names in ((1, {}), (0, {"orsa": ["WALL"]})):
            with self.subTest(named_last):
                fight = self.run_bout()
                fight.write(fight.place("gNamedLast"), bytes([named_last]))
                self.deed(fight, "orsa", 6)
                self.win(fight)
                self.assertEqual(self.names(fight), names)
                self.assertEqual(fight.read(fight.place("gNamedLast"), 1)[0], 1 - named_last)

    def test_b25_a_missed_closer_comes_with_the_next_last_blow(self) -> None:
        """Three running, but the third fell in a bout without names"""
        fight = self.run_bout()
        x, y = fight.unit("kesh").at
        taken = {u.at for u in fight.units()}
        spots = ((x, y + 1), (x, y - 1), (x - 1, y), (x + 1, y))
        fight.stand("orsa", next(s for s in spots if s not in taken and fight.terrain(*s) == fight.terrain(x, y)))
        fight.write(fight.mate("kesh") + 7, b"\3")
        self.win(fight)
        self.assertEqual(self.names(fight), {"kesh": ["CLOSER"]})

    def test_b25_a_spoiled_ghost_gives_back_the_deed_it_pushed_out(self) -> None:
        fight = self.duel(kesh={"health": 60, "max_health": 60}, rival={"health": 60, "max_health": 60, "power": 1})
        fight.write(fight.mate("kesh") + 2, bytes([10, 2 | SOON]))  # the Kind for good, and the Ox in this bout
        for _ in range(3):
            fight.stand("kesh", (2, 7))
            self.attack(fight, "hit", "miss")
            if "GHOST" not in fight.earned("kesh"):
                fight.pass_turn("miss", "miss")
        self.assertEqual(fight.earned("kesh"), ["GHOST"])
        fight.pass_turn("hit", "miss")
        self.assertEqual(fight.earned("kesh"), ["OX"])
