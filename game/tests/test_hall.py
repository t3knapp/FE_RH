"""The hall of champions, in the real game: B39, B43, B44, B45, and where the Old Champion of B78 comes from.
docs/arena/PROGRESSION.md and BOSSES.md have the rules."""

import struct
import unittest
from dataclasses import replace
from typing import Any
from unittest import mock

from building import EPITHETS, SWORD_STEEL, BuildFight, person_of
from fighting import Fight
from resting import Rest, all_rows, go_to, item, page, pick, too_long, wait_page
from saving import Hero, Record, hall_of
from test_run import BIG, RunTest
from test_teams import RIVALS, SAID, SPAWN, RoadTest
from test_unlocks import Unlocks

from game import CHARACTER, TITLE, UNIT, Game, constant, symbol

HALL, CHAMPION = 64, 16  # where the hall begins in struct Record, and how big struct Champion is
HERO_AT = SAID + 5  # struct Muster.hero
LAUREL = (0x3D, 0x203)  # LAUREL_TILE in hall.h, LEAF_TILE in road_map.c
CHARM = 6  # PRIZE_CHARM
JOBS = ("first", "second", "legend")
MATES, MATE = 24, 12
BLOOD = 3
SEEDS = range(1, 61)


def hero(who: str, job: str, **more: Any) -> Hero:
    items = tuple(item(name) for name in more.pop("items", ("SWORD_STEEL",)))
    names = tuple(EPITHETS.index(name) for name in more.pop("names", ()))
    jobs: dict[str, Any] = {
        key: constant(f"JOB_{more.pop(key)}") for key in ("first", "second", "legend") if key in more
    }
    return Hero(
        person_of(who),
        constant(f"JOB_{job}"),
        items=(*items, 0, 0, 0)[:4],
        epithets=(*names, 0, 0)[:2],
        **jobs,
        **more,
    )


VESPER = hero("vesper", "SWORDMASTER", first="BLADE", second="GENERAL", legend="BLADE", names=("OX", "CLOSER"))


def laurels(game: Game) -> list[tuple[int, int]]:
    """Where a half of a laurel is drawn"""
    rows = struct.iter_unpack("<4H", game.read(0x07000000, 1024))
    return [(x & 0x1FF, y & 0xFF) for y, x, tile, _ in rows if tile & 0x3FF in LAUREL and y & 0x300 != 0x200]


