"""Who waits on the road, in the real game: B55, B56 and B59, and the rules of docs/arena/TEAMS.md."""

import struct
import unittest
from collections import Counter
from dataclasses import dataclass

from fighting import Fight
from resting import item
from seeing import messages

from game import CHARACTER, DEAD, TITLE, UNIT, constant, names, symbol

BARS = 6  # in struct TeamHere, teams.c

TYPES = (
    *("SCRATCH", "LONG_REACH", "IRON_WALL", "PACK", "KILLERS", "COVEN", "NETTERS"),
    *("MENAGERIE", "TWO_CAPTAINS", "GIANT", "MIRROR", "BOSS"),
)
TRAITS = ("NONE", "VETERANS", "WELL_FED", "SHOWMEN", "DESPERATE", "HIRED_HELP")
EPITHETS = {2: "OX", 3: "GIANTSLAYER", 5: "GHOST", 6: "WALL"}  # EPITHET_ in deeds.h
NUMBER = {name: number for number, name in EPITHETS.items()}
SCRAP = 0x0203FE00  # memory nobody uses
SPAWN, MUSTER = 16, 4 + 7 * 8  # struct Spawn, and where the muster begins in struct RoadMap
RIVALS = 12  # in struct Muster
SAID = RIVALS + 7 * SPAWN  # who the captain is
SEEDS = range(1, 13)
BIG = 6

# docs/arena/TEAMS.md. Whom each type is known for, by who they are
SIGNATURES = {
    "LONG_REACH": {"rival_archer", "rival_caster"},
    "IRON_WALL": {"rival_guard"},
    "PACK": {"rival_blade", "rival_runner"},
    "KILLERS": {"rival_blade", "rival_brute", "rival_archer"},
    "COVEN": {"rival_hexer", "rival_caster"},
    "NETTERS": {"rival_caster", "rival_runner"},
    "MENAGERIE": {"rival_beast"},
    "TWO_CAPTAINS": {"captain", "captain_two"},
    "GIANT": {"rival_keeper"},
}
SHOOTS = {"rival_archer", "rival_caster", "rival_hexer"}
HEALS = {"rival_healer"}
TRICKS = ("MATADOR", "SALT_LANCE", "TORCH_AXE", "FIRE_ARROWS", "FROSTBITE")
LATER = ("SWORDMASTER", "BERSERKER", "PALADIN", "GENERAL", "SNIPER", "SAGE", "ROGUE")
# The simulator's rows for an ordinary rival and for a captain: health and attack by bout, and each bout's strength
ORDINARY = ((20, 10), (20, 10), (20, 10), (22, 11), (24, 13), (26, 14), (28, 16), (30, 19), (30, 19))
CAPTAIN = ((26, 13), (26, 13), (26, 13), (29, 15), (33, 16), (36, 18), (40, 20), (45, 23), (45, 23))
STRENGTH = (50, 83, 144, 105, 133, 167, 126, 130, 160)
SLACK = 1.12  # one die more or less for each, and rounding


@dataclass
class Rival:
    who: str
    job: int
    level: int
    health: int
    power: int
    weapon: int
    items: tuple[int, ...]


@dataclass
class Team:
    kind: str
    danger: int
    rivals: list[Rival]
    name: int
    second: int
    epithet: str
    trait: str
    raw: bytes

    def people(self) -> Counter[str]:
        return Counter(r.who for r in self.rivals)


def names_of(prefix: str) -> dict[int, str]:
    from game import names

    return {n: key[len(prefix) :].lower() for key, n in names()["constants"].items() if key.startswith(prefix)}


