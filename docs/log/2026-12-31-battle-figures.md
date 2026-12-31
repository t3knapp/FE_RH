# 2026-12-31: figures in battle

Step 3 of three from the plan for the looks: faces, then figures on the map, then in battle.

## What happened

- Trappers, Surgeons, Hexers and Enchanters fight in figures of their own, blue on our side and red on the rivals' (B130).
- Someone of ours with a second class fights in the picked figure of their first class. Rivals keep the original's (B131).
- Seven figures were picked where the original draws only a man or only a woman. Both sides wear them from the start, on the map too.
- `game/tools/animations.py` turns the artists' files into the game's format. The first build with them takes about a minute, later ones reuse the result.
- The tests play fights with every look and every kind of weapon, near and far: a hit, a miss, a critical, being hit, a staff, and without a weapon (B133). Another compares every picture in the game with what the artist drew.

## Worth knowing

- The original fetches an archer's and a sniper's colors by class, not by figure. Without `Look_PoseColors` the picked Sniper wore the wrong ones.
- An artist may have drawn the red side. The color pairs in `tables/looks.toml` work both ways.

- One artist's file says "stop" before "their turn now", and a Wyvern Lord who threw a lance froze the game. The build puts the stop last.
- Three older tests looked at the wrong moment, since fights now take a few frames more or less: `test_charms`, `test_crowd_show` and `test_join5`. They watch better now, and check the same.

## What is next

- The gold look for the one legend, which has its own piece.

## Joined with the gold legends

- Every figure a legend can have in battle was looked at, a man and a woman, before and after the second class. All picked ones turned gold as they were.
- Three worn before the second class did not: Sage and Bishop as a woman, Valkyrie as a man. They have rows in `legend_colors.c` now, and a test goes through all of them.
- The test of the Necromancer's cloak now uses a legend without a second class, since only the original's figure has that cloak. The decision was made to change it.
