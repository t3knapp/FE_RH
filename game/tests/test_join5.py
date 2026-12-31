"""What only shows once unlocks, the hall, patrons and quarters are in one game: the record that all of them share, the
last pages of a run one after the other, and a fifth who sits out."""

import struct
import unittest
from dataclasses import replace
from unittest import mock

from building import BuildFight, BuildTest, person_of
from fighting import Fight
from resting import page, too_long
from saving import COPIES, EVERYTHING, HERO, Hero, Record, bits, hall_of, in_save
from test_challenges import Challenges
from test_hall import VESPER
from test_quarters import QUARTERS
from test_run import BIG, RunTest
from test_unlocks import Unlocks

from game import TITLE, Game, constant

BENCH = 3  # the place on the team of whoever sits out


def free(test: BuildTest, fight: BuildFight) -> None:
    """Kesh brings down the last captain of the run"""
    fight.aim("kesh", fight.unit("kesh").at, "captain")
    fight.dice("hit")
    for _ in range(60):
        fight.press("A", 10)
        if fight.message == "FREE":
            return
    test.fail("never free")


class SharedRecord(unittest.TestCase):
    """B42: every save out there has this order, so it never changes. New fields go behind it, and a test of their own
    does what this one does. If this fails, struct Record was changed where it must not be."""

    # Where each field begins, in bytes. First what the first versions had, then 5a, the unlocks, then 5b, the hall.
    # 5c, patrons and quarters, needed nothing of its own: that the quarters are open is a row of gLocks.
    ORDER = (
        *(("runs", 0), ("options", 4)),
        *(("open", 16), ("told", 32), ("done", 48), ("points", 52), ("ended", 54), ("won", 56), ("won_with", 58)),
        *(("spared", 59), ("run", 60), ("counted", 62), ("spare", 63)),
        *(("hall", 64),),
        # 1.1: the old gambler
        *(("taught", 304), ("gambler", 312)),
    )
    OLD_SIZE, SIZE = 304, 316

    def old_save(self) -> bytes:
        """Written down by hand, byte for byte, so that a changed layout in saving.py shows too"""
        record = bytearray(self.OLD_SIZE)
        struct.pack_into("<I", record, 0, 41)
        struct.pack_into("<I", record, 48, bits(("FREEDOM", "FIGHT_SIX")))
        struct.pack_into("<3H", record, 52, 30, 7, 2)
        record[59] = 4
        struct.pack_into("<HB", record, 60, 41, 0xFF)
        record[64:84] = VESPER.pack()
        record[82] = 1  # the best of the last team
        return bytes(record)

    def start(self) -> Fight:
        with mock.patch.object(Game, "record", None):
            game = Fight()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.write(COPIES[1], in_save(self.old_save()))
        game.start_run(1, "SHOP", 1)
        return game

    def test_b42_the_order_of_the_record_never_changes(self) -> None:
        fields = {name: i + 1 for i, (name, _) in enumerate(self.ORDER)}
        empty = Record(options=(0, 0, 0), gambler=0)
        for name, at in self.ORDER:
            with self.subTest(name):
                old = getattr(empty, name)
                value: object = fields[name]
                if isinstance(old, tuple):
                    value = (fields[name], *old[1:])
                elif isinstance(old, bytes):
                    value = bytes([fields[name]]) + old[1:]
                self.assertEqual(replace(empty, **{name: value}).pack().index(fields[name]), at)  # type: ignore[arg-type]
        self.assertEqual(len(empty.pack()), self.SIZE)
        self.assertEqual(HERO.size, 20)

    def test_b42_the_game_reads_every_field_where_it_was(self) -> None:
        game = self.start()
        self.assertEqual(game.u32(game.place("gRecord")), 42, "one run more")
        self.assertEqual(game.call("Bar_Step"), 5, "30 points")
        for kind, what, opens in (("HOUSE", "STANDARD_BEARER", 1), ("HOUSE", "CROWDPLEASER", 0)):
            number = ("NONE", "WARLORD", "BEASTMASTER", "STANDARD_BEARER", "CROWDPLEASER").index(what)
            self.assertEqual(game.call("Unlock_IsOpen", self.kind(kind), number) & 1, opens, what)
        self.assertEqual(game.call("Unlock_IsOpen", self.kind("QUARTERS"), 0) & 1, 1)
        self.assertEqual(game.read(game.place("gChampion"), 16), VESPER.pack()[:16])
        self.assertEqual(game.call("Unlock_IsFirstRun") & 1, 0)

    def test_b42_and_writes_it_as_long_as_it_was(self) -> None:
        game = self.start()
        sizes = [game.u32(copy + 4) for copy in COPIES]
        self.assertEqual(sizes, [self.SIZE, self.OLD_SIZE], "one save so far, over the copy that was empty")

    @staticmethod
    def kind(name: str) -> int:
        """LOCK_ in src/unlocks.h"""
        kinds = ("HOUSE", "CLASS", "PAST", "PACK", "ITEM", "CHANT", "BEAST", "PERSON", "LEGENDS", "QUARTERS")
        return kinds.index(name)


