# Whole runs, measured in the real game

2026-12-30. For the first time all nine bouts, all bosses and all four houses are in one game. So a computer player now plays whole runs in it, from the first page to freedom, with each house. From `game/tests/whole_runs.py`.

## What we found

| | At first | Now | Aim |
|---|---|---|---|
| **Whole runs won** | 13% (6 of 47) | **31%** (29 of 95, ±9) | About 1 in 3 |
| Warlord, with three people | 2 of 12 | 8 of 24 | |
| Standard Bearer | 2 of 12 | 13 of 24 | |
| Beastmaster | 1 of 11 | 3 of 24 | |
| Crowdpleaser | 1 of 12 | 5 of 23 | |
| Bouts on the road won | 84% (160 bouts) | **94%** (431 bouts, ±2) | 95% |
| First boss | 72% (39) | **85%** (89, ±7) | 80% |
| Second boss | 81% (16) | **77%** (61, ±11) | 80% |
| Last boss | 75% (8) | **72%** (40, ±14) | 80% |

*After these runs the Collector's team went from 122 up to 127, so that no starter beats an ordinary gladiator alone (B58). With the same 30 teams and the same dice that was 71% against 73%, no difference that shows. A rival's fix for loose beasts also came after them.*

**The houses are not equal for this player.** The Standard Bearer wins about half, the Beastmaster 3 of 24. With the 36 runs just before, the Beastmaster has 11 of 60 and the Standard Bearer 28 of 59. Part of that is the player: it never feeds beasts on purpose, and a beast that eats is what the house is about. So the house's numbers stay as they are until people have played it.

**What changed in the game**

| | Before | Now |
|---|---|---|
| Strength of bouts 4, 5, 7 and 8, in hundredths of an ordinary gladiator | 123, 148, 133, 126 | **105, 133, 126, 130** |
| The Collector's team, first circuit and later | 135, 151 | **127, 137** |
| The Beast Pit, and the Favorite as the last boss | 105, 149 | **97, 145** |
| Rivals' resistance | Next to nothing | **Two thirds of their defense** |
| A hit costs the Crowdpleaser roar from this share of the fighter's health on | A fifth | **A third** |

- **Bouts 4, 5 and 7 were a wall.** Outside the Crowdpleaser's house, only 65% of fourth bouts were won and 67% of seventh ones. They follow a boss, when the team is worn and rivals have just got stronger.
- **The Crowdpleaser hardly ever won,** 1 run in 24. Three or four rivals who all hit take 6 to 8 roar in a turn, and there are only 10. With the same runs, a quarter in place of a fifth gave 5 of 24, and a third gave 8 of 24. That was before the calmer builds came in.
- **A Warlord with only two people won 1 run in 12.** With three it won 2 of 12 in the same test. So the player here goes with three.

## After the fixes from the whole-run playtest

Fixes 4 changed rules but no strengths: rivals hold back on turn 1, a run begins in one of three easier arenas, and the Crowdpleaser's first circuit has no blood bout. The Beastmaster's player also learned to feed on purpose, so "before" was played again with it.

| Whole runs won | Before | After | After, in % |
|---|---|---|---|
| **All four houses** | 27 of 96 | **65 of 192** | **34%** (±7) |
| Warlord, with three people | 10 of 24 | 22 of 48 | 46% |
| Standard Bearer | 11 of 24 | 19 of 48 | 40% |
| Beastmaster | 3 of 24 | 16 of 48 | 33% |
| Crowdpleaser | 3 of 24 | 8 of 48 | 17% |

| Bouts | Before | After |
|---|---|---|
| On the road | 93% (390) | 92% (796) |
| First, second and last boss | 76%, 78%, 73% | 77%, 92%, 78% |
| Turns in a bout on the road | 3.0 | 3.4 |

