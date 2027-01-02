"""The Collector and the Trophy Hall, in the real game: B73 and B74."""

import struct
import unittest

from test_crowd import BLUE
from test_loot import FALLEN, IRON_LANCE, STEEL_AXE, STEEL_SWORD, TWO, Loot
from test_whole_fight import TOUGH

from game import constant, symbol

STEEL_LANCE, GARM = 0x16, 0x93
CROWD, SWAPPED = 2, 3  # FROM_COLLECTORS_CROWD, FROM_SWAP
KINDS = (STEEL_SWORD, STEEL_LANCE, STEEL_AXE)
CASES = 5
FAR = (1, 8)  # where nobody gets to in one turn


class Hall(Loot):
    def setUp(self) -> None:
        self.game = self.begin("collector")

    def only(self, *names: str) -> None:
        everyone = ("lord", "orsa", "kesh", "wick", "collector", "rival", "rival_archer")
        self.game.remove(*(who for who in everyone if who not in names))

    def cases(self) -> list[int]:
        """What each case shows, in the order of the map. -1 is smashed."""
        data = self.game.read(self.game.place("gCollector") + 8, CASES * 8)
        found = [struct.unpack_from("<6BBB", data, i * 8) for i in range(CASES)]
        return [-1 if smashed else item for item, _, _, _, _, _, smashed, _ in found]

    def where(self) -> list[tuple[int, int]]:
        data = self.game.read(self.game.place("gCollector") + 8, CASES * 8)
        return [(data[i * 8 + 2], data[i * 8 + 3]) for i in range(CASES)]

    def show(self, *items: int) -> None:
        """Put weapons on show, the last one the newest."""
        for i, item in enumerate(items):
            at = self.game.place("gCollector") + 8 + i * 8
            self.game.write(at, bytes([item, 20]))
            self.game.write(at + 4, bytes([CROWD, i + 1]))
        self.game.write(self.game.place("gCollector") + 2, bytes([len(items)]))

    def watch(self, name: str) -> None:
        for _ in range(400):
            if self.game.find_proc("ProcScr_Popup"):
                self.game.wait(40)
                self.game.screenshot(name)
                return
            self.game.wait(2)
        self.fail("nothing was said")

    def alone(self, *others: str) -> None:
        """Only the noble, far away, and the Collector in the middle of the hall. Nothing in the air."""
        self.only("lord", "collector", *others)
        self.game.stand("lord", FAR)
        self.game.stand("collector", (9, 4))
        self.game.set("collector", **TOUGH)
        self.nothing_in_the_air()

    def nothing_in_the_air(self) -> None:
        self.game.write(self.game.place("gThrown"), bytes(16))

    def no_more_rain(self) -> None:
        """It is past turn 6."""
        self.nothing_in_the_air()
        self.game.write(symbol("gPlaySt") + 0x10, (9).to_bytes(2, "little"))

    def steps(self, a: tuple[int, int], b: tuple[int, int]) -> int:
        return abs(a[0] - b[0]) + abs(a[1] - b[1])