class LastPages(Unlocks):
    """B33, B39 and B71: what became of everyone, who enters the hall, and the bar. Each once, in this order"""

    def won_run(self, *hall: Hero) -> BuildFight:
        self.earlier(points=10, runs=5, hall=hall_of(*hall))
        return self.run_bout(8)

    def titles(self, fight: BuildFight) -> list[str]:
        """Every page until the title comes"""
        found: list[str] = []
        for _ in range(200):
            seen = page(fight)
            if seen:
                self.assertEqual(too_long(fight), [])
                found.append(seen.title)
                fight.screenshot(f"join5_end_{len(found)}")
                fight.press("B", 20)
            elif found and not fight.map_is_up():
                return found
            else:
                # not once the first page is being written, or it is closed before it is seen
                hurry = not found and not fight.message.startswith(("END_", "FATE_"))
                fight.press("A", 10) if hurry else fight.wait(5)
        raise AssertionError(f"never the title, after {found}")

    def test_b39_after_freedom_come_the_team_the_hall_and_the_bar(self) -> None:
        fight = self.won_run(VESPER)
        free(self, fight)
        first, second, third = self.titles(fight)
        self.assertIn("free", first)
        self.assertIn("hall", second)
        self.assertIn("open", third)

    def test_b39_a_run_lost_after_a_won_one_says_nothing_of_the_hall(self) -> None:
        """Without switching off in between"""
        fight = self.won_run()
        free(self, fight)
        self.titles(fight)
        fight.wait(400)
        fight.start_run(1, "READY", 1)
        fight.wait_for_turn()
        fight.animations_off()
        self.lose(fight)
        self.assertFalse([title for title in self.titles(fight) if "hall" in title])
        self.assertEqual(len(fight.known().heroes), 2)


class Bench(Challenges):
    def five(self, won: int, house: str = "") -> BuildFight:
        """The bout of a run, and someone of the team sits it out"""
        fight = self.bout(won, house)
        fight.call("Team_Add", constant("PID_VEY"), constant("JOB_BLADE"))
        fight.write(fight.place("gQuarters"), bytes([QUARTERS.index("BUNK"), 0, 0, 1 << BENCH]))
        return fight

    def test_b72_b48_shields_up_opens_though_a_fifth_sat_out(self) -> None:
        fight = self.five(2)
        self.win(fight)
        self.does(fight, "NOBODY_FELL")

    def test_b72_b48_and_not_when_one_who_fought_is_gone(self) -> None:
        fight = self.five(2, "CROWDPLEASER")
        fight.call("Bar_BoutBegins")
        fight.call("Bar_FallsOut", fight.unit_address("orsa"))
        fight.roar = 5
        self.win(fight)
        self.does(fight, "NOBODY_FELL", False)

    def test_b71_b48_a_run_is_lost_with_a_fifth_who_sat_out(self) -> None:
        """Everyone who fought was spared by the crowd. The one who watched can't go on alone."""
        fight = self.five(0)
        for who in ("lord", "orsa", "kesh"):
            fight.write(fight.unit_address(who) + 12, struct.pack("<I", 1 << 3))
        fight.call("Bout_NobodyLeft")
        for _ in range(60):
            if fight.message == "BOUT_LOST":
                break
            fight.press("A", 5)
        self.leave_title(fight)
        self.assertEqual((fight.known().points, fight.known().ended), (2, 2))

    def test_b39_b48_all_four_of_five_enter_the_hall(self) -> None:
        self.earlier(points=10, hall=hall_of(VESPER))
        fight = self.five(8)
        free(self, fight)
        people = [one.person for one in fight.known().heroes]
        self.assertEqual(sorted(people[:3]), sorted(person_of(who) for who in ("orsa", "kesh", "vey")))
        self.assertEqual(people[3:], [VESPER.person])


class SecondRun(RunTest):
    def test_b73_the_beast_pit_comes_from_the_second_run_on(self) -> None:
        """By a record that the game itself counts up, however the first run ended"""
        scratch = 0x0203FE00
        with mock.patch.object(Game, "record", None):
            game = Fight()
        self.addCleanup(game.close)
        game.wait(TITLE)
        found: dict[int, set[int]] = {1: set(), 2: set()}
        for run in (1, 2):
            game.start_run(1, "ROAD", 1)
            game.wait(60)
            self.assertEqual(game.u32(game.place("gRecord")), run)
            before = game.read(scratch, 16)
            for seed in range(1, 21):
                game.write(game.place("gRun"), struct.pack("<I", seed))
                game.call("Road_StopAt", scratch, 2, BIG)
                found[run].add(game.read(scratch, 6)[4])
            game.write(scratch, before)
            game.power_cycle()
        self.assertEqual(found, {1: {4}, 2: {2, 4}}, "the Favorite, and then the Beast Pit too")


class NoBloodNoHero(RunTest):
    def test_b43_nobody_from_the_hall_waits_where_the_crowdpleaser_has_no_blood_bout(self) -> None:
        """Their first circuit has none (B54, B100). In the later ones somebody still comes back"""
        game = Fight()
        game.record = replace(EVERYTHING, runs=9, hall=hall_of(VESPER))
        self.addCleanup(game.close)
        game.wait(TITLE)
        for house, where in (("CROWDPLEASER", {0, 2, 3}), ("WARLORD", {0, 1, 2, 3})):
            game.start_run(1, "ROAD", 1, house=house)
            game.wait(60)
            found = set()
            for seed in range(1, 41):
                game.write(game.place("gRun"), struct.pack("<I", seed))
                found.add(game.call("Hall_Circuit") & 0xFF)
            game.write(game.place("gRun"), struct.pack("<I", 1))
            with self.subTest(house=house):
                self.assertEqual(found, where)
            game.power_cycle()

    def test_b54_blood_bouts_have_numbers_of_their_own_after_the_first_circuit(self) -> None:
        """All as they were measured. The first circuit's is met without any class since 1.1"""
        self.assertEqual((constant("BLOOD_TEAM"), constant("BLOOD_CAPTAIN")), (114, 100))
        self.assertEqual((constant("BLOOD_TEAM_LATER"), constant("BLOOD_CAPTAIN_LATER")), (106, 122))


if __name__ == "__main__":
    unittest.main()
