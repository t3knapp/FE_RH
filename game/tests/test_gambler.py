"""The old gambler, who teaches the game, in the real game: B111 to B121. docs/arena/TUTORIAL.md has all he says.

Each test leaves him only the lessons it is about, so that nothing else comes first.
"""

import re
import struct
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

from building import BuildFight
from fighting import Fight
from resting import Rest, all_rows, find_stop, go_past, page, pick, set_coins, too_long, wait_page
from saving import (
    ALL,
    COPIES,
    EVERYTHING,
    LESSONS,
    NOT_ASKED,
    QUIET,
    STARTS_OVER,
    TEACHES,
    Record,
    all_but,
    hall_of,
    in_save,
)
from test_classes import job
from test_collector import Hall
from test_crowd import BLUE
from test_hall import VESPER, HallRoad
from test_levels import Growing
from test_loot import FALLEN, GIFT, STEEL_AXE, STEEL_SWORD, Loot

from game import TITLE, Game, constant, names, symbol

HERE = Path(__file__).resolve().parent.parent
PAGE = HERE.parent / "docs/arena/TUTORIAL.md"
NOT_WITH_THE_BAR = {
    *("ROAR", "THUMB", "SINKS", "CRITICALS", "SURE_CRIT", "ENCORE", "GIFT", "MEDICINE", "CAPTAIN", "REST", "SHOP"),
}
SPOKEN = tuple(name for name in LESSONS if name != "SINKS")  # which is a part of ROAR now
FIRST_WORDS = "First time on the sand?"
OPTIONS_ROW = 13  # the last row in Options


def said(game: Game) -> str:
    """The lesson that is on the screen, or nothing"""
    if "sProc_Talk" not in names()["places"] or not game.find_proc("sProc_Talk"):
        return ""
    number, box = struct.unpack("<HB", game.read(game.place("gGamblerSeen"), 3))
    if not box:
        return ""
    return next(name for name, n in names()["messages"].items() if n == number).removeprefix("OLDMAN_")


HIS_COLORS = 7
SMALL = 4 * 4 + 1  # tiles of his face over the map, with the sign that there is more


def is_waiting(game: Game) -> bool:
    """The box is full, and it takes a press"""
    return bool(game.read(game.place("gGamblerSeen") + 5, 1)[0])


