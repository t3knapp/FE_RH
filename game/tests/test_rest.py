"""What follows a won bout, in the real game: levels, rewards and the rest action.
B5, B10, B20, B21, B29, B30, B40, B50, B68, B69, B70 and B97."""

import re
import unittest

from fighting import Fight
from resting import Rest, all_rows, coins, go_to, hold, pick, rack, wait_page, wait_past

from game import CHARACTER, STEPS, TITLE, UNIT, Game, Unit, constant, symbol

STEEL_SWORD, STEEL_AXE = 0x03, 0x20
VULNERARY = 0x6C
HURT, HEALTH, RANKS = 0, 0x13, 0x28
NAMED, BIG_BOUT = 9, 6  # its place in struct Run, and the stop
DEAD_AND_GONE = b"\x05\0\0\0"
MATES, MATE = 24, 12  # in struct Run


class Resting(unittest.TestCase):
    def rest(self, step: str, won: int = 1, seed: int = 1, prize: str = "") -> Rest:
        game = Rest.at(step, won, seed, prize)
        self.addCleanup(game.close)
        return game

    def mate(self, game: Rest, place: int, field: int, value: int | None = None) -> int:
        at = game.place("gRun") + MATES + place * MATE + field
        if value is not None:
            game.write(at, bytes([value]))
        return game.read(at, 1)[0]


def gains(before: Unit, after: Unit) -> list[int]:
    return [b - a for a, b in zip(before.stats, after.stats, strict=True)]


def level(game: Rest, who: str) -> int:
    return game.read(game.unit_address(who) + 8, 1)[0]


