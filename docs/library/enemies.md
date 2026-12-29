# Enemies

Who the player fights in Sacred Stones, read from Tyler's clean US copy and its map placements. Full records are in `data/enemies.json`. Base stats, growths and battle art for every class are in [classes.md](classes.md).

## The short version

- Enemies use the same classes as the player, plus 24 monster class slots.
- Generic enemies get stats from their class and level. Bosses have their own fixed stats.
- The original game has an arena. Its opponents are built from a class list and then adjusted to be close to the fighter's own strength.

## Monsters

Typical stats at a given level, before any difficulty change. Real ones vary by about an eighth of the growth. The stronger form counts as promoted, so it gets 9 extra levels of growth (19 on Hard).

| Monster | Mov | Level | HP | Pow | Skl | Spd | Def | Res | Fights with | Weak as |
|---|---|---|---|---|---|---|---|---|---|---|
| Revenant | 4 | 1 | 25 | 2 | 0 | 0 | 0 | 0 | its own claws, fangs or breath | monster |
| Revenant | 4 | 10 | 34 | 6 | 3 | 2 | 1 | 1 | its own claws, fangs or breath | monster |
| Entombed | 5 | 1 | 43 | 7 | 2 | 3 | 1 | 1 | its own claws, fangs or breath | monster |
| Entombed | 5 | 10 | 50 | 10 | 4 | 4 | 2 | 2 | its own claws, fangs or breath | monster |
| Bonewalker | 5 | 1 | 20 | 4 | 2 | 3 | 3 | 0 | Sword, Lance | monster |
| Bonewalker | 5 | 10 | 27 | 8 | 5 | 5 | 4 | 1 | Sword, Lance | monster |
| Bonewalker (bow) | 5 | 1 | 18 | 4 | 3 | 2 | 3 | 0 | Bow | monster |
| Bonewalker (bow) | 5 | 10 | 24 | 7 | 7 | 5 | 4 | 1 | Bow | monster |
| Wight | 6 | 1 | 27 | 9 | 7 | 8 | 6 | 4 | Sword, Lance | monster |
| Wight | 6 | 10 | 33 | 12 | 10 | 10 | 8 | 6 | Sword, Lance | monster |
| Wight (bow) | 6 | 1 | 27 | 9 | 9 | 7 | 6 | 4 | Bow | monster |
| Wight (bow) | 6 | 10 | 33 | 11 | 11 | 9 | 8 | 6 | Bow | monster |
| Bael | 5 | 1 | 25 | 6 | 3 | 3 | 6 | 1 | its own claws, fangs or breath | monster |
| Bael | 5 | 10 | 32 | 10 | 6 | 5 | 8 | 2 | its own claws, fangs or breath | monster |
| Elder Bael | 6 | 1 | 44 | 12 | 7 | 7 | 11 | 6 | its own claws, fangs or breath | monster |
| Elder Bael | 6 | 10 | 51 | 16 | 10 | 9 | 13 | 7 | its own claws, fangs or breath | monster |
| Cyclops | 5 | 1 | 49 | 11 | 8 | 8 | 15 | 2 | Axe | monster |
| Cyclops | 5 | 10 | 57 | 13 | 11 | 10 | 17 | 4 | Axe | monster |
| Mauthe Doog | 7 | 1 | 16 | 4 | 10 | 10 | 2 | 0 | its own claws, fangs or breath | monster |
| Mauthe Doog | 7 | 10 | 22 | 7 | 14 | 14 | 3 | 2 | its own claws, fangs or breath | monster |
| Gwyllgi | 8 | 1 | 27 | 9 | 15 | 15 | 6 | 4 | its own claws, fangs or breath | monster |
| Gwyllgi | 8 | 10 | 33 | 11 | 18 | 18 | 8 | 6 | its own claws, fangs or breath | monster |
| Tarvos | 7 | 1 | 21 | 6 | 2 | 5 | 7 | 0 | Axe | horse and monster |
| Tarvos | 7 | 10 | 28 | 9 | 6 | 8 | 8 | 1 | Axe | horse and monster |
| Maelduin | 8 | 1 | 32 | 11 | 7 | 9 | 10 | 5 | Axe, Bow | horse and monster |
| Maelduin | 8 | 10 | 38 | 13 | 9 | 10 | 11 | 7 | Axe, Bow | horse and monster |
| Mogall | 5 | 1 | 15 | 2 | 1 | 2 | 2 | 4 | Dark | monster |
| Mogall | 5 | 10 | 20 | 6 | 4 | 5 | 3 | 7 | Dark | monster |
| Arch Mogall | 6 | 1 | 21 | 11 | 6 | 5 | 4 | 10 | Dark | monster |
| Arch Mogall | 6 | 10 | 25 | 16 | 8 | 8 | 5 | 12 | Dark | monster |
| Gorgon | 6 | 1 | 23 | 13 | 6 | 6 | 6 | 11 | Dark | monster |
| Gorgon | 6 | 10 | 27 | 19 | 8 | 8 | 7 | 14 | Dark | monster |
| Gargoyle | 6 | 1 | 19 | 6 | 3 | 6 | 6 | 0 | Lance | flier and monster |
| Gargoyle | 6 | 10 | 26 | 10 | 6 | 9 | 8 | 1 | Lance | flier and monster |
| Deathgoyle | 7 | 1 | 30 | 12 | 8 | 10 | 11 | 3 | Lance | flier and monster |
| Deathgoyle | 7 | 10 | 36 | 15 | 10 | 12 | 13 | 4 | Lance | flier and monster |
| Draco Zombie | 5 | 1 | 61 | 4 | 2 | 3 | 3 | 4 | its own claws, fangs or breath | flier and monster |
| Draco Zombie | 5 | 10 | 68 | 7 | 4 | 5 | 5 | 5 | its own claws, fangs or breath | flier and monster |
| Cyclops (rich drops) | 5 | 1 | 49 | 11 | 8 | 8 | 15 | 2 | Axe | monster |
| Cyclops (rich drops) | 5 | 10 | 57 | 13 | 11 | 10 | 17 | 4 | Axe | monster |
| Elder Bael (rich drops) | 6 | 1 | 44 | 12 | 7 | 7 | 11 | 6 | its own claws, fangs or breath | monster |
| Elder Bael (rich drops) | 6 | 10 | 51 | 16 | 10 | 9 | 13 | 7 | its own claws, fangs or breath | monster |

