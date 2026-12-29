# Past Lives in the simulator

What each past is worth on its own, on today's classes and roar rules. From `python3 lives.py` in `devtools/fightsim`.

## How it is judged, written before the results

- **Control:** the same fights with nobody sharing a past: same team, rivals, tiles, dice and computer player.
- **What varies:** one past at a time, with two or three sharing it. Random teams, and a team built for that past. Fights 3, 6 and 9 of a run.
- **Rivals** are set so each kind of team wins about 65% without a past.
- **Scholar** gives levels, not fight power, so it is played over whole runs, on the same seeds and rivals. Its controls are no past, and as many extra levels given to anyone. Duelist, Brawler and Priest are played over whole runs too, so the two kinds of test can be compared.
- **What balanced means:** with three sharing, each past is within 5 points of the middle past, on the team built for it. More than 5 above is too strong, more than 5 below is too weak. Two sharing should help less than three.
- **What it can't show:** whether matching three people is worth passing up better fighters, what two pasts do together, Performer at three (demands aren't simulated), and how it feels.
