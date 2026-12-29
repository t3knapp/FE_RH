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

## Second round: the changed classes and the support Lord

Played with the class thread's newer working numbers (Blade 19 HP and 5 Pow, Spear 6 Pow, Hexer and Enchanter do a trick or attack). Tyler has not ruled on any of this.

**Fixes for weak and strong powers.** They are switches on `ClassFight`.

| Fix | Result |
|---|---|
| Warrior +3 per rival, General takes 2 less, Paladin rides its full 7 again, as the second class at level 6 | Together +3 ±3 over having only the stats, up from nothing (-1 ±3). General about +6, Paladin +3, Warrior +2, each ±4 to 6, so a small step |
| The same three as first pick at level 3 | None becomes the best pick of its starter for certain. Paladin on a Shield comes closest at 66%, against 57% for General and Great Knight (±9) |
| Mage Knight legend: three elements with the first hit each turn only | Barely helps, 89% on average against 91% |
| **Mage Knight legend: two elements, first hit only** | **78%, level with the same fighters taking their other legend (80%)**, and 75% with no legend at all |

**Trick or attack.** The computer curses 76% of the time as a level 1 Hexer (52 to 78% later) and enchants 45% of the time as a level 1 Enchanter (18 to 46% later). Hexers win 81% and Enchanters 70% at level 1, average 65%.

**The support Lord.** One fighter is the Lord and lends the trick or power to teammates in the eight tiles around. A fight counts as won only if the Lord lives. Compared with the same Lord lending nothing.

| Trick at level 1 | Lends nothing | Lends | Gain |
|---|---|---|---|
| Shield | 54% | 74% | +20 ±8 |
| Trapper | 50% | 64% | +14 ±8 |
| Hexer | 70% | 81% | +10 ±7 |
| Crusher | 40% | 48% | +9 ±7 |
| Surgeon | 47% | 56% | +8 ±8 |
| Enchanter | 69% | 76% | +6 ±7 |
| Blade | 35% | 40% | +6 ±8 |
| Archer | 36% | 36% | 0 ±7 |
| Spear | 51% | 51% | 0 ±7 |
| Mage | 57% | 56% | -2 ±7 |

| Class at level 3 | Lends nothing | Lends | Gain |
|---|---|---|---|
| General | 43% | 70% | +27 ±11 |
| Sniper | 57% | 76% | +19 ±11 |
| Hero | 40% | 52% | +12 ±8 |
| Mage Knight | 75% | 86% | +11 ±7 |
| Great Knight | 45% | 55% | +10 ±5 |
| Sage | 65% | 74% | +9 ±6 |
| Necromancer | 66% | 75% | +8 ±7 |
| Bishop | 49% | 57% | +8 ±10 |
| Rogue | 45% | 53% | +8 ±11 |
| Berserker | 34% | 41% | +7 ±5 |
| Warrior | 34% | 41% | +7 ±5 |
| Paladin | 55% | 61% | +6 ±5 |
| Wyvern Lord | 41% | 46% | +4 ±5 |
| Ranger | 47% | 51% | +4 ±6 |
| Swordmaster | 49% | 54% | +4 ±6 |
| Druid | 68% | 72% | +4 ±7 |
| Assassin | 50% | 53% | +3 ±5 |
| Valkyrie | 55% | 56% | +1 ±5 |

At level 6, over all 60 builds: lending nothing 61%, the first power 66% (+6 ±2), both powers 69% (+9 ±2). Both beat one by 3 ±2, so lending both is not too strong. Shared Necromancer and shared Assassin are not too strong either.

The Lord is a target here: rivals are greedy, and the computer pulls teammates toward the Lord with a rule of thumb, so a person may get more out of it.

## Third round: Valkyrie, Mage Knight and enchantments

The numbers of the second round are in the class library and are the simulator's defaults now, and so are the two changes marked in bold here. Rivals at levels 6 and 9 were made a little weaker to match (1.6, from 1.63 and 1.65), after the runs below.

| Change | Result |
|---|---|
| Enchantments last 3 hits, not 2 | Nothing measurable: +1 ±3, +2 ±2 and -2 ±2 at levels 1, 3 and 6, and no more enchanting than before |
| **Valkyrie: teammates beside them always hit 3 harder** | Lent by the support Lord +5 ±6 over lending nothing, against -2 ±6 for the older power. No stronger as an ordinary pick (60% both ways, ±6). As a legend 60%, against 57% for the other legend (±5) |
| The same with 2 harder | Lent, -2 ±6 |
| **Mage Knight: only the first hit each turn carries an element** | On a Mage 73%, down from 85%, beside Druid 72% and Sage 68%. On an Enchanter 78%, down from 82%, still ahead of Sage (69%) and Valkyrie (64%). As a second class +5 ±5, was +14. Lent +8 ±5, was +11 |
| Every hit, but never the same element twice running on one rival | Hardly weaker: 82% on both starters |

