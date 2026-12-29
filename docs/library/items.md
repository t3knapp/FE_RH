# Items

Every item number in the game, read from Tyler's clean US copy. Full records are in `data/items.json`. What the numbers mean is in [stats.md](stats.md).

## The short version

- Items 0 to 205 exist. The game can count to 255, so 206 to 255 are 50 new numbers. Using them means making the item table longer.
- 40 item numbers can't be found or bought anywhere in the normal game. They are listed under [Unused items](#unused-items).
- Unused items that already have working numbers include four monster-slaying weapons (Shadowkiller, Bright Lance, Fiendcleaver, Beacon Bow), Alacalibur (an anti-flier wind tome) and the Juna Fruit.
- An item stores only its number and how many uses are left.

Price is for a full item at normal shop price. A price of 0 means it can't be sold. "Found" covers shops, chests, villages, story gifts, enemies and random monsters.

## Swords

| ID | Name | Rank | Might | Hit | Weight | Crit | Range | Uses | Price | Notes | Found |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Iron Sword | E | 5 | 90 | 5 | 0 | 1 | 46 | 460 | - | chest, shop, carried by enemies, carried by recruits, carried by allies |
| 2 | Slim Sword | E | 3 | 100 | 2 | 5 | 1 | 30 | 480 | - | shop, carried by enemies, carried by recruits |
| 3 | Steel Sword | D | 8 | 75 | 10 | 0 | 1 | 30 | 600 | - | chest, shop, dropped by enemies, carried by enemies, carried by recruits, carried by allies |
| 4 | Silver Sword | A | 13 | 80 | 8 | 0 | 1 | 20 | 1,500 | - | chest, shop, carried by enemies, carried by recruits |
| 5 | Iron Blade | D | 9 | 70 | 12 | 0 | 1 | 35 | 980 | - | shop, dropped by enemies, carried by enemies, carried by recruits |
| 6 | Steel Blade | C | 11 | 65 | 14 | 0 | 1 | 25 | 1,250 | - | chest, secret shop, dropped by enemies, carried by enemies, carried by recruits, carried by allies |
| 7 | Silver Blade | A | 14 | 60 | 13 | 0 | 1 | 15 | 1,800 | - | shop, secret shop, carried by enemies, carried by allies |
| 8 | Poison Sword | D | 3 | 70 | 6 | 0 | 1 | 40 | 0 | Poisons | carried by enemies |
| 9 | Rapier | - | 7 | 95 | 5 | 10 | 1 | 40 | 0 | Strong vs horse riders and armor; Eirika only | story or village gift, carried by recruits |
| 10 | Dummy (sword) | - | 8 | 80 | 3 | 20 | 1 | 45 | 0 | Strong vs horse riders and armor; no class can use it | **nowhere** |
| 11 | Brave Sword | B | 9 | 75 | 12 | 0 | 1 | 30 | 7,500 | Strikes twice | chest, secret shop, dropped by enemies, carried by enemies, random monster drop |
| 12 | Shamshir | D | 8 | 75 | 5 | 35 | 1 | 20 | 1,200 | Myrmidon, Swordmaster, Assassin and Eirika only | secret shop, carried by enemies, random monster drop |
| 13 | Killing Edge | C | 9 | 75 | 7 | 30 | 1 | 20 | 1,300 | - | chest, shop, secret shop, dropped by enemies, carried by enemies, random monster drop |
| 14 | Armorslayer | D | 8 | 80 | 11 | 0 | 1 | 18 | 1,260 | Strong vs armor | chest, story or village gift, dropped by enemies, carried by enemies, random monster drop |
| 15 | Wyrmslayer | C | 8 | 75 | 5 | 0 | 1 | 30 | 4,500 | Strong vs wyverns and dragons | chest, story or village gift, random monster drop, carried by random monsters |
| 16 | Light Brand | C | 9 | 70 | 9 | 0 | 1-2 | 25 | 1,250 | Magic at 2 tiles, at half Pow | story or village gift |
| 17 | Runesword | A | 12 | 65 | 11 | 0 | 1-2 | 15 | 3,300 | Drains HP; always magic at half Pow | chest, carried by enemies, random monster drop |
| 18 | Lancereaver | C | 9 | 75 | 9 | 5 | 1 | 15 | 1,800 | Reverses the triangle | shop, secret shop, dropped by enemies, carried by enemies, random monster drop |
| 19 | Zanbato | D | 6 | 85 | 11 | 0 | 1 | 18 | 1,260 | Strong vs horse riders | chest, dropped by enemies, carried by enemies, random monster drop |
| 129 | Shadowkiller | E | 5 | 90 | 5 | 5 | 1 | 60 | 0 | Strong vs monsters | **nowhere** |
| 133 | Sieglinde | - | 16 | 90 | 9 | 0 | 1 | 30 | 0 | Strong vs monsters; Eirika only; +5 Pow while equipped | story or village gift |
| 145 | Audhulma | S | 18 | 85 | 9 | 0 | 1 | 30 | 0 | Strong vs monsters; +5 Res while equipped | story or village gift |
| 161 | Wind Sword | B | 9 | 70 | 9 | 0 | 1-2 | 40 | 8,000 | Strong vs fliers; magic at 2 tiles, at half Pow | shop, carried by enemies, random monster drop |