Mogall and Arch Mogall fly but bows get no bonus against them. Gorgon Eggs sit still, gain HP each turn and hatch into Gorgons. Phantoms are made by summoners, on either side.

### What random monsters carry and drop

This covers world map encounters, the Tower of Valni, the Lagdou Ruins and other maps with random monsters. Numbers are percent chances from the game's tables. The "rich drops" Cyclops and Elder Bael are separate class slots that always drop something.

| Monster | Most common weapons (%) | Chance of any drop | Best chances (%) |
|---|---|---|---|
| Revenant | Rotten Claw 95, Fetid Claw 5 | 10% | 50 Gold 4, 10 Gold 3, 100 Gold 1.5, 5 Gold 1, 1 Gold 0.5 |
| Entombed | Fetid Claw 70, Rotten Claw 25, Poison Claw 3, Lethal Talon 2 | 12% | 100 Gold 2.8, 50 Gold 2.1, Vulnerary 1.5, Antitoxin 1.5, 150 Gold 1.4 |
| Bonewalker | Iron Sword 19.2, Iron Lance 19.2, Steel Sword 8.8, Steel Lance 8.8, Javelin 7 | 12% | 50 Gold 2, Runesword 1.9, 10 Gold 1.5, Spear 1.1, 100 Gold 0.8 |
| Bonewalker (bow) | Iron Bow 55.8, Steel Bow 27, Poison Bow 7.2, Longbow 5, Killer Bow 3.5 | 10% | 50 Gold 2.1, 100 Gold 1.6, 10 Gold 0.9, Killer Bow 0.8, Short Bow 0.8 |
| Wight | Steel Lance 27.1, Steel Sword 17.2, Iron Blade 6.6, Iron Sword 3.3, Steel Blade 3.3 | 12% | 100 Gold 2, 50 Gold 1.5, Killer Lance 1.5, 150 Gold 1, Killing Edge 0.9 |
| Wight (bow) | Iron Bow 54.6, Steel Bow 26.4, Poison Bow 7, Longbow 6, Killer Bow 4.2 | 10% | 100 Gold 1.6, 50 Gold 1.2, Brave Bow 1.2, Killer Bow 1, Longbow 1 |
| Bael | Sharp Claw 70, Poison Claw 20, Lethal Talon 10 | 0% | - |
| Elder Bael | Sharp Claw 50, Poison Claw 30, Lethal Talon 20 | 5% | Elixir 0.7, Vulnerary 0.6, Angelic Robe 0.5, Energy Ring 0.5, Goddess Icon 0.5 |
| Cyclops | Steel Axe 35.8, Battle Axe 14.5, Devil Axe 7.5, Tomahawk 6.8, Iron Axe 6.5 | 10% | Tomahawk 2.1, Elixir 1.7, Brave Axe 1.2, Killer Axe 1.2, Vulnerary 0.9 |
| Mauthe Doog | Fiery Fang 100 | 0% | - |
| Gwyllgi | Hellfang 100 | 0% | - |
| Tarvos | Iron Axe 52.5, Steel Axe 14, Halberd 5, Killer Axe 4, Hammer 4 | 10% | Hand Axe 2.1, 50 Gold 1.2, 10 Gold 0.9, Swordslayer 0.6, Killer Axe 0.6 |
| Maelduin | Steel Axe 30.2, Battle Axe 11.5, Devil Axe 6, Steel Bow 6, Iron Axe 5.5 | 8% | Killer Bow 0.9, Tomahawk 0.9, Killer Axe 0.8, Brave Bow 0.8, Short Bow 0.8 |
| Mogall | Evil Eye 80, Crimson Eye 17, Shadowshot 3 | 6% | 50 Gold 1.6, 10 Gold 1.2, Elixir 0.8, Vulnerary 0.4, Pure Water 0.4 |
| Arch Mogall | Crimson Eye 85, Evil Eye 10, Shadowshot 5 | 6% | 100 Gold 1.6, 50 Gold 1.2, 150 Gold 0.8, Elixir 0.4, 200 Gold 0.4 |
| Gorgon | Demon Surge 60, Stone 37, Shadowshot 3 | 8% | 100 Gold 2, 50 Gold 1.5, 150 Gold 1, Elixir 0.9, 200 Gold 0.5 |
| Gargoyle | Iron Lance 35, Steel Lance 17.5, Javelin 10.5, Slim Lance 8.4, Toxin Lance 5.6 | 12% | Javelin 2.1, 50 Gold 1.6, 10 Gold 1.2, Short Spear 0.9, Elixir 0.8 |
| Deathgoyle | Steel Lance 45.5, Iron Lance 13, Toxin Lance 6.5, Short Spear 6, Killer Lance 5 | 8% | Killer Lance 1.4, Spear 1, Brave Lance 0.8, Horseslayer 0.6, Axereaver 0.6 |
| Draco Zombie | Wretched Air 100 | 4% | Dragonshield 1, Elixir 0.5, Goddess Icon 0.4, Angelic Robe 0.4, Energy Ring 0.4 |
| Cyclops (rich drops) | Battle Axe 34.6, Killer Axe 19.2, Devil Axe 15.4, Tomahawk 10, Steel Axe 3.9 | 100% | Angelic Robe 15, Energy Ring 15, Dragonshield 15, Knight Crest 8.4, Guiding Ring 8.4 |
| Elder Bael (rich drops) | Sharp Claw 90, Lethal Talon 10 | 100% | Elixir 16.8, Angelic Robe 8.7, Energy Ring 8.7, Dragonshield 8.7, Secret Book 7.2 |