The Mage Knight's legend was not replayed after the last change. It can only have become weaker than the 78% above.

## The Beastmaster

A random Lord with three random beasts, in the same fights as that Lord with three random people. A fight counts as won only if the Lord lives. 200 fights a row at levels 1 and 3, 120 at level 6. Rules: `docs/arena/HOUSES.md`, section 3.

**The beasts are far too weak as written.**

| Level | Three people | Claws as written | Claws that keep up |
|---|---|---|---|
| 1 | 53% | 3: **12%** | 7: 50% (6: 42%, 8: 58%) |
| 3 | 52% | 5: **33%** (8: 42%) | 10: 49% (13: 60%) |
| 6 | 52% | 5: **25%** (8: 41%) | 10 to 13: 46 to 55% |

Error about 9 points, 11 at level 6. People hold a plain weapon, worth 5, at every level here. If they carry better ones by level 3 or 6, beasts need even more.

**Eating off the sand doesn't snowball.** A pack eats about 1.4 weapons a fight, but healing a third of their health adds only 2 ±5 at level 1 and at level 3 with claws that keep up, and nothing measurable as written. Most fights are decided in four turns.

**Forms at level 3** (claws 10, the first beast gets each form in turn): Spitter 60% is the only one that stands out, +9 ±6 over the average. Pinner 52%, Turncoat 52%, Leech 52%, Brute 50%, Venomous 50%, Shellcracker 49%, Frenzied 48%, Runed 46%, all within the error.

**Beasts at level 1** (claws 7): Horned 62% and Eye 58% lead, Dead one 55%, Hound 50%, Spider 48%, Winged 47%, Bones 42%. Error 6 points. Winged has no pits to fly over here.

**Example packs,** with claws as written: Feeding Frenzy 24% and 25% at levels 3 and 6, Slow Death 26% and 28%, Raid 29% and 18%. None runs away. They need another look once claws are fixed.

Readings: a weapon that heals is any fallen rival's, and is gone once eaten. The Dead one gets up at once, where it fell. The Eye reaches one or two tiles. Slowing and poison don't count as troubles that undo a rival. Not simulated: feeding from the Lord's hand, claws growing in a fight, gear, pasts, pits.

### Replayed with stronger claws

Claws are now 7, 10 and 13 for common, uncommon and rare, and a Spitter does 2 less damage on the tiles only it reaches. These are the defaults in `beasts.py`. The runs above used the older numbers.

| Pack | Level 3 | Level 6 |
|---|---|---|
| Feeding Frenzy | 50% | 56% |
| Slow Death | 50% | 46% |
| Raid | 52% | **38%** |

Error 5 points at level 3 and 7 at level 6, against the average of the three. At level 6 the Frenzy pulls ahead and the Raid falls behind.

**Forms at level 3** are now even: 48 to 55%, all within the error, the Spitter at 53%. **At level 6,** with a random second form, the Spitter leads by a little (51%, +8 ±7), and Leech (35%), Venomous (38%) and Turncoat (38%) trail. The average is 43%.

**Level 6 against people** depends on what people carry:

| People's weapons | Three people | Beasts, claws 10 | Beasts, claws 13 |
|---|---|---|---|
| Plain, 5 | 57% | 46% (-11 ±10) | 60% (+3 ±10) |
| Steel, 8, against rivals made 6% tougher to match | 51% | 28% (-24 ±9) | 38% (-14 ±9) |

## What to keep in mind

- Fixed trick damage (spikes 9, burning 5, undoing 14) comes from the Dirty Tricks set and does not grow.
- Not simulated: weapons from promotions, gear, pasts, houses, pits, more than one fight in a row.
- Shield depends on where people stand. Teaching the computer to stand beside one was worth about 7 points, so a person may get more out of it.
- Wyvern Lord only loses here: there are no pits to fly over.
- Readings where a rule was open are marked `*` in `classes.py`. The main ones: moves are one tile less than in the library, a Mage's own burn does not count toward undoing, a Sage legend's patch takes half damage, and a snared rival can still hit whoever is in reach.
