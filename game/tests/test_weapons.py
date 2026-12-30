"""What weapons do beyond their numbers, in the real game: B51, B90 and the rules of docs/arena/PACKS.md."""

import struct

from fighting import Fight
from resting import item
from test_rules import PLAIN, RANKS, SWORD_IRON, Rules

from game import constant, symbol

FIRST_IN_HAND = 30
DEVIL = 3


class Weapons(Rules):
    def use(self, ours: str, theirs: str = "SWORD_STEEL", **changes: dict[str, int]) -> Fight:
        return self.duel(item(ours), item(theirs), **changes)

    def job(self, fight: Fight, who: str, job: str) -> None:
        """They become this class, for what weapons are made against."""
        at = symbol("gClassData") + (constant(f"JOB_{job}") - 1) * 84
        fight.write(fight.unit_address(who) + 4, struct.pack("<I", at))

    def damage(self, fight: Fight) -> int:
        return fight.aim("kesh", (3, 7), "rival")[0].damage

    def roar(self, fight: Fight) -> int:
        return fight.read(fight.place("gCrowd"), 1)[0]

    def sand(self, fight: Fight) -> list[tuple[int, int, tuple[int, int]]]:
        data = fight.read(fight.place("gSand"), 14 * 8)
        found = (struct.unpack_from("<4B", data, i * 8) for i in range(14))
        return [(kind, uses, (x, y)) for kind, uses, x, y in found if kind]

    def pair(self, ours: str) -> Fight:
        """Two rivals two tiles apart, so that the bout goes on without one. Orsa has a sword, and can help."""
        fight = Fight.start("first")
        self.addCleanup(fight.close)
        fight.remove("captain", "rival_brute", "rival_archer")
        places = {"rival": (4, 7), "rival_blade": (6, 7), "kesh": (2, 7), "orsa": (3, 9), "lord": (12, 2)}
        for who, at in places.items():
            fight.stand(who, at)
        for who, weapon in (("kesh", ours), ("orsa", "SWORD_STEEL")):
            fight.write(fight.unit_address(who) + RANKS, bytes([181] * 8))
            fight.carry(who, item(weapon))
            fight.set(who, **PLAIN)
        fight.set("rival", **{**PLAIN, "health": 60, "max_health": 60})
        return fight


class Damage(Weapons):
    def test_b80_what_a_weapon_is_made_for_counts_double(self) -> None:
        for weapon, job, might in (
            ("AXE_HAMMER", "SHIELD", 10 * 2),
            ("SWORD_ZANBATO", "PALADIN", 0),
            ("SWORD_RAPIER", "SHIELD", 7 * 3),
        ):
            with self.subTest(weapon):
                fight = self.use(weapon)
                plain = self.damage(fight) - 5 + 2
                other = self.use(weapon)
                self.job(other, "rival", job)
                self.assertEqual(self.damage(other), 5 - 2 + (might or 2 * plain))

    def test_b80_luna_ignores_resistance(self) -> None:
        self.assertEqual(self.damage(self.use("DARK_LUNA", rival={"resistance": 9})), 5 + 8)

    def test_headstone_grows_with_everyone_who_fell(self) -> None:
        fight = self.use("HEADSTONE")
        before = self.damage(fight)
        for fallen, more in ((1, 2), (3, 6)):
            fight = self.use("HEADSTONE")
            fight.write(fight.place("gArms") + 0, bytes([fallen << 4]))
            self.assertEqual(self.damage(fight), before + more)

    def test_everyone_who_falls_is_counted(self) -> None:
        fight = self.use("HEADSTONE", rival={"health": 1})
        self.attack(fight, "hit")
        self.assertEqual(fight.read(fight.place("gArms"), 1)[0] >> 4 & 3, 1)

    def test_a_guard_weapon_adds_defense_in_hand(self) -> None:
        plain = self.use("SWORD_STEEL").aim("kesh", (3, 7), "rival")[1].damage
        self.assertEqual(self.use("GUARD_SWORD").aim("kesh", (3, 7), "rival")[1].damage, plain - 2)

    def test_plain_tomes_hit_as_hard_as_steel(self) -> None:
        steel = self.damage(self.use("SWORD_STEEL", rival={"defense": 0}))
        self.assertEqual(self.damage(self.use("ANIMA_FIRE")), steel)


