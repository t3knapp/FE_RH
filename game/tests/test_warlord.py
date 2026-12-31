"""The Warlord, and choosing a house: B1 and B61. docs/arena/HOUSES.md has the numbers."""

from resting import all_rows, go_past, go_to, pick, wait_page
from test_run import MATE, RunTest

from game import constant

HOUSE = 7  # where struct Run says which
SECOND = 9  # and struct Mate the class of level 6
BASE = {"health": 17, "attack": 4, "speed": 4, "defense": 2}  # the noble at level 1
# health, attack, speed, defense, by how many are on the team, and whether the noble is a champion
BONUS = {
    (4, False): (0, 0, 0, 0),
    (3, False): (3, 2, 1, 1),
    (2, False): (6, 4, 2, 2),
    (1, False): (7, 5, 2, 2),
    (4, True): (0, 0, 0, 0),
    (3, True): (6, 4, 2, 2),
    (2, True): (12, 8, 4, 4),
    (1, True): (15, 10, 5, 5),
}


class House(RunTest):
    house = "WARLORD"

    def begin(self, seed: int = 1, step: str = "", won: int = 0, stop: int = 0, house: str = ""):
        super().begin(seed)  # a game at the title that nobody started
        self.game.power_cycle()
        self.game.start_run(seed, step, won, stop, house=house or self.house)
        return self.game

    def noble(self) -> tuple[int, int, int, int]:
        """Most health, attack, speed and defense, as they are now"""
        unit = self.game.unit("lord")
        power, _, speed, defense, _ = unit.stats
        return unit.max_health, power, speed, defense

    def team_of(self, size: int) -> None:
        """From the rest page on, with so many on the team. It begins with three."""
        for _ in range(3 - size):
            pick(self.game, "Let someone go")
            wait_page(self.game, "Who leaves")
            self.game.press("A", 6)
            wait_page(self.game, "one thing")
        if size == 4:
            pick(self.game, "Recruit")
            wait_page(self.game, "joins")
            self.game.press("A", 6)
            pick(self.game, "That's everyone")
        else:
            pick(self.game, "Patch")
        self.assertEqual(len(self.team()) if size < 4 else len(list(self.game.units("blue"))), size)


class Choosing(House):
    def test_b1_a_run_offers_four_houses_each_with_a_power_and_a_burden(self) -> None:
        game = super().begin()
        seen = wait_page(game, "house")
        self.assertEqual(seen.rows, ["The Warlord", "The Beastmaster", "The Standard Bearer", "The Crowdpleaser"])
        words = []
        for _ in seen.rows:
            now = wait_page(game)
            self.assertTrue(all(now.about), "a power and a burden")
            words += now.about
            game.press("D", 4)
        self.assertEqual(len(set(words)), 8)

    def test_b1_b66_every_house_goes_on_to_the_weapon(self) -> None:
        for house, name in enumerate(("Warlord", "Beastmaster", "Standard Bearer", "Crowdpleaser"), 1):
            with self.subTest(name):
                game = super().begin()
                wait_page(game, "house")
                pick(game, name)
                go_past(game, "Who are")
                seen = wait_page(game, "weapon")
                self.assertEqual(self.field(HOUSE), house)
                self.assertEqual(seen.count, 4)
                game.close()

    def test_b1_both_human_houses_meet_the_same_fighters(self) -> None:
        met = []
        for house in ("Warlord", "Standard Bearer"):
            game = super().begin(seed=7)
            wait_page(game, "house")
            pick(game, house)
            for title in ("Who are", "weapon", ""):
                wait_page(game, title)
                game.press("A", 6)
            self.wait_for("FIGHTERS")
            met.append(self.offers())
            game.close()
        self.assertEqual(*met)

    def test_b1_b61_only_a_warlord_may_start_with_less_than_two(self) -> None:
        for house, title, fewer in (
            ("Warlord", "up to two", True),
            ("Beastmaster", "Take two", False),
            ("Standard Bearer", "Take two", False),
        ):
            for taken in (0, 1, 2):
                with self.subTest(house, taken=taken):
                    game = super().begin(seed=7)
                    wait_page(game, "house")
                    pick(game, house)
                    for page in ("Who are", "weapon", ""):
                        wait_page(game, page)
                        game.press("A", 6)
                    self.wait_for("FIGHTERS")
                    wait_page(game, title)
                    for _ in range(taken):
                        game.press("A", 6)
                    go_to(game, "alone" if fewer and not taken else "my team")
                    game.screenshot(f"start_{house.split()[0]}_{taken}")
                    game.press("A", 20)
                    if fewer or taken == 2:
                        self.leave("FIGHTERS")
                        self.assertEqual(len(list(game.units("blue"))), 1 + taken)
                    else:
                        self.assertIn("two of them", wait_page(game, title).about[1])
                        self.assertEqual(len(list(game.units("blue"))), 1)
                    game.close()


