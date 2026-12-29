# Past Lives in the simulator

What each past is worth on its own, on today's classes and roar rules. From `python3 lives.py` in `devtools/fightsim`.

## How it is judged, written before the results

- **Control:** the same fights with nobody sharing a past: same team, rivals, tiles, dice and computer player.
- **What varies:** one past at a time, with two or three sharing it. Random teams, and a team built for that past. Fights 3, 6 and 9 of a run.
- **Rivals** are set so each kind of team wins about 65% without a past.
- **Scholar** gives levels, not fight power, so it is played over whole runs, on the same seeds and rivals. Its controls are no past, and as many extra levels given to anyone. Duelist, Brawler and Priest are played over whole runs too, so the two kinds of test can be compared.
- **What balanced means:** with three sharing, each past is within 5 points of the middle past, on the team built for it. More than 5 above is too strong, more than 5 below is too weak. Two sharing should help less than three.
- **What it can't show:** whether matching three people is worth passing up better fighters, what two pasts do together, Performer at three (demands aren't simulated), and how it feels.

## Results, single fights

2026-12-29. Points of win rate against nobody sharing. 300 fights at each of three stages, with and without, so 900 pairs a number.

| Past | Its own team, two | **Its own team, three** | Teammates lost a fight, three | Random team, three | Verdict |
|---|---|---|---|---|---|
| **Duelist** | +10 ±3 | **+19 ±3** | -0.36 | +4 ±3 | too strong |
| **Soldier** | +2 ±3 | **+14 ±3** | -0.56 | +5 ±2 | fine |
| **Sailor** | +5 ±2 | **+14 ±3** | -0.35 | +2 ±2 | fine |
| **Thief** | +4 ±3 | **+10 ±3** | -0.11 | +7 ±3 | fine |
| **Brawler** | +1 ±2 | **+5 ±3** | -0.08 | +6 ±3 | too weak |
| **Priest**, heals when you spend | +3 ±2 | **+3 ±2** | -0.03 | +3 ±2 | too weak |
| Priest as before | +6 ±2 | +11 ±3 | -0.37 | +8 ±3 | would be fine |
| **Performer** | +4 ±3 | not simulated | - | - | two is healthy |

The middle past gives +12 at three, so 7 to 17 is the fair range.

- **Duelist is the strongest, by about 7 points over the middle.** Limiting the disarm to once a turn changes nothing: +19 either way. The crits do the work.
- **Swordmasters aren't the cause.** Sword teams without one gained about as much, +25 ±6 at fight 3. Their later fights were set too easy, then too hard, to give a fair number.
- **It depends on the team.** In a random team, where few hold swords, Duelist gives only +4.
- **The new Priest is weaker than the old one, except for someone who spends freely.** At two and three: +7 ±4 and +5 ±4 for the free spender, +3 and +3 for the thinker, and nothing at all for someone who never spends. The old Priest gave the thinker +11 and the saver +12 at three, but the free spender only +3.
- **Matching a third fighter is worth a lot for Soldier,** and nothing for the new Priest.

The size of the margin matters here: Duelist and Soldier are 5 points apart, give or take 4.