- **The Standard Bearer and the Beastmaster are now within luck of each other,** so neither got new numbers. One house alone has a margin of about ±14 points here.
- **The Crowdpleaser is still behind.** 26 of 39 first bosses are where most of their runs end. Part of it is the player, who spends roar but doesn't plan around it.
- **Rivals who hold back on turn 1 didn't make runs harder.** The same 48 runs with only that rule switched off: 14 won, against 21 with it. That is within luck. Bouts take about a third of a turn longer.
- **The second boss got easier,** 78% to 92%, and we have not looked for the cause. It may be the Twins: one who goes down on the rivals' turn stays there longer now.
- **How often the crowd saves someone:** the first row of "Fixes 4" in [QUESTIONS.md](../QUESTIONS.md).

*Before: seeds 700 to 723. After: the same, and 800 to 823, which nothing was decided on. Three small repairs to the turn 1 rule (healers, a second weapon, longer reach) came between those two sets.*

## With unlocks, the hall, patrons and quarters

Version 0.6 has all of version 1 in it (join 5). What was asked: do these change how many whole runs are won?

| Whole runs won | | In % |
|---|---|---|
| Everything unlocked, no deals | 20 of 48 | 42% (±14) |
| The same runs, every deal taken | 14 of 47 | 30% (±13) |
| A player's very first run (Warlord only, most things locked) | 7 of 24 | 29% (±18) |
| **Everything together with Fixes 4:** everything unlocked, no deals | **18 of 48** | **38%** (±14) |
| Everything together with Fixes 4: a very first run | 4 of 16 | 25% (±21) |

- **The usual strengths stay.** All of these are around 1 in 3, and none is clearly apart from it.
- **Taking every deal costs a little.** Of the 47 seeds played both ways, 8 were won only without deals and 2 only with them. That is what a catch should do. The Old General (someone sits out) was the hardest promise: 15 of 25 such bouts were won. The others were won 72% to 100% of the time, with 11 to 25 bouts each.
- **By house with everything in:** Warlord 6 of 12, Standard Bearer 5, Beastmaster 4, Crowdpleaser 3.

### Blood bouts after the first circuit were a wall

| Blood bouts won | First circuit | Second | Third |
|---|---|---|---|
| Going to every blood bout, before | 41 of 60 | 7 of 31 | 0 of 5 |
| Going only from the second circuit on, before (114, 130) | | 10 of 20 | 1 of 8 |
| Tried: 96 for the team, 112 for the captain | | 15 of 15 | 9 of 9 |
| Tried: 104 and 120 | | 13 of 15 | 6 of 10 |
| **Now: 106 and 122** | | **13 of 15** | **8 of 15** |

None of the 64 runs that went to every blood bout reached freedom. Everyone in such a bout had 14% better numbers and the captain another 30%, in every circuit. Later on the bouts are harder anyway, and teams have a trait on top. So from the second circuit on it is now 6% and 22%. That gives 21 of 30 (70%, ±16), about what the first circuit has (68%). The first circuit is as it was.

**Someone from the hall** leads a blood bout in about 1 run in 3, so whole runs hardly show what they do: 0 of 3 were won here, and 2 of the same 3 against an ordinary captain. The better number is from piece 5b: 8 of 24 against a champion, 14 of 24 of the same bouts against an ordinary captain. That was in the first circuit.

### How it was measured

- **Control:** seeds 0 to 11 for each house, once without deals and once with all of them, everything else the same. A first run is seeds 0 to 23. The runs with Fixes 4 in are seeds 500 to 515, which nothing was tuned on.
- **For blood bouts:** Warlord and Standard Bearer, seeds 0 to 15, only those two numbers changed. The sets for the older numbers and the two tries were stopped once the order was clear, after 18 to 23 of 32 runs. The last row is seeds 500 to 515, with Fixes 4 in.
- **What counts as balanced:** about 1 whole run in 3. For a blood bout about two of three, for it can be avoided and pays the best pack.
- **Blind spots:** the player takes all deals or none, where a person picks the good ones. It doesn't choose its quarters for a reason. A first run was only played as a Warlord with three people, for that is the only house open then. Third-circuit blood bouts are few, 15 at the new numbers.