class AloneAtTheTop(House):
    def test_b61_the_bonus_goes_by_the_empty_places(self) -> None:
        for (size, champion), bonus in BONUS.items():
            with self.subTest(size=size, champion=champion):
                game = self.begin(step="REST", won=1)
                wait_page(game, "one thing")
                self.team_of(size)
                if champion:
                    game.write(game.place("gRun") + MATE[0] + SECOND, bytes([constant("JOB_HERO")]))
                before = self.noble()
                self.to_fight()
                self.assertEqual(tuple(b - a for a, b in zip(before, self.noble(), strict=True)), bonus)
                self.assertEqual(game.unit("lord").health, game.unit("lord").max_health)
                game.close()

    def test_b61_the_other_houses_have_none(self) -> None:
        for house in ("STANDARD_BEARER", "BEASTMASTER"):
            game = self.begin(step="ROAD", house=house)
            self.to_fight()
            self.assertEqual(self.noble(), tuple(BASE.values()), house)
            game.close()

    def test_b61_whoever_falls_doesnt_change_it(self) -> None:
        game = self.begin(step="ROAD")
        self.to_fight()
        before = self.noble()
        self.assertEqual(before, (20, 6, 5, 3))
        game.write(game.unit_address("orsa") + 12, b"\5\0\0\0")
        game.pass_turn()
        self.assertEqual(self.noble(), before)

    def test_b61_it_is_theirs_only_for_the_bout(self) -> None:
        for cut in (False, True):
            with self.subTest(switched_off=cut):
                game = self.begin(step="ROAD")
                self.to_fight()
                if cut:
                    game.act("kesh", game.unit("kesh").at)
                    game.power_cycle()
                    game.leave_title()
                    game.wait_for_turn()
                    self.assertEqual(self.noble(), (20, 6, 5, 3))
                self.win()
                self.wait_for("LEVEL")
                health, power, speed, defense = self.noble()
                self.assertEqual(health, BASE["health"] + 1, "and one for the level")
                for now, name in ((power, "attack"), (speed, "speed"), (defense, "defense")):
                    self.assertIn(now - BASE[name], (0, 1), name)
                self.assertLessEqual(game.unit("lord").health, health)
                game.close()

    def test_b61_wounds_stay_wounds(self) -> None:
        """The noble has 17, and 3 more with a team of three. A win heals a third, and the level gives one."""
        won = {
            "unhurt": (5, 8, 5),
            "hurt less than the bonus": (10, 11, 10),
            "hurt more than the bonus": (10, 8, 8),
            "healed": (5, 12, 9),
        }
        for name, (before, after, left) in won.items():
            with self.subTest(name):
                game = self.begin(step="ROAD")
                self.wait_for("ROAD")
                game.set("lord", health=before)
                self.to_fight()
                self.assertEqual(game.unit("lord").health, before + 3)
                game.set("lord", health=after)
                self.win()
                self.wait_for("LEVEL")
                self.assertEqual(game.unit("lord").health, left + 6 + 1)
                game.close()

    def test_b61_it_stops_at_what_the_game_can_count(self) -> None:
        game = self.begin(step="ROAD")
        self.wait_for("ROAD")
        lord = game.unit_address("lord")
        game.write(lord + 0x12, bytes([62, 62]))
        game.write(lord + 0x14, bytes([30]))
        self.to_fight()
        self.assertEqual(self.noble()[:2], (63, 31))
        self.win()
        self.wait_for("LEVEL")
        self.assertIn(self.noble()[0], (62, 63))
        self.assertIn(self.noble()[1], (30, 31))


class LettingGo(House):
    def test_b61_a_warlord_can_let_people_go_and_still_rest(self) -> None:
        game = self.begin(step="REST", won=1)
        wait_page(game, "one thing")
        for left in (["lord", "kesh"], ["lord"]):
            pick(game, "Let someone go")
            wait_page(game, "Who leaves")
            game.press("A", 6)
            seen = wait_page(game, "one thing")
            self.assertEqual(self.team(), left)
        self.assertNotIn("Let someone go", all_rows(game), "nobody is left to go")
        pick(game, "Patch")
        wait_page(game, "patched")
        game.press("A", 6)
        self.leave("REST")
        self.assertEqual(seen.count, 3)

    def test_b61_they_can_change_their_mind(self) -> None:
        game = self.begin(step="REST", won=1)
        pick(game, "Let someone go")
        wait_page(game, "Who leaves")
        game.press("B", 6)
        wait_page(game, "one thing")
        self.assertEqual(self.team(), ["lord", "orsa", "kesh"])

    def test_b61_whoever_was_let_go_stays_gone(self) -> None:
        game = self.begin(step="REST", won=1)
        pick(game, "Let someone go")
        wait_page(game, "Who leaves")
        game.press("A", 6)
        wait_page(game, "one thing")
        pick(game, "Recruit")
        wait_page(game, "joins")
        self.assertFalse([row for row in all_rows(game) if "Orsa" in row])

    def test_b61_only_a_warlord_sends_people_away(self) -> None:
        for house in ("STANDARD_BEARER", "BEASTMASTER"):
            game = self.begin(step="REST", won=1, house=house)
            wait_page(game, "one thing")
            self.assertNotIn("Let someone go", all_rows(game), house)
            game.close()

    def test_b61_the_page_says_what_it_is_worth(self) -> None:
        game = self.begin(step="REST", won=1)
        self.assertIn("+6 health, +4 attack", " ".join(go_to(game, "Let someone go").about))
        game.screenshot("warlord_rest")
