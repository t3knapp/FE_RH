# Classes

Every class slot in the game, read from Tyler's clean US copy. Full records, one per class, are in `data/classes.json`. How the numbers are used is in [stats.md](stats.md).

## The short version

- The game has 127 class slots and all 127 hold something. Saves store the class in 7 bits, so 127 is also the limit: a new class has to take over a slot, or the save format has to change.
- 12 slots are never used anywhere in the normal game: Mercenary F (16), Hero F (18), Wyvern Rider F (32), Wyvern Lord F (34), Shaman F (46), Druid F (48), Summoner F (50), Bard (70), Prince (story) (117), Queen (second) (118), No name (119), Fallen prince (story) (120). Seven of them are second copies of a class for women that no character can reach. They still have full stats, and five of the seven share the men's battle art; Shaman F and Druid F have their own. Shaman F's promotions also point at the men's Druid and Summoner.
- Priest, Cleric and Troubadour have battle art for staves and for standing unarmed, but none for attacking. Dancer has one set of art, listed for all magic, and no weapon rank.
- Bard, Fleet, Phantom and both Gorgon Eggs have no battle art at all. Phantoms fight on the map only.
- "Tier 1" and "super" trainees come from the hidden third choice when Ross, Ewan or Amelia first promotes. It opens once both Eirika's and Ephraim's stories have been finished on that save.

Pow is Strength or Magic. The game has one number for both. Gains are what a unit receives on promoting **into** that class. Every class caps luck at 30. "Player, by promotion" counts the villains and royals who join only after the story ends.

## Base classes

### Role, weapons and promotion

| ID | Class | Weapon ranks | Skills | Weak as | Moves as | Promotes to | With | Used by |
|---|---|---|---|---|---|---|---|---|
| 1 | Lord (Ephraim) | Lance D | - | - | foot+ | Great Lord (Ephraim) | Solar Brace | player: Ephraim |
| 2 | Lord (Eirika) | Sword E | - | - | foot+ | Great Lord (Eirika) | Lunar Brace | player: Eirika |
| 5 | Cavalier M | Sword E, Lance D | moves again after acting | horse | horse | Paladin M, Great Knight M | Knight Crest, Master Seal | player: Forde, Franz, Kyle; story enemy; arena opponent |
| 6 | Cavalier F | Sword E, Lance D | moves again after acting | horse | horse | Paladin F, Great Knight F | Knight Crest, Master Seal | player, by promotion |
| 9 | Knight M | Lance D | - | - | armor | General M, Great Knight M | Knight Crest, Master Seal | player: Gilliam; story enemy; arena opponent |
| 10 | Knight F | Lance D | - | - | armor | General F, Great Knight F | Knight Crest, Master Seal | player, by promotion |
| 13 | Thief | Sword E | Steal, uses lockpicks, sees further in fog | - | thief | Assassin M, Rogue | Master Seal, Ocean Seal | player: Colm; story enemy; arena opponent |
| 14 | Manakete (spare) | none | - | - | flying | - | - | map picture only (dragon form) |
| 15 | Mercenary M | Sword D | - | - | foot | Hero M, Ranger M | Hero Crest, Master Seal | player: Gerik; story enemy; arena opponent |
| 16 | Mercenary F | Sword D | - | - | foot | Hero F, Ranger F | Hero Crest, Master Seal | never used |
| 19 | Myrmidon M | Sword D | - | - | foot | Assassin M, Swordmaster M | Hero Crest, Master Seal | player: Joshua; story enemy; arena opponent |
| 20 | Myrmidon F | Sword D | - | - | foot | Assassin F, Swordmaster F | Hero Crest, Master Seal | player: Marisa; story enemy |
| 25 | Archer M | Bow D | can use ballistae | - | foot | Sniper M, Ranger M | Orion's Bolt, Master Seal | story enemy; arena opponent |
| 26 | Archer F | Bow D | can use ballistae | - | foot | Sniper F, Ranger F | Orion's Bolt, Master Seal | player: Neimi |
| 31 | Wyvern Rider M | Lance D | moves again after acting | wyvern | flying | Wyvern Lord M, Wyvern Knight M | Elysian Whip, Master Seal | player: Cormag; story enemy; arena opponent |
| 32 | Wyvern Rider F | Lance D | moves again after acting | wyvern | flying | Wyvern Lord F, Wyvern Knight F | Elysian Whip, Master Seal | never used |
| 37 | Mage M | Anima D | - | - | mage | Sage M, Mage Knight M | Guiding Ring, Master Seal | player, by promotion; story enemy; arena opponent |
| 38 | Mage F | Anima D | - | - | mage | Sage F, Mage Knight F | Guiding Ring, Master Seal | player: Lute |
| 45 | Shaman M | Dark D | - | - | mage | Druid M, Summoner M | Guiding Ring, Master Seal | player: Knoll; story enemy; arena opponent |
| 46 | Shaman F | Dark D | - | - | mage | Druid M, Summoner M | Guiding Ring, Master Seal | never used |
| 60 | Manakete (Myrrh) | none | - | - | flying | - | - | player: Myrrh |
| 63 | Fighter | Axe D | - | - | fighter | Hero M, Warrior | Hero Crest, Master Seal | player: Garcia; story enemy; arena opponent |
| 65 | Brigand | Axe D | - | - | brigand | Warrior, Berserker | Master Seal, Ocean Seal | story enemy; arena opponent |
| 66 | Pirate | Axe D | - | - | pirate | Warrior, Berserker | Master Seal, Ocean Seal | player, by promotion; story enemy; arena opponent |
| 68 | Monk | Light E | - | - | mage | Bishop M, Sage M | Guiding Ring, Master Seal | player: Artur; story enemy |
| 69 | Priest | Staff D | - | - | mage | Bishop M, Sage M | Guiding Ring, Master Seal | player: Moulder; story enemy |
| 70 | Bard | none | Play | - | foot | - | - | never used |
| 72 | Pegasus Knight | Lance D | moves again after acting | pegasus | flying | Falcon Knight, Wyvern Knight F | Elysian Whip, Master Seal | player: Tana, Vanessa; story enemy; arena opponent |
| 74 | Cleric | Staff D | - | - | mage | Bishop F, Valkyrie | Guiding Ring, Master Seal | player: Natasha |
| 75 | Troubadour | Staff D | moves again after acting | horse | horse | Valkyrie, Mage Knight F | Guiding Ring, Master Seal | player: L'Arachel; story enemy |
| 77 | Dancer | none | Dance | - | foot | - | - | player: Tethys |
| 78 | Soldier | Lance E | - | - | foot | - | - | story enemy; arena opponent |
| 80 | Fleet | Bow C | - | - | pirate | - | - | story enemy |
| 81 | Phantom | Axe C | - | - | flying | - | - | made by Summon |

### Base stats

