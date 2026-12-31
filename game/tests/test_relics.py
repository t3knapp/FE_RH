"""The famous weapons and their rules, in the real game: B96 and docs/arena/RELICS.md."""

from fighting import Fight
from random_circuits import MATE, MATES, Journey
from resting import item, wait_page
from test_weapons import Weapons
from test_whole_circuit import Joined2

FLOOR, DEAD = 2, 1 << 2
STURDY = {"health": 60, "max_health": 60}


class Relics(Weapons):
    def test_b96_they_never_break(self) -> None:
        fight = self.use("AXE_GARM", rival=STURDY)
        fight.write(fight.unit_address("kesh") + 31, b"\1")
        self.attack(fight, "hit", "miss")
        self.assertEqual(fight.unit("kesh").items[0][0], item("AXE_GARM"))

    def test_garm_only_makes_them_better(self) -> None:
        ours, theirs = self.use("AXE_GARM", "SWORD_STEEL").aim("kesh", (3, 7), "rival")
        self.assertEqual((ours.damage, theirs.damage), (5 + 15 - 2, 5 + 8 - 2 - 1))


class Siegmund(Weapons):
    def test_alone_they_hit_back_every_time(self) -> None:
        fight = self.use("LANCE_SIEGMUND", "BOW_STEEL", rival=STURDY, kesh=STURDY)
        fight.stand("kesh", (2, 7))
        fight.pass_turn("hit", "hit")
        self.assertGreater(self.lost(fight, "kesh"), 0)
        self.assertGreater(self.lost(fight, "rival"), 0, "from two tiles away as well")

    def test_with_a_teammate_beside_them_it_is_a_plain_lance(self) -> None:
        fight = self.use("LANCE_SIEGMUND", "BOW_STEEL", rival=STURDY, kesh=STURDY)
        fight.stand("kesh", (2, 7))
        fight.stand("wick", (1, 6))
        fight.set("wick", health=1, defense=40)
        fight.pass_turn("hit", "hit")
        self.assertEqual(self.lost(fight, "rival"), 0)


class Audhulma(Weapons):
    def test_the_first_critical_costs_them_a_turn(self) -> None:
        fight = self.use("SWORD_AUDHULMA", rival=STURDY)
        self.attack(fight, "crit", "miss")
        fight.pass_turn("hit")
        self.assertEqual((fight.unit("rival").at, self.lost(fight, "kesh")), ((4, 7), 0))
        fight.pass_turn("hit")
        self.assertGreater(self.lost(fight, "kesh"), 0, "only one turn")

    def test_a_plain_hit_freezes_nobody(self) -> None:
        fight = self.use("SWORD_AUDHULMA", rival=STURDY)
        self.attack(fight, "hit", "miss")
        fight.pass_turn("hit")
        self.assertGreater(self.lost(fight, "kesh"), 0)

    def test_a_captain_still_attacks(self) -> None:
        fight = self.use("SWORD_AUDHULMA", rival=STURDY)
        fight.is_captain("rival", True)
        self.attack(fight, "crit", "miss")
        fight.pass_turn("hit")
        self.assertGreater(self.lost(fight, "kesh"), 0)


