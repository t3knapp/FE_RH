# 2026-12-31: figures in battle

Step 3 of three from the plan for the looks: faces, then figures on the map, then in battle.

## What happened

- Trappers, Surgeons, Hexers and Enchanters fight in figures of their own, blue on our side and red on the rivals' (B130).
- Someone of ours with a second class fights in the picked figure of their first class. Rivals keep the original's (B131).
- Seven figures were picked where the original draws only a man or only a woman. Both sides wear them from the start, on the map too.
- `game/tools/animations.py` turns the artists' files into the game's format. The first build with them takes about a minute, later ones reuse the result.
- The tests play a fight with every look and every weapon: a hit, a miss, a critical, being hit, and without a weapon (B133). Another compares every picture in the game with what the artist drew.

## Worth knowing

- The original fetches an archer's and a sniper's colors by class, not by figure. Without `Look_PoseColors` the picked Sniper wore the wrong ones.
- An artist may have drawn the red side. The color pairs in `tables/looks.toml` work both ways.

## What is next

- The gold look for the one legend, which has its own piece.
