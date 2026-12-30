"""What earlier runs opened: the bar, the locks, and the pages that show them. docs/arena/PROGRESSION.md, B36 to B38,
B42 and B71. test_challenges.py has the challenges."""

import struct
import unittest
from typing import Any
from unittest import mock

from building import CHANTS, BuildFight, BuildTest, person_of
from fighting import Fight
from resting import Page, Rest, all_rows, go_to, item, page, pick, say_yes, too_long, wait_page
from saving import CHALLENGES, COPIES, Record, bits, in_save
from test_packs import NAMES, Offers, Packs

from game import DEAD, STEPS, TITLE, UNIT, Game, constant, symbol

BAR = (3, 8, 14, 21, 29, 37, 45, 53, 62, 71, 80)  # points that open each step

FIRST_PACKS = {"Fine Steel", "Blood Show", "Armor Buster", "Long Arm", "Field Medic", "Show-Offs"}
FIRST_KITS = {"ANTITOXIN", "ELIXIR", "CALTROPS", "WHETSTONE", "BOUQUET", "PUREWATER"}
FIRST_CHARMS = {"SPARE_HAND", "BIG_BELT", "RABBITS_FOOT", "THROWN_ROSE", "RED_RIBBON"}
FIRST_CHANTS = {"BOO", "SHOWSTOPPER", "HEADLINER", "SWITCH", "LOYAL_CROWD", "UNDERDOGS"}
FIRST_RELICS = {"AXE_GARM", "LANCE_SIEGMUND", "SWORD_AUDHULMA", "BOW_NIDHOGG", "ANIMA_EXCALIBUR"}

PACK_STEPS = {
    **{"Stand Fast": 1, "Junk Heap": 3, "Troublemakers": 4, "Death Wish": 6, "No Escape": 7, "Turncoats": 10},
    "Grave Goods": 11,
}
KIT_STEPS = {"RAW_STEAK": 2, "FIREBOMB": 4, "HOPLON_SHIELD": 5, "FIREWATER": 6, "SMOKE_BOMB": 7, "POWDER_KEG": 8}
CHARM_STEPS = {"TALL_PLUME": 5, "YOKE": 6, "UNFINISHED_BOOK": 10}
CHANT_STEPS = {"STAGEHANDS": 4, "SCARS": 6, "TRAP_GALLERY": 7}
CLASS_STEPS = {"SPEAR": 1, "HEXER": 4, "ENCHANTER": 8}
PAST_STEPS = {"Thief": 3, "Brawler": 6, "Scholar": 10, "Priest": 11}
FIGHTERS = {
    **{"ORSA": ("CRUSHER", 0), "KESH": ("BLADE", 0), "WICK": ("TRAPPER", 0), "TEVAL": ("SHIELD", 0)},
    **{"YSTRA": ("ARCHER", 0), "MOTH": ("MAGE", 0), "SEN": ("TRAPPER", 0), "VEY": ("BLADE", 0)},
    **{"BRAM": ("CRUSHER", 0), "CORIN": ("ARCHER", 0), "BERRIN": ("SHIELD", 0), "MIREL": ("SURGEON", 0)},
    **{"IDRIS": ("SPEAR", 1), "NETTLE": ("SPEAR", 3), "SABRA": ("HEXER", 4), "ROOK": ("BLADE", 6)},
    **{"TULLY": ("ENCHANTER", 8), "QUILL": ("MAGE", 10), "CAEL": ("SURGEON", 11)},
    **{"VESPER": ("HEXER", 11)},
}
SPECIAL = {
    **{"FREEDOM": ("DUNMAR", "CRUSHER"), "FIVE_SPARED": ("MARREK", "SPEAR")},
    **{"LAST_STANDING": ("ASH", "ARCHER"), "THREE_DEMANDS": ("LARK", "ENCHANTER")},
}
HOUSE_STEPS = {"The Beastmaster": 2, "The Standard Bearer": 5, "The Crowdpleaser": 9}
AWAY = 1 << 3  # off the sand, but alive