class Rain(Hall):
    def test_b74_a_weapon_lands_every_turn_from_2_to_6(self) -> None:
        self.only("lord", "collector")
        self.hold("collector")
        landed = []
        for turn in range(1, 9):
            thrown = self.thrown()
            if turn < 6:
                ((item, at, lands),) = thrown
                self.assertIn(item, KINDS)
                self.assertEqual(lands, turn + 1, "marked the turn before")
                landed.append((item, at))
            else:
                self.assertEqual(thrown, [], f"turn {turn}")
            self.assertEqual([(i, at) for i, _, at, _ in self.sand()], landed[: turn - 1] if turn < 6 else landed)
            if turn == 1:
                self.game.screenshot("collector_first_throw")
            self.game.set_state("collector", "held", 2)
            self.game.end_turn()

    def test_b74_nearer_ours_when_the_crowd_is_loud(self) -> None:
        self.only("lord", "collector")
        for seed in range(8):
            for roar in (4, 5):
                self.nothing_in_the_air()
                self.game.write(symbol("gRNSeeds"), struct.pack("<3H", 7919 * seed + 1, 104 * seed, 31 * seed))
                self.roar = roar
                self.side_begins(BLUE, 1)
                now = self.roar
                ((_, at, _),) = self.thrown()
                ours = self.steps(at, self.game.unit("lord").at)
                theirs = self.steps(at, self.game.unit("collector").at)
                with self.subTest(seed=seed, roar=now):
                    self.assertTrue(ours < theirs if now >= 5 else theirs < ours, (at, ours, theirs))

    def test_b74_never_behind_the_collector(self) -> None:
        """Wherever the two stand, also side by side, where nothing is nearer to the Collector."""
        self.only("lord", "collector")
        for lord, collector in (((3, 4), (6, 4)), ((3, 4), (4, 4)), ((9, 7), (9, 3)), ((6, 5), (8, 5))):
            self.game.stand("lord", lord)
            self.game.stand("collector", collector)
            theirs = self.steps(lord, collector)
            for seed in range(6):
                for roar in (1, 6):
                    self.nothing_in_the_air()
                    self.game.write(symbol("gRNSeeds"), struct.pack("<3H", 7919 * seed + 1, 104 * seed, 31 * seed))
                    self.roar = roar
                    self.side_begins(BLUE, 1)
                    ((_, at, _),) = self.thrown()
                    with self.subTest(lord=lord, collector=collector, seed=seed, roar=roar):
                        self.assertLessEqual(self.steps(at, lord), theirs, at)
                        if theirs == 1:
                            self.assertLessEqual(self.steps(at, collector), 2, "as near to them as it can be")

    def test_b74_the_first_one_is_explained(self) -> None:
        self.only("lord", "collector")
        self.hold("collector")
        self.game.act("lord", (3, 4))
        self.watch("collector_rain_begins")
        self.game.settle()

    def test_b74_nothing_more_lands_once_the_collector_is_down(self) -> None:
        self.only("lord", "collector", "rival")
        self.game.stand("rival", (13, 8))
        self.hold("rival")
        self.nothing_in_the_air()
        self.fall_of_the_collector()
        self.game.end_turn()
        self.assertEqual(self.thrown(), [])

    def fall_of_the_collector(self) -> None:
        self.game.stand("collector", (5, 5))
        self.game.set("collector", health=1, defense=0, speed=0)
        self.game.stand("lord", (4, 5))
        self.game.aim("lord", (4, 5), "collector")
        self.game.dice("hit")
        self.game.press("A", 30)
        self.answer("Finish them")
        self.game.settle()

    def test_b74_no_other_fight_has_any_of_this(self) -> None:
        self.begin("first")
        self.assertEqual(self.thrown(), [])
        self.game.end_turn()
        self.assertEqual(self.thrown(), [])


