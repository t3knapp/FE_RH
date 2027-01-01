# 2027-01-01: lessons at the right moment

After version 1.1 was played: lessons came at odd times, the pillar one well into the bout, and nothing in the game said what the Collector's cases are for.

- **Timing:** one lesson as the turn begins and one later in it (B114, B156). `gambler.c` keeps which of the two places is taken, and each lesson has a rank.
- **Moments:** pillars on the first turn, the roar on turn 2, the crowd's wish on the road, tricks when that fighter moves, legends before the choice (B157, B158).
- **Cases:** a new lesson at the first full one (B159). The guide gives the right damage and says Brace (B161).
- **His face** is small over the map (B160).

## Before and after

A computer player began 40 runs on a new save and played up to three bouts, with the same seeds in both builds. Counted: how often a lesson was said in the very turn in which it first fit.

| Lesson | Before | After |
|---|---|---|
| Brace | 0 of 40 | 40 of 40 |
| The crowd's wish | 0 of 40 | 40 of 40 |
| Stripes | 22 of 40 | 39 of 40 |
| Pillars | 8 of 31, never in 6 | 30 of 34, never in 0 |
| A full case (new) | | 30 of 30 |
| The roar (now on turn 2) | 40 of 40 | 37 of 39 |
| Someone's first trap | 5 of 22 | 2 of 22 |
| A gift in the air | 14 of 19, never in 4 | 6 of 17, never in 11 |
| The sure critical | 18 of 31, never in 3 | 2 of 31, never in 14 |
| Medicine | 17 of 17 | 12 of 17, never in 3 |

The last four are the price of one lesson at a time. "Never" means not within these three bouts: they still come when their moment returns.

## What is next

- Showing the wish during a bout is in the [backlog](../BACKLOG.md).
