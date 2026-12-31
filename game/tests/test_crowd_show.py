"""How the crowd shows itself, in the real game: B101 to B104."""

import struct

import test_collector as collector
import test_twins as twins
from fighting import Fight
from resting import item
from test_classes import job
from test_crowd import Crowd
from test_crowdpleaser import Bar
from test_loot import IRON_LANCE, Loot
from test_weapons import Weapons

from game import names, symbol

BLUE_BEHIND, RED_BEHIND = {11, 12}, {9, 10}  # colors in pictures/crowd.txt
SKIN = {2, 3, 4, 5}
WHITE, EMPTY, FULL = 13, 15, {7, 8}
OURS = 11  # the set of colors on the map
ANIMATIONS_ON, ANIMATIONS_WITH_PICTURE = 0x20, 0x26  # an option of the game's, for each player
CLASS = 0x54  # bytes of a class
IN_BATTLE = 0x3148  # the meter's first tile in the battle screen's set
FIRST_BLOOD, LAST_BLOW = 1, 2  # DEMAND_ in road.h
SHAPES = {(0, 1): (2, 2), (0, 2): (4, 4), (1, 0): (2, 1), (1, 1): (4, 1), (1, 2): (4, 2), (2, 2): (2, 4)}
Dots = list[list[int]]


