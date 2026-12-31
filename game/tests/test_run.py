"""A run and its road, in the real game: B1 to B5, B11, B40, B54, B67 and the map's half of B68."""

import struct
import unittest
from collections import defaultdict

from fighting import Fight
from resting import all_rows, page, pick, say_yes
from seeing import words
from test_loot import STEEL_AXE

from game import STEPS, TITLE, UNIT, constant, symbol

JOB = 2  # in struct Spawn

STOPS, BIG = 7, 6
RECRUIT = 1  # PRIZE_RECRUIT in run.h
STEEL = {"SWORD": 0x03, "LANCE": 0x16, "AXE": 0x20, "BOW": 0x2E}
STOP = struct.Struct("<6B2x")  # struct Stop: arena, type, danger, prize, boss, demand
MATE = 24, 12  # where struct Mate begins in struct Run, and how long it is
RUN_MEMORY = 0x0203C624  # where everything that is saved with a run begins, as tools/compiler.py has it
SAVED_RUNS, SAVED_HEAD = (0x0E007400, 0x0E007A00), 12  # its two copies in the save, as src/save.c has them
ROSTER = {
    *("orsa", "kesh", "wick", "teval", "ystra", "cael", "moth", "sen", "vey", "dunmar", "bram", "corin"),
    *("berrin", "mirel", "idris", "nettle", "sabra", "rook", "tully", "quill", "vesper", "marrek", "ash", "lark"),
}
SEEDS = (1, 2, 3, 7, 11, 12345)


class RunTest(unittest.TestCase):
    def is_of_a_plain_type(self) -> bool:
        """Whether the team is one of the four types who are only what the simulator's tables say"""
        self.game.call("Road_Here", 0x0203FF80)
        return 1 <= self.game.read(0x0203FF81, 1)[0] <= 4

    def begin(self, seed: int = 1, step: str = "", won: int = 0, stop: int = 0) -> Fight:
        self.game = Fight()
        self.addCleanup(self.game.close)
        self.game.wait(400)
        self.game.start_run(seed, step, won, stop)
        return self.game

    # ---------------------------------------------------------------- the run, as memory has it

    def run_bytes(self) -> bytes:
        return self.game.read(self.game.place("gRun"), MATE[0] + 5 * MATE[1])

    def field(self, at: int) -> int:
        return self.run_bytes()[at]

    @property
    def step(self) -> str:
        return STEPS[self.field(4)]

    @property
    def won(self) -> int:
        return self.field(5)

    @property
    def stop(self) -> int:
        return self.field(6)

    def rack(self) -> list[int]:
        return [n for n in struct.unpack_from("<4H", self.run_bytes(), 14) if n]

    def is_hurt(self, place: int) -> bool:
        return self.run_bytes()[MATE[0] + place * MATE[1]] != 0

    def team(self) -> list[str]:
        return [name_of(u.person) for u in self.game.units("blue")]

    # ---------------------------------------------------------------- getting around

    def wait_for(self, step: str) -> None:
        """Until this screen is open and listens. Presses on through the screens between a win and the road."""
        for _ in range(120):
            if self.step == step:
                self.game.wait(40)
                return
            seen = page(self.game) if self.step in ("LEVEL", "REWARD", "REST", "SHOP", "NAME", "PATRON") else None
            if seen:
                last = next(
                    (text for text in ("Go on", "That's everyone", "Leave it behind") if text in all_rows(self.game)),
                    seen.row,
                )
                pick(self.game, last)
            self.game.wait(10)
        raise AssertionError(f"never came to {step}, but to {self.step}")

    def leave(self, step: str) -> None:
        for _ in range(60):
            if self.step != step:
                return
            self.game.wait(5)
        raise AssertionError(f"still in {step}")

    def offers(self) -> list[int]:
        """The people on offer at the start."""
        return list(self.game.read(self.game.place("gOffers"), 5))

    def road(self) -> "Road":
        data = self.game.read(self.game.place("gRoadMap"), 4 + STOPS * STOP.size + 4 + STOP.size + 7 * 16)
        return Road(data)

    def look_at(self, place: int) -> "Road":
        """Move the hand on the map to a stop."""
        for _ in range(12):
            at = self.road().at
            if at == place:
                return self.road()
            column, wanted = at // 3, place // 3
            if column != wanted:
                self.game.press("R" if column < wanted else "L", 8)
            else:
                self.game.press("D" if at < place else "U", 8)
        raise AssertionError(f"the hand never came to stop {place}")

    def to_fight(self) -> None:
        if self.step in ("WON", "LEVEL", "REWARD", "REST", "SHOP"):
            self.wait_for("ROAD")
        self.game.wait_for_turn()
        self.game.animations_off()

    def win(self, *dead: str) -> None:
        """Every rival falls, and whoever is named of ours is dead. Then the noble ends their turn."""
        for unit in list(self.game.units("red")):
            self.game.write(symbol("gUnitArrayRed") + (unit.slot - 0x81) * UNIT + 12, b"\5\0\0\0")
        for who in dead:
            self.game.write(self.game.unit_address(who) + 12, b"\5\0\0\0")
        self.game.act("lord", self.game.unit("lord").at)
        for _ in range(60):
            if self.game.day_is_on():
                return
            self.game.press("A", 10)
        raise AssertionError("the bout never ended")


