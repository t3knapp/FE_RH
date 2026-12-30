# The five bosses, measured in the real game

2026-12-30. The simulator gave each boss a strength, but without their stages and on a smaller board. So a computer player now fights each of them in the game itself. From `game/tests/measure_bosses.py`.

## What we found

**With the simulator's strengths the new bosses were far too hard.** All are softer now.

@TABLE@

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

## Method

- **The player** walks up, takes the best-looking hit by chance to hit, damage and what comes back, and does nothing else. No roar, no sure crits, no traps, no healing, no trade. It doesn't cut meat, step into mirrors, pull statues or stand in the light.
- **The teams** are 24 for each big fight. They are the ones that get there in the simulator (`bosses.py 24 --kind typical --rule misses --save`), with its health, attack and classes, and four people. Everyone holds plain steel, and what better weapons would add is in their strength.
- **The rivals** are the game's own, who plan together, on the real stages.
- **The Old Champion** is the strongest fighter of another team that got to the last fight.
- **Control:** the Collector, whose numbers were set before and with another, better player ([CIRCUIT_1_REAL.md](CIRCUIT_1_REAL.md)).
- **What varied:** only the numbers in the table above. While tuning, 24 fights each. The final numbers are 48 each, half of them on dice that the tuning never saw.
- **Margin:** about ±14 points on 48 fights and ±20 on 24. So two bosses 15 points apart may be equally hard.
- **What counts as balanced:** the better player beats the Collector 85% of the time in the first circuit, with a decent team. This simple one does it @CONTROL@. So a boss is fine if the simple player wins about as often as against the Collector.

## Blind spots

- **No stage helps this player,** and most of them can hurt it. A person who uses the meat, the mirrors, the light and the statues wins more.
- **The gap between this player and a good one is only known for the Collector in the first circuit.** It may be bigger for the Twins, who ask for a plan, and smaller for the Beast Pit.
- **Later circuits lean on the simulator's teams.** Nobody has played nine bouts in a row in the real game yet. Real teams there may be stronger or weaker.
- **Only typical teams.** No Warlord alone, no Beastmaster and no Crowdpleaser.
- **The Old Champion was always a very strong one,** and fights with ten of the powers they could have.