def after_step(step: int) -> int:
    """The fewest points that opened this step of the bar"""
    return BAR[step - 1] if step else 0


class Day(Rest, Fight):
    """Between two bouts, with everything that fights can do in a test"""


class Unlocks(BuildTest):
    def earlier(self, points: int = 0, done: tuple[str, ...] = (), **more: Any) -> Record:
        """Every game from here on has a save that knows this, and nothing of what it opened. An ended run is among it,
        unless said otherwise."""
        record = Record(points=points, done=bits(done), **{"ended": 1, **more})
        change = mock.patch.object(Game, "record", record)
        change.start()
        self.addCleanup(change.stop)
        return record

    def at(self, step: str, won: int = 1, house: str = "", seed: int = 1) -> Day:
        game = Day()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.start_run(seed, step, won, house=house)
        return game

    def new_run(self) -> Day:
        game = Day()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.start_run()
        return game

    def step(self, game: Game) -> str:
        return STEPS[game.read(game.place("gRun") + 4, 1)[0]]

    def lose(self, fight: BuildFight) -> None:
        """The noble falls and dies. Until the closing words."""
        fight.write(fight.unit_address("lord") + 12, bytes([DEAD | 1, 0, 0, 0]))
        fight.act("orsa", fight.unit("orsa").at)
        for _ in range(60):
            if fight.message == "BOUT_LOST":
                return
            fight.wait(5)
        raise AssertionError("the bout was never lost")

    def leave_title(self, game: Game) -> None:
        """On from a run that is over: to the title, and into the next"""
        for _ in range(100):
            if page(game):
                game.press("B", 10)
            elif not game.map_is_up() and not game.day_is_on():
                break
            else:
                game.press("A", 10)
        game.wait(400)
        game.leave_title()


