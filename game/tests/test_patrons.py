"""Patrons, in the real game: B46 and B47, by the table in docs/arena/RUN.md."""

import struct
import unittest

from building import BuildFight
from resting import Rest, coins, go_to, hold, item, page, pick, rack, set_coins, too_long, wait_page, wait_past
from saving import Record
from test_boss_road import BOSSES

from game import DEAD, STEPS, TITLE, UNIT, Game, constant, symbol

PATRONS = ("NONE", "MERCHANT", "GENERAL", "WIDOW", "PHYSICIAN", "GAMBLER", "TRADER", "CENSOR")  # as in patrons.h
NAMES = {
    "MERCHANT": "The Wine Merchant",
    "GENERAL": "The Old General",
    "WIDOW": "The Widow",
    "PHYSICIAN": "The Physician",
    "GAMBLER": "The Gambler",
    "TRADER": "The Animal Trader",
    "CENSOR": "The Censor",
}
STATES = ("NONE", "DECLINED", "TAKEN", "KEPT", "BROKEN")
TAKE, LEAVE = "Take the deal", "Not this time"
KNOWN, GONE = 4, 0xFF  # promises kept to each of the run's three, in struct Deal
SEEDS = range(1, 60)
PURSE = 3  # in circuit 1
BIG = 6
SCRAP = 0x0203FE00  # memory nobody uses


class Bargain(Rest, BuildFight):
    """A run at any point of a deal"""

    @property
    def step(self) -> str:
        return STEPS[self.read(self.place("gRun") + 4, 1)[0]]

    def deal(self) -> tuple[str, str]:
        patron, state = self.read(self.place("gDeal"), 2)
        return PATRONS[patron], STATES[state]

    def comes(self, seed: int, won: int, stop: int = 0) -> str:
        """Who would make an offer in another run, before the bout after so many wins"""
        run = self.place("gRun")
        self.write(run, struct.pack("<I", seed))
        self.write(run + 5, bytes([won, stop]))
        return PATRONS[self.call("Patron_Comes")]


class PatronTest(unittest.TestCase):
    found: dict[tuple[str, int, int], int] = {}

    def start(self, step: str, won: int = 1, stop: int = 3, seed: int = 1, house: str = "") -> Bargain:
        game = self.game = Bargain()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.start_run(seed, step, won, stop, house=house)
        return game

    def seed_of(self, patron: str, won: int, stop: int) -> int:
        if (patron, won, stop) not in self.found:
            game = self.start("ROAD", won, stop)
            game.wait(60)
            seed = next((s for s in SEEDS if game.comes(s, won, stop) == patron), None)
            assert seed, f"{patron} never comes"
            self.found[patron, won, stop] = seed
        return self.found[patron, won, stop]

    def offer(self, patron: str, won: int = 1, stop: int = 3) -> Bargain:
        """This patron is making their offer."""
        game = self.start("PATRON", won, stop, self.seed_of(patron, won, stop))
        wait_page(game, NAMES[patron])
        return game

    def take(self, patron: str, won: int = 1, stop: int = 3, sits: str = "") -> Bargain:
        """The deal is taken, and it is the first turn of the bout."""
        game = self.offer(patron, won, stop)
        pick(game, TAKE)
        if sits:
            wait_page(game, "sits")
            pick(game, sits)
        wait_past(game, "PATRON")
        game.wait_for_turn()
        game.animations_off()
        return game

    def win(self, game: Bargain) -> None:
        """Every rival is gone, and the levels are up."""
        for unit in list(game.units("red")):
            game.write(symbol("gUnitArrayRed") + (unit.slot - 0x81) * UNIT + 12, b"\5\0\0\0")
        game.act("lord", game.unit("lord").at)
        for _ in range(80):
            if game.day_is_on():
                break
            game.press("A", 10)
        wait_page(game, "Growing")

    def outcome(self, game: Bargain) -> str:
        """What the patron says at the end"""
        game.press("A", 10)
        wait_past(game, "LEVEL")
        seen = wait_page(game, "The ")
        self.assertEqual(too_long(game), [])
        return " / ".join(seen.rows)

    def on(self, game: Bargain) -> None:
        pick(game, "Go on")


