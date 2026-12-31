"""The list of all runs beside the hall of champions, in the real game: B151 to B154 in docs/DESIGN.md."""

import unittest
from typing import Any

from building import SWORD_STEEL, BuildFight, person_of
from ended import FREE, GIVEN_UP, LOST, MOST, PLACE, SIZE, Ended, kept, put
from fighting import Fight
from resting import all_rows, page, pick, too_long, wait_page
from saving import Record, hall_of
from test_hall import VESPER, hero
from test_title import Opening, shown
from test_unlocks import Unlocks

from game import HOUSES, TITLE, Game, constant

WARLORD, BEASTMASTER, BEARER, CROWDPLEASER = range(1, 5)
BOSS, OLD_CHAMPION = 11, 5  # TEAM_BOSS in road.h, BOSS_OLD_CHAMPION in run.h
TOLD = (0xFFFFFFFF,) * 4


def mates(*who: tuple[str, int]) -> tuple[tuple[int, int], ...]:
    return tuple((person_of(name), level) for name, level in who)


class Kept(Unlocks):
    """B151: what is written down, and when"""

    def mate_is(self, fight: BuildFight, who: str, level: int) -> None:
        fight.write(fight.unit_address(who) + 8, bytes([level]))

    def finish(self, fight: BuildFight) -> None:
        """Kesh brings down the last rival of the last bout"""
        fight.aim("kesh", fight.unit("kesh").at, "captain")
        fight.dice("hit")
        for _ in range(60):
            fight.press("A", 10)
            if fight.message == "FREE":
                return
        raise AssertionError("never free")

    def test_b151_a_lost_run(self) -> None:
        self.earlier(points=10, ended=3, won=1)
        fight = self.run_bout(4)
        self.mate_is(fight, "orsa", 6)
        lord = fight.unit("lord")
        fight.write(fight.unit_address("lord") + 8, b"\5")
        fight.write(fight.place("gRun") + 7, bytes([BEARER]))
        fight.write(fight.place("sNoble"), b"\1")
        fight.write(fight.unit_address("kesh") + 12, b"\5\0\0\0")
        kind = fight.read(fight.place("gRun") + 6, 1)[0]
        self.assertIsNone(kept(fight, 4))
        self.lose(fight)
        run = kept(fight, 4)
        assert run
        self.assertEqual((run.how, run.house, run.won, run.level), (LOST, BEARER, 4, 5))
        self.assertEqual(run.looks, 1, "a man")
        self.assertEqual((run.item, run.job), (lord.items[0][0], lord.job))
        self.assertEqual({person for person, _ in run.mates}, {person_of("orsa"), person_of("kesh")})
        self.assertEqual(dict(run.mates)[person_of("orsa")], 6)
        fell = {person for i, (person, _) in enumerate(run.mates) if run.fell >> i & 1}
        self.assertEqual(fell, {person_of("kesh")})
        fight.call("Road_StopAt", 0x0203FE00, 2, kind)
        stop = fight.read(0x0203FE00, 7)
        self.assertEqual((run.type, run.boss), (stop[1], stop[4]))

    def test_b151_a_won_run(self) -> None:
        self.earlier(points=10, runs=5)
        fight = self.run_bout(8)
        self.mate_is(fight, "orsa", 7)
        fight.write(fight.place("gSparedCount"), b"\2")
        fight.write(fight.place("sDead"), bytes([person_of("wick"), person_of("moth")]))
        self.finish(fight)
        run = kept(fight, 2)
        assert run
        self.assertEqual((run.how, run.won, run.spared, run.fell), (FREE, 9, 2, 0))
        self.assertEqual((run.dead, run.gone), (2, (person_of("wick"), person_of("moth"))))
        self.assertEqual(fight.known().ended, 2)

    def test_b151_a_run_given_up_at_the_title(self) -> None:
        self.earlier(points=10, ended=3)
        for won, there in ((2, True), (0, False)):
            with self.subTest(won=won):
                game = self.at("SHOP", won, house="WARLORD")
                wait_page(game)
                game.write(game.unit_address("orsa") + 8, b"\4")
                game.call("Run_Save")
                game.wait(30)
                game.power_cycle()
                game.leave_title("s")
                game.wait(30)
                run = kept(game, 4)
                self.assertEqual(run is not None, there)
                if run:
                    self.assertEqual((run.how, run.won, run.house), (GIVEN_UP, 2, WARLORD))
                    self.assertEqual(run.mates, mates(("orsa", 4), ("kesh", 1)))
                    self.assertEqual(run.item, SWORD_STEEL)

    def test_b151_once_and_after_switching_off(self) -> None:
        self.earlier(points=10, ended=3)
        fight = self.run_bout(1)
        self.lose(fight)
        before = kept(fight, 4)
        self.assertIsNotNone(before)
        self.leave_title(fight)
        self.assertEqual((kept(fight, 4), kept(fight, 5)), (before, None))
        fight.power_cycle()
        fight.leave_title("s")
        fight.wait(60)
        self.assertEqual((kept(fight, 4), kept(fight, 5)), (before, None))

    def test_b154_the_next_one_takes_the_place_of_the_oldest_and_leaves_the_rest(self) -> None:
        self.earlier(points=10, ended=MOST + 2)
        fight = self.run_bout(1)
        put(fight, *(Ended(n) for n in range(3, MOST + 3)))
        before = fight.read(PLACE - 64, 64)
        self.lose(fight)
        self.assertIsNone(kept(fight, 3))
        self.assertEqual(kept(fight, 4), Ended(4))
        self.assertEqual(kept(fight, MOST + 2), Ended(MOST + 2))
        self.assertIsNotNone(kept(fight, MOST + 3))
        self.assertEqual(fight.read(PLACE - 64, 64), before)
        fight.power_cycle()
        fight.leave_title("s")
        self.assertEqual(fight.known().ended, MOST + 3, "what earlier runs left is right behind it")

    def test_b154_a_new_run_doesnt_touch_it(self) -> None:
        """The original writes a save of its own as a run begins"""
        self.earlier(points=10, ended=MOST)
        game = Game()
        self.addCleanup(game.close)
        game.wait(TITLE)
        put(game, *(Ended(n) for n in range(1, MOST + 1)))
        before = game.read(PLACE, MOST * SIZE)
        game.start_run(1, "SHOP", 1)
        wait_page(game)
        game.power_cycle()
        game.leave_title()
        wait_page(game)
        self.assertTrue(game.read(PLACE, MOST * SIZE) == before)


