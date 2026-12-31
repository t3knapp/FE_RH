"""What the playtest of the first circuit found (docs/playtests/wave-2.md), in the real game.
B3, B4, B10, B12, B18, B20, B28, B54, B58, B70, B74 and B79."""

import struct
import unittest
from collections import defaultdict

from building import HEAL, BuildTest
from fighting import Fight, Side
from resting import Rest, go_to, page, pick, wait_page
from test_classes import CLASSES, WEAPONS, Powers
from test_collector import CROWD, STEEL_LANCE, Hall
from test_join1 import TOUGH
from test_loot import IRON_LANCE, STEEL_AXE, STEEL_SWORD, Loot
from test_rest import Resting
from test_rivals import Rivals, between
from test_run import RunTest

from game import CHARACTER, STEPS, TITLE, UNIT, Game, constant, symbol

VULNERARY = 0x6C
TWO = bytes([STEEL_SWORD, 20, STEEL_SWORD, 19]) + bytes(6)
RECRUITS = 26  # in struct Rest
JOB = 2  # in struct Spawn


def words(game: Fight) -> str:
    """What the box on the screen says."""
    raw = game.read(symbol("sMsgString"), 120).split(b"\0")[0]
    return raw.replace(b"\1", b" ").replace(b"\3", b"").decode("ascii")


# ---------------------------------------------------------------- hands


class Saved(Loot):
    def test_b10_whoever_the_crowd_saves_keeps_their_weapon(self) -> None:
        for roar, keeps in ((5, True), (4, False)):
            with self.subTest(roar=roar):
                self.begin()
                self.game.is_captain("captain", True)
                self.under_the_pillar()
                self.game.set("captain", **TOUGH)
                sword = self.game.unit("kesh").items[0]
                self.roar = roar
                self.game.end_turn()
                left = [thing[:2] for thing in self.sand()]
                self.assertEqual((self.game.unit("kesh").items, left), ([sword], []) if keeps else ([], [sword]))

    def test_b18_a_grave_does_not_hide_what_the_dead_leave(self) -> None:
        self.under_the_pillar()
        self.game.set("captain", **TOUGH)
        self.roar = 0
        self.game.end_turn()
        ((_, _, at, _),) = self.sand()
        self.game.wait(20)
        self.assertIn(at, self.icons())
        self.assertNotIn(constant("GRAVE_TILE"), self.tiles())
        self.game.screenshot("fixes2_what_the_dead_leave")
        self.game.write(self.game.place("gSand"), bytes(14 * 8))
        self.game.wait(20)
        self.assertIn(constant("GRAVE_TILE"), self.tiles(), "once it is taken, their grave shows")

    def tiles(self) -> set[int]:
        sprites = self.game.read(0x07000000, 1024)
        found = (struct.unpack_from("<3H", sprites, i * 8) for i in range(128))
        return {look & 0x3FF for y, _, look in found if y & 0x300 != 0x200 and y & 0xFF < 160}


class Hands(Loot):
    def carrying(self, who: str, items: bytes) -> None:
        self.game.write(self.game.unit_address(who) + 30, items.ljust(10, b"\0"))

    def test_b28_a_third_weapon_stays_on_the_sand(self) -> None:
        self.only("lord", "kesh", "captain")
        self.carrying("kesh", TWO)
        self.put(IRON_LANCE, (4, 6))
        self.game.walk("kesh", 4, 6)
        self.game.choose("Take")
        self.assertIn("Take", self.game.menu(), "it can't be chosen")
        self.game.screenshot("fixes2_two_weapons")
        self.game.press("B", 10)
        self.game.choose("Wait")
        self.game.settle()
        self.assertEqual((len(self.sand()), len(self.game.unit("kesh").items)), (1, 2))

    def test_b28_a_vulnerary_is_not_a_weapon(self) -> None:
        self.only("lord", "kesh", "captain")
        self.carrying("kesh", bytes([STEEL_SWORD, 20, VULNERARY, 3]))
        self.put(IRON_LANCE, (4, 6))
        self.game.act("kesh", (4, 6))
        self.game.settle()
        self.assertEqual((self.sand(), len(self.game.unit("kesh").items)), ([], 3))

    def test_b28_nor_does_a_captains_weapon_make_three(self) -> None:
        self.only("lord", "captain", "rival")
        self.carrying("lord", TWO)
        self.beat_captain("Finish them")
        self.assertEqual([thing[2] for thing in self.sand()], [(5, 5)])
        self.assertEqual(len(self.game.unit("lord").items), 2)

    def test_b18_two_who_fall_on_one_tile_both_leave_theirs(self) -> None:
        """The playtest saw one of two vanish. With the first one's still ours, and with two of the second's."""
        self.only("lord", "rival", "captain")
        self.put(STEEL_AXE, (5, 5))
        self.game.write(self.game.place("gSand") + 13 * 8 + 5, b"\2")
        self.game.write(self.game.unit_address("rival") + 30, bytes([IRON_LANCE, 9, STEEL_SWORD, 9]))
        self.fell()
        self.assertEqual({thing[0] for thing in self.sand()}, {STEEL_AXE, IRON_LANCE, STEEL_SWORD})
        self.assertEqual(len({thing[2] for thing in self.sand()}), 3)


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