## Lances

| ID | Name | Rank | Might | Hit | Weight | Crit | Range | Uses | Price | Notes | Found |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 20 | Iron Lance | E | 7 | 80 | 8 | 0 | 1 | 45 | 360 | - | chest, shop, carried by enemies, carried by recruits, carried by allies |
| 21 | Slim Lance | E | 4 | 85 | 4 | 5 | 1 | 30 | 450 | - | shop, carried by enemies, carried by recruits |
| 22 | Steel Lance | D | 10 | 70 | 13 | 0 | 1 | 30 | 480 | - | chest, shop, dropped by enemies, carried by enemies, carried by recruits, carried by allies |
| 23 | Silver Lance | A | 14 | 75 | 10 | 0 | 1 | 20 | 1,200 | - | chest, shop, carried by enemies, carried by recruits, carried by allies |
| 24 | Toxin Lance | E | 4 | 65 | 8 | 0 | 1 | 40 | 0 | Poisons | carried by enemies |
| 25 | Brave Lance | B | 10 | 70 | 14 | 0 | 1 | 30 | 7,500 | Strikes twice | chest, secret shop, dropped by enemies, carried by enemies, carried by recruits, random monster drop |
| 26 | Killer Lance | C | 10 | 70 | 9 | 30 | 1 | 20 | 1,200 | - | chest, shop, secret shop, carried by enemies, random monster drop |
| 27 | Horseslayer | D | 7 | 70 | 13 | 0 | 1 | 16 | 1,040 | Strong vs horse riders | chest, dropped by enemies, carried by enemies, carried by recruits, random monster drop |
| 28 | Javelin | E | 6 | 65 | 11 | 0 | 1-2 | 20 | 400 | - | chest, shop, carried by enemies, carried by recruits, carried by allies, random monster drop |
| 29 | Spear | B | 12 | 70 | 10 | 5 | 1-2 | 15 | 9,000 | - | chest, secret shop, dropped by enemies, carried by enemies, random monster drop |
| 30 | Axereaver | C | 10 | 70 | 11 | 5 | 1 | 15 | 1,950 | Reverses the triangle | shop, secret shop, dropped by enemies, carried by enemies, random monster drop |
| 120 | Reginleif | - | 10 | 80 | 8 | 10 | 1 | 45 | 0 | Strong vs horse riders and armor; Ephraim only | carried by recruits |
| 130 | Bright Lance | E | 7 | 80 | 8 | 5 | 1 | 60 | 0 | Strong vs monsters | **nowhere** |
| 141 | Dragonspear | C | 10 | 70 | 8 | 0 | 1 | 30 | 4,500 | Strong vs wyverns and dragons | chest, dropped by enemies, carried by recruits, random monster drop, carried by random monsters |
| 142 | Vidofnir | S | 15 | 85 | 11 | 0 | 1 | 30 | 0 | Strong vs monsters; +5 Def while equipped | story or village gift |
| 146 | Siegmund | - | 17 | 80 | 11 | 0 | 1 | 30 | 0 | Strong vs monsters; Ephraim only; +5 Pow while equipped | story or village gift |
| 149 | Heavy Spear | D | 9 | 70 | 14 | 0 | 1 | 16 | 1,200 | Strong vs armor | chest, dropped by enemies, carried by enemies, carried by recruits, random monster drop |
| 150 | Short Spear | C | 9 | 60 | 12 | 0 | 1-2 | 18 | 900 | - | chest, dropped by enemies, carried by enemies, random monster drop |

## Axes