| Class | HP | Pow | Skl | Spd | Def | Res | Con | Mov | Exp power |
|---|---|---|---|---|---|---|---|---|---|
| Lord (Ephraim) | 18 | 6 | 6 | 7 | 6 | 0 | 8 | 5 | 3 |
| Lord (Eirika) | 16 | 4 | 8 | 9 | 3 | 1 | 5 | 5 | 3 |
| Cavalier M | 20 | 5 | 2 | 5 | 6 | 0 | 9 | 7 | 3 |
| Cavalier F | 18 | 5 | 3 | 3 | 6 | 0 | 9 | 7 | 3 |
| Knight M | 17 | 5 | 2 | 0 | 9 | 0 | 13 | 4 | 3 |
| Knight F | 16 | 4 | 3 | 1 | 8 | 1 | 10 | 4 | 3 |
| Thief | 16 | 3 | 1 | 9 | 2 | 0 | 6 | 6 | 2 |
| Manakete (spare) | 12 | 0 | 0 | 2 | 2 | 2 | 5 | 8 | 2 |
| Mercenary M | 18 | 4 | 8 | 8 | 4 | 0 | 9 | 5 | 3 |
| Mercenary F | 16 | 3 | 5 | 6 | 2 | 0 | 8 | 5 | 3 |
| Myrmidon M | 16 | 4 | 9 | 9 | 2 | 0 | 8 | 5 | 3 |
| Myrmidon F | 15 | 3 | 9 | 10 | 1 | 1 | 5 | 5 | 3 |
| Archer M | 18 | 4 | 3 | 3 | 3 | 0 | 7 | 5 | 3 |
| Archer F | 17 | 3 | 3 | 4 | 3 | 0 | 5 | 5 | 3 |
| Wyvern Rider M | 20 | 7 | 3 | 5 | 8 | 0 | 10 | 7 | 3 |
| Wyvern Rider F | 19 | 6 | 5 | 5 | 7 | 0 | 9 | 7 | 3 |
| Mage M | 16 | 1 | 2 | 3 | 3 | 3 | 6 | 5 | 3 |
| Mage F | 16 | 1 | 3 | 2 | 2 | 4 | 3 | 5 | 3 |
| Shaman M | 16 | 2 | 1 | 2 | 2 | 4 | 7 | 5 | 3 |
| Shaman F | 15 | 3 | 1 | 1 | 1 | 5 | 3 | 5 | 3 |
| Manakete (Myrrh) | 12 | 0 | 0 | 2 | 2 | 2 | 5 | 6 | 2 |
| Fighter | 20 | 5 | 2 | 4 | 2 | 0 | 11 | 5 | 3 |
| Brigand | 20 | 5 | 1 | 5 | 3 | 0 | 12 | 5 | 3 |
| Pirate | 19 | 4 | 2 | 6 | 3 | 0 | 10 | 5 | 3 |
| Monk | 18 | 1 | 1 | 2 | 1 | 5 | 6 | 5 | 3 |
| Priest | 18 | 1 | 1 | 2 | 1 | 5 | 5 | 5 | 2 |
| Bard | 14 | 1 | 2 | 7 | 1 | 0 | 6 | 5 | 2 |
| Pegasus Knight | 14 | 4 | 5 | 5 | 3 | 2 | 5 | 7 | 3 |
| Cleric | 16 | 1 | 2 | 2 | 0 | 6 | 4 | 5 | 2 |
| Troubadour | 15 | 1 | 1 | 3 | 2 | 5 | 5 | 6 | 2 |
| Dancer | 14 | 1 | 2 | 7 | 0 | 1 | 4 | 5 | 2 |
| Soldier | 20 | 3 | 0 | 1 | 0 | 0 | 6 | 5 | 2 |
| Fleet | 19 | 1 | 1 | 2 | 5 | 0 | 25 | 3 | 3 |
| Phantom | 1 | 5 | 2 | 4 | 0 | 0 | 11 | 5 | 3 |

### Growth rates (percent per level, used by generic enemies)

| Class | HP | Pow | Skl | Spd | Lck | Def | Res |
|---|---|---|---|---|---|---|---|
| Lord (Ephraim) | 90 | 45 | 40 | 45 | 40 | 15 | 15 |
| Lord (Eirika) | 90 | 45 | 40 | 45 | 40 | 15 | 20 |
| Cavalier M | 75 | 35 | 40 | 28 | 30 | 15 | 15 |
| Cavalier F | 75 | 35 | 40 | 28 | 30 | 15 | 15 |
| Knight M | 80 | 40 | 30 | 15 | 25 | 28 | 20 |
| Knight F | 80 | 40 | 30 | 15 | 25 | 28 | 20 |
| Thief | 50 | 5 | 45 | 40 | 40 | 5 | 20 |
| Manakete (spare) | 95 | 40 | 30 | 20 | 25 | 0 | 10 |
| Mercenary M | 80 | 40 | 40 | 32 | 30 | 18 | 20 |
| Mercenary F | 80 | 40 | 40 | 32 | 30 | 18 | 30 |
| Myrmidon M | 70 | 35 | 40 | 40 | 30 | 15 | 20 |
| Myrmidon F | 70 | 35 | 40 | 40 | 30 | 15 | 20 |
| Archer M | 70 | 35 | 40 | 32 | 35 | 15 | 15 |
| Archer F | 70 | 35 | 40 | 32 | 35 | 15 | 20 |
| Wyvern Rider M | 80 | 45 | 35 | 30 | 25 | 25 | 15 |
| Wyvern Rider F | 80 | 45 | 35 | 30 | 25 | 25 | 17 |
| Mage M | 55 | 55 | 40 | 35 | 20 | 5 | 30 |
| Mage F | 55 | 55 | 40 | 35 | 20 | 5 | 40 |
| Shaman M | 50 | 50 | 32 | 30 | 20 | 10 | 30 |
| Shaman F | 50 | 45 | 32 | 30 | 20 | 10 | 40 |
| Manakete (Myrrh) | 95 | 40 | 30 | 20 | 25 | 0 | 10 |
| Fighter | 85 | 55 | 35 | 30 | 15 | 15 | 15 |
| Brigand | 82 | 50 | 30 | 20 | 15 | 10 | 13 |
| Pirate | 75 | 50 | 35 | 25 | 15 | 10 | 13 |
| Monk | 50 | 30 | 35 | 32 | 45 | 8 | 40 |
| Priest | 50 | 30 | 35 | 32 | 45 | 8 | 50 |
| Bard | 45 | 45 | 30 | 60 | 70 | 0 | 13 |
| Pegasus Knight | 65 | 35 | 40 | 40 | 35 | 12 | 35 |
| Cleric | 50 | 30 | 35 | 32 | 45 | 8 | 50 |
| Troubadour | 50 | 25 | 35 | 55 | 45 | 12 | 40 |
| Dancer | 45 | 45 | 30 | 60 | 70 | 0 | 13 |
| Soldier | 80 | 50 | 30 | 20 | 25 | 12 | 15 |
| Fleet | 75 | 35 | 40 | 32 | 15 | 15 | 15 |
| Phantom | 0 | 55 | 35 | 45 | 50 | 15 | 15 |

### Caps

| Class | HP | Pow | Skl | Spd | Def | Res | Con |
|---|---|---|---|---|---|---|---|
| Lord (Ephraim) | 60 | 20 | 20 | 20 | 20 | 20 | 20 |
| Lord (Eirika) | 60 | 20 | 20 | 20 | 20 | 20 | 20 |
| Cavalier M | 60 | 20 | 20 | 20 | 20 | 20 | 25 |
| Cavalier F | 60 | 20 | 20 | 20 | 20 | 20 | 25 |
| Knight M | 60 | 20 | 20 | 20 | 20 | 20 | 20 |
| Knight F | 60 | 20 | 20 | 20 | 20 | 20 | 20 |
| Thief | 60 | 20 | 20 | 20 | 20 | 20 | 20 |
| Manakete (spare) | 60 | 20 | 20 | 20 | 20 | 20 | 20 |
| Mercenary M | 60 | 20 | 20 | 20 | 20 | 20 | 20 |
| Mercenary F | 60 | 20 | 20 | 20 | 20 | 20 | 20 |
| Myrmidon M | 60 | 20 | 20 | 20 | 20 | 20 | 20 |
| Myrmidon F | 60 | 20 | 20 | 20 | 20 | 20 | 20 |
| Archer M | 60 | 20 | 20 | 20 | 20 | 20 | 20 |
| Archer F | 60 | 20 | 20 | 20 | 20 | 20 | 20 |
| Wyvern Rider M | 60 | 20 | 20 | 20 | 20 | 20 | 25 |
| Wyvern Rider F | 60 | 20 | 20 | 20 | 20 | 20 | 25 |
| Mage M | 60 | 20 | 20 | 20 | 20 | 20 | 20 |
| Mage F | 60 | 20 | 20 | 20 | 20 | 20 | 20 |
| Shaman M | 60 | 20 | 20 | 20 | 20 | 20 | 20 |
| Shaman F | 60 | 20 | 20 | 20 | 20 | 20 | 20 |
| Manakete (Myrrh) | 60 | 20 | 20 | 20 | 20 | 20 | 20 |
| Fighter | 60 | 20 | 20 | 20 | 20 | 20 | 20 |
| Brigand | 60 | 20 | 20 | 20 | 20 | 20 | 20 |
| Pirate | 60 | 20 | 20 | 20 | 20 | 20 | 20 |
| Monk | 60 | 20 | 20 | 20 | 20 | 20 | 20 |
| Priest | 60 | 20 | 20 | 20 | 20 | 20 | 20 |
| Bard | 60 | 10 | 10 | 30 | 24 | 26 | 20 |
| Pegasus Knight | 60 | 20 | 20 | 20 | 20 | 20 | 25 |
| Cleric | 60 | 20 | 20 | 20 | 20 | 20 | 20 |
| Troubadour | 60 | 20 | 20 | 20 | 20 | 20 | 25 |
| Dancer | 60 | 10 | 10 | 30 | 24 | 26 | 20 |
| Soldier | 60 | 20 | 20 | 20 | 20 | 20 | 20 |
| Fleet | 60 | 20 | 20 | 20 | 30 | 20 | 25 |
| Phantom | 1 | 20 | 20 | 20 | 0 | 0 | 20 |