class TheBar(Unlocks):
    def test_b71_a_won_fight_is_worth_a_point(self) -> None:
        self.earlier(points=10)
        fight = self.run_bout()
        self.assertEqual(fight.known().points, 10)
        self.win(fight)
        self.assertEqual(fight.known().points, 11)

    def test_b71_switching_off_never_gives_it_twice(self) -> None:
        self.earlier(points=10)
        fight = self.run_bout()
        self.win(fight)
        for _ in range(2):
            fight.power_cycle()
            fight.leave_title()
            fight.wait(60)
        self.assertEqual(fight.known().points, 11)

    def test_b71_a_lost_run_is_worth_two_even_if_its_first_fight_was_the_last(self) -> None:
        self.earlier(points=10, ended=3)
        fight = self.run_bout()
        self.lose(fight)
        self.assertEqual((fight.known().points, fight.known().ended, fight.known().won), (12, 4, 0))
        self.leave_title(fight)
        self.assertEqual((fight.known().points, fight.known().ended), (12, 4), "once")

    def ends(self, fight: Fight, points: int) -> None:
        """The game says that it is lost, and the run is worth two"""
        for _ in range(60):
            if fight.message == "BOUT_LOST":
                break
            fight.press("A", 5)
        self.assertEqual(fight.message, "BOUT_LOST")
        self.leave_title(fight)
        self.assertEqual((fight.known().points, fight.known().ended), (points + 2, 2))

    def test_b71_a_lost_first_fight_counts_when_the_roar_was_all_they_had(self) -> None:
        for won, felled in ((0, False), (4, True)):  # the last rival can go down with it
            with self.subTest(won=won):
                self.earlier(points=10)
                fight = self.at("READY", won, house="CROWDPLEASER")
                fight.wait_for_turn()
                if felled:
                    for unit in list(fight.units("red")):
                        fight.write(symbol("gUnitArrayRed") + (unit.slot - 0x81) * UNIT + 12, b"\5\0\0\0")
                fight.write(fight.place("gCrowd"), b"\0")
                fight.act("orsa", fight.unit("orsa").at)
                self.ends(fight, 10)

    def test_b71_a_lost_first_fight_counts_when_the_crowd_spared_everyone(self) -> None:
        self.earlier(points=10)
        fight = self.run_bout()
        for who in ("lord", "orsa", "kesh"):
            fight.write(fight.unit_address(who) + 12, struct.pack("<I", AWAY))
        fight.call("Bout_NobodyLeft")  # the game does this when none of ours is there to be asked
        self.ends(fight, 10)

    def test_b71_freedom_is_worth_two_beside_the_last_fight(self) -> None:
        self.earlier(points=10)
        fight = self.run_bout(won=8)
        self.finish(fight)
        self.assertEqual((fight.known().points, fight.known().ended, fight.known().won), (13, 2, 1))

    def finish(self, fight: BuildFight) -> None:
        fight.aim("kesh", fight.unit("kesh").at, "captain")
        fight.dice("hit")
        for _ in range(60):
            fight.press("A", 10)
            if fight.message == "FREE":
                return
        raise AssertionError("never free")

    def test_b71_a_run_that_is_given_up_counts_if_a_fight_was_finished(self) -> None:
        for won, worth in ((0, 0), (1, 2)):
            with self.subTest(won):
                self.earlier(points=10)
                game = self.at("ROAD", won)
                wait_page_or_road(game)
                game.power_cycle()
                game.start_run()  # with Select held, which throws the old one away
                self.assertEqual(game.known().points, 10 + worth)

    def test_b71_the_steps_open_in_their_order(self) -> None:
        for step in range(len(BAR) + 1):
            for points in {after_step(step), BAR[step] - 1 if step < len(BAR) else 200}:
                with self.subTest(points=points):
                    self.earlier(points=points)
                    game = self.at("ROAD")
                    for name, opens in PACK_STEPS.items():
                        self.assertEqual(game.call("Pack_IsOpen", NAMES.index(name)), opens <= step, name)
                    for name, opens in CLASS_STEPS.items():
                        self.assertEqual(game.call("Class_IsOpen", constant(f"JOB_{name}")), opens <= step, name)

    def test_b36_what_is_open_stays_after_losing_a_new_run_and_switching_off(self) -> None:
        self.earlier(points=2)
        fight = self.run_bout()
        spear = NAMES.index("Stand Fast")
        self.assertFalse(fight.call("Pack_IsOpen", spear))
        self.lose(fight)
        self.leave_title(fight)
        self.assertTrue(fight.call("Pack_IsOpen", spear))
        fight.power_cycle()
        fight.start_run()
        self.assertTrue(fight.call("Pack_IsOpen", spear))
        self.assertEqual(fight.known().points, 4)

    def test_b42_what_an_older_version_opened_stays_open(self) -> None:
        """Even if that takes more points by now. And what they already had points for opens."""
        record = Record(points=5, ended=1, open=(0b1000, 0, 0, 0))  # row 3: the second thing of step 2
        with mock.patch.object(Game, "record", record):
            game = self.at("SHOP", 2)
            self.assertEqual(game.known().open[0] & 0b1111, 0b1011)

    def test_b42_a_save_from_before_there_were_unlocks_starts_with_the_first_things(self) -> None:
        game = Day()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.write(COPIES[0], in_save(struct.pack("<4I", 30, 0, 0, 0)))
        game.start_run()
        self.assertEqual((game.known().runs, game.known().points, game.known().open), (31, 0, (0, 0, 0, 0)))


def wait_page_or_road(game: Game) -> None:
    game.wait(120)


