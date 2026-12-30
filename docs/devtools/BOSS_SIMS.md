# The five bosses

> Played with grazes. What changes now that hits can miss: [MISS_SIMS.md](MISS_SIMS.md).

2026-12-29. Can a typical team, a lone Warlord, a poorly built team and the Crowdpleaser beat each boss in [BOSSES.md](../arena/BOSSES.md)? From `devtools/fightsim/bosses.py`, 150 teams a row. The rules are those merged on 2026-12-29, **without** the later idea that a boss tears through a second snare, and without each boss's own stage.

## Fights won, with the noble alive

| | Fight | Typical | Poorly built | Crowdpleaser | Lone Warlord |
|---|---|---|---|---|---|
| Ordinary big fight | 3 | 86% | 75% | 67% | **15%** |
| Beast Pit | 3 | 83% | 75% | 64% | **3%** |
| Collector | 3 | 94% | 85% | 78% | 25% |
| Ordinary big fight | 6 | 79% | 58% | 65% | 51% |
| Collector | 6 | 85% | 61% | 71% | 40% |
| Twins | 6 | 75% | 55% | 79% | 49% |
| Favorite | 6 | 77% | 49% | 72% | 46% |
| Ordinary big fight | 9 | 73% | 47% | 61% | 71% |
| Twins | 9 | 75% | 50% | 74% | 63% |
| Favorite | 9 | 73% | 39% | 61% | 61% |
| Old Champion, without class powers | 9 | 96% | 79% | 83% | 83% |

Margins against the ordinary fight in the same column are 7 to 12 points. **The typical column was tuned to match the ordinary fight,** so it proves only that a matching strength exists. The other columns are the test.

- **Every boss is beatable by every kind of team, except the Beast Pit by a Warlord alone:** 3%. But a lone Warlord wins only 15% of ordinary third fights too, so the first big fight is that house's real problem.
- **The Twins are fair to a lone Warlord:** 49%, against 51% in an ordinary fight. Counting hits back on the rivals' turn does its job.
- **No boss singles out a poorly built team.** The Favorite is the hardest on them, by 7 to 9 points, inside the margin.
- **The Beast Pit is no trap for the Crowdpleaser:** 64% against 67%. The Twins are easier for that house than an ordinary fight, by 13 to 14 points, because the team never loses anybody and saves for one big turn.
- **The lone Warlords at fights 6 and 9 are the lucky few.** Only 6% and 2% of their runs got that far, so those columns flatter the house.

## Rules that don't do what they should

1. **The Collector's race for weapons hardly matters.** Your side wins as often if it ignores them (93% and 86%) as if it chases them (94% and 85%). The fight is over in about 3 turns and the first weapon lands on turn 2, so the Collector grabs one or two.
2. **The Old Champion is too weak as written, as far as this can tell.** "Exactly as you left them" means about 35 health and 30 attack, against 71 and 36 for the captain of an ordinary last fight, and 47 and 30 for one of that captain's teammates. The simulator can't give rivals class powers, and this boss has three, so the real answer lies somewhere above this. They may need better stats, not lower ones.
3. **The Beast Pit has dead turns.** Clear a pair early and nobody is there to hit, yet roar still drains by 2 a turn. Opening the next gate as soon as the sand is empty would fix it, and reward speed.
4. **The Favorite rarely gets the extra turn:** 0.4 to 0.7 times a fight, because downing teammates takes the crowd back. It works, but as a threat more than an event.
5. **A gap in the rules:** can a Necromancer raise a downed Twin? I said no, because a Twin who fights for you can't get back up, and the fight would be half over.