class Greed(Hall):
    def test_b74_goes_for_the_nearest_weapon_and_puts_it_on_show(self) -> None:
        self.alone()
        self.no_more_rain()
        self.put(STEEL_AXE, (9, 7), kind=CROWD)
        self.game.write(self.game.place("gSand"), bytes([STEEL_SWORD, 20, 13, 6, CROWD, 0]))
        self.end()
        self.watch("collector_takes")
        self.game.wait_for_turn()
        self.assertEqual(self.game.unit("collector").at, (9, 7))
        self.assertEqual(self.cases(), [STEEL_AXE, 0, 0, 0, 0])
        self.assertEqual([thing[2] for thing in self.sand()], [(13, 6)])
        self.assertEqual(len(self.game.unit("collector").items), 3, "not in their own hands")
        self.game.screenshot("collector_on_show")

    def test_b167_what_we_put_down_can_end_up_on_show(self) -> None:
        self.alone()
        self.no_more_rain()
        self.game.write(self.game.unit_address("lord") + 30, TWO)
        self.put(STEEL_AXE, (3, 8), kind=CROWD)
        self.game.walk("lord", 3, 8)
        self.game.choose("Take")
        self.game.press("A", 30)
        self.game.choose("Wait")
        self.game.settle()
        self.game.stand("lord", (1, 1))
        self.game.stand("collector", (5, 8))
        self.game.end_turn()
        self.assertEqual((self.cases()[0], self.sand()), (STEEL_SWORD, []))

    def test_b96_leaves_a_relic_where_it_lies(self) -> None:
        self.alone()
        self.no_more_rain()
        self.put(GARM, (9, 5), kind=FALLEN)
        self.game.write(self.game.place("gSand"), bytes([STEEL_SWORD, 20, 9, 7, CROWD, 0]))
        self.game.end_turn()
        self.assertEqual(self.cases(), [STEEL_SWORD, 0, 0, 0, 0])
        self.assertEqual([thing[0] for thing in self.sand()], [GARM])

    def test_b74_even_with_someone_to_strike_elsewhere(self) -> None:
        self.alone()
        self.no_more_rain()
        self.game.stand("lord", (8, 4))
        self.game.set("lord", health=1)
        self.put(STEEL_AXE, (12, 5), kind=FALLEN)
        self.game.end_turn()
        self.assertEqual(self.game.unit("collector").at, (12, 5))
        self.assertEqual(self.game.unit("lord").health, 1)

    def test_b74_and_strikes_from_there_if_they_can(self) -> None:
        self.alone()
        self.no_more_rain()
        self.game.stand("lord", (6, 4))
        self.game.set("lord", speed=0, **TOUGH)
        self.put(STEEL_AXE, (7, 4), kind=CROWD)
        self.game.pass_turn("hit", "miss")
        self.assertEqual(self.cases()[0], STEEL_AXE)
        self.assertLess(self.game.unit("lord").health, 60)

    def test_b165_picks_up_what_lies_under_them_and_goes_on(self) -> None:
        self.alone()
        self.no_more_rain()
        self.put(STEEL_AXE, (9, 4), kind=CROWD)
        self.game.end_turn()
        self.assertEqual((self.cases()[0], self.sand()), (STEEL_AXE, []))
        self.assertLess(self.steps(self.game.unit("collector").at, FAR), self.steps((9, 4), FAR))

    def test_b165_and_then_strikes_whoever_is_in_reach(self) -> None:
        self.alone()
        self.no_more_rain()
        self.game.stand("lord", (6, 4))
        self.game.set("lord", speed=0, **TOUGH)
        self.put(STEEL_AXE, (9, 4), kind=CROWD)
        self.game.end_turn()
        self.assertEqual(self.cases()[0], STEEL_AXE)
        self.assertEqual(self.steps(self.game.unit("collector").at, (6, 4)), 1)

    def test_b165_with_every_case_full_it_stays_where_it_lies(self) -> None:
        self.alone()
        self.no_more_rain()
        self.show(*[STEEL_AXE] * 5)
        self.put(STEEL_AXE, (9, 4), kind=CROWD)
        self.game.end_turn()
        self.assertEqual(len(self.sand()), 1)
        self.assertNotEqual(self.game.unit("collector").at, (9, 4))

    def test_b74_a_trap_on_the_way_does_not_put_them_off(self) -> None:
        self.alone()
        self.no_more_rain()
        self.game.write(self.game.place("gMarkedRows") + 4 * 7, (1 << 9).to_bytes(4, "little"))
        self.put(STEEL_AXE, (9, 7), kind=CROWD)
        self.game.end_turn()
        self.assertEqual(self.game.unit("collector").at, (9, 7))

    def test_b74_with_five_on_show_they_fight_like_anyone(self) -> None:
        self.alone()
        self.no_more_rain()
        self.show(*[STEEL_AXE] * 5)
        self.put(STEEL_AXE, (13, 6), kind=CROWD)
        self.game.end_turn()
        self.assertEqual(len(self.sand()), 1)
        self.assertLess(self.game.unit("collector").at[0], 9)

    def test_b74_each_weapon_adds_to_their_damage_and_to_nobody_elses(self) -> None:
        self.alone("rival")
        self.game.set("lord", **TOUGH)
        for shown in (0, 1, 5):
            self.show(*[STEEL_AXE] * shown)
            theirs, ours = self.practice("collector")
            if not shown:
                first, before = theirs, ours
            self.assertEqual((theirs - first, ours), (shown, before))
        self.game.write(self.game.place("gCollector") + 1, bytes([constant("GRIP_LATER")]))
        self.assertEqual(self.practice("collector")[0] - first, 10)

    def practice(self, who: str) -> tuple[int, int]:
        """The damage they would do to the noble, and get back, from the forecast of our own attack."""
        self.game.stand(who, (5, 5))
        self.game.stand("lord", (4, 5))
        ours, theirs = self.game.aim("lord", (4, 5), who)
        for _ in range(4):
            self.game.press("B", 20)
        return theirs.damage, ours.damage

    def test_b74_they_hit_back_with_what_beats_yours(self) -> None:
        self.only("lord", "orsa", "collector")
        self.nothing_in_the_air()
        self.game.stand("collector", (5, 5))
        for who, at, answer in (("lord", (4, 5), 1), ("orsa", (5, 4), 0)):
            self.game.aim(who, at, "collector")
            self.assertEqual(self.game.read(symbol("gBattleTarget") + 0x50, 1)[0], answer, who)
            self.game.screenshot(f"collector_against_{who}")
            for _ in range(4):
                self.game.press("B", 20)

    def test_b74_and_attack_with_it(self) -> None:
        self.alone()
        self.no_more_rain()
        self.game.stand("lord", (6, 4))
        self.game.set("lord", **TOUGH)
        self.game.pass_turn("hit", "miss")
        self.assertEqual(self.game.unit("collector").items[0][0], STEEL_LANCE)