class Winners(Unlocks):
    """B39: who enters"""

    def last_bout(self, *hall: Hero, **more: Any) -> BuildFight:
        self.earlier(points=10, runs=5, hall=hall_of(*hall), **more)
        return self.run_bout(8)

    def finish(self, fight: BuildFight) -> None:
        fight.aim("kesh", fight.unit("kesh").at, "captain")
        fight.dice("hit")
        for _ in range(60):
            fight.press("A", 10)
            if fight.message == "FREE":
                return
        raise AssertionError("never free")

    def mate_is(self, fight: BuildFight, who: str, level: int, *names: str) -> None:
        fight.write(fight.unit_address(who) + 8, bytes([level]))
        fight.write(fight.mate(who) + 2, bytes(EPITHETS.index(name) for name in names))

    def people(self, game: Game) -> list[int]:
        return [one.person for one in game.known().heroes]

    def test_b39_everyone_but_the_noble_as_they_were(self) -> None:
        fight = self.last_bout()
        self.mate_is(fight, "orsa", 7, "WALL", "GHOST")
        orsa = fight.unit("orsa")
        self.finish(fight)
        heroes = {one.person: one for one in fight.known().heroes}
        self.assertEqual(set(heroes), {person_of("orsa"), person_of("kesh")})
        found = heroes[orsa.person]
        self.assertEqual((found.job, found.first, found.level), (orsa.job, orsa.job, 7))
        self.assertEqual(found.stats, (orsa.max_health, *orsa.stats))
        self.assertEqual(found.items, (SWORD_STEEL, 0, 0, 0))
        self.assertEqual([EPITHETS[n] for n in found.epithets], ["WALL", "GHOST"])

    def test_b39_a_beast_with_the_tier_of_its_claws(self) -> None:
        fight = self.last_bout()
        at = fight.unit_address("orsa")
        fight.write(at + 4, struct.pack("<I", symbol("gClassData") + (constant("JOB_GREAT_HOUND") - 1) * 0x54))
        fight.write(at + 0x1E, bytes([item("FANGS"), 4]))
        self.finish(fight)
        found = next(one for one in fight.known().heroes if one.person == person_of("orsa"))
        self.assertEqual((found.job, found.items[0], found.second), (constant("JOB_GREAT_HOUND"), item("FANGS"), 4))

    def test_b39_they_are_still_there_after_switching_off_and_enter_once(self) -> None:
        fight = self.last_bout()
        self.finish(fight)
        fight.power_cycle()
        fight.leave_title()
        fight.wait(200)
        self.assertEqual(sorted(self.people(fight)), sorted([person_of("orsa"), person_of("kesh")]))

    def test_b39_who_died_does_not(self) -> None:
        fight = self.last_bout()
        fight.write(fight.unit_address("orsa") + 12, b"\5\0\0\0")
        self.finish(fight)
        self.assertEqual(self.people(fight), [person_of("kesh")])

    def test_b39_a_lost_run_changes_nothing(self) -> None:
        fight = self.last_bout(VESPER)
        self.lose(fight)
        self.assertEqual(fight.known().heroes, [VESPER])

    def test_b39_the_thirteenth_replaces_the_oldest(self) -> None:
        old = [hero("vesper", "BLADE", level=n) for n in range(1, 13)]
        fight = self.last_bout(*old)
        self.finish(fight)
        now = fight.known().heroes
        self.assertEqual(len(now), 12)
        self.assertEqual({one.person for one in now[:2]}, {person_of("orsa"), person_of("kesh")})
        self.assertEqual([one.level for one in now[2:]], list(range(1, 11)))

    def test_b39_the_page_after_freedom_shows_them(self) -> None:
        fight = self.last_bout(VESPER)
        self.mate_is(fight, "orsa", 7, "GIANTSLAYER", "EXECUTIONER")
        self.finish(fight)
        for _ in range(40):
            seen = page(fight)
            if seen and "hall" in seen.title:
                break
            fight.press("A", 10)
        rows = all_rows(fight)
        self.assertEqual([row.split()[0] for row in rows], ["Orsa", "Kesh", "Vesper"])
        go_to(fight, "Orsa")
        self.assertEqual(too_long(fight), [])
        fight.screenshot("hall_end")

    def test_b78_the_best_is_the_highest_level(self) -> None:
        fight = self.last_bout(hero("vesper", "BLADE", best=1))
        self.mate_is(fight, "orsa", 9)
        self.finish(fight)  # Kesh downs the last one, but is lower
        self.assertEqual([one.person for one in fight.known().heroes if one.best], [person_of("orsa")])

    def test_b78_between_equals_it_is_who_downed_more(self) -> None:
        fight = self.last_bout()
        self.finish(fight)
        self.assertEqual([one.person for one in fight.known().heroes if one.best], [person_of("kesh")])

    def test_b78_a_warlord_alone_leaves_the_last_best_as_they_are(self) -> None:
        best = hero("vesper", "BLADE", best=1)
        fight = self.last_bout(best)
        fight.write(fight.unit_address("orsa"), bytes(UNIT))
        fight.write(fight.place("gRun") + 8, b"\1")  # only the noble is on the team
        self.finish(fight)
        self.assertEqual(fight.known().heroes, [best])


class SwitchedOn(Unlocks):
    """B78: the last winning team's best is known whenever a game begins"""

    def champion(self, *hall: Hero, step: str = "ROAD") -> bytes:
        self.earlier(points=80, runs=5, hall=hall_of(*hall))
        game = self.at(step)
        return game.read(game.place("gChampion"), CHAMPION)

    def test_b78_it_is_the_best_of_the_last_team(self) -> None:
        best = hero("vesper", "SWORDMASTER", first="BLADE", second="GENERAL", best=1)
        self.assertEqual(self.champion(hero("lark", "MAGE"), best), best.pack()[:CHAMPION])

    def test_b78_nobody_without_a_winner_or_once_they_retired(self) -> None:
        self.assertEqual(self.champion(), bytes(CHAMPION))
        self.assertEqual(self.champion(hero("vesper", "BLADE", best=1, retired=1)), bytes(CHAMPION))

    def test_b78_also_when_a_run_goes_on(self) -> None:
        best = hero("vesper", "BLADE", best=1)
        self.earlier(points=80, runs=5, hall=hall_of(best))
        game = self.at("ROAD")
        game.wait(100)
        game.power_cycle()
        game.leave_title()
        self.assertEqual(game.read(game.place("gChampion"), CHAMPION), best.pack()[:CHAMPION])