# ---------------------------------------------------------------- the Collector shows it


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


# ---------------------------------------------------------------- in the fight


class Lessons(BuildTest):
    def test_b20_a_staff_teaches_nothing(self) -> None:
        fight = self.begin("rival")
        fight.plain("kesh", HEAL)
        fight.stand("kesh", (12, 3))
        fight.plain("lord", 0x03, health=5)
        fight.walk("kesh", 12, 3)
        fight.choose("Staff")
        fight.press("A", 30)
        fight.aim_at("lord")
        fight.settle()
        self.assertGreater(fight.unit("lord").health, 5)
        self.assertEqual(fight.read(fight.unit_address("kesh") + 9, 1), b"\0")


class Archers(Rivals):
    def test_b79_an_archer_does_not_stop_beside_us_for_nothing(self) -> None:
        """Two tiles from the noble are as good as any others, but Orsa stands next to some of them."""
        game = self.fight(rival_archer=(9, 4), lord=(5, 4), orsa=(7, 3))
        self.watch(game)
        at = game.unit("rival_archer").at
        self.assertGreater(self.hurt(game, "lord") + self.hurt(game, "orsa"), 0)
        self.assertGreater(min(between(at, game.unit(who).at) for who in ("lord", "orsa")), 1)

    def test_b79_nor_when_they_only_walk(self) -> None:
        game = self.fight(rival_archer=(9, 4), lord=(8, 2), orsa=(9, 2))
        slot = game.unit("rival_archer").slot
        game.write(symbol("gUnitArrayRed") + (slot - 0x81) * UNIT + 30, bytes(2))  # nothing to shoot with
        self.watch(game)
        self.assertGreater(min(between(game.unit("rival_archer").at, game.unit(w).at) for w in ("lord", "orsa")), 1)


class Forecast(BuildTest):
    def test_b9_the_forecast_says_why_nobody_hits_back(self) -> None:
        fight = self.begin("rival")
        fight.plain("lord", 0x03)
        fight.stand("rival", (10, 2))
        fight.plain("rival", 0x03)
        fight.set_state("rival", "offBalance")
        _, theirs = fight.aim("lord", (11, 2), "rival")
        self.assertFalse(theirs.strikes)
        self.assertEqual(fight.message, "OFF_BALANCE_FORECAST")
        fight.screenshot("fixes2_off_balance")

    def test_b9_it_says_so_too_when_a_second_strike_needs_the_same_line(self) -> None:
        """They take turns, each long enough to read."""
        fight = self.begin("rival")
        fight.plain("lord", 0x03)
        fight.set("lord", speed=20)
        fight.stand("rival", (10, 2))
        fight.plain("rival", 0x03)
        fight.set_state("rival", "offBalance")
        fight.aim("lord", (11, 2), "rival")
        fight.screenshot("fixes2_off_balance_second")
        fight.wait(100)
        fight.screenshot("fixes2_off_balance_twice")
        self.assertEqual(fight.message, "OFF_BALANCE_FORECAST")