## Generic enemies in the story

Levels are the ones written in the map data, before difficulty. Count is how many are placed across both routes, including reinforcements and scene extras that carry a weapon.

| Class | Count | Levels | Chapters | Carries most often |
|---|---|---|---|---|
| Cavalier M | 104 | 4-16 | 5x, 6, 8, 9 (Ephraim), 10 (Eirika), 10 (Ephraim), 12 (Ephraim), 13 (Eirika), 13 (Ephraim), 14 (Eirika), 15 (Eirika), 15 (Ephraim), 16 (Eirika), 16 (Ephraim), 17 (Eirika), 17 (Ephraim) | Steel Lance, Iron Lance, Javelin, Iron Sword, Steel Sword |
| Paladin M | 12 | 4-6 | 15 (Eirika), 15 (Ephraim), 17 (Eirika), 17 (Ephraim), 19 (Eirika), 19 (Ephraim) | Silver Lance, Steel Sword, Javelin, Silver Sword |
| Knight M | 77 | 3-18 | 5x, 6, 8, 9 (Ephraim), 13 (Eirika), 13 (Ephraim), 14 (Eirika), 14 (Ephraim), 16 (Eirika), 16 (Ephraim), 19 (Eirika), 19 (Ephraim) | Steel Lance, Iron Lance, Javelin, Door Key, Horseslayer |
| General M | 8 | 4-6 | 19 (Eirika), 19 (Ephraim) | Silver Lance, Brave Lance, Steel Lance |
| Thief | 15 | 3-20 | 3, 8, 16 (Eirika), 16 (Ephraim), 19 (Eirika), 19 (Ephraim), Lagdou Ruins | Lockpick, Iron Sword, Poison Sword |
| Mercenary M | 82 | 2-18 | 3, 5, 5x, 6, 7, 8, 9 (Eirika), 9 (Ephraim), 10 (Eirika), 10 (Ephraim), 12 (Ephraim), 13 (Eirika), 13 (Ephraim), 14 (Eirika), 14 (Ephraim), 15 (Eirika), 15 (Ephraim), 16 (Eirika), 16 (Ephraim), 19 (Eirika), 19 (Ephraim) | Iron Sword, Steel Sword, Iron Blade, Zanbato, Steel Blade |
| Hero M | 21 | 4-5 | 16 (Eirika), 17 (Eirika), 17 (Ephraim), 19 (Eirika), 19 (Ephraim) | Silver Sword, Silver Axe, Steel Blade, Brave Axe, Brave Sword |
| Myrmidon M | 33 | 5-18 | 5, 8, 9 (Eirika), 9 (Ephraim), 10 (Eirika), 10 (Ephraim), 14 (Eirika), 14 (Ephraim), 15 (Eirika), 15 (Ephraim), 16 (Ephraim), 19 (Eirika), 19 (Ephraim) | Steel Sword, Iron Sword, Killing Edge, Slim Sword, Lancereaver |
| Myrmidon F | 2 | 5 | 10 (Eirika), 12 (Ephraim) | Shamshir, Vulnerary, Elixir |
| Swordmaster M | 13 | 3-5 | 16 (Eirika), 16 (Ephraim), 17 (Eirika), 17 (Ephraim), 19 (Eirika), 19 (Ephraim) | Steel Sword, Silver Sword, Killing Edge |
| Archer M | 70 | 1-17 | 2, 3, 5, 5x, 6, 7, 8, 9 (Eirika), 9 (Ephraim), 10 (Eirika), 10 (Ephraim), 12 (Ephraim), 13 (Eirika), 13 (Ephraim), 14 (Eirika), 14 (Ephraim), 15 (Ephraim), 19 (Eirika), 19 (Ephraim) | Iron Bow, Steel Bow, Longbow, Goddess Icon, Short Bow |
| Sniper M | 10 | 2-5 | 9 (Eirika), 13 (Ephraim), 14 (Eirika), 14 (Ephraim), 19 (Eirika), 19 (Ephraim) | Silver Bow, Steel Bow, Brave Bow, Longbow |
| Ranger M | 13 | 1-5 | 10 (Eirika), 13 (Eirika), 15 (Eirika), 15 (Ephraim), 16 (Ephraim), 19 (Eirika), 19 (Ephraim) | Steel Sword, Steel Bow, Iron Bow, Silver Sword, Silver Bow |
| Wyvern Rider M | 43 | 8-17 | 10 (Ephraim), 13 (Eirika), 15 (Eirika), 15 (Ephraim), 17 (Eirika), 17 (Ephraim) | Steel Lance, Javelin, Slim Lance, Killer Lance, Elysian Whip |
| Wyvern Lord M | 2 | 3 | 17 (Eirika), 17 (Ephraim) | Silver Lance |
| Mage M | 56 | 4-17 | 5x, 6, 7, 8, 9 (Eirika), 9 (Ephraim), 10 (Eirika), 12 (Ephraim), 13 (Eirika), 13 (Ephraim), 14 (Eirika), 14 (Ephraim), 15 (Eirika), 15 (Ephraim), 16 (Eirika), 16 (Ephraim), 17 (Eirika), 17 (Ephraim) | Fire, Thunder, Elfire, Chest Key, Elixir |
| Sage M | 7 | 4-10 | 16 (Eirika), 16 (Ephraim), 17 (Eirika), 17 (Ephraim) | Fimbulvetr, Elfire, Divine, Purge, Bolting |
| Mage Knight M | 2 | 5 | 19 (Eirika), 19 (Ephraim) | Elfire |
| Bishop M | 2 | 6 | 14 (Ephraim) | Shine, Silence, Sleep |
| Shaman M | 64 | 3-16 | 5x, 6, 8, 9 (Eirika), 9 (Ephraim), 10 (Ephraim), 12 (Ephraim), 13 (Ephraim), 14 (Eirika), 14 (Ephraim), 15 (Eirika), 15 (Ephraim), 16 (Eirika), 16 (Ephraim) | Flux, Luna, Guiding Ring, Nosferatu, Eclipse |
| Druid M | 31 | 3-10 | 14 (Ephraim), 16 (Eirika), 16 (Ephraim), 17 (Eirika), 17 (Ephraim), 19 (Eirika), 19 (Ephraim) | Luna, Nosferatu, Flux, Eclipse, Berserk |
| Rogue | 2 | 1 | 14 (Eirika), 14 (Ephraim) | Member Card, Steel Sword, Vulnerary, Elixir |
| Great Knight M | 12 | 3-6 | 13 (Ephraim), 16 (Eirika), 16 (Ephraim), 17 (Eirika), 17 (Ephraim), 19 (Eirika), 19 (Ephraim) | Silver Axe, Steel Sword, Steel Axe, Silver Lance, Red Gem |
| Fighter | 104 | 1-17 | Prologue, 1, 5, 5x, 6, 7, 8, 9 (Eirika), 9 (Ephraim), 10 (Eirika), 10 (Ephraim), 12 (Ephraim), 13 (Eirika), 13 (Ephraim), 14 (Eirika), 14 (Ephraim), 15 (Eirika), 15 (Ephraim), 16 (Eirika), 16 (Ephraim), 17 (Eirika), 17 (Ephraim), 19 (Eirika), 19 (Ephraim) | Iron Axe, Steel Axe, Hand Axe, Hammer, Poison Axe |
| Warrior | 23 | 2-8 | 13 (Eirika), 16 (Eirika), 16 (Ephraim), 17 (Eirika), 17 (Ephraim), 19 (Eirika), 19 (Ephraim) | Silver Axe, Steel Axe, Hand Axe, Steel Bow, Swordslayer |
| Brigand | 29 | 2-13 | 2, 3, 5, 10 (Eirika), 13 (Eirika), 13 (Ephraim), 15 (Eirika) | Iron Axe, Hand Axe, Steel Axe, Vulnerary, Pure Water |
| Pirate | 16 | 9-11 | 9 (Eirika), 10 (Ephraim), 12 (Ephraim), 13 (Ephraim) | Iron Axe, Hand Axe, Steel Axe, Ocean Seal |
| Berserker | 6 | 3-6 | 15 (Eirika), 15 (Ephraim), 17 (Eirika), 17 (Ephraim) | Devil Axe, Hand Axe, Dragon Axe, Dragonshield, Silver Axe |
| Monk | 7 | 4-14 | 5x, 14 (Eirika), 16 (Ephraim) | Lightning |
| Priest | 14 | 3-14 | 6, 9 (Ephraim), 10 (Eirika), 13 (Eirika), 14 (Eirika), 14 (Ephraim), 16 (Eirika), 16 (Ephraim) | Physic, Mend, Sleep, Heal, Berserk |
| Recruit | 4 | 1-4 | 9 (Eirika), 9 (Ephraim), 13 (Eirika) | Slim Lance, Speedwing, Vulnerary, Goddess Icon |
| Pegasus Knight | 18 | 9-13 | 10 (Eirika), 13 (Ephraim), 15 (Eirika), 15 (Ephraim) | Steel Lance, Javelin, Slim Lance, Iron Lance, Talisman |
| Falcon Knight | 1 | 1 | 10 (Eirika) | Steel Lance |
| Troubadour | 7 | 3-12 | 6, 10 (Ephraim), 13 (Ephraim), 15 (Eirika), 15 (Ephraim) | Mend, Physic, Sleep, Elixir, Energy Ring |
| Valkyrie | 5 | 3-4 | 16 (Ephraim), 17 (Eirika), 17 (Ephraim) | Lightning, Elixir, Divine |
| Soldier | 77 | 2-14 | 1, 5, 5x, 6, 7, 8, 9 (Eirika), 9 (Ephraim), 10 (Eirika), 10 (Ephraim), 13 (Eirika), 13 (Ephraim), 14 (Eirika), 14 (Ephraim), 16 (Ephraim) | Iron Lance, Steel Lance, Javelin, Door Key, Slim Lance |
| Fleet | 2 | 10 | 10 (Ephraim) | Ballista, Secret Book |
| Revenant | 30 | 1-10 | 4, 11 (Eirika), 11 (Ephraim), 12 (Eirika) | Rotten Claw, Vulnerary, Fetid Claw |
| Entombed | 6 | 3-5 | 11 (Eirika), 11 (Ephraim), 12 (Eirika), 12 (Ephraim), Tower of Valni | Fetid Claw, Poison Claw |
| Bonewalker | 56 | 1-14 | 4, 11 (Eirika), 11 (Ephraim), 12 (Eirika), 12 (Ephraim), Lagdou Ruins, Tower of Valni | Iron Sword, Iron Lance, Steel Lance, Chest Key, Javelin |
| Bonewalker (bow) | 18 | 7-11 | 11 (Eirika), 11 (Ephraim), 12 (Ephraim), Tower of Valni | Iron Bow, Longbow, Poison Bow, Steel Bow |
| Wight | 78 | 3-19 | 11 (Ephraim), 20 (Eirika), 20 (Ephraim), 21 (Eirika), 21 (Ephraim), Lagdou Ruins, Tower of Valni | Steel Lance, Steel Sword, Javelin, Door Key, Lancereaver |
| Wight (bow) | 35 | 3-19 | 20 (Eirika), 20 (Ephraim), 21 (Eirika), 21 (Ephraim), Melkaen Coast, Lagdou Ruins, Tower of Valni | Steel Bow, Longbow, Short Bow, Killer Bow, Door Key |
| Bael | 31 | 1-16 | 6, 12 (Eirika), 12 (Ephraim), 18 (Eirika), 18 (Ephraim) | Sharp Claw, Poison Claw |
| Elder Bael | 34 | 5-18 | 20 (Eirika), 20 (Ephraim), 21 (Eirika), 21 (Ephraim), Melkaen Coast, Lagdou Ruins, Tower of Valni | Sharp Claw, Lethal Talon, Poison Claw |
| Cyclops | 18 | 4-20 | 20 (Eirika), 20 (Ephraim), Melkaen Coast, Lagdou Ruins, Tower of Valni | Steel Axe, Tomahawk, Hand Axe, Antitoxin, Halberd |
| Mauthe Doog | 14 | 8-10 | 11 (Eirika), 12 (Eirika), 12 (Ephraim) | Fiery Fang |
| Gwyllgi | 11 | 5-8 | 20 (Eirika), 20 (Ephraim), 21 (Eirika), 21 (Ephraim), Tower of Valni | Hellfang |
| Tarvos | 2 | 9 | 12 (Eirika) | Steel Axe |
| Maelduin | 33 | 4-20 | 20 (Eirika), 20 (Ephraim), 21 (Eirika), 21 (Ephraim), Lagdou Ruins | Steel Axe, Swordslayer, Steel Bow, Hand Axe, Poison Axe |
| Mogall | 45 | 1-16 | 4, 11 (Eirika), 11 (Ephraim), 12 (Eirika), 18 (Eirika), 18 (Ephraim), 20 (Eirika), 20 (Ephraim) | Evil Eye |
| Arch Mogall | 33 | 5-20 | 20 (Eirika), 20 (Ephraim), 21 (Eirika), 21 (Ephraim), Melkaen Coast, Lagdou Ruins, Tower of Valni | Crimson Eye, Shadowshot |
| Gorgon | 42 | 5-19 | 18 (Eirika), 18 (Ephraim), 20 (Eirika), 20 (Ephraim), 21 (Eirika), 21 (Ephraim), Melkaen Coast, Lagdou Ruins, Tower of Valni | Demon Surge, Stone, Shadowshot |
| Gorgon Egg | 48 | 1-4 | 18 (Eirika), 18 (Ephraim) | Demon Surge, Stone, Shadowshot |
| Gargoyle | 70 | 1-17 | 11 (Eirika), 11 (Ephraim), 12 (Eirika), 12 (Ephraim), 18 (Eirika), 18 (Ephraim), 20 (Eirika), 20 (Ephraim), Tower of Valni | Steel Lance, Iron Lance, Javelin, Toxin Lance, Horseslayer |
| Deathgoyle | 29 | 2-20 | 11 (Eirika), 20 (Eirika), 20 (Ephraim), 21 (Eirika), 21 (Ephraim), Lagdou Ruins | Steel Lance, Javelin, Axereaver, Horseslayer |
| Draco Zombie | 8 | 10-20 | 21 (Eirika), 21 (Ephraim), Lagdou Ruins | Wretched Air |