## Promoted classes

### Role, weapons and promotion

| ID | Class | Weapon ranks | Skills | Weak as | Moves as | Promotes to | With | Used by |
|---|---|---|---|---|---|---|---|---|
| 3 | Great Lord (Ephraim) | Lance C | moves again after acting | horse | horse+ | - | - | player, by promotion |
| 4 | Great Lord (Eirika) | Sword C | moves again after acting | horse | horse+ | - | - | player, by promotion |
| 7 | Paladin M | Sword D, Lance D | moves again after acting | horse | horse+ | - | - | player: Orson, Seth; story enemy; arena opponent |
| 8 | Paladin F | Sword D, Lance D | moves again after acting | horse | horse+ | - | - | player, by promotion |
| 11 | General M | Sword E, Lance C, Axe E | Great Shield | - | armor | - | - | player: Fado; story enemy; arena opponent |
| 12 | General F | Sword E, Lance C, Axe E | Great Shield | - | armor | - | - | player, by promotion |
| 17 | Hero M | Sword C, Axe D | - | - | foot+ | - | - | player: Caellach; story enemy; arena opponent |
| 18 | Hero F | Sword C, Axe D | - | - | foot+ | - | - | never used |
| 21 | Swordmaster M | Sword C | +15 crit | - | foot+ | - | - | player, by promotion; story enemy; arena opponent |
| 22 | Swordmaster F | Sword C | +15 crit | - | foot+ | - | - | player: Ismaire |
| 23 | Assassin M | Sword D | uses lockpicks, sees further in fog, Silencer | - | thief | - | - | player, by promotion |
| 24 | Assassin F | Sword D | uses lockpicks, sees further in fog, Silencer | - | thief | - | - | player, by promotion |
| 27 | Sniper M | Bow C | can use ballistae, Sure Shot | - | foot+ | - | - | player: Innes; story enemy; arena opponent |
| 28 | Sniper F | Bow C | can use ballistae, Sure Shot | - | foot+ | - | - | player, by promotion |
| 29 | Ranger M | Sword D, Bow D | moves again after acting | horse | beast+ | - | - | player: Hayden; story enemy |
| 30 | Ranger F | Sword D, Bow D | moves again after acting | horse | beast+ | - | - | player, by promotion |
| 33 | Wyvern Lord M | Sword D, Lance C | moves again after acting | wyvern | flying | - | - | player: Glen; story enemy; arena opponent |
| 34 | Wyvern Lord F | Sword D, Lance C | moves again after acting | wyvern | flying | - | - | never used |
| 35 | Wyvern Knight M | Lance C | moves again after acting, Pierce | wyvern | flying | - | - | player: Valter; story enemy |
| 36 | Wyvern Knight F | Lance C | moves again after acting, Pierce | wyvern | flying | - | - | player, by promotion |
| 39 | Sage M | Staff D, Anima C, Light D | - | - | mage | - | - | player: Saleh; story enemy; arena opponent |
| 40 | Sage F | Staff D, Anima C, Light D | - | - | mage | - | - | player, by promotion |
| 41 | Mage Knight M | Staff D, Anima C | moves again after acting | horse | horse+ | - | - | player, by promotion; story enemy |
| 42 | Mage Knight F | Staff D, Anima C | moves again after acting | horse | horse+ | - | - | player: Selena; story enemy |
| 43 | Bishop M | Staff C, Light D | Slayer | - | mage | - | - | player: Riev; story enemy; arena opponent |
| 44 | Bishop F | Staff C, Light D | Slayer | - | mage | - | - | player, by promotion |
| 47 | Druid M | Staff E, Anima D, Dark C | - | - | mage | - | - | player, by promotion; story enemy; arena opponent |
| 48 | Druid F | Staff E, Anima D, Dark C | - | - | mage | - | - | never used |
| 49 | Summoner M | Staff E, Dark C | Summon | - | mage | - | - | player, by promotion |
| 50 | Summoner F | Staff E, Dark C | Summon | - | mage | - | - | never used |
| 51 | Rogue | Sword E | Steal, uses lockpicks, sees further in fog, Pick (no lockpick needed) | - | thief | - | - | player: Rennac; story enemy |
| 53 | Great Knight M | Sword E, Lance D, Axe D | moves again after acting | horse | horse+ | - | - | player: Duessel; story enemy |
| 54 | Great Knight F | Sword E, Lance D, Axe D | moves again after acting | horse | horse+ | - | - | player, by promotion |
| 59 | Manakete (Morva) | none | - | - | flying | - | - | story enemy |
| 64 | Warrior | Axe C, Bow E | - | - | fighter | - | - | player, by promotion; story enemy; arena opponent |
| 67 | Berserker | Axe C | +15 crit | - | berserker | - | - | player: Dozla; story enemy; arena opponent |
| 73 | Falcon Knight | Sword E, Lance C | moves again after acting | pegasus | flying | - | - | player: Syrene; story enemy; arena opponent |
| 76 | Valkyrie | Staff D, Light D | moves again after acting | horse | horse+ | - | - | player, by promotion; story enemy; arena opponent |
| 79 | Necromancer | Staff S, Dark S | Summon | - | mage | - | - | player: Lyon; story enemy |

### Base stats

