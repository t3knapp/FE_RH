# Rewards: levels, item packs and consumables

**Item packs are paused, and this is a saved draft.** Tyler, 2026-12-28: "I think before items let's talk classes and houses as I want to design items to fit the class, house and past lives mechanics for meshing". Come back to the themes and contents once classes, houses and Past Lives have a shape. Levels don't wait for that.

## What Tyler said

2026-12-28:

> Yeah I think exp (levels) is a static reward, like gold in slay the spire. A reward can give more. Maybe we auto promote at a certain level? So the extra exp leads to early promote. Item packs can be another reward, I'd say groups of 2-3 items with rarity rolls and themes (armor buster, crit, etc.) legendary roll has only 1 relic tier weapon and is a rare reward from elites? Consumables (healing, antitoxin, firebombs, etc) as another reward with vulnary always included. As you progress the weapons and consumables steadily roll more rare

And on whether you choose the class at promotion: "Yes you get 2-3 options that vary in theme."

Everything below is Claude's proposal for making that work, unless it says Tyler.

## Levels

- **Every fight gives everyone alive one level,** win style and kills don't matter. In the game's own terms that is 100 exp.
- **You promote at levels 3, 6 and 9:** first class, champion, legend. Legend also takes two epithets, so it stays rare. You start at level 1, so with no extra exp each promotion lands on a circuit's big fight.
- **Each promotion offers two or three classes with different themes** (Tyler).
- **A training reward** is also a pick of three: 100 exp for one fighter, 60 each for two, or 40 for everyone.
- **One extra lesson per fighter per circuit,** wherever it comes from.

| Extra lessons | First class | Champion | Legend, at the earliest |
|---|---|---|---|
| None | Fight 3 | Fight 6 | Fight 9 |
| One each circuit, as early as possible | Fight 2 | Fight 5 | Fight 7 |
| One after every fight, no limit | Fight 2 | Fight 4 | Fight 5 |

The limit is what stops the snowball. With it, the Warlord's doubled bonus arrives at fight 5 at the earliest, one fight sooner than we tested. **That case has not been simulated.**

**Still open**

- **How often does someone earn two epithets by level 9?** The aim is one or two legends a run. The deeds may need to be easier or harder.
- **How do you steer someone between promotions?** Marks used to do that. Now the class pick does nearly all of it.

## What leaned on training marks

Levels replace marks, so these need rework in their own step:

| Where | What it said | What happens to it |
|---|---|---|
| TEAM.md, classes | Recipes of 3 and 7 marks | Done. You pick from three classes, then add one you turned down |
| TEAM.md, GROWTH.md, legend | Ten marks and two epithets | Done. Level 9 and two epithets |
| GROWTH.md, late recruits | Arrive with 2, 4 or 7 marks | Done. They arrive at about the team's level, set per stage ([table](BREAK.md)) |
| RUN.md, festival | Two marks after fights 3 and 6 | Not needed. Everyone promotes around then anyway |
| PATH.md, Yard and old gladiator | A mark given or taken | A lesson given, a level taken |
| HOUSES.md, the Standard Bearer | Gives a mark to a fighter | Dropped. The Standard Bearer shares a class power instead |
| HOUSES.md, the Beastmaster | Meals work like marks | Beasts level like people, and eat the gear you win to choose a form |
| Past Lives, Scholar | Better level-ups, extra marks | Proposed: an extra level after fights 3 and 6 ([PAST_LIVES.md](PAST_LIVES.md)) |

## What the road can pay (draft)

Four kinds instead of three: **recruit, training, item pack, consumables.**

Each circuit's map has six road fights. This spread works: two recruits, one training, one item pack, one elite item pack, one consumables. Four of the six routes meet exactly one recruit, no route meets more than one training, and four routes avoid the elite.

For the big fight, you name the kind yourself before it starts. So a team that passed up both recruits can still fill its fourth place by fight 4.

**A promise we can't keep:** the design said every route reaches a recruit by fight 3. On this map shape that forces a whole round to pay nothing but recruits. The version above replaces it.

**Elites** are the blood bouts we already have: one per circuit, danger 3, always avoidable.

