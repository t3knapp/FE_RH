"""What outlives a run, in the save memory: two copies, so that switching off while it saves never clears it."""

import struct
import unittest

from saving import COPIES, HEAD, add_up, in_save

from game import TITLE, Game


def first_version(runs: int) -> bytes:
    """A record as versions up to 0.4 left it"""
    record = struct.pack("<4I", runs, 0, 0, 0)
    return b"REC1" + struct.pack("<II", len(record), add_up(record, len(record))) + record


class NewSave(Game):
    record = None


class TwoCopies(unittest.TestCase):
    def setUp(self) -> None:
        self.game = NewSave()
        self.addCleanup(self.game.close)
        self.game.wait(TITLE)

    def begin(self) -> int:
        """Starts another fight, and says how many the record has counted"""
        self.game.new_run("empty")
        return self.game.u32(self.game.place("gRecord"))

    def turn(self, copy: int) -> int:
        return self.game.u32(COPIES[copy] + 8)

    def test_b36_it_counts_on_after_switching_off(self) -> None:
        for runs in (1, 2, 3):
            self.assertEqual(self.begin(), runs)
            self.game.power_cycle()

    def test_b36_each_save_goes_over_the_older_copy(self) -> None:
        self.begin()
        self.game.power_cycle()
        self.begin()
        self.assertEqual({self.turn(0), self.turn(1)}, {1, 2})
        self.game.power_cycle()
        self.begin()
        self.assertEqual({self.turn(0), self.turn(1)}, {2, 3})

    def test_b36_power_lost_while_saving_leaves_the_save_before(self) -> None:
        """Whatever part of the newest copy was written, its head, its middle or its end"""
        for spot in (0, 4, 8, 12, HEAD, HEAD + 30):
            with self.subTest(spot):
                game = NewSave()
                self.addCleanup(game.close)
                game.wait(TITLE)
                for _ in range(3):
                    game.new_run("empty")
                    game.power_cycle()
                newest = max(COPIES, key=lambda at: game.u32(at + 8))
                game.write(newest + spot, bytes([game.read(newest + spot, 1)[0] ^ 0xFF]))
                game.new_run("empty")
                self.assertEqual(game.u32(game.place("gRecord")), 3, "two runs were left, and this is the next")

    def test_b42_a_record_of_the_first_versions_is_kept(self) -> None:
        self.game.write(COPIES[0], first_version(41))
        self.assertEqual(self.begin(), 42)
        self.game.power_cycle()
        self.assertEqual(self.begin(), 43)

    def test_b42_a_shorter_record_is_read_with_zeros_behind_it(self) -> None:
        record = struct.pack("<4I", 7, 0, 0, 0)
        self.game.write(COPIES[1], in_save(record, turn=5))
        self.assertEqual(self.begin(), 8)
        self.assertEqual(self.game.read(self.game.place("gRecord") + 16, 44), bytes(44))

    def test_b42_a_longer_record_gives_what_this_version_knows(self) -> None:
        record = struct.pack("<I", 9).ljust(900, b"\0") + b"\7" * 100
        self.game.write(COPIES[0], in_save(record, turn=5))
        self.assertEqual(self.begin(), 10)


if __name__ == "__main__":
    unittest.main()
