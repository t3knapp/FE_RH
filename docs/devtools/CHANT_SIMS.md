# Chants in the simulator

What each Chant from [CHANTS.md](../arena/CHANTS.md) is worth. From `python3 chants.py` in `devtools/fightsim`.

## How it is judged, written before the results

- **Control:** the same fights without the Chant: same team, rivals, tiles, dice and computer player.
- **What varies:** one Chant at a time. Random teams, and teams built to want it. Fights 3, 6 and 9 of a run.
- **Rivals** are set so each kind of team wins about 65% without a Chant. That leaves room to do better or worse, and is harder than a real run.
- **The computer** thinks one turn ahead, and pays roar only if that looks better after the rivals' reply.
- **What balanced means:** a Chant should be worth owning without deciding fights alone. Over all three stages, for a team that wants it: under 3 points more wins and no fewer deaths is weak, 3 to 10 points is healthy, and over 15 is too strong. A change smaller than its margin counts as no change.
- **What it can't show:** whether a Chant is fun, how good a clever person would be with it, and what two Chants do together.

## Results, single fights

2026-12-29. 300 fights at each of three stages, with and without, so 900 pairs a row. Lost for good is teammates per fight. Used is how often a fight the Chant was bought or paid. "Pair" and "alone" are a Warlord with one helper or none.

| Chant | Team | Wins | Lost for good | Roar left | Used | Verdict |
|---|---|---|---|---|---|---|
| **Underdogs** | anyone | +5 ±3 | -0.39 | +0.8 | 1.1 | healthy |
| | pair | +5 ±2 | -0.23 | +1.1 | 1.7 | |
| **Shields Up** | anyone | +4 ±2 | -0.05 | 0 | 0.5 | healthy |
| **Scars** | anyone | +4 ±2 | -0.27 | +1.0 | 1.4 | healthy |
| | berserkers | +4 ±2 | -0.19 | +1.0 | 1.2 | |
| **Trap Gallery** | anyone | +1 ±2 | -0.07 | +0.2 | 0.5 | only for trappers |
| | trappers | +4 ±2 | -0.22 | +1.2 | 1.9 | healthy |
| **Loyal Crowd** | anyone | +2 ±3 | -0.40 | +0.1 | 0.5 | healthy, for the lives it saves |
| **Headliner** | anyone | -1 ±2 | 0 | +0.1 | 0.5 | only for a Warlord |
| | pair | +2 ±2 | -0.03 | +0.2 | 0.9 | weak |
| **Boo** | anyone | 0 ±1 | -0.01 | -0.2 | 0.2 | rarely bought |
| | alone | +2 ±1 | -0.01 | -0.2 | 0.1 | rarely bought |
| **Stagehands** | anyone | 0 ±1 | -0.01 | 0 | 0.1 | rarely bought |
| | tricksters | +1 ±1 | -0.02 | +0.2 | 0.2 | rarely bought |
| **Showstopper** | anyone | +1 ±1 | 0 | -0.1 | 0.1 | rarely bought |
| | heavy hitters | +1 ±1 | -0.01 | -0.1 | 0.2 | rarely bought |
| **Switch** | anyone | +1 ±1 | 0 | 0 | 0.1 | not graded |
| | tanks with archers | +1 ±1 | -0.02 | 0 | 0.1 | not graded |
| **Season Tickets** | anyone | -5 ±2 | -0.02 | +0.8 | - | a cost, paid back in coins, see below |
| **Arm Me** | | | | | | not modelled: its items don't exist yet |

- **How close the rivals came to the target:** without a Chant, random teams won 65%, and the built teams 62% to 77%.
- **Nothing is too strong.** The worry about Headliner didn't come true: 2 points for a Warlord with one helper.
- **Earning roar beats cheaper things to buy.** Underdogs, Scars and Trap Gallery work without you doing anything, and the extra roar saves people.
- **Rarely bought isn't proof of weak.** The computer values roar highly and buys Boo, Stagehands and Showstopper once in five to twelve fights. A person might use them better.
- **Switch isn't graded.** It is only tried after everyone has gone, never in the middle of a turn, where a person would use it.

## Results, whole runs

200 runs a row, owning the Chant from fight 3 on, for free. Control: the same seeds, starting teams and rivals without it.

| Chant | Finishes | Change | Teammates lost a run |
|---|---|---|---|
| None | 51% | | 2.1 |
| **Shields Up** | 60% | +8 ±6 | -0.1 ±0.2 |
| **Trap Gallery** | 55% | +4 ±4 | -0.2 ±0.1 |
| **Loyal Crowd** | 54% | +2 ±7 | -0.7 ±0.2 |
| **Underdogs** | 54% | +2 ±7 | -0.4 ±0.2 |
| **Scars** | 47% | -4 ±7 | -0.3 ±0.2 |

- **Shields Up is the only one that clearly helps finish runs.** The other changes are no bigger than their margins.
- **Loyal Crowd, Underdogs, Scars and Trap Gallery save people.** Fewer teammates die, but the noble's survival decides a run.
- **Season Tickets can't be judged yet.** With the stand-in shop it finishes 54% against 62% (-8 ±7) and ends with 65 coins against 31. That shop stops at four sets of gear, so most of the extra coins probably buy nothing. It needs the real shop.
