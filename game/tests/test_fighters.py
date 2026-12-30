"""Everyone who can join, what is special about each, and captains who come along: TEAM.md, FIGHTERS.md and B28."""

import struct
import unittest
from collections import Counter

from building import AXE_STEEL, BOW_STEEL, FIRE, HEAL, SWORD_STEEL, BuildFight, BuildTest
from fighting import Fight
from resting import Rest, pick, too_long, wait_page
from test_teams import EPITHETS, RoadTest

from game import CHARACTER, STEPS, TITLE, constant, symbol

EVERYONE = {
    **{"orsa": "CRUSHER", "kesh": "BLADE", "wick": "TRAPPER", "teval": "SHIELD", "ystra": "ARCHER", "sen": "TRAPPER"},
    **{"vey": "BLADE", "moth": "MAGE", "bram": "CRUSHER", "corin": "ARCHER", "berrin": "SHIELD", "mirel": "SURGEON"},
    **{"idris": "SPEAR", "nettle": "SPEAR", "sabra": "HEXER", "rook": "BLADE", "tully": "ENCHANTER", "quill": "MAGE"},
    **{"cael": "SURGEON", "vesper": "HEXER", "dunmar": "CRUSHER", "marrek": "SPEAR", "ash": "ARCHER"},
    "lark": "ENCHANTER",
}
OPEN_AT_FIRST = ("BLADE", "CRUSHER", "SHIELD", "ARCHER", "MAGE", "SURGEON", "TRAPPER")
FIRST_PASTS, LATER_PASTS = {1, 2, 3, 7}, {4, 5, 6, 8}  # soldier, sailor, duelist and performer; the rest of pasts.h
SPARED = struct.Struct("<BB")
GONE = 0x80  # on a job: joined, or finished
STEP, SIZE = 4, 8  # in struct Run
MATES, MATE, STARTED = 24, 12, 8  # struct Mate in struct Run, and the class they began as
ROLLED = 26  # where struct Rest keeps who was rolled


def person(who: str) -> int:
    return constant(f"PID_{who.upper()}")


class Roster(RoadTest):
    def test_twenty_four_people_and_the_classes_they_start_as(self) -> None:
        game = self.game
        roster = game.call("Team_Roster", 0x0203FF80)
        size = game.u32(0x0203FF80)
        found = {game.read(roster + i * 4, 2) for i in range(size)}
        self.assertEqual(found, {bytes([person(who), constant(f"JOB_{job}")]) for who, job in EVERYONE.items()})
        self.assertEqual(size, 24)

    def test_b94_twelve_suit_the_first_run_and_every_later_past_has_five(self) -> None:
        pasts = {who: {self.game.call("Past_Of", person(who), which) for which in (0, 1)} for who in EVERYONE}
        self.assertTrue(all(len(two) == 2 and 0 not in two for two in pasts.values()), pasts)
        first = [who for who, two in pasts.items() if two <= FIRST_PASTS and EVERYONE[who] in OPEN_AT_FIRST]
        self.assertEqual(len(first), 12)
        count = Counter(past for two in pasts.values() for past in two)
        self.assertEqual({count[past] for past in LATER_PASTS}, {5})
        self.assertGreaterEqual(min(count[past] for past in FIRST_PASTS), 6)