| ID | Name | Rank | Might | Hit | Weight | Crit | Range | Uses | Price | Notes | Found |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 31 | Iron Axe | E | 8 | 75 | 10 | 0 | 1 | 45 | 270 | - | story or village gift, shop, carried by enemies, carried by recruits, carried by allies |
| 32 | Steel Axe | E | 11 | 65 | 15 | 0 | 1 | 30 | 360 | - | chest, shop, carried by enemies |
| 33 | Silver Axe | A | 15 | 70 | 12 | 0 | 1 | 20 | 1,000 | - | chest, shop, carried by enemies, carried by recruits, carried by allies |
| 34 | Poison Axe | D | 4 | 60 | 10 | 0 | 1 | 40 | 0 | Poisons | carried by enemies |
| 35 | Brave Axe | B | 10 | 65 | 16 | 0 | 1 | 30 | 7,500 | Strikes twice | chest, secret shop, dropped by enemies, carried by enemies, random monster drop |
| 36 | Killer Axe | C | 11 | 65 | 11 | 30 | 1 | 20 | 1,000 | - | chest, story or village gift, shop, secret shop, dropped by enemies, carried by enemies, carried by recruits, random monster drop |
| 37 | Halberd | D | 10 | 60 | 15 | 0 | 1 | 18 | 810 | Strong vs horse riders | chest, dropped by enemies, carried by enemies, random monster drop |
| 38 | Hammer | D | 10 | 55 | 15 | 0 | 1 | 20 | 800 | Strong vs armor | shop, dropped by enemies, carried by enemies, random monster drop |
| 39 | Devil Axe | E | 18 | 55 | 18 | 0 | 1 | 20 | 900 | Can hurt the user | dropped by enemies, carried by enemies, random monster drop |
| 40 | Hand Axe | E | 7 | 60 | 12 | 0 | 1-2 | 20 | 300 | - | chest, shop, dropped by enemies, carried by enemies, carried by recruits, carried by allies, random monster drop |
| 41 | Tomahawk | A | 13 | 65 | 14 | 0 | 1-2 | 15 | 3,000 | - | chest, carried by enemies, random monster drop |
| 42 | Swordreaver | C | 11 | 65 | 13 | 5 | 1 | 15 | 2,100 | Reverses the triangle | shop, secret shop, dropped by enemies, carried by enemies, carried by recruits, random monster drop |
| 43 | Swordslayer | C | 11 | 80 | 13 | 5 | 1 | 20 | 2,000 | Strong vs sword infantry; reverses the triangle | chest, dropped by enemies, carried by enemies, random monster drop |
| 44 | Hatchet | E | 4 | 85 | 5 | 0 | 1-2 | 50 | 0 | - | carried by recruits, carried by allies |
| 90 | Dragon Axe | C | 12 | 60 | 11 | 0 | 1 | 30 | 4,500 | Strong vs wyverns and dragons | chest, carried by enemies, random monster drop |
| 131 | Fiendcleaver | E | 8 | 75 | 10 | 5 | 1 | 60 | 0 | Strong vs monsters | **nowhere** |
| 134 | Battle Axe | B | 13 | 60 | 15 | 5 | 1 | 20 | 1,000 | - | secret shop, carried by enemies, carried by allies, random monster drop |
| 147 | Garm | S | 20 | 75 | 13 | 0 | 1 | 30 | 0 | Strong vs monsters; +5 Spd while equipped | story or village gift |

## Bows

