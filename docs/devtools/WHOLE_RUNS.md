# Whole runs, measured in the real game

2026-12-30. For the first time all nine bouts, all bosses and all four houses are in one game. So a computer player now plays whole runs in it, from the first page to freedom, with each house. From `game/tests/whole_runs.py`.

## What we found

@TABLE@

*@NOTE@*

**What changed in the game**

| | Before | Now |
|---|---|---|
| Strength of bouts 4, 5 and 7, in hundredths of an ordinary gladiator | 123, 148, 133 | **105, 138, 122** |
| The Collector's team, first circuit and later | 135, 151 | **122, 137** |
| Rivals' resistance | Next to nothing | **Two thirds of their defense** |
| A hit costs the Crowdpleaser roar from this share of the fighter's health on | A fifth | **A third** |

- **Bouts 4, 5 and 7 were a wall.** Outside the Crowdpleaser's house, only 65% of fourth bouts were won and 67% of seventh ones. They follow a boss, when the team is worn and rivals have just got stronger.
- **The Crowdpleaser hardly ever won,** 1 run in 24. Three or four rivals who all hit take 6 to 8 roar in a turn, and there are only 10. With the same runs, a quarter in place of a fifth gave 5 of 24, and a third gave 8 of 24. That was before the calmer builds came in.
- **A Warlord with only two people won 1 run in 12.** With three it won 2 of 12 in the same test. So the player here goes with three.

## Method

- **The player** is the one from [CIRCUIT_1_REAL.md](CIRCUIT_1_REAL.md): it weighs every attack by the game's own sums, keeps out of reach when hurt, drinks, heals and buys encores. New for whole runs: it goes where there is the least danger, sees to it that nobody runs out of weapons, brings both Twins down together, and minds the roar when it is the Crowdpleaser's life.
- **What it leaves to chance:** every class, past, name, Chant and pack.
- **The four houses play the same seeds,** so they meet the same roads and the same bosses.
- **Control:** while tuning, always the same 12 seeds for each house (200 to 211), and one thing changed at a time. The Crowdpleaser's share was tuned on 24 (200 to 223).
- **The check:** seeds the tuning never saw (300 to 323).
- **Margin:** @MARGIN@
- **The player got better along the way,** so "before" and "now" don't differ by the numbers alone. It learned to buy weapons and to deal with the Twins between two measurements with the same strengths. That alone moved it from 5 of 48 runs to 14 of 48. So the table's first column is what the old numbers and the old player gave.
- **What counts as balanced:** about 1 run in 3 won, "Yeah 1/3 sounds okay for now". About 95% of bouts on the road and 80% of the big ones. No house clearly above or below the others.

## Blind spots

- **The player never uses** a class's commands, tricks, charms, traps, pillars or the mirrors and meat on the big stages. A person who does should win more.
- **It builds by chance.** A person who aims for something will be stronger from the second circuit on.
- **It never misreads a forecast,** and people do.
- **It always takes the safest road,** so blood bouts are hardly in here.
- **The Old Champion isn't in here:** that needs a won run on record, and [BOSS_FIGHTS.md](BOSS_FIGHTS.md) has them.
- **Late bouts are only seen by teams that got there,** which are the better ones. So a win rate for bout 8 isn't comparable with one for bout 2.
- **Nothing is unlocked or locked yet,** so all 24 fighters and all items turn up from the first run.
