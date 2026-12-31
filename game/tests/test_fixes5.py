"""What the last playtest of version 1 found (docs/playtests/version-1.md), in the real game.
B3, B6, B8, B12, B28, B33, B36, B40, B48, B53, B55, B63, B77, B80, B94 and B97."""

import struct
import unittest
from unittest import mock

import keeping
from building import BuildFight
from fighting import Fight
from resting import Rest, hold, item, page, pick, too_long, wait_page, wait_past
from saving import Record, bits
from test_favorite import Stage
from test_hall import Winners
from test_loot import IRON_LANCE, STEEL_AXE, STEEL_SWORD, Loot
from test_packs import MIXED, NAMES, Offers
from test_teams import InTheBout

from game import TITLE, Game, constant, names, symbol

BARS = 6  # in struct TeamHere, teams.c
TOLD = 6  # in struct Thrown, loot.h
BEAST = constant("PID_RIVAL_BEAST")  # has no portrait. That of the class is used


def sprites(game: Game) -> list[tuple[int, int, int, int, int]]:
    """Everything drawn as a figure of its own, the frontmost first: left, top, tile, layer, colors"""
    found = [struct.unpack_from("<3H", game.read(0x07000000, 1024), i * 8) for i in range(128)]
    return [
        (x & 0x1FF, y & 0xFF, look & 0x3FF, look >> 10 & 3, look >> 12) for y, x, look in found if y & 0x300 != 0x200
    ]


PLATES = ((0x148, 11), (0x5E, 0))  # the first tile, and the set of colors


def plates(game: Game) -> list[tuple[int, int, int, int, int]]:
    """The roar, and the Favorite's"""
    return [one for one in sprites(game) if one[0] in (104, 136) and one[1] < 4 and (one[2], one[4]) in PLATES]


def covered(game: Game, at: tuple[int, int]) -> bool:
    """Whether a box of the game's lies over this tile of the map"""
    tiles = [game.read(symbol(f"gBG{layer}TilemapBuffer"), 0x800) for layer in (0, 1)]
    x, y = at
    places = [(2 * y + down) * 32 + 2 * x + across for down in (0, 1) for across in (0, 1)]
    return any(struct.unpack_from("<H", layer, 2 * place)[0] for layer in tiles for place in places)