class Quirks(BuildTest):
    """Kesh's place in a duel is taken by whoever is asked about. Quirks only count in a run."""

    def plays(self, who: str, ours: int = SWORD_STEEL, theirs: int = SWORD_STEEL, **more) -> BuildFight:
        fight = self.duel(ours, theirs, **more)
        fight.write(fight.place("gRun") + STEP, bytes([STEPS.index("FIGHT")]))
        fight.write(fight.place("gRun") + SIZE, b"\3")
        for place in range(3):  # a fixed fight's people aren't a run's until they began as something
            fight.write(fight.place("gRun") + MATES + place * MATE + STARTED, bytes([constant("JOB_TRAPPER")]))
        self.becomes(fight, "kesh", who)
        self.who = who
        return fight

    def becomes(self, fight: BuildFight, whom: str, who: str) -> None:
        if whom != who:
            there = symbol("gCharacterData") + (person(who) - 1) * CHARACTER
            fight.write(fight.unit_address(whom), struct.pack("<I", there))

    def look(self, fight: BuildFight, at: str = "rival", to: tuple[int, int] = (3, 7)):
        seen = fight.aim(self.who, to, at)
        for _ in range(4):
            fight.press("B", 30)
        return seen

    def nobody(self, fight: BuildFight) -> None:
        """The same person, as in a fixed fight, where quirks don't count"""
        fight.write(fight.place("gRun") + STEP, b"\0")

    def adds(self, who: str, side: int = 0, change=None, **more) -> tuple[int, int, int]:
        """What who's quirk changes in the forecast: damage, hit, critical"""
        fight = self.plays(who, **more)
        if change:
            change(fight)
        mine = self.look(fight)[side]
        self.nobody(fight)
        other = self.look(fight)[side]
        return mine.damage - other.damage, mine.hit - other.hit, mine.crit - other.crit

    def test_no_quirk_counts_in_a_fixed_fight(self) -> None:
        fight = self.plays("wick")
        before = self.look(fight)[0]
        fight.write(fight.place("gRun") + STEP, b"\0")
        self.assertEqual(before.hit - self.look(fight)[0].hit, 15)

    def test_wick_hits_more_surely(self) -> None:
        self.assertEqual(self.adds("wick", rival={"speed": 20}), (0, 15, 0))

    def test_kesh_strikes_the_unhurt_where_it_counts(self) -> None:
        self.assertEqual(self.adds("kesh"), (0, 0, 10))
        self.assertEqual(self.adds("kesh", rival={"health": 39}), (0, 0, 0))

    def test_teval_fights_better_beside_nobody(self) -> None:
        self.assertEqual(self.adds("teval"), (3, 0, 0))
        self.assertEqual(self.adds("teval", change=lambda f: f.stand("orsa", (3, 6))), (0, 0, 0))

    def test_bram_counts_the_rivals_beside_him(self) -> None:
        fight = self.plays("bram", more=("rival_blade", "rival_brute"))
        alone = self.look(fight)[0].damage
        fight.stand("rival_blade", (3, 8))
        fight.stand("rival_brute", (3, 6))
        self.assertEqual(self.look(fight)[0].damage - alone, 2)

    def test_moth_burns_brighter_for_a_loud_crowd(self) -> None:
        for roar, more in ((4, 0), (5, 2)):
            with self.subTest(roar):
                added = self.adds("moth", ours=FIRE, change=lambda f, n=roar: setattr(f, "roar", n))
                self.assertEqual(added, (more, 0, 0))

    def test_berrin_is_hard_to_hurt_first(self) -> None:
        self.assertEqual(self.adds("berrin", side=1), (-3, 0, 0))
        self.assertEqual(self.adds("berrin", side=1, kesh={"health": 39}), (0, 0, 0))

    def test_idris_is_after_captains(self) -> None:
        self.assertEqual(self.adds("idris"), (0, 0, 0))
        fight = self.plays("idris")
        plain = self.look(fight)[0].damage
        fight.is_captain("rival", True)
        self.assertEqual(self.look(fight)[0].damage - plain, 4)

    def test_nettle_strikes_whoever_is_stuck(self) -> None:
        fight = self.plays("nettle", ours=AXE_STEEL)
        plain = self.look(fight)[0].damage
        for what in ("held", "offBalance"):
            with self.subTest(what):
                fight.set_state("rival", what)
                self.assertEqual(self.look(fight)[0].damage - plain, 3)
                fight.set_state("rival", what, 0)
        fight.trouble("rival", "frozen")
        self.assertEqual(self.look(fight)[0].damage - plain, 3)

    def test_sabra_sees_criticals_coming(self) -> None:
        fight = self.plays("sabra", rival={"skill": 30})
        self.assertEqual(self.look(fight)[1].crit, 0)
        self.nobody(fight)
        self.assertGreaterEqual(self.look(fight)[1].crit, 25)

    def test_rook_hits_back_harder(self) -> None:
        self.assertEqual(self.adds("rook"), (0, 0, 0))
        taken = []
        for who in ("rook", "tully"):
            fight = self.plays(who, rival={"health": 60, "max_health": 60})
            fight.stand(who, (3, 7))
            fight.pass_turn("miss", "hit")
            taken.append(60 - fight.health("rival"))
        self.assertEqual(taken[0] - taken[1], 2)

    def test_tullys_weapon_never_wears_out(self) -> None:
        left = []
        for who in ("tully", "rook"):
            fight = self.plays(who)
            fight.attack(who, (3, 7), "rival", "hit", "miss")
            left.append(fight.unit(who).items[0][1])
        self.assertEqual(left, [30, 29])

    def test_quill_picks_on_whoever_is_in_trouble(self) -> None:
        fight = self.plays("quill", ours=FIRE)
        plain = self.look(fight)[0].damage
        fight.trouble("rival", "burning")
        self.assertEqual(self.look(fight)[0].damage - plain, 2)
        fight.trouble("rival", "shocked")
        self.assertEqual(self.look(fight)[0].damage - plain, 4)

    def test_vesper_unnerves_whoever_stands_beside(self) -> None:
        self.assertEqual(self.adds("vesper", side=1), (-2, 0, 0))
        fight = self.plays("vesper")  # a rival beside Vesper who strikes somebody else
        fight.stand("vesper", (12, 5))
        self.becomes(fight, "orsa", "tully")
        fight.plain("tully", SWORD_STEEL)
        fight.stand("tully", (4, 5))
        self.who = "tully"
        away = self.look(fight, to=(4, 6))[1].damage
        fight.stand("vesper", (3, 7))
        self.assertEqual(self.look(fight, to=(4, 6))[1].damage - away, -2)

    def test_marrek_steadies_whoever_stands_beside(self) -> None:
        fight = self.plays("wick", rival={"speed": 25})
        away = self.look(fight)[0].hit
        self.becomes(fight, "orsa", "marrek")
        fight.stand("marrek", (3, 6))
        self.assertEqual(self.look(fight)[0].hit - away, 10)

    def test_ash_fights_for_the_fallen(self) -> None:
        fight = self.plays("ash")
        plain = self.look(fight)[0].damage
        fight.call("Fighter_Falls", fight.unit_address("orsa"), 0, 2)
        fight.wait(120)
        self.assertEqual(self.look(fight)[0].damage - plain, 2)

    def test_vey_strikes_twice_when_a_little_faster(self) -> None:
        for who, speed, hits in (("vey", 7, 1), ("vey", 8, 2), ("tully", 8, 1), ("tully", 9, 2)):
            with self.subTest(who=who, speed=speed):
                fight = self.plays(who, kesh={"speed": speed}, rival={"health": 60, "max_health": 60})
                damage = self.look(fight)[0].damage
                fight.attack(who, (3, 7), "rival", *(("hit", "miss", "hit")[: 1 + hits]))
                self.assertEqual(60 - fight.health("rival"), damage * hits)

    def test_orsa_is_never_knocked_off_balance(self) -> None:
        for who, falls in (("orsa", 0), ("tully", 1)):
            with self.subTest(who):
                fight = self.plays("tully", ours=SWORD_STEEL, theirs=0x16)  # their lance beats a sword
                self.becomes(fight, "orsa", "bram")
                self.becomes(fight, "tully", who)
                fight.set_state(who, "offBalance", 0)
                fight.stand(who, (3, 7))
                fight.pass_turn("hit", "miss")
                seen = fight.state(who, "offBalance")
                self.assertEqual(seen, falls)

    def test_sen_walks_through_rivals_and_corin_far_at_first(self) -> None:
        for who, more in (("sen", 0), ("corin", 2)):
            with self.subTest(who):
                fight = self.plays(who, more=("rival_blade", "rival_brute"))
                fight.stand(who, (7, 4))
                ways = []
                for name in (who, "tully"):
                    self.becomes(fight, self.who, name)
                    self.who = name
                    if who == "sen":  # a corner of the arena shut in by two rivals
                        fight.stand(name, (2, 2))
                        fight.stand("rival", (3, 2))
                        fight.stand("rival_blade", (2, 3))
                        fight.stand("rival_brute", (1, 3))
                    fight.point(*fight.unit(name).at)
                    fight.press("A", 40)
                    rows = fight.u32(symbol("gBmMapMovement"))
                    ways.append(sum(n < 120 for y in range(10) for n in fight.read(fight.u32(rows + 4 * y), 15)))
                    fight.press("B", 30)
                self.assertGreater(ways[0], ways[1])
                if more:
                    fight.pass_turn()
                    self.becomes(fight, "tully", who)
                    fight.stand(who, (7, 4))
                    fight.point(7, 4)
                    fight.press("A", 40)
                    rows = fight.u32(symbol("gBmMapMovement"))
                    later = sum(n < 120 for y in range(10) for n in fight.read(fight.u32(rows + 4 * y), 15))
                    self.assertLess(later, ways[0], "only on the first turn")

    def test_ystra_reaches_for_weapons(self) -> None:
        for who, sees in (("ystra", True), ("tully", False)):
            fight = self.plays(who, ours=BOW_STEEL)
            sand = fight.place("gSand")
            fight.write(sand, struct.pack("<HBBBB", 0x1E03, 3, 5, 0, 0))
            fight.walk(who, 2, 6)
            self.assertEqual("Take" in fight.menu(), sees)

    def test_healers_have_their_own_ways(self) -> None:
        for who, roar, health in (("cael", [1, 0], 0), ("mirel", [0, 0], 5), ("sabra", [0, 0], 0)):
            with self.subTest(who):
                fight = self.plays(who, ours=HEAL, kesh={"health": 20})
                fight.roar = 3
                gained, before = [], fight.health(who)
                for _ in range(2):
                    fight.stand(who, (2, 7))
                    fight.stand("orsa", (3, 7))
                    fight.set("orsa", health=2, max_health=40)
                    now = fight.roar
                    fight.walk(who, 2, 7)
                    fight.choose("Staff")
                    fight.press("A", 30)
                    fight.aim_at("orsa")
                    fight.settle()
                    gained.append(fight.roar - now)
                    if len(gained) == 1:
                        self.assertEqual(fight.health(who) - before, health)
                        fight.stand("rival", (13, 8))
                        fight.pass_turn()
                self.assertEqual(gained, roar)

    def test_larks_encore_is_cheap(self) -> None:
        for who, costs in (("lark", 2), ("tully", 3)):
            fight = self.plays(who)
            fight.roar = 8
            self.assertEqual(fight.call("Chants_EncoreCosts", fight.unit_address(who)), costs)

    def test_dunmar_starts_every_bout_at_full_health(self) -> None:
        for who, healed in (("dunmar", True), ("rook", False)):
            with self.subTest(who):
                game = Fight()
                self.addCleanup(game.close)
                game.wait(TITLE)
                game.start_run(3, "ROAD")
                wait_step(game, "ROAD")
                there = symbol("gCharacterData") + (person(who) - 1) * CHARACTER
                game.write(game.unit_address("kesh"), struct.pack("<I", there))
                game.set(who, health=3)
                game.press("A", 5)
                game.wait_for_turn()
                unit = game.unit(who)
                self.assertEqual(unit.health, unit.max_health if healed else 3)


