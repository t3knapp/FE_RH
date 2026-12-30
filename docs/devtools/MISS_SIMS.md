# Hits that can miss

2026-12-30. Tyler: "You should be able to miss", and "let's lean on the FE feeling for hit and miss % to start". Every simulation before this had a graze, half damage on a bad roll. What moves now that a miss does nothing? From `python3 mastery.py --rule misses` and `python3 bosses.py --rule misses` in `devtools/fightsim`.

**The rule:** the weapon's hit, plus twice the attacker's skill, minus twice the target's speed, 15 more for the winning weapon of the triangle and 15 less for the losing one. Kept between 0 and 100, and rolled the game's way, as the average of two numbers. Steel sword 75, lance and bow 70, axe 65, magic 90 (Fire). Someone off balance, held or frozen can't be missed. This is B81 in [DESIGN.md](../DESIGN.md).

## What it feels like

**About one hit in seven misses:** yours land 90% of the time in fight 3, 87% in fight 6 and 85% in fight 9. The rivals' land 87%, 83% and 84%.

**Rivals need almost the same strength as before.** Losing the graze costs both sides about the same.

| Fight | 1 | 2 | **3** | 4 | 5 | **6** | 7 | 8 | **9** |
|---|---|---|---|---|---|---|---|---|---|
| Grazes | 0.62 | 0.76 | **1.42** | 1.17 | 1.48 | **1.67** | 1.4 | 1.29 | **1.58** |
| Misses | 0.64 | 0.83 | **1.44** | 1.23 | 1.48 | **1.67** | 1.33 | 1.26 | **1.6** |

## Whole runs

400 runs a row, without the bosses' own rules.

| | With grazes | With misses |
|---|---|---|
| Finished, no mastery | 43% | 48% |
| Finished, with mastery | 52% | 57% |
| **What mastery adds** | +9 ±6 | **+9 ±5** |
| New class weapon with 2 fights of practice: who uses it, of those with a choice | 53% | 54% |
| Finished, with that | 53% | 56% |

**Everything about mastery holds.** Don't read the 5 points between the columns as "misses are easier": the rivals were tuned again in between, and tuning is only good to a few points.

**Always hitting someone off balance makes no difference to a run:** 48% finish either way (0 ±6). So the rule in the design costs nothing: a setup always pays off. Without it, a paid critical could miss, and 3 roar would be gone.

## The perks

Fights 6 and 9, 300 of each, as in [MASTERY_SIMS.md](MASTERY_SIMS.md).

| Perk | It adds, with grazes | It adds, with misses | With the +2, with misses |
|---|---|---|---|
| Swords, +10 critical | +4 ±4 | +5 ±3 | +10 ±4 |
| Bows, ignore 3 defense | +10 ±4 | +9 ±4 | +10 ±4 |
| **Lances, hit the rival behind too** | +7 ±3 | **+5 ±3** | **+9 ±4** |
| Lances, +5 hitting back | 0 ±3 | -2 ±2 | +2 ±3 |
| Lances, strike an attacker first | +5 ±3 | +2 ±3 | +6 ±4 |
| **Axes, shove** | +5 ±4 | **-2 ±3** | +4 ±4 |

- **The new lance perk still works,** and puts lances level with swords and bows.
- **The axe's shove has stopped helping,** and shoving is out of version 1 anyway. Axes also miss the most, with 65 hit.

**An axe perk that adds hit works.** 400 of each fight, same teams and dice:

| Axe perk | Won | It adds | With the +2 |
|---|---|---|---|
| None | 80% | | +6 ±3 |
| Shove | 78% | -2 ±3 | +3 ±3 |
| **+10 hit** | **86%** | **+6 ±3** | **+11 ±3** |
| +15 hit | 91% | +10 ±3 | +16 ±3 |
| +20 hit | 92% | +11 ±3 | +17 ±3 |

**So +10 hit,** which puts axes level with swords (+10), bows (+10) and lances (+9). With 15 they would be clearly ahead.