class Colors(Loot):
    def test_b18_what_lies_there_keeps_its_colors_after_a_page(self) -> None:
        """They turned black, or blue."""
        for command in ("Team", "Classes"):
            with self.subTest(command):
                self.setUp()
                self.only("lord", "captain")
                self.put(STEEL_AXE, (5, 5))
                self.game.wait(10)
                colors = self.game.read(0x05000200 + 10 * 32, 32)
                self.assertTrue(any(colors))
                self.game.write(self.game.place("gRun") + 4, bytes([STEPS.index("FIGHT")]))
                self.game.point(*self.game._empty_spot())
                self.game.press("A", 40)
                self.game.choose("Guide")
                self.game.choose(command)
                self.game.wait(60)
                for _ in range(6):
                    self.game.press("B", 20)
                self.game.wait(60)
                self.assertTrue(self.game.is_our_turn())
                self.game.screenshot("fixes2_after_a_page")
                self.assertEqual(self.icons(), [(5, 5)])
                self.assertEqual(self.game.read(0x05000200 + 10 * 32, 32), colors)


# ---------------------------------------------------------------- the road


class Roads(RunTest):
    def deals(self, won: int = 0) -> list[tuple[list[int], list[int]]]:
        """Arenas and dangers of many runs' circuits"""
        found = []
        game = self.begin(1, "ROAD", won)
        self.wait_for("ROAD")
        room = 0x0203FE00
        for seed in range(1, 41):
            game.write(game.place("gRun"), struct.pack("<I", seed))
            stops = []
            for place in range(7):
                game.call("Road_StopAt", room, won // 3 + 1, place)
                stops.append(game.read(room, 6))
            found.append(([s[0] for s in stops], [s[2] for s in stops]))
        game.close()
        return found

    def test_b4_no_two_fights_to_choose_from_are_in_one_arena(self) -> None:
        for won in (0, 3):
            for arenas, _ in self.deals(won):
                self.assertEqual(len(set(arenas[:3])), 3)
                self.assertEqual(len(set(arenas[3:6])), 3)
                for a in range(3):
                    for b in range(3, 6):
                        if a + b != 5:
                            self.assertNotEqual(arenas[a], arenas[b])

    def test_b54_the_first_round_can_be_dangerous_but_never_bloody(self) -> None:
        first = [dangers[:3] for _, dangers in self.deals()]
        self.assertTrue(any(2 in dangers for dangers in first))
        self.assertFalse(any(3 in dangers for dangers in first))
        self.assertTrue(all(1 in dangers for dangers in first), "there is always an easier one")

    def musters(self, bout: int, places: range) -> list[tuple[int, list[tuple[int, int, int]]]]:
        """The danger and every rival but the captain, many runs over: health, and the team's type and their class"""
        found = []
        game = self.begin(1, "ROAD", bout - 1)
        self.wait_for("ROAD")
        room = 0x0203FE00
        for seed in range(1, 41):
            game.write(game.place("gRun"), struct.pack("<I", seed))
            for place in places:
                game.call("Road_Muster", room, bout, place)
                data = game.read(room, 12 + 7 * 16)  # struct Muster
                rivals = [data[12 + i * 16 :] for i in range(1, data[2])]
                found.append((data[6], [(rival[6], data[5], rival[JOB]) for rival in rivals]))
        game.close()
        return found

    def test_b54_everyone_in_a_blood_bout_is_stronger(self) -> None:
        dealt = self.musters(2, range(3, 6))
        health = defaultdict(list)
        for danger, rivals in dealt:
            for much, *kind in rivals:
                if 1 <= kind[0] <= 6:  # the types that are only made by the tables, whatever the danger
                    health[danger, *kind].append(much)
        mean = {who: sum(found) / len(found) for who, found in health.items()}
        for danger, least, most in ((3, 1.08, 1.25), (2, 0.95, 1.05)):  # danger 2 is one more of the same
            times = [mean[who] / mean[1, *who[1:]] for who in mean if who[0] == danger and (1, *who[1:]) in mean]
            self.assertGreater(len(times), 4)
            self.assertTrue(least < sum(times) / len(times) < most, (danger, times))

    def test_b74_the_collectors_team_is_a_little_softer(self) -> None:
        """They had 45 health on average when the circuit was played. docs/devtools/CIRCUIT_1_REAL.md has the rest."""
        team = [rival[0] for _, rivals in self.musters(3, range(6, 7)) for rival in rivals]
        self.assertLess(sum(team) / len(team), 43)

    def test_nobody_is_called_rival(self) -> None:
        self.begin()
        number = int.from_bytes(
            self.game.read(symbol("gCharacterData") + (constant("PID_RIVAL") - 1) * 52, 2), "little"
        )
        self.assertNotEqual(self.name(number), "Rival")

    def name(self, message: int) -> str:
        self.game.call("Words_Get", message)
        return words(self.game)


# ---------------------------------------------------------------- one on one, and one tile each


def odds(ours: Side, hit: int, damage: int, health: tuple[int, int]) -> float:
    """How often we are the one left, if both take turns to attack and the other always answers."""
    standing = {health: 1.0}
    won = lost = 0.0
    while sum(standing.values()) > 0.001:
        for we_strike in (True, False, False, True):
            after: dict[tuple[int, int], float] = {}
            chance, hurt, crit = (ours.hit / 100, ours.damage, ours.crit / 100) if we_strike else (hit / 100, damage, 0)
            for (us, them), often in standing.items():
                ends = ((1 - chance, 0), (chance * (1 - crit), hurt), (chance * crit, 3 * hurt))
                for share, points in ends:
                    left = (us, them - points) if we_strike else (us - points, them)
                    if left[1] <= 0:
                        won += often * share
                    elif left[0] <= 0:
                        lost += often * share
                    else:
                        after[left] = after.get(left, 0) + often * share
            standing = after
    return won / (won + lost)


class Alone(Powers):
    """Since 1.1 the first big bout is for a team that is mostly without classes, so the rule is about its boss alone
    (docs/arena/TRAINING_AND_BOSSES.md). Both hold steel of the same kind."""

    def test_b58_a_starter_alone_loses_to_the_first_boss(self) -> None:
        with Rest() as run:
            run.wait(TITLE)
            run.start_run(1, step="READY", won=2, stop=6)
            run.wait_for_turn()
            boss = run.unit("collector")
        power, skill, speed, defense, _ = boss.stats
        health, attack = boss.max_health, power + 10  # with a steel lance
        found = {}
        for name in (made for made in CLASSES if CLASSES[made]["kind"] == "starter"):
            base = CLASSES[name]["base"]
            kind = CLASSES[name]["weapons"][0]
            game = self.begin(wick=(2, 4), rival=(12, 2))
            self.make("wick", name, weapon=WEAPONS[kind])
            game.set("wick", max_health=base["hp"], health=base["hp"], power=base["pow"], speed=base["spd"])
            game.set("wick", defense=base["def"], skill=base["skl"])
            game.carry("rival", constant("ITEM_" + WEAPONS[kind]))  # so that neither has the better of it
            game.set("rival", max_health=health, health=health, speed=speed, defense=defense, skill=skill)
            game.stand("rival", (4 if kind == "Bow" else 3, 4))
            ours, _ = self.look("wick", (2, 4), "rival")
            hit = 70 + 2 * skill - 2 * base["spd"]  # with a steel lance
            found[name] = round(odds(ours, hit, attack - base["def"], (base["hp"], health)), 2)
            game.close()
        self.assertEqual(len(found), 10)
        self.assertLess(max(found.values()), 0.5, found)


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


# ---------------------------------------------------------------- the start, pay and the end


class Around(RunTest):
    def test_b3_the_last_words_say_what_a_win_paid(self) -> None:
        game = self.begin(step="ROAD")
        self.to_fight()
        before = self.coins()
        game.write(game.place("gCrowd"), b"\n")
        for unit in list(game.units("red")):
            game.write(symbol("gUnitArrayRed") + (unit.slot - 0x81) * UNIT + 12, b"\5\0\0\0")
        game.act("lord", game.unit("lord").at)
        game.wait(60)
        self.assertEqual(game.message, "BOUT_WON")
        game.wait(120)  # until all of it is written
        game.screenshot("fixes2_pay")
        paid = self.coins() - before
        roar = game.read(game.place("gCrowd"), 1)[0]
        self.assertGreater(paid, 3)
        self.assertEqual(words(game), f"The bout is yours. Purse 3, roar {roar}: {paid} coins.")

    def coins(self) -> int:
        return struct.unpack_from("<H", self.run_bytes(), 12)[0]

    def summary(self) -> tuple[str, list[str], list[str]]:
        for _ in range(60):
            seen = page(self.game)
            if seen:
                return seen.title, seen.rows, seen.about
            self.game.press("A", 10)
        raise AssertionError("the run ended without a word")

    def test_b11_a_lost_run_ends_with_a_summary(self) -> None:
        game = self.begin(step="ROAD", won=1)
        self.to_fight()
        for who in ("lord", "orsa"):
            game.write(game.unit_address(who) + 12, b"\5\0\0\0")
        game.act("kesh", game.unit("kesh").at)
        title, rows, about = self.summary()
        game.wait(90)
        game.screenshot("fixes2_run_lost")
        self.assertIn("ends", title)
        self.assertEqual([("Fell" in row) for row in rows], [True, True, False])
        self.assertIn("Kesh", rows[2])
        self.assertIn("Bouts won: 1 of 9", about[0])
        self.leave_for_the_title()

    def leave_for_the_title(self) -> None:
        for _ in range(3):  # who enters the hall comes on a page of its own
            if page(self.game):
                self.game.press("A", 120)
        self.game.wait(400)
        self.game.leave_title()
        self.wait_for("HOUSE")
        self.assertEqual(self.won, 0)

    def test_b2_and_so_does_a_won_one(self) -> None:
        game = self.begin(step="ROAD", won=8)
        self.to_fight()
        for unit in list(game.units("red")):
            game.write(symbol("gUnitArrayRed") + (unit.slot - 0x81) * UNIT + 12, b"\5\0\0\0")
        game.act("lord", game.unit("lord").at)
        title, rows, about = self.summary()
        game.wait(20)
        game.screenshot("fixes2_run_won")
        self.assertIn("free", title)
        self.assertFalse(any("Fell" in row for row in rows))
        self.assertIn("Bouts won: 9 of 9", about[0])
        self.leave_for_the_title()

    def test_b1_back_from_the_fighters_to_the_weapon(self) -> None:
        game = self.begin()
        self.wait_for("HOUSE")
        for step in ("NOBLE", "WEAPON", "PAST", "FIGHTERS"):
            game.press("A", 5)
            self.wait_for(step)
        for step in ("PAST", "WEAPON", "NOBLE", "HOUSE"):
            game.press("B", 5)
            self.wait_for(step)
        self.assertEqual(self.team(), [])
        game.press("A", 5)
        self.wait_for("NOBLE")
        game.press("A", 5)
        self.wait_for("WEAPON")
        pick(game, "Steel Axe")
        self.wait_for("PAST")
        self.assertEqual(self.team(), ["lord"])
        self.assertEqual([item for item, _ in game.unit("lord").items], [STEEL_AXE])


class Recruits(Resting):
    def test_b70_three_who_differ(self) -> None:
        """While the roster has enough classes left."""
        for seed in range(1, 13):
            game = self.rest("REST", seed=seed)
            pick(game, "Recruit")
            seen = wait_page(game, "Who joins")
            jobs = [row.split(maxsplit=1)[1] for row in seen.rows[:3]]  # "Orsa Blade": who, and what they are
            with self.subTest(seed=seed, rows=seen.rows):
                self.assertEqual(len(set(jobs)), 3)
            game.close()

    def job_of(self, game: Game, person: int) -> int:
        """The class they start as"""
        return game.read(symbol("gCharacterData") + (person - 1) * CHARACTER + 5, 1)[0]

    def test_b70_whoever_joined_still_has_a_name(self) -> None:
        game = self.rest("REST")
        pick(game, "Recruit")
        name = wait_page(game, "Who joins").rows[0].split()[0]
        game.press("A", 6)
        seen = wait_page(game, "Who joins")
        self.assertIn(name, seen.rows[0])
        self.assertIn("joined", seen.rows[0])
        game.screenshot("fixes2_joined")
        go_to(game, name)
        game.press("A", 6)
        wait_page(game, "Who joins")
        self.assertEqual(game.read(game.place("gRun") + 8, 1)[0], 4, "only once")


if __name__ == "__main__":
    unittest.main()
