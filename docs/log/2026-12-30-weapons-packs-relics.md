# 2026-12-30: weapons, packs and relics

Piece 3c of [BUILD_PLAN.md](../BUILD_PLAN.md): B96 and B97.

## What happened

- [ITEMS.md](../arena/ITEMS.md) lists every new kind of item with its place, numbers, icon and battle look. 38 of the 49 free places are used.
- **Weapons:** 16 new kinds and four Fine ones, and new numbers for what the packs reuse. Every rule on them works, and stands in the item's help.
- **Relics:** ten of the eleven. They never break and nobody can knock them loose. Sieglinde can be found, but its rule needs the class powers of 3a. The Dragonstone comes with the beasts.
- **Packs:** all thirteen, with a page to look into each. A relic takes the place of one of an elite's three packs in 5, 15 or 30% of cases, by circuit.
- **Looted iron** has at most 10 uses left.
- All 90 weapons were played in the battle picture, near and far and with a critical. Nothing got stuck, and each looked right.

- **Found by the review, fixed:** Ivaldi took the roar for a plain second strike. Elites paid relics at the next circuit's odds. A disarmed rival, or the Collector, could walk off with your relic for good.

## Good to know

- `gWares` in `gear.c` says which pack and tier an item belongs to. Add new items there.
- `Weapon_` in `weapons.h` and `Relic_` in `relics.h` answer what an item does to a blow.
- **An axe hangs the battle picture for good if whoever swings it also has a rank in magic.** The original never had such a class. Piece 3a knows.
- A class without a picture for its weapon falls back to the map animation. A test of the battle picture needs a class that fits the weapon, and only that rank.
- The box in battle cuts off names longer than "Heavy Spear".
- Rolling three packs takes up to 26 frames.

## What is next

- 3d makes the charms and consumables work. 3a adds Sieglinde's rule, and 3e has to ask `Relic_CountsTwice` for Vidofnir.
- Nothing here is simulated. The strongest suspects are Show-Offs on a Hero, and mending weapons from the Junk Heap.
- Tyler's rows are in [QUESTIONS.md](../QUESTIONS.md) under 3c.