| ID | Name | Rank | Might | Hit | Weight | Crit | Range | Uses | Price | Notes | Found |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 45 | Iron Bow | E | 6 | 85 | 5 | 0 | 2 | 45 | 540 | Strong vs fliers | shop, carried by enemies, carried by recruits, carried by allies, random monster drop |
| 46 | Steel Bow | D | 9 | 70 | 9 | 0 | 2 | 30 | 720 | Strong vs fliers | chest, shop, dropped by enemies, carried by enemies, carried by recruits, random monster drop |
| 47 | Silver Bow | A | 13 | 75 | 6 | 0 | 2 | 20 | 1,600 | Strong vs fliers | chest, shop, carried by enemies, carried by recruits, carried by allies |
| 48 | Poison Bow | D | 4 | 65 | 5 | 0 | 2 | 40 | 0 | Strong vs fliers; poisons | carried by enemies |
| 49 | Killer Bow | C | 9 | 75 | 7 | 30 | 2 | 20 | 1,400 | Strong vs fliers | chest, story or village gift, shop, secret shop, carried by enemies, random monster drop |
| 50 | Brave Bow | B | 10 | 70 | 12 | 0 | 2 | 30 | 7,500 | Strong vs fliers; strikes twice | chest, secret shop, dropped by enemies, carried by enemies, random monster drop |
| 51 | Short Bow | D | 5 | 85 | 3 | 10 | 2 | 22 | 1,760 | Strong vs fliers | shop, dropped by enemies, carried by enemies, carried by recruits, random monster drop |
| 52 | Longbow | D | 5 | 65 | 10 | 0 | 2-3 | 20 | 2,000 | Strong vs fliers | chest, shop, dropped by enemies, carried by enemies, random monster drop |
| 53 | Ballista | E | 8 | 60 | 20 | 0 | 3-10 | 5 | 0 | Strong vs fliers; can't be countered | on maps in chapter 7, and chapters 10 and 13 of the Eirika route |
| 54 | Iron Ballista | E | 13 | 60 | 20 | 0 | 3-15 | 5 | 0 | Strong vs fliers; can't be countered | unused leftover map only |
| 55 | Killer Ballista | E | 12 | 65 | 20 | 10 | 3-10 | 5 | 0 | Strong vs fliers; can't be countered | unused leftover map only |
| 132 | Beacon Bow | E | 6 | 85 | 5 | 5 | 2 | 60 | 0 | Strong vs monsters and fliers | **nowhere** |
| 148 | Nidhogg | S | 18 | 80 | 7 | 0 | 2 | 30 | 0 | Strong vs monsters and fliers; +5 Lck while equipped | story or village gift |

## Anima magic

| ID | Name | Rank | Might | Hit | Weight | Crit | Range | Uses | Price | Notes | Found |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 56 | Fire | E | 5 | 90 | 4 | 0 | 1-2 | 40 | 560 | - | shop, carried by enemies, carried by recruits |
| 57 | Thunder | D | 8 | 80 | 6 | 5 | 1-2 | 35 | 700 | - | chest, shop, carried by enemies, carried by recruits |
| 58 | Elfire | C | 10 | 85 | 10 | 0 | 1-2 | 30 | 1,200 | - | chest, shop, dropped by enemies, carried by enemies, carried by recruits |
| 59 | Bolting | B | 12 | 60 | 20 | 0 | 3-10 | 5 | 2,500 | Can't be countered | chest, secret shop, carried by enemies |
| 60 | Fimbulvetr | A | 13 | 80 | 12 | 0 | 1-2 | 20 | 6,000 | - | chest, secret shop, dropped by enemies |
| 61 | Dummy (S-rank anima) | S | 14 | 85 | 11 | 5 | 1-2 | 20 | 0 | - | **nowhere** |
| 62 | Excalibur | S | 18 | 90 | 13 | 10 | 1-2 | 30 | 0 | Strong vs monsters; +5 Spd while equipped | story or village gift |
| 182 | Alacalibur | B | 8 | 85 | 2 | 0 | 1-2 | 20 | 1,100 | Strong vs fliers | **nowhere** |

## Light magic

| ID | Name | Rank | Might | Hit | Weight | Crit | Range | Uses | Price | Notes | Found |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 63 | Lightning | E | 4 | 95 | 6 | 5 | 1-2 | 35 | 630 | - | shop, carried by enemies, carried by recruits |
| 64 | Shine | D | 6 | 90 | 8 | 8 | 1-2 | 30 | 900 | - | chest, shop, dropped by enemies, carried by enemies |
| 65 | Divine | C | 8 | 85 | 12 | 10 | 1-2 | 25 | 2,500 | - | chest, shop, carried by enemies |
| 66 | Purge | B | 10 | 75 | 20 | 5 | 3-10 | 5 | 3,000 | Can't be countered | chest, secret shop, dropped by enemies, carried by enemies |
| 67 | Aura | A | 12 | 85 | 15 | 15 | 1-2 | 20 | 8,000 | - | chest, secret shop, dropped by enemies, carried by enemies |
| 68 | Dummy (light, anti-wyvern) | B | 6 | 85 | 10 | 0 | 1-2 | 20 | 4,000 | Strong vs wyverns and dragons | **nowhere** |
| 135 | Ivaldi | S | 17 | 90 | 10 | 5 | 1-2 | 30 | 0 | Strong vs monsters; +5 Def while equipped | story or village gift |