class Offer(PatronTest):
    def test_b46_goal_prize_and_cost_are_all_there_before_the_bout(self) -> None:
        words = {
            "MERCHANT": ("five turns", "12 coins", "8 coins"),
            "GENERAL": ("behind", "Prize: ", "one fewer"),
            "WIDOW": ("captain", "Prize: ", "roar"),
            "PHYSICIAN": ("Nobody falls", "healed", "patch"),
            "GAMBLER": ("Double", "twice", "rival"),
            "TRADER": ("beast", "four", "both sides"),
            "CENSOR": ("under 5", "Prize: ", "die"),
        }
        for patron, (goal, prize, cost) in words.items():
            with self.subTest(patron):
                game = self.offer(patron)
                seen = wait_page(game)
                self.assertEqual(seen.title, NAMES[patron])
                self.assertEqual(seen.count, 5, "all of it on one screen")
                self.assertIn(goal, seen.rows[0])
                self.assertIn(prize, seen.rows[1])
                self.assertIn(cost, seen.rows[2])
                self.assertEqual(seen.rows[3:], [TAKE, LEAVE])
                self.assertEqual(seen.row, LEAVE, "nobody takes a deal by pressing on")
                for _ in range(5):
                    self.assertEqual(too_long(game), [])
                    game.press("D", 6)
                    wait_page(game)
                game.screenshot(f"patron_{patron.lower()}")

    def test_b46_declining_changes_nothing(self) -> None:
        for patron in ("GAMBLER", "MERCHANT", "GENERAL"):
            with self.subTest(patron):
                game = self.offer(patron)
                before = game.read(game.place("gRun"), 84)[5:]
                units = list(game.units("blue"))
                rivals = self.waiting(game)
                pick(game, LEAVE)
                wait_past(game, "PATRON")
                self.assertEqual(game.read(game.place("gRun"), 84)[5:], before)
                self.assertEqual(list(game.units("blue")), units)
                game.wait_for_turn()
                self.assertEqual(len(list(game.units("red"))), rivals)
                self.assertEqual(len([u for u in game.units("blue") if not u.state & 8]), 3)
                roar = game.roar
                self.win(game)
                self.assertEqual(coins(game), PURSE + roar)
                game.press("A", 10)
                wait_past(game, "DEAL")
                self.assertFalse(wait_page(game).title.startswith("The "))

    def waiting(self, game: Bargain) -> int:
        game.call("Road_Muster", SCRAP - 0x100, 2, 3)
        return game.read(SCRAP - 0x100 + 2, 1)[0]

    def test_b46_b_declines_too(self) -> None:
        game = self.offer("MERCHANT")
        game.press("B", 6)
        wait_past(game, "PATRON")
        self.assertEqual(game.deal()[1], "DECLINED")

    def test_b46_at_most_three_different_ones_in_a_run_and_not_always(self) -> None:
        game = self.start("ROAD")
        game.wait(60)
        met, offers = set(), []
        for seed in range(1, 25):
            run = [game.comes(seed, won, (0, 3, BIG)[won % 3]) for won in range(9)]
            self.assertEqual((run[0], run[8]), ("NONE", "NONE"), "not before the first bout, nor the last")
            here = set(run) - {"NONE"}
            self.assertLessEqual(len(here), 3)
            for won in (2, 5):
                self.assertNotIn(run[won], ("GAMBLER", "TRADER"), "a big bout is hard enough")
            met |= here
            offers.append(7 - run[1:8].count("NONE"))
        self.assertEqual(met, set(NAMES))
        self.assertTrue(3.5 <= sum(offers) / len(offers) <= 5.5, offers)

    def test_b46_b100_the_crowdpleaser_meets_nobody_who_asks_for_what_they_dont_have(self) -> None:
        game = self.start("ROAD", house="CROWDPLEASER")
        game.wait(60)
        met = {game.comes(seed, won, (0, 3, BIG)[won % 3]) for seed in range(1, 25) for won in range(9)}
        self.assertEqual(met - {"NONE"}, set(NAMES) - {"PHYSICIAN", "CENSOR"})

    def test_b47_b100_the_cold_crowd_never_takes_their_last_point(self) -> None:
        for left, expected in ((5, 4), (1, 1)):
            with self.subTest(left):
                game = self.start("ROAD", house="CROWDPLEASER")
                game.wait(60)
                game.write(game.place("gDeal") + 3, b"\1")
                game.write(game.place("gBar") + 1, bytes([left]))
                game.call("Run_Save")
                game.power_cycle()
                game.leave_title()
                game.wait_for_turn()
                self.assertEqual(game.roar, expected)
                self.assertEqual({u.health for u in game.units("blue")}, {expected})

    def test_b46_none_in_the_very_first_run(self) -> None:
        seed = self.seed_of("MERCHANT", 1, 3)
        game = Bargain()
        game.record = Record()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.start_run(seed, "ROAD", 1)
        game.wait(60)
        self.assertEqual(game.comes(seed, 1, 3), "NONE")

    def test_b46_b40_switching_off_brings_the_same_offer(self) -> None:
        game = self.offer("WIDOW")
        rows = wait_page(game).rows
        game.power_cycle()
        game.leave_title()
        self.assertEqual(wait_page(game, "The Widow").rows, rows)

    def test_b46_it_can_be_read_again_in_the_bout(self) -> None:
        game = self.take("MERCHANT")
        game.order("Guide", "Deal")
        seen = wait_page(game, NAMES["MERCHANT"])
        self.assertIn("five turns", seen.rows[0])
        self.assertNotIn(TAKE, seen.rows)
        game.screenshot("patron_in_the_bout")
        game.press("B", 60)
        self.assertTrue(game.is_our_turn())