class Loose(Hall):
    def test_b74_a_critical_knocks_the_newest_out(self) -> None:
        self.alone()
        self.show(STEEL_AXE, IRON_LANCE)
        self.game.stand("collector", (5, 5))
        self.game.stand("lord", (4, 5))
        self.game.attack("lord", (4, 5), "collector", "crit", "miss")
        self.assertEqual(self.cases(), [STEEL_AXE, 0, 0, 0, 0])
        ((item, _, at, kind),) = self.sand()
        self.assertEqual((item, kind, self.steps(at, (5, 5))), (IRON_LANCE, CROWD, 1))
        self.game.screenshot("collector_critical")

    def test_b74_an_ordinary_hit_does_not(self) -> None:
        self.alone()
        self.show(STEEL_AXE)
        self.game.set("lord", **TOUGH)
        self.game.stand("collector", (5, 5))
        self.game.stand("lord", (4, 5))
        self.game.attack("lord", (4, 5), "collector", "hit", "miss")
        self.assertEqual((self.cases()[0], self.sand()), (STEEL_AXE, []))

    def test_b74_smash_a_full_case_and_its_damage_is_gone_for_good(self) -> None:
        self.alone()
        self.no_more_rain()
        self.hold("collector")
        self.show(STEEL_AXE)
        x, y = self.where()[0]
        self.game.stand("lord", (x, y + 1))
        self.redraw()
        self.game.walk("lord", x, y + 1)
        self.assertIn("Smash", self.game.menu())
        self.game.screenshot("collector_smash")
        self.game.choose("Smash")
        self.game.settle()
        self.assertEqual(self.cases(), [-1, 0, 0, 0, 0])
        self.assertEqual(self.game.terrain(x, y), RUBBLE)
        self.assertTrue(self.game.unit("lord").state & 2, "that was their turn")
        self.game.screenshot("collector_smashed")

    def redraw(self) -> None:
        self.tell("floor_laid")

    def test_b74_an_empty_case_is_not_worth_it(self) -> None:
        self.alone()
        x, y = self.where()[0]
        self.game.stand("lord", (x, y + 1))
        self.game.walk("lord", x, y + 1)
        self.assertNotIn("Smash", self.game.menu())

    def test_b74_a_smashed_case_is_never_filled_again(self) -> None:
        self.alone()
        self.no_more_rain()
        for i in range(4):
            self.game.write(self.game.place("gCollector") + 8 + i * 8 + 6, b"\1")
        self.put(STEEL_AXE, (9, 7), kind=CROWD)
        self.game.end_turn()
        self.assertEqual(self.cases(), [-1, -1, -1, -1, STEEL_AXE])

    def test_b74_no_tile_is_beside_two_cases(self) -> None:
        spots = self.where()
        self.assertEqual(len(set(spots)), CASES)
        for i, a in enumerate(spots):
            for b in spots[i + 1 :]:
                self.assertGreater(self.steps(a, b), 2)

    def test_b74_full_hands_throw_it_out_of_the_arena(self) -> None:
        self.alone()
        self.no_more_rain()
        self.hold("collector")
        self.game.write(self.game.unit_address("lord") + 30, bytes([STEEL_SWORD, 20] * 5))
        self.put(STEEL_AXE, (3, 8), kind=CROWD)
        self.game.act("lord", (3, 8))
        self.game.settle()
        self.assertEqual(self.sand(), [])
        self.assertEqual({item for item, _ in self.game.unit("lord").items}, {STEEL_SWORD})

    def test_b74_all_of_it_is_there_after_switching_off(self) -> None:
        self.alone()
        self.no_more_rain()
        self.put(STEEL_AXE, (9, 7), kind=CROWD)
        self.game.end_turn()
        x, y = self.where()[0]
        tile = self.tile(x, y)
        self.assertNotEqual(tile, self.tile(*self.where()[1]))
        self.game.power_cycle()
        self.game.leave_title()
        self.game.wait_for_turn()
        self.assertEqual((self.cases()[0], self.tile(x, y)), (STEEL_AXE, tile))
        self.game.screenshot("collector_resumed")

    def tile(self, x: int, y: int) -> int:
        rows = self.game.u32(symbol("gBmMapBaseTiles"))
        return int.from_bytes(self.game.read(self.game.u32(rows + 4 * y) + 2 * x, 2), "little")


