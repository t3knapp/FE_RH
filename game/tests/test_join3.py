"""Where the pieces of wave 3 meet, in the real game: classes with charms, relics with pasts, and the odds of
docs/arena/REWARDS.md. B22, B49, B50, B94, B96 and B97. random_circuits.py plays them by chance."""

import re
import struct
from collections import Counter
from collections.abc import Callable
from pathlib import Path

from building import PASTS, SWORD_STEEL, BuildTest
from fighting import Fight
from resting import Rest, hold, item, pick, set_coins, too_long, wait_page
from test_classes import HEALTH, Powers
from test_packs import PACKS, TIERS, Packs

from game import constant, symbol

REWARDS = Path(__file__).parents[2] / "docs/arena/REWARDS.md"
MOST_IRON = 10  # uses of looted iron
SAND = 14 * 8
TEAM_SIZE = 8  # in struct Run


class Together(Powers):
    def hand(self, who: str, *things: str) -> None:
        """More in their hands, behind the weapon"""
        first = self.game.unit(who).items[0]
        hold(self.game, who, first, *((item(name), 1) for name in things))

    def wait_for_menu(self) -> None:
        for _ in range(60):
            if self.game.find_proc("sProc_Menu"):
                break
            self.game.wait(10)
        else:
            self.fail("no menu came back")
        self.game.wait(20)

    def ride(self, x: int, y: int) -> None:
        """They were told to attack, and now they move again."""
        self.game.wait(60)
        for _ in range(60):
            if self.game.is_our_turn():
                break
            self.game.wait(10)
        self.game.point(x, y)
        self.game.press("A", 30)
        self.wait_for_menu()

    def pick_free(self, who: str, command: str, at: tuple[int, int]) -> list[str]:
        """Choose a command that leaves them their action, and say what the menu offers then."""
        game = self.game
        game.walk(who, *game.unit(who).at)
        game.choose(command)
        for _ in range(12):
            proc = game.find_proc("gProcScr_TargetSelection")
            self.assertTrue(proc, "nobody is choosing a target")
            if tuple(game.read(game.u32(proc + 0x30), 2)) == at:
                break
            game.press("R", 12)
        game.press("A", 30)
        self.wait_for_menu()
        return game.menu()


class TallPlume(Together):
    """B49: what someone does for teammates beside them reaches the corners too."""

    def both(self, see: Callable[[], int]) -> tuple[int, int]:
        """Without the Plume and with it, for Moth in a corner"""
        before = see()
        self.hand("moth", "TALL_PLUME")
        return before, see()

    def test_b49_a_shield_and_a_general_cover_the_corners(self) -> None:
        for classes, less in ((("Shield",), 2), (("Shield", "General"), 3)):
            with self.subTest(classes[-1]):
                game = self.begin(wick=(3, 4), moth=(2, 3), rival=(4, 4))
                game.set("rival", power=15)
                self.make("wick", "Blade")
                self.make("moth", *classes)
                plain, covered = self.both(lambda: self.look("wick", (3, 4), "rival")[1].damage)
                self.assertEqual(covered, plain - less)

    def test_b49_a_valkyrie_cheers_them_on(self) -> None:
        self.begin(wick=(3, 4), moth=(2, 3), rival=(4, 4))
        self.make("wick", "Blade")
        self.make("moth", "Surgeon", "Valkyrie")
        plain, more = self.both(lambda: self.look("wick", (3, 4), "rival")[0].damage)
        self.assertEqual(more, plain + 3)

    def test_b49_a_surgeon_heals_them(self) -> None:
        game = self.begin(wick=(3, 4), moth=(2, 3), rival=(12, 2))
        self.make("moth", "Surgeon")
        game.set("wick", health=10)
        self.assertNotIn("Heal", self.commands("moth"))
        self.hand("moth", "TALL_PLUME")
        self.pick("moth", "Heal", (3, 4))
        self.assertEqual(self.health("wick"), 20)


