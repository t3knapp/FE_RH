# What the class simulations found, 2026-12-29

The proposed arena classes, played by `devtools/fightsim/classes.py`. One fighter changes class while three random teammates of the same level, the rivals, the tiles and the dice stay the same. Rivals are evened out so an average team wins about 65%. **Average** below means that figure. Your side is played by a computer that thinks ahead. Nobody has played this by hand.

## Who wins more

Points above or below the average, for all fighters that start as each class. Margins: about 4 for one fighter at level 1, 7 at level 3, 8 at level 6 and 10 at level 9. A row averages 3 to 12 such fighters.

| Starter | Level 1 | Level 3 | Level 6 | Level 9 |
|---|---|---|---|---|
| Hexer | +21 | +18 | +14 | +12 |
| Enchanter | +14 | +14 | +20 | +17 |
| Mage | +5 | +8 | +14 | +11 |
| Trapper | +2 | +3 | +1 | -1 |
| Shield | +2 | -11 | -15 | -8 |
| Crusher | -4 | -8 | -12 | -7 |
| Surgeon | -6 | -5 | -2 | -10 |
| Archer | -6 | -1 | -5 | +1 |
| Spear | -12 | -8 | -10 | -10 |
| Blade | -16 | -10 | -5 | -6 |

**Whom you recruit matters far more than what they become.** Compared with its starter's other choices, no promoted class averages more than 5 points better or worse at levels 6 and 9, bar one. The Mage Knight keeps standing out (+5 to +8 at every level).

**With rivals who resist magic as well as steel** (`--ward 1`), Hexer and Enchanter stay 12 to 22 points ahead at levels 1, 3 and 6. The Mage drops to -3, +2 and +10. So the first two are strong for what they do, and part of the Mage's lead is only the rivals' resistance, which no document sets.

## The worries, one by one

| Worry | Answer |
|---|---|
| Necromancer's extra body | Not too strong. No clear lead over the same starter's other choices, at level 3, 6 or as a legend |
| Assassin's extra turn | Not too strong, alone or with Swordmaster (62% at level 6, about average) |
| General's legend | A real step, +15 over the same fighter without it, but only brings a weak class up to average |
| Sage with Druid on a Hexer | No better than other Hexers at level 6. With the Druid's legend, 86 to 94%, among the best |
| Mage Knight's legend | **Too strong.** 84 to 98% won, and with most mixes almost nobody lost. Without undoing it still wins 80 to 98%, but loses 1 to 2 fighters a fight |
| Warrior with Berserker for a Warlord | Doesn't work. Alone 3%, with one helper 13 to 18%. Swordmaster with Assassin: 15 to 23% and 36 to 39%. These rivals are tuned for full teams, so only compare the two |
| The 75% ceiling on criticals | Makes no difference, even with 30 extra chance for the whole team from a past. Harmless to keep |
| A second power at level 6, against only its stats | +4.5 ±1.3 on average. Mage Knight +13, Warrior, General and Paladin nothing |
| The legend power, against only its stats | +6 ±2 on average. Mage Knight +19, General +15, Druid +13, Hero, Sage and Assassin next to nothing |

## From weak to monster

One fighter alone against ordinary first-circuit gladiators, 120 fights each:

| Level | One | Two | Three | Four |
|---|---|---|---|---|
| 1 | 52% | 1% | 0% | 0% |
| 3 | 100% | 89% | 58% | 31% |
| 6 | 100% | 100% | 100% | 100% |
| 9 | 100% | 100% | 100% | 100% |

**The rivals have to keep up.** To make fights close, rivals needed 1.46 times their written strength at level 3, 1.63 at level 6 and 1.65 at level 9, and only 0.87 at level 1.

## Changes tried at level 1

240 fights each, about 6 points of error, average 65%.

| Change | Won |
|---|---|
| Hexer as written | 85% |
| Cracked armor takes 3, not 5 | 81% |
| Any single curse only | 70 to 84% |
| Curses last one turn | 82% |
| **Curse or attack, not both** | **74%** |
| Enchanter as written | 78% |
| No +2 damage | 78% |
| **Enchant or attack, not both** | **64%** |
| Blade as written | 49% |
| Blade with +30 critical chance instead of +10 | 52% |
| Blade with 2 more Pow | 57% |
| **Blade with 2 more Pow and 3 more HP** | **66%** |
| Spear as written | 53% |
| **Spear with 2 more Pow** | **64%** |

## What to keep in mind

- Fixed trick damage (spikes 9, burning 5, undoing 14) comes from the Dirty Tricks set and does not grow.
- Not simulated: weapons from promotions, gear, pasts, houses, pits, more than one fight in a row.
- Shield depends on where people stand. Teaching the computer to stand beside one was worth about 7 points, so a person may get more out of it.
- Wyvern Lord only loses here: there are no pits to fly over.
- Readings where a rule was open are marked `*` in `classes.py`. The main ones: moves are one tile less than in the library, a Mage's own burn does not count toward undoing, a Sage legend's patch takes half damage, and a snared rival can still hit whoever is in reach.
