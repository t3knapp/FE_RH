# Rewards: levels, item packs and consumables

**Item packs are paused, and this is a saved draft.** Tyler, 2026-12-28: "I think before items let's talk classes and houses as I want to design items to fit the class, house and past lives mechanics for meshing". Come back to the themes and contents once classes, houses and Past Lives have a shape. Levels don't wait for that.

## What Tyler said

2026-12-28:

> Yeah I think exp (levels) is a static reward, like gold in slay the spire. A reward can give more. Maybe we auto promote at a certain level? So the extra exp leads to early promote. Item packs can be another reward, I'd say groups of 2-3 items with rarity rolls and themes (armor buster, crit, etc.) legendary roll has only 1 relic tier weapon and is a rare reward from elites? Consumables (healing, antitoxin, firebombs, etc) as another reward with vulnary always included. As you progress the weapons and consumables steadily roll more rare

And on whether you choose the class at promotion: "Yes you get 2-3 options that vary in theme."

Everything below is Claude's proposal for making that work, unless it says Tyler.

## Levels

- **Every fight gives everyone alive one level,** win style and kills don't matter. In the game's own terms that is 100 exp.
- **You promote at levels 3, 6 and 9:** first class, champion, legend. You start at level 1, so with no extra exp each promotion lands on a circuit's big fight.
- **Each promotion offers two or three classes with different themes** (Tyler).
- **A training reward** is also a pick of three: 100 exp for one fighter, 60 each for two, or 40 for everyone.
- **One extra lesson per fighter per circuit,** wherever it comes from.

| Extra lessons | First class | Champion | Legend |
|---|---|---|---|
| None | Fight 3 | Fight 6 | Fight 9 |
| One each circuit, as early as possible | Fight 2 | Fight 5 | Fight 7 |
| One after every fight, no limit | Fight 2 | Fight 4 | Fight 5 |

The limit is what stops the snowball. With it, the Warlord's doubled bonus arrives at fight 5 at the earliest, one fight sooner than we tested. **That case has not been simulated.**

**Still open**

- **Should everyone who stays become a legend?** On levels alone they would, at the last fight. The older rule was "you can't make four". One fix: legend still needs two epithets, so deeds decide who gets there.
- **Does champion still need an epithet?** Probably not. A promotion that is due and doesn't happen feels like a bug.
- **How do you steer someone between promotions?** Marks used to do that. Now the class pick does nearly all of it.

## What leaned on training marks

Levels replace marks, so these need rework in their own step:

| Where | What it said | What happens to it |
|---|---|---|
| TEAM.md, classes | Recipes of 3 and 7 marks | Done. You pick from three classes, then add one you turned down |
| TEAM.md, GROWTH.md, legend | Ten marks and two epithets | Done. Level 9. Whether it also needs epithets is still open |
| GROWTH.md, late recruits | Arrive with 2, 4 or 7 marks | Done. They arrive at about the team's level, set per stage ([table](BREAK.md)) |
| RUN.md, festival | Two marks after fights 3 and 6 | Not needed. Everyone promotes around then anyway |
| PATH.md, Yard and old gladiator | A mark given or taken | A lesson given, a level taken |
| HOUSES.md, the Banner | Gives a mark to a fighter | Dropped. The Banner shares a class power instead |
| HOUSES.md, the Beastmaster | Meals work like marks | Beasts level like people, and eat the gear you win to choose a form |
| Past Lives, Scholar | Better level-ups, extra marks | Still works for level-ups. The extra mark needs a new version |

## What the road can pay (draft)

Four kinds instead of three: **recruit, training, item pack, consumables.**

Each circuit's map has six road fights. This spread works: two recruits, one training, one item pack, one elite item pack, one consumables. Four of the six routes meet exactly one recruit, no route meets more than one training, and four routes avoid the elite.

For the big fight, you name the kind yourself before it starts. So a team that passed up both recruits can still fill its fourth place by fight 4.