def wait_step(game: Fight, step: str) -> None:
    for _ in range(60):
        if STEPS[game.read(game.place("gRun") + STEP, 1)[0]] == step:
            game.wait(40)
            return
        game.wait(10)
    raise AssertionError(step)


class Pages(unittest.TestCase):
    def test_the_page_of_recruits_tells_their_quirk_and_nothing_is_too_long(self) -> None:
        for won in (1, 4, 8):
            for seed in range(1, 5):
                with self.subTest(won=won, seed=seed), Rest.at("REST", won=won, seed=seed) as game:
                    wait_page(game)
                    pick(game, "Recruit")
                    seen = wait_page(game)
                    for _ in range(3):
                        self.assertEqual(len(seen.about), 3, seen)
                        self.assertFalse(too_long(game))
                        game.press("D", 8)
                        seen = wait_page(game)

    def test_every_fighter_fits_on_the_first_page(self) -> None:
        met = set()
        for seed in range(1, 14):
            game = Fight()
            game.wait(TITLE)
            game.start_run(seed)
            for step in ("HOUSE", "WEAPON", "PAST"):
                wait_step(game, step)
                game.press("A", 5)
            wait_step(game, "FIGHTERS")
            for _ in range(5):
                seen = wait_page(game)
                met.add(seen.row.split()[0])
                self.assertEqual(len(seen.about), 3, seen)
                self.assertFalse(too_long(game), seen)
                game.press("D", 8)
            game.close()
        self.assertGreaterEqual(len(met), 20)