class Locked(Unlocks, Packs):
    """What can turn up in a first run, and with each step"""

    def kits(self, game: Fight) -> set[int]:
        """Everything that kits can roll now, by rolling often"""
        found = set()
        for i in range(40):
            game.call("Rest_Dice", 3, i)
            for tier in (1, 2, 3):
                found.add(game.call("Kit_Roll", tier, 0, 0) & 0xFF)
        return found

    def charms(self, game: Fight) -> set[int]:
        game.call("Rest_Dice", 3, 1)
        return {game.call("Kit_RollCharm", 0, 0) & 0xFF for _ in range(70)}

    def rest(self, points: int, done: tuple[str, ...] = ()) -> Offers:
        self.earlier(points, done)
        game = Offers.at("REWARD", won=1, prize="PACK")
        self.addCleanup(game.close)
        wait_page(game)
        return game

    def packs(self, game: Offers, elite: bool = False) -> list:
        return [pack for seed in range(50) for pack in game.roll(seed, seed % 8 + 1, elite, bout=8)]

    def test_b36_a_first_run_has_six_packs_and_what_is_in_them(self) -> None:
        game = self.rest(0)
        for kinds, who in (((0, 1, 2), "lord"), ((3, 4), "orsa"), ((5, 6, 7), "kesh")):
            game.teach(who, *kinds)
        rolled = self.packs(game, elite=True)
        self.assertEqual({pack.name for pack in rolled} - {"Relic", "Odds and ends"}, FIRST_PACKS)
        relics = {thing for pack in rolled if pack.name == "Relic" for thing, _ in pack.things}
        self.assertTrue(relics)
        self.assertLessEqual(relics, {item(name) for name in FIRST_RELICS})

    def test_b36_a_first_run_has_six_consumables_and_five_charms(self) -> None:
        game = self.rest(0)
        self.assertEqual(self.kits(game), {item(name) for name in FIRST_KITS})
        self.assertEqual(self.charms(game), {item(name) for name in FIRST_CHARMS})

    def test_b71_consumables_and_charms_come_with_their_steps(self) -> None:
        for step in (2, 4, 6, 11):
            with self.subTest(step):
                game = self.rest(after_step(step))
                kits = FIRST_KITS | {name for name, opens in KIT_STEPS.items() if opens <= step}
                self.assertEqual(self.kits(game), {item(name) for name in kits})
                charms = {item(name) for name, opens in CHARM_STEPS.items() if opens <= step and name != "TALL_PLUME"}
                self.assertEqual(self.charms(game) & {item(name) for name in CHARM_STEPS}, charms, "no use for a plume")

    def test_b36_the_shop_sells_nothing_from_a_closed_pack(self) -> None:
        self.earlier(0)
        closed = {item(n) for n in "GUARD_SWORD GUARD_LANCE GUARD_AXE DEVIL_SWORD DEVIL_LANCE TORCH_AXE".split()}
        closed |= {item(n) for n in "SWORD_ZANBATO LANCE_HORSESLAYER AXE_HALBERD WEIGHTED_NET MATADOR".split()}
        closed |= {item(n) for n in "SALT_LANCE SWORD_LANCEREAVER LANCE_AXEREAVER AXE_SWORDREAVER".split()}
        game = self.rest(0)
        for who in ("lord", "orsa", "kesh"):
            game.teach(who, 0, 1, 2)
        game.call("Rest_Dice", 6, 1)
        rolled = {game.call("Gear_RollStock", tier, 0, 0) & 0xFF for _ in range(40) for tier in (1, 2, 3)}
        self.assertGreater(len(rolled), 5)
        self.assertFalse(rolled & closed)

    def test_b36_the_shop_has_only_open_chants(self) -> None:
        for step, more in ((0, set()), (6, {"STAGEHANDS", "SCARS"})):
            with self.subTest(step):
                self.earlier(after_step(step))
                game = self.at("SHOP", 2)
                wait_page(game)
                seen = set()
                for seed in range(60):
                    game.write(game.place("gRun"), struct.pack("<I", seed))
                    game.write(game.place("gChants"), bytes(6))
                    game.write(game.place("gRest") + 39, bytes([2 + seed % 2 * 6]))  # what is rare comes late
                    game.call("Chants_ForSale")
                    seen |= {CHANTS[n] for n in game.read(game.place("gChants") + 3, 2)}
                self.assertEqual(seen, FIRST_CHANTS | more)

    def test_b36_beasts_that_were_never_beaten_do_not_turn_up(self) -> None:
        for done, more in (((), set()), (("BEAT_WINGED",), {6}), (("BEAT_HORNED",), {7})):
            with self.subTest(done):
                self.earlier(BAR[-1], done)
                game = self.at("ROAD", house="BEASTMASTER")
                self.assertEqual({n for n in range(1, 8) if game.call("Beast_IsOpen", n)}, {1, 2, 3, 4, 5} | more)

    def test_b37_something_opened_after_a_fight_can_turn_up_in_the_same_run(self) -> None:
        self.earlier(points=BAR[0] - 1)
        fight = self.run_bout()
        self.assertFalse(fight.call("Pack_IsOpen", NAMES.index("Stand Fast")))
        self.win(fight)
        self.assertTrue(fight.call("Pack_IsOpen", NAMES.index("Stand Fast")))

    def test_b36_legends_wait_until_fight_six_was_won_once(self) -> None:
        for done, titles in (((), "the road"), (("FIGHT_SIX",), "legend")):
            with self.subTest(done):
                self.earlier(BAR[-1], done)
                game = self.at("LEVEL", 7)
                wait_page(game)
                unit, mate = game.unit_address("lord"), game.place("gRun") + 24
                game.write(unit + 8, b"\x09")  # level
                game.write(mate + 2, b"\1\2")  # two names
                game.write(mate + 9, bytes([constant("JOB_HERO")]))
                game.write(unit + 4, struct.pack("<I", symbol("gClassData") + 84 * (constant("JOB_ASSASSIN") - 1)))
                self.assertEqual(bool(game.call("Promote_IsDue")), titles == "legend")