**A promise we can't keep:** the design said every route reaches a recruit by fight 3. On this map shape that forces a whole round to pay nothing but recruits. The version above replaces it.

**Elites** are the blood bouts we already have: one per circuit, danger 3, always avoidable.

## Item packs (paused draft)

After the win you see three packs with different themes and keep one. Each pack holds two or three items: a headline weapon that fits the theme, and one or two partners. **Someone on your team can use at least one weapon in every pack.**

Each item rolls its own rarity. A theme with nothing at that rarity gives the next one down.

| Theme | Good for | Common | Uncommon | Rare |
|---|---|---|---|---|
| **Armor Buster** | Iron Wall, Varr | Armorslayer, Hammer, Heavy Spear | | Rapier |
| **Rider Down** | The Pack | Horseslayer, Halberd, Zanbato | | |
| **Blood Show** (crit) | Filling the roar | Slim Sword, Slim Lance, Thunder | Shamshir, Short Bow | Killer weapons |
| **Long Arm** | Crossing open sand | Javelin, Hand Axe | Short Spear, Longbow, Light Brand | Spear, Tomahawk, Wind Sword |
| **Turncoat** | Flipping the weapon triangle | | Lancereaver, Axereaver, Swordreaver | Swordslayer |
| **Venom** | Slow kills | Poison weapons | | |
| **Fine Steel** | Anyone | Iron | Steel | Silver, Brave |
| **Spellbook** | Casters and healers | Fire, Lightning, Flux, Heal | Elfire, Shine, Luna, Mend | Divine, Nosferatu, Aircalibur, Physic |

**The legendary pack** holds one relic weapon that someone on your team can use, such as Garm or Audhulma. It can replace one of an elite's three packs: 5% of the time in circuit 1, 15% in circuit 2, 30% in circuit 3. Beat all three elites and you see one in about 43% of runs.

## Consumables (paused draft)

Three kits, keep one. **A vulnerary is always in it** (Tyler), plus one or two of these:

| Kit | Common | Uncommon | Rare |
|---|---|---|---|
| **Medicine** | Antitoxin | A second Vulnerary | Elixir |
| **Fire and traps** | Mine | Firebomb | A big firebomb |
| **Protection** | Pure Water | Light Rune, which blocks a tile | Hoplon Shield: no criticals against you |

**A snag:** each fighter carries one item, and the rack holds four spares. A small Warlord team can hardly hold a kit.

## Rarity over a run (draft)

| Reward from fight | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Common | 75% | 65% | 55% | 45% | 35% | 25% | 15% | 5% |
| Uncommon | 25% | 35% | 40% | 45% | 50% | 55% | 55% | 55% |
| Rare | 0% | 0% | 5% | 10% | 15% | 20% | 30% | 40% |

## Does it fit in the game?

**Yes.** The game knows 206 kinds of item and has room for 255, so 49 are free. The packs and kits above reuse 76 kinds that already exist, and rarity costs nothing because an iron, a steel and a silver sword are already different kinds.

| New kinds we would add | |
|---|---|
| Trick weapons | 12 |
| Charms | 8 |
| Training weapons | about 7 |
| Firebombs | 2 |
| **Total** | **29** |
| Tempered weapons, if we keep them | 16 more, 45 in all |

It fits either way, but tempering takes most of the slack. **My suggestion is to drop it,** since it existed to rescue bad luck, and choosing packs does that now. We can also reuse kinds we don't need, such as gems and door keys.

**Work the packs don't show:** the firebombs don't exist in the game and need building. The Rapier, Sieglinde and Siegmund are locked to certain characters, and that has to come off.

## When we come back to items

Ask of every theme: which class wants it, which house wants it, and which past reacts to it? A theme with no answer goes. Two gaps we already know:

- **Beasts eat weapons** and become what they ate, so every weapon needs to belong to one theme. See [what the Beastmaster needs](HOUSES.md).
- **Trick weapons** have no theme yet. They wait for the fight rules.
