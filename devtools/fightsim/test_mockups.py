"""Plays the same fights in the playable mockups' own code and checks they end the same. Needs node."""

import json
import pathlib
import random
import shutil
import subprocess
import unittest

import fight
import tricks
from encore import Encore

REPLAY = pathlib.Path(__file__).parent / "mockups" / "replay.js"


def replay(jobs):
    done = subprocess.run(["node", str(REPLAY)], input=json.dumps(jobs), capture_output=True, text=True, check=True)
    return json.loads(done.stdout)


class Dice:
    def __init__(self, rolls):
        self.random = iter(rolls).__next__


class Recorder(tricks.State):
    """Notes everything your side does, so the mockup can do the same."""

    def act(s, i, k, to=None):
        on_unit = isinstance(to, tricks.Unit)
        s.log.append([i, s.units[i].pos, k, on_unit, s.units.index(to) if on_unit else to])
        super().act(i, k, to)


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class SameAsTheMockups(unittest.TestCase):
    def test_encore(self):
        jobs, ours = [], []
        for seed in range(300):
            units, r = fight.random_matchup(seed), random.Random(seed)
            dice = [r.random() for _ in range(400)]
            for encore in (False, True):
                f = fight.Fight(units, Encore() if encore else fight.Mechanic(), 0)
                f.rnd = Dice(dice)
                q = f.play()
                ours.append([q["win"], q["lost"], q["saved"], q["turns"], q["roar"]])
                jobs.append({"set": "encore", "units": units, "dice": dice, "encore": encore})
        self.assertEqual(replay(jobs), ours)

    def test_dirty_tricks(self):
        """Random play, comparing the whole board after every turn."""
        jobs, ours = [], []
        for seed in range(300):
            r = random.Random(seed)
            team = ("bruiser", "trapper", ("enchanter", "trapper")[seed % 2], "hexer")
            s = Recorder(tricks.matchup(seed, team, 1 + 0.4 * (seed % 3)), tricks.Rules())
            units = [[u.role, u.hp, u.power, u.move, u.pos, u.foe] for u in s.units]
            turns, boards = [], []
            while not s.over() and s.turn < 12:
                s.log = []
                mine = [i for i, u in enumerate(s.units) if u.hp > 0 and not u.foe]
                roads = sorted({p for f in s.live(True) for p in tricks.road(s, f)[0][1:]})
                for i in r.sample(mine, len(mine)):
                    if s.live(True):
                        tricks._do(s, i, tricks._choice(s, i, r, roads))
                if not s.over():
                    tricks.rivals(s)
                turns.append(s.log)
                boards.append([
                    s.roar, s.turn, s.lost, sorted([t[0], t[1], t[2] or ""] for t in s.traps),
                    [[u.hp, u.pos if u.hp > 0 else -1, u.left, u.ench or "", sorted(u.tr), 0 if u.foe else u.glory] for u in s.units],
                ])
            jobs.append({"set": "tricks", "units": units, "turns": turns})
            ours.append(boards)
        self.assertEqual(replay(jobs), ours)


if __name__ == "__main__":
    unittest.main()
