# Train for an early class, and easier bosses first

**A plan for version 1.1. Nothing is built.** Once Tyler approves it, [DESIGN.md](../DESIGN.md) and the pages it changes are updated first, then tests, then code.

**From Tyler, 2026-12-31:**

> We should make it so you need to pick training to hit the evo before first boss though

> Yeah we may need to scale bosses. We could also rank them and the easy ones come earlier

Everything below that isn't in those two quotes is Claude's proposal.

## 1. Training brings the first class sooner

**The first class comes at level 4. It is level 3 now.** Everyone gains a level for each win.

| The fighter | Has a first class |
|---|---|
| Had a lesson after bout 1 or 2 | **For the first boss** |
| Had none | Right after the first boss |

- **You can't train everyone.** There are two rests before the first boss, and each pays for one thing: train one fighter, recruit someone, or patch people up. So you train two at most. A training prize of 100 exp counts as a lesson too, and a fighter gets one lesson a circuit.
- **The smaller training prizes,** 60 exp for two or 40 for everyone, don't reach level 4 in time.
- **The second class stays at level 6,** and the legend stays after the second boss.
- **Recruits and beasts** follow the same levels. Someone who joins before the first boss has no class yet.

## 2. The first boss gets about a tenth weaker

Without that, the first boss would be a wall. These are the simulator's wins in the first big fight:

| How many you trained | None | One | Two | Four |
|---|---|---|---|---|
| Rivals as strong as now | 12% | 47% | 75% | 91% |
| **8% weaker** | 30% | **72%** | **92%** | 98% |
| **15% weaker** | 50% | **78%** | **98%** | 98% |
| 22% weaker | 78% | 96% | 97% | 100% |

Today it is 87%, whoever you trained. **I would go between the two middle rows.** Then training one or two people is what wins the fight, and training nobody is a gamble. At 22% weaker, training would hardly matter.

**One older rule may give way.** B58 says that a beginner loses one on one to an ordinary gladiator of the first big fight. With those weaker, a Shield can win that duel. I would keep the rule for the boss alone.

## 3. The bosses, from easy to hard

They already win about equally often, but only because their teams were made weaker or stronger until they did. **How strong a team may be, for the same result, shows how hard the boss's own rule is:**

| Rank | Boss | Team strength at about the same result | Why |
|---|---|---|---|
| 1, easiest | **The Collector** | 127 in the first big fight | Weapons on the sand help you too |
| 2 | **The Favorite** | 157 in the second, 145 in the last | |
| 3 | **The Twins** | 143 in the second, 140 in the last | Both have to go down together |
| 4 | **The Beast Pit** | 97 in the first | The gates keep opening |
| 5, hardest | **The Old Champion** | 135 in the last, with twice the health | Your own best fighter |

The Favorite and the Twins are clear in the second fight and close in the last. The Beast Pit was only ever measured in the first fight, where it needs a team a quarter weaker than the Collector's.

**So the order would be:**

| Big fight | Now | New |
|---|---|---|
| First | The Collector or the Beast Pit | **The Collector** |
| Second | The Collector, the Twins or the Favorite | **The Favorite or the Beast Pit** |
| Last | The Twins, the Favorite, sometimes the Old Champion | **The Twins, or the Old Champion if you have one** |

- **Good:** every run climbs, and what a boss asks of you gets harder with it. The first boss is always the one that teaches.
- **Bad:** less surprise. The first boss is the same every run until 1.2 brings more.
- **A very first run** meets the Collector, the Favorite and the Twins, with any house.
- **The Beast Pit needs a new strength** for the second fight. That is measured in the real game before you get it.

## How the first boss was measured

- **Tool:** whole runs in `devtools/fightsim`, with misses and weapon mastery, up to bout 3. The script is outside the repository.
- **Control:** today's rule, the class at level 3 and rivals as strong as now: 87% (±7) of 104.
- **Varied:** how many had a lesson before bout 3, and the strength of the boss's fight. Each cell is about 103 runs, the same seeds (5000 to 5109).
- **Margin:** 95% of the time, ±10 points near the middle, ±3 to 5 at the ends.
- **Counts as balanced:** about 85% with one or two trained, and clearly less with none.
- **Blind spots:** it plays an ordinary big fight, not the Collector. It has no houses, nicknames or charms. A lesson here costs nothing, but in the game it is a recruit or a healing you gave up. It wins more than the real game's player does.
- **The bosses' ranking** is from [BOSS_FIGHTS.md](../devtools/BOSS_FIGHTS.md), where each result is ±14 points. The strengths are from `game/tables/`.
- **So the real numbers come from the real game,** with every house, before you play it. The aim stays about 1 run in 3.

## How it would be built

1. The design pages, with B22, B58, B60, B65, B69, B73 and the bosses' table.
2. Tests first: a class with and without a lesson, recruits, beasts, and the order of bosses for every house.
3. The code: the level in `classes.h`, the order in `road.c`, their words and strengths.
4. The first boss and the Beast Pit measured in the real game, then whole runs, the full check, a fresh review and a pull request.
