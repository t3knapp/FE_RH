"""Past lives, in the real game: B94. What each past does is in docs/arena/PAST_LIVES.md."""

import unittest
from typing import Any

from building import AXE_STEEL, LANCE_STEEL, PASTS, SWORD_STEEL, BuildFight, BuildTest, person_of
from resting import Rest, all_rows, pick, wait_page, wait_past

from game import CHARACTER, TITLE, UNIT, constant, symbol

FIRST_BLOOD, ALL_BLOOD = 1, 3  # DEMAND_, road.h


class Counting(unittest.TestCase):
    def run_with(self, noble: str) -> BuildFight:
        """A run with the noble, Orsa and Kesh, on the sand"""
        fight = BuildFight()
        self.addCleanup(fight.close)
        fight.wait(TITLE)
        fight.start_run(1, "READY")
        fight.noble_was(noble)
        for _ in range(60):
            if fight.find_proc("sProc_Menu"):
                break
            fight.wait(10)
        fight.choose("Fight")
        fight.wait_for_turn()
        fight.animations_off()
        return fight

    def shared(self, fight: BuildFight) -> set[str]:
        bits = fight.read(fight.place("gPasts") + 1, 1)[0]
        return {name for i, name in enumerate(PASTS[1:]) if bits >> i & 1}

    def test_b94_two_with_the_same_past_share_it(self) -> None:
        self.assertEqual(self.shared(self.run_with("SAILOR")), {"SAILOR"})  # with Orsa

    def test_b94_nobody_shares_what_only_one_was(self) -> None:
        self.assertEqual(self.shared(self.run_with("PRIEST")), set())


class HowMany(BuildTest):
    def team_of(self, noble: str, *people: str) -> BuildFight:
        """The noble, and these in the places of Orsa, Kesh and Wick, as a bout begins"""
        fight = self.duel()
        for who, person in zip(("orsa", "kesh", "wick"), people, strict=True):
            character = symbol("gCharacterData") + (constant(f"PID_{person.upper()}") - 1) * 0x34
            fight.write(fight.unit_address(who), character.to_bytes(4, "little"))
        fight.noble_was(noble)
        fight.call("Pasts_BoutBegins")
        return fight

    def bits(self, fight: BuildFight) -> tuple[bool, bool]:
        shared, big = fight.read(fight.place("gPasts") + 1, 2)
        bit = 1 << (PASTS.index("THIEF") - 1)
        return bool(shared & bit), bool(big & bit)

    def test_b95_two_share_and_three_have_the_big_one(self) -> None:
        for noble, people, expected in (
            ("PRIEST", ("orsa", "kesh", "wick"), (False, False)),
            ("THIEF", ("orsa", "kesh", "tully"), (True, False)),
            ("THIEF", ("orsa", "nettle", "tully"), (True, True)),
            ("THIEF", ("sabra", "nettle", "rook"), (True, True)),
        ):
            with self.subTest(noble, people=people):
                self.assertEqual(self.bits(self.team_of(noble, *people)), expected)

    def test_b95_a_fall_changes_nothing(self) -> None:
        fight = self.team_of("THIEF", "orsa", "nettle", "tully")
        lord = fight.unit_address("lord")
        self.assertEqual(fight.call("Past_Reach", lord), 2)
        slot = 3
        fight.write(symbol("gUnitArrayBlue") + (slot - 1) * UNIT + 12, b"\5\0\0\0")
        fight.pass_turn("miss", "miss")
        self.assertEqual((self.bits(fight), fight.call("Past_Reach", lord)), ((True, True), 2))

    def test_b95_three_scholars_teach_everyone(self) -> None:
        for people, expected in (
            (("orsa", "ash", "wick"), (100, 0, 100, 0)),
            (("cael", "ash", "wick"), (100, 100, 100, 100)),
        ):
            with self.subTest(people):
                fight = self.team_of("SCHOLAR", *people)
                fight.write(fight.place("gRun") + 5, b"\3")  # the third bout is won
                team = [symbol("gUnitArrayBlue") + place * UNIT for place in range(4)]
                self.assertEqual(tuple(fight.call("Past_ExtraExp", unit) for unit in team), expected)