class Merchant(PatronTest):
    def test_b47_in_time_he_pays_twelve(self) -> None:
        game = self.take("MERCHANT")
        self.turn(game, 5)
        roar = game.roar
        self.win(game)
        self.assertEqual(coins(game), PURSE + roar, "not before his page")
        self.assertIn("12 coins", self.outcome(game))
        self.assertEqual(coins(game), PURSE + roar + 12)

    def turn(self, game: Bargain, number: int) -> None:
        game.write(symbol("gPlaySt") + 0x10, struct.pack("<H", number))

    def test_b47_the_falling_floor_ends_turn_five_in_time(self) -> None:
        for falls, state in ((True, "KEPT"), (False, "BROKEN")):
            with self.subTest(falls=falls):
                game = self.take("MERCHANT")
                for who in ("lord", "orsa", "kesh"):
                    game.set(who, health=60, max_health=60, defense=30, resistance=30, power=0)
                self.turn(game, 5)
                last, *others = game.units("red")  # the captain stays, or theirs is over already
                for unit in others:
                    game.write(game.unit_address_of(unit.slot) + 12, b"\5\0\0\0")
                rival = game.unit_address_of(last.slot)
                game.write(rival + 0x13, b"\1")
                game.write(rival + 0x30, bytes([0x52]))  # asleep, so they stay
                if falls:
                    x, y = last.at
                    game.write(game.place("gMarkedRows") + 4 * y, struct.pack("<I", 1 << x))
                game.point(*game._empty_spot())
                game.press("A", 40)
                game.choose("End")
                for _ in range(300):
                    if game.day_is_on() or game.turn == 6:
                        break
                    game.press("A", 10)
                game.wait(30)
                self.assertEqual(game.day_is_on(), falls)
                self.assertEqual(game.deal(), ("MERCHANT", state))

    def test_b47_too_late_costs_eight(self) -> None:
        game = self.take("MERCHANT")
        self.turn(game, 6)
        set_coins(game, 10)
        roar = game.roar
        self.win(game)
        self.assertIn("8 coins", self.outcome(game))
        self.assertEqual(coins(game), 10 + PURSE + roar - 8)

    def test_b47_with_too_few_coins_he_takes_the_dearest_weapon_but_no_relic(self) -> None:
        game = self.take("MERCHANT")
        self.turn(game, 6)
        hold(game, "orsa", (item("AXE_GARM"), 255), (item("AXE_STEEL"), 5))
        hold(game, "kesh", (item("SWORD_STEEL"), 5), (item("SWORD_KILLER"), 5))
        game.roar = 0
        self.win(game)
        self.outcome(game)
        self.assertEqual(coins(game), PURSE)
        self.assertEqual([i for i, _ in game.unit("kesh").items], [item("SWORD_STEEL")])
        self.assertEqual([i for i, _ in game.unit("orsa").items], [item("AXE_GARM"), item("AXE_STEEL")])

    def test_b47_b40_switched_off_on_his_page_he_pays_once(self) -> None:
        game = self.take("MERCHANT")
        self.win(game)
        words = self.outcome(game)
        has = coins(game)
        for _ in range(2):
            game.power_cycle()
            game.leave_title()
            self.assertEqual(" / ".join(wait_page(game, "The Wine").rows), words)
            self.assertEqual(coins(game), has)
        self.on(game)
        wait_past(game, "DEAL")
        self.assertEqual(coins(game), has)


