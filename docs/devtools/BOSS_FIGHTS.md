# The five bosses, measured in the real game

2026-12-30. The simulator gave each boss a strength, but without their stages and on a smaller board. So a computer player now fights each of them in the game itself. From `game/tests/measure_bosses.py`.

## What we found

**With the simulator's strengths the new bosses were far too hard.** All are softer now.

| Big fight | Boss | Won with the simulator's strengths, 24 fights | **Won now, 48 fights** | Turns now | Yours who fell, in a fight |
|---|---|---|---|---|---|
| 1 | Collector, the yardstick | | **67%** | 4.8 | 1.6 |
| 1 | Beast Pit | 17% | **67%** | 5.6 | 1.9 |
| 2 | Collector, the yardstick | | **69%** | 4.9 | 1.5 |
| 2 | Twins | 58% | **62%** | 6.5 | 1.3 |
| 2 | Favorite | 52% (21 fights) | **65%** | 3.7 | 2.0 |
| 3 | Twins | 21% | **56%** | 8.0 | 2.1 |
| 3 | Favorite | 29% | **56%** | 4.7 | 2.7 |
| 3 | Old Champion | 42% | **54%** | 4.2 | 2.2 |

*A simple player's numbers, so read them against each other and not against the 80% we aim for. See "What counts as balanced".*

**What changed in the game**

| Strength, in hundredths of an ordinary gladiator | From the simulator | Now |
|---|---|---|
| Beast Pit | 118 | **105** |
| Twins, second and last circuit | 154, 152 | **143, 140** |
| Favorite, second and last circuit | 165, 163 | **157, 149** |
| Those beside the Old Champion | 160 | **135** |
| The Old Champion's extra attack | 6 | **2** |

The health and attack rule for all rivals ([STURDY_SIMS.md](STURDY_SIMS.md)) comes on top. The Old Champion keeps twice the health they left with.

- **A little strength does a lot.** The Beast Pit was won 96% of the time at 90, 88% at 100, 67% at 105 and 17% at 118.
- **The Old Champion's own attack was the trouble,** not their friends. With the team at 145 and at 125 the fight was won 46% both times. With 2 more attack in place of 6 it was 58%, even with the team at 135.
- **Fights with the Twins drag for this player.** It hits whoever looks best, so they get up again and again. A few went past 20 turns and count as not won. A person who wears both down first should do clearly better.

## In their new places (1.1)

2026-12-31. Bosses go from easy to hard now ([TRAINING_AND_BOSSES.md](../arena/TRAINING_AND_BOSSES.md)). The Beast Pit moved from the first big fight to the second, so it needed a new strength.

| Second big fight | Strength | Won by the simple player |
|---|---|---|
| **The Favorite,** the yardstick, unchanged | 157 | 33 of 48 (69%) |
| The Beast Pit | 105 | 48 of 48 |
| | 140, 155 | 24 of 24, 24 of 24 |
| | 170 | 21 of 24 (88%) |
| | 180 | 26 of 48 (54%) |
| **The Beast Pit now** | **176** | Between the two rows above. In whole runs a better player won 26 of 37, and 16 of 21 against the Favorite |

- **The two strengths don't compare.** The Favorite's is counted from a gladiator of the sixth bout. The beasts have only one table, for the third.
- **Control:** the same 24 teams from the simulator, both bosses. **Margin:** ±14 points on 48 fights, ±20 on 24.
- **What counts as balanced:** about as often won as the Favorite.
- **The Twins and the Old Champion** keep their numbers from the last fight. The Collector is in [CIRCUIT_1_REAL.md](CIRCUIT_1_REAL.md).

## Method

- **The player** walks up, takes the best-looking hit by chance to hit, damage and what comes back, and does nothing else. No roar, no sure crits, no traps, no healing, no trade. It doesn't cut meat, step into mirrors, pull statues or stand in the light.
- **The teams** are 24 for each big fight. They are the ones that get there in the simulator (`bosses.py 24 --kind typical --rule misses --save`), with its health, attack and classes, and four people. Everyone holds plain steel, and what better weapons would add is in their strength.
- **The rivals** are the game's own, who plan together, on the real stages.
- **The Old Champion** is the strongest fighter of another team that got to the last fight.
- **Control:** the Collector, whose numbers were set before and with another, better player ([CIRCUIT_1_REAL.md](CIRCUIT_1_REAL.md)).
- **What varied:** only the numbers in the table above. While tuning, 24 fights each. The final numbers are 48 each, half of them on dice that the tuning never saw.
- **The first round isn't a clean control:** it was played with 18 to 35 other teams, and before the fixes of the circuit playtest came in. Read it as "far too hard". In 8 of the 24 fights with the Twins my player got stuck at the choice after its win, and those count as won.
- **Margin:** about ±14 points on 48 fights and ±20 on 24. So two bosses 15 points apart may be equally hard.
- **What counts as balanced:** the better player beats the Collector 85% of the time in the first circuit, with a decent team. This simple one does it 67% of the time. So a boss is fine if the simple player wins about as often as against the Collector.

## Blind spots

- **No stage helps this player,** and most of them can hurt it. A person who uses the meat, the mirrors, the light and the statues wins more.
- **The gap between this player and a good one is only known for the Collector in the first circuit.** It may be bigger for the Twins, who ask for a plan, and smaller for the Beast Pit.
- **Later circuits lean on the simulator's teams.** Nobody has played nine bouts in a row in the real game yet. Real teams there may be stronger or weaker.
- **The last big fight is the hardest for this player,** at 54% to 56%. That fits a last fight, but the Collector is never there, so it has no yardstick.
- **Only typical teams.** No Warlord alone, no Beastmaster and no Crowdpleaser.
- **The Old Champion was always a very strong one,** and fights with ten of the powers they could have.