class Choosing(unittest.TestCase):
    def test_b94_the_noble_picks_one_of_eight_at_the_start(self) -> None:
        with Rest.at("PAST", won=0) as game:
            wait_page(game)
            self.assertEqual(len(all_rows(game)), 8)
            pick(game, "Thief")
            wait_past(game, "PAST")
            self.assertEqual(game.read(game.place("gPasts"), 1)[0], PASTS.index("THIEF"))

    def test_b94_the_page_of_fighters_says_who_they_were(self) -> None:
        with Rest.at("FIGHTERS", won=0) as game:
            seen = wait_page(game)
            words = {name.capitalize() for name in PASTS[1:]}
            self.assertEqual(len(words & set(" ".join(seen.about).replace(",", " ").split())), 2, seen)


class Soldiers(BuildTest):
    def test_b94_two_soldiers_hit_harder_where_a_teammate_hit_before(self) -> None:
        fight = self.duel(LANCE_STEEL, LANCE_STEEL)
        fight.past("SOLDIER")
        # Kesh was no soldier, so Teval's place is taken by someone who was: the noble
        fight.noble_was("SOLDIER")
        fight.plain("lord", LANCE_STEEL)
        fight.stand("lord", (4, 5))
        before = fight.aim("lord", (4, 6), "rival")[0].damage
        for _ in range(4):
            fight.press("B", 30)
        self.attack(fight, "hit", "miss")
        self.assertEqual(fight.aim("lord", (4, 6), "rival")[0].damage, before + 2)
        for _ in range(4):
            fight.press("B", 30)
        fight.pass_turn("miss", "miss")
        self.assertEqual(fight.aim("lord", (4, 6), "rival")[0].damage, before, "only this turn")

    def test_b94_with_three_a_lance_beside_the_rival_strikes_too(self) -> None:
        fight = self.duel(SWORD_STEEL, SWORD_STEEL)
        fight.past("SOLDIER", big=True)
        fight.plain("wick", LANCE_STEEL)
        fight.stand("wick", (4, 6))
        fight.aim("kesh", (3, 7), "rival")
        fight.strike("hit", "miss", "hit")
        self.assertEqual(fight.health("rival"), 40 - 11 - (5 + 10 - 2))

    def test_b95_a_lance_that_joins_in_is_never_a_critical(self) -> None:
        fight = self.duel(more=())
        fight.past("SOLDIER", big=True)
        fight.plain("orsa", LANCE_STEEL, skill=30)
        fight.stand("orsa", (4, 6))
        damage = fight.aim("kesh", (3, 7), "rival")[0].damage
        fight.strike("hit", "miss", "hit crit")
        self.assertEqual(fight.health("rival"), 40 - damage - (5 + 10 - 2))