class RoadTest(unittest.TestCase):
    """One run on its map. The seed and the bout are written over, and the game is asked who would wait there."""

    house = ""

    def setUp(self) -> None:
        self.game = Fight()
        self.addCleanup(self.game.close)
        self.game.wait(TITLE)
        self.game.start_run(1, "ROAD", house=self.house)
        self.game.wait(60)
        self.people = names_of("PID_")

    def ask(self, seed: int, bout: int, place: int) -> Team:
        game, run = self.game, self.game.place("gRun")
        game.write(run, struct.pack("<I", seed))
        game.write(run + 5, bytes([bout - 1]))
        at = game.place("gRoadMap") + MUSTER
        game.call("Road_Muster", at, bout, place)
        data = game.read(at, SAID + 8)
        rivals = []
        for i in range(data[2]):
            s = data[RIVALS + i * SPAWN :][:SPAWN]
            rivals.append(Rival(self.people[s[1]], s[2], s[3], s[6], s[7], s[12], tuple(s[12:16])))
        name, second, epithet, trait = data[SAID : SAID + 4]
        kind, danger = TYPES[data[5]], data[6]
        return Team(kind, danger, rivals, name, second, EPITHETS.get(epithet, ""), TRAITS[trait], data[RIVALS:])

    def spares(self, whom: list[tuple[int, str]]) -> None:
        """Captains by their names' numbers, who were spared in the classes they had"""
        game = self.game
        data = b"".join(bytes([constant("PID_ENZO") + name, constant(f"JOB_{job}")]) for name, job in whom)
        game.write(game.place("gSpared"), data or b"\0\0")
        game.write(game.place("gSparedCount"), bytes([len(whom)]))

    def road(self, seeds=SEEDS, circuits=(1, 2, 3)):
        """Every stop on the road of these runs, but for the big bouts"""
        for seed in seeds:
            for circuit in circuits:
                for place in range(BIG):
                    bout = (circuit - 1) * 3 + 1 + place // 3
                    with self.subTest(seed=seed, bout=bout, place=place):
                        yield seed, circuit, place, self.ask(seed, bout, place)

    def find(self, kind: str, circuit: int = 1, danger: int = 0) -> tuple[int, int, int, Team]:
        """A run that has such a team: seed, bout, stop and the team"""
        for seed in range(1, 200):
            for place in range(BIG):
                bout = (circuit - 1) * 3 + 1 + place // 3
                team = self.ask(seed, bout, place)
                if team.kind == kind and danger in (0, team.danger):
                    return seed, bout, place, team
        raise AssertionError(f"no {kind} in 200 runs")


def is_wild(rival: Rival) -> bool:
    """A class two circuits early, or a trick weapon"""
    return rival.weapon in {item(name) for name in TRICKS} or rival.job in {constant(f"JOB_{n}") for n in LATER}


def might(weapon: int) -> int:
    return {
        **{0x01: 5, 0x03: 8, 0x14: 7, 0x16: 10, 0x1F: 8, 0x20: 11, 0x2D: 6, 0x2E: 9},
        **{item("TRAINING_ANIMA"): 5, item("ANIMA_FIRE"): 8, item("TRAINING_DARK"): 7, item("DARK_FLUX"): 10},
        **dict(zip((item(name) for name in TRICKS), (8, 9, 10, 8, 6), strict=True)),
    }[weapon]


def points(rival: Rival) -> int:
    """What a fighter costs: their health, and their attack twice"""
    return rival.health + 2 * (rival.power + might(rival.weapon))


def budget(bout: int, danger: int) -> float:
    """What the usual team of that bout costs, by the simulator's tables and the rule for sturdy rivals. An attack is
    never less than what steel or iron does by itself."""
    strength = STRENGTH[bout - 1] / 100
    ordinary, captain = (
        1.5 * row[bout - 1][0] * strength + 2 * max(7, 0.75 * row[bout - 1][1] * strength)
        for row in (ORDINARY, CAPTAIN)
    )
    others = (3 if bout < 3 else 4) + (danger > 1) - 1
    return captain * (1.15 if danger == 3 else 1) + others * ordinary