## Dark magic

| ID | Name | Rank | Might | Hit | Weight | Crit | Range | Uses | Price | Notes | Found |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 69 | Flux | D | 7 | 80 | 8 | 0 | 1-2 | 45 | 900 | - | shop, carried by enemies, carried by recruits |
| 70 | Luna | C | 0 | 50 | 12 | 10 | 1-2 | 30 | 4,200 | Ignores defense | chest, shop, dropped by enemies, carried by enemies |
| 71 | Nosferatu | C | 10 | 70 | 14 | 0 | 1-2 | 20 | 3,200 | Drains HP | chest, shop, dropped by enemies, carried by enemies, carried by recruits |
| 72 | Eclipse | B | 255 | 30 | 12 | 0 | 3-10 | 5 | 4,000 | Halves the target's HP; can't be countered | chest, story or village gift, secret shop, carried by enemies |
| 73 | Fenrir | A | 15 | 70 | 18 | 0 | 1-2 | 20 | 9,000 | - | chest, secret shop, carried by enemies |
| 74 | Gleipnir | S | 23 | 80 | 20 | 0 | 1-2 | 30 | 0 | +5 Skl while equipped | story or village gift |

## Staves

| ID | Name | Rank | Might | Hit | Weight | Crit | Range | Uses | Price | Notes | Found |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 75 | Heal | E | 0 | 100 | 2 | 0 | 1 | 30 | 600 | Heals 10 + Pow | shop, carried by enemies, carried by recruits |
| 76 | Mend | D | 0 | 100 | 4 | 0 | 1 | 20 | 1,000 | Heals 20 + Pow | chest, shop, dropped by enemies, carried by enemies, carried by recruits, carried by allies |
| 77 | Recover | C | 0 | 100 | 6 | 0 | 1 | 15 | 2,250 | Heals all HP | chest, shop, secret shop |
| 78 | Physic | B | 0 | 100 | 5 | 0 | Pow/2 (min 5) | 15 | 3,750 | Heals 10 + Pow at long range | chest, secret shop, dropped by enemies, carried by enemies, carried by recruits |
| 79 | Fortify | A | 0 | 100 | 7 | 0 | Pow/2 (min 5) | 8 | 8,000 | Heals 10 + Pow to every ally in range | chest, secret shop |
| 80 | Restore | C | 0 | 100 | 4 | 0 | 1 | 10 | 2,000 | Cures bad status | chest, shop |
| 81 | Silence | B | 0 | 70 | 7 | 0 | Pow/2 (min 5) | 3 | 1,200 | Stops magic for 5 turns | chest, story or village gift, secret shop, carried by enemies |
| 82 | Sleep | B | 0 | 65 | 8 | 0 | Pow/2 (min 5) | 3 | 1,500 | Sleep for 5 turns | carried by enemies |
| 83 | Berserk | B | 0 | 60 | 8 | 0 | Pow/2 (min 5) | 3 | 1,800 | Target attacks anyone for 5 turns | carried by enemies |
| 84 | Warp | A | 0 | 100 | 5 | 0 | 1 | 5 | 7,500 | Moves an adjacent ally anywhere in reach | story or village gift |
| 85 | Rescue | B | 0 | 100 | 6 | 0 | Pow/2 (min 5) | 3 | 1,800 | Pulls a distant ally next to the user | story or village gift |
| 86 | Torch | D | 0 | 100 | 5 | 0 | Pow/2 (min 5) | 10 | 1,000 | Lights up a fogged area | story or village gift, shop, dropped by enemies, carried by allies |
| 87 | Hammerne | C | 0 | 100 | 7 | 0 | 1 | 3 | 1,800 | Refills a weapon or staff | chest |
| 88 | Unlock | D | 0 | 100 | 7 | 0 | 1-2 | 10 | 1,500 | Opens a door | shop |
| 89 | Barrier | C | 0 | 100 | 4 | 0 | 1 | 15 | 2,250 | +7 Res, fading by 1 a turn | story or village gift, shop, secret shop |
| 140 | Latona | S | 0 | 100 | 5 | 0 | whole map | 3 | 0 | Heals everyone fully and cures status | story or village gift |

## Monster and boss weapons

