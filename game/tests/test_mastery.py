"""Practice with weapons, in the real game: B95. The sizes are in docs/arena/TEAM.md."""

import unittest
from typing import Any

from building import AXE_STEEL, BOW_STEEL, FIRE, LANCE_STEEL, SWORD_STEEL, BuildTest

from game import constant, symbol


class Steps(BuildTest):
    def gains(self, kind: str, weapon: int, fights: int, **changes: Any) -> tuple[int, int, int]:
        fight = self.duel(weapon, **changes)
        return self.difference(fight, lambda: fight.practice("kesh", kind, fights))

    def test_b95_nothing_before_three_fights(self) -> None:
        self.assertEqual(self.gains("SWORD", SWORD_STEEL, 2), (0, 0, 0))

    def test_b95_two_more_damage_after_three(self) -> None:
        for kind, weapon in (("SWORD", SWORD_STEEL), ("LANCE", LANCE_STEEL), ("AXE", AXE_STEEL), ("MAGIC", FIRE)):
            with self.subTest(kind):
                self.assertEqual(self.gains(kind, weapon, 3), (2, 0, 0))

    def test_b95_a_perk_after_six(self) -> None:
        self.assertEqual(self.gains("SWORD", SWORD_STEEL, 6), (2, 0, 10))
        aim = {"kesh": {"skill": 0}, "rival": {"speed": 9}}  # or the axe can't miss as it is
        self.assertEqual(self.gains("AXE", AXE_STEEL, 6, **aim), (2, 10, 0))
        self.assertEqual(self.gains("MAGIC", FIRE, 6), (2, 0, 0))

    def test_b95_only_for_that_kind(self) -> None:
        self.assertEqual(self.gains("AXE", SWORD_STEEL, 6), (0, 0, 0))

    def test_b95_a_bow_finds_gaps_in_armor(self) -> None:
        for armor, gain in ((2, 4), (9, 5)):
            with self.subTest(armor):
                fight = self.duel(BOW_STEEL, rival={"defense": armor})
                before = fight.aim("kesh", (2, 7), "rival")[0].damage
                for _ in range(4):
                    fight.press("B", 30)
                fight.practice("kesh", "BOW", 6)
                self.assertEqual(fight.aim("kesh", (2, 7), "rival")[0].damage - before, gain)

    def test_b95_a_lance_runs_through_two(self) -> None:
        for dice, fights, hurt in (("hit", 6, 1), ("miss", 6, 0), ("hit", 5, 0)):
            with self.subTest(f"{dice} after {fights}"):
                fight = self.duel(LANCE_STEEL, more=("rival_blade",))
                fight.stand("rival_blade", (5, 7))
                fight.plain("rival_blade", SWORD_STEEL)
                fight.practice("kesh", "LANCE", fights)
                damage = fight.aim("kesh", (3, 7), "rival")[0].damage
                fight.strike(dice, "miss")
                self.assertEqual(fight.health("rival"), 40 - damage * (dice == "hit"))
                self.assertEqual(40 - fight.health("rival_blade"), (damage - 2 + 1) * hurt)  # better with it than sword


class Learning(BuildTest):
    def test_b95_a_won_bout_counts_for_what_they_attacked_with(self) -> None:
        fight = self.run_bout()
        fight.carry("kesh", AXE_STEEL)
        fight.practice("kesh", "AXE", 2)
        self.win(fight)
        self.assertEqual(fight.practiced("kesh"), {"AXE": 3})
        self.assertEqual(fight.practiced("orsa"), {}, "Orsa never attacked")

    def test_b95_the_weapon_of_a_new_class_starts_with_two(self) -> None:
        fight = self.duel()
        kesh = fight.unit_address("kesh")
        fight.practice("kesh", "SWORD", 5)
        blade = fight.u32(kesh + 4)
        jobs = symbol("gClassData")
        fight.write(kesh + 4, (jobs + (constant("JOB_HERO") - 1) * 84).to_bytes(4, "little"))
        fight.write(kesh + 0x28, bytes([181, 0, 181, 0, 0, 0, 0, 0]))
        fight.call("Mastery_ClassChanged", kesh, blade)
        self.assertEqual(fight.practiced("kesh"), {"SWORD": 5, "AXE": 2})


if __name__ == "__main__":
    unittest.main()
