"""One whole circuit in the real game, where the pieces of wave 2 meet: B2, B10 to B12, B20, B26, B28 to
B30, B40, B50, B68, B70, B73, B74 and B98. random_circuits.py plays them by chance."""

import struct
import tomllib
import unittest
from pathlib import Path

from random_circuits import Journey
from resting import all_rows, go_to, hold, page, pick, say_yes, wait_page

from game import TITLE, UNIT, constant, symbol

STEEL_SWORD, STEEL_LANCE, STEEL_AXE, STEEL_BOW, HEAL = 0x03, 0x16, 0x20, 0x2E, 0x4B
VULNERARY = 0x6C
CROWDS = 2  # FROM_COLLECTORS_CROWD
DEAD_AND_GONE = b"\x05\0\0\0"
RACK = 14  # in struct Run
ROAD_SAID = 192  # in struct RoadMap: the first words of the box, and those below


class Joined2(unittest.TestCase):
    game: Journey

    def begin(self, seed: int = 1, step: str = "", won: int = 0, stop: int = 0) -> Journey:
        self.game = Journey()
        self.addCleanup(self.game.close)
        self.game.wait(TITLE)
        self.game.start_run(seed, step, won, stop)
        return self.game

    def fill_rack(self) -> None:
        full = bytes([STEEL_LANCE, 4, STEEL_LANCE, 3, STEEL_LANCE, 2, STEEL_LANCE, 1])
        self.game.write(self.game.place("gRun") + RACK, full)

    def win(self, *dead: str) -> None:
        """Every rival is gone, and whoever is named of ours is dead. Then the noble ends their move."""
        game = self.game
        for unit in list(game.units("red")):
            game.write(symbol("gUnitArrayRed") + (unit.slot - 0x81) * UNIT + 12, DEAD_AND_GONE)
        for who in dead:
            game.write(game.unit_address(who) + 12, DEAD_AND_GONE)
        game.act("lord", game.unit("lord").at)
        for _ in range(60):
            if game.day_is_on():
                return
            game.press("A", 10)
        raise AssertionError("the bout never ended")


