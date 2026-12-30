# Calmer combinations, measured in the real game

2026-12-30. The builds playtest won nine bouts in a row with a critical team. So we capped criticals early, let one attack bring at most 4 roar, made four second classes smaller, and let the crowd give fewer names. This page says what that did. From `game/tests/measure.py` and `game/tests/strong_team.py`.

## What we found

**The Collector's bout is won much less often, and the reason is names.**

| The same teams against the Collector | Won | Nobody dead |
|---|---|---|
| Before | 88% (±8, 67 fights) | 61% |
| **Now** | **62%** (±12, 64 fights) | 39% |
| Now, with the ceiling for criticals back at 75% | 67% (±11, 65 fights) | 47% |
| Now, with up to 9 roar from one attack | 64% (±12, 65 fights) | 41% |
| **Now, with the names they had before** | **87%** (±8, 62 fights) | 53% |

- **A team had 5 names when it met the Collector. Now it has less than 1.** Names give strong skills, such as surviving a killing blow. The rivals had been set for teams with five of them.
- **The ceiling for criticals and the one for roar cost an ordinary team little or nothing** that we could measure.
- **Bouts 1 and 2 are won as often as before:** 92% and 79%, in the same 48 runs.

**A critical team no longer pulls ahead early, and still does late.** The same four people, once with four pasts and steel swords, once as a big team of Duelists with Slim Swords.

| Won | Ordinary, before | Critical, before | Ordinary, now | Critical, now |
|---|---|---|---|---|
| Bout 3, the Collector | 83% | 87% | 73% | 70% |
| Bout 5 | 8% | 33% | 9% | 8% |
| Bout 8 | 18% | 29% | 18% | 34% |

*22 to 24 fights each, so the margin is 12 to 19 points.* Only the drop in bout 5 is about as large as the margin. The rest may be luck.

## What this means

- **The Collector should get easier again,** or the team should have other ways to grow by then. The aim was about 80%. Rivals' numbers belong to the piece "Join a whole run", which sets them for all nine bouts.
- **A legend needs two names.** With about four in a won run, one or two people can get there. That is as rare as the design wants, but nobody has played it.
- **Bouts 5 and 8 are far too hard for a team with only steel.** These two teams have no charms, relics, names or good weapons, which a real team has by then. So read them only against each other.

## Method

- **The player** is the one of [CIRCUIT_1_REAL.md](CIRCUIT_1_REAL.md). It weighs attacks by the game's own sums and buys encores.
- **First table:** 48 runs before and after, with the same seeds. Every team that reached the Collector played it twice. The teams came out the same but for their names. For the last three rows the same saved teams and dice were used, and one thing alone was changed.
- **Second table:** the team is put together by hand, so before and after have the same people, numbers, rivals and dice. Only the pasts and the swords differ between the two teams. Bouts 5 and 8 are melees on whatever arena the seed deals.
- **What counts as balanced:** the Collector is won about 80% of the time by a decent team. A strong build may win big from bout 6 on, but not by bout 3.

## Blind spots

- **The computer player doesn't build.** It never picks people because they fit together, so it says little about what a clever person can make. The playtest did that by hand.
- **Second classes were only in bout 8,** and the player rides on or acts again only in the simplest way. The smaller powers are tested, not weighed.
- **The three single changes don't add up exactly,** and with 65 fights a difference under 10 points can't be told from luck.
- **The row with the ceiling back at 75%** ran on a build whose code had moved by a few bytes, with teams saved by the other build. Nothing went wrong in it, but it is the weakest row.
- **A few fights broke off,** because the player clicked wrong: at most 3 of 65 in the first table and 2 of 24 in the second. They aren't counted.