| Class | HP | Pow | Skl | Spd | Def | Res | Con | Mov | Exp power |
|---|---|---|---|---|---|---|---|---|---|
| Great Lord (Ephraim) | 18 | 3 | 3 | 4 | 5 | 0 | 10 | 7 | 3 |
| Great Lord (Eirika) | 18 | 3 | 3 | 4 | 5 | 0 | 7 | 7 | 3 |
| Paladin M | 23 | 7 | 4 | 7 | 8 | 3 | 11 | 8 | 3 |
| Paladin F | 23 | 6 | 6 | 11 | 7 | 6 | 9 | 8 | 3 |
| General M | 21 | 8 | 4 | 3 | 13 | 3 | 15 | 5 | 3 |
| General F | 20 | 8 | 5 | 5 | 11 | 4 | 11 | 5 | 3 |
| Hero M | 22 | 6 | 9 | 10 | 8 | 2 | 11 | 6 | 3 |
| Hero F | 22 | 6 | 10 | 11 | 6 | 3 | 9 | 6 | 3 |
| Swordmaster M | 21 | 6 | 11 | 10 | 5 | 2 | 9 | 6 | 3 |
| Swordmaster F | 19 | 6 | 11 | 12 | 4 | 3 | 7 | 6 | 3 |
| Assassin M | 16 | 3 | 1 | 9 | 2 | 0 | 8 | 6 | 3 |
| Assassin F | 16 | 3 | 1 | 9 | 2 | 0 | 6 | 6 | 3 |
| Sniper M | 21 | 7 | 6 | 5 | 5 | 2 | 8 | 6 | 3 |
| Sniper F | 19 | 6 | 6 | 7 | 5 | 3 | 6 | 6 | 3 |
| Ranger M | 21 | 7 | 6 | 7 | 6 | 3 | 9 | 7 | 3 |
| Ranger F | 21 | 6 | 6 | 7 | 5 | 4 | 8 | 7 | 3 |
| Wyvern Lord M | 25 | 9 | 5 | 7 | 10 | 1 | 11 | 8 | 3 |
| Wyvern Lord F | 24 | 8 | 7 | 7 | 9 | 2 | 10 | 8 | 3 |
| Wyvern Knight M | 20 | 7 | 7 | 8 | 7 | 1 | 10 | 8 | 3 |
| Wyvern Knight F | 19 | 6 | 8 | 9 | 6 | 2 | 9 | 8 | 3 |
| Sage M | 20 | 5 | 4 | 4 | 5 | 5 | 7 | 6 | 3 |
| Sage F | 19 | 4 | 6 | 5 | 3 | 6 | 4 | 6 | 3 |
| Mage Knight M | 20 | 4 | 3 | 5 | 5 | 5 | 8 | 7 | 3 |
| Mage Knight F | 19 | 3 | 5 | 6 | 3 | 6 | 6 | 7 | 3 |
| Bishop M | 21 | 4 | 4 | 4 | 3 | 8 | 7 | 6 | 3 |
| Bishop F | 19 | 4 | 5 | 4 | 2 | 9 | 5 | 6 | 3 |
| Druid M | 19 | 6 | 3 | 4 | 4 | 6 | 8 | 6 | 3 |
| Druid F | 17 | 7 | 3 | 4 | 3 | 7 | 4 | 6 | 3 |
| Summoner M | 18 | 5 | 3 | 4 | 3 | 5 | 8 | 6 | 3 |
| Summoner F | 18 | 5 | 3 | 4 | 3 | 5 | 4 | 6 | 3 |
| Rogue | 16 | 3 | 1 | 9 | 2 | 0 | 7 | 6 | 3 |
| Great Knight M | 21 | 8 | 4 | 6 | 11 | 3 | 13 | 6 | 3 |
| Great Knight F | 20 | 6 | 6 | 7 | 9 | 3 | 10 | 6 | 3 |
| Manakete (Morva) | 20 | 0 | 0 | 2 | 1 | 1 | 25 | 3 | 3 |
| Warrior | 28 | 8 | 5 | 6 | 5 | 0 | 13 | 6 | 3 |
| Berserker | 24 | 7 | 6 | 7 | 6 | 0 | 13 | 6 | 3 |
| Falcon Knight | 20 | 6 | 7 | 7 | 5 | 4 | 6 | 8 | 3 |
| Valkyrie | 19 | 4 | 3 | 5 | 4 | 8 | 6 | 7 | 3 |
| Necromancer | 18 | 9 | 4 | 5 | 3 | 8 | 7 | 6 | 3 |

### Growth rates (percent per level, used by generic enemies)

| Class | HP | Pow | Skl | Spd | Lck | Def | Res |
|---|---|---|---|---|---|---|---|
| Great Lord (Ephraim) | 90 | 45 | 40 | 45 | 40 | 15 | 15 |
| Great Lord (Eirika) | 90 | 45 | 40 | 45 | 40 | 15 | 20 |
| Paladin M | 70 | 25 | 30 | 18 | 25 | 12 | 20 |
| Paladin F | 70 | 25 | 35 | 25 | 25 | 12 | 25 |
| General M | 75 | 30 | 20 | 10 | 20 | 23 | 25 |
| General F | 75 | 30 | 25 | 10 | 20 | 23 | 25 |
| Hero M | 75 | 30 | 30 | 20 | 25 | 20 | 20 |
| Hero F | 75 | 30 | 30 | 20 | 25 | 20 | 20 |
| Swordmaster M | 65 | 25 | 30 | 30 | 25 | 15 | 22 |
| Swordmaster F | 65 | 25 | 30 | 30 | 25 | 15 | 22 |
| Assassin M | 50 | 5 | 45 | 40 | 40 | 5 | 20 |
| Assassin F | 50 | 5 | 45 | 40 | 40 | 5 | 20 |
| Sniper M | 65 | 30 | 30 | 20 | 30 | 15 | 20 |
| Sniper F | 65 | 30 | 30 | 20 | 30 | 15 | 25 |
| Ranger M | 60 | 25 | 30 | 35 | 25 | 15 | 15 |
| Ranger F | 60 | 25 | 30 | 35 | 25 | 15 | 20 |
| Wyvern Lord M | 75 | 40 | 30 | 20 | 20 | 20 | 17 |
| Wyvern Lord F | 75 | 40 | 30 | 20 | 20 | 20 | 17 |
| Wyvern Knight M | 65 | 35 | 30 | 30 | 25 | 15 | 17 |
| Wyvern Knight F | 65 | 35 | 30 | 30 | 25 | 15 | 20 |
| Sage M | 45 | 45 | 30 | 25 | 15 | 10 | 40 |
| Sage F | 45 | 45 | 30 | 25 | 15 | 10 | 40 |
| Mage Knight M | 45 | 40 | 30 | 40 | 30 | 10 | 40 |
| Mage Knight F | 45 | 40 | 30 | 40 | 40 | 10 | 40 |
| Bishop M | 45 | 35 | 25 | 22 | 40 | 8 | 40 |
| Bishop F | 45 | 35 | 25 | 22 | 40 | 8 | 50 |
| Druid M | 45 | 55 | 30 | 25 | 20 | 10 | 35 |
| Druid F | 45 | 55 | 30 | 25 | 20 | 10 | 35 |
| Summoner M | 45 | 50 | 30 | 25 | 20 | 8 | 35 |
| Summoner F | 45 | 50 | 30 | 25 | 20 | 8 | 35 |
| Rogue | 50 | 10 | 45 | 35 | 40 | 5 | 20 |
| Great Knight M | 70 | 30 | 20 | 15 | 20 | 21 | 20 |
| Great Knight F | 70 | 30 | 25 | 20 | 20 | 21 | 22 |
| Manakete (Morva) | 95 | 40 | 30 | 20 | 25 | 0 | 10 |
| Warrior | 80 | 45 | 25 | 20 | 15 | 16 | 17 |
| Berserker | 75 | 50 | 35 | 25 | 15 | 10 | 13 |
| Falcon Knight | 60 | 30 | 30 | 30 | 30 | 12 | 30 |
| Valkyrie | 45 | 35 | 25 | 45 | 40 | 10 | 40 |
| Necromancer | 45 | 55 | 30 | 25 | 20 | 10 | 35 |

### Caps and promotion gains