class Gleipnir(Weapons):
    def test_what_hurts_one_hurts_the_other_half_as_much(self) -> None:
        fight = self.pair("DARK_GLEIPNIR")
        self.attack(fight, "hit", "miss")
        self.assertEqual(self.lost(fight, "rival_blade"), 0, "the hit that ties them only hurts one")
        before = self.lost(fight, "rival")
        fight.attack("orsa", (4, 8), "rival", "hit", "miss")
        dealt = self.lost(fight, "rival") - before
        self.assertGreater(dealt, 0)
        self.assertEqual(self.lost(fight, "rival_blade"), (dealt + 1) // 2)


class Ivaldi(Weapons):
    def all_in(self, *dice: str, speed: int = 5) -> Fight:
        fight = self.use("LIGHT_IVALDI", rival=STURDY, kesh={"speed": speed})
        fight.write(fight.place("gCrowd"), b"\5")
        fight.walk("kesh", 3, 7)
        fight.choose("All roar")
        fight.press("A", 30)
        self.forecast = fight.forecast()[0].damage
        fight.screenshot("relic_all_roar_forecast")
        fight.strike(*dice)
        return fight

    def test_all_the_roar_for_damage(self) -> None:
        plain = self.damage(self.use("LIGHT_IVALDI", rival=STURDY))
        fight = self.all_in("hit", "miss")
        self.assertEqual(self.forecast, plain + 15)
        self.assertEqual((self.lost(fight, "rival"), self.roar(fight)), (plain + 15, 0))
        fight.write(fight.place("gCrowd"), b"\5")
        fight.pass_turn("miss")
        fight.walk("kesh", *fight.unit("kesh").at)
        self.assertNotIn("All roar", fight.menu(), "once a fight")

    def test_a_miss_costs_nothing(self) -> None:
        self.assertEqual(self.roar(self.all_in("miss", "miss")), 5)

    def test_a_second_strike_never_takes_the_roar(self) -> None:
        plain = self.damage(self.use("LIGHT_IVALDI", rival=STURDY))
        fight = self.all_in("miss", "miss", "hit", speed=15)
        self.assertEqual((self.lost(fight, "rival"), self.roar(fight)), (plain, 5))
        fight = self.all_in("hit", "miss", "hit", speed=15)
        self.assertEqual((self.lost(fight, "rival"), self.roar(fight)), (plain + 15 + plain, 0))


class Excalibur(Weapons):
    def carry_wick(self, gone: bool) -> Fight:
        fight = self.use("ANIMA_EXCALIBUR", rival=STURDY)
        fight.stand("wick", (2, 6))
        if gone:
            fight.act("wick", (2, 6), "Wait")
        fight.aim("kesh", (3, 7), "rival")
        fight.dice("hit", "miss")
        fight.press("A", 30)
        for _ in range(200):
            if fight.find_proc("gProcScr_TargetSelection") and fight.message == "WIND_WHO":
                break
            fight.wait(5)
        else:
            self.fail("nobody asked whom the wind carries")
        fight.wait(10)
        fight.screenshot("relic_wind")
        return fight

    def test_a_teammate_who_has_gone_walks_again(self) -> None:
        fight = self.carry_wick(gone=True)
        fight.press("A", 40)
        fight.point(2, 4)
        fight.press("A", 60)
        self.assertEqual(fight.menu(), ["Wait"])
        fight.choose("Wait")
        fight.settle()
        self.assertEqual(fight.unit("wick").at, (2, 4))
        self.assertTrue(fight.unit("wick").state & 2, "and is done")
        self.assertTrue(fight.unit("kesh").state & 2)

    def test_one_who_has_not_gone_keeps_their_turn(self) -> None:
        fight = self.carry_wick(gone=False)
        fight.press("A", 40)
        fight.point(2, 5)
        fight.press("A", 60)
        fight.choose("Wait")
        fight.settle()
        self.assertFalse(fight.unit("wick").state & 0x42)
        fight.act("wick", (2, 4), "Wait")
        self.assertEqual(fight.unit("wick").at, (2, 4))

    def test_the_wind_can_be_let_go(self) -> None:
        fight = self.carry_wick(gone=True)
        fight.press("B", 40)
        fight.settle()
        self.assertEqual(fight.unit("wick").at, (2, 6))


class Latona(Weapons):
    def test_it_heals_whoever_you_pick_like_mend(self) -> None:
        fight = self.use("STAFF_LATONA", rival=STURDY)
        fight.stand("wick", (2, 6))
        fight.stand("orsa", (1, 7))
        for who in ("wick", "orsa"):
            fight.set(who, max_health=50, health=5)
        fight.walk("kesh", 2, 7)
        fight.choose("Staff")
        fight.press("A", 40)
        fight.press("A", 40)
        fight.settle()
        self.assertEqual(sorted(fight.unit(w).health for w in ("wick", "orsa")), [5, 5 + 20 + 5])


class LatonaSaves(Joined2):
    def fall(self, game: Journey, who: str, roar: int = 0) -> bool:
        """Someone's health is gone, with so little roar. TRUE if they live."""
        game.write(game.place("gCrowd"), bytes([roar]))
        game.set(who, health=0)
        game.call("Fighter_Falls", game.unit_address(who), game.unit_address("captain"), FLOOR)
        game.wait(120)
        return not game.u32(game.unit_address(who) + 12) & DEAD

    def with_staff(self, who: str) -> Journey:
        game = self.begin(step="READY")
        game.wait_for_turn()
        game.animations_off()
        game.write(game.unit_address(who) + 30, bytes([item("STAFF_LATONA"), 0xFF]))
        return game

    def test_whoever_the_crowd_lets_down_is_up_again_in_full_health(self) -> None:
        game = self.with_staff("lord")
        self.assertTrue(self.fall(game, "kesh"))
        self.win()
        wait_page(game, "Growing")
        kesh = game.unit("kesh")
        self.assertEqual(kesh.health, kesh.max_health)
        hurt = [game.read(game.place("gRun") + MATES + i * MATE, 1)[0] for i in range(3)]
        self.assertEqual(hurt, [0, 0, 0])

    def test_only_once_a_circuit(self) -> None:
        game = self.with_staff("lord")
        self.assertTrue(self.fall(game, "kesh"))
        self.assertFalse(self.fall(game, "orsa"))

    def test_not_whoever_holds_it(self) -> None:
        self.assertFalse(self.fall(self.with_staff("kesh"), "kesh"))

    def test_it_is_not_used_up_when_the_crowd_spares_them(self) -> None:
        game = self.with_staff("lord")
        self.assertTrue(self.fall(game, "kesh", roar=5))
        self.assertTrue(self.fall(game, "orsa"))


class Restore(Weapons):
    def test_a_mender_with_restore_ends_a_trouble(self) -> None:
        fight = self.use("STAFF_RESTORE", rival=STURDY)
        fight.stand("wick", (2, 6))
        fight.set_state("wick", "held", 2)
        fight.walk("kesh", 2, 7)
        fight.choose("Staff")
        fight.press("A", 40)
        fight.press("A", 40)
        fight.settle()
        self.assertEqual(fight.state("wick", "held"), 0)