class Fighters(Unlocks):
    """Someone can join once both of their pasts and their class are open. A few come with a challenge."""

    def test_b36_everyone_comes_with_their_pasts_and_class(self) -> None:
        for step in range(len(BAR) + 1):
            with self.subTest(step):
                self.earlier(after_step(step))
                game = self.at("ROAD")
                for name, (job, opens) in FIGHTERS.items():
                    can = game.call("Unlock_LetsJoin", person_of(name), constant(f"JOB_{job}"))
                    self.assertEqual(bool(can), opens <= step, name)

    def test_b36_a_first_run_offers_only_the_first_twelve(self) -> None:
        self.earlier(0)
        first = {person_of(name) for name, (_, opens) in FIGHTERS.items() if opens == 0}
        self.assertEqual(len(first), 12)
        met = set()
        for seed in range(1, 11):
            game = self.at("FIGHTERS", 0, seed=seed)
            wait_page(game)
            offers = set(game.read(game.place("gOffers"), 5))
            self.assertEqual(len(offers), 5)
            met |= offers
        self.assertLessEqual(met, first)
        self.assertGreater(len(met), 9)
        for seed in range(1, 9):
            game = self.at("REST", 5, seed=seed)
            for _ in range(8):  # promotions come first
                if "Time for" in wait_page(game).title:
                    break
                game.press("A", 40)
            pick(game, "Recruit")
            wait_page(game, "joins")
            self.assertLessEqual(set(game.read(game.place("gRest") + 26, 3)), first)

    def test_b72_the_special_ones_come_with_their_challenge_alone(self) -> None:
        for challenge, (name, job) in SPECIAL.items():
            with self.subTest(name):
                for done, points in (((), BAR[-1]), ((challenge,), 0)):
                    self.earlier(points, done)
                    game = self.at("ROAD")
                    can = game.call("Unlock_LetsJoin", person_of(name), constant(f"JOB_{job}"))
                    self.assertEqual(bool(can), bool(done))