class FullHands(Joined2):
    """What was picked up on the sand, with no place left for it. Nothing is lost unless the player says so."""

    def test_b28_what_has_no_place_after_a_bout_is_asked_about(self) -> None:
        game = self.begin(step="READY")
        game.wait_for_turn()
        self.fill_rack()
        hold(game, "kesh", (STEEL_SWORD, 9), (STEEL_SWORD, 8), (STEEL_AXE, 7), (STEEL_SWORD, 6), (STEEL_AXE, 5))
        before = game.things()
        self.win()
        wait_page(game, "Growing")
        self.assertEqual(game.things(), before)
        game.press("A")
        seen = wait_page(game, "Who takes it")
        self.assertIn("Steel Axe", seen.about[0])
        self.assertIn("rack: 4 of 4", seen.rows[3])
        self.assertEqual(game.things(), before)
        pick(game, "Orsa")  # she has one axe, and room for another
        self.assertIn((STEEL_AXE, 5), game.unit("orsa").items)
        self.assertIn("Steel Sword", wait_page(game, "Who takes it").about[0])
        for _ in range(2):
            pick(game, "Leave it behind")
        for _ in range(20):
            if game.step not in ("LEVEL", "DEAL"):  # nobody offered a deal
                break
            game.wait(10)
        self.assertEqual(game.step, "REWARD")
        self.assertEqual(game.unit("kesh").items, [(STEEL_SWORD, 9), (STEEL_SWORD, 8)])
        self.assertEqual(sum(before.values()) - sum(game.things().values()), 2)

    def test_b28_the_gear_of_the_dead_is_asked_about_too(self) -> None:
        for back in "AB":  # both leave the page about levels
            with self.subTest(back):
                game = self.begin(step="READY")
                game.wait_for_turn()
                self.fill_rack()
                before = game.things()
                self.win("orsa")
                wait_page(game, "Growing")
                self.assertEqual(game.things(), before)
                game.press(back)
                self.assertIn("Steel Axe", wait_page(game, "Who takes it").about[0])

    def test_b28_b40_switching_off_meanwhile_asks_again(self) -> None:
        game = self.begin(step="READY")
        game.wait_for_turn()
        self.fill_rack()
        hold(game, "kesh", (STEEL_SWORD, 9), (STEEL_SWORD, 8), (STEEL_SWORD, 7), (STEEL_SWORD, 6))
        before = game.things()
        self.win("orsa")
        for _ in range(3):
            wait_page(game, "Growing")
            game.press("A")
            wait_page(game, "Who takes it")
            self.assertEqual(game.things(), before)
            game.power_cycle()
            game.leave_title()

    def test_b98_a_vulnerary_is_not_lost_after_a_bout_with_full_hands(self) -> None:
        game = self.begin(step="READY", stop=1)
        game.wait_for_turn()
        self.fill_rack()
        hold(game, "lord", (STEEL_SWORD, 9), (STEEL_SWORD, 8), (STEEL_SWORD, 7), (STEEL_SWORD, 6), (STEEL_SWORD, 5))
        self.win()
        game.write(game.place("gRun") + 12, b"\x14\0")
        self.through_to("SHOP")
        pick(game, "Buy")
        pick(game, "Vulnerary")
        coins = game.coins
        wait_page(game, "Who takes it")
        game.press("A")
        wait_page(game, "Buy")
        self.assertLess(game.coins, coins)
        self.assertIn((VULNERARY, 3), game.unit("lord").items)

    def test_b12_b28_the_last_captains_weapon_is_not_lost_with_full_hands(self) -> None:
        for full in (False, True):
            with self.subTest(rack_is_full=full):
                game = self.begin(step="READY")
                game.wait_for_turn()
                game.animations_off()
                if full:
                    self.fill_rack()
                hold(game, "lord", *((STEEL_SWORD, uses) for uses in (9, 8, 7, 6, 5)))
                for unit in list(game.units("red"))[1:]:
                    game.write(symbol("gUnitArrayRed") + (unit.slot - 0x81) * UNIT + 12, DEAD_AND_GONE)
                weapon = (game.unit("captain").items[0][0], 10)  # iron, of which no more is left
                x, y = game.unit("lord").at
                game.stand("captain", (x - 1, y))
                game.set("captain", health=1, defense=0, speed=0)
                game.aim("lord", (x, y), "captain")
                game.dice("hit")
                game.press("A", 30)
                for _ in range(60):
                    if game.find_proc("sProc_Menu"):
                        break
                    game.wait(5)
                game.choose("Finish them")
                for _ in range(100):
                    if game.day_is_on():
                        break
                    game.press("A", 10)
                wait_page(game, "Growing")
                self.assertEqual(game.things()[weapon], 1)
                self.assertEqual(sum(game.things().values()), 1 + 5 + 2 + (4 if full else 0))

    def test_b98_only_what_is_left_in_a_used_vulnerary_changes_hands(self) -> None:
        game = self.begin(step="READY")
        game.wait_for_turn()
        self.fill_rack()
        hold(game, "orsa", (VULNERARY, 1))
        hold(game, "kesh", (STEEL_SWORD, 9), (VULNERARY, 1))
        self.win("orsa")
        wait_page(game, "Growing")
        game.press("A")
        self.assertIn("Vulnerary", wait_page(game, "Who takes it").about[0])
        pick(game, "Kesh")
        self.assertEqual(game.unit("kesh").items, [(STEEL_SWORD, 9), (VULNERARY, 2)])

    def through_to(self, step: str) -> None:
        """Presses on through the screens, and leaves behind what it is asked about."""
        for _ in range(150):
            if self.game.step == step and page(self.game):
                return
            if page(self.game):
                rows = all_rows(self.game)
                pick(self.game, next((r for r in rows if r in ("Leave it behind", "That's everyone")), rows[0]))
            self.game.wait(5)
        raise AssertionError(f"never came to {step}")