class General(PatronTest):
    def test_b47_one_stays_behind_and_a_charm_is_the_prize(self) -> None:
        game = self.offer("GENERAL")
        prize = wait_page(game).rows[1].removeprefix("Prize: ")
        pick(game, TAKE)
        seen = wait_page(game, "sits")
        self.assertEqual([r.split()[0] for r in seen.rows], ["Orsa", "Kesh"], "never the noble")
        self.assertEqual(too_long(game), [])
        game.screenshot("patron_who_sits_out")
        pick(game, "Orsa")
        wait_past(game, "PATRON")
        game.wait_for_turn()
        self.assertTrue(game.unit("orsa").state & 8)
        self.assertEqual(game.call("Build_CountUp", 0), 2)
        self.win(game)
        self.assertEqual(
            {u.person for u in game.units("blue")}, {constant(f"PID_{n}") for n in ("LORD", "ORSA", "KESH")}
        )
        self.assertIn(prize, self.outcome(game))
        self.on(game)
        self.assertIn(prize, wait_page(game, "Who takes").about[0])


class Widow(PatronTest):
    def test_b47_without_mercy_she_gives_a_rare_weapon(self) -> None:
        game = self.offer("WIDOW")
        prize = wait_page(game).rows[1].removeprefix("Prize: ")
        pick(game, TAKE)
        wait_past(game, "PATRON")
        game.wait_for_turn()
        self.win(game)
        self.assertIn(prize, self.outcome(game))
        self.assertEqual(game.deal(), ("WIDOW", "KEPT"))
        self.on(game)
        wait_page(game, "Who takes")
        given = game.read(game.place("gRest"), 1)[0]
        self.assertEqual(game.call("Gear_TierOf", given), 3)

    def test_b47_mercy_costs_a_point_of_roar_in_the_next_bout_only(self) -> None:
        game = self.take("WIDOW")
        self.spare_the_captain(game)
        self.win(game)
        self.assertIn("roar", self.outcome(game))
        self.assertEqual(game.deal(), ("WIDOW", "BROKEN"))
        self.assertEqual(rack(game), [])
        for expected in (2, 3):
            self.next_bout(game)
            self.assertEqual(game.roar, expected)
            self.win(game)

    def next_bout(self, game: Bargain) -> None:
        """Straight on from the rest, without its screens"""
        game.write(game.place("gRun") + 4, bytes([STEPS.index("ROAD")]))
        game.call("Run_Save")
        game.power_cycle()
        game.leave_title()
        game.wait_for_turn()
        game.animations_off()

    def spare_the_captain(self, game: Bargain) -> None:
        x, y = game.unit("orsa").at
        spot = next(
            s
            for s in ((x + 1, y), (x, y + 1), (x - 1, y))
            if game.terrain(*s) == game.terrain(x, y) and s not in {u.at for u in game.units()}
        )
        game.stand("captain", spot)
        game.set("captain", health=1, defense=0, speed=0)
        game.aim("orsa", (x, y), "captain")
        game.dice("hit")
        game.press("A", 30)
        for _ in range(200):
            if game.find_proc("sProc_Menu"):
                break
            game.wait(5)
        game.wait(20)
        game.choose("Spare them")
        game.wait(60)
        game.screenshot("patron_promise_broken")
        game.settle()

    def test_b47_she_stays_away_where_nobody_could_be_spared(self) -> None:
        game = self.start("ROAD", 2, BIG)
        game.wait(60)
        game.write(game.place("gRecord"), struct.pack("<I", 9))  # other bosses than those of a first run
        met = {"BEAST_PIT": 0, "COLLECTOR": 0}
        for seed in SEEDS:
            widow = game.comes(seed, 2, BIG) == "WIDOW"
            game.call("Road_StopAt", SCRAP, 1, BIG)
            boss = BOSSES[game.read(SCRAP + 4, 1)[0]]
            met[boss] += widow
        self.assertEqual(met["BEAST_PIT"], 0)
        self.assertGreater(met["COLLECTOR"], 0)


