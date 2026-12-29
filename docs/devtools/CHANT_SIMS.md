# Chants in the simulator

What each Chant from [CHANTS.md](../arena/CHANTS.md) is worth. From `python3 chants.py` in `devtools/fightsim`.

## How it is judged, written before the results

- **Control:** the same fights without the Chant: same team, rivals, tiles, dice and computer player.
- **What varies:** one Chant at a time. Random teams, and teams built to want it. Fights 3, 6 and 9 of a run.
- **Rivals** are set so each kind of team wins about 65% without a Chant. That leaves room to do better or worse, and is harder than a real run.
- **The computer** thinks one turn ahead, and pays roar only if that looks better after the rivals' reply.
- **What balanced means:** a Chant should be worth owning without deciding fights alone. Over all three stages, for a team that wants it: under 3 points more wins and no fewer deaths is weak, 3 to 10 points is healthy, and over 15 is too strong. A change smaller than its margin counts as no change.
- **What it can't show:** whether a Chant is fun, how good a clever person would be with it, and what two Chants do together.