class GraveCandle(Together):
    """B49: whoever is raised or gets back up has full health."""

    def test_b49_a_raised_rival(self) -> None:
        game = self.begin(wick=(2, 5), lord=(3, 4), rival=(4, 4), rival_blade=(12, 2))
        self.make("wick", "Hexer", "Necromancer")
        self.hand("wick", "GRAVE_CANDLE")
        game.set("rival", health=1)
        game.attack("lord", (3, 4), "rival", "hit")
        self.pick("wick", "Raise", (4, 4))
        self.assertEqual(self.health("rival"), HEALTH)

    def test_b49_a_teammate_of_a_legendary_bishop(self) -> None:
        game = self.begin(wick=(2, 4), moth=(3, 4), rival=(4, 4))
        self.make("wick", "Surgeon", "Bishop", "Valkyrie", "Bishop")
        self.make("moth", "Blade")
        self.hand("wick", "GRAVE_CANDLE")
        game.set("moth", health=1)
        game.set("rival", power=20)
        self.roar = 10
        game.attack("moth", (3, 4), "rival", "miss", "hit")
        game.stand("rival", (9, 4))
        self.pick("wick", "Get up", (3, 4))
        self.assertEqual(self.health("moth"), HEALTH)


class SpareHand(Together):
    """B49: a trick or raising the dead, and still an attack in that turn, once a fight."""

    def test_b49_a_surgeon_heals_and_attacks(self) -> None:
        game = self.begin(wick=(3, 4), moth=(2, 4), rival=(4, 4))
        self.make("wick", "Surgeon")
        self.hand("wick", "SPARE_HAND")
        game.set("moth", health=10)
        offered = self.pick_free("wick", "Heal", (2, 4))
        self.assertEqual(self.health("moth"), 20)
        self.assertIn("Attack", offered)
        self.assertNotIn("Heal", offered, "not twice")
        game.choose("Attack")
        game.press("A", 30)
        game.strike("hit", "miss")
        self.assertGreater(self.lost("rival")[0], 0)
        self.assertTrue(self.has_gone("wick"))
        self.pass_quietly()
        game.set("moth", health=10)
        self.pick("wick", "Heal", (2, 4))
        self.assertTrue(self.has_gone("wick"), "only once a fight")

    def test_b49_a_necromancer_raises_and_attacks(self) -> None:
        game = self.begin(wick=(2, 4), lord=(3, 5), rival=(3, 4), rival_blade=(2, 3))
        self.make("wick", "Hexer", "Necromancer")
        self.hand("wick", "SPARE_HAND")
        game.set("rival", health=1)
        game.attack("lord", (3, 5), "rival", "hit")
        offered = self.pick_free("wick", "Raise", (3, 4))
        self.assertEqual(self.health("rival"), HEALTH // 2)
        self.assertIn("Attack", offered)
        self.assertNotIn("Raise", offered)
        self.assertNotIn("Curse", offered, "that would be a second one")
        game.screenshot("join3_raise_and_attack")

    def test_b49_a_paladin_uses_an_item_attacks_and_rides_on(self) -> None:
        game = self.begin(wick=(3, 4), rival=(4, 4))
        self.make("wick", "Spear", "Paladin")
        self.hand("wick", "VULNERARY", "SPARE_HAND")
        game.set("wick", health=10)
        game.walk("wick", 3, 4)
        game.choose("Item")
        game.press("D", 10)
        game.press("A", 30)
        game.press("A", 30)
        self.wait_for_menu()
        self.assertGreater(self.health("wick"), 10)
        game.choose("Attack")
        game.press("A", 30)
        game.dice("hit", "miss")
        game.press("A", 30)
        self.ride(2, 8)
        game.choose("Wait")
        game.settle()
        self.assertEqual(game.unit("wick").at, (2, 8))


class WhereTheyFell(Together):
    def test_b22_nobody_gets_up_where_whoever_raises_them_stands(self) -> None:
        game = self.begin(wick=(2, 5), lord=(3, 4), rival=(4, 4), rival_blade=(12, 2))
        self.make("wick", "Hexer", "Necromancer")
        game.set("rival", health=1)
        game.attack("lord", (3, 4), "rival", "hit")
        game.walk("wick", 4, 4)
        game.choose("Raise")
        game.press("A", 30)
        game.settle()
        self.assertEqual(game.unit("wick").at, (4, 4))
        self.assertEqual(self.health("rival"), HEALTH // 2)
        self.assertNotEqual(game.unit("rival").at, (4, 4))

    def test_b22_choosing_the_fallen_shows_nobodys_health(self) -> None:
        """The game's health window has nobody to show for someone who fell. It drew whatever an earlier routine had
        left in its memory, and a long bout leaves things there that stop the game."""
        game = self.begin(wick=(2, 5), lord=(3, 4), rival=(4, 4), rival_blade=(12, 2))
        self.make("wick", "Hexer", "Necromancer")
        game.set("rival", health=1)
        game.attack("lord", (3, 4), "rival", "hit")
        game.walk("wick", 3, 5)
        routines, size, who = symbol("sProcArray"), 0x6C, 0x2C
        for slot in range(routines, routines + 64 * size, size):
            if game.u32(slot) == 0:  # not in use. These bytes are from a bout that stopped
                game.write(slot + who, struct.pack("<I", 0x08070002))
        game.choose("Raise")
        game.press("A", 30)
        game.settle()
        self.assertEqual(self.health("rival"), HEALTH // 2)


class Yoke(Together):
    def test_b49_nothing_to_share_beside_a_legendary_general(self) -> None:
        game = self.begin(wick=(3, 4), moth=(2, 4), vey=(3, 3), rival=(4, 4))
        game.set("rival", power=20)
        self.make("wick", "Blade")
        self.make("moth", "Shield", "General", "Paladin", "General")
        self.make("vey", "Blade")
        self.hand("vey", "YOKE")
        game.attack("wick", (3, 4), "rival", "miss", "hit")
        self.assertEqual(self.lost("wick", "vey"), [0, 0])

    def test_b49_a_general_first_and_then_half_each(self) -> None:
        game = self.begin(wick=(3, 4), moth=(2, 4), vey=(3, 3), rival=(4, 4))
        game.set("rival", power=20)
        self.make("wick", "Blade")
        self.make("moth", "Shield", "General")
        self.make("vey", "Blade")
        whole = self.look("wick", (3, 4), "rival")[1].damage
        self.hand("vey", "YOKE")
        game.attack("wick", (3, 4), "rival", "miss", "hit")
        self.assertEqual(self.lost("wick", "vey"), [(whole + 1) // 2, whole // 2])


class Hopping(Together):
    def test_b49_a_flyer_hops_only_where_someone_can_stand(self) -> None:
        """Straight away from the rival is a pillar, or the wall around the arena. The Rabbit's Foot goes another way,
        or nowhere if all are closed."""
        for at, rival, closed, far in (
            ((6, 2), (6, 1), (6, 3), 1),
            ((3, 1), (3, 2), (3, 0), 1),
            ((7, 3), (7, 2), (7, 4), 0),
        ):
            with self.subTest(closed=closed):
                game = self.begin(wick=at, lord=(12, 8), rival=rival, rival_blade=(12, 2))
                self.assertEqual(game.terrain(*closed), 0x1A)
                self.make("wick", "Blade", "Wyvern Lord")
                self.hand("wick", "RABBITS_FOOT")
                game.pass_turn("hit", "miss")
                self.assertGreater(self.lost("wick")[0], 0)
                now = game.unit("wick").at
                self.assertNotEqual(now, closed)
                self.assertEqual(abs(now[0] - at[0]) + abs(now[1] - at[1]), far)


class BigBelt(Together):
    def test_b49_a_third_weapon_from_the_sand_only_with_the_belt(self) -> None:
        """Whoever has two leaves a weapon where it lies, and the Big Belt has room for one more."""
        for charm, weapons in (("YOKE", 2), ("BIG_BELT", 3)):
            with self.subTest(charm=charm):
                game = self.begin(lord=(3, 4), rival=(12, 8))
                hold(game, "lord", (SWORD_STEEL, 20), (SWORD_STEEL, 19), (item(charm), 1))
                game.call("Sand_Drop", 3, 5, 0x1400 + SWORD_STEEL, 1)
                game.act("lord", (3, 5))
                self.assertEqual([kind for kind, _ in game.unit("lord").items].count(SWORD_STEEL), weapons)


class Newcomers(BuildTest):
    def test_b22_two_classes_fit_on_the_page_of_recruits(self) -> None:
        """Later in a circuit they have two. Words that run out of their line spoil the letters of others."""
        for won, seed in ((5, 1), (6, 2), (7, 3), (8, 4)):
            with self.subTest(won=won), Rest.at("REST", won, seed) as game:
                for _ in range(8):  # whatever the three have earned comes first
                    if "Time for" in wait_page(game).title:
                        break
                    game.press("A", 40)
                pick(game, "Recruit")
                for _ in range(wait_page(game, "Who joins").count):
                    self.assertEqual(too_long(game), [])
                    game.press("D", 6)
                    wait_page(game, "Who joins")

    def test_b50_the_longest_name_fits_beside_the_list(self) -> None:
        with Rest.at("SHOP") as game:
            wait_page(game)  # before that, full hands would open a page of their own
            hold(game, "lord", (SWORD_STEEL, 20), (item("UNFINISHED_BOOK"), 1), (item("CRACKED_MIRROR"), 1))
            set_coins(game, 50)
            pick(game, "Buy")
            game.press("A", 20)
            seen = wait_page(game, "Who takes")
            self.assertIn("Unfinished Book", seen.beside)
            self.assertEqual(too_long(game), [])
            game.screenshot("join3_longest_name")


class WhoWantsWhat(Together):
    """B50: only charms that somebody on the team can use, and that goes by powers, not by looks."""

    def begin(self, animations: bool = False, **places: tuple[int, int]) -> Fight:
        game = super().begin(animations, **places)
        game.write(game.place("gRun") + TEAM_SIZE, b"\4")  # as in a run
        return game

    def fits(self, charm: str) -> bool:
        return bool(self.game.call("Charm_Fits", item(charm)))

    def test_b50_the_plume_and_the_candle(self) -> None:
        cases = (
            (("Blade", "Hero"), False, False),
            (("Shield", "Paladin"), True, False),  # still has the Shield's trick
            (("Shield", "Paladin", "General"), True, False),
            (("Hexer", "Druid", "Necromancer"), True, True),  # a Druid can use staves
            (("Surgeon", "Bishop"), True, False),
            (("Surgeon", "Bishop", "Valkyrie", "Bishop"), True, True),
        )
        for classes, plume, candle in cases:
            with self.subTest(classes):
                self.begin(wick=(3, 4), moth=(2, 4), vey=(2, 5))
                for who in ("lord", "moth", "vey"):
                    self.make(who, "Blade")
                self.make("wick", *classes)
                self.assertEqual((self.fits("TALL_PLUME"), self.fits("GRAVE_CANDLE")), (plume, candle))


class Vidofnir(BuildTest):
    def test_b94_b96_her_holder_counts_as_two(self) -> None:
        fight = self.begin()
        for past in range(1, len(PASTS)):
            who = [w for w in ("orsa", "kesh", "wick") if self.has(fight, w, past)]
            before = fight.call("Past_Count", past)
            self.assertEqual(before, len(who))
            for one in who:
                old = fight.read(fight.unit_address(one) + 30, 10)
                fight.write(fight.unit_address(one) + 30, bytes([item("LANCE_VIDOFNIR"), 0xFF]))
                self.assertEqual(fight.call("Past_Count", past), before + 1)
                fight.write(fight.unit_address(one) + 30, old)

    @staticmethod
    def has(fight, who: str, past: int) -> bool:
        person = constant(f"PID_{who.upper()}")
        return past in (fight.call("Past_Of", person, 0), fight.call("Past_Of", person, 1))


class Duelists(BuildTest):
    def test_b94_b28_iron_knocked_loose_has_ten_uses_at_most(self) -> None:
        iron = 0x01  # the original's sword
        fight = self.duel(SWORD_STEEL, iron)
        fight.carry("rival", iron, 45)
        fight.past("DUELIST", big=True)
        self.attack(fight, "hit crit", "miss")
        self.assertEqual(fight.state("rival", "disarmed"), 1)
        sand = fight.read(fight.place("gSand"), SAND)
        self.assertIn((iron, MOST_IRON), [(sand[i], sand[i + 1]) for i in range(0, SAND, 8)])


class Wind(Together):
    def test_b96_an_assassins_turn_isnt_lost_to_the_wind(self) -> None:
        """Beside Sieglinde a mage has an Assassin's power, and Excalibur's wind carries somebody else."""
        game = self.begin(wick=(3, 4), moth=(2, 3), vey=(2, 5), rival=(4, 4), rival_blade=(12, 2))
        self.make("wick", "Mage", weapon="ANIMA_EXCALIBUR")
        self.make("moth", "Blade", "Assassin", weapon="SWORD_SIEGLINDE")
        self.make("vey", "Blade")
        game.act("vey", (2, 5), "Wait")
        game.set("rival", health=1)
        game.aim("wick", (3, 4), "rival")
        game.dice("hit")
        game.press("A", 30)
        for _ in range(200):
            if game.find_proc("gProcScr_TargetSelection") and game.message == "WIND_WHO":
                break
            game.wait(5)
        else:
            self.fail("nobody asked whom the wind carries")
        game.wait(10)
        for _ in range(5):
            proc = game.find_proc("gProcScr_TargetSelection")
            if tuple(game.read(game.u32(proc + 0x30), 2)) == game.unit("vey").at:
                break
            game.press("R", 12)
        game.press("A", 40)
        game.point(2, 6)
        game.press("A", 60)
        game.choose("Wait")
        game.settle()
        self.assertEqual(game.unit("vey").at, (2, 6))
        self.assertFalse(self.has_gone("wick"), "goes again")


# ---------------------------------------------------------------- the odds of REWARDS.md


def odds() -> list[tuple[int, ...]]:
    """The table under "Tiers over a run": for each fight, the percent of common to legendary"""
    text = REWARDS.read_text().split("## Tiers over a run")[1]
    rows = [re.findall(r"(\d+)%", line) for line in text.splitlines() if re.match(r"\| (Com|Unc|Rare|Leg)", line)]
    return [tuple(int(n) for n in fight) for fight in zip(*rows, strict=True)]


class Odds(Packs):
    """B97, B70: the more fights are won, the better the things. Each share may be off by what so few rolls allow."""

    def close_to(self, found: Counter[int], table: tuple[int, ...]) -> None:
        rolls = found.total()
        for tier, percent in enumerate(table, start=1):
            share = percent / 100
            slack = 4 * (share * (1 - share) / rolls) ** 0.5  # chance goes further once in 16,000 times
            self.assertAlmostEqual(found[tier] / rolls, share, delta=slack, msg=f"tier {tier} of {dict(found)}")

    def test_the_table_adds_up(self) -> None:
        self.assertEqual([sum(fight) for fight in odds()], [100] * 8)

    def test_b97_every_roll_goes_by_the_table(self) -> None:
        game = self.offers()
        for fight, table in enumerate(odds(), start=1):
            with self.subTest(fight=fight):
                game.write(game.place("gRun"), struct.pack("<I", fight))
                game.call("Rest_Dice", 1, 0)
                self.close_to(Counter(game.call("Gear_RollTier", fight) for _ in range(1000)), table)

    def test_b97_a_pack_that_has_every_tier_shows_the_table(self) -> None:
        """Fine Steel has something of each for a team that can use all, so nothing stands in for anything."""
        game = self.offers(*[tuple(range(8))] * 3)
        for fight in (1, 4, 8):
            with self.subTest(fight=fight):
                first: Counter[int] = Counter()
                for seed in range(400):
                    for pack in game.roll(seed, fight):
                        if pack.name == "Fine Steel":
                            first[TIERS[pack.things[0][0]][1]] += 1
                self.assertGreater(first.total(), 50)
                self.close_to(first, odds()[fight - 1])

    def test_b97_other_packs_go_down_from_the_roll_or_one_up(self) -> None:
        """What a pack lacks comes from the nearest tier below. With nothing below, from the one above."""
        game = self.offers(*[tuple(range(8))] * 3)
        for fight in (2, 8):
            table = odds()[fight - 1]
            found: dict[str, Counter[int]] = {name: Counter() for name in PACKS}
            for seed in range(400):
                for pack in game.roll(seed, fight):
                    if pack.name in PACKS and pack.name != "Junk Heap":
                        found[pack.name][TIERS[pack.things[0][0]][1]] += 1
            for name, counted in found.items():
                if not counted:
                    continue
                shares = [0, 0, 0, 0]
                has = [
                    tier for tier, things in enumerate(PACKS[name]) if things not in ("", "GRAVE_CANDLE")
                ]  # nobody raises
                for tier, percent in enumerate(table):
                    lower = [t for t in has if t <= tier]
                    if lower:
                        shares[lower[-1]] += percent
                    elif tier + 1 in has:
                        shares[tier + 1] += percent
                with self.subTest(name, fight=fight):
                    whole = sum(shares)  # a roll for which it has nothing fills no pack
                    self.close_to(counted, tuple(round(100 * share / whole) for share in shares))
