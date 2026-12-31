"""The Standard Bearer: whoever stands around the noble fights like them. B62, docs/arena/HOUSES.md."""

from typing import Any

import test_classes
from test_classes import HEALTH

from game import HOUSES, symbol

COLUMN = 9  # of the stat screen, in tiles

HOUSE = 7  # in struct Run
AT, BESIDE, CORNER, AWAY = (3, 4), (2, 4), (2, 3), (1, 4)


class Bearer(test_classes.Powers):
    house = "STANDARD_BEARER"

    def begin(self, animations: bool = False, **places: test_classes.Spot):
        """Wick, a Mage without a power that shows, is mostly the one who gains."""
        game = super().begin(animations, **places)
        game.write(game.place("gRun") + HOUSE, bytes([HOUSES.index(self.house)]))
        return game

    def noble(self, *classes: str) -> None:
        self.make("lord", *classes)

    def crit(self, noble_at: test_classes.Spot) -> int:
        self.game.stand("lord", noble_at)
        return self.look("wick", AT, "rival")[0].crit


class Shares(Bearer):
    def test_b62_in_all_eight_tiles_around_the_noble(self) -> None:
        game = self.begin(wick=AT, rival=(4, 4))
        self.make("wick", "Mage")
        self.noble("Shield", "Swordmaster")
        plain = self.crit(AWAY)
        for spot in [(x, y) for y in (3, 4, 5) for x in (2, 3, 4) if (x, y) not in (AT, (4, 4))]:
            self.assertEqual(self.crit(spot), plain + 15, spot)
        self.assertEqual(self.crit((3, 6)), plain)
        game.screenshot("bearer")

    def test_b62_only_in_that_house(self) -> None:
        for self.house in ("WARLORD", "BEASTMASTER", ""):
            with self.subTest(self.house):
                game = self.begin(wick=AT, rival=(4, 4))
                self.make("wick", "Mage")
                self.noble("Shield", "Swordmaster")
                self.assertEqual(self.crit(BESIDE), self.crit(AWAY))
                game.close()

    def test_b62_it_counts_where_they_stand_when_the_hit_lands(self) -> None:
        self.begin(wick=AWAY, lord=CORNER, rival=(4, 4))
        self.make("wick", "Mage")
        self.noble("Shield", "Swordmaster")
        there = self.look("wick", AT, "rival")[0].crit
        far = self.look("wick", (4, 5), "rival")[0].crit
        self.assertEqual(there, far + 15)

    def test_b62_and_when_a_rival_hits(self) -> None:
        self.begin(wick=AT, rival=(4, 4))
        self.make("wick", "Mage")
        self.noble("Archer", "General")
        self.game.set("rival", power=10)
        hurts = []
        for spot in ((2, 5), AWAY):  # not one of the four tiles that touch: a General guards those anyway
            self.game.stand("lord", spot)
            hurts.append(self.look("wick", AT, "rival")[1].damage)
        self.assertEqual(hurts[1] - hurts[0], 2, "what a General takes off for themselves")

    def test_b62_the_starting_trick_until_the_first_class_and_both_classes_from_6(self) -> None:
        cases = (
            (("Blade",), 10, 0),
            (("Blade", "Great Knight"), 0, 0),
            (("Blade", "Swordmaster"), 15, 0),
            (("Crusher", "Great Knight", "Swordmaster"), 15, 0),
            (("Crusher", "Swordmaster", "Warrior"), 15, 3),
        )
        for classes, crit, damage in cases:
            with self.subTest(classes):
                game = self.begin(wick=AT, rival=(4, 4))
                self.make("wick", "Mage")
                self.noble(*classes)
                near, far = (self._from(spot) for spot in (BESIDE, AWAY))
                self.assertEqual((near.crit - far.crit, near.damage - far.damage), (crit, damage))
                game.close()

    def _from(self, spot: test_classes.Spot):
        self.game.stand("lord", spot)
        return self.look("wick", AT, "rival")[0]

    def test_b62_the_same_power_twice_does_nothing(self) -> None:
        self.begin(wick=AT, rival=(4, 4))
        self.make("wick", "Archer", "Swordmaster", weapon="SWORD_STEEL")
        self.noble("Shield", "Swordmaster")
        self.assertEqual(self.crit(BESIDE), self.crit(AWAY))

    def test_b62_the_noble_gains_nothing_from_the_team(self) -> None:
        self.begin(lord=AT, wick=BESIDE, rival=(4, 4))
        self.noble("Mage")
        self.make("wick", "Shield", "Swordmaster")
        near = self.look("lord", AT, "rival")[0].crit
        self.game.stand("wick", AWAY)
        self.assertEqual(self.look("lord", AT, "rival")[0].crit, near)

    def test_b62_a_legend_stays_their_own(self) -> None:
        for legend in ("", "Hero"):
            game = self.begin(wick=AT, lord=BESIDE, rival=(4, 4))
            self.make("wick", "Mage")
            self.noble("Blade", "Swordmaster", "Hero", legend)
            self.roar = 9
            seen = self.look("wick", AT, "rival")[0].damage
            game.stand("lord", AWAY)
            self.assertEqual(self.look("wick", AT, "rival")[0].damage, seen, legend)
            game.close()

    def test_b62_nothing_once_the_noble_has_fallen(self) -> None:
        self.begin(wick=AT, rival=(4, 4))
        self.make("wick", "Mage")
        self.noble("Shield", "Swordmaster")
        near = self.crit(BESIDE)
        self.game.set("lord", health=0)
        self.assertEqual(self.look("wick", AT, "rival")[0].crit, near - 15)


