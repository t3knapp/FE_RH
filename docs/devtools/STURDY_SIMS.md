# Sturdier rivals

2026-12-30. The first playtest found two things wrong with the first real fight. Whoever stepped forward on turn 1 died, 6 times out of 6. And setting a rival up was worth nothing, because one plain hit felled almost everyone. From `python3 firstfight.py 300` and `python3 firstfight.py 220 --nine` in `devtools/fightsim`, and from whole fights played in the real game.

## The rule, a proposal for all nine fights

After the strength of the fight and the shape of each kind of rival:

1. **Health times 1.5.**
2. **Attack times 0.75,** weapon counted, but never less than their weapon does by itself.
3. **They start in depth.** On turn 1 you can reach one of them, and only one or two others can hit back at whoever does.

Speed, skill, defense and all the rules of a fight stay as they are.

| Rival in fight 1 | Health before | Now | Attack with the weapon before | Now |
|---|---|---|---|---|
| Captain, sword | 16 | 24 | 7 | 5 |
| Lance | 13 | 20 | 8 | 7 |
| Axe | 15 | 23 | 11 | 8 |
| Bow | 10 | 15 | 7 | 6 |
| Second sword | 12 | 18 | 6 | 5 |

## In the real game

A simple computer player that takes the best-looking hit, 24 whole fights each. The rivals are the game's own, who plan together.

| | Before | Now | Aim |
|---|---|---|---|
| Won | 23 of 24 | 21 of 24 | Close to before |
| Turns in a fight | 4.0 | 5.0 | 4 to 6 |
| A rival still stands after the first hit they take | 38 of 97 (39%) | 112 of 134 (84%) | At least half |
| Whoever attacked on turn 1 fell before turn 2 | 36 of 48 (75%) | 2 of 24 (8%) | Usually lives |
| Yours who fell, in a fight | 1.9 | 1.8 | |

**Kesh alone in front on turn 1,** the playtest's trap: before, they fell 12 times out of 12. Now they live 22 times out of 24.

## The first fight in the simulator

300 fights a row. This player thinks ahead, so it wins more.

| | Won | Nobody fell | Turns | Set up and still standing | Whoever went forward fell |
|---|---|---|---|---|---|
| Before | 99% | 51% | 2.2 | 50% | 47% |
| Sturdier, old starting spots | 99% | 56% | 3.3 | 57% | 45% |
| **Sturdier, in depth: the game now** | **99%** | **68%** | **3.4** | **70%** | **3%** |

**The two halves do different jobs.** Health and attack make a set-up worth it. The starting spots save whoever steps forward.

## All nine fights

The teams of 220 runs that got to each fight, played once each way with the same dice. Rivals keep the strengths of [MISS_SIMS.md](MISS_SIMS.md).

| Fight | 1 | 2 | **3** | 4 | 5 | **6** | 7 | 8 | **9** | All |
|---|---|---|---|---|---|---|---|---|---|---|
| Won before | 92% | 96% | **87%** | 97% | 98% | **87%** | 98% | 96% | **83%** | 93% |
| Won with the rule | 81% | 97% | **87%** | 98% | 95% | **87%** | 98% | 97% | **79%** | 91% |
| Set up and standing, before | 50% | 62% | **69%** | 66% | 70% | **69%** | 68% | 61% | **66%** | 65% |
| Set up and standing, with it | 66% | 73% | **78%** | 74% | 75% | **76%** | 77% | 71% | **76%** | 74% |
| Turns before | 2.5 | 2.2 | **2.7** | 2.1 | 2.2 | **2.8** | 1.7 | 2.0 | **2.8** | 2.3 |
| Turns with it | 3.6 | 2.7 | **3.7** | 2.7 | 3.1 | **4.0** | 2.2 | 2.5 | **4.5** | 3.2 |

- **Fights 2 to 8 are won as often as before.** So their strengths need no new tuning.
- **Fight 1 gets harder,** 11 points. Its rivals are so weak that the floor under their attack cancels most of the cut, and only the extra health is left. If fight 1 of a run turns out too hard, lower its strength, not the rule. The fixed first fight in the game doesn't have this problem, because of its starting spots.
- **Fight 9 gets longer:** 4.5 turns, and 7 in the longest tenth. That is a boss fight, and the bosses have rules of their own.

## In a run

Added when the pieces of wave 2 were joined. In a run, three rivals meet a team of three, on any of five arenas. A simple computer player that takes the best-looking hit played the first fight of a run in the real game.

| First fight of a run | Won | Turns | Yours who fell, in a fight |
|---|---|---|---|
| Before the rule, strength 0.64 | 43 of 48 (90%) | 2.6 | 0.6 |
| With the rule and in depth, strength 0.64 | 76 of 96 (79%) | 4.4 | 1.2 |
| **With the rule and in depth, strength 0.5: the game now** | **88 of 96 (92%)** | **4.0** | **0.7** |

So fight 1 of a run has strength 0.5. The fixed first fight above keeps its own numbers.

**The Collector,** in the simulator with 150 typical teams each, everyone sturdier but no starting spots:

| Won | Fight 3 | Fight 6 |
|---|---|---|
| Ordinary big fight, before | 87% | 87% |
| Collector, before | 93% | 87% |
| **Collector with the rule** | **81%** | **87%** |

The design aims for 80% in the big fights, so the Collector keeps their strengths. The other bosses aren't measured yet.

**In the game a rival has at most 99 health,** as many as the screen shows. Only captains in the last bouts reach that. The strongest should have about 115, so the last bout is a little easier than the simulator says.

Margins: about ±8 points on 96 fights, ±10 on 48, and ±7 on 150. The control is the row before the rule, with the same seeds. What varied is only the rule, the starting spots and the strength in the table. The simple player uses no Encore, no pushes and no items, so a person should do better.

## How it was measured

- **Control:** the same fight with the rivals and the starting spots of the playtest, v0.2. In the nine fights, the same teams with the same dice.
- **What varied:** only rivals' health and attack, and where they start.
- **Margin:** in the simulator up to ±6 points on a share of 300 fights, ±7 on 220. In the real game, 24 fights are few: 21 and 23 wins can't be told apart, and the win rate may be anywhere from 70% to 95%. The jumps from 39% to 84% and from 75% to 8% are far outside that.
- **Counts as balanced:** a solid hit leaves the rival standing at least half the time, whoever steps forward on turn 1 usually lives, the win rate stays within a few points, and a fight takes 4 to 6 turns in the real game.
- **Blind spots:** in the simulator each rival picks their own best hit, while the real ones plan together, so trust the real game more for turn 1. Nobody pushes pillars. The nine fights are on the simulator's small board, where starting in depth can't be tried, and without the bosses' rules. In them, rivals whose attack drops far enough hold iron, which hits more often than steel. And nobody can simulate if it is fun.