| Class | HP | Pow | Skl | Spd | Def | Res | Con | Gains HP/Pow/Skl/Spd/Def/Res |
|---|---|---|---|---|---|---|---|---|
| Great Lord (Ephraim) | 60 | 27 | 26 | 24 | 23 | 23 | 25 | +4 / +2 / +3 / +2 / +2 / +5 |
| Great Lord (Eirika) | 60 | 24 | 29 | 30 | 22 | 25 | 25 | +4 / +2 / +2 / +1 / +3 / +5 |
| Paladin M | 60 | 25 | 26 | 24 | 25 | 25 | 25 | +2 / +1 / +1 / +1 / +2 / +1 |
| Paladin F | 60 | 23 | 27 | 25 | 24 | 26 | 25 | +1 / +1 / +1 / +2 / +1 / +2 |
| General M | 60 | 29 | 27 | 24 | 30 | 25 | 25 | +4 / +2 / +2 / +3 / +2 / +3 |
| General F | 60 | 27 | 28 | 25 | 29 | 26 | 25 | +3 / +2 / +3 / +2 / +3 / +3 |
| Hero M | 60 | 25 | 30 | 26 | 25 | 22 | 25 | +4 / +1 / +2 / +2 / +2 / +2 |
| Hero F | 60 | 24 | 30 | 26 | 24 | 24 | 25 | - |
| Swordmaster M | 60 | 24 | 29 | 30 | 22 | 23 | 20 | +5 / +2 / +0 / +0 / +2 / +1 |
| Swordmaster F | 60 | 22 | 29 | 30 | 22 | 25 | 20 | +4 / +2 / +1 / +0 / +2 / +1 |
| Assassin M | 60 | 20 | 30 | 30 | 20 | 20 | 20 | +3 / +1 / +0 / +0 / +2 / +2 |
| Assassin F | 60 | 20 | 30 | 30 | 20 | 20 | 20 | +2 / +1 / +1 / +1 / +2 / +1 |
| Sniper M | 60 | 25 | 30 | 28 | 25 | 23 | 20 | +3 / +1 / +2 / +2 / +2 / +3 |
| Sniper F | 60 | 24 | 30 | 29 | 24 | 24 | 20 | +4 / +3 / +1 / +1 / +2 / +2 |
| Ranger M | 60 | 25 | 28 | 30 | 24 | 23 | 25 | +3 / +2 / +1 / +1 / +3 / +3 |
| Ranger F | 60 | 23 | 28 | 30 | 22 | 25 | 25 | +2 / +2 / +2 / +1 / +3 / +3 |
| Wyvern Lord M | 60 | 27 | 25 | 23 | 28 | 22 | 25 | +4 / +2 / +2 / +0 / +2 / +0 |
| Wyvern Lord F | 60 | 25 | 26 | 24 | 27 | 23 | 25 | - |
| Wyvern Knight M | 60 | 25 | 26 | 28 | 24 | 22 | 25 | +3 / +1 / +2 / +3 / +0 / +1 |
| Wyvern Knight F | 60 | 24 | 27 | 29 | 23 | 23 | 25 | +3 / +2 / +1 / +2 / +1 / +1 |
| Sage M | 60 | 28 | 30 | 26 | 21 | 25 | 20 | +4 / +1 / +0 / +0 / +3 / +3 |
| Sage F | 60 | 30 | 28 | 26 | 21 | 25 | 20 | +3 / +1 / +1 / +0 / +3 / +3 |
| Mage Knight M | 60 | 24 | 26 | 25 | 24 | 25 | 25 | +4 / +2 / +0 / +0 / +2 / +2 |
| Mage Knight F | 60 | 25 | 24 | 25 | 24 | 28 | 25 | +3 / +2 / +1 / +0 / +2 / +2 |
| Bishop M | 60 | 25 | 26 | 24 | 22 | 30 | 20 | +3 / +2 / +1 / +0 / +3 / +2 |
| Bishop F | 60 | 25 | 25 | 26 | 21 | 30 | 20 | +3 / +1 / +2 / +1 / +2 / +2 |
| Druid M | 60 | 29 | 26 | 26 | 21 | 28 | 20 | +4 / +0 / +0 / +3 / +2 / +2 |
| Druid F | 60 | 29 | 26 | 26 | 20 | 29 | 20 | - |
| Summoner M | 60 | 27 | 27 | 26 | 20 | 28 | 20 | +3 / +0 / +1 / +3 / +1 / +3 |
| Summoner F | 60 | 27 | 27 | 26 | 20 | 28 | 20 | - |
| Rogue | 60 | 20 | 30 | 30 | 20 | 20 | 20 | +2 / +1 / +1 / +0 / +2 / +2 |
| Great Knight M | 60 | 28 | 24 | 24 | 29 | 25 | 25 | +3 / +2 / +1 / +2 / +2 / +1 |
| Great Knight F | 60 | 26 | 26 | 25 | 28 | 26 | 25 | +3 / +1 / +1 / +2 / +2 / +2 |
| Manakete (Morva) | 60 | 20 | 20 | 20 | 20 | 20 | 25 | - |
| Warrior | 60 | 30 | 28 | 26 | 26 | 22 | 25 | +3 / +1 / +2 / +0 / +3 / +3 |
| Berserker | 60 | 30 | 29 | 28 | 23 | 21 | 25 | +4 / +1 / +1 / +1 / +2 / +2 |
| Falcon Knight | 60 | 23 | 25 | 28 | 23 | 26 | 25 | +5 / +2 / +0 / +2 / +2 / +2 |
| Valkyrie | 60 | 25 | 24 | 25 | 24 | 28 | 25 | +3 / +2 / +1 / +0 / +2 / +3 |
| Necromancer | 80 | 30 | 25 | 25 | 30 | 30 | 25 | - |

## Trainees

### Role, weapons and promotion

| ID | Class | Weapon ranks | Skills | Weak as | Moves as | Promotes to | With | Used by |
|---|---|---|---|---|---|---|---|---|
| 55 | Recruit (tier 1) | Lance D | - | - | foot | Paladin F, Recruit (super) | Knight Crest, Master Seal | player, by promotion |
| 56 | Journeyman (super) | Axe C | +15 crit | - | fighter | - | - | player, by promotion |
| 57 | Pupil (super) | Anima C, Light E, Dark D | - | - | mage | - | - | player, by promotion |
| 58 | Recruit (super) | Lance C | +15 crit | - | foot | - | - | player, by promotion |
| 61 | Journeyman | Axe E | level cap 10 | - | fighter | Fighter, Pirate, Journeyman (tier 1) | automatic at level 10 (Ross, Ewan, Amelia only) | player: Ross |
| 62 | Pupil | Anima E | level cap 10 | - | mage | Mage M, Shaman M, Pupil (tier 1) | automatic at level 10 (Ross, Ewan, Amelia only) | player: Ewan |
| 71 | Recruit | Lance E | level cap 10 | - | foot | Knight F, Cavalier F, Recruit (tier 1) | automatic at level 10 (Ross, Ewan, Amelia only) | player: Amelia; story enemy |
| 126 | Journeyman (tier 1) | Axe D | - | - | fighter | Hero M, Journeyman (super) | Hero Crest, Master Seal | player, by promotion |
| 127 | Pupil (tier 1) | Anima D | - | - | mage | Sage M, Pupil (super) | Guiding Ring, Master Seal | player, by promotion |

### Base stats

| Class | HP | Pow | Skl | Spd | Def | Res | Con | Mov | Exp power |
|---|---|---|---|---|---|---|---|---|---|
| Recruit (tier 1) | 18 | 5 | 3 | 3 | 6 | 0 | 6 | 5 | 3 |
| Journeyman (super) | 28 | 8 | 5 | 6 | 5 | 0 | 8 | 6 | 3 |
| Pupil (super) | 20 | 5 | 4 | 4 | 5 | 5 | 5 | 6 | 3 |
| Recruit (super) | 23 | 6 | 6 | 11 | 7 | 6 | 6 | 6 | 3 |
| Journeyman | 14 | 3 | 0 | 1 | 1 | 0 | 8 | 4 | 1 |
| Pupil | 13 | 1 | 0 | 1 | 0 | 3 | 5 | 4 | 1 |
| Recruit | 13 | 3 | 0 | 1 | 0 | 1 | 6 | 4 | 1 |
| Journeyman (tier 1) | 20 | 5 | 3 | 4 | 2 | 1 | 8 | 5 | 3 |
| Pupil (tier 1) | 17 | 2 | 3 | 3 | 3 | 3 | 5 | 5 | 3 |

### Growth rates (percent per level, used by generic enemies)

| Class | HP | Pow | Skl | Spd | Lck | Def | Res |
|---|---|---|---|---|---|---|---|
| Recruit (tier 1) | 75 | 45 | 40 | 40 | 40 | 25 | 35 |
| Journeyman (super) | 85 | 55 | 40 | 32 | 40 | 18 | 20 |
| Pupil (super) | 55 | 55 | 40 | 35 | 40 | 10 | 30 |
| Recruit (super) | 75 | 45 | 40 | 40 | 40 | 25 | 35 |
| Journeyman | 85 | 55 | 40 | 32 | 40 | 18 | 20 |
| Pupil | 55 | 55 | 40 | 35 | 40 | 10 | 30 |
| Recruit | 75 | 45 | 40 | 40 | 40 | 25 | 35 |
| Journeyman (tier 1) | 85 | 55 | 40 | 32 | 40 | 18 | 20 |
| Pupil (tier 1) | 55 | 55 | 40 | 35 | 40 | 10 | 30 |

### Caps and promotion gains