class FirstPages(Unlocks):
    def test_b38_a_closed_house_says_what_opens_it_and_how_far_that_is(self) -> None:
        self.earlier(points=5, told=(0xFFFFFFFF,) * 4)
        game = self.new_run()
        go_to(game, "Beastmaster")
        seen = wait_page(game)
        self.assertIn("8", " ".join(seen.about))
        self.assertIn("5", " ".join(seen.about))
        game.screenshot("unlocks_house")
        game.press("A", 20)
        self.assertEqual(self.step(game), "HOUSE", "it can't be picked")
        self.assertEqual(too_long(game), [])
        pick(game, "Warlord")
        wait_page(game, "weapon")

    def test_b37_a_house_that_the_bar_opened_can_be_picked_in_the_next_run(self) -> None:
        for house, step in HOUSE_STEPS.items():
            with self.subTest(house):
                self.earlier(points=after_step(step), told=(0xFFFFFFFF,) * 4)
                game = self.new_run()
                pick(game, house)
                wait_page(game, "weapon")

    def test_b38_a_closed_past_says_what_opens_it_and_cannot_be_picked(self) -> None:
        self.earlier(points=15, told=(0xFFFFFFFF,) * 4)  # step 3: Thief
        game = self.at("PAST", 0)
        for past, step in PAST_STEPS.items():
            seen = go_to(game, past)
            if step <= 3:
                continue
            self.assertIn(str(BAR[step - 1]), seen.about[0], past)
            self.assertIn("15", seen.about[0])
            self.assertEqual(too_long(game), [])
            game.press("A", 10)
            self.assertEqual(self.step(game), "PAST")
        go_to(game, "Priest")
        game.screenshot("unlocks_past")
        pick(game, "Thief")
        game.wait(60)
        self.assertNotEqual(self.step(game), "PAST")


class TheList(Unlocks):
    """All unlocks, on a page from the team's"""

    def open_list(self, points: int, done: tuple[str, ...] = (), **more: Any) -> Day:
        self.earlier(points, done, told=(0xFFFFFFFF,) * 4, **more)
        game = self.at("SHOP", 1)
        wait_page(game)
        game.press("S", 20)
        pick(game, "Pasts")
        pick(game, "Unlocks")
        wait_page(game, "Unlocks")
        return game

    def test_b38_every_step_and_every_challenge_is_there(self) -> None:
        rows = all_rows(self.open_list(0))
        steps = ["Spear", "Beastmaster", "Thief", "Hexer", "Standard Bearer", "Brawler", "No Escape", "Enchanter"]
        steps += ["Crowdpleaser", "Scholar", "Priest"]
        for row, name, points in zip(rows, steps, BAR, strict=False):
            self.assertIn(name, row)
            self.assertIn(f"0 of {points}", row)
        for name in ("Vidofnir", "Gleipnir", "Ivaldi", "Latona", "Sieglinde", "Dragonstone", "Shields Up", "Arm Me"):
            self.assertTrue([row for row in rows if name in row], name)
        for name in ("Season Tickets", "Broken Chain", "Dunmar", "Winged", "Horned", "Legends"):
            self.assertTrue([row for row in rows if name in row], name)
        self.assertEqual(len(rows), len(BAR) + 17)

    def test_b38_what_comes_with_a_step_and_what_a_challenge_asks(self) -> None:
        game = self.open_list(0)
        for row, about in (
            ("Hexer", ("Troublemakers", "Firebomb", "Stagehands")),
            ("Brawler", ("Death Wish", "Firewater", "Scars", "Yoke")),
            ("Ivaldi", ("roar at 10",)),
            ("Latona", ("three",)),
        ):
            seen = go_to(game, row)
            for words in about:
                self.assertIn(words, " ".join(seen.about), row)

    def test_b38_how_far_it_is(self) -> None:
        game = self.open_list(10, ("FULL_ROAR",), spared=3)
        rows = all_rows(game)
        row = {name: next(row for row in rows if name in row) for name in ("Spear", "Beastmaster", "Thief", "Ivaldi")}
        self.assertIn("Open", row["Spear"])
        self.assertIn("Open", row["Beastmaster"])
        self.assertIn("10 of 14", row["Thief"])
        self.assertIn("Open", row["Ivaldi"])
        self.assertTrue([row for row in rows if "3 of 5" in row], "captains spared")
        go_to(game, "Thief")
        game.screenshot("unlocks_list")

    def test_b38_no_line_runs_out_of_its_room(self) -> None:
        for points in (0, 79):
            game = self.open_list(points, spared=4)
            for _ in range(len(BAR) + 17):
                self.assertEqual(too_long(game), [])
                game.press("D", 6)