class Blood(Weapons):
    def test_a_devil_weapon_costs_3_a_swing(self) -> None:
        for dice in ("hit", "miss"):
            with self.subTest(dice):
                fight = self.use("DEVIL_SWORD", kesh={"health": 20})
                self.attack(fight, dice, "miss")
                self.assertEqual(fight.unit("kesh").health, 20 - DEVIL)

    def test_a_devil_weapon_never_takes_the_last_point(self) -> None:
        fight = self.use("DEVIL_SWORD", kesh={"health": 5, "speed": 20})
        self.attack(fight, "hit", "miss", "hit")
        self.assertEqual(fight.unit("kesh").health, 1)

    def test_draining_heals_for_half(self) -> None:
        for weapon, scene in (("DARK_NOSFERATU", False), ("SWORD_RUNESWORD", False), ("DARK_NOSFERATU", True)):
            with self.subTest(weapon, scene=scene):
                fight = self.use(weapon, kesh={"health": 10})
                if scene:
                    fight.write(symbol("gPlaySt") + 0x42, b"\0")
                    for who, job, kind in (("kesh", "HEXER", 7), ("rival", "BLADE", 0)):  # who have pictures for it
                        self.job(fight, who, job)
                        fight.write(fight.unit_address(who) + RANKS, bytes(181 * (k == kind) for k in range(8)))
                fight.aim("kesh", (3, 7), "rival")
                fight.dice("hit", "miss")
                fight.press("A", 100)
                self.assertEqual(fight.find_proc("gProc_ekrBattle") != 0, scene)
                fight.settle()
                damage = self.lost(fight, "rival")
                self.assertGreater(damage, 0)
                self.assertEqual(fight.unit("kesh").health, 10 + (damage + 1) // 2)


class ShowOffs(Weapons):
    def test_one_more_roar_for_a_kill_once_a_turn(self) -> None:
        fight = self.use("PEACOCK_SWORD", rival={"health": 1})
        self.attack(fight, "hit")
        self.assertEqual(self.roar(fight), 3 + 2)

    def test_but_only_once_a_turn(self) -> None:
        fight = self.use("PEACOCK_SWORD", rival={"health": 1})
        fight.write(fight.place("gArms"), b"\1")
        self.attack(fight, "hit")
        self.assertEqual(self.roar(fight), 3 + 1)

    def test_and_nothing_for_one_that_was_paid(self) -> None:
        fight = self.use("PEACOCK_SWORD", rival={"health": 1})
        fight.set_state("rival", "offBalance")
        fight.walk("kesh", 3, 7)
        fight.choose("Sure crit")
        fight.press("A", 30)
        fight.strike("sure")
        self.assertEqual(self.roar(fight), 3 - 3 + 1)


class Troubles(Weapons):
    def test_b51_what_each_leaves(self) -> None:
        for weapon, trouble in (
            ("RUST", 4),
            ("WEIGHTED_NET", 0),
            ("MATADOR", 6),
            ("SALT_LANCE", 5),
            ("FLASH", 5),
            ("TORCH_AXE", 1),
            ("FROSTBITE", 2),
        ):
            with self.subTest(weapon):
                fight = self.use(weapon)
                self.attack(fight, "hit", "miss")
                self.assertTrue(self.troubled(fight, trouble))
        fight = self.use("FIRE_ARROWS")
        fight.attack("kesh", (3, 6), "rival", "hit")
        self.assertTrue(self.troubled(fight, 1))

    def troubled(self, fight: Fight, trouble: int) -> bool:
        if trouble == 0:
            return fight.state("rival", "held") != 0
        at = fight._fighter("rival") + 10
        bits = int.from_bytes(fight.read(at, 2), "little")
        return bits >> (trouble - 1) * 2 & 3 != 0

    def test_a_horse_killer_halves_the_next_walk(self) -> None:
        """The rival could reach Wick, and now can't."""
        reached = []
        for weapon in ("SWORD_STEEL", "SWORD_ZANBATO"):
            fight = self.use(weapon, rival={"max_health": 60, "health": 60})
            self.attack(fight, "hit", "miss")
            fight.remove("kesh")
            before = fight.unit("rival").at
            fight.pass_turn("miss")
            after = fight.unit("rival").at
            reached.append(abs(after[0] - before[0]) + abs(after[1] - before[1]))
        self.assertGreater(reached[0], reached[1])
        self.assertGreater(reached[1], 0)
        fight.pass_turn("miss")
        after, before = fight.unit("rival").at, after
        self.assertGreater(abs(after[0] - before[0]) + abs(after[1] - before[1]), reached[1], "only for one turn")


class KnockedLoose(Weapons):
    def nidhogg(self, theirs: int | str = "SWORD_STEEL", uses: int = 30) -> Fight:
        weapon = item(theirs) if isinstance(theirs, str) else theirs
        fight = self.duel(item("BOW_NIDHOGG"), weapon, rival={"health": 60, "max_health": 60})
        fight.write(fight.unit_address("rival") + FIRST_IN_HAND + 1, bytes([uses]))
        fight.attack("kesh", (3, 6), "rival", "hit", "miss")
        return fight

    def test_b90_the_weapon_lies_on_the_sand(self) -> None:
        fight = self.nidhogg("SWORD_STEEL", 9)
        self.assertEqual(fight.state("rival", "disarmed"), 1)
        ((kind, uses, (x, y)),) = self.sand(fight)
        self.assertEqual((kind, uses), (item("SWORD_STEEL"), 9))
        self.assertEqual(abs(x - 4) + abs(y - 7), 1)

    def test_iron_has_at_most_ten_uses_left(self) -> None:
        self.assertEqual(self.sand(self.nidhogg(SWORD_IRON))[0][1], 10)

    def test_b90_and_does_not_fall_a_second_time(self) -> None:
        fight = self.pair("BOW_NIDHOGG")
        fight.attack("kesh", (3, 6), "rival", "hit", "miss")
        before = self.sand(fight)
        self.assertEqual(len(before), 1)
        fight.set("rival", health=1)
        fight.attack("orsa", (4, 8), "rival", "hit")
        self.assertEqual(self.sand(fight), before)

    def test_b90_a_mage_can_not_cast_either(self) -> None:
        fight = self.nidhogg("ANIMA_FIRE")
        fight.pass_turn("hit", "hit")
        self.assertEqual(self.lost(fight, "kesh"), 0)

    def test_they_pick_it_up_again(self) -> None:
        fight = self.nidhogg("BOW_STEEL")
        fight.stand("kesh", (1, 1))
        fight.pass_turn("miss")
        self.assertEqual(fight.state("rival", "disarmed"), 0)
        self.assertEqual(self.sand(fight), [])
        self.assertEqual([i for i, _ in fight.unit("rival").items], [item("BOW_STEEL")])

    def test_b28_they_leave_what_ours_dropped(self) -> None:
        """It comes back to the team after the bout."""
        fight = self.nidhogg("BOW_STEEL")
        fight.write(fight.place("gSand") + 5, b"\1")  # the noble's
        fight.stand("kesh", (1, 1))
        fight.pass_turn("miss")
        self.assertEqual(fight.state("rival", "disarmed"), 1)
        self.assertEqual(len(self.sand(fight)), 1)

    def test_b96_a_relic_stays_in_their_hand(self) -> None:
        fight = self.nidhogg("AXE_GARM")
        self.assertEqual((fight.state("rival", "disarmed"), self.sand(fight)), (0, []))
        self.assertEqual([i for i, _ in fight.unit("rival").items], [item("AXE_GARM")])

    def test_a_captain_holds_on(self) -> None:
        fight = self.use("BOW_NIDHOGG", rival={"health": 60, "max_health": 60})
        fight.is_captain("rival", True)
        fight.attack("kesh", (3, 6), "rival", "hit")
        self.assertEqual((fight.state("rival", "disarmed"), self.sand(fight)), (0, []))