The first two are looked into [below](#fixes-tried).

## Fixes tried

2026-12-30. Tyler said "Yeah go ahead and sim" to weapons landing sooner for the Collector and more health for the Old Champion. Typical teams, each of the 150 played twice, so 300 fights a row and margins of 4 to 6 points. The rest is as [below](#how-it-was-tested).

**All of these fights use grazes.** Tyler decided the same day that attacks can miss, so expect the totals to move. The comparisons need checking again once that rule is settled.

**The Old Champion: twice the health and 6 more attack.** That is as much as the captain of an ordinary last fight has. Health alone doesn't do it.

| | Won | Against ordinary (79%) |
|---|---|---|
| As written | 95% | +16 ±5 |
| Health x1.5 | 93% | +14 ±5 |
| Health x2 | 87% | +8 ±6 |
| Health x3 | 85% | +6 ±5 |
| Health x1.5, attack +6 | 88% | +9 ±5 |
| **Health x2, attack +6** | **84%** | **+5 ±6** |
| Health x2, attack +10 | 81% | +2 ±6 |

Their class powers still aren't played, and will make them harder than this. So stop at +6.

**The Collector: landing sooner doesn't make the race matter. Nor do more weapons or stronger ones.** "Racing is worth" is fights won by teams that go for the weapons, minus the same teams ignoring them:

| Weapons | Fight 3 | Fight 6 |
|---|---|---|
| As written: one a turn from turn 2 | -1 ±3 | -1 ±3 |
| Sooner: from turn 1 | 0 ±3 | -4 ±4 |
| Two a turn | +2 ±3 | +3 ±3 |
| Sooner and two a turn | -3 ±3 | -1 ±4 |
| As written, each worth 3 times the damage | 0 ±3 | -3 ±5 |
| Sooner, each worth 3 times | 0 ±4 | -6 ±5 |
| Sooner, each worth 5 times | -3 ±4 | -7 ±5 |
| As written, and 1 roar for each one you take | +1 ±2 | -7 ±5 |
| Sooner, and 1 roar | -3 ±3 | -8 ±5 |

- **Why:** the fight is over in about 3 turns, and whoever fetches a weapon mostly gives up their best attack for it. The Collector pays that price too, so more weapons make this fight easier, not harder: up to 9 points above an ordinary one.
- **So leave the drops as they are,** or make the greed the point: weapons as bait that pulls the Collector out of place. That is how the numbers already work.
- **A person may race better than the computer,** which gives every weapon a fixed value and doesn't plan two turns ahead. Worth trying in the playable version before giving up on the race.

These teams meet the Collector at the strength in the table at the end, so only the gaps count.

## Hiding

**Hiding costs you against every boss.** Typical teams, fights won:

| | Fight | Attack at once | Hide 1 turn | Hide 2 turns |
|---|---|---|---|---|
| Beast Pit | 3 | 83% | 76% | 45% |
| Collector | 3, 6 | 94%, 85% | 89%, 74% | 71%, 51% |
| Twins | 6, 9 | 75%, 75% | 68%, 69% | 51%, 56% |
| Favorite | 6, 9 | 77%, 73% | 61%, 57% | 27%, 19% |
| Old Champion | 9 | 96% | 85% | 60% |
| Ordinary | 3, 6, 9 | 86%, 79%, 73% | 81%, 80%, 63% | 52%, 46%, 33% |

**But only the Favorite clearly punishes it more than an ordinary fight does,** by 14 to 19 points. The Collector and the Beast Pit are meant to, and against them two turns of hiding cost about as much as anywhere else, or less. The Crowdpleaser loses nearly everything by hiding two turns, 0 to 21% won.

## How strong they are

Rival stats against the table in `warlord.py`, the number an ordinary big fight uses first:

| Fight | Ordinary | Beast Pit | Collector | Twins | Favorite |
|---|---|---|---|---|---|
| 3 | 1.42 | 1.17 (beasts, their own stats) | 1.48 | | |
| 6 | 1.67 | | 1.77 | 1.55 | 1.71 |
| 9 | 1.58 | | | 1.46 | 1.6 |

## How it was tested

- **Control:** the ordinary big fight, played by the very same teams with the same dice. Only the rivals and their rule change.
- **The teams** are the first 150 that really reached that fight in simulated runs, with their wounds, levels and weapons. 70 lone Warlords for fight 9. Steel is the floor, and there is no weapon mastery.
  - **Poorly built** means nothing better than steel, and one promotion behind.
  - **The Crowdpleaser** is the typical team with a bar of 8, about what that house walks in with in [its own simulation](../arena/CROWD_HOUSE_SKETCH.md). Its numbers aren't settled.
- **What balanced means here:** a boss should be about as hard as an ordinary big fight for a typical team. Each was tuned to that on other dice, within 2 points. A boss is unfair to a kind of team if it loses clearly more than it does to an ordinary big fight.
- **The computer** plays each turn through the rivals' reply and knows a lone downed Twin isn't down. It doesn't plan two turns, such as wearing both Twins evenly, so a person should do better there.
- **What it can't show:** the arenas and their moving parts, gifts at roar 8, sparing or finishing, beasts' own powers other than flying, class powers and a fitting team for the Old Champion, and the Beastmaster. Weapons you pick up only deny them to the Collector.