## The bosses

The same 150 teams of each kind as in [BOSS_SIMS.md](BOSS_SIMS.md), and 70 lone Warlords at fight 9. Each boss was matched again to the ordinary fight for typical teams. Fights won with the noble alive, with the change from grazes in brackets:

| | Fight | Typical | Poorly built | Crowdpleaser | Lone Warlord |
|---|---|---|---|---|---|
| Ordinary big fight | 3 | 88% (+2) | 77% (+2) | 71% (+4) | 21% (+6) |
| Beast Pit | 3 | 85% (+2) | 77% (+2) | 63% (-1) | **7%** (+4) |
| Collector | 3 | 85% (-9) | 77% (-8) | 79% (+1) | 23% (-2) |
| Ordinary big fight | 6 | 83% (+4) | 63% (+5) | 67% (+2) | 62% (+11) |
| Collector | 6 | 87% (+2) | 73% (+12) | 77% (+6) | 51% (+11) |
| Twins | 6 | 87% (+12) | 63% (+8) | 89% (+10) | **45%** (-4) |
| Favorite | 6 | 90% (+13) | 73% (+24) | 77% (+5) | 63% (+17) |
| Ordinary big fight | 9 | 77% (+4) | 62% (+15) | 61% (0) | 73% (+2) |
| Twins | 9 | 79% (+4) | 61% (+11) | 70% (-4) | 64% (+1) |
| Favorite | 9 | 79% (+6) | 57% (+18) | 67% (+6) | 70% (+9) |
| Old Champion, as written | 9 | 93% (-3) | 83% (+4) | 79% (-4) | 86% (+3) |

- **The Twins are now unfair to a Warlord alone in fight 6:** 45% won, where an ordinary fight is 62% (-17 ±9). With grazes it was even. One miss, and the other Twin is back up, so those fights drag on for nearly 8 turns.
- **Checked again with new dice,** 450 fights at fight 6 and 420 at fight 9, by the same lone Warlords:

| | Fight 6 | Against ordinary | Fight 9 | Against ordinary |
|---|---|---|---|---|
| Ordinary big fight | 59% | | 72% | |
| Collector | 51% | -7 ±5 | | |
| **Twins** | **45%** | **-13 ±5** | 63% | -9 ±5 |
| Favorite | 58% | 0 ±5 | 73% | +1 ±5 |

  21% of the Twins fights in fight 6 never end within 20 turns, which counts as not won. **So a Warlord alone shouldn't meet them there.** The margins treat every fight as its own, though each team fought three to six times, so they are a little wider than shown.
- **Everything else said about the bosses holds.** The Beast Pit is still close to hopeless for a Warlord alone, and no boss singles out a poorly built team.
- **The Old Champion still needs help, a little more than before.** Won, against 79% for the ordinary fight: 95% as written, 89% with twice the health, 86% with twice the health and 6 more attack (+7 ±5).
- **Racing the Collector still doesn't pay:** between -3 and +3 points, all inside the margin, with weapons as written or sooner.
- **Hiding two turns still loses fights against every boss:** from 15 points against the Twins in fight 6 to 50 against the Favorite in fight 9. The Favorite still punishes it most.

## How it was tested

- **Control:** in each table the same runs, teams and rivals with and without the one thing named. Between the two columns the hit rule and the rivals' strength both change, so compare what each thing adds, not the totals.
- **What balanced means here:** rivals tuned so that a typical team without mastery wins about 95% of ordinary fights and 80% of the big ones. For perks, that the four weapons gain about the same.
- **The computer** plays each turn through the rivals' reply, counts the chance to miss, and plans no further.
- **What it can't show:** luck, terrain, weapon weight and rank are left out. Every weapon has the hit of steel, so a silver weapon's 5 more isn't there. How a miss feels is for the playable version.
- **Still on grazes:** `runs.py`, the Chants, the Past Lives, the Beastmaster and everything older.
