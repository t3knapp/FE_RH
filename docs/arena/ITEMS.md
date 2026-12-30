# Every new kind of item

**The game has 49 free places for new kinds of item, CE to FE. We use 39 of them, and 10 are free: F5 to FE.** The design counts 45, because it also counts seven training weapons. Those and the four Fine weapons fit in places the original has but never uses.

An item is one number, its slot. FF is never used. Numbers and places are set in `game/tables/`, words in `game/text/`. **Before adding a kind, take the next free slot and write it down here.**

| Slots | What | Files | Piece |
|---|---|---|---|
| CE to DD | 16 weapons and tomes | `weapons` | 3c |
| DE to EB | 14 charms | `charms` | 3d makes them work |
| EC to F3 | 8 consumables | `consumables` | 3d makes them work |
| F4 | The Dragonstone | `beasts` | 4d |
| F5 to FE | **Free** | | |
| BC to BF, C2 to C4 | 7 training weapons | `rest` | 2b |
| C5 to C8 | 4 Fine weapons | `weapons` | 3c |
| C0, C9 to CB | Unused by the original too, one weapon kind each. Spare | | |

## Weapons and tomes

| Slot | Item | Kind | Might | Hit | Critical | Range | Uses | Rule | Looks like |
|---|---|---|---|---|---|---|---|---|---|
| CE | Peacock | Sword | 8 | 80 | 0 | 1 | 20 | Fell someone: 1 more roar a turn. | SWORD_SHAMSIR |
| CF | Parade | Lance | 10 | 75 | 0 | 1 | 20 | Fell someone: 1 more roar a turn. | LANCE_SLIM |
| D0 | Gilded Axe | Axe | 11 | 70 | 0 | 1 | 20 | Fell someone: 1 more roar a turn. | AXE_STEEL |
| D1 | Ribbon Bow | Bow | 9 | 75 | 0 | 2 | 20 | Fell someone: 1 more roar a turn. | BOW_KILLER |
| D2 | Fireworks | Anima | 8 | 85 | 0 | 1 to 2 | 20 | Fell someone: 1 more roar a turn. | ANIMA_ELFIRE |
| D3 | Rust | Anima | 6 | 85 | 0 | 1 to 2 | 20 | Cracks them: hits do 5 more. | ANIMA_THUNDER |
| D4 | Net | Lance | 0 | 80 | 0 | 1 to 2 | 10 | Holds them for a turn. | LANCE_JAVELIN |
| D5 | Flash | Light | 6 | 90 | 0 | 1 to 2 | 20 | Blinds them. | LIGHT_SHINE |
| D6 | Frostbite | Anima | 6 | 80 | 0 | 1 to 2 | 20 | Freezes them. | ANIMA_FIMBULVETR |
| D7 | Guard Sword | Sword | 8 | 75 | 0 | 1 | 20 | 2 more defense while in hand. | BLADE_STEEL |
| D8 | Guard Lance | Lance | 10 | 70 | 0 | 1 | 20 | 2 more defense while in hand. | LANCE_STEEL |
| D9 | Guard Axe | Axe | 11 | 65 | 0 | 1 | 20 | 2 more defense while in hand. | AXE_STEEL |
| DA | Devil Sword | Sword | 13 | 75 | 0 | 1 | 20 | Costs 3 health a swing. | BLADE_SILVER |
| DB | Devil Lance | Lance | 14 | 70 | 0 | 1 | 20 | Costs 3 health a swing. | LANCE_SILVER |
| DC | Headstone | Axe | 11 | 65 | 0 | 1 | 20 | 2 more for each who fell, up to 6. | AXE_HAMMER |
| DD | Dirge | Dark | 8 | 80 | 0 | 1 to 2 | 20 | 2 more for each who fell, up to 6. | DARK_LUNA |

## Fine weapons, in unused places

Rivals still carry iron in circuit 1, so iron keeps its places.

| Slot | Item | Kind | Might | Hit | Critical | Range | Uses | Rule | Looks like |
|---|---|---|---|---|---|---|---|---|---|
| C5 | Fine Sword | Sword | 10 | 75 | 0 | 1 | 20 | 2 stronger than steel | BLADE_IRON |
| C6 | Fine Lance | Lance | 12 | 70 | 0 | 1 | 20 | 2 stronger than steel | LANCE_STEEL |
| C7 | Fine Axe | Axe | 13 | 65 | 0 | 1 | 20 | 2 stronger than steel | AXE_STEEL |
| C8 | Fine Bow | Bow | 11 | 70 | 0 | 2 | 20 | 2 stronger than steel | BOW_STEEL |