| ID | Name | Rank | Might | Hit | Weight | Crit | Range | Uses | Price | Notes | Found |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 139 | Sharp Claw | - | 14 | 65 | 14 | 0 | 1 | unlimited | 0 | Monsters and dragons only | carried by enemies |
| 143 | Naglfar | S | 25 | 95 | 18 | 0 | 1-2 | unlimited | 0 | - | carried by enemies |
| 144 | Wretched Air | A | 10 | 100 | 0 | 0 | 1-2 | unlimited | 0 | Monsters and dragons only; ignores defense; +10 Pow, +10 Skl, +20 Def, +10 Res while equipped | carried by enemies |
| 166 | Nightmare | - | 0 | 70 | 8 | 0 | 1-3 | 1 | 0 | Puts everyone in range to sleep | carried by enemies |
| 167 | Stone Shard | - | 10 | 65 | 0 | 0 | 1 | unlimited | 0 | Monsters and dragons only | **nowhere** |
| 168 | Demon Light | - | 15 | 60 | 0 | 0 | 1-3 | unlimited | 0 | Monsters and dragons only; +10 Pow, +10 Skl, +10 Def, +15 Res, +10 Lck while equipped | carried by enemies |
| 169 | Ravager | - | 15 | 85 | 0 | 10 | 1 | unlimited | 0 | Monsters and dragons only; +15 Pow, +15 Skl, +15 Def, +10 Res while equipped | carried by enemies |
| 170 | Dragonstone | - | 16 | 100 | 0 | 15 | 1 | 50 | 0 | Strong vs monsters; monsters and dragons only; +12 Pow, +12 Skl, +15 Def, +20 Res while equipped | carried by recruits |
| 171 | Demon Surge | - | 11 | 80 | 10 | 0 | 1-2 | unlimited | 0 | - | carried by enemies |
| 172 | Shadowshot | - | 13 | 70 | 20 | 5 | 3-10 | 5 | 0 | Can't be countered | carried by enemies |
| 173 | Rotten Claw | - | 7 | 80 | 8 | 0 | 1 | unlimited | 0 | Monsters and dragons only | carried by enemies |
| 174 | Fetid Claw | - | 12 | 75 | 10 | 0 | 1 | unlimited | 0 | Monsters and dragons only | carried by enemies |
| 175 | Poison Claw | - | 6 | 65 | 10 | 0 | 1 | unlimited | 0 | Poisons; monsters and dragons only | carried by enemies |
| 176 | Lethal Talon | - | 10 | 60 | 12 | 0 | 1 | unlimited | 0 | Poisons; monsters and dragons only | carried by enemies |
| 177 | Fiery Fang | - | 5 | 90 | 5 | 0 | 1 | unlimited | 0 | Monsters and dragons only | carried by enemies |
| 178 | Hellfang | - | 13 | 80 | 8 | 0 | 1 | unlimited | 0 | Monsters and dragons only | carried by enemies |
| 179 | Evil Eye | - | 7 | 85 | 6 | 0 | 1-2 | unlimited | 0 | - | carried by enemies |
| 180 | Crimson Eye | - | 14 | 70 | 13 | 5 | 1-2 | unlimited | 0 | - | carried by enemies |
| 181 | Stone | - | 0 | 65 | 8 | 0 | 1-3 | 5 | 0 | Petrifies | carried by enemies |

## Everything else