## One legend after the second boss (1.1)

The player now makes one fighter a legend after bout 6 (B57). It was level 9 and two epithets before. What was asked: does that change how many whole runs are won?

| | Before | With the legend |
|---|---|---|
| **Whole runs won** | 26 of 93 (28%, ±9) | **25 of 93 (27%, ±9)** |
| Bouts 7, 8, 9 won | 38 of 40, 33 of 38, 26 of 33 | 39 of 40, 35 of 39, 25 of 35 |

**No difference that shows.** 7 runs were won only with it, and 8 only without. So the bosses keep their strength.

- **Control:** the same 96 runs in version 1.0, seeds 0 to 23 for each house, everything unlocked, no deals. Three were left out, because the player's own bookkeeping stopped in at least one of the two. Up to the second boss each pair was the same fight for fight.
- **Varied:** only the rule for legends. The player picks who and which power by dice.
- **Margin:** 95% of the time.
- **What counts as balanced:** about 1 whole run in 3, and no gap to before that is bigger than luck.
- **Blind spots:** a person picks the best legend and builds the last three fights around it, and this player doesn't. It doesn't use the commands of a class. So for a person the legend is worth more. The simulator, which plays a class's powers, gave about 14 runs in 100 for it. Only 40 of the 93 runs got as far as a legend.

## The first class by training, and bosses from easy to hard (1.1)

What was asked: with the first class at level 4, the new order of bosses and their new strengths, is it still about 1 run in 3?

| | Before (one legend, old order) | Now |
|---|---|---|
| **Whole runs won** | 25 of 94 (27%, ±9) | **32 of 96 (33%, ±9)** |
| First, second, last boss won | 59 of 81, 41 of 50, 25 of 35 | 65 of 79, 42 of 58, 32 of 35 |
| Bout 2 won | 81 of 88 | 79 of 90 |

| Boss, now | Won |
|---|---|
| The Collector, first | 65 of 79 (82%, ±8) |
| The Favorite, second | 16 of 21 (76%, ±18) |
| The Beast Pit, second | 26 of 37 (70%, ±15) |
| The Twins, last | 32 of 35 (91%, ±9) |

- **Yes, 1 run in 3.** The gap to before is within luck.
- **For this player the Twins are the easiest of them, not among the hardest.** In 1.0 it beat them in all 15 last fights, and the Favorite in 11 of 18. The simple player of [BOSS_FIGHTS.md](BOSS_FIGHTS.md), whose fights the ranking came from, found them the hardest. So where the Twins belong depends on who plays. A stronger pair at the end would cost whole runs, so that is left for Tyler.
- **By house:** Warlord 10 of 24, Standard Bearer 11, Beastmaster 7, Crowdpleaser 4.
- **Control:** the same seeds, 0 to 23 for each house, everything unlocked, no deals. Two of the earlier runs broke off and aren't counted.
- **Varied:** all of the change together, so it doesn't tell which part does what.
- **Margin:** 95% of the time. **What counts as balanced:** about 1 whole run in 3, and big fights at about 80%.
- **Blind spots:** as for the runs above. The first circuit's blood bout had other numbers (1.02 and 1.22) in these runs. This player goes around it. The Old Champion never came, since nobody was in the hall. A very first run wasn't played.

## The repaired enemy AI (after 1.1)

What was asked: rivals now pick up what they stand on, weigh floors and criticals, and the Collector's weapons never land behind them (B16, B74, B165, B166). Does the game stay as hard as it was?