class Keep(Hall):
    def take(self, who: str, item: int, at: tuple[int, int]) -> None:
        self.put(item, at, kind=CROWD)
        self.game.act(who, at)
        self.game.settle()

    def win(self, word: str = "Spare them") -> None:
        """The noble brings the Collector down, the last of them."""
        self.game.stand("collector", (5, 5))
        self.game.set("collector", health=1, defense=0, speed=0)
        self.game.stand("lord", (4, 5))
        self.game.aim("lord", (4, 5), "collector")
        self.game.dice("hit")
        self.game.press("A", 30)
        self.answer(word)

    def ready(self) -> None:
        self.only("lord", "kesh", "wick", "collector")
        self.no_more_rain()
        self.hold("collector")

    def test_b74_after_a_win_we_keep_one_of_the_crowds(self) -> None:
        self.ready()
        self.take("kesh", STEEL_LANCE, (4, 6))
        self.take("wick", STEEL_AXE, (3, 5))
        self.win()
        for _ in range(100):
            if self.game.find_proc("sProc_Menu"):
                break
            self.game.wait(5)
        self.game.wait(20)
        self.game.screenshot("collector_keep")
        self.assertEqual(self.game.menu(), ["Steel Lance", "Steel Axe"])
        self.game.press("B", 20)
        self.game.choose("Steel Axe")
        self.game.settle()
        self.assertEqual(self.game.message, "BOUT_WON")
        self.assertEqual([item for item, _ in self.game.unit("kesh").items], [STEEL_SWORD])
        self.assertEqual([item for item, _ in self.game.unit("wick").items], [STEEL_SWORD, STEEL_AXE])

    def test_b25_a_new_name_waits_until_a_weapon_was_kept(self) -> None:
        self.ready()
        self.take("kesh", STEEL_LANCE, (4, 6))
        self.take("wick", STEEL_AXE, (3, 5))
        self.game.write(self.game.place("gRun") + 24 + 2, b"\x82")  # the noble earned a name in this bout: the Ox
        self.win()
        asked = 0
        for _ in range(100):
            if self.game.find_proc("sProc_Menu"):
                asked += 1
                self.assertFalse(self.game.find_proc("ProcScr_Popup"), "both at once")
            if asked == 30:
                break
            self.game.wait(5)
        self.game.choose("Steel Axe")
        self.watch("name_after_menu")
        self.game.settle()
        self.assertEqual(self.game.message, "BOUT_WON")

    def kill(self, who: str, roar: int) -> None:
        """The Collector fells one of ours on their turn."""
        self.game.stand("lord", (1, 1))
        self.game.stand("collector", (9, 6))
        self.game.stand(who, (8, 6))
        self.game.set(who, health=1, defense=0, speed=0)
        self.game.set("collector", speed=0)
        self.game.set_state("collector", "held", 2)
        self.roar = roar
        self.game.pass_turn("hit")
        self.no_more_rain()

    def items(self, who: str) -> list[int]:
        return [item for item, _ in self.game.unit(who).items]

    def test_b74_what_a_dead_fighter_borrowed_costs_nobody_else_theirs(self) -> None:
        self.ready()
        self.game.carry("wick", STEEL_AXE)
        self.take("wick", STEEL_SWORD, (3, 5))
        self.take("kesh", STEEL_AXE, (4, 6))
        self.kill("wick", 2)
        self.win()
        self.game.settle()
        self.assertEqual(self.game.message, "BOUT_WON")
        self.assertEqual(self.items("lord"), [STEEL_SWORD], "their own")
        self.assertEqual(self.items("kesh"), [STEEL_SWORD, STEEL_AXE])
        self.assertEqual(self.items("wick"), [STEEL_AXE], "the borrowed one is gone")

    def test_b74_nobody_gets_a_borrowed_weapon_back(self) -> None:
        self.ready()
        self.game.carry("wick", 0, 0)
        self.take("wick", STEEL_SWORD, (3, 5))
        self.take("kesh", STEEL_AXE, (4, 6))
        self.kill("wick", 9)
        self.win()
        self.game.settle()
        self.assertEqual(self.game.message, "BOUT_WON")
        self.assertEqual((self.items("wick"), self.items("kesh")), ([], [STEEL_SWORD, STEEL_AXE]))

    def test_b74_giving_it_to_a_friend_does_not_hide_it(self) -> None:
        self.ready()
        self.take("wick", STEEL_LANCE, (3, 5))
        self.take("kesh", STEEL_AXE, (4, 6))
        self.game.write(self.game.unit_address("wick") + 32, bytes(2))
        self.game.write(self.game.unit_address("lord") + 32, bytes([STEEL_LANCE, 30]))
        self.win()
        for _ in range(100):
            if self.game.find_proc("sProc_Menu"):
                break
            self.game.wait(5)
        self.game.wait(20)
        self.game.choose("Steel Axe")
        self.game.settle()
        self.assertEqual(self.items("lord"), [STEEL_SWORD])

    def swap(self, who: str, item: int, at: tuple[int, int], row: int) -> None:
        """Take with full hands, and wait there."""
        self.put(item, at, kind=CROWD)
        self.game.walk(who, *at)
        self.game.choose("Take")
        for _ in range(row):
            self.game.press("D", 8)
        self.game.press("A", 30)
        self.game.choose("Wait")
        self.game.settle()

    def test_b167_their_own_is_back_and_the_crowds_is_not(self) -> None:
        self.ready()
        self.game.write(self.game.unit_address("kesh") + 30, TWO)
        self.swap("kesh", STEEL_AXE, (4, 6), 0)
        self.assertEqual([thing[0] for thing in self.sand()], [STEEL_SWORD], "it isn't thrown out")
        self.win()
        self.game.settle()
        self.assertEqual(self.items("kesh"), [STEEL_SWORD, STEEL_AXE, STEEL_SWORD])

    def test_b167_their_own_is_back_whichever_they_used_last(self) -> None:
        """What someone attacks with moves to the front."""
        for swords in ((19, 15), (15, 19)):
            with self.subTest(swords=swords):
                self.setUp()
                self.ready()
                self.take("kesh", STEEL_SWORD, (4, 6))
                held = bytes([STEEL_SWORD, swords[0], STEEL_SWORD, swords[1]])
                self.game.write(self.game.unit_address("kesh") + 30, held)
                self.game.end_turn()
                self.nothing_in_the_air()
                self.put(IRON_LANCE, (5, 6))
                self.game.walk("kesh", 5, 6)
                self.game.choose("Take")
                self.game.press("D", 8)
                self.game.press("A", 30)
                self.game.choose("Wait")
                self.game.settle()
                self.win()
                self.game.settle()
                self.assertEqual(self.items("kesh"), [STEEL_SWORD, IRON_LANCE, STEEL_SWORD])

    def test_b167_the_crowds_stays_the_crowds_when_it_is_put_down(self) -> None:
        """Whoever took it, or a friend they gave it to."""
        for friend in (False, True):
            with self.subTest(friend=friend):
                self.setUp()
                self.ready()
                if friend:
                    self.take("wick", STEEL_LANCE, (3, 5))
                    self.game.write(self.game.unit_address("wick") + 32, bytes(2))
                    self.game.write(self.game.unit_address("kesh") + 32, bytes([STEEL_LANCE, 30]))
                else:
                    self.take("kesh", STEEL_LANCE, (4, 6))
                    self.game.end_turn()
                    self.nothing_in_the_air()
                self.swap("kesh", STEEL_AXE, (5, 6), 1)
                self.assertEqual([(i, kind) for i, _, _, kind in self.sand()], [(STEEL_LANCE, CROWD)])
                self.win()
                self.game.settle()
                self.assertEqual(self.items("kesh"), [STEEL_SWORD, STEEL_AXE])

    def hands(self, who: str, *items: int) -> None:
        held = b"".join(bytes([item, 20]) for item in items)
        self.game.write(self.game.unit_address(who) + 30, held.ljust(10, b"\0"))

    def find(self, who: str, item: int, at: tuple[int, int]) -> None:
        """Pick up what a rival left."""
        self.put(item, at)
        self.game.act(who, at)
        self.game.settle()

    def test_b74_what_we_found_ourselves_does_not_pay_for_a_used_up_one(self) -> None:
        """Wick's borrowed axe broke, or a beast ate it, before or after Kesh found one."""
        for first in (False, True):
            with self.subTest(found_first=first):
                self.setUp()
                self.ready()
                self.take("wick", STEEL_AXE, (3, 5))
                if first:
                    self.find("kesh", STEEL_AXE, (4, 6))
                self.hands("wick", STEEL_SWORD)
                if not first:
                    self.find("kesh", STEEL_AXE, (4, 6))
                self.take("lord", STEEL_LANCE, (3, 4))
                self.game.end_turn()
                self.nothing_in_the_air()
                self.win()
                self.game.settle()
                self.assertEqual(self.game.message, "BOUT_WON", "there is nothing to choose")
                self.assertEqual(self.items("kesh"), [STEEL_SWORD, STEEL_AXE])
                self.assertEqual(self.items("lord"), [STEEL_SWORD, STEEL_LANCE])

    def test_b74_the_second_of_a_kind_can_be_kept_when_the_first_is_used_up(self) -> None:
        self.ready()
        self.take("kesh", STEEL_AXE, (4, 6))
        self.hands("kesh", STEEL_SWORD)
        self.game.end_turn()
        self.nothing_in_the_air()
        self.take("kesh", STEEL_AXE, (4, 7))
        self.win()
        self.game.settle()
        self.assertEqual(self.items("kesh"), [STEEL_SWORD, STEEL_AXE])

    def test_b74_with_two_of_a_kind_borrowed_the_one_that_is_left_can_be_kept(self) -> None:
        """Both by one fighter, or by two, also if the other has their own. One breaks, or a beast eats it."""
        for second, own in (("wick", ()), ("kesh", ()), ("kesh", (STEEL_AXE,))):
            with self.subTest(second=second, own=own):
                self.setUp()
                self.ready()
                self.hands("wick")
                self.hands("kesh", *own)
                self.tell("bout_begin")  # that is what they brought
                self.hold("collector")
                self.nothing_in_the_air()
                self.take("wick", STEEL_AXE, (3, 5))
                if second == "wick":
                    self.game.end_turn()
                    self.nothing_in_the_air()
                self.take(second, STEEL_AXE, (4, 6))
                self.hands("wick", *[STEEL_AXE] * (second == "wick"))
                self.win()
                self.game.settle()
                self.assertEqual(self.items(second).count(STEEL_AXE), 1 + len(own))

    def test_b19_the_collectors_own_weapon_does_not_pay_for_a_used_up_one(self) -> None:
        self.ready()
        self.take("wick", STEEL_SWORD, (3, 5))
        self.hands("wick")
        self.take("kesh", STEEL_AXE, (4, 6))
        self.win("Finish them")
        self.game.settle()
        self.assertEqual(self.game.message, "BOUT_WON", "there is nothing to choose")
        self.assertEqual(self.items("lord"), [STEEL_SWORD, STEEL_SWORD])
        self.assertEqual(self.items("kesh"), [STEEL_SWORD, STEEL_AXE])

    def test_b167_a_friend_who_put_down_the_same_kind_does_not_hide_the_crowds(self) -> None:
        """Nobody can hand over a weapon during a bout. Should they ever, it stays the crowd's."""
        self.ready()
        self.hands("kesh", STEEL_SWORD, STEEL_AXE)
        self.tell("bout_begin")  # that is what they brought
        self.nothing_in_the_air()
        self.take("wick", STEEL_SWORD, (3, 5))
        self.put(IRON_LANCE, (4, 6))
        self.game.walk("kesh", 4, 6)
        self.game.choose("Take")
        self.game.press("A", 30)
        self.game.choose("Wait")
        self.game.settle()
        self.assertEqual([(item, kind) for item, _, _, kind in self.sand()], [(STEEL_SWORD, SWAPPED)])
        self.hands("wick")
        self.hands("kesh", STEEL_SWORD, IRON_LANCE)
        self.game.end_turn()
        self.hold("collector")
        self.nothing_in_the_air()
        self.swap("kesh", STEEL_AXE, (5, 6), 0)
        self.assertEqual([(item, kind) for item, _, _, kind in self.sand()], [(STEEL_SWORD, CROWD)])

    def test_b74_with_only_one_nobody_asks(self) -> None:
        self.ready()
        self.take("kesh", STEEL_SWORD, (4, 6))
        self.win()
        self.game.settle()
        self.assertEqual(self.game.message, "BOUT_WON")
        self.assertEqual(len(self.game.unit("kesh").items), 2)