| ID | Name | Uses | Price | What it does | Found |
|---|---|---|---|---|---|
| 91 | Angelic Robe | 1 | 8,000 | +7 max HP | chest, story or village gift, secret shop, random monster drop |
| 92 | Energy Ring | 1 | 8,000 | +2 Pow | chest, secret shop, dropped by enemies, carried by enemies, carried by recruits, random monster drop |
| 93 | Secret Book | 1 | 8,000 | +2 Skl | chest, story or village gift, secret shop, dropped by enemies, random monster drop |
| 94 | Speedwing | 1 | 8,000 | +2 Spd | chest, secret shop, carried by enemies, random monster drop |
| 95 | Goddess Icon | 1 | 8,000 | +2 Lck | secret shop, carried by enemies, carried by recruits, carried by allies, random monster drop |
| 96 | Dragonshield | 1 | 8,000 | +2 Def | story or village gift, secret shop, carried by enemies, carried by recruits, random monster drop |
| 97 | Talisman | 1 | 8,000 | +2 Res | chest, story or village gift, secret shop, carried by enemies, random monster drop |
| 98 | Swiftsole | 1 | 8,000 | +2 Mov | story or village gift, random monster drop |
| 99 | Body Ring | 1 | 8,000 | +2 Con | story or village gift, secret shop, carried by enemies, random monster drop |
| 100 | Hero Crest | 1 | 10,000 | Promotes Mercenary, Myrmidon, Fighter, Journeyman | story or village gift, secret shop, dropped by enemies, carried by recruits, carried by allies, random monster drop |
| 101 | Knight Crest | 1 | 10,000 | Promotes Cavalier, Knight, Recruit | chest, story or village gift, secret shop, dropped by enemies, random monster drop |
| 102 | Orion's Bolt | 1 | 10,000 | Promotes Archer | story or village gift, secret shop, random monster drop |
| 103 | Elysian Whip | 1 | 10,000 | Promotes Pegasus Kn., Wyvern Rider | chest, secret shop, dropped by enemies, random monster drop |
| 104 | Guiding Ring | 1 | 10,000 | Promotes Priest, Cleric, Mage, Monk, Shaman, Troubadour, Pupil | chest, story or village gift, secret shop, dropped by enemies, carried by enemies, random monster drop |
| 105 | Chest Key | 1 | 300 | Opens a chest | shop, dropped by enemies |
| 106 | Door Key | 1 | 50 | Opens a door | dropped by enemies, carried by enemies |
| 107 | Lockpick | 15 | 1,200 | Opens doors and chests (thief types only) | secret shop, dropped by enemies, carried by enemies, carried by recruits, carried by allies |
| 108 | Vulnerary | 3 | 300 | Heals 10 HP | shop, dropped by enemies, carried by enemies, carried by recruits, carried by allies, random monster drop |
| 109 | Elixir | 3 | 3,000 | Heals all HP | chest, story or village gift, shop, dropped by enemies, carried by enemies, carried by recruits, carried by allies, random monster drop |
| 110 | Pure Water | 3 | 900 | +7 Res, fading by 1 a turn | story or village gift, shop, dropped by enemies, carried by enemies, random monster drop |
| 111 | Antitoxin | 3 | 450 | Cures poison | story or village gift, shop, dropped by enemies, carried by enemies, random monster drop |
| 112 | Torch | 5 | 500 | See further in fog, fading each turn | story or village gift, shop, random monster drop |
| 113 | Fili Shield | unlimited | 10,000 | Removes a flier's weakness to bows | dropped by enemies |
| 114 | Member Card | 1 | 6,000 | Lets the holder into secret shops | chest, dropped by enemies |
| 115 | Silver Card | 1 | 4,000 | Halves shop prices | story or village gift |
| 116 | White Gem | 1 | 20,000 | Sells for gold | chest, dropped by enemies, carried by allies, random monster drop |
| 117 | Blue Gem | 1 | 10,000 | Sells for gold | chest, dropped by enemies, random monster drop |
| 118 | Red Gem | 1 | 5,000 | Sells for gold | chest, story or village gift, dropped by enemies, carried by enemies, random monster drop |
| 119 | Gold | 1 | 0 | Money | **nowhere** |
| 121 | Chest Key (5 uses) | 5 | 1,500 | Opens a chest. A five-use version of the Chest Key | **nowhere** |
| 124 | Hoplon Guard | unlimited | 5,000 | Blocks critical hits | dropped by enemies, carried by enemies |
| 136 | Master Seal | 1 | 20,000 | Promotes Mercenary, Myrmidon, Fighter, Journeyman, Cavalier, Knight, Recruit, Archer, Pegasus Kn., Wyvern Rider, Priest, Cleric, Mage, Monk, Shaman, Troubadour, Pupil, Pirate, Brigand, Thief | chest, story or village gift, random monster drop |
| 137 | Metis's Tome | 1 | 0 | +5 to all growth rates, once per unit | story or village gift |
| 151 | Ocean Seal | 1 | 10,000 | Promotes Pirate, Brigand, Thief | chest, shop, secret shop, dropped by enemies, random monster drop |
| 152 | Lunar Brace | 1 | 0 | Promotes Lord | story or village gift |
| 153 | Solar Brace | 1 | 0 | Promotes Lord | story or village gift |
| 154 | 1 Gold | 1 | 1 | Money | random monster drop |
| 155 | 5 Gold | 1 | 5 | Money | random monster drop |
| 156 | 10 Gold | 1 | 10 | Money | random monster drop |
| 157 | 50 Gold | 1 | 50 | Money | random monster drop |
| 158 | 100 Gold | 1 | 100 | Money | random monster drop |
| 159 | 3,000 Gold | 1 | 3,000 | Money | bonus item list only |
| 160 | 5,000 Gold | 1 | 5,000 | Money | bonus item list only |
| 162 | Vulnerary (60 uses, a) | 60 | 6,000 | A copy of the Vulnerary | **nowhere** |
| 163 | Vulnerary (60 uses, b) | 60 | 6,000 | A copy of the Vulnerary | **nowhere** |
| 164 | Vulnerary (60 uses, c) | 60 | 6,000 | A copy of the Vulnerary | **nowhere** |
| 183 | Juna Fruit | 1 | 0 | Lowers level by 1 to 5 without lowering stats, so the levels can be earned again | **nowhere** |
| 184 | 150 Gold | 1 | 150 | Money | random monster drop |
| 185 | 200 Gold | 1 | 200 | Money | random monster drop |
| 186 | Black Gem | 1 | 30,000 | Sells for gold | dropped by enemies |
| 187 | Gold Gem | 1 | 40,000 | Sells for gold | dropped by enemies |