class Physician(PatronTest):
    def test_b47_nobody_fell_and_everyone_is_healed(self) -> None:
        game = self.take("PHYSICIAN")
        for who in ("lord", "orsa", "kesh"):
            game.set(who, health=1)
        self.win(game)
        self.assertLess(game.unit("orsa").health, game.unit("orsa").max_health)
        self.outcome(game)
        self.assertTrue(all(u.health == u.max_health for u in game.units("blue")))

    def test_b47_someone_fell_and_there_is_no_patching_up_at_the_next_rest(self) -> None:
        game = self.take("PHYSICIAN")
        game.roar = 10
        self.fall(game, "kesh")
        self.win(game)
        self.assertIn("patch", self.outcome(game))
        self.on(game)
        self.go_to_rest(game)
        pick(game, "Patch up")
        self.assertEqual(wait_page(game).title, "Time for one thing", "refused")
        self.assertIn("Physician", " ".join(wait_page(game).about))
        self.assertEqual(too_long(game), [])

    def fall(self, game: Bargain, who: str) -> None:
        game.set(who, health=0)
        game.call("Fighter_Falls", game.unit_address(who), 0, 1)

    def go_to_rest(self, game: Bargain) -> None:
        for _ in range(60):
            seen = page(game)
            if game.step == "REST" and seen and "Time for" in seen.title:
                return
            if seen:
                last = next((r for r in seen.rows if r == "Leave it behind"), "")
                pick(game, last) if last else game.press("A", 8)
            game.wait(8)
        raise AssertionError("never came to the rest")


class Gambler(PatronTest):
    def test_b47_one_more_rival_and_twice_the_pay(self) -> None:
        game = self.offer("GAMBLER")
        game.call("Road_Muster", SCRAP - 0x100, 2, 3)
        usual = game.read(SCRAP - 0x100 + 2, 1)[0]
        pick(game, TAKE)
        wait_past(game, "PATRON")
        game.wait_for_turn()
        rivals = list(game.units("red"))
        self.assertEqual(len(rivals), usual + 1)
        self.assertEqual(len({u.at for u in rivals}), usual + 1)
        plain = [u for u in rivals[1:usual]]
        self.assertGreater(rivals[usual].max_health, sum(u.max_health for u in plain) / len(plain))
        roar = game.roar
        self.win(game)
        self.outcome(game)
        self.assertEqual(coins(game), 2 * (PURSE + roar))


class Trader(PatronTest):
    def test_b47_a_beast_comes_on_turn_three_and_the_next_roll_has_four(self) -> None:
        game = self.take("TRADER")
        beast = constant("PID_RIVAL_BEAST")
        for who in ("lord", "orsa", "kesh"):
            game.set(who, health=60, max_health=60, defense=30, power=0, resistance=30)
        before = {u.slot for u in game.units("red")}
        game.pass_turn()
        self.assertEqual({u.slot for u in game.units("red")}, before)
        game.pass_turn()
        new = [u for u in game.units("red") if u.slot not in before]
        self.assertEqual([u.person for u in new], [beast])
        self.assertEqual(game.read(game.unit_address_of(new[0].slot) + 0x30, 1)[0] & 15, 4, "it attacks both sides")
        self.assertTrue(new[0].items)
        game.screenshot("patron_beast")
        game.pass_turn()
        self.assertEqual(len([u for u in game.units("red") if u.slot not in before]), 1, "only one")
        self.win(game)
        self.assertIn("four", self.outcome(game))
        self.on(game)
        Physician.go_to_rest(self, game)  # type: ignore[arg-type]
        pick(game, "Recruit")
        seen = wait_page(game, "Who joins")
        self.assertEqual(seen.count, 5)
        game.power_cycle()
        game.leave_title()
        self.assertEqual(wait_page(game, "Who joins").count, 5)
        for _ in range(3):
            game.press("D", 5)
        fourth = wait_page(game).row.split()[0]
        game.screenshot("patron_four_recruits")
        pick(game, fourth)
        self.assertIn(fourth, [name(game, u.person) for u in game.units("blue")])

    def test_b47_the_beast_starts_afresh_in_the_place_of_a_fallen_rival(self) -> None:
        game = self.take("TRADER")
        for who in ("lord", "orsa", "kesh"):
            game.set(who, health=60, max_health=60, defense=30, power=0, resistance=30)
        first, second = [game.unit_address_of(u.slot) for u in list(game.units("red"))[:2]]
        record = game.call("Fighter_Of", first)
        size = game.call("Fighter_Of", second) - record
        game.set("captain", health=0)
        game.call("Fighter_Falls", first, game.unit_address("orsa"), 0)
        game.write(record, b"\1" * size)  # all that can trouble someone
        game.pass_turn()
        game.pass_turn()
        beast = next(u for u in game.units("red") if u.person == constant("PID_RIVAL_BEAST"))
        self.assertEqual(game.unit_address_of(beast.slot), first)
        self.assertEqual(game.read(record, size), bytes(size))


