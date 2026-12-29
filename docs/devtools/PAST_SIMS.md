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
- **No sign that Swordmasters are the cause.** At fight 3, sword teams without one gained about as much, +25 ±6. Their later fights were set too easy, then too hard, to give a fair number.
- **It depends on the team.** In a random team, where few hold swords, Duelist gives only +4.
- **The new Priest is weaker than the old one, except for someone who spends freely.** At two and three: +7 ±4 and +5 ±4 for the free spender, +3 and +3 for the thinker, and nothing at all for someone who never spends. The old Priest gave the thinker +11 and the saver +12 at three, but the free spender only +3.
- **Matching a third fighter is worth a lot for Soldier,** and nothing for the new Priest.

**How close the rivals came to the target:** without a past, random teams won 65%, but the built teams won 71% to 76%, and sword teams 84% at fight 9. That leaves less room to improve, so gaps between pasts are a little smaller here than they could be.

The size of the margin matters here: Duelist and Soldier are 5 points apart, give or take 4.

## Results, whole runs

200 runs a row, in points of runs finished against the same seeds without a past. Random teams.

| Setup | Finishes | Change | Teammates lost |
|---|---|---|---|
| No past | 51% | | 2.1 |
| **Scholar mild** (after fights 4 and 8), two / three | 60% / 62% | +8 ±6 / +12 ±6 | 1.7 / 1.4 |
| **Scholar middle** (3 and 6), two / three | 62% / 65% | +10 ±6 / +14 ±7 | 1.7 / 1.4 |
| **Scholar strong** (1, 4 and 7), two / three | 76% / 85% | +26 ±8 / +34 ±8 | 1.2 / 0.8 |
| Control: middle, the levels of two go to anyone | 60% | +9 ±7 | 1.5 |
| Duelist, three | 56% | +5 ±7 | 2.0 |
| Priest, three | 56% | +6 ±8 | 2.1 |
| Brawler, three | 52% | +1 ±8 | 2.2 |
| Warlord with one helper, no past / two Scholars | 18% / 26% | +8 ±5 | 1.4 / 1.2 |
| Warlord with two helpers, no past / three Scholars | 38% / 54% | +16 ±7 | 2.1 / 1.6 |

- **Scholar isn't weak.** Mild and middle already do as well as or better than the three pasts played beside them.
- **Strong is far too strong.** Its first level comes after fight 1, so whoever gains it reaches their first class early.
- **It is the extra levels that help, not who gets them.** Giving them to anyone does the same.
- **Strong differs from middle by one more level and by when it comes.** This can't say which matters more.
- **A Warlord gains about as much as anyone.** Scholars don't break that house, but both small teams finish less often than a full one.

**How it was tested:** the control is the same run without a past: same seeds, starting team, rivals and computer player. A past only changes what follows from it. Rivals are those of the typical run, not retuned. Two or three share the past from the start, and a recruit fills in for one who died if the roll of three shows a match (one person in four has any one past). Recruits come without the extra levels, and the dead take theirs with them. Only the noble becomes a legend, at fight 9, in every row. A set break counts even after a lost fight. Left out: the old Scholar, coins, items, a second past.

## Retuned, second round

Same fights, teams and yardstick, with the 7 to 17 range kept from the first round. Claude's guesses, not approved rules. Single fights only: the whole runs above use the first numbers.

| Past | What changed | Own team, two / three | Random team, two / three | Verdict |
|---|---|---|---|---|
| **Duelist** | +10 crit for each Duelist, not +20 | +6 ±3 / **+16 ±3** | +1 ±2 / +2 ±3 | in range, near the top |
| **Brawler** | +5 attack under half health, not +3 | +4 ±2 / **+5 ±3** | +5 ±3 / +8 ±3 | still weak on its own team |
| **Priest** | heals 4 for each roar paid, not 2 | +4 ±2 / **+4 ±2** | +3 ±2 / +6 ±2 | still weak for a careful player |

- **The Priest depends on how you play.** Someone who spends freely gets +7 ±4 and +8 ±4 on its own team (600 fights). Someone who never spends gets nothing.
- **A third Brawler or Priest adds almost nothing on its own team,** so there is little reason to look for one. The bonus at three is what needs work, not the one at two.

## A new bonus at three, third round

Same fights, teams, yardstick and 7 to 17 range. The bonus at two stays as retuned. Claude's guesses, not approved rules.

| Past | New at three | Own team, three | Random team, three | Verdict |
|---|---|---|---|---|
| **Brawler** | the whole team gets +5 attack below three quarters health, and no crit | **+6 ±3** | +10 ±3 | just under the range |
| **Priest** | the whole team heals 4 for each roar paid, and takes 3 less from each hit until its next turn | **+8 ±3** | +10 ±3 | in range |

- **The Priest works for both kinds of spender now:** +14 ±4 for someone who spends freely, on its own team. Someone who never spends still gets nothing.
- **Both fade late on their own team.** Fights 3, 6 and 9: Brawler +11, +6 and -1, Priest +17, +4 and +3, each give or take 4 to 6. That team already wins 82% of fight 9, so there is little left to gain. On a random team Priest holds up: +13, +8 and +9.
- **Both sit at the edge of the range.** With these margins, neither "just under" nor "in range" is firm.
- **Brawler needs no weapon,** so a random team is arguably the fairer test for it. The range was set on built teams, so that is a judgement, not a result.
- The 3 less comes off before a critical doubles the hit, and after blinding halves it.
