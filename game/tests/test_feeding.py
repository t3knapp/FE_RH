"""The Beastmaster between fights: the pack, meals, forms, recruits and rewards. B1, B63, B64, B65, B96."""

import struct
import unittest

from building import BuildFight, BuildTest
from fighting import Fight
from keeping import BIG, FORMS, KINDS, BeastFight, claws, diet, feed, kind_of, mate, tier
from resting import Page, Rest, all_rows, go_past, go_to, hold, item, pick, rack, set_coins, too_long, wait_page
from test_loot import STEEL_SWORD
from test_run import RunTest
from test_twins import MATE, MATES

from game import HOUSES, TITLE, Game, constant, symbol

SWORD, LANCE, AXE = 0x03, 0x16, 0x20
LEVEL = 8  # in struct Unit


class Day(Rest, Fight):
    """The noble, a Hound and a Spider on the day after a fight"""


class Keeper(unittest.TestCase):
    def rest(self, step: str = "REST", won: int = 1, seed: int = 1, stop: int = 0) -> Day:
        game = Day()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.start_run(seed, step, won, stop, house="BEASTMASTER")
        wait_page(game)
        self.game = game
        self.hound, self.spider = (u.person for u in list(game.units("blue"))[1:])
        return game

    def pack(self) -> list[str]:
        return [kind_of(u.job) for u in self.game.units("blue")][1:]

    def who(self, person: int) -> str:
        """The name that game.unit() knows them by"""
        return names()[person]

    def hand_out(self, *things: int) -> Page:
        """The first screen after a fight, with these found on the sand"""
        game = self.rest("LEVEL")
        for i, thing in enumerate(things):
            game.write(game.place("gRest") + i * 2, bytes([thing, 20]))
        game.press("A", 6)
        return wait_page(game, "Who takes")

    def next_day(self) -> Page:
        pick(self.game, "Patch")
        wait_page(self.game, "patched")
        self.game.press("A", 40)
        return wait_page(self.game)


def names() -> dict[int, str]:
    from game import names as built

    return {n: name[4:].lower() for name, n in built()["constants"].items() if name.startswith("PID_")}


class Start(RunTest):
    def to_fighters(self, seed: int = 1) -> Game:
        game = self.begin(seed)
        wait_page(game, "house")
        pick(game, "Beastmaster")
        go_past(game, "Who are")
        wait_page(game, "weapon")
        game.press("A", 6)
        self.wait_for("PAST")
        game.press("A", 6)
        self.wait_for("FIGHTERS")
        return game

    def test_b1_b63_the_beastmaster_is_offered_five_beasts(self) -> None:
        game = self.to_fighters()
        seen = wait_page(game)
        for kind, row in zip(KINDS[:5], seen.rows, strict=True):
            self.assertIn(kind, row)
        self.assertEqual(len(set(self.offers())), 5)
        tricks = set()
        for i in range(5):
            now = wait_page(game)
            tricks.add(now.about[0])
            self.assertTrue(all(now.about))
            game.screenshot(f"beast_offer_{i}")
            game.press("D", 4)
        self.assertEqual(len(tricks), 5, "each says what its trick is")
        game.press("U", 4)
        go_to(game, KINDS[0])
        for _ in range(3):  # take, take the next, go
            game.press("A")
        self.leave("FIGHTERS")
        units = list(game.units("blue"))
        self.assertEqual([kind_of(u.job) for u in units], ["", "Hound", "Spider"])
        self.assertEqual([u.items for u in units[1:]], [[(claws("Hound"), 1)], [(claws("Spider"), 1)]])
        self.assertEqual([u.max_health for u in units], [17, 15, 18])

    def test_b1_back_to_the_house_and_into_another(self) -> None:
        game = self.to_fighters()
        for step in ("PAST", "WEAPON", "NOBLE", "HOUSE"):
            game.press("B", 5)
            self.wait_for(step)
        wait_page(game, "house")
        pick(game, "Warlord")
        go_past(game, "Who are")
        wait_page(game, "weapon")
        for step in ("PAST", "FIGHTERS"):
            game.press("A", 5)
            self.wait_for(step)
        rows = wait_page(game, "up to two").rows
        self.assertFalse([row for row in rows if any(kind in row for kind in KINDS)], rows)

    def test_b63_the_pack_goes_into_a_bout_and_out_again(self) -> None:
        self.to_fighters()
        for _ in range(3):
            self.game.press("A")
        self.leave("FIGHTERS")
        self.wait_for("CHANT")
        self.game.press("A", 5)
        self.to_fight()
        self.game.screenshot("pack_on_the_sand")
        self.win()
        self.wait_for("REST")
        self.assertEqual([kind_of(u.job) for u in self.game.units("blue")], ["", "Hound", "Spider"])