class Sailors(BuildTest):
    def two_rivals(self, **changes: Any) -> BuildFight:
        fight = self.duel(AXE_STEEL, SWORD_STEEL, more=("rival_blade",), **changes)
        fight.stand("rival_blade", (5, 7))
        fight.plain("rival_blade", SWORD_STEEL)
        return fight

    def test_b94_what_an_axe_has_left_goes_on(self) -> None:
        fight = self.two_rivals(rival={"health": 4})
        fight.noble_was("SAILOR")
        fight.past("SAILOR")
        fight.stand("orsa", (3, 6))  # Orsa was a sailor
        fight.plain("orsa", AXE_STEEL)
        damage = fight.aim("orsa", (4, 6), "rival")[0].damage
        fight.strike("hit")
        self.assertEqual(fight.health("rival_blade"), 40 - (damage - 4))

    def test_b94_with_three_every_axe_does_half_beside(self) -> None:
        fight = self.two_rivals()
        fight.past("SAILOR", big=True)
        damage = fight.aim("kesh", (3, 7), "rival")[0].damage
        fight.strike("hit", "miss")
        self.assertEqual(fight.health("rival_blade"), 40 - damage // 2)


class Duelists(BuildTest):
    def test_b94_two_duelists_strike_criticals_more_often(self) -> None:
        fight = self.duel()
        self.assertEqual(self.difference(fight, lambda: fight.past("DUELIST")), (0, 0, 10))

    def test_b94_with_three_everyone_does_and_duelists_twice_as_much(self) -> None:
        fight = self.duel()
        self.assertEqual(self.difference(fight, lambda: fight.past("DUELIST", big=True)), (0, 0, 20))
        fight = self.duel()
        fight.plain("orsa", SWORD_STEEL)
        fight.stand("orsa", (4, 5))
        before = fight.aim("orsa", (4, 6), "rival")[0].crit
        for _ in range(4):
            fight.press("B", 30)
        fight.past("DUELIST", big=True)
        self.assertEqual(fight.aim("orsa", (4, 6), "rival")[0].crit, before + 10)

    def test_b94_only_with_swords(self) -> None:
        fight = self.duel(AXE_STEEL)
        self.assertEqual(self.difference(fight, lambda: fight.past("DUELIST", big=True)), (0, 0, 0))

    def test_b94_with_three_a_sword_critical_knocks_the_weapon_loose(self) -> None:
        fight = self.duel()
        fight.past("DUELIST", big=True)
        self.attack(fight, "hit crit", "miss")
        self.assertEqual(fight.state("rival", "disarmed"), 1)
        sand = fight.read(fight.place("gSand"), 14 * 8)
        self.assertIn(SWORD_STEEL, sand[::8])


class Thieves(BuildTest):
    def drop(self, fight: BuildFight, item: int, at: tuple[int, int]) -> None:
        fight.write(fight.place("gSand"), bytes([item, 15, *at, 0, 0]))

    def test_b94_a_thief_fights_with_whatever_lies_there(self) -> None:
        fight = self.duel(SWORD_STEEL)
        fight.past("THIEF")
        fight.becomes("wick", "lark")  # who was a thief. Still a Trapper, who can use no axe
        fight.stand("lark", (4, 4))
        fight.write(fight.unit_address("lark") + 30, bytes(10))
        self.drop(fight, AXE_STEEL, (4, 6))
        fight.walk("lark", 4, 6)
        fight.choose("Take")
        self.assertIn("Attack", fight.menu())

    def test_b156_a_weapon_that_we_put_down_is_not_found(self) -> None:
        fight = self.duel()
        fight.past("THIEF")
        fight.becomes("wick", "lark")
        fight.stand("lark", (4, 4))
        fight.write(fight.unit_address("lark") + 30, bytes([SWORD_STEEL, 20, SWORD_STEEL, 20]) + bytes(6))
        plain = fight.aim("lark", (4, 6), "rival")[0]
        for _ in range(4):
            fight.press("B", 30)
        self.drop(fight, AXE_STEEL, (4, 6))
        fight.walk("lark", 4, 6)
        fight.choose("Take")
        fight.press("A", 30)  # leaves a sword
        self.assertEqual([item for item, _ in fight.unit("lark").items], [SWORD_STEEL, AXE_STEEL])
        fight.choose("Take")
        fight.press("D", 8)
        fight.press("A", 30)  # leaves the axe, and has the sword back
        self.assertEqual([item for item, _ in fight.unit("lark").items], [SWORD_STEEL, SWORD_STEEL])
        fight.choose("Attack")
        fight.press("A", 30)
        seen = fight.forecast()[0]
        self.assertEqual((seen.damage, seen.crit), (plain.damage, plain.crit))

    def first_hits(self, big: bool, who: str) -> list[tuple[int, int]]:
        """Damage and critical with a sword off the sand, against one from home"""
        fight = self.duel()
        fight.past("THIEF", big=big)
        if who == "lark":
            fight.becomes("wick", who)
        fight.plain(who, SWORD_STEEL)
        fight.stand(who, (4, 4))
        plain = fight.aim(who, (4, 6), "rival")[0]
        for _ in range(4):
            fight.press("B", 30)
        fight.write(fight.unit_address(who) + 30, bytes(10))
        self.drop(fight, SWORD_STEEL, (4, 6))
        fight.walk(who, 4, 6)
        fight.choose("Take")
        fight.choose("Attack")
        fight.press("A", 30)
        seen = [fight.forecast()[0]]
        fight.strike("hit", "miss")
        fight.pass_turn("miss", "miss", "miss")
        seen.append(fight.aim(who, (4, 6), "rival")[0])
        return [(s.damage - plain.damage, s.crit - plain.crit) for s in seen]

    def test_b94_the_first_hit_with_it_is_stronger(self) -> None:
        self.assertEqual(self.first_hits(big=False, who="lark"), [(5, 20), (0, 0)])

    def test_b94_with_three_for_everyone(self) -> None:
        self.assertEqual(self.first_hits(big=True, who="orsa"), [(5, 20), (0, 0)])
        self.assertEqual(self.first_hits(big=False, who="orsa"), [(0, 0), (0, 0)])

    def test_b94_with_three_from_two_tiles_away(self) -> None:
        fight = self.duel()
        self.drop(fight, AXE_STEEL, (2, 5))
        fight.walk("kesh", 2, 7)
        self.assertNotIn("Take", fight.menu())
        fight.press("B", 30)
        fight.press("B", 30)
        fight.past("THIEF", big=True)
        fight.walk("kesh", 2, 7)
        fight.choose("Take")
        self.assertIn(AXE_STEEL, [item for item, _ in fight.unit("kesh").items])


class Brawlers(BuildTest):
    def bonus(self, big: bool, who: str, health: int) -> int:
        fight = self.duel()
        if who == "rook":  # who was a brawler. In Orsa's place
            fight.becomes("orsa", who)
        fight.plain(who, SWORD_STEEL, health=health)
        fight.stand(who, (4, 5))
        before = fight.aim(who, (4, 6), "rival")[0].damage
        for _ in range(4):
            fight.press("B", 30)
        fight.past("BRAWLER", big=big)
        return fight.aim(who, (4, 6), "rival")[0].damage - before

    def test_b94_two_brawlers_hit_harder_under_half_health(self) -> None:
        self.assertEqual([self.bonus(False, "rook", h) for h in (19, 20)], [5, 0])

    def test_b94_with_three_everyone_does_under_three_quarters(self) -> None:
        self.assertEqual([self.bonus(True, "wick", h) for h in (29, 30)], [5, 0])
        self.assertEqual(self.bonus(False, "wick", 19), 0)


class Priests(BuildTest):
    def pay(self, big: bool) -> BuildFight:
        """An encore, for 3 roar. The noble was a priest and Orsa not."""
        fight = self.duel()
        fight.noble_was("PRIEST")
        fight.past("PRIEST", big=big)
        for who in ("lord", "orsa"):
            fight.set(who, health=10, max_health=30)
        fight.roar = 6
        self.attack(fight, "miss", "miss")
        fight.point(*fight.unit("kesh").at)
        fight.press("A", 40)
        fight.choose("Encore")
        fight.settle()
        return fight

    def test_b94_priests_heal_when_roar_is_paid(self) -> None:
        fight = self.pay(big=False)
        self.assertEqual((fight.health("lord"), fight.health("orsa")), (22, 10))

    def test_b94_with_three_everyone_heals_and_is_guarded(self) -> None:
        fight = self.pay(big=True)
        self.assertEqual((fight.health("lord"), fight.health("orsa")), (22, 22))
        with_it = fight.aim("kesh", (3, 7), "rival")[1].damage
        for _ in range(4):
            fight.press("B", 30)
        fight.pass_turn("miss", "miss")
        self.assertEqual(
            fight.aim("kesh", fight.unit("kesh").at, "rival")[1].damage, with_it + 3, "until our next turn"
        )


class Performers(BuildTest):
    def cheer(self, fight: BuildFight, who: str, *dice: str) -> int:
        """How the roar changes with one attack"""
        fight.roar = 3
        fight.attack(who, (4, 6), "rival", *dice)
        return fight.roar - 3

    def stage(self, health: int = 40) -> BuildFight:
        """The noble was a performer and Orsa not. Both stand by."""
        fight = self.duel(rival={"health": health})
        fight.noble_was("PERFORMER")
        fight.past("PERFORMER")
        for who, at in (("lord", (4, 5)), ("orsa", (3, 5))):
            fight.plain(who, SWORD_STEEL)
            fight.stand(who, at)
        return fight

    def test_b94_the_first_critical_pays_one_more(self) -> None:
        fight = self.stage()
        self.assertEqual(self.cheer(fight, "lord", "hit crit", "miss"), 2)
        fight.set("rival", health=40)
        fight.pass_turn("miss", "miss", "miss")
        self.assertEqual(self.cheer(fight, "lord", "hit crit", "miss"), 1)

    def test_b94_the_first_down_pays_one_more(self) -> None:
        self.assertEqual(self.cheer(self.stage(health=1), "lord", "hit"), 2)

    def test_b95_a_performers_first_undoing_pays(self) -> None:
        for who, pays in (("wick", [1, 0]), ("orsa", [0, 0])):
            with self.subTest(who):
                fight = self.duel()
                fight.past("PERFORMER")
                fight.roar = 3
                units = fight.unit_address("rival"), fight.unit_address(who)
                fight.write(0x0203FF80, b"".join(unit.to_bytes(4, "little") for unit in units))
                seen = []
                for _ in range(2):
                    before = fight.roar
                    fight.call("Pasts_SeeUndone", 0x0203FF80)
                    seen.append(fight.roar - before)
                self.assertEqual(seen, pays)

    def test_b94_only_for_a_performer(self) -> None:
        self.assertEqual(self.cheer(self.stage(health=1), "orsa", "hit"), 1)


class Scholars(BuildTest):
    def test_b94_a_scholars_level_comes_after_fights_3_and_6(self) -> None:
        """The noble was a scholar, and Cael too, who has Kesh's place. Orsa wasn't."""
        for won, expected in ((2, 0), (3, 1), (4, 0), (6, 1), (8, 0)):
            with self.subTest(won):
                game = self.run_bout(won - 1, PASTS.index("SCHOLAR"))
                cael = symbol("gCharacterData") + (person_of("cael") - 1) * CHARACTER
                game.write(game.unit_address("kesh"), cael.to_bytes(4, "little"))
                game.write(game.unit_address("captain") + 12, b"\5\0\0\0")
                game.act("lord", game.unit("lord").at)
                for _ in range(100):
                    if game.day_is_on():
                        break
                    game.press("A", 10)
                wait_page(game, "stronger")
                lord, orsa, there = (game.read(game.unit_address(who) + 8, 1)[0] for who in ("lord", "orsa", "cael"))
                self.assertEqual((lord, there, orsa), (2 + expected, 2 + expected, 2))


class SecondDemand(BuildTest):
    def demands(self, big: bool) -> tuple[int, int]:
        """What the crowd wants after its first demand was met by turn 2, and the roar that paid"""
        fight = self.duel(more=("rival_blade",), rival={"health": 1})
        fight.stand("rival_blade", (12, 8))
        fight.write(fight.place("gDemand"), bytes([FIRST_BLOOD, 0]))
        if big:
            fight.past("PERFORMER", big=True)
        fight.roar = 3
        fight.becomes("kesh", "teval")  # no performer, or the down would pay one more
        fight.attack("teval", (3, 7), "rival", "hit")
        return fight.read(fight.place("gDemand"), 1)[0], fight.roar - 3

    def test_b94_with_three_performers_the_crowd_wants_more(self) -> None:
        self.assertEqual(self.demands(big=False), (0, 3))
        self.assertEqual(self.demands(big=True), (ALL_BLOOD, 3))


class OneAtATime(BuildTest):
    def test_b95_the_second_demand_waits_for_the_gift(self) -> None:
        fight = self.duel(more=("rival_blade",), rival={"health": 1})
        fight.stand("rival_blade", (12, 8))
        fight.write(fight.place("gDemand"), bytes([FIRST_BLOOD, 0]))
        fight.past("PERFORMER", big=True)
        fight.roar = 6
        fight.aim("kesh", (3, 7), "rival")
        fight.dice("hit")
        fight.press("A", 5)
        start, size, popup = symbol("sProcArray"), 0x6C, symbol("ProcScr_Popup").to_bytes(4, "little")
        most = total = last = 0
        for _ in range(250):
            data = fight.read(start, 64 * size)
            up = sum(data[i : i + 4] == popup for i in range(0, len(data), size))
            most, total, last = max(most, up), total + (up > last), up
            fight.wait(3)
        self.assertEqual((most, total), (1, 2))


if __name__ == "__main__":
    unittest.main()