## Bosses

Exact stats on Easy and Normal. Hard adds a few levels of the class's growth. Weapon bonuses are not included. An asterisk means the last item is dropped.

| Boss | Class | Level | HP | Pow | Skl | Spd | Lck | Def | Res | Con | Items | Chapters |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| O'Neill | Fighter | 4 | 23 | 6 | 4 | 7 | 0 | 2 | 0 | 11 | Iron Axe | Prologue |
| Valter (prologue) | Wyvern Knight M | 5 | 34 | 13 | 14 | 14 | 2 | 10 | 6 | 11 | Silver Lance | Prologue |
| Breguet | Knight M | 4 | 20 | 8 | 2 | 1 | 2 | 9 | 0 | 13 | Iron Lance | 1 |
| Bazba | Brigand | 6 | 25 | 8 | 5 | 7 | 1 | 5 | 2 | 12 | Steel Axe | 2 |
| Bone | Brigand | 4 | 23 | 6 | 4 | 5 | 0 | 4 | 0 | 12 | Iron Axe | 2 |
| Bazba | Brigand | 6 | 25 | 8 | 5 | 7 | 1 | 5 | 2 | 12 | Steel Axe, Hand Axe | 3 |
| Entombed (ch 4) | Entombed | 1 | 35 | 3 | 0 | 1 | 0 | 0 | 0 | 6 | Fetid Claw | 4 |
| Saar | Knight M | 8 | 30 | 11 | 7 | 3 | 4 | 11 | 3 | 13 | Javelin | 5 |
| Zonta | Mercenary M | 8 | 25 | 9 | 8 | 9 | 4 | 6 | 6 | 9 | Steel Blade | 5x |
| Novala | Shaman M | 10 | 28 | 10 | 8 | 6 | 7 | 5 | 9 | 7 | Flux | 6 |
| Murray | Cavalier M | 12 | 32 | 8 | 9 | 10 | 7 | 7 | 6 | 9 | Steel Sword, Javelin, Knight Crest* | 7 |
| Tirado | General M | 1 | 40 | 13 | 8 | 5 | 2 | 14 | 8 | 15 | Silver Lance, Javelin | 8 |
| Binks | Warrior | 5 | 42 | 16 | 10 | 8 | 3 | 12 | 8 | 13 | Steel Axe, Steel Bow | 9 (Eirika) |
| Gheb | Warrior | 5 | 45 | 18 | 8 | 6 | 1 | 13 | 5 | 16 | Iron Axe, Killer Axe* | 9 (Ephraim) |
| Pablo | Sage M | 7 | 36 | 13 | 9 | 12 | 9 | 7 | 17 | 7 | Divine, Guiding Ring* | 10 (Eirika) |
| Beran | Ranger M | 7 | 43 | 15 | 13 | 14 | 6 | 14 | 12 | 9 | Lancereaver, Killer Bow, Longbow | 10 (Ephraim) |
| Wight (ch 11) | Wight | 8 | 36 | 12 | 15 | 13 | 1 | 9 | 9 | 9 | Steel Sword | 11 (Eirika) |
| Deathgoyle (ch 11) | Deathgoyle | 8 | 37 | 13 | 14 | 14 | 0 | 13 | 5 | 11 | Short Spear* | 11 (Ephraim) |
| Maelduin (ch 12) | Maelduin | 9 | 40 | 14 | 10 | 9 | 0 | 13 | 11 | 12 | Halberd, Steel Bow* | 12 (Eirika) |
| Caellach | Hero M | 12 | 47 | 19 | 14 | 13 | 14 | 15 | 13 | 13 | Tomahawk, Silver Axe, Hoplon Guard* | 12 (Ephraim), 15 (Eirika), 15 (Ephraim) |
| Cyclops (ch 12) | Cyclops | 9 | 58 | 15 | 8 | 9 | 0 | 15 | 10 | 16 | Hand Axe, Swordslayer* | 12 (Ephraim) |
| Aias | Great Knight M | 10 | 46 | 18 | 11 | 10 | 11 | 19 | 12 | 14 | Short Spear, Silver Blade, Swordslayer, Knight Crest* | 13 (Eirika) |
| Caellach | Hero M | 12 | 47 | 19 | 14 | 13 | 14 | 15 | 13 | 13 | Silver Axe | 13 (Eirika) |
| Selena | Mage Knight F | 11 | 38 | 13 | 13 | 16 | 10 | 11 | 17 | 6 | Bolting, Elfire | 13 (Ephraim) |
| Carlyle | Swordmaster M | 11 | 41 | 12 | 17 | 18 | 8 | 9 | 10 | 9 | Wind Sword | 14 (Eirika) |
| Vigarde | General M | 13 | 52 | 21 | 14 | 11 | 9 | 20 | 12 | 17 | Spear, Knight Crest* | 14 (Ephraim) |
| Valter | Wyvern Knight M | 13 | 45 | 19 | 17 | 17 | 3 | 13 | 12 | 11 | Spear, Killer Lance, Fili Shield* | 15 (Eirika), 15 (Ephraim) |
| Orson | Paladin M | 13 | 48 | 18 | 15 | 14 | 6 | 14 | 11 | 12 | Spear, Silver Sword | 16 (Eirika) |
| Orson | Paladin M | 13 | 48 | 18 | 15 | 14 | 6 | 14 | 11 | 12 | Runesword, Silver Lance | 16 (Ephraim) |
| Lyon (ch 17) | Necromancer | 14 | 44 | 22 | 13 | 11 | 4 | 17 | 19 | 7 | Fenrir, Nosferatu* | 17 (Eirika), 17 (Ephraim) |
| Gorgon (ch 18) | Gorgon | 15 | 44 | 18 | 14 | 11 | 3 | 10 | 19 | 11 | Demon Surge, Stone | 18 (Eirika), 18 (Ephraim) |
| Riev | Bishop M | 16 | 49 | 14 | 21 | 19 | 9 | 16 | 18 | 7 | Aura* | 19 (Eirika), 19 (Ephraim) |
| Morva | Manakete (Morva) | 18 | 62 | 16 | 10 | 13 | 7 | 4 | 8 | 25 | Wretched Air | 20 (Eirika), 20 (Ephraim) |
| Lyon (ch 21) | Necromancer | 18 | 73 | 29 | 19 | 15 | 9 | 26 | 29 | 7 | Naglfar | 21 (Eirika), 21 (Ephraim) |
| Fomortiis | Demon King | 20 | 120 | 23 | 20 | 18 | 10 | 25 | 25 | 25 | Demon Light, Ravager, Nightmare | Final |