class HallRoad(RoadTest):
    """One run on its map, with a hall that is written over"""

    def hall(self, *heroes: Hero) -> None:
        game = self.game
        game.write(game.place("gRecord"), struct.pack("<I", 9))
        game.write(game.place("gRecord") + HALL, hall_of(*heroes))
        best = next((one.pack()[:CHAMPION] for one in heroes if one.best and not one.retired), bytes(CHAMPION))
        game.write(game.place("gChampion"), best)

    def led(self, seed: int) -> list[tuple[int, int, int]]:
        """Circuit, stop and place in the hall of whoever leads a team in this run"""
        found = []
        for circuit in (1, 2, 3):
            for place in range(BIG):
                if self.ask(seed, circuit * 3 - 2 + place // 3, place).danger == BLOOD:
                    which = self.game.read(self.game.place("gRoadMap") + 4 + 7 * 8 + HERO_AT, 1)[0]
                    if which:
                        found.append((circuit, place, which - 1))
        return found

    def a_run(self, *heroes: Hero, circuit: int = 0) -> tuple[int, int, int]:
        """The first run that somebody of these is in: seed, bout and stop"""
        self.hall(*heroes)
        for seed in range(1, 200):
            for where, place, _ in self.led(seed):
                if circuit in (0, where):
                    return seed, where * 3 - 2 + place // 3, place
        raise AssertionError("nobody ever came back")


class OnTheRoad(HallRoad):
    def test_b43_in_one_run_of_three_and_once_at_most(self) -> None:
        self.hall(VESPER, hero("lark", "MAGE"), hero("ash", "ARCHER", retired=1))
        met = [self.led(seed) for seed in SEEDS]
        self.assertLessEqual(max(map(len, met)), 1)
        self.assertIn(sum(map(len, met)), range(10, 31))
        self.assertEqual({which for one in met for *_, which in one}, {0, 1}, "never the retired")
        self.assertEqual({circuit for one in met for circuit, *_ in one}, {1, 2, 3})
        self.assertEqual(met[:9], [self.led(seed) for seed in SEEDS[:9]], "the same run has the same")

    def test_b43_nobody_without_a_hall(self) -> None:
        self.hall()
        self.assertEqual([self.led(seed) for seed in range(1, 20)], [[]] * 19)

    def test_b43_every_other_rival_is_nobody_of_the_hall(self) -> None:
        self.hall(VESPER)
        for seed in range(1, 10):
            for bout, place in ((1, 0), (2, 4), (4, 1), (8, 5)):
                if self.ask(seed, bout, place).danger != BLOOD:
                    self.assertEqual(self.game.read(self.game.place("gRoadMap") + 60 + HERO_AT, 1), b"\0")

    def test_b45_they_lead_a_team_that_can_be_led_and_it_pays_a_charm(self) -> None:
        self.hall(VESPER)
        for seed in SEEDS:
            for circuit, place, _ in self.led(seed):
                team = self.ask(seed, circuit * 3 - 2 + place // 3, place)
                self.assertNotIn(team.kind, ("SCRATCH", "MENAGERIE", "TWO_CAPTAINS", "GIANT", "MIRROR"))
                self.assertEqual(self.game.read(self.game.place("gRoadMap") + 60 + 7, 1)[0], CHARM)
                self.assertGreaterEqual(len(team.rivals), 3)

    def test_b78_never_beside_the_old_champion(self) -> None:
        self.hall(VESPER, hero("lark", "MAGE", best=1))
        there = 0
        for seed in SEEDS:
            if self.is_old(seed):
                there += 1
                self.assertEqual(self.led(seed), [])
        self.assertGreater(there, 0)

    def test_b78_who_was_a_captain_once_leads_no_other_team_then(self) -> None:
        """Or the player could spare them there, and bring them along against themselves"""
        enzo = constant("PID_ENZO")
        self.hall(replace(VESPER, person=enzo, best=1))
        old = [seed for seed in SEEDS if self.is_old(seed)]
        self.assertGreater(len(old), 5)
        for seed in old:
            for circuit in (1, 2, 3):
                for place in range(BIG):
                    team = self.ask(seed, circuit * 3 - 2 + place // 3, place)
                    names = [team.name] + ([team.second] if team.kind == "TWO_CAPTAINS" else [])
                    self.assertNotIn(0, names, f"run {seed}, circuit {circuit}, stop {place}")

    def is_old(self, seed: int) -> bool:
        self.game.write(self.game.place("gRun"), struct.pack("<I", seed))
        self.game.call("Road_StopAt", 0x0203FE00, 3, BIG)
        boss = self.game.read(0x0203FE04, 1)[0]
        self.game.write(0x0203FE00, bytes(16))
        return boss == 5  # BOSS_OLD_CHAMPION

    def spawn(self, seed: int, bout: int, place: int, which: int = 0) -> bytes:
        self.ask(seed, bout, place)
        return self.game.read(self.game.place("gRoadMap") + 60 + RIVALS + which * SPAWN, SPAWN)

    def test_b45_two_levels_higher_and_two_more_in_their_best(self) -> None:
        quick = hero("vesper", "SWORDMASTER", stats=(40, 5, 19, 20, 5, 5))
        tough = hero("vesper", "SWORDMASTER", stats=(40, 20, 5, 5, 19, 5))
        for circuit in (1, 2, 3):
            seed, bout, place = self.a_run(quick, circuit=circuit)
            a = struct.unpack("<6b", self.spawn(seed, bout, place)[6:12])
            other = self.spawn(seed, bout, place, 1)
            self.assertEqual(self.spawn(seed, bout, place)[3], other[3] + 2)
            self.hall(tough)
            b = struct.unpack("<6b", self.spawn(seed, bout, place)[6:12])
            self.assertEqual([x - y for x, y in zip(a, b, strict=True)], [0, -2, 2, 2, -2, 0])

    def test_b45_a_weapon_one_grade_better_than_their_teams(self) -> None:
        for worn, held in (
            ("SWORD_STEEL", "FINE_SWORD"),
            ("SWORD_BRAVE", "FINE_SWORD"),
            ("PEACOCK_SWORD", "PEACOCK_SWORD"),
        ):
            with self.subTest(worn):
                seed, bout, place = self.a_run(hero("vesper", "SWORDMASTER", items=(worn,)), circuit=2)
                self.assertEqual(self.spawn(seed, bout, place)[12], item(held))
        seed, bout, place = self.a_run(hero("lark", "SAGE", items=("ANIMA_FIRE",)))
        self.assertEqual(self.spawn(seed, bout, place)[12], item("ANIMA_ELFIRE"))

    def test_b43_the_class_they_had(self) -> None:
        for job, weapon in (("SNIPER", "BOW_STEEL"), ("SPIDER", "STINGER"), ("SURGEON", "STAFF_HEAL")):
            seed, bout, place = self.a_run(hero("vesper", job, items=(weapon,)))
            self.assertEqual(self.spawn(seed, bout, place)[2], constant(f"JOB_{job}"))


class Back(Unlocks):
    """B43, B44 and B45: the champion on the sand"""

    def meet(self, champion: Hero, circuit: int = 1, step: str = "READY") -> BuildFight:
        """The first run they are in, on the sand or on its map"""
        self.earlier(points=80, runs=9, hall=hall_of(champion), told=(0xFFFFFFFF,) * 4)
        asker = HallRoad()
        asker.setUp()
        try:
            seed, bout, place = asker.a_run(champion, circuit=circuit)
        finally:
            asker.doCleanups()
        self.place, self.seed = place, seed
        fight = BuildFight()
        self.addCleanup(fight.close)
        fight.wait(TITLE)
        fight.start_run(seed, step, bout - 1, place)
        if step == "READY":
            fight.wait_for_turn()
            fight.animations_off()
        return fight

    def character(self, fight: Game, who: str) -> tuple[int, int, int]:
        """Name, big face, small face"""
        data = fight.read(symbol("gCharacterData") + (person_of(who) - 1) * CHARACTER, 9)
        name, _, _, _, face, small = struct.unpack("<HHBBHB", data)
        return name, face, small

    def test_b43_their_name_and_face(self) -> None:
        fight = self.meet(VESPER)
        name, face, _ = self.character(fight, "vesper")
        self.assertEqual(fight.call("Team_Words", self.character(fight, "captain")[0]), name)
        self.assertEqual(fight.call("GetUnitPortraitId", fight.unit_address("captain")), face)
        self.assertEqual(fight.unit("captain").job, VESPER.job)
        other = next(u for u in fight.units("red") if u.person != person_of("captain"))
        self.assertNotEqual(fight.call("GetUnitPortraitId", fight.unit_address_of(other.slot)), face)

    def test_b44_the_laurel_on_the_map_and_on_the_card_and_on_nobody_else(self) -> None:
        fight = self.meet(VESPER)
        captain = fight.unit("captain")
        for unit in fight.units():
            wears = fight.call("Hall_Wears", fight.unit_address_of(unit.slot))
            self.assertEqual(bool(wears & 0xFF), unit.person == captain.person)
        other = next(u for u in fight.units("red") if u.person != captain.person)
        fight.point(*other.at)
        fight.wait(40)
        self.assertEqual(len(laurels(fight)), 2, "on the map")
        fight.point(*captain.at)
        fight.wait(40)
        self.assertEqual(len(laurels(fight)), 4, "and on the card")
        fight.screenshot("hall_card")
        fight.press("r", 90)
        fight.screenshot("hall_status")
        fight.press("r", 60)
        fight.press("L", 120)
        fight.screenshot("hall_help")

    def test_b44_an_ordinary_captain_has_none(self) -> None:
        fight = self.run_bout()
        fight.point(*fight.unit("captain").at)
        fight.wait(40)
        self.assertEqual(laurels(fight), [])

    def test_b43_the_map_shows_them_from_the_start(self) -> None:
        fight = self.meet(VESPER, step="ROAD")
        fight.wait(120)
        fight.screenshot("hall_road")
        if fight.read(fight.place("gRoadMap"), 1)[0] == self.place:
            self.assertEqual(len(laurels(fight)), 4, "at the stop, and by the name")
            fight.press("D", 12)
        self.assertEqual(len(laurels(fight)), 2, "at the stop alone")

    def test_b43_their_epithets_count(self) -> None:
        for name, hit, damage, crit in (("GHOST", -15, 0, 0), ("CLOSER", 0, 3, 0), ("PEERLESS", 0, 0, 15)):
            with self.subTest(name):
                champion = hero("vesper", "HERO", names=("REAPER", name))
                fight = self.meet(champion)
                before = self.forecasts(fight, (0, 0))
                after = self.forecasts(fight, champion.epithets)
                ours, theirs = ([y - x for x, y in zip(a, b, strict=True)] for a, b in zip(before, after, strict=True))
                self.assertEqual((ours[1], theirs[0], theirs[2]), (hit, damage, crit))

    def forecasts(self, fight: BuildFight, names: tuple[int, ...]) -> list[tuple[int, int, int]]:
        fight.write(fight.place("sTeam") + 4, bytes(names))
        for unit in list(fight.units("red")):
            if unit.person != person_of("captain"):
                fight.write(symbol("gUnitArrayRed") + (unit.slot - 0x81) * UNIT + 12, b"\5\0\0\0")
        fight.write(fight.unit_address("orsa") + 12, b"\5\0\0\0")
        for who in ("lord", "kesh"):
            fight.plain(who, SWORD_STEEL)
        fight.plain("captain", SWORD_STEEL)
        x, y = fight.unit("captain").at
        near = ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))
        spot = next(at for at in near if fight.terrain(*at) == 1 or fight.terrain(*at) == fight.terrain(x, y))
        fight.stand("kesh", spot)
        mine, other = fight.aim("kesh", spot, "captain")
        for _ in range(4):
            fight.press("B", 30)
        return [(side.damage, side.hit, side.crit) for side in (mine, other)]

    def test_b43_the_undying_lives_through_one_blow(self) -> None:
        fight = self.meet(hero("vesper", "HERO", names=("UNDYING",)))
        for unit in list(fight.units("red")):
            if unit.person != person_of("captain"):
                fight.write(symbol("gUnitArrayRed") + (unit.slot - 0x81) * UNIT + 12, b"\5\0\0\0")
        fight.plain("kesh", SWORD_STEEL)
        fight.plain("captain", 0, health=1)
        x, y = fight.unit("captain").at
        fight.stand("kesh", (x - 1, y))
        fight.attack("kesh", (x - 1, y), "captain", "hit")
        fight.settle()
        self.assertEqual(fight.unit("captain").health, 1)

    def test_b45_the_powers_of_their_level(self) -> None:
        """The Blade's critical from the start, the Swordmaster's too. The General's armor not before level 6"""
        for circuit, guards in ((1, False), (3, True)):
            fight = self.meet(hero("vesper", "HERO", first="BLADE", second="GENERAL"), circuit)
            unit = fight.unit_address("captain")
            self.assertTrue(fight.call("Champion_HasPower", unit, constant("JOB_BLADE")) & 0xFF)
            self.assertEqual(
                bool(fight.call("Champion_HasPower", unit, constant("JOB_GENERAL")) & 0xFF),
                guards,
            )


class Recruits(Unlocks):
    """B43 and B45: they are on the other side, until they are spared"""

    def rolled(self, seed: int, spared: bool) -> list[int]:
        game = Rest.at("REST", won=2, seed=seed)
        self.addCleanup(game.close)
        wait_page(game)
        if spared:
            game.write(game.place("gSpared"), bytes([VESPER.person, VESPER.job]))
            game.write(game.place("gSparedCount"), b"\1")
        pick(game, "Recruit")
        wait_page(game)
        found = [n & 0x7F for n in game.read(game.place("gRest") + 26, 3)]
        self.game = game
        return found

    def test_b45_the_spared_can_join_with_their_names(self) -> None:
        self.earlier(points=80, runs=9, hall=hall_of(VESPER), told=(0xFFFFFFFF,) * 4)
        asker = HallRoad()
        asker.setUp()
        asker.hall(VESPER)
        seeds = [seed for seed in SEEDS if any(circuit == 1 for circuit, *_ in asker.led(seed))]
        asker.doCleanups()
        for seed in seeds:
            self.assertNotIn(VESPER.person, self.rolled(seed, spared=False))
            if VESPER.person not in self.rolled(seed, spared=True):
                continue
            pick(self.game, "Vesper")
            self.game.wait(60)
            place = next(i for i, u in enumerate(self.game.units("blue")) if u.person == VESPER.person)
            mate = self.game.read(self.game.place("gRun") + MATES + place * MATE, MATE)
            self.assertEqual(tuple(mate[2:4]), VESPER.epithets)
            unit = list(self.game.units("blue"))[place]
            self.assertEqual((mate[8], unit.job), (VESPER.first, VESPER.first), "no class before the first boss")
            return
        raise AssertionError(f"never turned up in {seeds}")

    def offers(self, seed: int) -> list[int]:
        game = BuildFight()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.start_run(seed)
        for _ in range(60):
            offers = list(game.read(game.place("gOffers"), 5))
            if all(offers):
                return offers
            game.press("A", 20)
        raise AssertionError("nobody was offered")

    def test_b43_they_are_not_offered_at_the_start(self) -> None:
        self.earlier(points=80, runs=9, told=(0xFFFFFFFF,) * 4)
        asker = HallRoad()
        asker.setUp()
        seed = asker.a_run(VESPER)[0]
        asker.doCleanups()
        first = self.offers(seed)[0]
        self.earlier(points=80, runs=9, hall=hall_of(Hero(first, VESPER.job)), told=(0xFFFFFFFF,) * 4)
        self.assertNotIn(first, self.offers(seed))


class OldChampion(RunTest):
    """B78: how the last big fight shows who it is"""

    BEST = hero("vesper", "SWORDMASTER", first="BLADE", items=("SWORD_KILLER", "VULNERARY"), best=1, level=10)

    def old_run(self, step: str, won: int, *hall: Hero) -> Fight:
        record = Record(points=80, ended=1, runs=9, hall=hall_of(*(hall or (self.BEST,))), told=(0xFFFFFFFF,) * 4)
        change = mock.patch.object(Game, "record", record)
        change.start()
        self.addCleanup(change.stop)
        for seed in range(1, 60):
            game = self.begin(seed, "ROAD", won, BIG if step == "READY" else 0)
            game.call("Road_StopAt", 0x0203FE00, 3, BIG)
            boss = game.read(0x0203FE04, 1)[0]
            game.write(0x0203FE00, bytes(16))
            if boss == 5:
                return game
            game.close()
        raise AssertionError("the Old Champion never came")

    def test_b78_the_map_says_who_from_the_start_of_the_last_circuit(self) -> None:
        for won in (6, 8):
            game = self.old_run("ROAD", won)
            game.wait(120)
            while self.road().at != BIG:
                game.press("R", 12)
            game.wait(10)
            self.assertEqual(len(laurels(game)), 4, "at the stop and by the name")
            game.screenshot(f"hall_old_{won}")

    def test_b78_name_face_laurel_class_and_gear_on_the_sand(self) -> None:
        game = self.old_run("ROAD", 8)
        self.wait_for("ROAD")
        game.press("A", 5)
        self.to_fight()
        old = game.unit("old_champion")
        self.assertEqual(old.job, self.BEST.job)
        self.assertEqual([n for n, _ in old.items], [item("SWORD_KILLER"), item("VULNERARY")])
        self.assertTrue(game.call("Hall_Wears", game.unit_address("old_champion")) & 0xFF)
        data = game.read(symbol("gCharacterData") + (person_of("vesper") - 1) * CHARACTER, 9)
        name, face = struct.unpack_from("<H", data)[0], struct.unpack_from("<H", data, 6)[0]
        there = game.read(symbol("gCharacterData") + (person_of("old_champion") - 1) * CHARACTER, 2)
        self.assertEqual(game.call("Team_Words", struct.unpack("<H", there)[0]), name)
        self.assertEqual(game.call("GetUnitPortraitId", game.unit_address("old_champion")), face)
        game.point(*old.at)
        game.wait(40)
        self.assertEqual(len(laurels(game)), 4)
        game.screenshot("hall_old_card")

    def test_b78_a_beast_has_the_claws_it_left_with(self) -> None:
        for tier in (2, 5):
            with self.subTest(tier=tier):
                beast = replace(hero("bramble", "GREAT_HOUND", first="HOUND", items=("FANGS",), best=1), second=tier)
                game = self.old_run("ROAD", 8, beast)
                self.wait_for("ROAD")
                game.press("A", 5)
                self.to_fight()
                claws = game.read(game.unit_address("old_champion") + 0x1E, 2)
                self.assertEqual(tuple(claws), (item("FANGS"), tier))

    def test_b78_beaten_they_retire(self) -> None:
        """Also from an earlier team of theirs"""
        game = self.old_run("ROAD", 8, self.BEST, VESPER)
        self.wait_for("ROAD")
        game.press("A", 5)
        self.to_fight()
        self.win()
        for _ in range(60):
            if game.known().won:
                break
            game.press("A", 10)
        self.assertEqual([one.retired for one in game.known().heroes if one.person == self.BEST.person], [1, 1])


class ThePage(Unlocks):
    def open(self, *hall: Hero) -> Any:
        self.earlier(points=80, runs=9, hall=hall_of(*hall), told=(0xFFFFFFFF,) * 4)
        game = self.at("SHOP", 1)
        wait_page(game)
        game.press("S", 20)
        pick(game, "Pasts")
        pick(game, "Hall of champions")
        wait_page(game, "Hall")
        return game

    def test_b39_the_hall_can_be_read(self) -> None:
        names = ("GIANTSLAYER", "EXECUTIONER")
        game = self.open(
            hero("orsa", "GENERAL", names=names, items=("LANCE_HEAVYSPEAR", "SWORD_ARMORSLAYER", "VULNERARY")),
            VESPER,
            hero("bramble", "HOUND", items=("FANGS",), retired=1),
        )
        self.assertEqual([row.split()[0] for row in all_rows(game)], ["Orsa", "Vesper", "Bramble"])
        for who in ("Orsa", "Vesper", "Bramble"):
            go_to(game, who)
            self.assertEqual(too_long(game), [], who)
            game.screenshot(f"hall_page_{who.lower()}")

    def test_b39_an_empty_hall_says_how_to_get_in(self) -> None:
        game = self.open()
        self.assertEqual(len(all_rows(game)), 1)
        self.assertEqual(too_long(game), [])
        game.screenshot("hall_page_empty")


if __name__ == "__main__":
    unittest.main()


class LastPage(Winners):
    def test_b33_a_hasty_press_does_not_close_what_became_of_everyone(self) -> None:
        fight = self.last_bout()
        self.finish(fight)
        for _ in range(60):
            if fight.find_proc("sProc_Page"):
                break
            fight.press("A", 4)
        for _ in range(6):  # on black, while it fades in, and just after
            fight.press("A", 4)
        self.assertIn("free", wait_page(fight).title)
        fight.press("A", 20)
        seen = page(fight)
        self.assertFalse(seen and "free" in seen.title)