def name(game: Game, person: int) -> str:
    from game import names

    key = next(k for k, n in names()["constants"].items() if k.startswith("PID_") and n == person)
    return key.removeprefix("PID_").capitalize()


class Censor(PatronTest):
    def test_b47_a_quiet_win_pays_a_charm_and_a_loud_one_nothing(self) -> None:
        for roar, state in ((4, "KEPT"), (5, "BROKEN")):
            with self.subTest(roar):
                game = self.take("CENSOR")
                game.roar = roar
                self.win(game)
                words = self.outcome(game)
                self.assertEqual(game.deal()[1], state)
                self.on(game)
                if state == "KEPT":
                    wait_page(game, "Who takes")
                else:
                    self.assertNotIn("Prize", words)
                    wait_past(game, "DEAL")
                    self.assertNotIn("Who takes", wait_page(game).title)

    def test_b47_whoever_falls_dies_however_loud_it_is(self) -> None:
        game = self.take("CENSOR")
        game.roar = 10
        game.set("kesh", health=0)
        game.call("Fighter_Falls", game.unit_address("kesh"), 0, 1)
        self.assertTrue(game.unit("kesh").state & DEAD)


class Memory(PatronTest):
    def test_b47_a_broken_promise_and_they_are_gone_for_the_run(self) -> None:
        game = self.start("ROAD")
        game.wait(60)
        seed = next(
            s
            for s in SEEDS
            if len({game.comes(s, w, 0 if w % 3 == 0 else 3) for w in (1, 3, 4)}) == 1 and game.comes(s, 1, 3) != "NONE"
        )
        patron = game.comes(seed, 1, 3)
        known = game.place("gDeal") + KNOWN
        for place in range(3):
            game.write(known, bytes([0, 0, 0]))
            game.write(known + place, bytes([GONE]))
            if game.comes(seed, 1, 3) != patron:
                break
        else:
            self.fail("they still come")
        for won in (1, 3, 4, 6, 7):
            self.assertNotEqual(game.comes(seed, won, 0 if won % 3 == 0 else 3), patron)

    def test_b47_what_became_of_it_is_remembered(self) -> None:
        for turn, expected in ((5, 1), (6, GONE)):
            game = self.take("MERCHANT")
            game.write(symbol("gPlaySt") + 0x10, struct.pack("<H", turn))
            self.win(game)
            self.outcome(game)
            self.assertEqual(sorted(game.read(game.place("gDeal") + KNOWN, 3)), [0, 0, expected])

    def test_b47_after_two_kept_promises_the_third_offer_is_better(self) -> None:
        game = self.offer("MERCHANT")
        game.write(game.place("gDeal") + KNOWN, bytes([2, 2, 2]))
        game.press("D", 6)  # says it again
        go_to(game, "Prize")
        self.assertIn("22 coins", wait_page(game).row)
        self.assertEqual(too_long(game), [])
        pick(game, TAKE)
        wait_past(game, "PATRON")
        game.wait_for_turn()
        roar = game.roar
        self.win(game)
        self.outcome(game)
        self.assertEqual(coins(game), PURSE + roar + 22)


if __name__ == "__main__":
    unittest.main()