class Boss(Hall):
    def setUp(self) -> None:
        self.game = self.begin()

    def test_b73_the_third_bout_can_be_the_collectors(self) -> None:
        met = 0
        for seed in range(1, 12):  # always in a first run, and later the Beast Pit may be there instead
            self.game.power_cycle()
            self.game.start_run(seed, step="READY", won=2, stop=6)
            self.game.wait_for_turn()
            rivals = list(self.game.units("red"))
            if self.here("collector") is None:
                self.assertGreater(seed, 1)
                continue
            met += 1
            self.assertEqual(len(rivals), 4)
            boss = self.game.unit("collector")
            self.assertEqual([item for item, _ in boss.items], [STEEL_SWORD, STEEL_LANCE, STEEL_AXE])
            self.assertEqual(len(self.where()), CASES)
            self.assertEqual(len(self.thrown()), 1)
            self.assertEqual(
                len({rival.items[0][0] for rival in rivals if rival.slot != boss.slot}), 3, "all different"
            )
            if seed == 1:
                self.game.screenshot("collector_in_a_run")
        self.assertGreaterEqual(met, 3)

    def test_b73_no_boss_comes_twice(self) -> None:
        for won in (5, 8):
            self.game.power_cycle()
            self.game.start_run(1, step="READY", won=won, stop=6)
            self.game.wait_for_turn()
            self.assertIsNone(self.here("collector"))