class Spared(RoadTest):
    """B28: a captain who was spared can turn up as a recruit, or on the sand again, and owes one."""

    ENZO = property(lambda self: constant("PID_ENZO"))

    def recruits(self, seed: int, won: int, spared: list[tuple[int, int]]) -> tuple[Rest, list[int]]:
        game = Rest.at("REST", won=won, seed=seed)
        self.addCleanup(game.close)
        wait_page(game)
        data = b"".join(SPARED.pack(*one) for one in spared)
        game.write(game.place("gSpared"), data)
        game.write(game.place("gSparedCount"), bytes([len(spared)]))
        pick(game, "Recruit")
        wait_page(game)
        return game, list(game.read(game.place("gRest") + ROLLED, 3))

    def test_b28_a_spared_captain_turns_up_about_every_second_time(self) -> None:
        captain = self.ENZO + 4
        met = 0
        for seed in range(1, 17):
            game, rolled = self.recruits(seed, 2, [(captain, constant("JOB_ARCHER"))])
            met += captain in rolled
            game.close()
        self.assertIn(met, range(4, 13))

    def test_b28_they_join_as_they_fought_and_only_once(self) -> None:
        captain, job = self.ENZO + 4, constant("JOB_ARCHER")
        for seed in range(1, 30):
            game, rolled = self.recruits(seed, 2, [(captain, job)])
            if captain in rolled:
                break
            game.close()
        game.screenshot("captain_joins")
        row = rolled.index(captain)
        name = wait_page(game).rows[row].split()[0]
        pick(game, name)
        wait_page(game)
        joined = next(u for u in game.units("blue") if u.person == captain)
        place = joined.slot - 1
        began = game.read(game.place("gRun") + MATES + place * MATE + STARTED, 1)[0]
        self.assertEqual(began, job)  # by the third bout they have a second class already, like any recruit
        self.assertEqual(len(joined.items), 1)
        self.assertEqual(game.read(game.place("gSpared") + 1, 1)[0], job | GONE)
        epithet = game.read(game.place("gRun") + MATES + place * MATE + 2, 1)[0]
        self.assertIn(epithet, EPITHETS, "the crowd remembers what it called them")
        self.assertEqual({self.count(p) for p in (0, 1)}, {True})

    def count(self, which: int) -> bool:
        return self.game.call("Past_Of", self.ENZO + 4, which) != 0

    def test_b28_nobody_who_is_gone_turns_up_and_no_captain_joins_beasts(self) -> None:
        captain = self.ENZO + 4
        for seed in range(1, 9):
            game, rolled = self.recruits(seed, 2, [(captain, constant("JOB_ARCHER") | GONE)])
            self.assertNotIn(captain, rolled)
            game.close()

    def test_b28_they_come_back_in_a_later_circuit_and_owe_one(self) -> None:
        early = self.ask(5, 1, 0).name
        game = self.game
        game.write(game.place("gSpared"), SPARED.pack(self.ENZO + early, constant("JOB_ARCHER")))
        game.write(game.place("gSparedCount"), b"\1")
        self.assertEqual([self.ask(5, 1, p).name for p in range(6)].count(early), 1, "not twice in their own circuit")
        for circuit in (2, 3):
            stops = [(circuit * 3 - 2 + p // 3, p) for p in range(6)]
            there = [(bout, p) for bout, p in stops if self.ask(5, bout, p).name == early]
            self.assertEqual(len(there), 1)
        bout, place = there[0]
        self.assertEqual(self.ask(5, bout, place).rivals[0].job, constant("JOB_ARCHER"))
        game.write(game.place("gSpared") + 1, bytes([constant("JOB_ARCHER") | GONE]))
        self.assertNotIn(early, [self.ask(5, b, p).name for b, p in stops])

    def test_b28_the_name_on_the_map_is_the_name_in_the_bout(self) -> None:
        game = self.game
        team = self.ask(1, 1, 0)
        game.close()
        game = Fight()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.start_run(1, "READY")
        game.wait_for_turn()
        name = constant("PID_ENZO") + team.name
        self.assertEqual(spelled(game, "captain"), spelled_person(game, name))


def spelled_person(game: Fight, number: int) -> bytes:
    return spelled_message(
        game, struct.unpack("<H", game.read(symbol("gCharacterData") + (number - 1) * CHARACTER, 2))[0]
    )


def spelled(game: Fight, who: str) -> bytes:
    return spelled_person(game, person(who))


def spelled_message(game: Fight, message: int) -> bytes:
    game.call("Words_GetInBuffer", message, 0x0203FF80)
    return game.read(0x0203FF80, 32).split(b"\0")[0]


if __name__ == "__main__":
    unittest.main()