| Class | HP | Pow | Skl | Spd | Def | Res | Con | Gains HP/Pow/Skl/Spd/Def/Res |
|---|---|---|---|---|---|---|---|---|
| Recruit (tier 1) | 60 | 20 | 20 | 20 | 20 | 20 | 20 | +2 / +1 / +1 / +1 / +2 / +1 |
| Journeyman (super) | 60 | 26 | 29 | 28 | 23 | 23 | 20 | +4 / +1 / +2 / +2 / +2 / +2 |
| Pupil (super) | 60 | 29 | 28 | 27 | 21 | 26 | 20 | +4 / +2 / +0 / +1 / +3 / +3 |
| Recruit (super) | 60 | 23 | 30 | 29 | 22 | 26 | 20 | +2 / +2 / +1 / +1 / +2 / +1 |
| Journeyman | 60 | 20 | 20 | 20 | 20 | 20 | 20 | - |
| Pupil | 60 | 20 | 20 | 20 | 20 | 20 | 20 | - |
| Recruit | 60 | 20 | 20 | 20 | 20 | 20 | 20 | - |
| Journeyman (tier 1) | 60 | 20 | 20 | 20 | 20 | 20 | 20 | +2 / +0 / +2 / +0 / +2 / +2 |
| Pupil (tier 1) | 60 | 20 | 20 | 20 | 20 | 20 | 20 | +2 / +1 / +1 / +0 / +2 / +2 |

## Monsters

### Role, weapons and promotion

| ID | Class | Weapon ranks | Skills | Weak as | Moves as | Promotes to | With | Used by |
|---|---|---|---|---|---|---|---|---|
| 52 | Gorgon Egg (hatching) | none | - | - | horse+ | Gorgon | - | what a Gorgon Egg turns into while hatching |
| 82 | Revenant | none | - | - | foot | Entombed | - | story enemy; random encounters |
| 83 | Entombed | none | - | - | foot | - | - | story enemy; random encounters |
| 84 | Bonewalker | Sword C, Lance C | - | - | foot | Wight | - | story enemy; random encounters |
| 85 | Bonewalker (bow) | Bow C | - | - | foot | Wight (bow) | - | story enemy; random encounters |
| 86 | Wight | Sword A, Lance A | - | - | foot | - | - | story enemy; random encounters |
| 87 | Wight (bow) | Bow A | - | - | foot | - | - | story enemy; random encounters |
| 88 | Bael | none | - | - | brigand | Elder Bael | - | story enemy; random encounters |
| 89 | Elder Bael | none | - | - | brigand | - | - | story enemy; random encounters |
| 90 | Cyclops | Axe A | - | - | fighter | - | - | story enemy; random encounters |
| 91 | Mauthe Doog | none | - | - | beast | Gwyllgi | - | story enemy; random encounters |
| 92 | Gwyllgi | none | - | - | beast+ | - | - | story enemy; random encounters |
| 93 | Tarvos | Axe C | - | - | beast | Maelduin | - | story enemy; random encounters |
| 94 | Maelduin | Axe A, Bow A | - | - | beast+ | - | - | story enemy; random encounters |
| 95 | Mogall | Dark C | - | - | flying | Arch Mogall | - | story enemy; random encounters |
| 96 | Arch Mogall | Dark A | - | - | flying | - | - | story enemy; random encounters |
| 97 | Gorgon | Dark A | - | - | mage | - | - | story enemy; random encounters |
| 98 | Gorgon Egg | none | - | - | flying | Gorgon | - | story enemy |
| 99 | Gargoyle | Lance C | - | - | flying | Deathgoyle | - | story enemy; random encounters |
| 100 | Deathgoyle | Lance A | - | - | flying | - | - | story enemy; random encounters |
| 101 | Draco Zombie | none | - | - | flying | - | - | story enemy; random encounters |
| 102 | Demon King | none | - | - | demon king | - | - | story enemy |
| 124 | Cyclops (rich drops) | Axe S | - | - | fighter | - | - | random encounters |
| 125 | Elder Bael (rich drops) | none | - | - | brigand | - | - | random encounters |

### Base stats

| Class | HP | Pow | Skl | Spd | Def | Res | Con | Mov | Exp power |
|---|---|---|---|---|---|---|---|---|---|
| Gorgon Egg (hatching) | 50 | 0 | 0 | 0 | 10 | 10 | 6 | 0 | 3 |
| Revenant | 25 | 2 | 0 | 0 | 0 | 0 | 6 | 4 | 3 |
| Entombed | 35 | 3 | 0 | 1 | 0 | 0 | 6 | 5 | 1 |
| Bonewalker | 20 | 4 | 2 | 3 | 3 | 0 | 7 | 5 | 3 |
| Bonewalker (bow) | 18 | 4 | 3 | 2 | 3 | 0 | 6 | 5 | 3 |
| Wight | 21 | 7 | 5 | 6 | 5 | 2 | 9 | 6 | 3 |
| Wight (bow) | 21 | 6 | 6 | 5 | 5 | 2 | 8 | 6 | 3 |
| Bael | 25 | 6 | 3 | 3 | 6 | 1 | 12 | 5 | 3 |
| Elder Bael | 36 | 8 | 5 | 5 | 9 | 4 | 15 | 6 | 3 |
| Cyclops | 40 | 8 | 5 | 6 | 13 | 0 | 16 | 5 | 3 |
| Mauthe Doog | 16 | 4 | 10 | 10 | 2 | 0 | 6 | 7 | 3 |
| Gwyllgi | 21 | 6 | 12 | 12 | 5 | 2 | 8 | 8 | 3 |
| Tarvos | 21 | 6 | 2 | 5 | 7 | 0 | 10 | 7 | 3 |
| Maelduin | 25 | 8 | 4 | 7 | 9 | 3 | 12 | 8 | 3 |
| Mogall | 15 | 2 | 1 | 2 | 2 | 4 | 4 | 5 | 3 |
| Arch Mogall | 17 | 6 | 3 | 3 | 3 | 7 | 5 | 6 | 3 |
| Gorgon | 19 | 8 | 3 | 4 | 5 | 7 | 11 | 6 | 3 |
| Gorgon Egg | 50 | 0 | 0 | 0 | 10 | 10 | 6 | 0 | 3 |
| Gargoyle | 19 | 6 | 3 | 6 | 6 | 0 | 8 | 6 | 3 |
| Deathgoyle | 23 | 8 | 5 | 8 | 9 | 1 | 11 | 7 | 3 |
| Draco Zombie | 53 | 1 | 0 | 1 | 0 | 3 | 25 | 5 | 3 |
| Demon King | 120 | 23 | 20 | 18 | 25 | 25 | 25 | 2 | 5 |
| Cyclops (rich drops) | 40 | 8 | 5 | 6 | 13 | 0 | 16 | 5 | 3 |
| Elder Bael (rich drops) | 36 | 8 | 5 | 5 | 9 | 4 | 15 | 6 | 3 |

### Growth rates (percent per level, used by generic enemies)

| Class | HP | Pow | Skl | Spd | Lck | Def | Res |
|---|---|---|---|---|---|---|---|
| Gorgon Egg (hatching) | 100 | 0 | 0 | 0 | 0 | 0 | 0 |
| Revenant | 95 | 50 | 30 | 20 | 10 | 10 | 13 |
| Entombed | 85 | 40 | 25 | 17 | 50 | 10 | 13 |
| Bonewalker | 80 | 50 | 30 | 20 | 10 | 12 | 15 |
| Bonewalker (bow) | 70 | 35 | 40 | 32 | 10 | 15 | 15 |
| Wight | 65 | 25 | 25 | 20 | 10 | 15 | 22 |
| Wight (bow) | 65 | 30 | 30 | 20 | 10 | 15 | 20 |
| Bael | 82 | 50 | 30 | 20 | 15 | 18 | 13 |
| Elder Bael | 85 | 45 | 25 | 20 | 10 | 21 | 17 |
| Cyclops | 95 | 30 | 35 | 25 | 10 | 24 | 25 |
| Mauthe Doog | 70 | 35 | 45 | 45 | 30 | 15 | 20 |
| Gwyllgi | 65 | 28 | 35 | 35 | 25 | 16 | 22 |
| Tarvos | 80 | 35 | 40 | 28 | 10 | 15 | 15 |
| Maelduin | 75 | 30 | 30 | 18 | 10 | 13 | 20 |
| Mogall | 50 | 45 | 32 | 30 | 30 | 10 | 28 |
| Arch Mogall | 45 | 55 | 30 | 25 | 20 | 10 | 28 |
| Gorgon | 45 | 60 | 30 | 25 | 30 | 10 | 40 |
| Gorgon Egg | 100 | 0 | 0 | 0 | 0 | 0 | 0 |
| Gargoyle | 80 | 45 | 35 | 35 | 10 | 25 | 15 |
| Deathgoyle | 75 | 40 | 30 | 25 | 10 | 20 | 17 |
| Draco Zombie | 85 | 35 | 20 | 20 | 25 | 30 | 10 |
| Demon King | 95 | 40 | 30 | 20 | 25 | 20 | 20 |
| Cyclops (rich drops) | 95 | 30 | 35 | 25 | 10 | 24 | 25 |
| Elder Bael (rich drops) | 85 | 45 | 25 | 20 | 10 | 21 | 17 |