class Meals(Keeper):
    def test_b63_b64_one_tap_feeds_a_weapon(self) -> None:
        self.hand_out(item("AXE_HAMMER"))
        game, hound = self.game, self.who(self.hound)
        game.write(game.unit_address(hound) + 0x13, b"\1")
        game.press("D", 4)
        seen = wait_page(game)
        self.assertIn("Shellcracker", seen.about[1])
        game.screenshot("feeding")
        game.press("A", 6)
        most = game.unit(hound).max_health
        self.assertEqual(game.unit(hound).health, 1 + (most + 2) // 3)
        self.assertEqual(diet(game, hound)["belly"], ["SHELLCRACKER"])
        self.assertNotIn(item("AXE_HAMMER"), rack(game) + [i for u in game.units("blue") for i, _ in u.items])

    def test_b64_claws_by_what_they_ate(self) -> None:
        for name, uses, claw in (
            ("SWORD_STEEL", 15, 1),
            ("FINE_SWORD", 20, 2),
            ("SWORD_SILVER", 20, 3),
            ("SWORD_BRAVE", 20, 4),
            ("AXE_GARM", 20, 5),
            ("SWORD_BRAVE", 4, 3),  # the junk heap's are one better than they were rolled
        ):
            with self.subTest(name, uses=uses):
                self.hand_out(item(name))
                game = self.game
                game.write(game.place("gRest") + 1, bytes([uses]))
                game.press("B", 4)
                game.close()
                game = self.rest("REST")
                hold(game, "lord", (SWORD, 15), (item(name), uses))
                self.sort(name)
                self.assertEqual(tier(game, self.who(self.hound)), claw)
                game.close()

    def sort(self, _: str) -> None:
        """At the shop, the second thing in the noble's hands goes to the Hound."""
        game = self.game
        self.next_day()
        pick(game, "Hands and rack")
        wait_page(game)
        game.press("D", 4)
        game.press("A", 6)
        wait_page(game, "Who takes")
        game.press("D", 4)
        game.press("A", 6)
        wait_page(game)

    def test_b63_feeding_the_last_thing_closes_the_list(self) -> None:
        game = self.rest("SHOP")
        pick(game, "Hands and rack")
        wait_page(game, "Hands and rack")
        game.press("A", 6)
        wait_page(game, "Who takes")
        game.press("D", 4)
        game.press("A", 20)
        self.assertNotIn("Hands and rack", wait_page(game).title)
        self.assertEqual(diet(game, self.who(self.hound))["belly"], ["BRUTE"])

    def test_b65_which_food_is_which(self) -> None:
        foods = {
            "BRUTE": "SWORD_STEEL PEACOCK_SWORD GUARD_LANCE DEVIL_SWORD HEADSTONE LANCE_SIEGMUND TRAINING_AXE",
            "SHELLCRACKER": "SWORD_ARMORSLAYER LANCE_HEAVYSPEAR AXE_HAMMER RUST SWORD_RAPIER",
            "PINNER": "SWORD_ZANBATO LANCE_HORSESLAYER AXE_HALBERD WEIGHTED_NET",
            "FRENZIED": "SWORD_KILLER LANCE_SLIM ANIMA_THUNDER LIGHT_AURA BOW_KILLER",
            "SPITTER": "BOW_STEEL BOW_SILVER LANCE_JAVELIN AXE_HANDAXE SWORD_LIGHTBRAND ANIMA_BOLTING RIBBON_BOW",
            "TURNCOAT": "SWORD_LANCEREAVER AXE_SWORDREAVER DARK_LUNA AXE_SWORDSLAYER",
            "NASTY": "TORCH_AXE FIRE_ARROWS MATADOR SALT_LANCE FLASH FROSTBITE",
            "RUNED": "ANIMA_FIRE LIGHT_LIGHTNING DARK_FLUX ANIMA_ELFIRE FIREWORKS DARK_ECLIPSE DIRGE ANIMA_EXCALIBUR",
            "LEECH": "STAFF_HEAL STAFF_FORTIFY STAFF_SLEEP STAFF_BARRIER DARK_NOSFERATU SWORD_RUNESWORD STAFF_LATONA",
            "": "VULNERARY RED_RIBBON BEGGARS_BOWL",
        }
        from keeping import FORMS

        game = self.rest()
        for form, things in foods.items():
            for name in things.split():
                self.assertEqual(FORMS[game.call("Food_Of", item(name))], form, name)

    def test_b65_the_belly_holds_the_last_three_different_foods(self) -> None:
        game = self.rest()
        hound = self.who(self.hound)
        for name in ("SWORD_STEEL", "AXE_HAMMER", "BOW_STEEL", "SWORD_FINE", "STAFF_HEAL", "AXE_HAMMER"):
            game.call("Beast_Eats", game.unit_address(hound), item({"SWORD_FINE": "FINE_SWORD"}.get(name, name)))
        self.assertEqual(diet(game, hound)["belly"], ["SHELLCRACKER", "LEECH", "BRUTE"])

    def test_b65_a_trick_weapon_leaves_its_trouble_in_the_belly(self) -> None:
        game = self.rest()
        hound = self.who(self.hound)
        for name, trouble in (("MATADOR", "lured"), ("SWORD_STEEL", "lured"), ("FLASH", "blinded")):
            game.call("Beast_Eats", game.unit_address(hound), item(name))
            self.assertEqual(diet(game, hound)["trouble"], trouble)

    def test_b63_beasts_take_no_items_and_no_charms(self) -> None:
        for name in ("VULNERARY", "RED_RIBBON"):
            self.hand_out(item(name))
            for _ in range(2):
                self.game.press("D", 4)
                self.game.press("A", 6)
                wait_page(self.game, "Who takes")
            self.assertEqual([len(u.items) for u in self.game.units("blue")], [1, 1, 1], name)
            self.game.close()

    def test_b50_the_tall_plume_is_for_whoever_feeds(self) -> None:
        game = self.rest()
        for house, fits in ("BEASTMASTER", True), ("WARLORD", False):
            game.write(game.place("gRun") + 7, bytes([HOUSES.index(house)]))
            self.assertEqual(bool(game.call("Charm_Fits", item("TALL_PLUME"))), fits, house)

    def test_b63_claws_are_nothing_to_move_or_mend(self) -> None:
        game = self.rest("SHOP")
        self.assertFalse([row for row in all_rows(game) if "Mend" in row and "Fangs" in row])
        pick(game, "Hands and rack")
        wait_page(game)
        self.assertEqual(len(all_rows(game)), 1)

    def test_b63_food_can_be_bought(self) -> None:
        game = self.rest("SHOP")
        set_coins(game, 50)
        pick(game, "Buy")
        wait_page(game, "Buy")
        pick(game, "Steel Axe")
        wait_page(game, "Who takes")
        game.press("D", 4)
        game.press("A", 6)
        wait_page(game)
        self.assertEqual(diet(game, self.who(self.hound))["belly"], ["BRUTE"])


class Growing(Keeper):
    def grown(self, level: int, **eaten: object) -> Page:
        """The Hound is at this level with this in its belly, and the next screen comes."""
        game = self.rest()
        hound = self.who(self.hound)
        game.write(game.unit_address(hound) + LEVEL, bytes([level]))
        feed(game, hound, **eaten)  # type: ignore[arg-type]
        self.before = game.unit(hound)
        return self.next_day()

    def gained(self) -> tuple[int, ...]:
        now = self.game.unit(self.who(self.hound))
        return (
            now.max_health - self.before.max_health,
            *(b - a for a, b in zip(self.before.stats, now.stats, strict=True)),
        )

    def test_b65_a_form_at_level_4_from_the_last_three_foods(self) -> None:
        seen = self.grown(4, belly=("LEECH", "SPITTER", "FRENZIED"))
        self.assertEqual([row.strip() for row in seen.rows], ["Leech", "Spitter", "Frenzied"])
        self.game.screenshot("first_form")
        pick(self.game, "Spitter")
        wait_page(self.game)
        self.assertEqual(self.gained(), (4, 3, 1, 2, 2, 1))
        self.assertEqual(diet(self.game, self.who(self.hound))["forms"], ["SPITTER"])
        self.assertEqual(kind_of(self.game.unit(self.who(self.hound)).job), "Hound")

    def test_b65_brute_if_it_ate_nothing(self) -> None:
        self.assertEqual([row.strip() for row in self.grown(4).rows], ["Brute"])

    def test_b65_nothing_before_level_4(self) -> None:
        self.assertNotIn("form", self.grown(3, belly=("LEECH",)).title)

    def test_b65_another_at_level_6_and_a_bigger_beast(self) -> None:
        seen = self.grown(6, belly=("LEECH", "SPITTER", "FRENZIED"), forms=("SPITTER",))
        self.assertEqual([row.replace("and ", "").strip() for row in seen.rows], ["Leech", "Frenzied"])
        pick(self.game, "Leech")
        wait_page(self.game)
        hound = self.who(self.hound)
        self.assertEqual(self.gained(), (6, 4, 2, 4, 3, 1))
        self.assertEqual(diet(self.game, hound)["forms"], ["SPITTER", "LEECH"])
        self.assertEqual(self.game.unit(hound).job, constant("JOB_" + BIG["Hound"].upper().replace(" ", "_")))
        self.assertEqual(self.game.unit(hound).items, [(claws("Hound"), 1)])

    def test_b65_plain_if_there_is_nothing_new(self) -> None:
        seen = self.grown(6, belly=("LEECH",), forms=("LEECH",))
        self.assertEqual([row.replace("and ", "").strip() for row in seen.rows], ["Brute"])

    def test_b57_a_beast_can_be_the_legend(self) -> None:
        game = self.rest("LEVEL", 6)
        hound = self.who(self.hound)
        noble = game.unit_address("lord")
        game.write(noble + LEVEL, bytes([7]))
        game.write(noble + 4, struct.pack("<I", symbol("gClassData") + 84 * (constant("JOB_HERO") - 1)))
        game.write(mate(game, "lord") + 8, bytes([constant("JOB_BLADE"), constant("JOB_ASSASSIN")]))
        for beast in (hound, self.who(self.spider)):
            game.write(game.unit_address(beast) + LEVEL, bytes([7]))
            feed(game, beast, forms=("LEECH", "BRUTE"))
        self.before = game.unit(hound)
        game.press("A", 40)
        wait_page(game, "Make one a legend")
        pick(game, wait_page(game).rows[1].split()[0])  # the noble, then the Hound
        seen = wait_page(game, "One form")
        self.assertEqual(seen.count, 2)
        pick(game, "Brute")
        wait_page(game, "Before")
        self.assertEqual(diet(game, hound)["legend"], 2)
        self.assertEqual(self.gained(), (5, 3, 1, 2, 2, 1))

    def test_b24_the_team_page_shows_the_belly_and_what_lies_ahead(self) -> None:
        game = self.rest()
        feed(game, self.who(self.hound), belly=("LEECH", "SPITTER"))
        game.press("S", 20)
        wait_page(game)
        game.press("D", 4)
        seen = wait_page(game)
        self.assertIn("Hound", seen.row)
        self.assertIn("Leech", seen.about[1])
        self.assertIn("Spitter", seen.about[1])
        game.screenshot("ahead_beasts")

    def test_b65_what_it_ate_is_still_there_after_switching_off(self) -> None:
        game = self.rest()
        hound = self.who(self.hound)
        hold(game, hound, (claws("Hound"), 5))
        eaten = {"belly": ("LEECH", "SPITTER", "BRUTE"), "forms": ("TURNCOAT", "NASTY"), "trouble": "lured"}
        feed(game, hound, legend=2, stone=True, borrowed="RUNED", **eaten)  # type: ignore[arg-type]
        before = diet(game, hound)
        self.next_day()
        game.power_cycle()
        game.leave_title()
        wait_page(game)
        self.assertEqual(diet(game, hound), before)
        self.assertEqual(tier(game, hound), 5)


class Recruits(Keeper):
    def test_b63_three_beasts_already_fed(self) -> None:
        for won in (1, 3, 6, 8):
            for seed in (1, 2):
                with self.subTest(won=won, seed=seed):
                    game = self.rest(won=won, seed=seed)
                    pick(game, "Recruit")
                    seen = wait_page(game, "joins")
                    game.screenshot(f"beast_recruit_{won}")
                    self.assertTrue(
                        all(any(kind in row for kind in (*KINDS, *BIG.values())) for row in seen.rows[:3]), seen.rows
                    )
                    game.press("A", 6)
                    wait_page(game)
                    newest = list(game.units("blue"))[-1]
                    who = self.who(newest.person)
                    eaten = diet(game, who)
                    self.assertTrue(kind_of(newest.job))
                    self.assertTrue(eaten["belly"])
                    self.assertEqual(len(eaten["forms"]), (won + 1 >= 3) + (won + 1 >= 6))
                    self.assertEqual(newest.items, [(claws(kind_of(newest.job)), 1 if won < 4 else 2)])
                    game.close()

    def test_b63_b70_three_beasts_of_different_kinds(self) -> None:
        for seed in range(1, 7):
            game = self.rest(seed=seed)
            pick(game, "Recruit")
            rows = wait_page(game, "joins").rows[:3]
            self.assertEqual(len({row.split()[-1] for row in rows}), 3, rows)
            game.close()

    def test_b63_no_beast_for_the_other_houses(self) -> None:
        game = Day()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.start_run(1, "REST", 1, house="WARLORD")
        pick(game, "Recruit")
        seen = wait_page(game, "joins")
        self.assertFalse([row for row in seen.rows for kind in KINDS if kind in row])

    def test_b63_every_beast_has_two_pasts(self) -> None:
        game = self.rest()
        people = {name: n for n, name in names().items() if 0x10 <= n < 0x1E}
        self.assertEqual(len(people), 14)
        pasts = [frozenset(game.call("Past_Of", n, which) for which in (0, 1)) for n in people.values()]
        self.assertTrue(all(len(two) == 2 and 0 not in two for two in pasts))
        self.assertEqual(len(set(pasts)), 7, "by its kind")


class Packs(Keeper):
    def offers(self, seed: int, fight: int, elite: int = 0) -> list[list[int]]:
        game = self.game
        game.write(game.place("gRun"), seed.to_bytes(4, "little"))
        game.write(game.place("gRest") + 8, bytes(18))
        game.call("Packs_Roll", fight, elite)
        data = game.read(game.place("gRest") + 8, 18)
        return [[n for n in data[at : at + 6 : 2] if n] for at in (0, 6, 12)]

    def test_b97_one_thing_fits_the_noble_and_the_rest_can_be_eaten(self) -> None:
        game = self.rest(won=3)
        others = 0
        for seed in range(1, 25):
            for things in self.offers(seed, 5):
                can = [bool(game.call("Gear_CanUse", game.unit_address("lord"), n) & 0xFF) for n in things]
                food = [bool(game.call("Beast_CanEat", n) & 0xFF) for n in things]
                self.assertTrue(can[0], things)
                self.assertTrue(all(a or b for a, b in zip(can, food, strict=True)))
                others += can.count(False)
        self.assertGreater(others, 10, "food that the noble can't hold")

    def test_b96_only_the_beastmaster_finds_the_dragonstone(self) -> None:
        stone = item("DRAGONSTONE")
        game = self.rest(won=6)
        found = {thing for seed in range(1, 60) for things in self.offers(seed, 9, 1) for thing in things}
        self.assertIn(stone, found)
        game.write(game.place("gRun") + 7, b"\1")
        found = {thing for seed in range(1, 60) for things in self.offers(seed, 9, 1) for thing in things}
        self.assertNotIn(stone, found)

    def test_b96_eating_the_dragonstone(self) -> None:
        self.hand_out(item("DRAGONSTONE"))
        game, hound = self.game, self.who(self.hound)
        game.press("D", 4)
        game.screenshot("dragonstone")
        game.press("A", 6)
        self.assertTrue(diet(game, hound)["stone"])
        self.assertEqual(tier(game, hound), 5)
        self.assertEqual(diet(game, hound)["belly"], [])


if __name__ == "__main__":
    unittest.main()


class Eating(BeastFight):
    def said(self, *wanted: str) -> set[str]:
        found = set()
        for _ in range(200):
            found.add(self.game.message)
            if set(wanted) <= found:
                break
            self.game.wait(3)
        return found

    def test_b63_a_meal_says_what_it_did(self) -> None:
        game = self.begin(wick=(3, 4), lord=(1, 4), rival=(12, 2))
        self.beast("wick", "Hound")
        self.lay("LANCE_SILVER", (4, 4))
        game.walk("wick", 4, 4)
        game.choose("Wait")
        self.assertLessEqual({"FORM_BRUTE", "NEWS_BITES"}, self.said("FORM_BRUTE", "NEWS_BITES"))
        game.wait(20)
        game.screenshot("fixes4_ate")

    def test_b63_the_last_weapon_is_not_on_the_menu(self) -> None:
        self.begin(wick=(3, 4), lord=(2, 4), rival=(12, 2))
        self.beast("wick", "Hound")
        self.assertNotIn("Feed", self.commands("lord"))
        self.game.write(self.game.unit_address("lord") + 30, bytes([STEEL_SWORD, 20, STEEL_SWORD, 20]).ljust(10, b"\0"))
        self.assertIn("Feed", self.commands("lord"))


class Pages(Keeper):
    def test_b63_giving_says_what_the_food_does(self) -> None:
        self.hand_out(item("LANCE_SILVER"))
        seen = go_to(self.game, self.who(self.hound).title())
        self.assertIn("is gone for good", " ".join(seen.about))
        self.assertIn("Brute: 3 more damage", " ".join(seen.about))
        self.assertIn("Claws", " ".join(seen.beside))
        self.assertIn(" to ", " ".join(seen.beside))
        self.assertEqual(too_long(self.game), [])
        self.game.screenshot("fixes4_give")


class Team(BuildTest):
    def test_b63_the_team_page_says_what_they_ate(self) -> None:
        game = BuildFight()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.start_run(1, "READY", 1, house="BEASTMASTER")
        game.wait_for_turn()
        beast = list(game.units("blue"))[1]
        game.write(game.place("gRun") + MATES + MATE + 4, bytes([FORMS.index("RUNED"), 0, 0]))
        game.order("Guide", "Team")
        wait_page(game, "team")
        for wanted in ("Runed", "Ate nothing"):
            seen = wait_page(game)
            while wanted not in " ".join(seen.beside):
                before = seen.at
                game.press("D", 6)
                seen = wait_page(game)
                self.assertGreater(seen.at, before, f"nobody has {wanted}, not even {beast}")
            self.assertEqual(too_long(game), [])
            game.screenshot(f"fixes4_team_{wanted.split()[-1].lower()}")

    def test_b95_the_page_about_pasts_explains_its_numbers(self) -> None:
        game = BuildFight()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.start_run(1, "PAST", 0)
        seen = wait_page(game)
        for _ in range(seen.count):
            seen = wait_page(game)
            self.assertIn("2 or 3", seen.about[2])
            self.assertEqual(too_long(game), [])
            game.press("D", 6)
        game.screenshot("fixes4_pasts")