def hear(game: Game, name: str = "", frames: int = 240) -> str:
    """Waits until he says something. name: and that has to be it"""
    for _ in range(frames // 4):
        if said(game):
            break
        game.wait(4)
    if name and said(game) != name:
        game.screenshot("gambler_silent")
        raise AssertionError(f"he should say {name}, but it is {said(game) or 'nothing'}")
    return said(game)


def figures(game: Game) -> list[tuple[int, set[int]]]:
    """Everything on the screen that isn't background: its set of colors, and the tiles it is made of"""
    wide = ((1, 2, 4, 8), (2, 4, 4, 8), (1, 1, 2, 4))
    high = ((1, 2, 4, 8), (1, 1, 2, 4), (2, 4, 4, 8))
    found = []
    for y, x, look, _ in struct.iter_unpack("<4H", game.read(0x07000000, 128 * 8)):
        shape, size = y >> 14, x >> 14
        if y & 0x300 == 0x200 or y & 0xFF in range(160, 192) or shape == 3:
            continue
        tiles = {(look & 0x3FF) + a + 0x20 * b for a in range(wide[shape][size]) for b in range(high[shape][size])}
        found.append((look >> 12, tiles))
    return found


def his_own(game: Game) -> None:
    """Nobody else's picture lies where his is, or one of them would be drawn with the other's"""
    his = set().union(*(tiles for colors, tiles in figures(game) if colors == HIS_COLORS))
    shared = {tile for colors, tiles in figures(game) if colors != HIS_COLORS for tile in tiles & his}
    assert his, "his face isn't there"
    if shared:
        game.screenshot("gambler_shares")
        raise AssertionError(f"someone else is drawn from his tiles {[hex(tile) for tile in sorted(shared)]}")


def his_tiles(game: Game) -> int:
    """How much of the screen he takes"""
    return len(set().union(*(tiles for colors, tiles in figures(game) if colors == HIS_COLORS)))


def listen(game: Game, name: str = "") -> int:
    """Reads all he has to say now, box by box. How many boxes there were"""
    name = hear(game, name)
    boxes = 0
    while said(game) == name:
        for _ in range(100):
            if is_waiting(game):
                break
            game.wait(4)
        assert is_waiting(game), "he never gets to the end of the box"
        his_own(game)
        boxes += 1
        game.press("A", 6)
    return boxes


def hear_all(game: Game, frames: int = 60) -> list[str]:
    """Everything he says before he is silent for so long"""
    heard = []
    while name := hear(game, frames=frames):
        heard.append(name)
        listen(game, name)
    return heard


def teach(game: Game, *lessons: str) -> None:
    """In the middle of a fight: he is on, and these are what he hasn't said yet"""
    at = game.place("gRecord") + len(EVERYTHING.pack()) - 12
    game.write(at, struct.pack("<3I", *all_but(lessons), TEACHES))


class Rests(Rest, Fight):
    """Between two bouts, and with all that a fight's tests know"""


class HeTeaches(unittest.TestCase):
    def record(self, record: Record | None) -> None:
        change = mock.patch.object(Game, "record", record)
        change.start()
        self.addCleanup(change.stop)

    def leaves(self, *lessons: str, **more: object) -> None:
        """Every game from here on has a save in which he is on, and hasn't said these"""
        self.record(replace(EVERYTHING, gambler=TEACHES, taught=all_but(lessons), **more))  # type: ignore[arg-type]

    def at(self, step: str = "", won: int = 0, stop: int = 0, seed: int = 1, house: str = "") -> Rests:
        game = Rests()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.start_run(seed, step, won, stop, house=house)
        return game


class Hello(HeTeaches):
    def test_b111_he_asks_before_the_house_if_you_are_new(self) -> None:
        self.record(None)
        game = self.at()
        hear(game, "HELLO")
        game.wait(20)
        game.screenshot("gambler_hello")
        self.assertEqual(listen(game, "HELLO"), 4)
        seen = wait_page(game)
        self.assertEqual(seen.rows, ["Teach me", "I know it all"])
        self.assertIn(FIRST_WORDS, " ".join(seen.about))
        game.screenshot("gambler_asks")
        self.assertEqual(too_long(game), [])
        game.press("A", 6)
        listen(game, "TEACH")
        wait_page(game, "house")
        self.assertEqual(game.known().gambler, TEACHES)

    def test_b111_a_hasty_press_does_not_answer(self) -> None:
        self.record(None)
        game = self.at()
        hear(game, "HELLO")
        for _ in range(12):
            game.press("A", 4)
        self.assertEqual(wait_page(game).rows, ["Teach me", "I know it all"])

    def test_b111_he_is_asked_only_once(self) -> None:
        self.record(None)
        game = self.at()
        listen(game, "HELLO")
        wait_page(game)
        pick(game, "Teach me")
        listen(game, "TEACH")
        wait_page(game, "house")
        game.power_cycle()
        game.start_run(2)
        self.assertEqual(hear(game), "")
        wait_page(game, "house")

    def test_b112_after_i_know_it_all_he_is_quiet_in_this_run_and_the_next(self) -> None:
        self.record(None)
        game = self.at()
        listen(game, "HELLO")
        wait_page(game)
        pick(game, "I know it all")
        listen(game, "KNOWS")
        self.assertEqual(game.known().gambler, QUIET)
        for _ in range(2):
            wait_page(game, "house")
            pick(game, "Warlord")
            go_past(game, "Who are")
            wait_page(game, "weapon")
            self.assertEqual(hear(game), "")
            game.power_cycle()
            game.start_run(3)

    def test_b119_a_save_of_version_1_loads_and_is_asked(self) -> None:
        self.record(None)
        old = replace(EVERYTHING, runs=5, points=33).pack()[:304]
        game = Rests()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.write(COPIES[0], in_save(old))
        game.start_run(1)
        listen(game, "HELLO")
        known = game.known()
        self.assertEqual((known.runs, known.points, known.open), (6, 33, (ALL,) * 4))
        self.assertEqual((known.gambler, known.taught), (NOT_ASKED, (0, 0)))
        wait_page(game)
        pick(game, "Teach me")
        listen(game, "TEACH")
        wait_page(game, "house")


class InOptions(HeTeaches):
    def options(self, game: Fight) -> None:
        game.point(*game._empty_spot())
        game.press("A", 40)
        game.choose("Options")
        game.wait(60)

    def leave(self, game: Fight) -> None:
        game.press("B", 60)
        game.wait(60)

    def test_b112_the_row_turns_him_on_off_and_to_the_start(self) -> None:
        self.record(replace(EVERYTHING, gambler=QUIET, taught=(ALL, ALL)))
        game = Fight.start("first")
        self.addCleanup(game.close)
        self.options(game)
        for _ in range(OPTIONS_ROW):
            game.press("D", 8)
        game.screenshot("gambler_options")
        for key, wanted, taught in (("L", TEACHES, ALL), ("R", QUIET, ALL), ("R", STARTS_OVER, 0)):
            game.press(key, 8)
            self.assertEqual((game.known().gambler, game.known().taught), (wanted, (taught, taught)))
        game.screenshot("gambler_starts_over")
        self.leave(game)
        hear(game, "GOAL")

    def test_b112_the_other_options_work_as_before(self) -> None:
        self.leaves()
        game = Fight.start("first")
        self.addCleanup(game.close)
        self.options(game)
        for _ in range(OPTIONS_ROW - 1):
            game.press("D", 8)
        before = game.read(symbol("gPlaySt") + 0x40, 8)
        game.press("R", 8)
        self.assertNotEqual(game.read(symbol("gPlaySt") + 0x40, 8), before)
        self.assertEqual(game.known().gambler, TEACHES)


class OnceEach(HeTeaches):
    def test_b113_never_again_after_switching_off_or_in_a_new_run(self) -> None:
        self.leaves("WEAPON")
        game = self.at("WEAPON")
        game.wait(20)
        self.assertGreater(listen(game, "WEAPON"), 1)
        wait_page(game, "weapon")
        self.assertIn("WEAPON", game.known().lessons)
        game.power_cycle()
        game.start_run(1, "WEAPON")
        wait_page(game, "weapon")
        self.assertEqual(hear(game), "")

    def test_b118_start_ends_a_talk_and_it_counts(self) -> None:
        self.leaves("WEAPON")
        game = self.at("WEAPON")
        hear(game, "WEAPON")
        game.wait(12)
        game.press("S", 6)
        self.assertEqual(said(game), "")
        self.assertEqual(wait_page(game, "weapon").count, 4)
        self.assertIn("WEAPON", game.known().lessons)

    def test_b113_switched_off_in_the_middle_he_starts_again(self) -> None:
        self.leaves("WEAPON")
        game = self.at("WEAPON")
        hear(game, "WEAPON")
        self.assertNotIn("WEAPON", game.known().lessons)


class Sand(Loot, HeTeaches):
    """The first fight. He says nothing until a test tells him to teach"""

    def nudge(self) -> None:
        """Open the map's menu and close it, so that he looks around again"""
        self.game.point(*self.game._empty_spot())
        self.game.press("A", 30)
        self.game.press("B", 20)

    def silent(self, *lessons: str) -> None:
        teach(self.game, *lessons)
        self.nudge()
        self.assertEqual(hear(self.game, frames=40), "", "its moment hasn't come yet")

    def comes(self, name: str) -> None:
        self.nudge()
        hear(self.game, name)
        self.game.wait(110)
        self.game.screenshot(f"gambler_{name.lower()}")
        self.assertNotEqual(self.finger(), "none", "the roar is covered")
        self.assertLessEqual(his_tiles(self.game), SMALL, "he covers the arena")
        listen(self.game, name)
        self.assertIn(name, self.game.known().lessons)
        self.assertTrue(self.game.is_our_turn())

    def nobody_near(self) -> None:
        for i, who in enumerate(("captain", "rival", "rival_brute", "rival_archer", "rival_blade")):
            self.game.stand(who, (13, 1 + i))
            self.hold(who)
        for i, who in enumerate(("lord", "orsa", "kesh", "wick")):
            self.game.stand(who, (1, 2 + 2 * i))


class FirstTurns(Sand):
    def test_b114_one_as_the_turn_begins_and_one_later(self) -> None:
        self.nobody_near()
        teach(self.game, "GOAL", "ROAR", "THUMB", "ON_SAND", "BRACE")
        self.put(STEEL_AXE, (8, 8))
        self.nudge()
        self.assertEqual(hear_all(self.game), ["GOAL"])
        self.nudge()
        self.assertEqual(hear_all(self.game), [], "nobody has gone anywhere")
        self.game.point(*self.game.unit("kesh").at)
        self.game.press("A", 40)
        self.game.point(2, 6)
        self.game.press("A", 20)
        listen(self.game, "BRACE")
        self.game.wait(110)
        self.game.choose("Wait")
        self.game.settle()
        self.assertEqual(hear_all(self.game), [], "that was the second")
        self.end()
        hear(self.game, "ROAR", frames=1600)
        self.assertEqual(hear_all(self.game), ["ROAR"])
        self.game.act("kesh", (2, 7))
        self.assertEqual(hear_all(self.game), ["ON_SAND"])

    def test_b114_what_the_arena_holds_may_follow_the_goal(self) -> None:
        self.nobody_near()
        teach(self.game, "GOAL", "PILLAR", "ON_SAND")
        self.put(STEEL_AXE, (8, 8))
        self.nudge()
        self.assertEqual(hear_all(self.game), ["GOAL", "PILLAR"])

    def test_b156_danger_comes_before_what_is_new_and_tips(self) -> None:
        self.nobody_near()
        teach(self.game, "THUMB", "ON_SAND", "MEDICINE")
        self.put(STEEL_AXE, (8, 8))
        self.game.write(self.game.unit_address("orsa") + 32, bytes([constant("ITEM_VULNERARY"), 3]))
        self.game.set("orsa", health=1)
        self.nudge()
        self.assertEqual(hear_all(self.game), ["THUMB"])
        self.game.act("kesh", (2, 6))
        self.assertEqual(hear_all(self.game), ["ON_SAND"])

    def test_b114_no_more_either_after_switching_off(self) -> None:
        self.nobody_near()
        teach(self.game, "GOAL", "THUMB", "ON_SAND")
        self.put(STEEL_AXE, (8, 8))
        self.game.set("orsa", health=1)
        self.nudge()
        self.assertEqual(hear_all(self.game), ["GOAL"])
        self.game.act("kesh", (2, 6))  # which saves
        self.assertEqual(hear_all(self.game), ["THUMB"])
        self.game.act("wick", (2, 8))
        self.game.settle()
        self.game.power_cycle()
        self.game.leave_title()
        for _ in range(100):
            self.game.press("A", 5)
            if self.game.find_proc("gProcScr_PlayerPhase"):
                break
        self.assertEqual(hear(self.game, frames=200), "")

    def test_b115_what_has_passed_is_dropped_and_not_given(self) -> None:
        self.nobody_near()
        teach(self.game, "GOAL", "OFF_BALANCE")
        self.game.set_state("rival", "offBalance")
        self.nudge()
        self.assertEqual(hear_all(self.game), ["GOAL"])
        self.game.set_state("rival", "offBalance", 0)
        self.end()
        self.assertEqual(hear(self.game, frames=1600), "")
        self.assertEqual(self.game.turn, 2)
        self.assertNotIn("OFF_BALANCE", self.game.known().lessons)
        self.game.set_state("rival", "offBalance")
        self.comes("OFF_BALANCE")

    def test_b117_the_thumb_on_turn_3(self) -> None:
        self.nobody_near()
        self.silent("THUMB")
        self.game.end_turn()
        self.assertEqual(hear(self.game, frames=40), "")
        self.end()
        for _ in range(400):
            if said(self.game):
                break
            self.assertLessEqual(self.game.turn, 3)
            self.game.wait(4)
        self.assertEqual(self.game.turn, 3)
        listen(self.game, "THUMB")

    def test_b117_or_once_someone_is_under_half(self) -> None:
        self.nobody_near()
        self.silent("THUMB")
        self.game.set("wick", health=self.game.unit("wick").max_health // 2 - 1)
        self.comes("THUMB")

    def test_b116_he_is_silent_while_the_rivals_act(self) -> None:
        teach(self.game, *LESSONS)
        self.nudge()
        hear_all(self.game)
        self.end()
        while self.game.side != BLUE:
            self.assertEqual(said(self.game), "")
            self.game.wait(3)

    def test_b118_start_ends_him_on_the_sand_too(self) -> None:
        self.nobody_near()
        teach(self.game, "GOAL")
        self.nudge()
        hear(self.game, "GOAL")
        self.game.wait(12)
        self.game.press("S", 10)
        self.assertEqual(said(self.game), "")
        self.assertIn("GOAL", self.game.known().lessons)
        self.assertTrue(self.game.is_our_turn())
        self.assertEqual(self.game.find_proc("gProcScr_Minimap"), 0)


class OnTheSand(Sand):
    def test_b157_the_roar_on_turn_2_when_it_first_drops(self) -> None:
        self.nobody_near()
        self.silent("ROAR")
        self.end()
        hear(self.game, "ROAR", frames=1600)
        self.assertEqual(self.game.turn, 2)
        self.assertEqual(listen(self.game, "ROAR"), 3)

    def test_b157_pillars_before_anyone_walks_and_only_where_they_are(self) -> None:
        self.nobody_near()
        teach(self.game, "PILLAR")
        self.comes("PILLAR")
        for x, y in ((6, 3), (8, 3), (7, 4), (7, 5), (6, 7), (8, 7)):
            self.game.call("Floor_Breaks", x, y)
        self.end()
        while self.game.turn < 2 or self.game.side != BLUE:
            self.game.wait(4)
        self.game.wait(100)
        self.silent("PILLAR")

    def test_b113_their_criticals(self) -> None:
        self.nobody_near()
        self.silent("CRITICALS")
        self.game.set("lord", health=3, defense=0)
        self.game.set_state("rival", "held", 0)
        self.game.stand("rival", (3, 2))
        self.comes("CRITICALS")

    def test_b113_off_balance_and_the_sure_critical(self) -> None:
        self.nobody_near()
        self.silent("OFF_BALANCE", "SURE_CRIT")
        self.roar = 2
        self.game.set_state("rival", "offBalance")
        self.comes("OFF_BALANCE")
        self.game.act("kesh", (2, 6))
        self.assertEqual(hear(self.game, frames=40), "", "with 2 roar there is none to buy")
        self.roar = 3
        self.comes("SURE_CRIT")

    def test_b113_the_encore(self) -> None:
        self.nobody_near()
        self.roar = 4
        self.silent("ENCORE")
        self.game.act("kesh", (2, 6))
        listen(self.game, "ENCORE")

    def test_b113_the_encore_only_when_it_can_be_had(self) -> None:
        self.nobody_near()
        self.roar = 3
        self.silent("ENCORE")
        self.game.act("kesh", (2, 6))
        self.assertEqual(hear(self.game, frames=40), "")

    def test_b114_going_again_makes_no_room_for_a_third(self) -> None:
        self.nobody_near()
        teach(self.game, "OFF_BALANCE", "ON_SAND")
        self.game.act("kesh", (2, 6))
        self.game.set_state("rival", "offBalance")
        self.comes("OFF_BALANCE")
        self.game.call("GoAgain", self.game.unit_address("kesh"))
        self.put(STEEL_AXE, (8, 8))
        self.nudge()
        self.assertEqual(hear_all(self.game), [], "that was the later one")

    def test_b121_he_moves_from_the_first_word(self) -> None:
        self.nobody_near()
        teach(self.game, "GOAL")
        self.nudge()
        hear(self.game, "GOAL")
        self.game.wait(6)
        self.assertEqual(self.game.read(self.game.place("gGamblerSeen") + 3, 1)[0], 1)

    def test_b113_weapons_that_lie_about(self) -> None:
        self.nobody_near()
        self.silent("ON_SAND")
        self.put(STEEL_AXE, (8, 8))
        self.comes("ON_SAND")

    def test_b113_knocked_loose(self) -> None:
        self.nobody_near()
        self.silent("LOOSE")
        self.game.stand("rival", (9, 3))
        self.assertTrue(self.game.call("Weapon_KnockLoose", self.game.unit_address("rival")) & 0xFF)
        self.comes("LOOSE")

    def test_b113_the_gift(self) -> None:
        self.nobody_near()
        self.silent("GIFT")
        self.game.write(self.game.place("gThrown"), bytes([STEEL_SWORD, 15, 7, 8, GIFT, 9, 1, 0]))
        self.comes("GIFT")

    def test_b121_things_on_the_sand_and_his_face_dont_mix(self) -> None:
        """As much on the sand as there is room for"""
        self.nobody_near()
        for i in range(14):
            self.game.write(
                self.game.place("gSand") + i * 8, bytes([STEEL_AXE, 20, 3 + i % 7, 2 + 5 * (i // 7), FALLEN, 0])
            )
        self.silent("STRIPES")
        self.game.write(self.game.place("gMarkedRows") + 4 * 6, (1 << 8).to_bytes(4, "little"))
        self.comes("STRIPES")

    def test_b113_stripes(self) -> None:
        self.nobody_near()
        self.silent("STRIPES")
        self.game.write(self.game.place("gMarkedRows") + 4 * 8, (1 << 8).to_bytes(4, "little"))
        self.comes("STRIPES")

    def test_b113_medicine(self) -> None:
        self.nobody_near()
        self.game.write(self.game.unit_address("orsa") + 32, bytes([constant("ITEM_VULNERARY"), 3]))
        self.silent("MEDICINE")
        self.game.set("orsa", health=4)
        self.comes("MEDICINE")

    def test_b113_troubles(self) -> None:
        self.nobody_near()
        self.game.set_state("rival_brute", "held", 0)
        for who in ("captain", "rival", "rival_archer", "rival_blade"):
            self.game.set_state(who, "held", 0)
        self.silent("TROUBLES")
        self.game.trouble("rival", "blinded")
        self.comes("TROUBLES")

    def test_b116_a_captain_kneels(self) -> None:
        self.only("lord", "captain", "rival")
        self.hold("rival")
        teach(self.game, "CAPTAIN")
        self.game.stand("captain", (5, 5))
        self.game.set("captain", health=1, speed=0)
        self.game.aim("lord", (4, 5), "captain")
        self.game.dice("hit")
        self.game.press("A", 30)
        hear(self.game, "CAPTAIN", frames=1200)
        self.game.wait(110)
        self.game.screenshot("gambler_captain")
        self.assertEqual(self.game.find_proc("sProc_Menu"), 0)
        self.assertEqual(listen(self.game, "CAPTAIN"), 2)
        self.answer("Spare them")
        self.game.settle()


class WhileChoosing(Sand):
    """Someone has gone somewhere, and their menu is about to open"""

    def goes(self, who: str, to: tuple[int, int], name: str) -> None:
        """He speaks between the walk and the menu"""
        self.game.point(*self.game.unit(who).at)
        self.game.press("A", 40)
        self.game.point(*to)
        self.game.press("A", 20)
        hear(self.game, name)
        self.assertEqual(self.game.find_proc("sProc_Menu"), 0)
        self.game.wait(110)
        self.game.screenshot(f"gambler_{name.lower()}")
        listen(self.game, name)
        self.game.wait(110)
        self.assertIn("Wait", self.game.menu())

    def become(self, who: str, kind: str) -> None:
        table = symbol("gClassData") + (job(kind) - 1) * 84
        self.game.write(self.game.unit_address(who) + 4, table.to_bytes(4, "little"))

    def test_b157_the_three_who_do_tricks_when_they_move(self) -> None:
        for kind, lesson in (("Trapper", "TRAPS"), ("Enchanter", "ENCHANT"), ("Hexer", "CURSE")):
            with self.subTest(kind):
                self.begin()
                self.nobody_near()
                self.game.write(self.game.place("gRun") + 24 + 8, bytes(4 * 12))
                for who in ("orsa", "kesh", "wick"):
                    self.become(who, "Blade")
                self.become("kesh", kind)
                self.silent(lesson)
                self.game.walk("orsa", 2, 4)
                self.assertEqual(said(self.game), "", "it isn't about them")
                self.game.press("B", 30)
                self.game.press("B", 30)
                self.goes("kesh", (2, 6), lesson)

    def test_b113_brace(self) -> None:
        self.nobody_near()
        self.game.stand("rival", (5, 4))
        self.silent("BRACE")
        self.game.walk("orsa", 4, 4)  # who can hit somebody from there
        self.assertEqual(said(self.game), "")
        self.game.press("B", 30)
        self.game.press("B", 30)
        self.goes("orsa", (2, 4), "BRACE")
        self.game.choose("Wait")
        self.game.settle()
        self.assertEqual(self.game.state("orsa", "braced"), 1)

    def test_b156_the_first_turn_is_kept_for_bracing(self) -> None:
        self.nobody_near()
        self.game.stand("rival", (2, 5))
        self.game.write(self.game.place("gRun") + 24 + 8, bytes(4 * 12))
        self.become("kesh", "Trapper")
        self.silent("TRAPS", "BRACE")
        self.game.walk("kesh", 2, 6)  # a trick to tell of, and someone to hit
        self.assertEqual(said(self.game), "")
        self.game.press("B", 30)
        self.game.press("B", 30)
        self.goes("orsa", (2, 3), "BRACE")
        self.assertNotIn("TRAPS", self.game.known().lessons)

    def test_b113_setting_up(self) -> None:
        self.nobody_near()
        self.game.stand("rival", (5, 4))
        self.game.stand("wick", (6, 4))  # so that the two of them have the rival between them
        self.silent("SETUP")
        self.game.stand("kesh", (3, 4))
        self.goes("kesh", (4, 4), "SETUP")

    def test_b113_setting_up_waits_for_off_balance(self) -> None:
        self.nobody_near()
        self.game.stand("rival", (5, 4))
        self.game.stand("wick", (6, 4))
        self.game.stand("kesh", (3, 4))
        self.silent("SETUP", "OFF_BALANCE")
        self.game.walk("kesh", 4, 4)
        self.assertEqual(said(self.game), "")

    def test_b113_two_strikes(self) -> None:
        self.nobody_near()
        self.game.stand("rival", (5, 4))
        self.game.stand("kesh", (3, 4))
        self.game.set("rival", speed=5, max_health=60, health=60)
        self.game.set("kesh", speed=5)
        self.silent("TWO_HITS")
        self.game.walk("kesh", 4, 4)
        self.assertEqual(said(self.game), "")
        self.game.press("B", 30)
        self.game.press("B", 30)
        self.game.set("kesh", speed=20)
        self.goes("kesh", (4, 4), "TWO_HITS")

    def test_b113_trading_places(self) -> None:
        self.nobody_near()
        teach(self.game, "SWAP")
        self.game.stand("kesh", (1, 5))
        self.game.stand("wick", (1, 7))
        self.game.walk("kesh", 1, 6)
        self.assertEqual(said(self.game), "", "neither is hurt")
        self.game.press("B", 30)
        self.game.press("B", 30)
        self.game.set("wick", health=5)
        self.goes("kesh", (1, 6), "SWAP")


class Bosses(HeTeaches):
    def test_b113_each_boss_as_their_bout_begins(self) -> None:
        for fight in ("collector", "twins", "favorite", "beast_pit", "old_champion"):
            with self.subTest(fight):
                self.leaves(fight.upper())
                game = Fight()
                self.addCleanup(game.close)
                game.wait(TITLE)
                game.want(fight)
                game.leave_title("s")
                for _ in range(200):
                    if said(game):
                        break
                    game.press("A", 6)
                hear(game, fight.upper())
                self.assertEqual((game.turn, game.side), (1, BLUE))
                game.wait(110)
                game.screenshot(f"gambler_{fight}")
                self.assertGreater(listen(game), 1)

    def test_b114_a_boss_comes_alone(self) -> None:
        self.leaves("COLLECTOR", "GOAL", "PILLAR")
        game = Fight()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.want("collector")
        game.leave_title("s")
        for _ in range(200):
            if said(game):
                break
            game.press("A", 6)
        self.assertEqual(hear_all(game, 120), ["COLLECTOR"])

    def test_b113_the_houses(self) -> None:
        for house, lesson in (
            ("STANDARD_BEARER", "BEARER"),
            ("BEASTMASTER", "BEASTMASTER"),
            ("CROWDPLEASER", "CROWDPLEASER"),
        ):
            with self.subTest(house):
                self.leaves(lesson)
                game = self.at("READY", house=house)
                for _ in range(200):
                    if said(game):
                        break
                    game.press("A", 6)
                listen(game, lesson)
        for house in ("WARLORD", "BEASTMASTER"):
            with self.subTest(house):
                self.leaves("BEARER", "CROWDPLEASER")
                game = self.at("READY", house=house)
                game.wait_for_turn()
                self.assertEqual(game.known().lessons, set(LESSONS) - {"BEARER", "CROWDPLEASER"})


class FullCase(Hall, HeTeaches):
    def test_b159_the_first_full_case(self) -> None:
        self.alone()
        teach(self.game, "CASE")
        for _ in range(2):  # the map's menu, opened and closed
            self.game.point(*self.game._empty_spot())
            self.game.press("A", 30)
            self.game.press("B", 20)
        self.assertEqual(hear(self.game, frames=40), "", "every case is empty")
        self.show(STEEL_AXE)
        self.game.point(*self.game._empty_spot())
        self.game.press("A", 30)
        self.game.press("B", 20)
        hear(self.game, "CASE")
        self.game.wait(110)
        self.game.screenshot("gambler_case")
        self.assertEqual(listen(self.game, "CASE"), 3)
        self.assertIn("CASE", self.game.known().lessons)


class SpecialRivals(HallRoad, HeTeaches):
    """Those that a run only sometimes has"""

    def comes_at_once(self, lesson: str, seed: int, bout: int, stop: int, **more: object) -> None:
        self.game.close()
        self.leaves(lesson, **more)
        game = self.at("READY", bout - 1, stop, seed)
        for _ in range(200):
            if said(game):
                break
            game.press("A", 6)
        hear(game, lesson)
        game.wait(110)
        game.screenshot(f"gambler_{lesson.lower()}")
        listen(game, lesson)

    def test_b113_the_giant(self) -> None:
        self.comes_at_once("GIANT", *self.find("GIANT")[:3])

    def test_b113_someone_from_the_hall(self) -> None:
        self.comes_at_once("HALL_CHAMPION", *self.a_run(VESPER), hall=hall_of(VESPER), runs=9)


class BetweenBouts(HeTeaches):
    def screen(self, lesson: str, step: str, title: str = "", house: str = "", **more: int) -> Rests:
        """The lesson comes when the screen is there, and then the screen works"""
        self.leaves(lesson)
        game = self.at(step, house=house, **more)
        hear(game, lesson, frames=600)
        game.wait(110)
        game.screenshot(f"gambler_{lesson.lower()}")
        listen(game, lesson)
        if title:
            wait_page(game, title)
        self.assertIn(lesson, game.known().lessons)
        return game

    def nothing(self, lesson: str, step: str, title: str = "", house: str = "", **more: int) -> None:
        self.leaves(lesson)
        game = self.at(step, house=house, **more)
        if title:
            wait_page(game, title)
        self.assertEqual(hear(game, frames=160), "")

    def test_b113_before_the_first_bout(self) -> None:
        self.screen("WEAPON", "WEAPON", "weapon")

    def test_b113_the_warlords_team_alone(self) -> None:
        for house in ("WARLORD", "STANDARD_BEARER"):
            with self.subTest(house):
                self.leaves("WARLORD")
                game = self.at()
                wait_page(game, "house")
                pick(game, "Warlord" if house == "WARLORD" else "Bearer")
                go_past(game, "Who are")
                wait_page(game, "weapon")
                game.press("A", 6)
                for _ in range(60):
                    seen = page(game)
                    if said(game) or (seen and any("Orsa" in row for row in seen.rows) and seen.count == 6):
                        break
                    if seen and seen.count != 6:
                        game.press("A", 6)
                    game.wait(5)
                self.assertEqual(hear(game), "WARLORD" if house == "WARLORD" else "")

    def test_b113_the_screens_after_a_bout(self) -> None:
        self.screen("LEVEL", "LEVEL", won=1)
        self.screen("CHANT", "CHANT", "Your first Chant")
        self.screen("REWARD", "REWARD", won=1, stop=find_stop(1, 1, "PACK"))
        self.screen("REST", "REST", won=1)
        self.screen("SHOP", "SHOP", won=1)
        self.screen("QUARTERS", "QUARTERS", "quarters")

    def test_b113_the_big_shop_only_before_a_big_bout(self) -> None:
        self.nothing("BIG_SHOP", "SHOP", won=1)
        self.screen("BIG_SHOP", "SHOP", won=2)

    def test_b113_the_road(self) -> None:
        game = self.screen("ROAD", "ROAD", won=1)
        before = game.read(game.place("gRoadMap"), 1)[0]
        game.press("D", 10)
        self.assertNotEqual(game.read(game.place("gRoadMap"), 1)[0], before)
        game.wait(20)
        game.screenshot("gambler_after_the_road")

    def test_b158_the_wish_on_the_road_where_it_is_shown(self) -> None:
        game = self.screen("DEMAND", "ROAD", won=1)
        self.assertLessEqual(his_tiles(game), SMALL)
        game.wait(20)
        game.screenshot("gambler_after_the_wish")

    def test_b160_small_on_the_road_and_large_on_a_page(self) -> None:
        for lesson, step, small in (("ROAD", "ROAD", True), ("SHOP", "SHOP", False)):
            with self.subTest(step):
                self.leaves(lesson)
                game = self.at(step, won=1)
                hear(game, lesson, frames=600)
                game.wait(20)
                (self.assertLessEqual if small else self.assertGreater)(his_tiles(game), SMALL)

    def dangers(self, seed: int) -> set[int]:
        """Of the first round's three stops, which can all be reached at the start"""
        self.leaves()
        game = self.at("ROAD", seed=seed)
        game.wait(60)
        data = game.read(game.place("gRoadMap") + 4, 3 * 8)
        game.close()
        return {data[i * 8 + 2] for i in range(3)}

    def test_b113_danger_and_blood_when_they_can_be_reached(self) -> None:
        seeds = {seed: self.dangers(seed) for seed in range(1, 13)}
        for lesson, danger in (("DANGER", 2), ("BLOOD", 3)):
            for there in (True, False):
                seed = next((s for s, found in seeds.items() if (danger in found) == there), None)
                if seed is None:
                    continue
                with self.subTest(lesson=lesson, there=there):
                    (self.screen if there else self.nothing)(lesson, "ROAD", seed=seed)

    def test_b114_two_when_a_screen_opens(self) -> None:
        self.leaves("ROAD", "PASTS", "DANGER", "BLOOD", "DEMAND")
        for seed in range(1, 6):
            with self.subTest(seed):
                game = self.at("ROAD", seed=seed)
                heard = hear_all(game, 120)
                self.assertEqual(heard, ["ROAD", "DEMAND"])

    def test_b113_the_classes(self) -> None:
        for lesson, level, second in (("CLASS", 4, False), ("SECOND_CLASS", 6, True)):
            with self.subTest(lesson):
                self.leaves(lesson)
                game = self.at("REST", won=2)
                wait_page(game)
                mate = game.place("gRun") + 24
                for i, who in enumerate(("lord", "orsa", "kesh")):
                    game.write(game.unit_address(who) + 8, bytes([level]))
                    if second:
                        first = symbol("gClassData") + (constant("JOB_SWORDMASTER") - 1) * 84
                        game.write(game.unit_address(who) + 4, first.to_bytes(4, "little"))
                        game.write(mate + i * 12 + 8, bytes([constant("JOB_BLADE"), 0, 0]))
                pick(game, "Patch")
                for _ in range(80):
                    if said(game):
                        break
                    if page(game):
                        game.press("A", 6)
                    game.wait(6)
                hear(game, lesson)
                game.wait(110)
                game.screenshot(f"gambler_{lesson.lower()}")
                listen(game, lesson)

    def test_b113_a_full_team(self) -> None:
        self.leaves("FULL_TEAM")
        game = self.at("REST", won=1)
        wait_page(game)
        game.call("Team_Add", constant("PID_WICK"), constant("JOB_TRAPPER"))
        set_coins(game, 50)
        pick(game, "Recruit")
        listen(game, "FULL_TEAM")
        wait_page(game)

    def test_b113_patrons_and_his_own_deal(self) -> None:
        self.leaves("PATRONS", "OWN_DEAL")
        heard = set()
        for seed in range(1, 60):
            game = self.at("PATRON", won=1, stop=3, seed=seed)
            for _ in range(60):
                if said(game) or game.map_is_up():
                    break
                game.wait(5)
            patron = game.read(game.place("gDeal"), 1)[0]
            if said(game):
                self.assertNotEqual(patron, 0)
                want = ["PATRONS", "OWN_DEAL"] if patron == 5 else ["PATRONS"]
                self.assertEqual(hear_all(game), want)
                heard.add(patron == 5)
                self.assertIn("Take the deal", all_rows(game))
            game.close()
            if len(heard) == 2:
                return
        self.fail(f"only {heard} came")

    def test_b113_something_opened(self) -> None:
        self.record(replace(Record(points=9, done=0, ended=1, runs=3), gambler=TEACHES, taught=all_but(("UNLOCKS",))))
        game = self.at()
        listen(game, "UNLOCKS")
        seen = wait_page(game)
        self.assertGreater(seen.count, 1)


class TheLegend(Growing, HeTeaches):
    def test_b158_the_lesson_comes_before_the_choice_of_who(self) -> None:
        self.leaves("LEGEND")
        game = self.rest("LEVEL", won=6)
        for who in ("lord", "orsa", "kesh"):
            self.make(game, who, 7, "Blade", "Hero", "Assassin")
        game.press("A", 40)
        hear(game, "LEGEND", frames=600)
        game.wait(110)
        game.screenshot("gambler_legend")
        listen(game, "LEGEND")
        self.assertEqual(wait_page(game, "legend").title, "Make one a legend")
        pick(game, "Kesh")
        wait_page(game, "Which power")
        self.assertEqual(hear(game, frames=100), "")


class TheCrowdpleaser(HeTeaches):
    def test_b120_nothing_that_is_untrue_there(self) -> None:
        self.leaves(*LESSONS)
        game = BuildFight()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.start_run(1, "READY", house="CROWDPLEASER")
        heard: list[str] = []
        for _ in range(700):
            if name := said(game):
                if not heard or heard[-1] != name:
                    heard.append(name)
            if game.turn >= 5 or game.day_is_on() and heard:
                break
            game.press("A", 8)
        self.assertIn("CROWDPLEASER", heard)
        self.assertEqual(set(heard) & NOT_WITH_THE_BAR, set())

    def test_b120_and_not_on_the_screens_either(self) -> None:
        for lesson in ("REST", "SHOP"):
            with self.subTest(lesson):
                self.leaves(lesson)
                game = self.at(lesson, won=1, house="CROWDPLEASER")
                wait_page(game)
                self.assertEqual(hear(game, frames=100), "")


def lines() -> dict[str, list[list[str]]]:
    """All he says, box by box, as text/gambler.txt has it"""
    found: dict[str, list[list[str]]] = {}
    for part in re.split(r"^## OLDMAN_", (HERE / "text/gambler.txt").read_text(), flags=re.M)[1:]:
        name, words = part.split("\n", 1)
        words = "\n".join(line for line in words.splitlines() if not line.startswith("#")).strip()
        found[name] = [box.strip().splitlines() for box in words.split("[A]")]
    return found


NUMBERS = ("no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten")


class HisWords(unittest.TestCase):
    def test_b121_the_page_and_the_game_have_the_same_words(self) -> None:
        rows = re.findall(r"^\| \*\*.+?\*\* \| .*? \| (.*) \|$", PAGE.read_text(), re.M)
        written = [[box.split("<br>") for box in row.split("<br><br>")] for row in rows if "<br>" in row]
        wanted = [lines()[name] for name in ("HELLO", "TEACH", "KNOWS", *SPOKEN)]
        self.assertCountEqual(map(str, written), map(str, wanted))

    def test_b121_every_line_fits_its_box(self) -> None:
        for name in ("HELLO", "TEACH", "KNOWS", *SPOKEN):
            for box in lines()[name]:
                self.assertLessEqual(len(box), 2, name)
                for line in box:
                    self.assertLessEqual(len(line), 30, name)
        with Fight.start("empty") as game:
            for name in ("HELLO", "TEACH", "KNOWS", *SPOKEN):
                for box in lines()[name]:
                    for line in box:
                        game.write(0x0203FE00, line.encode() + b"\0")
                        self.assertLess(game.call("GetStringTextLen", 0x0203FE00), 27 * 8, line)

    def test_b120_he_calls_the_command_what_the_menu_calls_it(self) -> None:
        """B120: bracing is the command the menu shows, and no other name is in his mouth"""
        command = re.search(r"^## GAME_695\n(.+)$", (HERE / "text/rules.txt").read_text(), re.M)
        assert command, "the name of the command is gone from text/rules.txt"
        words = " ".join(line for box in lines()["BRACE"] for line in box)
        self.assertIn(f"Pick {command[1]}.", words)
        self.assertNotIn("Wait", words)

    def test_b120_sparing_is_said_to_cost(self) -> None:
        """B120: a spared captain costs roar, so he may not make it sound like a gain"""
        words = " ".join(line for box in lines()["CAPTAIN"] for line in box)
        self.assertIn("Spare them: it costs 1 roar.", words)
        self.assertNotIn("for 1 roar", words)

    def test_b113_what_opened_is_told_the_same_after_a_win(self) -> None:
        """B113: the lesson on unlocks comes after a won run as well, so it may not call the player a loser"""
        words = " ".join(line for box in lines()["UNLOCKS"] for line in box)
        self.assertIn("Win or lose", words)
        self.assertNotIn("losers", words)

    def test_b120_the_numbers_are_the_rules(self) -> None:
        def rule(file: str, name: str) -> int:
            found = re.search(rf"^(?:#define )?{name}(?: =)? (\d+)\b", (HERE / file).read_text(), re.M)
            assert found, f"{file} has no {name}"
            return int(found[1])

        for lesson, words, file, name in (
            ("HELLO", "Win {} bouts", "src/run.h", "BOUTS"),
            ("ROAR", "from 0 to {}", "src/crowd.h", "ROAR_MAX"),
            ("THUMB", "At {} roar or more", "src/crowd.h", "ROAR_LIVES"),
            ("THUMB", "Under {}, they die", "src/crowd.h", "ROAR_LIVES"),
            ("COLLECTOR", "At {} roar or more", "src/crowd.h", "ROAR_LIVES"),
            ("SURE_CRIT", "Got {} roar", "src/crowd.h", "ROAR_CRIT_COSTS"),
            ("ENCORE", "For {} roar", "src/crowd.h", "ROAR_ENCORE_COSTS"),
            ("ENCORE", "You need {} to ask", "src/crowd.h", "ROAR_ENCORE_NEEDS"),
            ("CAPTAIN", "Finish them: {} roar", "tables/loot.toml", "FINISH_ROAR"),
            ("CAPTAIN", "it costs {} roar", "tables/loot.toml", "SPARE_COSTS"),
            ("TWO_HITS", "{} points faster", "src/rules.c", "TWICE"),
            ("LOOSE", "they hit for {} less", "src/rules.c", "DISARMED_ATTACK"),
            ("GIFT", "{}! They're throwing", "tables/loot.toml", "ROAR_GIFT"),
            ("DEMAND", "get {} roar", "src/demand.c", "DEMAND_PAYS"),
            ("TRAPS", "{} tiles off", "tables/floor.toml", "TRAP_REACH"),
            ("ENCHANT", "The next {} hits", "tables/trouble.toml", "ENCHANTED_HITS"),
            ("ENCHANT", "do {} more", "tables/trouble.toml", "ENCHANTED_DAMAGE"),
            ("CURSE", "up to {} tiles", "tables/trouble.toml", "TRICK_REACH"),
            ("FAVORITE", "At {} they go twice", "tables/bosses.toml", "FAVORITE_LIT"),
            ("GIANT", "{} health bars", "tables/teams.toml", "GIANT_BARS"),
            ("BEAST_PIT", "on turns {}", "tables/bosses.toml", "PIT_SECOND_TURN"),
            ("BEAST_PIT", "and {}.", "tables/bosses.toml", "PIT_LAST_TURN"),
            ("MEDICINE", "{} sips", "tables/rest.toml", r"\[item.VULNERARY\]\nslot = 0x6C\nuses"),
        ):
            with self.subTest(lesson=lesson, words=words):
                number = rule(file, name)
                text = " ".join(line for box in lines()[lesson] for line in box).lower()
                either = {words.lower().format(number), words.lower().format(NUMBERS[number])}
                self.assertTrue(any(one in text for one in either), f"{either} is not in: {text}")


if __name__ == "__main__":
    unittest.main()