### Caps

| Class | HP | Pow | Skl | Spd | Def | Res | Con |
|---|---|---|---|---|---|---|---|
| Gorgon Egg (hatching) | 60 | 30 | 30 | 30 | 30 | 30 | 30 |
| Revenant | 60 | 20 | 20 | 20 | 20 | 20 | 20 |
| Entombed | 80 | 25 | 22 | 21 | 24 | 22 | 25 |
| Bonewalker | 60 | 20 | 20 | 20 | 20 | 20 | 20 |
| Bonewalker (bow) | 60 | 20 | 20 | 20 | 20 | 20 | 20 |
| Wight | 60 | 24 | 28 | 26 | 22 | 23 | 25 |
| Wight (bow) | 60 | 25 | 30 | 28 | 25 | 23 | 20 |
| Bael | 60 | 30 | 28 | 26 | 26 | 22 | 25 |
| Elder Bael | 80 | 30 | 28 | 26 | 26 | 22 | 25 |
| Cyclops | 80 | 29 | 29 | 28 | 30 | 25 | 25 |
| Mauthe Doog | 60 | 20 | 20 | 20 | 20 | 20 | 20 |
| Gwyllgi | 60 | 24 | 29 | 30 | 22 | 23 | 20 |
| Tarvos | 60 | 20 | 20 | 20 | 20 | 20 | 20 |
| Maelduin | 80 | 25 | 26 | 24 | 25 | 25 | 25 |
| Mogall | 60 | 20 | 20 | 20 | 20 | 20 | 20 |
| Arch Mogall | 60 | 29 | 26 | 26 | 20 | 29 | 20 |
| Gorgon | 60 | 29 | 26 | 26 | 21 | 28 | 25 |
| Gorgon Egg | 60 | 30 | 30 | 30 | 30 | 30 | 30 |
| Gargoyle | 60 | 20 | 20 | 20 | 20 | 20 | 20 |
| Deathgoyle | 60 | 27 | 25 | 23 | 28 | 22 | 25 |
| Draco Zombie | 100 | 50 | 50 | 50 | 50 | 50 | 25 |
| Demon King | 120 | 50 | 50 | 50 | 50 | 50 | 25 |
| Cyclops (rich drops) | 80 | 29 | 29 | 28 | 30 | 25 | 25 |
| Elder Bael (rich drops) | 80 | 30 | 28 | 26 | 26 | 22 | 25 |

## Battle art

Which weapon types each class has a battle animation for. "Same figure" means the men's and women's drawings are identical, checked by comparing the picture data itself. Some pairs with the same drawing use different colors.

| Class | Attacks with | Staff or dance art | Men and women | Art set names |
|---|---|---|---|---|
| Lord (Ephraim) | Lance | - | - | `lorm_sp1` |
| Lord (Eirika) | Sword | - | - | `lorf_sw1` |
| Great Lord (Ephraim) | Lance | - | - | `lomm_sp1` |
| Great Lord (Eirika) | Sword | - | - | `lomf_sw1` |
| Cavalier M | Sword, Lance | - | own figure | `sokm_sp1` |
| Cavalier F | Sword, Lance | - | own figure | `sokf_sp1` |
| Paladin M | Sword, Lance | - | own figure | `pakm_sw1` |
| Paladin F | Sword, Lance | - | own figure | `paif_sw1` |
| Knight M | Lance | - | same figure | `armm_sp1` |
| Knight F | Lance | - | same figure | `armm_sp1` |
| General M | Lance, Axe, Sword | - | same figure | `genm_al1`, `genm_sw1` |
| General F | Lance, Axe, Sword | - | same figure | `genm_al1`, `genm_sw1` |
| Thief | Sword | - | - | `thim_sw1` |
| Manakete (spare) | Monster | - | - | `mf_mi1` |
| Mercenary M | Sword | - | same figure | `merm_sw1` |
| Mercenary F | Sword | - | same figure | `merm_sw1` |
| Hero M | Sword, Axe | - | same figure | `bram_sw1` |
| Hero F | Sword, Axe | - | same figure | `bram_sw1` |
| Myrmidon M | Sword | - | own figure | `myrm_sw1` |
| Myrmidon F | Sword | - | own figure | `myrf_sw1` |
| Swordmaster M | Sword | - | own figure | `swmm_sw1` |
| Swordmaster F | Sword | - | own figure | `swmf_sw1` |
| Assassin M | Sword | - | same figure | `asnm_sw1` |
| Assassin F | Sword | - | same figure | `asnm_sw1` |
| Archer M | Bow | - | own figure | `arcm_ar1`, `stam_ar1` |
| Archer F | Bow | - | own figure | `arcf_ar1` |
| Sniper M | Bow | - | own figure | `snim_ar1` |
| Sniper F | Bow | - | own figure | `snif_ar1` |
| Ranger M | Bow, Sword | - | own figure | `form_ar1`, `form_sw1` |
| Ranger F | Bow, Sword | - | own figure | `forf_ar1`, `forf_sw1` |
| Wyvern Rider M | Lance | - | same figure | `drkm_sp1` |
| Wyvern Rider F | Lance | - | same figure | `drkm_sp1` |
| Wyvern Lord M | Lance, Sword | - | same figure | `drmm_sp1` |
| Wyvern Lord F | Lance, Sword | - | same figure | `drmm_sp1` |
| Wyvern Knight M | Lance | - | same figure | `wykm_sp1` |
| Wyvern Knight F | Lance | - | same figure | `wykm_sp1` |
| Mage M | Anima, Light, Dark | - | own figure | `magm_mg1` |
| Mage F | Anima, Light, Dark | - | own figure | `magf_mg1` |
| Sage M | Anima, Light, Dark | yes | own figure | `sagm_mg1` |
| Sage F | Anima, Light, Dark | yes | own figure | `sagf_mg1` |
| Mage Knight M | Anima, Light, Dark | yes | own figure | `mgkm_mg1` |
| Mage Knight F | Anima, Light, Dark | yes | own figure | `mgkf_mg1` |
| Bishop M | Anima, Light, Dark | yes | own figure | `bism_mg1` |
| Bishop F | Anima, Light, Dark | yes | own figure | `bisf_mg1` |
| Shaman M | Anima, Light, Dark | - | own figure | `sham_mg1` |
| Shaman F | Anima, Light, Dark | - | own figure | `shaf_mg1` |
| Druid M | Anima, Light, Dark | yes | own figure | `drum_mg1` |
| Druid F | Anima, Light, Dark | yes | own figure | `druf_mg1` |
| Summoner M | Anima, Light, Dark | yes | same figure | `smnm_ro1` |
| Summoner F | Anima, Light, Dark | yes | same figure | `smnm_ro1` |
| Rogue | Sword | - | - | `rogm_sw1` |
| Gorgon Egg (hatching) | **none** | - | - | - |
| Great Knight M | Sword, Lance, Axe | - | same figure | `grkm_sw1`, `grkm_sp1`, `grkm_ax1` |
| Great Knight F | Sword, Lance, Axe | - | same figure | `grkm_sw1`, `grkm_sp1`, `grkm_ax1` |
| Recruit (tier 1) | Lance | - | - | `pbrf_sp1` |
| Journeyman (super) | Axe | - | - | `pbfm_ax1` |
| Pupil (super) | Anima, Light, Dark | - | - | `pbmm_mg1` |
| Recruit (super) | Lance | - | - | `pbrf_sp1` |
| Manakete (Morva) | Monster | - | - | `fifd_mg1` |
| Manakete (Myrrh) | Monster | - | - | `mf_mi1` |
| Journeyman | Axe | - | - | `pbfm_ax1` |
| Pupil | Anima, Light, Dark | - | - | `pbmm_mg1` |
| Fighter | Axe | - | - | `figm_ax1` |
| Warrior | Axe, Bow | - | - | `warm_ax1`, `warm_ar1` |
| Brigand | Axe | - | - | `banm_ax1` |
| Pirate | Axe | - | - | `pirm_ax1` |
| Berserker | Axe | - | - | `brsm_ax1` |
| Monk | Anima, Light, Dark | - | - | `monm_mg1` |
| Priest | **none** | yes | - | `prim_ro1` |
| Bard | **none** | - | - | - |
| Recruit | Lance | - | - | `pbrf_sp1` |
| Pegasus Knight | Lance | - | - | `pekf_sp1` |
| Falcon Knight | Lance, Sword | - | - | `fakf_sp1` |
| Cleric | **none** | yes | - | `prif_ro1` |
| Troubadour | **none** | yes | - | `trof_ro1` |
| Valkyrie | Anima, Light, Dark | yes | - | `valf_mg1` |
| Dancer | Anima, Light, Dark | yes | - | `danf_da1` |
| Soldier | Lance | - | - | `solm_sp1` |
| Necromancer | Anima, Light, Dark | yes | - | `necm_mg1`, `necm_ro1` |
| Fleet | **none** | - | - | - |
| Phantom | **none** | - | - | - |
| Revenant | Monster | - | - | `zom_at1` |
| Entombed | Monster | - | - | `zom_at1` |
| Bonewalker | Sword, Lance | - | - | `sks_sw1`, `sks_sp1` |
| Bonewalker (bow) | Bow | - | - | `ska_ar1`, `sks_sw1` |
| Wight | Sword, Lance | - | - | `sks_sw1`, `sks_sp1` |
| Wight (bow) | Bow | - | - | `ska_ar1`, `sks_sw1` |
| Bael | Monster | - | - | `bae_at1` |
| Elder Bael | Monster | - | - | `bae_at1` |
| Cyclops | Axe | - | - | `cyc_ax1` |
| Mauthe Doog | Monster | - | - | `mdg_at1` |
| Gwyllgi | Monster | - | - | `cer_at1` |
| Tarvos | Axe | - | - | `mcd_ax1` |
| Maelduin | Axe, Bow | - | - | `mcd_ax1`, `grkm_ax1`, `mcd_ar1` |
| Mogall | Anima, Light, Dark | - | - | `bgl_mg1` |
| Arch Mogall | Anima, Light, Dark | - | - | `bgl_mg1` |
| Gorgon | Anima, Light, Dark | - | - | `gog_mg1` |
| Gorgon Egg | **none** | - | - | - |
| Gargoyle | Lance | - | - | `gar_sp1` |
| Deathgoyle | Lance | - | - | `gar_sp1` |
| Draco Zombie | Monster | - | - | `drz_mg1` |
| Demon King | Monster, Anima, Light, Dark | - | - | `bos_at1` |
| Cyclops (rich drops) | Axe | - | - | `cyc_ax1` |
| Elder Bael (rich drops) | Monster | - | - | `bae_at1` |
| Journeyman (tier 1) | Axe | - | - | `pbfm_ax1` |
| Pupil (tier 1) | Anima, Light, Dark | - | - | `pbmm_mg1` |