## The five tiers

**Decided by Tyler, 2026-12-29:** "let's keep it simple: common, uncommon, rare, legendary, relic. White, green, blue, yellow, red." [Chants](RUN.md) use the same five.

What sits in each tier, and the prices, are proposals:

| Tier | Color | Weapons | Shop price | Where it comes from |
|---|---|---|---|---|
| **Common** | White | Iron, javelins, poisoned weapons | 5 | Everywhere |
| **Uncommon** | Green | Steel, reavers, trick weapons | 10 | Everywhere |
| **Rare** | Blue | Silver, killer weapons | 20 | From fight 3 |
| **Legendary** | Yellow | Brave weapons, Wind Sword, Nosferatu, Fimbulvetr, Aura, Fenrir | 35 | From fight 5 |
| **Relic** | Red | The Sacred Twins, such as Garm and Audhulma | Never sold | Only from elites |

- **Consumables** use the same tiers, at half the price, rounded up. None is legendary or a relic yet.
- **Charms** get a tier when we design items.
- **Red text needs a new color.** Sacred Stones' menus already have white, green, blue and gold text, but no red.

## Item packs (paused draft)

After the win you see three packs with different themes and keep one. Each pack holds two or three items: a headline weapon that fits the theme, and one or two partners. **Someone on your team can use at least one weapon in every pack.**

Each item rolls its own tier. A theme with nothing in that tier gives the next one down.

| Theme | Good for | Common | Uncommon | Rare | Legendary |
|---|---|---|---|---|---|
| **Armor Buster** | Iron Wall, Varr | Armorslayer, Hammer, Heavy Spear | | Rapier | |
| **Rider Down** | The Pack | Horseslayer, Halberd, Zanbato | | | |
| **Blood Show** (crit) | Filling the roar | Slim Sword, Slim Lance, Thunder | Shamshir, Short Bow | Killer weapons | |
| **Long Arm** | Crossing open sand | Javelin, Hand Axe | Short Spear, Longbow, Light Brand | Spear, Tomahawk | Wind Sword |
| **Turncoat** | Flipping the weapon triangle | | Lancereaver, Axereaver, Swordreaver | Swordslayer | |
| **Venom** | Slow kills | Poison weapons | | | |
| **Fine Steel** | Anyone | Iron | Steel | Silver | Brave |
| **Spellbook** | Casters and healers | Fire, Lightning, Flux, Heal | Elfire, Shine, Luna, Mend | Divine, Aircalibur, Physic | Nosferatu, Fimbulvetr, Aura, Fenrir |

**The relic pack** holds one relic weapon that someone on your team can use, such as Garm or Audhulma. It can replace one of an elite's three packs: 5% of the time in circuit 1, 15% in circuit 2, 30% in circuit 3. Beat all three elites and you see one in about 43% of runs.

## Consumables (paused draft)

Three kits, keep one. **A vulnerary is always in it** (Tyler), plus one or two of these:

| Kit | Common | Uncommon | Rare |
|---|---|---|---|
| **Medicine** | Antitoxin | A second Vulnerary | Elixir |
| **Fire and traps** | Mine | Firebomb | A big firebomb |
| **Protection** | Pure Water | Light Rune, which blocks a tile | Hoplon Shield: no criticals against you |

**A snag:** each fighter carries one item, and the rack holds four spares. A small Warlord team can hardly hold a kit.

## Tiers over a run (draft)

The same odds are used for packs, consumables and the shop. Relics are not on this table, because only elites pay them.

| Reward from fight | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Common | 75% | 65% | 55% | 45% | 35% | 25% | 15% | 5% |
| Uncommon | 25% | 35% | 40% | 45% | 49% | 53% | 52% | 50% |
| Rare | 0% | 0% | 5% | 10% | 15% | 20% | 28% | 37% |
| Legendary | 0% | 0% | 0% | 0% | 1% | 2% | 5% | 8% |

## Does it fit in the game?

**Yes.** The game knows 206 kinds of item and has room for 255, so 49 are free. The packs and kits above reuse 79 kinds that already exist, and rarity costs nothing because an iron, a steel and a silver sword are already different kinds.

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