def messages(game: Game, frames: int) -> set[str]:
    """Every message that is looked up in that time"""
    said = set()
    for _ in range(frames // 3):
        said.add(game.message)
        game.wait(3)
    return said


class Kneeling(Loot):
    def kneel(self, at: tuple[int, int]) -> None:
        self.only("lord", "captain", "rival", "orsa", "kesh")
        self.hold("rival")
        self.game.stand("captain", at)
        self.game.set("captain", health=1, speed=0)
        self.game.stand("lord", (at[0] - 1, at[1]))
        self.game.aim("lord", (at[0] - 1, at[1]), "captain")
        self.game.dice("hit")
        self.game.press("A", 30)
        for _ in range(60):
            if self.game.find_proc("sProc_Menu"):
                break
            self.game.wait(5)
        self.game.wait(10)
        self.assertEqual(self.game.menu(), ["Finish them", "Spare them"])

    def test_b12_the_captain_is_seen_while_the_crowd_waits(self) -> None:
        for at in ((5, 5), (7, 4), (3, 7), (10, 3)):
            with self.subTest(at):
                self.begin()
                self.kneel(at)
                there = [
                    one
                    for one in sprites(self.game)
                    if abs(one[0] - at[0] * 16) <= 8 and at[1] * 16 - one[1] in (0, 16)
                ]
                self.assertTrue(there, "nobody is drawn there")
                self.assertFalse(covered(self.game, at), "under the menu")
                self.assertFalse(covered(self.game, self.game.unit("lord").at), "who struck is under the menu")
                self.game.screenshot(f"fixes5_kneels_{at[0]}_{at[1]}")
                self.game.choose("Finish them")
                self.game.settle()
                self.assertEqual([one for one in sprites(self.game) if one in there and one[4] == 13], [])

    def test_b40_the_question_covers_nobody_if_there_is_room(self) -> None:
        self.only("lord", "captain", "orsa", "kesh")
        for who, at in (("lord", (6, 4)), ("orsa", (7, 5)), ("kesh", (8, 4)), ("captain", (9, 5))):
            self.game.stand(who, at)
        self.game.point(1, 8)
        self.game.press("A", 40)
        self.game.choose("Suspend")
        self.game.wait(60)
        box = [one for one in sprites(self.game) if one[3] == 0 and one[1] < 150 and 24 < one[0] < 216]
        self.game.screenshot("fixes5_suspend")
        self.assertTrue(box)
        self.assertEqual([one for one in box if 56 <= one[1] < 96], [])


class Gift(Loot):
    def blow(self, last: bool) -> tuple[bool, bool]:
        """The noble's kill brings the roar to eight, and it is the last blow or it isn't. Whether the bout is won
        after it, and whether anyone was told of a gift."""
        self.begin()
        self.only("lord", "rival", *(() if last else ("rival_brute",)))
        self.hold("rival")
        self.roar = 7
        self.game.stand("rival", (5, 5))
        self.game.set("rival", health=1, speed=0)
        self.game.aim("lord", (4, 5), "rival")
        self.game.dice("crit")
        self.game.press("A", 5)
        won = told = False
        for _ in range(150):
            won |= self.game.message == "BOUT_WON"
            told |= bool(self.thrown()) and self.game.read(self.game.place("gThrown") + TOLD, 1) == b"\1"
            self.game.wait(2)
        self.assertEqual(self.roar, 8)
        return won, told

    def test_b8_a_gift_for_the_last_blow_is_not_announced(self) -> None:
        self.assertEqual(self.blow(last=True), (True, False))
        self.assertEqual(self.thrown(), [])

    def test_b8_any_other_gift_still_is(self) -> None:
        self.assertEqual(self.blow(last=False), (False, True))
        self.assertEqual(len(self.thrown()), 1)


class RedLine(unittest.TestCase):
    def test_b28_the_words_beside_the_red_ones_keep_their_colors(self) -> None:
        game = Rest.at("SHOP", won=2, seed=1)
        self.addCleanup(game.close)
        wait_page(game)
        for who in ("lord", "orsa", "kesh"):
            hold(game, who, (STEEL_SWORD, 20), (STEEL_AXE, 20))
        game.write(game.place("gRun") + 14, bytes([STEEL_SWORD, 20] * 4))
        game.write(game.place("gRun") + 12, b"\x63\0")
        pick(game, "Buy")
        wait_page(game, "Buy")
        pick(game, "Steel Axe")
        wait_page(game, "Who takes it")
        pick(game, "Orsa")
        seen = wait_page(game, "room")
        self.assertIn("Rack is full. It is lost!", seen.about[1])
        self.assertIn("Uses", seen.about[1])
        game.wait(20)
        game.screenshot("fixes5_red_line")
        usual, red = (struct.unpack("<16H", game.read(0x05000000 + place * 32, 32)) for place in (0, 8))
        self.assertEqual(red[1:13], usual[1:13])
        self.assertNotEqual(red[13:], usual[13:])


class Portrait(keeping.BeastFight):
    def test_b63_a_beast_has_no_broken_face_beside_its_claws(self) -> None:
        for kind in ("Hound", "Spider", "Dead one", "Bones", "Eye", "Winged", "Horned"):
            with self.subTest(kind):
                game = self.begin(wick=(3, 4), rival=(4, 4))
                self.beast("wick", kind)
                game.walk("wick", 3, 4)
                game.write(game.unit_address("wick"), struct.pack("<I", symbol("gCharacterData") + (BEAST - 1) * 52))
                game.choose("Attack")
                game.wait(30)
                game.screenshot(f"fixes5_claws_{kind[:4]}")
                face = game.u32(symbol("gFaces"))
                self.assertTrue(face, "the game closes one when the window goes")
                self.assertTrue(game.u32(face + 0x30) & 1 << 14, "it is drawn")
                self.assertEqual([s for s in sprites(game) if s[2] >= 0x300 and s[2] < 0x380 and s[1] < 160], [])
                game.press("B", 20)
                self.assertIn("Attack", game.menu())
                game.close()

    def test_people_keep_their_faces(self) -> None:
        game = self.begin(wick=(3, 4), rival=(4, 4))
        game.walk("wick", 3, 4)
        game.choose("Attack")
        game.wait(30)
        self.assertFalse(game.u32(game.u32(symbol("gFaces")) + 0x30) & 1 << 14)


class BigStage(Stage):
    def test_b77_their_roar_is_not_drawn_into_a_face(self) -> None:
        for command in ("Attack", "Item"):
            for at, next_to in (((12, 5), (13, 5)), ((3, 5), (2, 5))):
                with self.subTest(command=command, at=at):
                    game = self.begin("orsa", "lord", "favorite")
                    game.stand("orsa", at)
                    game.stand("favorite", next_to)
                    game.walk("orsa", *at)
                    self.assertTrue(plates(game))
                    game.choose(command)
                    game.wait(30)
                    game.screenshot(f"fixes5_{command}_{at[0]}")
                    self.assertEqual(plates(game), [])
                    game.close()

    def test_b77_their_roar_never_goes_where_faces_are_kept(self) -> None:
        game = self.begin("orsa", "lord", "favorite")
        game.stand("orsa", (6, 6))
        game.wait(20)
        self.assertTrue(all(tile < 0x200 for _, _, tile, _, _ in plates(game)))
        self.assertEqual({x for x, *_ in plates(game)}, {104, 136})

    def test_b6_nobody_on_the_top_row_covers_the_roar(self) -> None:
        for x in (6, 7, 8, 9):
            with self.subTest(x):
                game = self.begin("orsa", "lord", "favorite")
                game.stand("orsa", (x, 1))
                game.point(x, 1)
                game.wait(20)
                self.see_plates(f"hover_{x}")
                game.press("A", 40)
                self.see_plates(f"picked_{x}")
                game.press("A", 40)
                self.see_plates(f"menu_{x}")
                game.close()

    def see_plates(self, name: str) -> None:
        """Nothing in front of either, and nothing see-through on them: on the real screen that lets others shine
        through."""
        game = self.game
        game.screenshot(f"fixes5_top_{name}")
        drawn = sprites(game)
        for left, wide in ((104, 32), (136, 16)):
            mine = min(
                (layer, i) for i, (x, y, tile, layer, _) in enumerate(drawn) if x == left and y < 4 and tile >= 0x18
            )
            for i, (x, y, tile, layer, colors) in enumerate(drawn):
                if (layer, i) < mine and y < 16 and left - 8 < x < left + wide and (x, y) != (left, drawn[mine[1]][1]):
                    self.fail(f"{(x, y, hex(tile), layer, colors)} is in front of the one at {left}")

    def test_b80_the_favorites_whole_name_is_in_the_forecast(self) -> None:
        game = self.begin("orsa", "lord", "favorite")
        for who, name in (("favorite", b"Favorite"), ("orsa", b"Orsa")):
            words = game.call("Forecast_NameOf", game.unit_address(who))
            self.assertEqual(game.read(words, 10).split(b"\0")[0], name)
        game.stand("orsa", (12, 5))
        game.stand("favorite", (13, 5))
        game.aim("orsa", (12, 5), "favorite")
        game.screenshot("fixes5_favorites_name")


class Forecast(Loot):
    def look(self, theirs: int, weapon: int, **more: int) -> set[str]:
        self.begin()
        self.only("lord", "captain", "rival")
        self.game.stand("captain", (12, 3))
        self.game.stand("rival", (5, 5))
        self.game.carry("rival", weapon)
        self.game.set("lord", speed=8)
        self.game.set("rival", speed=theirs, **more)
        self.game.aim("lord", (4, 5), "rival")
        return messages(self.game, 210)

    def test_b80_the_forecast_says_who_strikes_twice_on_their_turn(self) -> None:
        iron, brave = IRON_LANCE, item("LANCE_BRAVE")
        for speed, weapon, line in ((20, iron, "2"), (8, iron, ""), (8, brave, "2"), (20, brave, "4")):
            with self.subTest(speed=speed, weapon=weapon):
                said = {one for one in self.look(speed, weapon) if one.startswith("THEIR_TURN")}
                self.game.screenshot(f"fixes5_their_turn_{speed}_{weapon}")
                self.assertEqual(said, {f"THEIR_TURN_{line}"} if line else set())

    def test_b80_and_so_they_do(self) -> None:
        self.look(20, IRON_LANCE, power=5, skill=31)
        self.game.press("B", 20)
        self.game.press("B", 20)
        self.game.press("B", 20)
        self.game.press("B", 20)
        self.game.set("lord", health=50, max_health=50, defense=0)
        self.game.stand("lord", (4, 5))
        _, theirs = self.game.aim("lord", (4, 5), "rival")
        for _ in range(4):
            self.game.press("B", 20)
        self.game.pass_turn("hit", "miss", "hit")
        self.assertEqual(self.game.unit("lord").health, 50 - 2 * theirs.damage)


class Giant(InTheBout):
    def letters(self) -> int:
        """In how many columns of dots of the box, top left, the name has any"""
        game = self.game
        columns = set()
        for x in range(5, 12):
            for y in (1, 2):
                at = symbol("gBG0TilemapBuffer") + 2 * (y * 32 + x)
                tile = int.from_bytes(game.read(at, 2), "little") & 0x3FF
                dots = game.read(0x06000000 + tile * 32, 32)
                columns |= {x * 8 + i for i in range(8) for row in range(8) if dots[row * 4 + i // 2] >> i % 2 * 4 & 15}
        return len(columns)

    def test_b55_the_giants_bars_are_announced_and_shown(self) -> None:
        game = self.fight("GIANT")
        giant = game.unit("captain")
        game.point(*giant.at)
        game.wait(40)
        game.screenshot("fixes5_giant_box")
        three = self.letters()
        game.write(game.place("sTeam") + BARS, b"\0")
        game.point(8, 5)
        game.wait(40)
        game.point(*giant.at)
        game.wait(40)
        self.assertGreater(three, self.letters() + 4, "Enzo x3 against Enzo")
        game.write(game.place("sTeam") + BARS, b"\2")
        x, y = game.unit("orsa").at
        spot = next(
            s
            for s in ((x + 1, y), (x, y + 1), (x - 1, y))
            if game.terrain(*s) == game.terrain(x, y) and s not in {u.at for u in game.units()}
        )
        game.stand("captain", spot)
        game.aim("orsa", (x, y), "captain")
        said = messages(game, 300)
        game.screenshot("fixes5_giant_forecast")
        self.assertIn("BARS_LEFT_2", said)

    def test_b55_the_first_turn_begins_with_it(self) -> None:
        seed, bout, place, _ = self.find("GIANT", 1)
        self.game.close()
        self.game = game = Fight()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.start_run(seed, "READY", bout - 1, place)
        for _ in range(1500):
            if game.message == "GIANT_BEGINS":
                break
            game.press("A", 1) if game.find_proc("sProc_Menu") else game.wait(2)
        self.assertEqual((game.message, game.turn), ("GIANT_BEGINS", 1))
        game.wait(20)
        game.screenshot("fixes5_giant_begins")
        game.wait_for_turn()


class GiantOnTheRoad(InTheBout):
    def test_b3_the_road_says_three_bars(self) -> None:
        seed, bout, place, _ = self.find("GIANT", 1)
        self.game.close()
        self.game = game = Fight()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.start_run(seed, "ROAD", bout - 1)
        for key in "RRRDDDLLLUUURDRDLDLURURD":
            game.wait(20)
            if game.read(game.place("gRoadMap"), 1)[0] == place:
                break
            game.press(key, 10)
        self.assertEqual(game.read(game.place("gRoadMap"), 1)[0], place)
        game.screenshot("fixes5_giant_road")
        wanted = names()["messages"]["ROAD_GIANT"].to_bytes(2, "little")
        self.assertIn(wanted, game.read(game.place("gRoadMap"), 240))


class FirstMinutes(unittest.TestCase):
    def first(self, record: Record) -> Fight:
        with mock.patch.object(Game, "record", record):
            game = Fight()
            self.addCleanup(game.close)
            game.wait(TITLE)
            game.start_run(1)
        return game

    def test_b36_five_lines_before_the_very_first_run(self) -> None:
        game = self.first(Record())
        seen = wait_page(game, "Before you begin")
        self.assertEqual(len(seen.rows), 5)
        for words in ("Gladiator", "beat", "roar", "Guide", "Options"):
            self.assertIn(words, " ".join(seen.rows))
        self.assertEqual(too_long(game), [])
        game.screenshot("fixes5_before_you_begin")
        game.press("A", 6)
        wait_page(game, "house")

    def test_b36_and_never_again(self) -> None:
        seen = wait_page(self.first(Record(runs=1)))
        self.assertNotIn("Before", seen.title)

    def test_b36_a_hasty_press_does_not_close_it(self) -> None:
        game = self.first(Record())
        for _ in range(60):
            if game.find_proc("sProc_Page"):
                break
            game.wait(2)
        for _ in range(6):
            game.press("A", 4)
        self.assertIn("Before", wait_page(game).title)

    def test_the_guide_and_the_options_are_where_it_says(self) -> None:
        with Fight.start("first") as game:
            game.point(*game._empty_spot())
            game.press("A", 40)
            shown = [row.strip() for row in game.menu()]
        self.assertIn("Guide", shown)
        self.assertIn("Options", shown)


class AskedAgain(unittest.TestCase):
    def begin(self, **more: int) -> Rest:
        record = Record(done=bits(("FREEDOM",)), ended=1, won=1, runs=1, told=(0xFFFFFFFF,) * 4)
        with mock.patch.object(Game, "record", record):
            game = Rest()
            self.addCleanup(game.close)
            game.wait(TITLE)
            game.start_run(1, "CHANT", 0)
        return game

    def chants(self, game: Game) -> int:
        return game.read(game.place("gChants"), 1)[0]

    def test_b94_one_press_picks_no_chant(self) -> None:
        game = self.begin()
        first = wait_page(game, "Your first Chant")
        game.press("D", 6)
        second = wait_page(game).row
        about = wait_page(game).about
        game.press("A", 6)
        seen = wait_page(game, "Sure?")
        self.assertEqual(seen.about, about)
        self.assertEqual(too_long(game), [])
        game.screenshot("fixes5_sure")
        self.assertEqual(self.chants(game), 0)
        pick(game, "No")
        seen = wait_page(game, "Your first Chant")
        self.assertEqual((seen.rows, seen.row), (first.rows, second))
        game.press("A", 6)
        wait_page(game, "Sure?")
        game.press("B", 6)
        wait_page(game, "Your first Chant")
        self.assertEqual(self.chants(game), 0)
        game.press("A", 6)
        wait_page(game, "Sure?")
        pick(game, "Yes")
        wait_past(game, "CHANT")
        self.assertNotEqual(self.chants(game), 0)

    def test_b48_one_press_picks_no_quarters(self) -> None:
        game = self.begin()
        for title in ("Your first Chant", "Sure?"):
            wait_page(game, title)
            game.press("A", 6)
        wait_page(game, "quarters")
        pick(game, "Infirmary")
        wait_page(game, "Sure?")
        self.assertEqual(game.read(game.place("gQuarters"), 1), b"\0")
        game.screenshot("fixes5_sure_quarters")
        pick(game, "No")
        self.assertIn("Infirmary", wait_page(game, "quarters").row)
        game.press("A", 6)
        pick(game, "Yes")
        wait_past(game, "QUARTERS")
        self.assertEqual(game.read(game.place("gQuarters"), 1), b"\3")


class NothingTwice(unittest.TestCase):
    def test_b94_the_first_chants_are_never_the_same_one_twice(self) -> None:
        for house in ("WARLORD", "CROWDPLEASER"):
            for seed in range(1, 9):
                with self.subTest(house=house, seed=seed), Rest() as game:
                    game.wait(TITLE)
                    game.start_run(seed, "CHANT", 0, house=house)
                    rows = wait_page(game).rows
                    self.assertEqual((len(rows), len(set(rows))), (3, 3))

    def test_b97_odds_and_ends_are_two_weapons(self) -> None:
        """And never the same one twice, also for people who can only use light magic"""
        game = Offers()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.start_run(1, "REWARD", 3)
        wait_page(game)
        for who in ("lord", "orsa", "kesh"):
            game.write(game.unit_address(who) + 0x28, bytes([0, 0, 0, 0, 0, 0, 1, 0]))
        found = [pack.things for seed in range(1, 30) for pack in game.roll(seed, 3) if pack.name == NAMES[MIXED]]
        self.assertGreater(len(found), 5)
        for things in found:
            self.assertEqual(len({thing for thing, _ in things}), 2, things)

    def test_b53_the_shop_never_has_the_same_weapon_twice(self) -> None:
        """Even for people who can only use swords, and those only badly"""
        game = BuildFight()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.start_run(1, "REST", 8)
        wait_page(game)
        for who in ("lord", "orsa", "kesh"):
            game.write(game.unit_address(who) + 0x28, bytes([1, 0, 0, 0, 0, 0, 0, 0]))
        scratch = 0x0203FE00
        for seed in range(1, 9):
            game.write(game.place("gRun"), struct.pack("<I", seed))
            game.call("Rest_Dice", 6, 0)
            game.write(scratch, bytes(32))
            found = []
            for i in range(12):
                one = game.call("Gear_RollStock", 1, scratch, i) & 0xFFFF
                game.write(scratch + 2 * i, struct.pack("<H", one))
                found.append(one & 0xFF)
            weapons = [one for one in found if one]
            self.assertTrue(weapons)
            self.assertEqual(len(set(weapons)), len(weapons), weapons)
        game.write(scratch, bytes(32))


class LastPage(Winners):
    def test_b33_a_hasty_press_does_not_close_what_became_of_everyone(self) -> None:
        fight = self.last_bout()
        self.finish(fight)
        for _ in range(60):
            if fight.find_proc("sProc_Page"):
                break
            fight.press("A", 4)
        for _ in range(6):  # on black, while it fades in, and just after
            fight.press("A", 4)
        self.assertIn("free", wait_page(fight).title)
        fight.press("A", 20)
        seen = page(fight)
        self.assertFalse(seen and "free" in seen.title)


del InTheBout, Stage, Loot, Winners


if __name__ == "__main__":
    unittest.main()