Details that matter when reusing art:

- The game picks art by exact item first, then by weapon type. That is how thrown axes get their own animation.
- All magic users have one drawing for anima, light and dark, whatever they can actually wield.
- Entombed, Wight, Elder Bael, Maelduin, Arch Mogall and Deathgoyle are recolors of their weaker form. The drawings are identical.
- All three trainee tiers of a trainee use the same drawing.
- Maelduin's entry for the Hatchet points at a Great Knight animation. It looks like a slip in the original game, and no Maelduin carries a Hatchet.
- The women's Archer and both Snipers point at empty entries for ballistae. What that looks like in play has not been tested.
- There are no spare drawings hidden in the game. Seven art entries belong to no class: 6 and 9 redraw Eirika's Lord, 100 and 101 redraw the Wyvern Knight, 196 redraws Morva, and 197 and 198 show Myrrh changing into a dragon and back.

## Slots that are not fighters

| ID | Slot | Used for |
|---|---|---|
| 103 | Ballista, crewed | map picture for ballistae |
| 104 | Iron Ballista, crewed | map picture for ballistae |
| 105 | Killer Ballista, crewed | map picture for ballistae |
| 106 | Ballista, empty | map picture for ballistae |
| 107 | Iron Ballista, empty | map picture for ballistae |
| 108 | Killer Ballista, empty | map picture for ballistae |
| 109 | Civilian | story ally |
| 110 | Civilian | story ally |
| 111 | Civilian | story ally |
| 112 | Civilian | story ally |
| 113 | Civilian | story ally |
| 114 | Civilian | story ally |
| 115 | Peer (story) | map picture in story scenes |
| 116 | Queen | story ally |
| 117 | Prince (story) | never used |
| 118 | Queen (second) | never used |
| 119 | No name | never used |
| 120 | Fallen prince (story) | never used |
| 121 | Tent | the supply tent |
| 122 | Pontifex | story ally |
| 123 | Fallen peer (story) | story enemy |

## Movement and terrain

Movement cost per tile in clear weather. A plus sign is the promoted version, which crosses more ground. A dash means the tile can't be entered. The last three rows are what a unit standing there gains. Fliers get no terrain avoid or defense, and only the throne's resistance.

| Moves as | Plain | Road | Fort | Forest | Sand | Desert | River | Mountain | Peak | Sea | Lake | Floor | Pillar | Throne | Gate | Ruins | Stairs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| foot+ | 1 | 1 | 2 | 2 | 1 | 2 | 5 | 4 | - | - | - | 1 | 2 | 1 | 1 | 2 | 1 |
| horse+ | 1 | 1 | 2 | 3 | 1 | 4 | - | 6 | - | - | - | 1 | 3 | 1 | 1 | 2 | 1 |
| horse | 1 | 1 | 2 | 3 | 1 | 4 | - | - | - | - | - | 1 | 3 | 1 | 1 | 2 | 1 |
| armor | 1 | 1 | 2 | 2 | 1 | 3 | - | - | - | - | - | 1 | 2 | 1 | 1 | 2 | 1 |
| thief | 1 | 1 | 2 | 2 | 1 | 2 | 5 | 4 | - | - | - | 1 | 2 | 1 | 1 | 2 | 1 |
| flying | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| foot | 1 | 1 | 2 | 2 | 1 | 2 | - | 4 | - | - | - | 1 | 2 | 1 | 1 | 2 | 1 |
| beast+ | 1 | 1 | 2 | 2 | 1 | 3 | 5 | 5 | - | - | - | 1 | 3 | 1 | 1 | 2 | 1 |
| mage | 1 | 1 | 2 | 2 | 1 | 1 | - | 4 | - | - | - | 1 | 2 | 1 | 1 | 2 | 1 |
| fighter | 1 | 1 | 2 | 2 | 1 | 3 | - | 3 | - | - | - | 1 | 2 | 1 | 1 | 2 | 1 |
| brigand | 1 | 1 | 2 | 2 | 1 | 2 | 5 | 3 | 4 | - | - | 1 | 2 | 1 | 1 | 2 | 1 |
| pirate | 1 | 1 | 2 | 2 | 1 | 2 | 2 | 3 | - | 2 | 3 | 1 | 2 | 1 | 1 | 2 | 1 |
| berserker | 1 | 1 | 2 | 2 | 1 | 2 | 2 | 3 | 4 | 2 | 3 | 1 | 2 | 1 | 1 | 2 | 1 |
| beast | 1 | 1 | 2 | 2 | 1 | 3 | - | - | - | - | - | 1 | 3 | 1 | 1 | 2 | 1 |
| *Avoid* | 0 | 0 | 20 | 20 | 5 | 5 | 0 | 30 | 40 | 10 | 10 | 0 | 20 | 30 | 30 | 0 | 0 |
| *Defense* | 0 | 0 | 2 | 1 | 0 | 0 | 0 | 1 | 2 | 0 | 0 | 0 | 1 | 3 | 3 | 0 | 0 |
| *Resistance* | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 5 | 0 | 0 | 0 |