## Poison weapons that became something else

| Slot | Item | Kind | Might | Hit | Critical | Range | Uses | Rule | Looks like |
|---|---|---|---|---|---|---|---|---|---|
| 08 | Matador | Sword | 8 | 75 | 0 | 1 | 20 | Lures them to whoever holds it. | its own |
| 18 | Salt Lance | Lance | 9 | 70 | 0 | 1 | 20 | Blinds them. | its own |
| 22 | Torch Axe | Axe | 10 | 65 | 0 | 1 | 20 | Sets them on fire. | its own |
| 30 | Fire Arrows | Bow | 8 | 70 | 0 | 2 | 20 | Sets them on fire. | its own |

## Charms

| Slot | Item | Name in the code | What it does | Icon |
|---|---|---|---|---|
| DE | Red Ribbon | `ITEM_RED_RIBBON` | Your criticals pay 1 more roar. You can't hit back. | 158 |
| DF | Ember Ring | `ITEM_EMBER_RING` | Fire heals you. | 143 |
| E0 | Long Tether | `ITEM_LONG_TETHER` | Swap places with a teammate up to three tiles away. | 101 |
| E1 | Beggar's Bowl | `ITEM_BEGGARS_BOWL` | A weapon on its last three uses hits 5 harder. | 221 |
| E2 | Cracked Mirror | `ITEM_CRACKED_MIRROR` | The first hit you take each fight hurts the attacker too. | 154 |
| E3 | Grave Candle | `ITEM_GRAVE_CANDLE` | Whoever you raise stands at full health. | 110 |
| E4 | Spare Hand | `ITEM_SPARE_HAND` | Once a fight: heal, do a trick or use an item, and still attack. | 125 |
| E5 | Big Belt | `ITEM_BIG_BELT` | Carry a third weapon. | 95 |
| E6 | Rabbit's Foot | `ITEM_RABBITS_FOOT` | Hit from the next tile, you hop away, back on balance. | 92 |
| E7 | Thrown Rose | `ITEM_THROWN_ROSE` | After an encore: 4 more damage, and you can't miss. | 172 |
| E8 | The Yoke | `ITEM_YOKE` | Take half of each hit on a teammate beside you. | 102 |
| E9 | Tall Plume | `ITEM_TALL_PLUME` | What you do for those beside you reaches the corners too. | 157 |
| EA | Unfinished Book | `ITEM_UNFINISHED_BOOK` | Each level raises four stats, not three. | 91 |
| EB | Broken Chain | `ITEM_BROKEN_CHAIN` | 1 attack and defense for each captain you spared, up to 3. | 144 |

## Consumables

| Slot | Item | Name in the code | What it does | Icon |
|---|---|---|---|---|
| EC | Raw Steak | `ITEM_RAW_STEAK` | Heals half your health. | 97 |
| ED | Caltrops | `ITEM_CALTROPS` | Hides spikes on a tile beside you. | 199 |
| EE | Firebomb | `ITEM_FIREBOMB` | Thrown up to three tiles. Burns them and everyone beside them. | 140 |
| EF | Powder Keg | `ITEM_POWDER_KEG` | Thrown up to three tiles. Burns everyone within two tiles of it. | 137 |
| F0 | Whetstone | `ITEM_WHETSTONE` | Gives a weapon three uses back. | 200 |
| F1 | Firewater | `ITEM_FIREWATER` | Costs a third of your health. 4 more damage this fight. | 106 |
| F2 | Bouquet | `ITEM_BOUQUET` | The next one you fell this turn pays 2 more roar. | 220 |
| F3 | Smoke Bomb | `ITEM_SMOKE_BOMB` | For a turn, nobody shoots or casts into or out of the tiles around. | 155 |

Four more consumables take over kinds the original has: Smelling Salts (6F, `ITEM_ANTITOXIN`), Elixir (6D), Pure Water (6E) and the Hoplon Shield (7C).

## Relics take no new place, but for one

Ten of the eleven are in the original: Garm 93, Siegmund 92, Audhulma 91, Nidhogg 94, Excalibur 3E, Sieglinde 85, Vidofnir 8E, Ivaldi 87, Gleipnir 4A, and Latona 8C. The Dragonstone would be AA, but that is a weapon with code of its own there, and ours is only ever eaten. So it has F4.

Beasts' claws stand in the places of the original's monster weapons, AD to B3.

Every other weapon in the packs reuses a kind of the original with new numbers. They are all in `game/tables/weapons.toml`.
