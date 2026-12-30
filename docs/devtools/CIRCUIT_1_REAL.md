# The first circuit, measured in the real game

2026-12-30. The second playtest lost to the Collector three times and found the road fights easy. So a computer player now plays whole first circuits in the game itself: starting page, road, rests, shop and three bouts. From `game/tests/measure.py`.

## What we found

| | Before | Now | Aim |
|---|---|---|---|
| **The Collector's bout won** | 56% (±11, 82 fights) | **85%** (±7, 84 fights) | About 80% |
| Won with nobody dead | 39% | 64% | |
| Dead in a fight, out of four | 1.2 | 0.5 | |
| Turns | 6.3 | 4.9 | 4 to 6 |
| Weapons the Collector gets to hold | 2.5 | 1.3 | Seen often enough to matter |
| **A blood bout in fight 2 won** | 93% (±8, 43 fights), see below | **68%** (±14, 44 fights) | Clearly harder than the others |
| Any other fight 2 won | | 100% (31 fights) | |
| Fight 1 won, danger 1 / danger 2 | | 100% (33) / 100% (14) | A fair start |

**What changed in the game**

- **The three beside the Collector** have 1.35 times an ordinary gladiator's numbers. It was 1.55. The Collector is the same.
- **Everyone in a blood bout** has 1.14 times the bout's usual numbers, and the captain another 1.3 on top. It was only 1.15 for the captain.

## Method

- **The player** weighs every attack by the game's own sums, as the rivals do. It sets people up for each other, stays out of reach when hurt, drinks, heals and buys encores. It minds losing someone, above all the noble. Between bouts it recruits up to four, trains, patches up when hurt, and buys weapons.
- **The teams** at the third bout are its own: usually four people of level 3 or 4 with their first class, 18 to 30 health, steel weapons and a few finds from packs. Falls the crowd saves count as the game counts them.
- **Control for the Collector:** the same saved teams and the same two throws of the dice for each, and only the teammates' numbers changed. That gave 56% at 1.55, 71% at 1.45 and 82% (±8, 86 fights) at 1.35. **The 85% is a second check** with a fresh build and fresh teams.
- **Control for the blood bout:** the same 48 runs, always on the road to it. Only its numbers changed.
- **What counts as balanced:** a decent, promoted team beats the Collector about 80% of the time. The blood bout can be avoided and pays the best pack, so it may cost more.

## Blind spots

- **Runs that go through the hard blood bout get to the Collector weaker.** In one test with a blood bout stronger than today's, those who survived it won 66% (±14, 45 fights).
- **The player pushes no pillars, sets no traps and throws nothing.** A person who does should win more. But a person also misreads a forecast now and then, and this player never does.
- **Only this one player.** A cautious one or a reckless one could see other numbers.
- **Later circuits are not measured.** The Collector's team there went down by the same share, from 1.73 to 1.51.
- **The "before" of the blood bout** comes from the player before it was repaired (next section), so read it as "easy" and not as an exact number.
- **About 1 fight in 20 broke off,** because the player clicked wrong. Those aren't counted.
- **Bout 2 numbers jump:** at 1.14 the simple blood bout was won 84% of the time and at 1.16 57%, because attack is a whole number and goes up by one between them.

## A mistake worth remembering

**My first numbers were wrong.** They said 66% where the truth was near 100%. When only the Collector was left, the player ran from them for 20 turns, and I counted that as a loss. A turn that hung on a rider's second move counted as one too. Both are fixed: the player goes at a last rival together, and gives up running after six turns. **Look at how fights are lost before you believe how many are.**

## One starter alone (B58)

Each starter with a steel weapon against one rival who has the same weapon, taking turns to attack. Worked out exactly from the game's forecast, no dice.

| Rival's strength | Who that is | Starters who win at least half |
|---|---|---|
| 0.5 | Fight 1 | Not worked out, surely all |
| 0.83 | Fight 2 | All ten |
| 1.00 | "Ordinary" in [GROWTH.md](../arena/GROWTH.md), but nobody in a run is | Six: Shield, Crusher, Spear, Blade, Archer, Hexer |
| **1.35** | **Beside the Collector** | **None. The best win 40%** |