class Turns(Bearer):
    def test_b62_once_a_turn_is_once_for_everyone(self) -> None:
        game = self.begin(wick=(3, 4), vey=(3, 6), lord=(3, 5), rival=(4, 4), rival_brute=(4, 6), rival_blade=(12, 2))
        for who in ("wick", "vey"):
            self.make(who, "Blade")
        self.noble("Shield", "Assassin")
        for who in ("rival", "rival_brute"):
            game.set(who, health=1)
        game.attack("wick", (3, 4), "rival", "hit")
        self.assertFalse(game.unit("wick").state & 2, "Wick may go again")
        game.attack("vey", (3, 6), "rival_brute", "hit")
        self.assertTrue(game.unit("vey").state & 2, "that was the team's one")

    def test_b62_once_a_fight_is_once_each(self) -> None:
        game = self.begin(wick=(3, 4), vey=(3, 6), lord=(3, 5), rival=(4, 4), rival_brute=(4, 6))
        for who in ("wick", "vey"):
            self.make(who, "Blade")
        self.noble("Archer", "Rogue")
        game.attack("wick", (3, 4), "rival", "hit", "miss")
        game.attack("vey", (3, 6), "rival_brute", "hit", "miss")
        for who in ("rival", "rival_brute"):
            self.assertTrue(game.state(who, "disarmed"), who)

    def test_b62_a_shared_surgeon_heals_without_a_staff(self) -> None:
        game = self.begin(wick=(3, 4), vey=(4, 4), lord=(3, 5), rival=(12, 2))
        self.make("wick", "Blade")
        self.noble("Surgeon")
        game.set("vey", health=10)
        self.pick("wick", "Heal", (4, 4))
        self.assertEqual(self.health("vey"), 15)
        self.assertLess(self.health("vey"), HEALTH)

    def test_b62_they_fly_on_any_move_that_ends_around_the_noble(self) -> None:
        game = self.begin(
            wick=(1, 2), lord=(3, 2), rival=(12, 8), rival_brute=(2, 2), rival_blade=(1, 3), captain=(1, 1)
        )
        self.make("wick", "Blade")
        self.noble("Shield", "Wyvern Lord")
        self.assertIsNotNone(self.spot("wick", (3, 3)), "over whoever is in the way")
        self.assertIsNone(self.spot("wick", (5, 2)), "but not on past the noble")
        self.noble("Shield", "General")
        self.assertIsNone(self.spot("wick", (3, 3)))
        game.screenshot("bearer_flight")


class Numbers:
    game: Any

    def shown(self, who: str, name: str) -> list[bool]:
        """Whether our heading and the lines under it have words"""
        game = self.game
        game.point(*game.unit(who).at)
        game.hold("r", 3)
        game.wait(60)
        rows = [game.read(symbol("gUiTmScratchA") + 2 * (32 * y + COLUMN), 8) for y in (3, 5, 7)]
        game.screenshot(f"fixes4_stats_{name}")
        game.press("B", 60)
        return [any(row) for row in rows]


class LentPowers(Bearer, Numbers):
    def test_b62_lent_powers_show_on_whoever_has_them(self) -> None:
        game = self.begin(wick=(2, 4), lord=(3, 4), rival=(12, 2))
        self.make("wick", "Mage")
        self.noble("Crusher", "Swordmaster", "Warrior")
        self.assertEqual(self.shown("wick", "lent"), [True, True, True])
        self.assertEqual(self.shown("lord", "noble"), [False] * 3)
        game.stand("lord", (6, 4))
        self.assertEqual(self.shown("wick", "alone"), [False] * 3)