RUBBLE = 0x1C

if __name__ == "__main__":
    unittest.main()


class HallHands(Hall):
    def test_b74_two_weapons_are_full_hands(self) -> None:
        self.alone()
        self.no_more_rain()
        self.hold("collector")
        self.game.write(self.game.unit_address("lord") + 30, TWO)
        self.put(STEEL_AXE, (3, 8), kind=CROWD)
        self.game.act("lord", (3, 8))
        self.game.settle()
        self.assertEqual(self.sand(), [])
        self.assertEqual({item for item, _ in self.game.unit("lord").items}, {STEEL_SWORD})


class Seen(Hall):
    def strength(self, who: str) -> int:
        """The attack that the stat screen shows."""
        self.game.point(*self.game.unit(who).at)
        self.game.press("r", 60)
        found = struct.unpack("<h", self.game.read(symbol("gBattleActor") + 0x5A, 2))[0]
        self.game.screenshot(f"fixes2_stats_{who}")
        self.game.press("B", 60)
        return found

    def test_b74_the_stat_screen_counts_what_is_on_show(self) -> None:
        self.alone("rival")
        before = self.strength("collector")
        other = self.strength("rival")
        self.show(STEEL_AXE, STEEL_LANCE, STEEL_AXE)
        self.assertEqual(self.strength("collector"), before + 3)
        self.assertEqual(self.strength("rival"), other)

    def test_b74_a_line_says_what_each_one_does(self) -> None:
        self.alone()
        self.no_more_rain()
        self.show(STEEL_AXE)
        self.put(STEEL_AXE, (9, 7), kind=CROWD)
        self.end()
        self.watch("fixes2_collector_grows")
        said = []
        for _ in range(60):
            said.append(self.game.message)
            self.game.wait(4)
        self.assertIn("COLLECTOR_GROWS", said)
        self.game.wait_for_turn()

    def test_b74_a_marked_tile_does_not_look_like_a_weapon_that_lies_there(self) -> None:
        self.alone()
        tile = constant("MARK_TILE")
        self.game.wait(5)
        self.assertEqual(self.corners(tile), [])
        spot = (8, 8)
        self.game.write(self.game.place("gThrown"), bytes([STEEL_AXE, 20, *spot, CROWD, 2, 1, 0]))
        self.put(STEEL_AXE, (6, 8), kind=CROWD)
        for frame in range(4):  # it never blinks out
            self.game.wait(9)
            self.assertEqual(self.corners(tile), [spot] * 4, frame)
        self.game.screenshot("fixes2_mark_and_weapon")
        self.assertEqual(self.ground_box(spot), "LANDS_NEXT")
        self.assertEqual(self.ground_box((6, 8)), "KIND_AXE")

    def ground_box(self, at: tuple[int, int]) -> str:
        self.game.point(*at)
        self.game.wait(20)
        self.game.write(symbol("sActiveMsg"), bytes(4))
        self.game.call("Sand_GroundName", 1)
        return self.game.message

    def corners(self, tile: int) -> list[tuple[int, int]]:
        sprites = self.game.read(0x07000000, 1024)
        found = (struct.unpack_from("<3H", sprites, i * 8) for i in range(128))
        return [
            ((x & 0x1FF) // 16, (y & 0xFF) // 16)
            for y, x, look in found
            if look & 0x3FF == tile and y & 0x300 != 0x200 and y & 0xFF < 160
        ]