class News(Unlocks):
    def after_a_win(self, points: int, **more: Any) -> BuildFight:
        self.earlier(points, **more)
        fight = self.run_bout()
        self.win(fight)
        return fight

    def test_b37_no_page_between_fights_says_what_has_opened(self) -> None:
        fight = self.after_a_win(20)
        self.assertTrue(fight.call("Pack_IsOpen", NAMES.index("Troublemakers")), "it is open all the same")
        self.assertNotIn("open", wait_page(fight).title)
        fight.power_cycle()
        fight.leave_title()
        self.assertNotIn("open", wait_page(fight).title)
        self.assertEqual(fight.known().told, (0, 0, 0, 0), "it still has to be told")

    def test_b37_the_end_of_a_run_tells_what_its_fights_opened(self) -> None:
        self.earlier(20, told=(0b111111, 0, 0, 0))  # all that the first three steps opened
        fight = self.run_bout()
        self.win(fight)
        fight.power_cycle()
        fight.leave_title()
        self.assertNotIn("open", wait_page(fight).title)
        fight = self.lost_run(21, told=(0b111111, 0, 0, 0))
        self.assertIn("open", self.after_the_summary(fight).title)
        rows = all_rows(fight)
        for name in ("Hexer", "Troublemakers", "Firebomb", "Stagehands"):
            self.assertTrue([row for row in rows if name in row], name)
        self.assertFalse([row for row in rows if "Spear" in row], "told before")
        self.assertEqual(too_long(fight), [])
        go_to(fight, "Hexer")
        fight.screenshot("unlocks_news")

    def lost_run(self, points: int, done: tuple[str, ...] = (), **more: Any) -> BuildFight:
        self.earlier(points, done, **more)
        fight = self.run_bout()
        self.lose(fight)
        return fight

    def test_b37_it_is_told_once(self) -> None:
        fight = self.lost_run(2)
        self.assertIn("open", self.after_the_summary(fight).title)
        self.leave_title(fight)
        self.assertIn("house", wait_page(fight).title)
        fight.power_cycle()
        fight.leave_title()
        self.assertIn("house", wait_page(fight).title)

    def test_b37_a_run_given_up_from_the_title_is_told_as_the_next_begins(self) -> None:
        fight = self.after_a_win(20)
        wait_page(fight)
        fight.power_cycle()
        fight.start_run()  # with Select held, which throws the old one away
        self.assertIn("open", wait_page(fight).title)
        self.assertTrue([row for row in all_rows(fight) if "Hexer" in row])

    def test_b37_the_end_names_the_challenge_that_opened_something(self) -> None:
        fight = self.lost_run(10, ("FULL_ROAR", "NOBODY_FELL"))
        self.after_the_summary(fight)
        for row, words in (("Ivaldi", "Win a fight with the roar at 10."), ("Shields Up", "nobody of yours falls")):
            seen = go_to(fight, row)
            self.assertIn(words, " ".join(seen.about), row)
            self.assertEqual(too_long(fight), [])
        fight.screenshot("unlocks_news_challenge")
        self.assertIn("8 points", " ".join(go_to(fight, "Beastmaster").about))

    def test_b38_everything_at_once_fits_on_the_last_page(self) -> None:
        fight = self.lost_run(BAR[-1], CHALLENGES)
        seen = self.after_the_summary(fight)
        locks = len(BAR) + len(CHALLENGES)
        self.assertGreater(seen.count, locks)
        for _ in range(seen.count):
            self.assertEqual(too_long(fight), [])
            fight.press("D", 6)

    def test_b37_nothing_new_is_no_page(self) -> None:
        fight = self.after_a_win(9, told=(0xFFFFFFFF,) * 4)
        self.assertNotIn("open", wait_page(fight).title)

    def test_b38_the_end_of_a_run_shows_the_bar(self) -> None:
        for points, opened in ((9, False), (12, True)):
            with self.subTest(points):
                self.earlier(points, told=(0b1111, 0, 0, 0))
                fight = self.run_bout()
                self.lose(fight)
                seen = self.after_the_summary(fight)
                text = " ".join(all_rows(fight))
                self.assertEqual("Thief" in text and "Junk Heap" in text, opened)
                self.assertIn(f"{points + 2} of {21 if opened else 14}", text)
                self.assertEqual(too_long(fight), [])
                fight.screenshot(f"unlocks_end_{points}")
                self.assertTrue(seen)
                self.leave_title(fight)
                self.assertEqual(self.step(fight), "HOUSE")
                self.assertIn("house", wait_page(fight).title)

    def after_the_summary(self, fight: BuildFight) -> Page:
        """First what became of everyone, then the bar"""
        for _ in range(40):
            if page(fight):
                break
            fight.press("A", 10)
        self.assertIn("ends", wait_page(fight).title)
        fight.press("A", 20)
        seen = wait_page(fight)
        self.assertNotIn("ends", seen.title)
        return seen

    def test_b71_giving_up_in_the_arena_counts_if_a_fight_was_finished(self) -> None:
        for won, worth in ((0, 0), (1, 2)):
            with self.subTest(won):
                self.earlier(points=9, told=(0b1111, 0, 0, 0))
                fight = self.run_bout(won)
                fight.order("Give up")
                fight.wait(240)  # until the question is written
                fight.press("L", 10)
                fight.press("A", 10)
                self.after_the_summary(fight)
                self.assertIn(f"{9 + worth} of 14", " ".join(all_rows(fight)))
                self.leave_title(fight)
                self.assertEqual(fight.known().points, 9 + worth)

    def test_b38_a_fixed_fight_shows_nothing(self) -> None:
        self.earlier(9)
        fight = BuildFight.start("first")
        self.addCleanup(fight.close)
        self.lose(fight)
        while fight.map_is_up():
            fight.press("A", 10)
            self.assertIsNone(page(fight))
        fight.wait(100)
        self.assertIsNone(page(fight))
        self.assertEqual(fight.known().points, 9)


class FirstRun(Unlocks):
    def test_b36_the_first_run_begins_without_a_chant_and_gets_it_after_fight_one(self) -> None:
        self.earlier(0, ended=0)
        game = self.at("CHANT", 0)
        for _ in range(60):
            if self.step(game) == "ROAD":
                break
            game.wait(5)
        self.assertEqual(self.step(game), "ROAD")
        self.assertIsNone(page(game))
        fight = self.run_bout()
        self.win(fight)
        rows = all_rows(self.found(fight, "Chant"))
        self.assertEqual(len(rows), 3)
        fight.press("A", 20)
        say_yes(fight)
        self.assertNotIn("Chant", wait_page(fight).title)
        self.assertNotEqual(fight.read(fight.place("gChants"), 1), b"\0")

    def found(self, fight: BuildFight, title: str) -> BuildFight:
        wait_page(fight, title)
        return fight

    def test_b36_only_the_very_first(self) -> None:
        self.earlier(4, told=(0xFFFFFFFF,) * 4)
        game = self.at("CHANT", 0)
        self.assertIn("Chant", wait_page(game).title)


if __name__ == "__main__":
    unittest.main()