class Levels(Resting):
    def test_b20_everyone_gains_one_level_the_hurt_too(self) -> None:
        game = self.rest("ROAD")  # as they were before
        before = {u.person: u for u in game.units("blue")}
        after_game = self.rest("LEVEL")
        wait_page(after_game)
        after = {u.person: u for u in after_game.units("blue")}
        self.assertEqual([level(after_game, who) for who in ("lord", "orsa", "kesh")], [2, 2, 2])
        for person, unit in after.items():
            self.assertEqual(unit.max_health, before[person].max_health + 1)
            self.assertEqual(sorted(gains(before[person], unit)), [0, 0, 1, 1, 1], "three stats, each once")

    def test_b21_a_stat_at_its_most_is_skipped(self) -> None:
        for seed in range(1, 7):
            game = self.rest("REST", seed=seed)
            wait_page(game)
            game.write(game.unit_address("kesh") + 0x14, bytes([31, 5, 31, 5, 5]))
            before = game.unit("kesh")
            pick(game, "Train")
            pick(game, "Kesh")
            wait_page(game, "Growing")
            self.assertEqual(gains(before, game.unit("kesh")), [0, 1, 0, 1, 1])

    def test_b21_the_class_decides_which_stats_are_likely(self) -> None:
        """Over 24 runs a Blade's speed (90) rises far more often than their defense (30)."""
        sums = [0] * 5
        for seed in range(1, 25):
            with Rest.at("LEVEL", seed=seed) as game:
                wait_page(game)
                sums = [a + b for a, b in zip(sums, game.unit("kesh").stats, strict=True)]
        base = [5, 5, 6, 1, 0]
        rises = [total - 24 * stat for total, stat in zip(sums, base, strict=True)]
        self.assertEqual(sum(rises), 24 * 3)
        self.assertGreater(rises[2], rises[3] + 5)

    def test_b30_a_third_of_their_health_comes_back(self) -> None:
        game = self.rest("REWARD", prize="TRAINING")
        wait_page(game)
        game.write(game.unit_address("orsa") + HEALTH, bytes([4]))
        self.to_next_level(game)
        orsa = game.unit("orsa")
        self.assertEqual(orsa.health, 4 + 1 + (orsa.max_health + 2) // 3)

    def test_b10_someone_who_fell_only_has_half(self) -> None:
        game = self.rest("REWARD", prize="TRAINING")
        wait_page(game)
        self.mate(game, 1, HURT, 1)
        self.to_next_level(game)
        orsa = game.unit("orsa")
        self.assertEqual(orsa.health, (orsa.max_health + 1) // 2)
        self.assertIn("Hurt", wait_page(game).rows[1])

    def test_b28_more_than_someone_may_carry_goes_to_the_rack(self) -> None:
        """Trading on the sand can fill hands."""
        game = self.rest("REWARD", prize="TRAINING")
        wait_page(game)
        hold(game, "kesh", (STEEL_SWORD, 9), (STEEL_SWORD, 8), (VULNERARY, 2), (STEEL_SWORD, 7))
        self.to_next_level(game)
        self.assertEqual(game.unit("kesh").items, [(STEEL_SWORD, 9), (STEEL_SWORD, 8), (VULNERARY, 2)])
        self.assertEqual(rack(game), [STEEL_SWORD])

    def to_next_level(self, game: Rest) -> None:
        """The run goes back a screen, with one more bout won."""
        game.write(game.place("gRun") + 4, bytes([STEPS.index("WON"), 2]))
        self.leave_lessons(game)
        wait_page(game, "Growing")

    def leave_lessons(self, game: Rest) -> None:
        pick(game, "everyone")
        wait_page(game, "Growing")
        game.press("A", 40)


class Purse(unittest.TestCase):
    def test_b29_the_purse_and_the_roar(self) -> None:
        for won, purse in ((0, 3), (3, 5), (7, 7)):
            with self.subTest(won=won), Rest() as game:
                game.wait(TITLE)
                game.start_run(1, "READY", won)
                game.wait_for_turn()
                for rival in list(game.units("red")):
                    game.write(symbol("gUnitArrayRed") + (rival.slot - 0x81) * UNIT + 12, DEAD_AND_GONE)
                roar = game.read(game.place("gCrowd"), 1)[0]
                game.act("lord", game.unit("lord").at, "Wait")
                for _ in range(60):
                    if coins(game):
                        break
                    game.press("A", 20)
                self.assertEqual(coins(game), purse + roar)


class Rewards(Resting):
    def test_b68_three_of_the_promised_kind_and_one_is_kept(self) -> None:
        for prize, title in (("RECRUIT", "Who joins"), ("TRAINING", "reward"), ("PACK", "reward")):
            with self.subTest(prize):
                seen = wait_page(self.rest("REWARD", prize=prize))
                self.assertIn(title, seen.title)
                self.assertEqual(len([row for row in seen.rows if "everyone" not in row or "lesson" in row]), 3)

    def test_b68_what_was_picked_is_handed_out(self) -> None:
        game = self.rest("REWARD", prize="CONSUMABLES")
        second = wait_page(game).rows[1].split(", ")[1]
        game.press("D", 5)
        game.press("A", 6)
        self.assertIn("Vulnerary", wait_page(game, "Who takes").about[0])
        pick(game, "Orsa")
        self.assertIn(second, wait_page(game, "Who takes").about[0])
        pick(game, "rack")
        wait_past(game, "REWARD")
        self.assertIn((VULNERARY, 3), game.unit("orsa").items)
        self.assertEqual(len(rack(game)), 1)

    def test_b68_the_player_names_what_a_big_bout_pays(self) -> None:
        for named, name in ((1, "recruit"), (2, "Training"), (3, "gear"), (5, "Consumables")):
            with self.subTest(name), Rest() as game:
                game.wait(TITLE)
                game.start_run(1, "NAME", 2, BIG_BOUT)
                self.assertIn("prize", wait_page(game).title)
                pick(game, name)
                wait_past(game, "NAME")
                self.assertEqual(game.read(game.place("gRun") + NAMED, 1)[0], named)

    def test_b68_and_a_big_bout_pays_it(self) -> None:
        for named, first in ((1, "Who joins you?"), (2, "A long lesson"), (5, "Vulnerary, ")):
            with self.subTest(named), Rest() as game:
                game.wait(TITLE)
                game.start_run(1, "LEVEL", 3, BIG_BOUT)
                wait_page(game, "Growing")
                game.write(game.place("gRun") + NAMED, bytes([named]))
                game.press("A", 6)
                wait_past(game, "LEVEL")
                seen = wait_page(game)
                self.assertIn(first, seen.title + seen.rows[0])

    def test_b97_someone_can_use_everything_in_a_pack(self) -> None:
        for seed in range(1, 7):
            with Rest.at("REWARD", won=8, seed=seed, prize="PACK") as game:
                for _ in range(3):
                    pack = wait_page(game).row
                    game.press("A", 6)
                    for _ in range(wait_page(game, pack).count - 1):
                        game.press("D", 5)
                        self.assertRegex(" ".join(wait_page(game).beside), "Noble|Orsa|Kesh|Anyone")
                    game.press("B", 6)
                    wait_page(game, "reward")
                    game.press("D", 5)

    def test_b97_a_team_with_one_kind_of_weapon_gets_no_better_ones(self) -> None:
        rare = re.compile("Silver|Kill|Brave")
        found: list[bool] = []
        for seed in range(1, 5):
            with Rest.at("LEVEL", seed=seed, prize="PACK") as game:
                wait_page(game, "Growing")
                game.write(game.unit_address("orsa") + RANKS, bytes([181, 0, 0, 0, 0, 0, 0, 0]))
                game.press("A", 6)
                wait_past(game, "LEVEL")
                found += [bool(rare.search(thing)) for thing in in_packs(game)]
        self.assertGreaterEqual(len(found), 24)
        self.assertLess(sum(found), len(found) // 5)

    def test_b5_the_same_seed_offers_the_same(self) -> None:
        one, two = (all_rows(self.rest("REWARD", won=5, seed=7, prize="PACK")) for _ in range(2))
        self.assertEqual(one, two)
        self.assertNotEqual(one, all_rows(self.rest("REWARD", won=5, seed=8, prize="PACK")))

    def test_b40_switching_off_offers_the_same_and_gives_nothing_twice(self) -> None:
        game = self.rest("REWARD", prize="CONSUMABLES")
        before = all_rows(game)
        again(game)
        self.assertEqual(all_rows(game), before)
        game.press("A", 6)
        wait_page(game, "Who takes")
        pick(game, "Orsa")
        left = wait_page(game, "Who takes").about[0]
        self.assertNotIn("Vulnerary", left)
        again(game)
        self.assertEqual(wait_page(game).about[0], left, "only the other half is left to hand out")
        pick(game, "Leave it")
        wait_past(game, "REWARD")
        self.assertEqual([i for i, _ in game.unit("orsa").items], [STEEL_AXE, VULNERARY])


def in_packs(game: Rest) -> list[str]:
    """Everything in the three packs that are laid out"""
    found = []
    for _ in range(3):
        found += wait_page(game).about[1].split(", ")
        game.press("D", 5)
    return found


def again(game: Rest) -> None:
    """Off and on, and back to where the run was."""
    game.power_cycle()
    game.leave_title()
    wait_page(game)


class Lessons(Resting):
    def test_b69_one_lesson_for_each_in_a_circuit(self) -> None:
        game = self.rest("REWARD", prize="TRAINING")
        pick(game, "long lesson")
        pick(game, "Kesh")
        wait_page(game, "Growing")
        self.assertEqual(level(game, "kesh"), 2)
        game.press("A", 6)
        wait_past(game, "REWARD")
        pick(game, "Train")
        go_to(game, "Kesh")
        game.press("A", 10)
        self.assertEqual(level(game, "kesh"), 2, "they had theirs")
        self.assertIn("lesson", wait_page(game).about[0])
        pick(game, "Orsa")
        wait_page(game, "Growing")
        self.assertEqual(level(game, "orsa"), 2)

    def test_b69_everyone_had_theirs_and_training_is_refused(self) -> None:
        game = self.rest("REST")
        wait_page(game)
        for place in range(3):
            self.mate(game, place, 1, 1)
        go_to(game, "Train")
        game.press("A", 10)
        self.assertEqual(wait_page(game).title, "Time for one thing")

    def test_b69_a_new_circuit_brings_new_lessons(self) -> None:
        game = self.rest("REST", won=4)
        wait_page(game)
        self.mate(game, 2, 1, 1)
        pick(game, "Train")
        pick(game, "Kesh")
        wait_page(game, "Growing")
        self.assertEqual(level(game, "kesh"), 2)

    def test_two_smaller_lessons_add_up_with_exp(self) -> None:
        game = self.rest("REWARD", prize="TRAINING")
        pick(game, "for two")
        pick(game, "Kesh")
        pick(game, "Orsa")
        wait_page(game, "Growing")
        exp = [game.read(game.unit_address(who) + 9, 1)[0] for who in ("lord", "orsa", "kesh")]
        self.assertEqual(exp, [0, 60, 60])

    def test_b40_a_lesson_is_not_lost_by_switching_off(self) -> None:
        game = self.rest("REWARD", prize="TRAINING")
        pick(game, "for two")
        pick(game, "Kesh")
        again(game)
        self.assertIn("lesson", wait_page(game).title)
        pick(game, "Kesh")
        self.assertEqual(game.read(game.unit_address("kesh") + 9, 1)[0], 60)
        pick(game, "Orsa")
        wait_page(game, "Growing")
        self.assertEqual(game.read(game.unit_address("orsa") + 9, 1)[0], 60)


class Action(Resting):
    def test_b70_one_action_and_the_shop_comes(self) -> None:
        game = self.rest("REST")
        self.assertEqual(all_rows(game), ["Recruit", "Train", "Patch up"])
        game.press("B", 10)
        wait_page(game, "Time for one thing")  # it can't be passed over by accident
        pick(game, "Patch up")
        wait_page(game, "All patched up")
        game.press("A", 6)
        wait_past(game, "REST")

    def test_b10_b70_patch_up_heals_everyone_and_clears_the_hurt(self) -> None:
        game = self.rest("REST")
        wait_page(game)
        game.write(game.unit_address("kesh") + HEALTH, bytes([1]))
        self.mate(game, 2, HURT, 1)
        pick(game, "Patch up")
        wait_page(game, "All patched up")
        self.assertEqual({u.health - u.max_health for u in game.units("blue")}, {0})
        self.assertEqual(self.mate(game, 2, HURT), 0)

    def test_b70_as_many_recruits_as_there_are_places(self) -> None:
        game = self.rest("REST")
        pick(game, "Recruit")
        seen = wait_page(game, "Who joins")
        self.assertEqual(len({row.split()[0] for row in seen.rows[:3]} - {"Noble", "Orsa", "Kesh"}), 3)
        first = seen.rows[0].split()[0]
        game.press("A", 6)
        wait_page(game, "Who joins")
        self.assertEqual(self.size(game), 4)
        self.assertEqual(level(game, first), 2)
        self.assertTrue(game.unit(first).items)

    def test_b50_with_four_someone_has_to_leave(self) -> None:
        game = self.rest("REST")
        pick(game, "Recruit")
        wait_page(game, "Who joins")
        game.press("A", 6)
        second = wait_page(game, "Who joins").rows[1].split()[0]
        pick(game, second)
        seen = wait_page(game, "Who leaves")
        self.assertNotIn("Noble", " ".join(all_rows(game)))
        self.assertEqual(seen.count, 3)
        pick(game, "Orsa")
        wait_page(game, "Who joins")
        self.assertEqual(self.size(game), 4)
        self.assertNotIn(constant("PID_ORSA"), [u.person for u in game.units("blue")])
        game.unit(second)

    def test_b50_nobody_joins_if_nobody_leaves(self) -> None:
        game = self.rest("REST")
        pick(game, "Recruit")
        wait_page(game, "Who joins")
        game.press("A", 6)
        pick(game, wait_page(game, "Who joins").rows[1].split()[0])
        wait_page(game, "Who leaves")
        before = [u.person for u in game.units("blue")]
        game.press("B", 6)
        wait_page(game, "Who joins")
        self.assertEqual([u.person for u in game.units("blue")], before)

    def test_b70_a_recruit_is_as_the_page_said(self) -> None:
        game = self.rest("REST", won=5)
        pick(game, "Recruit")
        seen = wait_page(game, "Who joins")
        name = seen.rows[0].split()[0]
        stats = [int(n) for n in re.findall(r"\d+", seen.about[0])]
        health, weapon = int(seen.beside[2].split()[1]), seen.beside[3]
        game.press("A", 6)
        wait_page(game, "Who joins")
        unit = game.unit(name)
        self.assertEqual((list(unit.stats), unit.max_health, unit.health), (stats, health, health))
        self.assertEqual(level(game, name), 6)
        self.assertTrue(weapon)
        self.assertEqual(unit.items[0][1] > 0, True)

    def test_b40_the_roll_is_the_same_after_switching_off(self) -> None:
        game = self.rest("REST")
        pick(game, "Recruit")
        wait_page(game, "Who joins")
        game.press("A", 6)
        before = all_rows(game)
        again(game)
        self.assertEqual(all_rows(game), before)
        self.assertEqual(self.size(game), 4)

    def size(self, game: Rest) -> int:
        return game.read(game.place("gRun") + 8, 1)[0]


class Vulnerary(unittest.TestCase):
    def test_b98_heals_a_third_of_whoever_drinks_it(self) -> None:
        with Fight.start("empty") as fight:
            for most, gained in ((17, 6), (30, 10), (43, 15)):
                fight.set("lord", max_health=most, health=1)
                fight.write(fight.unit_address("lord") + 30, bytes([STEEL_SWORD, 15, VULNERARY, 3, 0, 0]))
                fight.walk("lord", *fight.unit("lord").at)
                fight.choose("Item")
                fight.press("D", 15)
                fight.press("A", 30)
                fight.press("A", 400)
                self.assertEqual(fight.unit("lord").health, 1 + gained)
                self.assertEqual(fight.unit("lord").items[1], (VULNERARY, 2))
                fight.end_turn()


if __name__ == "__main__":
    unittest.main()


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