class ThePage(unittest.TestCase):
    def menu(self, *runs: Ended, **more: Any) -> Opening:
        """On the hall's page, from the opening menu"""
        game = Opening()
        self.addCleanup(game.close)
        last = max((run.number for run in runs), default=0)
        game.record = Record(**{"points": 80, "ended": last, "told": TOLD, **more})
        game.wait(TITLE)
        put(game, *runs)
        game.open_menu()
        game.pick_row("Champions")
        self.assertIn("Hall of champions", wait_page(game).title)
        return game

    def listed(self, *runs: Ended, **more: Any) -> Opening:
        game = self.menu(*runs, **more)
        game.press("R", 10)
        wait_page(game)
        return game

    def test_b152_left_and_right_turn_it_and_b_goes_back(self) -> None:
        game = self.menu(Ended(1), hall=hall_of(VESPER))
        self.assertEqual(page(game).rows[0].split()[0], "Vesper")  # type: ignore[union-attr]
        for key in "RRLL":
            before = wait_page(game).rows
            game.press(key, 10)
            self.assertNotEqual(wait_page(game).rows, before)
        self.assertEqual(wait_page(game).rows[0].split()[0], "Vesper")
        game.press("R", 10)
        self.assertEqual(wait_page(game).rows[0].split()[0], "L")
        game.press("B", 20)
        self.assertEqual(game.wait_menu().row, "Champions")

    def test_b152_in_the_middle_of_a_run(self) -> None:
        test = Unlocks()
        test.earlier(points=80, ended=1, told=TOLD)
        self.addCleanup(test.doCleanups)
        game = test.at("SHOP", 1)
        wait_page(game)
        put(game, Ended(1, item=SWORD_STEEL))
        game.press("S", 20)
        pick(game, "Pasts")
        pick(game, "Hall of champions")
        wait_page(game, "Hall")
        game.press("L", 10)
        self.assertEqual(wait_page(game).rows[0].split()[0], "L")
        game.screenshot("runs_in_a_run")
        game.press("B", 20)
        self.assertEqual(wait_page(game).row, "Hall of champions")
        game.press("R", 10)
        self.assertEqual(wait_page(game).row, "Hall of champions", "no other page turns")

    def test_b152_the_top_has_all_wins_and_losses(self) -> None:
        game = self.listed(Ended(12), won=4)
        title = wait_page(game).title
        self.assertIn("All runs", title)
        self.assertIn("Hall of champions", title)
        self.assertEqual([word for word in title.split() if word.isdigit()], ["4", "8"])
        self.assertEqual(len(all_rows(game)), 1, "those from before there was a list")

    def test_b153_the_newest_first(self) -> None:
        game = self.listed(
            Ended(1, WARLORD, 2),
            Ended(2, BEASTMASTER, 9, FREE),
            Ended(3, BEARER, 0),
            Ended(4, CROWDPLEASER, 5, GIVEN_UP),
        )
        self.assertEqual(
            [row.split() for row in all_rows(game)],
            [
                ["L", "4", "Crowdpleaser", "5/9"],
                ["L", "3", "Bearer", "0/9"],
                ["W", "2", "Beastmaster", "9/9"],
                ["L", "1", "Warlord", "2/9"],
            ],
        )
        self.assertEqual(len(HOUSES), 5)

    def test_b153_blue_and_red(self) -> None:
        game = self.listed(Ended(1), Ended(2, how=FREE, won=9), won=1)
        game.wait(10)
        dots = shown(game, 0, 4)
        for row, strong in ((0, "blue"), (1, "red")):
            found = [dot for line in dots[24 + 16 * row : 40 + 16 * row] for dot in line[32:40] if dot >= 0]
            bright = max(found, key=lambda dot: max(dot & 31, dot >> 10) - min(dot & 31, dot >> 10))
            red, blue = bright & 31, bright >> 10
            self.assertGreater((blue - red) if strong == "blue" else (red - blue), 8, strong)

    def test_b151_what_is_said_about_a_run(self) -> None:
        team = mates(("orsa", 7), ("kesh", 6))
        dead = (person_of("wick"), person_of("moth"))
        fields: dict[str, Any] = {"level": 8, "item": SWORD_STEEL, "spared": 3, "mates": team}
        game = self.listed(
            Ended(1, won=8, type=BOSS, boss=OLD_CHAMPION, fell=2, dead=2, gone=dead, **fields),
            Ended(2, won=9, how=FREE, **fields),
            Ended(3, won=5, how=GIVEN_UP, type=1, **fields),
            Ended(4, won=0, type=1),
        )
        seen = {}
        for _ in range(4):
            now = wait_page(game)
            seen[now.row.split()[1]] = now
            self.assertEqual(too_long(game), [])
            game.screenshot(f"runs_{now.row.split()[1]}")
            game.press("D", 10)
        self.assertEqual([line.strip() for line in seen["1"].beside if line], ["Lv 8", "Steel Sword"])
        lines = [" ".join(line.split()) for line in seen["1"].about]
        self.assertEqual(lines, ["Orsa 7, Kesh 6", "Fell before: Wick, Moth", "Lost to: Old Champion Spared: 3"])
        lines = [" ".join(line.split()) for line in seen["2"].about]
        self.assertEqual(lines, ["Orsa 7, Kesh 6", "Nobody fell before.", "Walked free. Spared: 3"])
        self.assertIn("Given up", seen["3"].about[2])
        self.assertIn("alone", seen["4"].about[0])
        self.assertIn("Lost to: Long Reach", seen["4"].about[2])

    def test_b151_the_face_the_noble_had(self) -> None:
        """By its colors, as the screen has them"""
        lords = [(house, looks) for house in range(1, 5) for looks in (0, 1)]
        game = self.listed(*(Ended(n, house, looks=looks) for n, (house, looks) in enumerate(lords, 1)))
        for house, looks in reversed(lords):
            wait_page(game)
            game.wait(5)
            name = ("WARLORD", "BEASTMASTER", "BEARER", "CROWDPLEASER")[house - 1]
            face = constant(f"FACE_{name}_{('WOMAN', 'MAN')[looks]}")
            colors = game.u32(Fight.call(game, "GetPortraitData", face) + 8)  # type: ignore[arg-type]
            self.assertEqual(game.read(0x05000000 + 2 * 32 + 2, 30), game.read(colors + 2, 30), f"{name} {looks}")
            game.screenshot(f"runs_{name.lower()}_{looks}")
            game.press("D", 10)

    def test_b151_everything_fits(self) -> None:
        """The longest names, a full team, and more dead than there is room for"""
        people = ["sabra", "bramble", "berrin", "marrek", "dunmar", "needle", "vesper", "nettle"]
        ids = [person_of(name) for name in people]
        full = mates(*((name, 10) for name in people[:4]))
        many = tuple(ids[4:])
        runs = [
            Ended(990 + n, 1 + n % 4, 9, LOST, team, boss, 12, 10, item, 0, 1, full, 5, 8, many)
            for n, (team, boss, item) in enumerate(
                [(kind, 0, constant("ITEM_LANCE_HEAVYSPEAR")) for kind in range(1, BOSS)]
                + [(BOSS, boss, constant("ITEM_SWORD_ARMORSLAYER")) for boss in range(6)]
            )
        ]
        game = self.listed(*runs, won=300)
        for _ in runs:
            self.assertEqual(too_long(game), [], wait_page(game))
            game.press("D", 10)
        self.assertIn("+4", wait_page(game).about[1])
        game.screenshot("runs_full")

    def test_b152_an_empty_list_says_so(self) -> None:
        game = self.listed()
        self.assertEqual(len(all_rows(game)), 1)
        self.assertEqual(too_long(game), [])
        game.screenshot("runs_empty")

    def test_b153_two_hundred_and_twenty(self) -> None:
        game = self.listed(*(Ended(n, won=n % 9) for n in range(1, MOST + 30)))
        seen = wait_page(game)
        self.assertEqual((seen.count, seen.row.split()[1]), (MOST, str(MOST + 29)))
        game.press("U", 10)
        self.assertEqual(wait_page(game).row.split()[1], "30")

    def test_b154_a_damaged_one_hides_nobody_else(self) -> None:
        game = self.menu(Ended(1), Ended(2), Ended(3))
        game.write(PLACE + SIZE + 5, b"\7")
        game.press("R", 10)
        rows = all_rows(game)
        self.assertEqual([row.split()[0] for row in rows], ["L", "?", "L"])
        game.press("D", 10)
        self.assertEqual(too_long(game), [])

    def test_b154_what_the_original_left_there_is_no_run(self) -> None:
        for fill in (b"\xff", b"\0", b"\1"):
            game = self.menu(ended=5)
            for at in range(0, MOST * SIZE, SIZE):
                game.write(PLACE + at, fill * SIZE)
            game.press("R", 10)
            self.assertEqual(len(all_rows(game)), 1)
            self.assertNotIn(all_rows(game)[0].split()[0], ("W", "L"))

    def test_b152_the_hall_keeps_its_rows_beside_it(self) -> None:
        game = self.menu(hall=hall_of(VESPER, hero("orsa", "GENERAL", retired=1)))
        self.assertEqual(len(all_rows(game)), 2)
        self.assertEqual(too_long(game), [])
        game.screenshot("runs_hall")


if __name__ == "__main__":
    unittest.main()