## How the original arena picks an opponent

1. **Class.** It is picked at random from a list set by the fighter's best weapon type. A promoted fighter always meets a promoted opponent.
   - Sword, lance or axe: Berserker, Bishop, Brigand, Cavalier, Druid, Falcon Knight, Fighter, General, Hero, Knight, Mage, Mercenary, Myrmidon, Paladin, Pegasus Knight, Pirate, Sage, Shaman, Soldier, Swordmaster, Valkyrie, Warrior, Wyvern Lord, Wyvern Rider.
   - Bow: Archer, Bishop, Druid, Mage, Sage, Shaman, Sniper, Valkyrie.
   - Magic: Archer, Berserker, Bishop, Brigand, Cavalier, Druid, Falcon Knight, Fighter, General, Hero, Knight, Mage, Mercenary, Myrmidon, Paladin, Pegasus Knight, Pirate, Sage, Shaman, Sniper, Soldier, Swordmaster, Thief, Valkyrie, Warrior, Wyvern Lord, Wyvern Rider.
   - The common unpromoted classes are listed two or three times in the first and last lists, so they come up more.
2. **Level.** The fighter's level, plus or minus up to 4. Once that fighter has fought 5 arena rounds, 7 more.
3. **Stats.** Built from the class at 1.2 times that level, or 2.4 times on Hard.
4. **Weapons.** Both sides get a basic weapon of their best type: iron, Fire, Lightning or Flux. If either uses a bow, the fight is at 2 tiles.
5. **Evening out.** The game scores both fighters. While the scores are more than 20% apart, it nudges every stat of the opponent up or down, up to 10 times.
6. **No stalemates.** If the fighter would do less than a sixth of the opponent's HP, the opponent loses 4 Def or Res and gains 1 Spd and Skl. If the opponent would do too little, it gains 3 Pow, 2 Spd and 2 Skl and a better weapon. This happens up to 5 times.
7. **Money.** The stake is 800, plus or minus 5 for each point of difference in score. A stronger opponent pays more.