class Road:
    """The map as it is drawn: every stop, and who waits at the one the hand is on, if it is next."""

    def __init__(self, data: bytes) -> None:
        self.at, self.circuit = data[0], data[1]
        self.stops = [STOP.unpack_from(data, 4 + i * STOP.size) for i in range(STOPS)]
        rest = data[4 + STOPS * STOP.size :]
        self.count = rest[2]
        spawns = [rest[4 + STOP.size + i * 16 :][:16] for i in range(7)]
        self.rivals = [(s[1], s[2], s[12]) for s in spawns[: self.count]]  # person, class, weapon
        self.health = [s[6] for s in spawns[: self.count]]

    def column(self, number: int) -> list[int]:
        return [stop[number] for stop in self.stops]

    arenas = property(lambda self: self.column(0))
    types = property(lambda self: self.column(1))
    dangers = property(lambda self: self.column(2))
    prizes = property(lambda self: self.column(3))


def name_of(person: int) -> str:
    return next(n for n in {"lord", *ROSTER} if constant(f"PID_{n.upper()}") == person)


class Start(RunTest):
    def test_b1_a_run_begins_with_a_house_a_weapon_and_two_of_five_fighters(self) -> None:
        game = self.begin()
        self.wait_for("HOUSE")
        game.press("A", 5)
        self.wait_for("NOBLE")
        game.press("A", 5)
        self.wait_for("WEAPON")
        game.press("D")
        game.press("A", 5)
        self.wait_for("PAST")
        game.press("A", 5)
        self.wait_for("FIGHTERS")
        offers = self.offers()
        self.assertEqual(len(set(offers)), 5)
        self.assertLessEqual({name_of(p) for p in offers}, ROSTER)
        game.press("D")  # not the first one
        for _ in range(3):  # take, take the next, go
            game.press("A")
        self.leave("FIGHTERS")
        units = list(game.units("blue"))
        self.assertEqual([u.person for u in units], [constant("PID_LORD"), offers[1], offers[2]])
        self.assertEqual(units[0].items[0][0], STEEL["LANCE"])
        self.assertTrue(all(u.items for u in units))

    def test_b1_every_weapon_fits_the_nobles_hand(self) -> None:
        for number, weapon in enumerate(("SWORD", "LANCE", "AXE", "BOW")):
            with self.subTest(weapon):
                game = self.begin()
                self.wait_for("HOUSE")
                game.press("A", 5)
                self.wait_for("NOBLE")
                game.press("A", 5)
                self.wait_for("WEAPON")
                for _ in range(number):
                    game.press("D")
                game.press("A", 5)
                self.wait_for("PAST")
                game.press("A", 5)
                self.wait_for("FIGHTERS")
                self.assertEqual(game.unit("lord").items[0][0], STEEL[weapon])
                self.assertEqual(game.unit("lord").max_health, 17)

    def test_b1_the_warlord_can_go_alone(self) -> None:
        game = self.begin()
        self.wait_for("HOUSE")
        game.press("A", 5)
        self.wait_for("NOBLE")
        game.press("A", 5)
        self.wait_for("WEAPON")
        game.press("A", 5)
        self.wait_for("PAST")
        game.press("A", 5)
        self.wait_for("FIGHTERS")
        game.press("U")  # from the first one round to the last line
        game.press("A")
        self.leave("FIGHTERS")
        self.assertEqual(self.team(), ["lord"])
        self.wait_for("CHANT")
        game.press("A", 5)
        self.to_fight()
        self.assertEqual(self.team(), ["lord"])

    def test_b1_someone_taken_can_be_put_back(self) -> None:
        game = self.begin()
        self.wait_for("HOUSE")
        game.press("A", 5)
        self.wait_for("NOBLE")
        game.press("A", 5)
        self.wait_for("WEAPON")
        game.press("A", 5)
        self.wait_for("PAST")
        game.press("A", 5)
        self.wait_for("FIGHTERS")
        offers = self.offers()
        game.press("A")  # the first is in, the hand is on the second
        game.press("U")
        game.press("A")  # and out again
        game.press("D")
        for _ in range(3):
            game.press("A")
        self.leave("FIGHTERS")
        people = [u.person for u in game.units("blue")]
        self.assertNotIn(offers[0], people)
        self.assertEqual(len(people), 3)