class Circuit(Joined2):
    """A run from the title to the first turn behind the first boss, with buttons. It is switched off on every screen,
    and everything the team has is added up."""

    pictures = 0

    def look(self, name: str) -> None:
        Circuit.pictures += 1
        self.game.screenshot(f"circuit_{Circuit.pictures:02}_{name}")

    def switch_off(self, title: str = "") -> None:
        """And on again: the same page, and the same things."""
        before = self.game.step, self.game.belongings()
        self.game.power_cycle()
        self.game.leave_title()
        if title:
            wait_page(self.game, title)
        else:
            self.game.wait(60)
        self.assertEqual((self.game.step, self.game.belongings()), before)

    def on(self, title: str, name: str) -> None:
        """This page is up. Look at it, and switch off on it."""
        wait_page(self.game, title)
        self.look(name)
        self.switch_off(title)

    def leave(self, step: str) -> None:
        for _ in range(80):
            if self.game.step != step:
                return
            self.game.wait(5)
        self.look("stuck")
        raise AssertionError(f"still in {step}")

    def come_to(self, step: str) -> None:
        for _ in range(80):
            if self.game.step == step:
                self.game.wait(50)
                return
            self.game.wait(5)
        self.look("stuck")
        raise AssertionError(f"never came to {step}, but to {self.game.step}")

    def fell_the_captain(self, who: str, animations: bool = False) -> None:
        """The others are gone, and the captain falls to a real blow. They kneel, and we finish them."""
        game = self.game
        for unit in list(game.units("red"))[1:]:
            game.write(symbol("gUnitArrayRed") + (unit.slot - 0x81) * UNIT + 12, DEAD_AND_GONE)
        captain = next(
            n for n in ("captain", "collector") if constant(f"PID_{n.upper()}") == next(game.units("red")).person
        )
        x, y = game.unit("lord").at
        taken = {u.at for u in game.units() if u.alive}
        spot = next(
            (x + dx, y + dy)
            for dx, dy in ((1, 0), (-1, 0), (0, -1), (0, 1))
            if game.terrain(x + dx, y + dy) == game.terrain(x, y) and (x + dx, y + dy) not in taken
        )
        game.stand(captain, spot)
        game.set(captain, health=1, defense=0, speed=0)
        if animations:
            game.write(symbol("gPlaySt") + 0x42, b"\0")
        game.aim("lord", (x, y), captain)
        game.dice("hit")
        game.press("A", 30)
        for i in range(400):
            if game.find_proc("sProc_Menu"):
                break
            if animations and i % 25 == 10:
                self.look("battle")
            game.wait(5)
        game.wait(20)
        self.look("captain_kneels")
        self.assertEqual(game.menu(), ["Finish them", "Spare them"])
        game.choose("Finish them")

    def closing_words(self, purse: int, coins: int) -> None:
        for _ in range(300):
            if self.game.message == "BOUT_WON":
                break
            self.game.wait(5)
        self.game.wait(40)
        self.look("bout_won")
        self.assertEqual(self.game.coins, coins + purse + self.game.roar, "B29")
        for _ in range(60):
            if self.game.day_is_on():
                return
            self.game.press("A", 10)
        raise AssertionError("the bout never ended")

    def road(self, stop: int) -> None:
        """The map is up. Look at the boss and at this stop, and go there."""
        game = self.game
        self.come_to("ROAD")
        self.switch_off()
        for _ in range(12):
            at = game.read(game.place("gRoadMap"), 1)[0]
            if at == stop:
                break
            game.press("R" if at // 3 < stop // 3 else "D" if at < stop else "U", 8)
        self.look(f"road_{stop}")
        game.press("A", 5)
        self.leave("ROAD")

    def decline(self) -> None:
        """A patron may be there with an offer."""
        for _ in range(60):
            seen = page(self.game)
            if self.game.step in ("READY", "FIGHT"):
                return
            if self.game.step == "PATRON" and seen:
                self.look("patron")
                self.assertEqual(seen.row, "Not this time")
                self.game.press("A", 10)
            self.game.wait(5)

    def begin_bout(self) -> None:
        self.come_to("FIGHT")
        for _ in range(60):
            if self.game.find_proc("sProc_Menu"):
                break
            self.game.wait(10)
        self.look("placing")
        self.game.wait_for_turn()
        self.game.animations_off()
        self.look("first_turn")
        team = self.game.belongings()
        self.game.power_cycle()
        self.game.leave_title()
        self.game.wait_for_turn()
        self.assertEqual(self.game.belongings(), team)
        self.game.animations_off()

    def test_b2_a_whole_circuit(self) -> None:
        Circuit.pictures = 0
        game = self.begin(seed=14)  # one whose rewards all come on pages of their own
        for step in ("HOUSE", "NOBLE", "WEAPON", "PAST", "FIGHTERS", "CHANT", "QUARTERS"):
            self.come_to(step)
            self.look(step.lower())
            self.switch_off()
            if step == "HOUSE":  # the Warlord has more health in a bout than after it
                go_to(game, "Standard Bearer")
            if step == "QUARTERS":  # with the extra bunk nobody would have to leave for a recruit
                go_to(game, "Grindstone")
            for _ in range(3 if step == "FIGHTERS" else 1):  # take the first two, and go
                game.press("A", 10)
            if step in ("CHANT", "QUARTERS"):
                say_yes(game)
            self.leave(step)
        self.assertEqual(len(list(game.units("blue"))), 3)

        for bout in (1, 2, 3):
            self.come_to("ROAD")
            if bout == 1:
                game.press("R", 10)
                game.press("R", 10)
                self.look("road_boss")
            stop = next(i for i in ((0, 1, 2), (3, 4, 5), (6,))[bout - 1] if bout != 2 or i + game.run()[6] != 5)
            self.road(stop)
            if bout == 3:
                self.on("Name your prize", "name")
                pick(game, "recruit")
            self.decline()
            self.begin_bout()
            self.one_bout(bout)

        self.road(1)
        self.decline()
        self.assertEqual(game.won, 3)
        self.begin_bout()
        self.assertEqual((game.turn, len(list(game.units("red"))) >= 4), (1, True))

    def one_bout(self, bout: int) -> None:
        game = self.game
        second = game.unit_address("lord") + UNIT  # whoever stands second on the team
        before = {u.person: (u, game.level(u.slot)) for u in game.units("blue")}
        coins = game.coins
        if bout == 2:  # they fall, and the crowd lets them live
            game.write(second + 0x13, b"\0")
        else:
            game.write(second + 0x13, b"\1")
        self.fell_the_captain("lord", animations=bout == 1)
        self.closing_words(3, coins)
        wait_page(game, "Growing")
        things = game.things()

        for place, unit in enumerate(game.units("blue")):
            old, level = before[unit.person]
            self.assertEqual((game.level(unit.slot), unit.max_health), (level + 1, old.max_health + 1), "B20")
            third, half = (unit.max_health + 2) // 3, (unit.max_health + 1) // 2
            if place == 1:
                self.assertEqual(unit.health, half if bout == 2 else 2 + third, "B10, B30")
        self.on("Growing", "levels")
        game.press("A")
        self.leave("LEVEL")
        self.assertEqual(game.things(), things)
        self.through_the_rest(bout)

    def through_the_rest(self, bout: int) -> None:
        """Take whatever comes first, patch up, buy a Vulnerary, and go on."""
        game = self.game
        for _ in range(300):
            seen = page(game)
            if game.step not in ("DEAL", "REWARD", "REST", "SHOP"):
                return
            if not seen:
                game.wait(5)
                continue
            if "makes room" in seen.title or seen.title == "Before and after":  # switching off doesn't bring it back
                self.look(seen.title.lower().replace(" ", "_"))
                game.press("A", 10)
                continue
            self.on(seen.title, game.step.lower())
            step, coins, things = game.step, game.coins, game.things()
            if seen.title.startswith("Time for one"):
                pick(game, "Patch up")
                wait_page(game, "All patched up")
                self.look("patched_up")
                self.assertTrue(all(u.health == u.max_health for u in game.units("blue")), "B70")
                game.press("A", 10)
            elif step == "SHOP":
                pick(game, "Buy")
                wait_page(game, "Buy")
                self.look("buy")
                pick(game, "Vulnerary")
                wait_page(game, "Who takes it")
                self.look("who_takes_it")
                for _ in range(4):  # to someone with room for it
                    if "is room" in wait_page(game).about[1]:
                        break
                    game.press("D", 6)
                game.press("A", 10)
                wait_page(game, "Buy")
                self.assertEqual(game.coins, coins - 3, "B26")
                self.assertEqual(sum(game.things().values()), sum(things.values()) + 1)
                game.press("B", 10)
                pick(game, "Go on")
                self.leave("SHOP")
            elif "joins" in seen.title:
                size = len(list(game.units("blue")))
                game.press("A", 10)
                if size == 4:  # someone has to go first
                    wait_page(game, "Who leaves")
                    self.look("who_leaves")
                    game.press("A", 10)
                wait_page(game, "joins")
                self.assertEqual(len(list(game.units("blue"))), min(4, size + 1), "B50")
                self.look("joined")
                pick(game, "everyone")
            else:
                game.press("A", 10)
        raise AssertionError(f"never got past {game.step}")


class Between(Joined2):
    def test_b11_a_run_lost_late_leaves_nothing_behind(self) -> None:
        game = self.begin(step="READY", won=2, stop=6)
        game.wait_for_turn()
        self.fill_rack()
        game.write(game.place("gRun") + 12, b"\x14\0")
        game.write(game.unit_address("lord") + 12, DEAD_AND_GONE)
        game.act("orsa", game.unit("orsa").at)
        for _ in range(60):  # the crowd may still have something to say
            if game.message == "BOUT_LOST":
                break
            game.press("A", 10)
        self.assertEqual(game.message, "BOUT_LOST")
        for _ in range(60):
            if not game.map_is_up():
                break
            game.press("A", 10)
        game.power_cycle()
        game.leave_title()
        game.wait(60)
        self.assertEqual((game.step, game.won, game.coins, sum(game.things().values())), ("HOUSE", 0, 0, 0))
        self.assertEqual(len(list(game.units())), 0)

    def test_b74_one_of_the_crowds_weapons_comes_along_from_the_big_bout(self) -> None:
        game = self.begin(step="READY", won=2, stop=6)
        game.wait_for_turn()
        game.animations_off()
        for place, (who, item) in enumerate((("orsa", STEEL_LANCE), ("kesh", STEEL_AXE))):
            at = game.unit(who).at
            game.write(game.place("gSand") + place * 8, bytes([item, 20, *at, CROWDS, 0]))
            game.act(who, at)
            game.settle()
        self.assertIn((STEEL_LANCE, 20), game.unit("orsa").items)
        for unit in list(game.units("red")):
            game.write(symbol("gUnitArrayRed") + (unit.slot - 0x81) * UNIT + 12, DEAD_AND_GONE)
        game.act("lord", game.unit("lord").at)
        for _ in range(60):
            if game.find_proc("sProc_Menu"):
                break
            game.wait(5)
        game.choose("Steel Axe")
        for _ in range(100):
            if game.day_is_on():
                break
            game.press("A", 10)
        wait_page(game, "Growing")
        self.assertEqual([len(u.items) for u in game.units("blue")], [1, 1, 2])
        self.assertIn((STEEL_AXE, 20), game.unit("kesh").items)

    def test_the_last_bouts_gravestone_is_gone_before_the_next_arena_is_there(self) -> None:
        """As the roar and the figures: nothing stands on a black screen."""
        for wounded, tile in ((0, constant("GRAVE_TILE")), (1, constant("HEART_TILE"))):
            game = self.begin(step="READY", won=1, stop=3)
            fell = game.place("gFighters") + 8  # where the noble fell in the last bout, and if they were spared
            game.write(fell - 3, bytes([wounded]))
            game.write(fell, bytes([9, 5]))
            for i in range(60):
                rows = struct.iter_unpack("<4H", game.read(0x07000000, 1024))
                shown = [y & 0xFF for y, _, look, _ in rows if look & 0x3FF == tile and y & 0xFF < 160]
                self.assertEqual(shown, [], f"{i * 3} frames in")
                game.wait(3)

    def plain(self, bout: int) -> list[tuple[int, int]]:
        """Three seeds and stops with a team of one of the four types that are nothing but the simulator's numbers and
        with a trait that doesn't change them. One of them is a blood bout. test_teams.py looks at the others."""
        game = self.begin(step="ROAD", won=bout - 1)
        found: list[tuple[int, int]] = []
        game.wait(60)
        for seed in range(1, 200):
            game.write(game.place("gRun"), struct.pack("<I", seed))
            for stop in range(3, 6):
                game.call("Road_Muster", 0x0203FE00, bout, stop)
                kind, danger = game.read(0x0203FE00 + 5, 2)
                trait = game.read(0x0203FE00 + 12 + 7 * 16 + 3, 1)[0]
                numbers_only = 1 <= kind <= 4 and trait in (3, 4)  # showmen and desperate, in road.h
                if numbers_only and (danger == 3) == (len(found) == 2) and len(found) < 3:
                    found.append((seed, stop))
        game.close()
        self.assertEqual(len(found), 3)
        return found

    def test_b67_later_bouts_have_sturdier_rivals_too(self) -> None:
        """The simulator's numbers times its strength, then half again the health and three quarters of the attack."""
        kinds = {"BLADE": (-1, -1), "CRUSHER": (2, 2), "SPEAR": (0, 0), "SHIELD": (4, 0)}
        kinds |= {"ARCHER": (-3, 0), "MAGE": (-4, -1), "TRAPPER": (-3, -2)}
        might = {0x01: 5, 0x03: 8, 0x14: 7, 0x16: 10, 0x1F: 8, 0x20: 11, 0x2D: 6, 0x2E: 9, 0x38: 8}  # iron, steel, Fire
        rows = {5: (133, (24, 13), (33, 16)), 8: (130, (30, 19), (45, 23))}  # strength, ordinary, captain
        for bout, (usual, ordinary, captain) in rows.items():
            for seed, stop in self.plain(bout):
                game = self.begin(seed, "READY", bout - 1, stop)
                game.wait_for_turn()
                game.call("Road_StopAt", 0x0203FE00, (bout + 2) // 3, stop)
                blood = game.read(0x0203FE00 + 2, 1)[0] == 3  # its danger
                strength = usual * constant("BLOOD_TEAM_LATER") // 100 / 100 if blood else usual / 100
                thinner = []  # than an ordinary one. All the Killers are, by 6
                for i, u in enumerate(game.units("red")):
                    kind = next(k for k in kinds if constant(f"JOB_{k}") == u.job)
                    health, attack = (
                        int(n * strength + 0.5) + more
                        for n, more in zip(ordinary if i else captain, kinds[kind], strict=True)
                    )
                    with self.subTest(bout=bout, stop=stop, who=kind, captain=i == 0):
                        if i:  # a captain can be better still, where there will be blood
                            thinner.append(int(health * 1.5 + 0.5) - u.max_health)
                            self.assertLessEqual(abs(u.stats[0] + might[u.items[0][0]] - int(attack * 0.75 + 0.5)), 1)
                        else:
                            self.assertGreaterEqual(u.max_health, health * 1.5 - 7.5)
                with self.subTest(bout=bout, stop=stop):
                    self.assertTrue(max(thinner) <= 1 and min(thinner) >= -1 or 5 <= min(thinner) <= max(thinner) <= 7)

    def test_b67_the_collector_is_sturdier_too(self) -> None:
        """32 health and 16 attack with the lance, until the rule. 40 and 20 before 1.1"""
        game = self.begin(step="READY", won=2, stop=6)
        game.wait_for_turn()
        boss = game.unit("collector")
        self.assertEqual((boss.max_health, boss.stats[0] + 10), (48, 12))

    def test_b40_a_captain_with_much_health_keeps_it_when_the_power_goes(self) -> None:
        game = self.begin(step="READY", won=7, stop=4)
        game.wait_for_turn()
        health = game.unit("captain").health
        self.assertGreater(health, 63)
        game.power_cycle()
        game.leave_title()
        game.wait_for_turn()
        self.assertEqual(game.unit("captain").health, health)


class Starts(Joined2):
    """docs/devtools/STURDY_SIMS.md: one rival is in reach on turn 1, and only one or two others can answer."""

    def test_b67_every_arena_has_its_rivals_in_depth(self) -> None:
        for path in sorted((Path(__file__).parents[1] / "arenas").glob("*.toml")):
            if path.stem == "butchers_yard":  # only two stand there at first, the other starts are gates (B75)
                continue
            arena = tomllib.loads(path.read_text())
            sand = {
                (x, y)
                for y, row in enumerate(arena["map"].strip("\n").split("\n"))
                for x, tile in enumerate(row)
                if arena["key"].get(tile) in ("sand", "lane_1", "lane_2", "low")  # dry on turn 1
            }
            ours, theirs = ([tuple(at) for at in arena["starts"][side]] for side in ("blue", "red"))
            for move in (5, 6):
                with self.subTest(path.stem, move=move):
                    steps = set().union(*(self.walk(sand - set(theirs), at, move) for at in ours[:4]))
                    near = [i for i, at in enumerate(theirs[:5]) if self.beside(at) & steps]
                    self.assertEqual(near, [4])
                    answers = [
                        sum(bool(self.beside(step) & self.walk(sand - {step}, at, 5)) for at in theirs[:4])
                        for step in self.beside(theirs[4]) & steps
                    ]
                    self.assertLessEqual(min(answers), 2)

    @staticmethod
    def beside(at: tuple[int, int]) -> set[tuple[int, int]]:
        x, y = at
        return {(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)}

    def walk(self, sand: set[tuple[int, int]], at: tuple[int, int], move: int) -> set[tuple[int, int]]:
        reached = {at}
        for _ in range(move):
            reached |= set().union(*(self.beside(step) for step in reached)) & sand
        return reached

    def test_b67_the_one_in_front_is_there_with_any_number_of_rivals(self) -> None:
        front = {"COLONNADE": (10, 2), "FIRE_LANES": (9, 2), "CISTERN": (9, 2), "LIONS_CHAIN": (9, 3)}
        front |= {"SINKING_FLOOR": (10, 2), "TROPHY_HALL": (10, 2)}
        counts = set()
        for won, stop in ((0, 0), (0, 1), (0, 2), (2, 6), (4, 3), (4, 4), (4, 5)):
            game = self.begin(step="READY", won=won, stop=stop)
            game.wait_for_turn()
            arena = game.read(symbol("gPlaySt") + 0x0E, 1)[0]
            name = next(name for name in front if constant(f"ARENA_{name}") == arena)
            rivals = list(game.units("red"))
            counts.add(len(rivals))
            with self.subTest(name, rivals=len(rivals)):
                self.assertIn(front[name], [u.at for u in rivals])
                self.assertNotEqual(rivals[0].at, front[name], "the captain stays back")
        self.assertGreater(len(counts), 1)


class Menus(Joined2):
    """What the first playtest changed, in a run."""

    def test_b40_giving_up_ends_the_run_and_start_begins_another(self) -> None:
        game = self.begin(step="READY", won=1, stop=3)
        game.wait_for_turn()
        self.assertNotIn("Supply", self.menu_of("lord"))
        self.map_menu("Give up")
        game.press("L", 10)
        game.press("A", 10)
        self.until_title()
        game.leave_title()
        self.assertIn("house", wait_page(game).title.lower())
        self.assertEqual((game.won, game.coins), (0, 0))

    def test_b40_a_suspended_bout_goes_on(self) -> None:
        game = self.begin(step="READY", won=1, stop=3)
        game.wait_for_turn()
        before = game.things(), [(u.person, u.at, u.health) for u in game.units("red")]
        self.map_menu("Suspend")
        game.press("A", 10)
        self.until_title()
        game.leave_title()
        game.wait_for_turn()
        self.assertEqual((game.step, game.won), ("FIGHT", 1))
        self.assertEqual((game.things(), [(u.person, u.at, u.health) for u in game.units("red")]), before)

    def menu_of(self, who: str) -> list[str]:
        self.game.walk(who, *self.game.unit(who).at)
        there = list(self.game.menu())
        for _ in range(3):
            self.game.press("B", 30)
        return there

    def map_menu(self, command: str) -> None:
        self.game.point(*self.game._empty_spot())
        self.game.press("A", 40)
        self.game.choose(command)
        self.game.wait(240)

    def until_title(self) -> None:
        for _ in range(40):
            if not self.game.map_is_up():
                self.game.wait(300)
                return
            self.game.press("A", 20)
        self.fail("the title never came")


if __name__ == "__main__":
    unittest.main()
