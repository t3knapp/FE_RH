# How units grow

A pitch for Tyler to react to. Nothing here is settled. Numbers are starting guesses to tune by playing.

## What we are after

Tyler's principles, 2026-12-23: fun is the focus. Much of the fun of Fire Emblem is progression and planning a unit's growth. Classes, perks, artifacts and trinkets are all welcome if they create that. Few chapters may make it hard to feel.

**The answer to few chapters is more decisions per chapter, not only bigger numbers.** A normal campaign spreads about one promotion choice per unit over many chapters. Here, every unit you use should reach a real choice about every second chapter, and you can see the choices coming so you can plan for them.

## Pace

| After chapter | Level | What happens |
|---|---|---|
| Start | 1 | The whole path is visible: both promotions and every perk |
| 1 | 3 | **Perk 1:** pick one of two |
| 3 | 6 | **Perk 2:** pick one of two |
| 4 | 8 | **Promotion:** pick one of two classes, halfway through the game |
| 6 | 3 promoted | **Perk 3:** depends on the class you chose |
| 7 | 6 promoted | **Capstone:** one strong perk, in time for the last chapter |

- That is about two levels a chapter for a unit you use. My rough estimate is that normal experience gives about one and a half with this roster, so experience needs a boost.
- Promotion comes from level alone. This replaces the earlier idea of about 5 promotion items, which would have locked most of the cast out of the best part.
- **No empty level-ups.** Every level raises at least two stats. Growth stays a little random but never wasted, so plans hold up.
- Units who join late arrive at a fair level with their perk picks **unspent**, so you still get to shape them.

## Perks

Each class has a small tree about **how** it holds: soak damage, punish attackers, or help the people beside it. Three examples, using skills that already exist in the C-SkillSys add-on:

| Class | Perk 1 | Perk 2 |
|---|---|---|
| **Knight** | *Steady Stance:* +6 defense when attacked, or *Provoke:* enemies prefer to attack you | *Obstruct:* enemies cannot slip past you while above half health, or *Renewal:* heal 30% each turn |
| **Archer** | *Alert Stance:* +15 avoid after waiting, or *Magic Eye:* no accuracy loss at range | *Vantage:* strike first below half health, or *Bond:* allies within 3 tiles hit harder |
| **Myrmidon** | *Darting Stance:* +6 speed when attacked, or *Patience:* +10 avoid when attacked | *Vantage*, or *Canto:* move again after fighting |

Two knights could then play very differently: *Provoke* with *Renewal* is a magnet, *Steady Stance* with *Obstruct* is a cork.

## Trinkets

One slot per unit. Found in caches, never sold, and free to move between units in the lull. The blacksmith can improve one once, for hours and salvage.

| Trinket | Effect | Improved |
|---|---|---|
| Gatekeeper's Key | +3 defense while standing in a gate or breach | Also +10 avoid |
| Cracked Bell | Nearby allies +10 hit | Also +5 crit |
| Miner's Lamp | See 3 tiles farther in fog | Also +1 move in ruins |
| Relief Banner | Heals 5 a turn if the unit does not move | Heals 10 |
| Broken Lance Tip | First hit taken each chapter deals half damage | First two hits |
| Poacher's Snare | An enemy who attacks this unit cannot move next turn | Also -5 defense |

A trinket should suggest a build, not just add a number. This also makes pushing out matter more: caches hold pieces of a plan.

## Keepsakes

Planning a unit for hours and losing them to one bad roll could kill the fun, and in this hack anyone can die. So when a unit dies, they leave a **keepsake**: a trinket carrying one perk they had learned. Give it to someone else, and part of that work lives on.

Harrod dies holding the gate in chapter 6. Bram carries his badge into chapter 8, and enemies still cannot get past.

## Training

Hours in the lull can also buy growth: **drill** (1 hour) gives a unit who sat out most of a level. It competes with repairs and healing, so it is a real choice, and it keeps the bench alive.

## Example: Harrod, planned two ways

| | The Cork | The Magnet |
|---|---|---|
| Perk 1 | Steady Stance | Provoke |
| Perk 2 | Obstruct | Renewal |
| Promotion | General | Great Knight |
| Trinket | Gatekeeper's Key | Relief Banner |
| Plays like | Stands in the breach and nothing gets through | Stands in the courtyard and everything comes to him |

## Holding first

Tyler wants the focus on holding, with maybe one chapter of riding out. So both promotions should be good ways to hold, and "ride" stops being half of every choice. Chapter 5, The Sally, stays as the one ride chapter. `CAST.md` still describes the older hold or ride idea and changes once the classes are picked.

## What this needs built

- **C-SkillSys** ([source](https://github.com/FireEmblemUniverse/fe8u-cskillsys), MIT licensed) already has the skills named above, a screen to equip learned skills, skills attached to items, and level-up modes that avoid empty levels. That changes the earlier plan to do without a skill system.
- **It learns skills only at levels 5, 10, 15** and has no "pick one of two" screen that I found, so the pace and the choice need our own code.
- **Keepsakes, trinket slots and drill** are new code.
- **Costs:** a heavier setup (it needs Wine and Haskell to build) and a long list of community patches it conflicts with. Test it in a spike before relying on it.

## Risks

- **Too much to read.** 13 units with trees, trinkets and residents is a lot. Two options at a time, and short effects.
- **Balance.** Stacked defense perks can make one unit unbeatable in a gap. Enemies need answers: magic, armor breakers, ladders elsewhere.
- **Scope.** If something must go, cut in this order: trinket improvements, drill, capstones. Perks and promotion are the core.

## If eight chapters still feels short

The map is already built, so an extra chapter costs less here than in a normal hack. Growing to 10 is the first lever, after playing chapters 1 to 3.