class Map(RunTest):
    def test_b2_each_bout_leads_to_two_of_the_next_three(self) -> None:
        for first in range(3):
            with self.subTest(first=first):
                game = self.begin(step="ROAD")
                self.wait_for("ROAD")
                self.look_at(first + 3)
                game.press("A")
                self.assertEqual(self.step, "ROAD", "the second round isn't open yet")
                self.look_at(first)
                game.press("A", 5)
                self.leave("ROAD")
                self.assertEqual(self.stop, first)
                self.to_fight()
                self.win()
                self.wait_for("ROAD")
                ways = []
                for place in (3, 4, 5):
                    if self.look_at(place).count:  # only who is next can be seen
                        ways.append(place)
                self.assertEqual(len(ways), 2)
                shut = ({3, 4, 5} - set(ways)).pop()
                for place in (first, shut, BIG):
                    self.look_at(place)
                    game.press("A")
                    self.assertEqual(self.step, "ROAD", f"stop {place} is not on the way")
                self.look_at(ways[1])
                game.press("A", 5)
                self.leave("ROAD")
                self.assertEqual(self.stop, ways[1])
                game.close()

    def test_b2_the_third_bout_is_always_the_big_one(self) -> None:
        for won in (2, 5, 8):
            with self.subTest(won=won):
                game = self.begin(step="ROAD", won=won)
                self.wait_for("ROAD")
                self.assertEqual(self.road().at, BIG)
                game.press("A", 5)
                self.leave("ROAD")
                self.assertEqual(self.stop, BIG)
                game.close()

    def test_b3_the_bout_is_the_one_that_the_map_showed(self) -> None:
        for won, place in ((0, 0), (0, 2), (3, 1), (5, BIG)):
            with self.subTest(won=won, place=place):
                game = self.begin(seed=7, step="ROAD", won=won)
                self.wait_for("ROAD")
                road = self.look_at(place)
                self.assertGreater(road.count, 0)
                game.press("A", 5)
                self.leave("ROAD")
                self.to_fight()
                rivals = [(u.person, u.job, u.items[0][0]) for u in game.units("red")]
                self.assertEqual(rivals, road.rivals)
                self.assertEqual([u.max_health for u in game.units("red")], road.health)
                self.assertEqual(game.read(symbol("gPlaySt") + 14, 1)[0], road.arenas[place])
                self.assertEqual(game.read(game.place("gDemand"), 1)[0], road.stops[place][5])
                game.close()

    def test_b3_fighters_are_only_shown_for_the_next_round(self) -> None:
        self.begin(step="ROAD")
        self.wait_for("ROAD")
        self.assertEqual([self.look_at(p).count > 0 for p in range(STOPS)], [True] * 3 + [False] * 4)

    def test_b4_b54_b68_every_circuit_is_dealt_by_the_rules(self) -> None:
        ways = [(a, b) for a in range(3) for b in range(3, 6) if a + b != 5]
        for seed in SEEDS:
            for won in (0, 3, 6):
                with self.subTest(seed=seed, won=won):
                    game = self.begin(seed, "ROAD", won)
                    self.wait_for("ROAD")
                    road = self.road()
                    self.assertEqual(road.circuit, won // 3 + 1)
                    for a, b in ways:
                        self.assertEqual(len({road.arenas[a], road.arenas[b], road.arenas[BIG]}), 3, "B4")
                    self.assertEqual(len(set(road.arenas[:3])), 3)
                    self.assertEqual(road.dangers[:BIG].count(3), 1, "B54: one blood bout")
                    blood = road.dangers.index(3)
                    self.assertTrue(any(blood not in way for way in ways), "B54: a way around it")
                    meet = [way for way in ways if RECRUIT in (road.prizes[way[0]], road.prizes[way[1]])]
                    self.assertGreaterEqual(len(meet), 4, "B68: four of six ways reach a recruit")
                    self.assertNotIn(0, road.prizes[:BIG], "B68: every road bout says what it pays")
                    game.close()

    def test_b5_the_same_seed_deals_the_same_and_another_does_not(self) -> None:
        def deal(seed: int, won: int) -> tuple[object, ...]:
            self.begin(seed, "ROAD", won)
            self.wait_for("ROAD")
            road = self.look_at(BIG if won % 3 == 2 else 1)
            self.game.close()
            return road.stops, road.rivals, road.health

        for won in (0, 4, 8):
            with self.subTest(won=won):
                self.assertEqual(deal(5, won), deal(5, won))
                self.assertNotEqual(deal(5, won), deal(6, won))

    def test_b5_the_same_seed_offers_the_same_fighters(self) -> None:
        def offers(seed: int) -> list[int]:
            self.begin(seed)
            self.wait_for("HOUSE")
            self.game.press("A", 5)
            self.wait_for("NOBLE")
            self.game.press("A", 5)
            self.wait_for("WEAPON")
            self.game.press("A", 5)
            self.wait_for("PAST")
            self.game.press("A", 5)
            self.wait_for("FIGHTERS")
            found = self.offers()
            self.game.close()
            return found

        self.assertEqual(offers(5), offers(5))
        self.assertGreater(len({tuple(offers(seed)) for seed in (5, 6, 7)}), 1)


class Between(RunTest):
    def test_the_team_keeps_what_it_has(self) -> None:
        game = self.begin(step="ROAD")
        self.to_fight()
        self.assertEqual(self.team(), ["lord", "orsa", "kesh"])
        game.write(game.unit_address("orsa") + 0x13, b"\7")  # 7 health left
        game.write(game.unit_address("orsa") + 0x14, b"\x0b")  # 11 power
        game.write(game.unit_address("orsa") + 31, b"\3")  # 3 uses left
        self.win()
        self.wait_for("ROAD")
        rested = game.unit("orsa")  # a level and some rest may have come in between
        self.assertLess(rested.health, rested.max_health)
        self.assertGreaterEqual(rested.stats[0], 11)
        self.to_fight()
        orsa = game.unit("orsa")
        self.assertEqual(orsa.items[0][1], 3)
        self.assertEqual((orsa.health, orsa.stats), (rested.health, rested.stats))
        self.assertEqual(self.won, 1)
        self.assertEqual(game.turn, 1)

    def test_who_died_leaves_and_their_gear_stays(self) -> None:
        game = self.begin(step="ROAD")
        self.to_fight()
        self.win("orsa")
        self.wait_for("ROAD")
        self.assertEqual(self.team(), ["lord", "kesh"])
        self.assertEqual([item & 0xFF for item in self.rack()], [STEEL["AXE"]])
        self.to_fight()
        self.assertEqual(self.team(), ["lord", "kesh"])
        self.assertNotEqual(game.unit("lord").at, game.unit("kesh").at)

    def test_who_was_spared_starts_the_next_bout_at_half_health(self) -> None:
        game = self.begin(step="ROAD")
        self.to_fight()
        most = game.unit("kesh").max_health
        game.write(game.unit_address("kesh") + 0x13, b"\0")  # fell, and lives
        self.win()
        self.wait_for("ROAD")
        self.assertTrue(self.is_hurt(2))
        self.to_fight()
        self.assertEqual(game.unit("kesh").health, (most + 1) // 2)
        self.assertFalse(self.is_hurt(2), "only for this bout")

    def test_b11_the_run_ends_with_the_noble(self) -> None:
        game = self.begin(step="ROAD")
        self.to_fight()
        game.write(game.unit_address("lord") + 12, b"\5\0\0\0")
        game.act("orsa", game.unit("orsa").at)
        for _ in range(60):
            if not game.map_is_up():
                break
            game.press("A", 10)
        self.assertFalse(game.map_is_up())
        game.wait(400)
        game.leave_title()
        self.wait_for("HOUSE")
        self.assertEqual(self.won, 0)

    def test_b2_the_ninth_win_ends_the_run(self) -> None:
        game = self.begin(step="ROAD", won=8)
        self.to_fight()
        for unit in list(game.units("red")):
            game.write(symbol("gUnitArrayRed") + (unit.slot - 0x81) * UNIT + 12, b"\5\0\0\0")
        game.act("lord", game.unit("lord").at)
        self.assertEqual(game.message, "FREE")
        for _ in range(60):
            if not game.map_is_up():
                break
            game.press("A", 10)
        game.wait(400)
        game.leave_title()
        self.wait_for("HOUSE")
        self.assertEqual(self.won, 0)

    def test_b67_one_setting_scales_every_rival_of_the_first_bout(self) -> None:
        """Health, attack, speed and defense, from the simulator's tables and what makes each kind different. Then half
        again the health and three quarters of the attack, but never less than their weapon does by itself."""
        kinds = {  # health, attack, speed, defense, and what iron does
            "rival_blade": (-1, -1, 2, -1, 5),
            "rival_brute": (2, 2, -1, 0, 8),
            "rival": (0, 0, 0, 1, 7),
            "rival_guard": (4, 0, -2, 3, 7),
            "rival_archer": (-3, 0, 0, -1, 6),
            "rival_caster": (-4, -1, 0, -2, 5),
            "rival_runner": (-3, -2, 3, -1, 5),
        }
        jobs = {}  # a captain's kind shows in their class
        scale = constant("FIGHT_1_STRENGTH") / 100
        self.assertEqual(scale, 0.5)  # 0.65 until rivals became sturdier, see B67
        captains = 0
        for seed in range(1, 9):
            for stop in range(3):
                game = self.begin(seed, "READY", stop=stop)
                self.to_fight()
                if not self.is_of_a_plain_type():  # test_teams.py looks at the others
                    game.close()
                    continue
                rivals = list(game.units("red"))
                for u in rivals[1:]:
                    jobs[u.job] = next(kind for kind in kinds if constant(f"PID_{kind.upper()}") == u.person)
                for i, u in enumerate(rivals):
                    if u.job not in jobs:
                        continue
                    captains += i == 0
                    row = (26, 13, 6, 5) if i == 0 else (20, 10, 4, 3)
                    *shape, might = kinds[jobs[u.job]]
                    if u.items[0][0] in STEEL.values():
                        might += 3
                    health, attack, speed, defense = (
                        max(0, int(n * scale + 0.5) + more) for n, more in zip(row, shape, strict=True)
                    )
                    health, attack = int(health * 1.5 + 0.5), int(attack * 0.75 + 0.5)
                    with self.subTest(seed=seed, stop=stop, who=jobs[u.job], captain=i == 0):
                        self.assertLessEqual(abs(u.max_health - health), 1)
                        self.assertLessEqual(abs(u.stats[0] + might - max(attack, might)), 1)
                        self.assertEqual((u.stats[2], u.stats[3]), (speed, defense))
                game.close()
        self.assertGreater(captains, 3)

    def test_b11_a_fifth_who_watches_does_not_keep_a_lost_bout_going(self) -> None:
        """The noble fell and was spared, and nobody else on the sand can fight."""
        game = self.begin(step="READY")
        kesh = game.read(game.unit_address("kesh"), UNIT)
        for slot, who in ((4, "VEY"), (5, "SEN")):
            person = symbol("gCharacterData") + (constant(f"PID_{who}") - 1) * 52
            unit = struct.pack("<I", person) + kesh[4:11] + bytes([slot]) + kesh[12:]
            game.write(symbol("gUnitArrayBlue") + (slot - 1) * UNIT, unit)
        game.write(game.place("gRun") + 8, b"\5")
        self.to_fight()
        self.assertEqual(len(self.team()), 5)
        game.write(game.place("gCrowd"), b"\x0a")  # they will spare anyone
        x, y = game.unit("lord").at
        for who in ("orsa", "kesh", "vey"):
            at = game.unit(who).at
            game.write(game.u32(game.u32(symbol("gBmMapUnit")) + 4 * at[1]) + at[0], b"\0")
            game.write(game.unit_address(who) + 12, b"\x09\0\0\0")
            game.set(who, health=0)
        game.set("lord", health=1)
        captain = next(u for u in game.units("red"))
        self.assertEqual(captain.person, constant("PID_CAPTAIN"))
        game.stand("captain", (x - 1, y))
        game.set("captain", power=30, skill=31, health=60, max_health=60, defense=31)
        game.point(*game._empty_spot())
        game.press("A", 40)
        game.choose("End")
        for i in range(120):
            if game.message in ("BOUT_LOST", "BOUT_WON") or game.turn > 1:
                break
            game.press("A" if i % 3 == 0 else "B", 15)
        self.assertEqual((game.message, game.turn), ("BOUT_LOST", 1))


class SwitchingOff(RunTest):
    """B40"""

    def switch_off(self) -> None:
        self.game.power_cycle()
        self.game.leave_title()

    def test_b40_on_every_screen_of_the_start(self) -> None:
        game = self.begin(seed=9)
        for step in ("HOUSE", "NOBLE", "WEAPON", "PAST", "FIGHTERS", "CHANT", "QUARTERS", "ROAD"):
            with self.subTest(step):
                self.wait_for(step)
                before, team = self.run_bytes(), list(game.units("blue"))
                self.switch_off()
                self.wait_for(step)
                self.assertEqual(self.run_bytes(), before)
                self.assertEqual(list(game.units("blue")), team)
                if step == "FIGHTERS":
                    game.press("A")
                    game.press("A")
                game.press("A", 5)
                if step in ("CHANT", "QUARTERS"):
                    say_yes(game)
                self.leave(step)

    def test_b40_in_the_middle_of_a_run(self) -> None:
        game = self.begin(seed=9, step="ROAD")
        self.to_fight()
        game.act("kesh", game.unit("kesh").at)
        stop, rivals = self.stop, list(game.units("red"))
        self.switch_off()
        game.wait_for_turn()
        self.assertEqual((self.stop, self.step), (stop, "FIGHT"))
        self.assertEqual(list(game.units("red")), rivals)
        game.animations_off()
        self.win("orsa")
        self.wait_for("ROAD")
        before = self.run_bytes()
        self.switch_off()
        self.wait_for("ROAD")
        self.assertEqual(self.run_bytes(), before)
        self.assertEqual(self.won, 1)

    def test_b40_right_after_a_win(self) -> None:
        """Not a second purse, and not the last blow again."""
        game = self.begin(seed=9, step="ROAD")
        self.to_fight()
        for unit in list(game.units("red")):
            game.write(symbol("gUnitArrayRed") + (unit.slot - 0x81) * UNIT + 12, b"\5\0\0\0")
        game.act("lord", game.unit("lord").at)
        self.assertEqual((self.step, self.won), ("WON", 1))
        self.switch_off()
        self.wait_for("ROAD")
        self.assertEqual(self.won, 1)

    def test_b40_a_damaged_run_is_not_offered(self) -> None:
        """One byte of the saved run is wrong, in both copies. Nobody goes on with that: Start begins a new run."""
        game = self.begin(seed=9, step="SHOP", won=2)
        self.wait_for("SHOP")
        coins = game.place("gRun") - RUN_MEMORY + 12
        for copy in SAVED_RUNS:
            at = copy + SAVED_HEAD + coins
            game.write(at, bytes([game.read(at, 1)[0] ^ 0xFF]))
        self.switch_off()
        self.wait_for("HOUSE")
        self.assertEqual(self.won, 0)


class Placing(RunTest):
    def test_the_arena_fades_in_whole(self) -> None:
        """As test_whole_fight asks of the first fight: nobody and no roar over black."""
        from PIL import Image

        self.begin(step="READY")
        for i in range(60):
            self.game.wait(3)
            with Image.open(self.game.screenshot("run_opening")) as picture:
                grey = picture.convert("L").histogram()
            if any(grey[64:]):
                self.assertGreater(sum(grey[1:]), sum(grey) / 2, f"{i * 3} frames in")
        self.assertTrue(self.game.find_proc("sProc_Place"))

    def aim_at(self, spot: tuple[int, int]) -> None:
        for _ in range(8):
            proc = self.game.find_proc("gProcScr_TargetSelection")
            if tuple(self.game.read(self.game.u32(proc + 0x30), 2)) == spot:
                return
            self.game.press("R", 12)
        raise AssertionError(f"the hand never came to {spot}")

    def test_two_fighters_trade_places_before_the_bout(self) -> None:
        game = self.begin(step="READY")
        self.wait_for("FIGHT")
        for _ in range(40):
            if game.find_proc("sProc_Menu"):
                break
            game.wait(10)
        self.assertEqual(game.menu(), ["Fight", "Trade places"])
        lord, orsa, kesh = (game.unit(w).at for w in ("lord", "orsa", "kesh"))
        game.choose("Trade places")
        self.aim_at(lord)
        game.press("A", 20)
        self.aim_at(kesh)
        game.press("A", 20)
        self.assertEqual([game.unit(w).at for w in ("lord", "orsa", "kesh")], [kesh, orsa, lord])
        for _ in range(20):
            if game.find_proc("sProc_Menu"):
                break
            game.wait(10)
        game.choose("Fight")
        game.wait_for_turn()
        self.assertEqual([game.unit(w).at for w in ("lord", "orsa", "kesh")], [kesh, orsa, lord])
        self.assertEqual(game.turn, 1)
        x, y = kesh
        self.assertEqual(game.read(game.u32(game.u32(symbol("gBmMapUnit")) + 4 * y) + x, 1)[0], 1)

    def test_b40_switching_off_while_placing_comes_back_to_it(self) -> None:
        game = self.begin(step="READY", stop=1)
        self.wait_for("FIGHT")
        game.wait(200)
        game.power_cycle()
        game.leave_title()
        self.to_fight()
        self.assertEqual((self.stop, self.won, len(self.team())), (1, 0, 3))


class Demand(RunTest):
    """B3: the crowd asks for one thing a bout, and meeting it pays 2 roar (CROWD.md)."""

    def bout(self, demand: str, turn: int = 1) -> Fight:
        """A first bout where the crowd asks for this. Everyone is off to the side, and Orsa stands by a rival."""
        number = ("NONE", "FIRST_BLOOD", "LAST_BLOW", "ALL_BLOOD").index(demand)
        for seed in range(1, 40):
            game = self.begin(seed, "READY")
            self.to_fight()
            if game.read(game.place("gDemand"), 1)[0] == number and self.is_of_a_plain_type():
                game.write(symbol("gPlaySt") + 0x10, bytes([turn, 0]))
                self.rivals = [self.name(u.person) for u in game.units("red")]
                return game
            game.close()
        raise AssertionError("no run asks for that")

    def name(self, person: int) -> str:
        kinds = ("", "_brute", "_blade", "_archer", "_guard", "_caster", "_runner")
        return next(n for n in ("captain", *(f"rival{k}" for k in kinds)) if constant(f"PID_{n.upper()}") == person)

    @property
    def roar(self) -> int:
        return self.game.read(self.game.place("gCrowd"), 1)[0]

    def blow(self, who: str, health: int, alone: bool = False) -> int:
        """who hits the captain, who has so much health left. Says how the roar changed."""
        game = self.game
        self.game.write(self.game.place("gCrowd"), b"\3")
        if alone:
            for unit in list(game.units("red"))[1:]:
                game.write(symbol("gUnitArrayRed") + (unit.slot - 0x81) * UNIT + 12, b"\5\0\0\0")
        x, y = game.unit(who).at
        taken = {u.at for u in game.units()}
        spot = next(
            (x + dx, y + dy)
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
            if game.terrain(x + dx, y + dy) == game.terrain(x, y) and (x + dx, y + dy) not in taken
        )
        game.is_captain("captain", False)  # or they kneel, and a menu waits
        game.stand("captain", spot)
        game.set("captain", health=health, max_health=60, defense=0, speed=20)
        game.carry("captain", 0, 0)  # they don't hit back
        game.attack(who, (x, y), "captain", "hit")
        return self.roar - 3

    def test_b3_first_blood_by_turn_2_pays_2(self) -> None:
        self.bout("LAST_BLOW")
        plain = self.blow("orsa", 1)
        self.game.close()
        self.bout("FIRST_BLOOD", turn=2)
        self.assertEqual(self.blow("orsa", 1), plain + 2)
        self.game.close()
        self.bout("FIRST_BLOOD", turn=3)
        self.assertEqual(self.blow("orsa", 1), plain)

    def test_b3_the_last_blow_by_the_noble_pays_2(self) -> None:
        self.bout("FIRST_BLOOD", turn=3)
        plain = self.blow("lord", 1, alone=True)
        self.game.close()
        self.bout("LAST_BLOW")
        self.assertEqual(self.blow("lord", 1, alone=True), plain + 2)
        self.game.close()
        self.bout("LAST_BLOW")
        self.assertEqual(self.blow("orsa", 1, alone=True), plain, "not by anyone else")

    def test_b3_blood_drawn_by_everyone_pays_2_once(self) -> None:
        self.bout("ALL_BLOOD")
        self.assertEqual([self.blow(who, 60) for who in ("orsa", "kesh", "lord")], [0, 0, 2])
        self.game.pass_turn()
        self.assertEqual(self.blow("orsa", 60), 0)


if __name__ == "__main__":
    unittest.main()


class Roads(RunTest):
    def deals(self, won: int = 0) -> list[tuple[list[int], list[int]]]:
        """Arenas and dangers of many runs' circuits"""
        found = []
        game = self.begin(1, "ROAD", won)
        self.wait_for("ROAD")
        room = 0x0203FE00
        for seed in range(1, 41):
            game.write(game.place("gRun"), struct.pack("<I", seed))
            stops = []
            for place in range(7):
                game.call("Road_StopAt", room, won // 3 + 1, place)
                stops.append(game.read(room, 6))
            found.append(([s[0] for s in stops], [s[2] for s in stops]))
        game.close()
        return found

    def test_b4_no_two_fights_to_choose_from_are_in_one_arena(self) -> None:
        for won in (0, 3):
            for arenas, _ in self.deals(won):
                self.assertEqual(len(set(arenas[:3])), 3)
                self.assertEqual(len(set(arenas[3:6])), 3)
                for a in range(3):
                    for b in range(3, 6):
                        if a + b != 5:
                            self.assertNotEqual(arenas[a], arenas[b])

    def test_b54_the_first_round_can_be_dangerous_but_never_bloody(self) -> None:
        first = [dangers[:3] for _, dangers in self.deals()]
        self.assertTrue(any(2 in dangers for dangers in first))
        self.assertFalse(any(3 in dangers for dangers in first))
        self.assertTrue(all(1 in dangers for dangers in first), "there is always an easier one")

    def musters(self, bout: int, places: range) -> list[tuple[int, list[tuple[int, int, int]]]]:
        """The danger and every rival but the captain, many runs over: health, and the team's type and their class"""
        found = []
        game = self.begin(1, "ROAD", bout - 1)
        self.wait_for("ROAD")
        room = 0x0203FE00
        for seed in range(1, 41):
            game.write(game.place("gRun"), struct.pack("<I", seed))
            for place in places:
                game.call("Road_Muster", room, bout, place)
                data = game.read(room, 12 + 7 * 16)  # struct Muster
                rivals = [data[12 + i * 16 :] for i in range(1, data[2])]
                found.append((data[6], [(rival[6], data[5], rival[JOB]) for rival in rivals]))
        game.close()
        return found

    def test_b54_everyone_in_a_blood_bout_is_stronger(self) -> None:
        dealt = self.musters(2, range(3, 6))
        health = defaultdict(list)
        for danger, rivals in dealt:
            for much, *kind in rivals:
                if 1 <= kind[0] <= 6:  # the types that are only made by the tables, whatever the danger
                    health[danger, *kind].append(much)
        mean = {who: sum(found) / len(found) for who, found in health.items()}
        for danger, least, most in ((3, 1.08, 1.25), (2, 0.95, 1.05)):  # danger 2 is one more of the same
            times = [mean[who] / mean[1, *who[1:]] for who in mean if who[0] == danger and (1, *who[1:]) in mean]
            self.assertGreater(len(times), 4)
            self.assertTrue(least < sum(times) / len(times) < most, (danger, times))

    def test_b74_the_collectors_team_is_a_little_softer(self) -> None:
        """They had 45 health on average when the circuit was played. docs/devtools/CIRCUIT_1_REAL.md has the rest."""
        team = [rival[0] for _, rivals in self.musters(3, range(6, 7)) for rival in rivals]
        self.assertLess(sum(team) / len(team), 43)

    def test_nobody_is_called_rival(self) -> None:
        self.begin()
        number = int.from_bytes(
            self.game.read(symbol("gCharacterData") + (constant("PID_RIVAL") - 1) * 52, 2), "little"
        )
        self.assertNotEqual(self.name(number), "Rival")

    def name(self, message: int) -> str:
        self.game.call("Words_Get", message)
        return words(self.game)


class Around(RunTest):
    def test_b3_the_last_words_say_what_a_win_paid(self) -> None:
        game = self.begin(step="ROAD")
        self.to_fight()
        before = self.coins()
        game.write(game.place("gCrowd"), b"\n")
        for unit in list(game.units("red")):
            game.write(symbol("gUnitArrayRed") + (unit.slot - 0x81) * UNIT + 12, b"\5\0\0\0")
        game.act("lord", game.unit("lord").at)
        game.wait(60)
        self.assertEqual(game.message, "BOUT_WON")
        game.wait(120)  # until all of it is written
        game.screenshot("fixes2_pay")
        paid = self.coins() - before
        roar = game.read(game.place("gCrowd"), 1)[0]
        self.assertGreater(paid, 3)
        self.assertEqual(words(game), f"The bout is yours. Purse 3, roar {roar}: {paid} coins.")

    def coins(self) -> int:
        return struct.unpack_from("<H", self.run_bytes(), 12)[0]

    def summary(self) -> tuple[str, list[str], list[str]]:
        for _ in range(60):
            seen = page(self.game)
            if seen:
                return seen.title, seen.rows, seen.about
            self.game.press("A", 10)
        raise AssertionError("the run ended without a word")

    def test_b11_a_lost_run_ends_with_a_summary(self) -> None:
        game = self.begin(step="ROAD", won=1)
        self.to_fight()
        for who in ("lord", "orsa"):
            game.write(game.unit_address(who) + 12, b"\5\0\0\0")
        game.act("kesh", game.unit("kesh").at)
        title, rows, about = self.summary()
        game.wait(90)
        game.screenshot("fixes2_run_lost")
        self.assertIn("ends", title)
        self.assertEqual([("Fell" in row) for row in rows], [True, True, False])
        self.assertIn("Kesh", rows[2])
        self.assertIn("Bouts won: 1 of 9", about[0])
        self.leave_for_the_title()

    def leave_for_the_title(self) -> None:
        for _ in range(3):  # who enters the hall comes on a page of its own
            if page(self.game):
                self.game.press("A", 120)
        self.game.wait(400)
        self.game.leave_title()
        self.wait_for("HOUSE")
        self.assertEqual(self.won, 0)

    def test_b2_and_so_does_a_won_one(self) -> None:
        game = self.begin(step="ROAD", won=8)
        self.to_fight()
        for unit in list(game.units("red")):
            game.write(symbol("gUnitArrayRed") + (unit.slot - 0x81) * UNIT + 12, b"\5\0\0\0")
        game.act("lord", game.unit("lord").at)
        title, rows, about = self.summary()
        game.wait(20)
        game.screenshot("fixes2_run_won")
        self.assertIn("free", title)
        self.assertFalse(any("Fell" in row for row in rows))
        self.assertIn("Bouts won: 9 of 9", about[0])
        self.leave_for_the_title()

    def test_b1_back_from_the_fighters_to_the_weapon(self) -> None:
        game = self.begin()
        self.wait_for("HOUSE")
        for step in ("NOBLE", "WEAPON", "PAST", "FIGHTERS"):
            game.press("A", 5)
            self.wait_for(step)
        for step in ("PAST", "WEAPON", "NOBLE", "HOUSE"):
            game.press("B", 5)
            self.wait_for(step)
        self.assertEqual(self.team(), [])
        game.press("A", 5)
        self.wait_for("NOBLE")
        game.press("A", 5)
        self.wait_for("WEAPON")
        pick(game, "Steel Axe")
        self.wait_for("PAST")
        self.assertEqual(self.team(), ["lord"])
        self.assertEqual([item for item, _ in game.unit("lord").items], [STEEL_AXE])


class FirstRoads(RunTest):
    def road_of(self, seed: int, won: int, house: str = "") -> Road:
        self.game = game = Fight()
        game.wait(TITLE)
        game.start_run(seed, "ROAD", won, house=house)
        self.wait_for("ROAD")
        road = self.road()
        game.close()
        return road

    def test_b4_a_run_begins_in_an_arena_that_is_easy_to_read(self) -> None:
        hard = {constant("ARENA_LIONS_CHAIN"), constant("ARENA_SINKING_FLOOR")}
        for seed in range(1, 9):
            self.assertFalse(hard & set(self.road_of(seed, 0).arenas[:3]), seed)
        self.assertTrue(any(hard & set(self.road_of(seed, 3).arenas[:3]) for seed in range(1, 6)))

    def test_b100_no_blood_for_the_crowdpleaser_in_the_first_circuit(self) -> None:
        for won, blood in ((0, 0), (3, 1)):
            for seed in (1, 2, 3):
                road = self.road_of(seed, won, "CROWDPLEASER")
                self.assertEqual(road.dangers[:6].count(3), blood)