## Unused items

These numbers exist but nothing in the normal game hands them out. The ones named Dummy have no real name in the game.

| ID | Name | Type | Might | Hit | What is there |
|---|---|---|---|---|---|
| 10 | Dummy (sword) | Sword | 8 | 80 | Strong vs horse riders and armor; no class can use it |
| 61 | Dummy (S-rank anima) | Anima | 14 | 85 | has working numbers |
| 68 | Dummy (light, anti-wyvern) | Light | 6 | 85 | Strong vs wyverns and dragons |
| 119 | Gold | Item | - | - | Money |
| 121 | Chest Key (5 uses) | Item | - | - | Opens a chest. A five-use version of the Chest Key |
| 122 | Dummy (122) | Item | - | - | blank |
| 123 | Dummy (123) | Item | - | - | blank |
| 125 | Dummy (125) | Dance | - | - | Dancer ring |
| 126 | Dummy (126) | Dance | - | - | Dancer ring |
| 127 | Dummy (127) | Dance | - | - | Dancer ring |
| 128 | Dummy (128) | Dance | - | - | Dancer ring |
| 129 | Shadowkiller | Sword | 5 | 90 | Strong vs monsters |
| 130 | Bright Lance | Lance | 7 | 80 | Strong vs monsters |
| 131 | Fiendcleaver | Axe | 8 | 75 | Strong vs monsters |
| 132 | Beacon Bow | Bow | 6 | 85 | Strong vs monsters and fliers |
| 138 | Dummy (138) | Item | - | - | blank |
| 162 | Vulnerary (60 uses, a) | Item | - | - | blank |
| 163 | Vulnerary (60 uses, b) | Item | - | - | blank |
| 164 | Vulnerary (60 uses, c) | Item | - | - | blank |
| 167 | Stone Shard | Monster | 10 | 65 | Monsters and dragons only |
| 182 | Alacalibur | Anima | 8 | 85 | Strong vs fliers |
| 183 | Juna Fruit | Item | - | - | Lowers level by 1 to 5 without lowering stats, so the levels can be earned again |
| 188 | Dummy (188) | Sword | - | - | blank |
| 189 | Dummy (189) | Axe | - | - | blank |
| 190 | Dummy (190) | Dark | 11 | 80 | has working numbers |
| 191 | Dummy (191) | Dark | 11 | 80 | has working numbers |
| 192 | Dummy (192) | Sword | - | - | blank |
| 193 | Dummy (193) | Item | - | - | blank |
| 194 | Dummy (194) | Sword | - | - | blank |
| 195 | Dummy (195) | Lance | - | - | blank |
| 196 | Dummy (196) | Axe | 11 | 80 | has working numbers |
| 197 | Dummy (197) | Axe | 11 | 80 | has working numbers |
| 198 | Dummy (198) | Sword | - | - | blank |
| 199 | Dummy (199) | Bow | 11 | 80 | has working numbers |
| 200 | Dummy (200) | Lance | - | - | blank |
| 201 | Dummy (201) | Light | 11 | 80 | has working numbers |
| 202 | Dummy (202) | Dark | - | - | blank |
| 203 | Dummy (203) | Dark | - | - | blank |
| 204 | Dummy (204) | Item | - | - | blank |
| 205 | Dummy (205) | Dance | - | - | blank |

The game's leftover test maps and debug menu do use some of these. They are not counted here.