class Seen:
    """What is on the screen, from the figures the game draws and the memory they are drawn from"""

    def __init__(self, game) -> None:
        self.game = game
        self.sprites = [struct.unpack_from("<3H", game.read(0x07000000, 1024), i * 8) for i in range(128)]
        self.tiles = game.read(0x06010000, 0x8000)

    def dots(self, tile: int, wide: int, high: int) -> Dots:
        """Color numbers, in rows. Sizes in tiles"""
        rows = []
        for y in range(high * 8):
            row = []
            for x in range(wide * 8):
                two = self.tiles[(tile + y // 8 * 32 + x // 8) * 32 + y % 8 * 4 + x % 8 // 2]
                row.append(two >> 4 if x & 1 else two & 15)
            rows.append(row)
        return rows

    def find(self, name: str) -> tuple[int, int] | None:
        """Where one of our pictures is on the screen. A large one may be in two halves"""
        wanted = picture(self.game, name)
        for y, x, look in self.sprites:
            size = SHAPES.get((y >> 14, x >> 14))
            if y & 0x300 == 0x200 or size is None or size[0] * 8 < len(wanted[0]):
                continue
            there = self.dots(look & 0x3FF, *size)
            high = min(len(there), len(wanted))
            if all(there[i][: len(wanted[0])] == wanted[i] for i in range(high)):
                left, top = x & 0x1FF, y & 0xFF
                return (left - 512 if left > 255 else left, top - 256 if top > 200 else top)
        return None

    def meter(self) -> Dots | None:
        """The plate at the top, 48 dots wide, or 32 beside another"""
        parts: dict[int, Dots] = {}
        for y, x, look in self.sprites:
            left, size = x & 0x1FF, SHAPES.get((y >> 14, x >> 14))
            if y & 0x300 != 0x200 and y & 0xFF < 8 and size and size[1] == 2 and left in (96, 104, 128, 136):
                parts.setdefault(left, self.dots(look & 0x3FF, *size))
        for left, more in ((96, 128), (104, 136)):
            if left in parts and len(parts[left][0]) == 32:
                if more in parts:
                    return [a + b for a, b in zip(parts[left], parts[more], strict=True)]
                return parts[left]
        return None


def picture(game, name: str) -> Dots:
    where = names()["places"][f"gPicture_{name}"]
    wide, high = {"THUMB_UP": (4, 4), "THUMB_DOWN": (4, 4)}.get(name.removeprefix("MY_"), (2, 2))
    if name.startswith("PLUS"):
        wide, high = 3, 2
    data = game.read(where, wide * high * 32)
    return [
        [data[(y // 8 * wide + x // 8) * 32 + y % 8 * 4 + x % 8 // 2] >> 4 * (x & 1) & 15 for x in range(wide * 8)]
        for y in range(high * 8)
    ]


def thumb(meter: Dots) -> str:
    """Which way the thumb on the meter points. Its tip is narrow, and the other end is a fist."""
    top, bottom = (sum(dot in SKIN for dot in meter[y][3:15]) for y in (3, 12))
    behind = {meter[1][13], meter[1][14]}
    if top < bottom:
        assert behind <= BLUE_BEHIND, "a thumb up stands on blue"
        return "up"
    assert behind <= RED_BEHIND, "a thumb down stands on red"
    return "down"


def steps(meter: Dots) -> int:
    """How many steps of the bar are full"""
    row = meter[12][17:47]
    return sum(row[3 * i] in FULL for i in range(10))


class Meter(Crowd):
    def test_b101_the_bar_the_thumb_and_the_line_go_with_the_roar(self) -> None:
        game = self.begin()
        for roar in range(11):
            self.roar = roar
            game.wait(20)
            meter = Seen(game).meter()
            assert meter is not None
            self.assertEqual((steps(meter), thumb(meter)), (roar, "up" if roar >= 5 else "down"))
            self.assertEqual([x for x in range(17, 47) if meter[12][x] == WHITE], [31], "after the fifth step")
            game.screenshot(f"show_meter_{roar}")

    def test_b101_it_has_colors_of_its_own_after_other_screens(self) -> None:
        game = self.begin()
        ours = game.read(names()["places"]["gColors_crowd"], 32)[2:]
        game.point(*game.unit("lord").at)
        for key in ("r", "B"):  # the page with their numbers, and back
            game.press(key, 60)
        self.assertEqual(game.read(0x05000200 + OURS * 32, 32)[2:], ours)


class Heart(Bar):
    def test_b101_a_heart_for_the_crowdpleaser(self) -> None:
        game = self.bout()
        for roar, name in ((8, "HEART"), (4, "HEART"), (3, "HEART_LOW")):
            self.set_bar(roar)
            game.wait(20)
            meter = Seen(game).meter()
            assert meter is not None
            self.assertEqual([row[:16] for row in meter], picture(game, name))
            self.assertEqual((steps(meter), meter[12].index(WHITE)), (roar, 25))
            game.screenshot(f"show_heart_{roar}")


class Verdict(Crowd):
    def judged(self, roar: int, at: tuple[int, int]) -> Seen:
        """Kesh falls there on the rivals' turn. What is on the screen while the crowd speaks"""
        game = self.duel("kesh", {"orsa"})
        game.stand("kesh", at)
        game.stand("captain", (at[0] + 1, at[1]))
        game.set("kesh", health=1)
        self.roar = roar
        game.point(8, 8)
        game.press("A", 40)
        game.choose("End")
        for _ in range(60):
            if game.side == 0x80:
                break
            game.press("A", 4)
        game.dice("hit")
        for _ in range(400):
            if game.find_proc("ProcScr_Popup"):
                break
            game.wait(4)
        game.wait(40)
        game.screenshot(f"show_verdict_{roar}_{at[0]}_{at[1]}")
        return Seen(game)

    def test_b102_the_crowds_thumb_is_above_its_words(self) -> None:
        for roar, name, other in ((5, "THUMB_UP", "THUMB_DOWN"), (4, "THUMB_DOWN", "THUMB_UP")):
            with self.subTest(name):
                seen = self.judged(roar, (3, 6))
                self.assertIsNotNone(seen.find(name))
                self.assertIsNone(seen.find(other))

    def test_b102_nobody_is_covered(self) -> None:
        for at in ((3, 6), (6, 4), (6, 2), (6, 8)):
            with self.subTest(at):
                seen = self.judged(5, at)
                where = seen.find("THUMB_UP")
                assert where is not None
                words = [self.game.read(symbol(f"gBG{layer}TilemapBuffer"), 0x800) for layer in (0, 1)]
                for x, y in (u.at for u in self.game.units() if u.alive and not u.state & 0x9):
                    boxed = any(
                        struct.unpack_from("<H", layer, 2 * ((2 * y + down) * 32 + 2 * x + across))[0]
                        for layer in words
                        for down in (0, 1)
                        for across in (0, 1)
                    )
                    self.assertFalse(boxed, f"the words lie over {x}, {y}")
                    apart = abs(where[0] + 16 - 16 * x - 8) >= 24 or abs(where[1] + 16 - 16 * y - 8) >= 24
                    self.assertTrue(apart, f"the thumb lies over {x}, {y}")

    def test_b102_the_thumb_goes_when_the_words_go(self) -> None:
        self.judged(5, (3, 6))
        self.game.wait_for_turn()
        self.assertIsNone(Seen(self.game).find("THUMB_UP"))


class Kneeling(Loot):
    def kneel(self, at: tuple[int, int] = (5, 5)) -> Seen:
        self.only("lord", "captain", "rival")
        self.game.stand("captain", at)
        self.game.set("captain", health=1, speed=0)
        self.game.aim("lord", (at[0] - 1, at[1]), "captain")
        self.game.dice("hit")
        self.game.press("A", 30)
        for _ in range(60):
            if self.game.find_proc("sProc_Menu"):
                break
            self.game.wait(5)
        self.game.wait(20)
        return Seen(self.game)

    def test_b103_the_captain_kneels_where_they_fell(self) -> None:
        seen = self.kneel()
        self.game.screenshot("show_kneel_finish")
        self.assertEqual(seen.find("KNEELING"), (5 * 16, 5 * 16))
        self.game.choose("Spare them")
        self.game.settle()
        self.assertIsNone(Seen(self.game).find("KNEELING"))

    def test_b103_your_thumb_turns_with_the_choice(self) -> None:
        seen = self.kneel()
        self.assertIsNotNone(seen.find("MY_THUMB_DOWN"))
        self.game.press("D", 20)
        self.game.screenshot("show_kneel_spare")
        seen = Seen(self.game)
        self.assertIsNotNone(seen.find("MY_THUMB_UP"))
        self.assertIsNone(seen.find("MY_THUMB_DOWN"))
        self.game.press("U", 20)
        self.assertIsNotNone(Seen(self.game).find("MY_THUMB_DOWN"))
        self.game.choose("Finish them")
        self.game.settle()
        self.assertIsNone(Seen(self.game).find("MY_THUMB_DOWN"))


class Watched:
    game: Fight
    backdrops: list[bytes]  # what lies behind the fighters: the last before the meter, and then with it
    was_battle_screen = False
    dropped_in = 0  # frames with the meter on the battle screen

    def see_battle(self, *dice: str) -> list[tuple[int, int]]:
        """Fight it out on the battle screen, and say what it showed: how much was earned and the steps of the bar, for
        every fourth frame"""
        game = self.game
        shown = []
        self.dropped_in = 0
        self.backdrops = [b""]
        game.dice(*dice)
        game.press("A", 0)
        for i in range(400):
            game.wait(4)
            seen = Seen(game)
            backdrop = game.read(symbol("gBG3TilemapBuffer"), 0x800)
            if any(look == IN_BATTLE for _, _, look in seen.sprites):
                self.dropped_in += 1
                self.backdrops.append(backdrop)
            elif not self.dropped_in:
                self.backdrops = [backdrop]
            self.was_battle_screen |= game.find_proc("gProc_ekrBattle") != 0
            if game.find_proc("gProc_ekrBattle") and (meter := seen.meter()):
                for n in range(1, 10):
                    if seen.find(f"PLUS_{n}"):
                        shown.append((n, steps(meter)))
                        if len(shown) == 5:
                            game.screenshot(f"show_battle_{n}")
            elif game.find_proc("gProc_ekrBattle"):
                continue  # asking whose turn it is presses buttons, which takes frames
            elif i > 20 and i % 10 == 0 and (game.is_our_turn() or game.find_proc("sProc_Menu")):
                break
        return shown


class Battle(Watched, Crowd):
    def fight(self, roar: int = 3, health: int = 40, **more: int) -> None:
        self.duel(animations=True)
        self.game.set("captain", health=health, **more)
        self.roar = roar
        self.game.aim("lord", (3, 6), "captain")

    def test_b104_what_was_earned_shows_and_is_what_was_counted(self) -> None:
        for name, roar, health, dice, earned in (
            ("a critical", 3, 40, ("crit", "miss"), 1),
            ("a down", 4, 1, ("hit",), 1),
            ("both", 3, 1, ("crit",), 2),
            ("only what fits", 9, 1, ("crit",), 1),
        ):
            with self.subTest(name):
                self.fight(roar, health)
                shown = self.see_battle(*dice)
                self.assertEqual(set(shown), {(earned, roar + earned)})
                self.assertEqual(self.roar, roar + earned)
                self.assertTrue(8 <= len(shown) <= 24, f"about a second, not {len(shown) * 4} frames")

    def test_b104_nothing_shows_when_nothing_was_earned(self) -> None:
        for name, roar, dice in (("a plain hit", 3, ("hit", "miss")), ("full", 10, ("crit", "miss"))):
            with self.subTest(name):
                self.fight(roar)
                self.assertEqual((self.see_battle(*dice), self.dropped_in), ([], 0))
                self.assertEqual(self.roar, roar)

    def test_b104_a_demand_met_by_the_fall_is_in_it(self) -> None:
        self.fight(3, 1)
        self.game.write(self.game.place("gDemand"), bytes([FIRST_BLOOD, 0]))
        shown = self.see_battle("hit")
        self.assertEqual(set(shown), {(3, 6)})
        self.assertEqual(self.roar, 6)

    def test_b104_the_fight_leaves_the_same_behind(self) -> None:
        """What the exchange did is only done once, though it is now counted while the battle screen is up."""
        left = []
        for animations in (False, True):
            game = self.duel(animations=animations)
            game.set("captain", health=40)
            game.aim("lord", (3, 6), "captain")
            game.strike("hit", "hit")
            left.append([(u.health, u.max_health, u.stats, u.items) for u in game.units() if u.alive])
        self.assertEqual(*left)


class LastTwin(Watched, twins.Hall):
    def test_b104_the_nobles_last_blow_on_the_second_twin(self) -> None:
        self.fell("castor")
        self.game.settle()
        self.game.write(symbol("gPlaySt") + 0x42, bytes([ANIMATIONS_ON]))
        for who, boss in (("pol", False), ("castor", False)):
            self.game.is_captain(who, boss)
        self.game.write(self.game.place("gDemand"), bytes([LAST_BLOW, 0]))
        self.game.write(self.game.place("gCrowd"), b"\3")
        x, y = self.game.unit("pol").at
        self.game.set("pol", health=1)
        self.game.write(self.game.unit_address("lord") + 12, bytes(4))
        self.game.stand("lord", (x - 1, y))
        self.game.aim("lord", (x - 1, y), "pol")
        shown = self.see_battle("hit")
        self.assertEqual(set(shown), {(self.roar - 3, self.roar)})
        self.assertGreaterEqual(self.roar, 6, "one for the down, two for the demand")


class Backdrop(Watched, collector.Hall):
    def test_b104_what_a_blow_knocks_loose_waits_for_the_map(self) -> None:
        """The strike changes the map, and the fight has a picture of its own behind it"""
        self.game.close()
        self.game = self.begin("collector", animations=True)
        self.game.write(symbol("gPlaySt") + 0x42, bytes([ANIMATIONS_WITH_PICTURE]))
        self.alone()
        self.show(IRON_LANCE)
        self.game.stand("collector", (5, 5))
        self.game.stand("lord", (4, 5))
        self.game.set("lord", health=40, max_health=40)
        self.game.aim("lord", (4, 5), "collector")
        self.assertTrue(self.see_battle("crit", "miss"))
        self.game.screenshot("show_battle_backdrop")
        self.assertEqual(self.cases()[0], 0)
        self.assertEqual(len(set(self.backdrops)), 1)


class AllRoar(Watched, Weapons):
    def test_b104_nothing_shows_when_the_blow_took_all_the_roar(self) -> None:
        self.game = game = self.duel(item("LIGHT_IVALDI"), rival={"health": 1})
        game.write(symbol("gPlaySt") + 0x42, bytes([ANIMATIONS_ON]))
        there = symbol("gClassData") + (job("BISHOP") - 1) * CLASS
        game.write(game.unit_address("rival") + 4, game.read(game.unit_address("kesh") + 4, 4))  # who can hold a sword
        game.write(game.unit_address("kesh") + 4, struct.pack("<I", there))
        game.write(game.place("gCrowd"), b"\6")
        game.walk("kesh", 3, 7)
        game.choose("All roar")
        game.press("A", 30)
        self.assertEqual((self.see_battle("hit"), self.dropped_in), ([], 0))
        self.assertEqual(self.roar(game), 0)
        self.assertTrue(self.was_battle_screen)


class MeterOnTop(Loot):
    def test_b7_the_roar_is_drawn_over_whoever_stands_there(self) -> None:
        self.only("lord", "captain")
        self.game.stand("lord", (1, 1))
        self.game.wait(20)
        sprites = [struct.unpack_from("<3H", self.game.read(0x07000000, 1024), i * 8) for i in range(128)]
        shown = [(x & 0x1FF, y & 0xFF, look >> 10 & 3) for y, x, look in sprites if y & 0x300 != 0x200]
        self.assertTrue([layer for x, y, layer in shown if 100 <= x < 120 and y < 16 and layer == 1])
        self.game.screenshot("fixes4_roar_on_top")