class Types(RoadTest):
    def test_b55_a_type_always_holds_two_of_its_signature_fighters(self) -> None:
        seen: Counter[str] = Counter()
        for _seed, _circuit, _place, team in self.road():
            if team.kind in SIGNATURES:
                seen[team.kind] += 1
                people = Counter(team.people())
                if team.kind != "TWO_CAPTAINS":  # of any other, the captain comes on top
                    del people["captain"]
                self.assertGreaterEqual(sum(people[who] for who in SIGNATURES[team.kind]), 2, team)
        self.assertEqual(set(seen), set(SIGNATURES), "every type turns up")

    def test_b55_no_two_teams_of_one_type_in_a_run_are_the_same(self) -> None:
        for seed in SEEDS:
            teams, names = [], []
            for circuit in (1, 2, 3):
                for place in range(BIG):
                    team = self.ask(seed, (circuit - 1) * 3 + 1 + place // 3, place)
                    teams.append((team.kind, [(r.who, r.job, r.weapon) for r in team.rivals], team.name))
                    names += [team.name] + ([team.second] if team.kind == "TWO_CAPTAINS" else [])
            for i, one in enumerate(teams):
                self.assertNotIn(one, teams[:i])
            self.assertEqual(len(set(names)), len(names), "every captain has their own name")
            self.assertLess(max(names), constant("CAPTAINS"))

    def test_b55_the_mirror_has_the_classes_of_the_team(self) -> None:
        jobs = Counter(unit.job for unit in self.game.units("blue"))
        for circuit in (1, 3):
            seed, _bout, _place, team = self.find("MIRROR", circuit)
            theirs = Counter(rival.job for rival in team.rivals)
            self.assertLessEqual(set(theirs), set(jobs))
            self.assertGreaterEqual(len(theirs), len(jobs), seed)

    def test_b55_the_netters_captain_has_a_net_and_the_covens_drains(self) -> None:
        for kind, weapon in (("NETTERS", "WEIGHTED_NET"), ("COVEN", "DARK_NOSFERATU")):
            for circuit in (1, 2, 3):
                *_, team = self.find(kind, circuit)
                self.assertEqual(team.rivals[0].weapon == item(weapon), kind == "NETTERS" or circuit > 1)

    def test_b55_a_type_comes_once_in_a_circuit_and_scratch_teams_are_a_third(self) -> None:
        for seed in SEEDS:
            for circuit in (1, 2, 3):
                kinds = Counter(self.ask(seed, (circuit - 1) * 3 + 1 + place // 3, place).kind for place in range(BIG))
                self.assertEqual(kinds.pop("SCRATCH"), 2)
                self.assertEqual(set(kinds.values()), {1})

    def test_b54_a_run_never_starts_against_the_killers_the_giant_or_blood(self) -> None:
        for seed in range(1, 40):
            for place in range(3):
                team = self.ask(seed, 1, place)
                self.assertNotIn(team.kind, ("KILLERS", "GIANT"))
                self.assertLess(team.danger, 3)

    def test_b55_from_the_second_circuit_a_type_has_a_trait(self) -> None:
        seen = set()
        for _seed, circuit, _place, team in self.road():
            if circuit == 1 or team.kind == "SCRATCH":
                self.assertEqual(team.trait, "NONE")
            else:
                self.assertNotEqual(team.trait, "NONE")
                seen.add(team.trait)
            self.assertIn(team.epithet, EPITHETS.values())
        self.assertEqual(seen, set(TRAITS) - {"NONE"})


class Scratch(RoadTest):
    def scratch(self, **which):
        for seed, circuit, place, team in self.road(**which):
            if team.kind == "SCRATCH":
                yield seed, circuit, place, team

    def test_b56_four_or_five_with_someone_up_close_and_two_shooters_at_most(self) -> None:
        for *_, team in self.scratch():
            self.assertIn(len(team.rivals), (4, 5))
            shooting = sum(r.job in {constant(f"JOB_{j}") for j in SHOOTING} for r in team.rivals)
            self.assertLessEqual(shooting, 2)
            self.assertNotIn("rival_healer", team.people())

    def test_b56_exactly_one_is_a_wild_card(self) -> None:
        tricks = 0
        for *_, team in self.scratch():
            wild = [r for r in team.rivals if is_wild(r)]
            self.assertEqual(len(wild), 1, team)
            tricks += wild[0].weapon in {item(name) for name in TRICKS}
        self.assertGreater(tricks, 3)
        self.assertLess(tricks, 2 * 3 * len(SEEDS) - 3)

    def test_b56_the_team_stays_within_the_budget_of_its_bout(self) -> None:
        for _seed, circuit, place, team in self.scratch():
            most = budget((circuit - 1) * 3 + 1 + place // 3, team.danger) * SLACK
            cost = sum(points(r) for r in team.rivals)
            self.assertLessEqual(cost, most, team)
            self.assertGreater(cost, most * 0.55, "nor is it a walk in the park")

    def test_b56_a_captain_who_is_back_counts_as_one_of_the_two_shooters(self) -> None:
        led = 0
        for seed in range(1, 60):
            self.spares([])
            name = self.ask(seed, 1, 0).name
            self.spares([(name, "ARCHER")])
            for *_, team in list(self.road([seed], (2, 3))):
                if team.kind == "SCRATCH" and team.name == name:
                    led += 1
                    shooting = sum(r.job in {constant(f"JOB_{j}") for j in SHOOTING} for r in team.rivals)
                    self.assertLessEqual(shooting, 2, (seed, team))
        self.assertGreater(led, 10)

    def test_b54_blood_and_traits_make_the_mirror_and_the_beasts_harder_too(self) -> None:
        """Everyone's health on average, at the fifth bout"""
        health: dict[tuple[str, object], list[float]] = {}
        for seed in range(1, 250):
            for place in range(3, BIG):
                team = self.ask(seed, 5, place)
                each = sum(r.health for r in team.rivals) / len(team.rivals)
                if team.kind in ("MIRROR", "MENAGERIE"):
                    if team.trait not in ("WELL_FED", "VETERANS"):
                        health.setdefault((team.kind, team.danger), []).append(each)
                    elif team.danger < 3:
                        health.setdefault((team.kind, team.trait), []).append(each)
                    if team.trait in ("SHOWMEN", "DESPERATE") and team.danger < 3:
                        health.setdefault((team.kind, "PLAIN"), []).append(each)
        mean = {what: sum(some) / len(some) for what, some in health.items()}
        for kind in ("MIRROR", "MENAGERIE"):
            self.assertGreater(mean[kind, 3], 1.06 * mean[kind, 2], (kind, mean))
        for kind in ("MIRROR", "MENAGERIE"):
            self.assertGreater(mean[kind, "WELL_FED"], 1.12 * mean[kind, "PLAIN"], (kind, mean))
            self.assertGreater(mean[kind, "VETERANS"], 1.02 * mean[kind, "PLAIN"], (kind, mean))

    def test_b59_the_third_circuit_has_old_faces_at_their_old_strength(self) -> None:
        for seed in SEEDS:
            old = []
            for place in range(BIG):
                bout = 7 + place // 3
                team = self.ask(seed, bout, place)
                early = [r for r in team.rivals if r.level <= 3]
                if early:
                    old.append(place)
                    self.assertGreaterEqual(len(early), 2)
                    for rival in early:  # ordinary ones of the second bout, and nothing else about them
                        self.assertIn(rival.who, ("rival", "rival_brute", "rival_blade", "rival_archer"))
                        self.assertLessEqual(abs(rival.health - 1.5 * 20 * 0.83), 6)
                        self.assertLessEqual(rival.power + might(rival.weapon), 11)
            self.assertGreaterEqual(len(old), 1, seed)


SHOOTING = ("ARCHER", "MAGE", "HEXER", "SNIPER", "SAGE")


class InTheBout(RoadTest):
    """What a type does once the bout is on"""

    def fight(self, kind: str, circuit: int = 1) -> Fight:
        seed, bout, place, self.team = self.find(kind, circuit)
        self.game.close()
        self.game = game = Fight()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.start_run(seed, "READY", bout - 1, place)
        game.wait_for_turn()
        game.animations_off()
        return game

    def fall(self, who: str, by: str = "orsa") -> None:
        """By a trap, which asks nobody anything"""
        game = self.game
        slot = game.unit(who).slot
        game.is_captain(who, False)
        game.set(who, health=0)
        game.call("Fighter_Falls", game.unit_address_of(slot), game.unit_address(by), 1)
        game.wait(60)

    def test_b55_the_giant_loses_one_health_bar_at_a_time(self) -> None:
        game = self.fight("GIANT")
        giant = game.unit("captain")
        game.is_captain("captain", False)
        x, y = game.unit("orsa").at
        spot = next(
            s
            for s in ((x + 1, y), (x, y + 1), (x - 1, y))
            if game.terrain(*s) == game.terrain(x, y) and s not in {u.at for u in game.units()}
        )
        game.stand("captain", spot)
        game.carry("captain", 0, 0)
        for bars in (2, 1):
            game.set("captain", health=1, defense=0, speed=20)
            game.attack("orsa", (x, y), "captain", "hit")
            after = game.unit("captain")
            self.assertEqual(after.health, giant.max_health, f"{bars} more")
            game.pass_turn("miss", "miss", "miss", "miss")
            game.stand("captain", spot)
            game.set("orsa", health=17)
        game.set("captain", health=1)
        self.game.set("orsa", skill=30)
        game.stand("orsa", (x, y))
        game.aim("orsa", (x, y), "captain")
        game.dice("hit")
        game.press("A", 30)
        game.wait(300)
        self.assertFalse(any(u.person == giant.person and u.health and not u.state & DEAD for u in game.units("red")))

    def test_b55_the_beasts_turn_on_each_other_without_their_handler(self) -> None:
        game = self.fight("MENAGERIE")
        beasts = [u for u in game.units("red") if u.person == constant("PID_RIVAL_BEAST")]
        self.assertGreaterEqual(len(beasts), 3)
        for unit in beasts:  # nobody of ours is near
            game.write(game.unit_address_of(unit.slot) + 0x12, b"\x50\x50")
        for who in ("lord", "orsa", "kesh"):
            game.set(who, health=60, max_health=60, defense=30)
        self.fall("captain")
        for _ in range(3):
            game.pass_turn()
        after = [u for u in game.units("red") if u.person == constant("PID_RIVAL_BEAST")]
        self.assertLess(sum(u.health for u in after), len(beasts) * 80)

    def test_b55_each_of_two_captains_tells_their_own_epithet(self) -> None:
        two = (
            (seed, 4 + place // 3, place, team, other)
            for seed, _, place, team in list(self.road(range(1, 60), (2,)))
            if team.kind == "TWO_CAPTAINS"
            and self.ask(seed, 4 + place // 3, place)  # the run it is about
            and (other := self.game.call("Captain_Epithet", team.second)) != NUMBER[team.epithet]
        )
        seed, bout, place, team, other = next(two)
        self.game.close()
        self.game = game = Fight()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.start_run(seed, "READY", bout - 1, place)
        game.wait_for_turn()
        helps = []
        for who in ("captain", "captain_two"):
            person = symbol("gCharacterData") + (constant(f"PID_{who.upper()}") - 1) * CHARACTER
            message = struct.unpack("<H", game.read(person + 2, 2))[0]
            helps.append(game.call("Team_Words", message))
        self.assertEqual(helps, [game.call("Epithet_Skill", e) for e in (NUMBER[team.epithet], other)])
        self.assertNotEqual(*helps)

    def comes_back(self) -> tuple[Fight, int]:
        """The fourth bout, against a captain whom the player spared in the first circuit, and their name"""
        for seed in range(1, 80):
            self.spares([])
            name = self.ask(seed, 1, 0).name
            self.spares([(name, "SNIPER")])
            team = self.ask(seed, 4, 0)
            if team.name == name and team.kind == "SCRATCH":
                break
        self.game.close()
        self.game = game = Fight()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.start_run(seed, "ROAD", 3)
        game.wait(90)
        self.spares([(name, "SNIPER")])
        game.press("A", 5)
        game.wait_for_turn()
        game.animations_off()
        return game, name

    def test_b28_a_captain_who_is_back_spares_the_first_of_ours(self) -> None:
        game, _ = self.comes_back()
        game.write(game.place("gCrowd"), b"\0")  # no mercy from the crowd
        for who, lives in (("kesh", True), ("orsa", False)):
            game.set(who, health=0)
            told = struct.pack("<2I2B2x", game.unit_address(who), game.unit_address("captain"), 0, 0)
            game.write(SCRAP, told)
            game.call("Tell_fall", SCRAP)
            self.assertEqual(bool(game.read(SCRAP + 9, 1)[0]), lives, who)

    def test_b28_a_captain_who_is_back_is_gone_once_finished(self) -> None:
        for choice, gone in (("Finish them", True), ("Spare them", False)):
            game, _ = self.comes_back()
            for unit in game.units("red"):
                if unit.person != constant("PID_CAPTAIN"):
                    game.write(symbol("gUnitArrayRed") + (unit.slot - 0x81) * UNIT + 12, b"\5\0\0\0")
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
            self.assertEqual(game.menu(), ["Finish them", "Spare them"])
            game.choose(choice)
            for _ in range(300):
                if game.message == "BOUT_WON":
                    break
                game.wait(5)
            game.wait(60)
            self.assertEqual(game.message, "BOUT_WON")
            job = game.read(game.place("gSpared") + 1, 1)[0]
            self.assertEqual(bool(job & 0x80), gone, choice)
            game.close()
            self.setUp()

    def test_b55_the_second_captain_goes_wild_when_the_first_falls(self) -> None:
        game = self.fight("TWO_CAPTAINS")
        self.assertEqual(self.team.people()["captain"] + self.team.people()["captain_two"], 2)
        x, y = game.unit("orsa").at
        spot = next(
            s
            for s in ((x + 1, y), (x, y + 1), (x - 1, y))
            if game.terrain(*s) == game.terrain(x, y) and s not in {u.at for u in game.units()}
        )
        game.stand("captain_two", spot)
        ours, theirs = game.aim("orsa", (x, y), "captain_two")
        for _ in range(4):
            game.press("B", 30)
        self.fall("captain")
        wild_ours, wild_theirs = game.aim("orsa", (x, y), "captain_two")
        self.assertEqual((wild_ours.damage - ours.damage, wild_theirs.damage - theirs.damage), (3, 4))

    def test_b55_a_healer_heals_the_iron_wall(self) -> None:
        for circuit in (1, 2, 3):
            for seed in range(1, 60):
                for place in range(BIG):
                    bout = (circuit - 1) * 3 + 1 + place // 3
                    team = self.ask(seed, bout, place)
                    if team.kind == "IRON_WALL" and "rival_healer" in team.people():
                        break
                else:
                    continue
                break
            else:
                continue
            break
        game = self.game = Fight()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.start_run(seed, "READY", bout - 1, place)
        game.wait_for_turn()
        healer = game.unit("rival_healer")
        self.assertIn(healer.items[0][0], (item("STAFF_HEAL"),))
        hurt = next(u for u in game.units("red") if u.person == constant("PID_RIVAL_GUARD"))
        game.write(game.unit_address_of(hurt.slot) + 0x13, b"\x02")
        for who in ("lord", "orsa", "kesh"):
            game.set(who, health=60, max_health=60, defense=30, power=0)
        for _ in range(3):
            game.pass_turn()
            now = next(u for u in game.units("red") if u.slot == hurt.slot)
            if now.health > 2:
                return
        self.fail("nobody healed them")

    def test_b55_showmen_take_one_roar_and_the_desperate_hit_harder(self) -> None:
        for trait in ("SHOWMEN", "DESPERATE", "NONE"):
            with self.subTest(trait):
                seed, bout, place = self.with_trait(trait)
                game = Fight()
                self.addCleanup(game.close)
                game.wait(TITLE)
                game.start_run(seed, "READY", bout - 1, place)
                game.wait_for_turn()
                game.animations_off()
                roar = game.read(game.place("gCrowd"), 1)[0]
                self.assertEqual(roar, 2 if trait == "SHOWMEN" else 3)
                if trait == "SHOWMEN":
                    continue
                rival = game.units("red")
                who = next(u for u in rival if u.person == constant("PID_RIVAL_GUARD"))
                self.assertEqual(self.desperate(game, who.slot), 3 if trait == "DESPERATE" else 0)

    def with_trait(self, trait: str) -> tuple[int, int, int]:
        """An Iron Wall with only one guard who has it, or a scratch team's. Its first guard is asked."""
        for seed in range(1, 200):
            for circuit in (1, 2, 3):
                for place in range(BIG):
                    bout = (circuit - 1) * 3 + 1 + place // 3
                    team = self.ask(seed, bout, place)
                    if team.trait == trait and team.people()["rival_guard"]:
                        return seed, bout, place
        raise AssertionError(trait)

    def desperate(self, game: Fight, slot: int) -> int:
        """How much more they do when they are hit at under half their health"""
        x, y = game.unit("orsa").at
        spot = next(
            s
            for s in ((x + 1, y), (x, y + 1), (x - 1, y))
            if game.terrain(*s) == game.terrain(x, y) and s not in {u.at for u in game.units()}
        )
        for unit in game.units("red"):
            if unit.slot != slot:
                game.write(symbol("gUnitArrayRed") + (unit.slot - 0x81) * UNIT + 12, b"\5\0\0\0")
        game.stand("rival_guard", spot)
        seen = []
        game.set("orsa", health=40, max_health=40)
        for health in (40, 19):
            game.set("rival_guard", health=health, max_health=40)
            game.set_state("rival_guard", "braced", 0)
            seen.append(game.aim("orsa", (x, y), "rival_guard")[1].damage)
            for _ in range(4):
                game.press("B", 30)
        return seen[1] - seen[0]


if __name__ == "__main__":
    unittest.main()


class Giant(InTheBout):
    def letters(self) -> int:
        """In how many columns of dots of the box, top left, the name has any"""
        game = self.game
        columns = set()
        for x in range(5, 12):
            for y in (1, 2):
                at = symbol("gBG0TilemapBuffer") + 2 * (y * 32 + x)
                tile = int.from_bytes(game.read(at, 2), "little") & 0x3FF
                dots = game.read(0x06000000 + tile * 32, 32)
                columns |= {x * 8 + i for i in range(8) for row in range(8) if dots[row * 4 + i // 2] >> i % 2 * 4 & 15}
        return len(columns)

    def test_b55_the_giants_bars_are_announced_and_shown(self) -> None:
        game = self.fight("GIANT")
        giant = game.unit("captain")
        game.point(*giant.at)
        game.wait(40)
        game.screenshot("fixes5_giant_box")
        three = self.letters()
        game.write(game.place("sTeam") + BARS, b"\0")
        game.point(8, 5)
        game.wait(40)
        game.point(*giant.at)
        game.wait(40)
        self.assertGreater(three, self.letters() + 4, "Enzo x3 against Enzo")
        game.write(game.place("sTeam") + BARS, b"\2")
        x, y = game.unit("orsa").at
        spot = next(
            s
            for s in ((x + 1, y), (x, y + 1), (x - 1, y))
            if game.terrain(*s) == game.terrain(x, y) and s not in {u.at for u in game.units()}
        )
        game.stand("captain", spot)
        game.aim("orsa", (x, y), "captain")
        said = messages(game, 300)
        game.screenshot("fixes5_giant_forecast")
        self.assertIn("BARS_LEFT_2", said)

    def test_b55_the_first_turn_begins_with_it(self) -> None:
        seed, bout, place, _ = self.find("GIANT", 1)
        self.game.close()
        self.game = game = Fight()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.start_run(seed, "READY", bout - 1, place)
        for _ in range(1500):
            if game.message == "GIANT_BEGINS":
                break
            game.press("A", 1) if game.find_proc("sProc_Menu") else game.wait(2)
        self.assertEqual((game.message, game.turn), ("GIANT_BEGINS", 1))
        game.wait(20)
        game.screenshot("fixes5_giant_begins")
        game.wait_for_turn()


class GiantOnTheRoad(InTheBout):
    def test_b3_the_road_says_three_bars(self) -> None:
        seed, bout, place, _ = self.find("GIANT", 1)
        self.game.close()
        self.game = game = Fight()
        self.addCleanup(game.close)
        game.wait(TITLE)
        game.start_run(seed, "ROAD", bout - 1)
        for key in "RRRDDDLLLUUURDRDLDLURURD":
            game.wait(20)
            if game.read(game.place("gRoadMap"), 1)[0] == place:
                break
            game.press(key, 10)
        self.assertEqual(game.read(game.place("gRoadMap"), 1)[0], place)
        game.screenshot("fixes5_giant_road")
        wanted = names()["messages"]["ROAD_GIANT"].to_bytes(2, "little")
        self.assertIn(wanted, game.read(game.place("gRoadMap"), 240))