| | Before | With the repairs |
|---|---|---|
| **Collector fights won** | 83 of 96 (86%, ±7) | **79 of 96 (82%, ±8)** |
| The Collector stood still on a weapon | 3 fights | 0 |
| From turn 2: turned back, without an attack | 36 of 218 turns | 18 of 201 |
| From turn 2: attacked | 81 of 218 turns (37%) | 82 of 201 (41%) |
| Fights without a single attack by the Collector | 21 | 24 |
| **Whole runs won, seeds 0 to 23** | 32 of 96 (33%, ±9) | **30 of 95 (32%, ±9)** |
| **Whole runs won, seeds 900 to 911** | 13 of 48 (27%, ±13) | **9 of 48 (19%, ±11)** |
| Health that rivals lost to fire and the lion (seeds 900 to 911) | 119 | 0 |

- **Yes, so no strength was changed.** Of the 48 runs, 7 were won only before and 3 only now, which luck does. That is why the other 96 were played.
- **The Collector still strikes late.** They take a weapon before they strike, and many fights are over on turn 3 or 4. That part is their greed, and it stays.
- **Control:** the same seeds and the same player, whose own sums were kept as they were before, for they come from the rivals' code. The Collector fights are seeds 1000 to 1029 for each house, stopped after bout 3. The 32 of 96 are from the section above, a little before 1.1 was done.
- **Varied:** all four repairs together, so it doesn't tell which does what.
- **Margin:** 95% of the time. One of the 96 runs broke off and isn't counted.
- **What counts as balanced:** about 1 whole run in 3, and the Collector beaten about 80% of the time.
- **Blind spots:** as for the runs above. This player doesn't lure the Collector, and doesn't build for criticals. A person does, and rivals now keep further from those.

## Method

- **The player** is the one from [CIRCUIT_1_REAL.md](CIRCUIT_1_REAL.md): it weighs every attack by the game's own sums, keeps out of reach when hurt, drinks, heals and buys encores. New for whole runs: it goes where there is the least danger, sees to it that nobody runs out of weapons, brings both Twins down together, and minds the roar when it is the Crowdpleaser's life.
- **What it leaves to chance:** every class, past, name, Chant and pack.
- **The four houses play the same seeds,** so they meet the same roads and the same bosses.
- **Control:** while tuning, always the same 12 seeds for each house (200 to 211), and one thing changed at a time. The Crowdpleaser's share was tuned on 24 (200 to 223).
- **The check:** seeds the tuning never saw. A first check (300 to 323) gave 28 of 94, and showed that the Beast Pit was won only half the time and bouts 7 and 8 always. So those got one last touch, and the table is from a second check on yet other seeds (400 to 423).
- **Margin:** in the table, 95% of the time. About ±18 points for one house alone, so only the gap between the first and the last house is more than luck.
- **The player got better along the way,** so "before" and "now" don't differ by the numbers alone. It learned to buy weapons and to deal with the Twins between two measurements with the same strengths. That alone moved it from 5 of 48 runs to 14 of 48. So the table's first column is what the old numbers and the old player gave.
- **What counts as balanced:** about 1 run in 3 won, "Yeah 1/3 sounds okay for now". About 95% of bouts on the road and 80% of the big ones. No house clearly above or below the others.

## Blind spots

- **Fire and the lion hurt more in later circuits than the player thinks,** so it stands in them a little too often there.
- **A bout that isn't over after turn 20 counts as lost.** That happened once in 620 bouts.
- **One run in 96 broke off** because the player asked the game something at a bad moment, and isn't counted.
- **The player never uses** a class's commands, tricks, charms, traps, pillars or the mirrors and meat on the big stages. A person who does should win more.
- **It builds by chance.** A person who aims for something will be stronger from the second circuit on.
- **It never misreads a forecast,** and people do.
- **It always takes the safest road,** so blood bouts are hardly in here.
- **The Old Champion isn't in here:** that needs a won run on record, and [BOSS_FIGHTS.md](BOSS_FIGHTS.md) has them.
- **Late bouts are only seen by teams that got there,** which are the better ones. So a win rate for bout 8 isn't comparable with one for bout 2.
- **The two older sections had no locks,** so all 24 fighters and all items turned up from the first run.
