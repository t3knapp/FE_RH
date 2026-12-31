# Rewards: levels, item packs and consumables

The packs are in [PACKS.md](PACKS.md), version 1. So are the [consumables](CONSUMABLES.md), and the [relics](RELICS.md) are "in a good spot". The [charms](CHARMS.md) outside the packs are version 1 too. This page holds the levels, the tiers and how rewards roll.

## What Tyler said

2026-12-28:

> Yeah I think exp (levels) is a static reward, like gold in slay the spire. A reward can give more. Maybe we auto promote at a certain level? So the extra exp leads to early promote. Item packs can be another reward, I'd say groups of 2-3 items with rarity rolls and themes (armor buster, crit, etc.) legendary roll has only 1 relic tier weapon and is a rare reward from elites? Consumables (healing, antitoxin, firebombs, etc) as another reward with vulnary always included. As you progress the weapons and consumables steadily roll more rare

And on whether you choose the class at promotion: "Yes you get 2-3 options that vary in theme."

Everything below is Claude's proposal for making that work, unless it says Tyler.

## Levels

- **Every fight gives everyone alive one level,** win style and kills don't matter. In the game's own terms that is 100 exp.
- **You promote at levels 4 and 6:** first class and champion. You start at level 1, so with no extra exp the first class comes right after the first boss. **One lesson before that boss brings it in time.** Decided by Tyler, 2026-12-31: "We should make it so you need to pick training to hit the evo before first boss though." There are two rests before it, so two people at most, and one more with a training reward of 100 exp. A legend goes by the second boss and not by a level ([GROWTH.md](GROWTH.md#legends)).
- **Each promotion offers two or three classes with different themes** (Tyler).
- **A training reward** is also a pick of three: 100 exp for one fighter, 60 each for two, or 40 for everyone.
- **One extra lesson per fighter per circuit,** wherever it comes from.

| Extra lessons | First class | Champion | Level 9 |
|---|---|---|---|
| None | Fight 4 | Fight 6 | Fight 9 |
| One each circuit, as early as possible | Fight 3 | Fight 5 | Fight 7 |
| One after every fight, no limit | Fight 3 | Fight 4 | Fight 5 |

The limit is what stops the snowball. With it, the Warlord's doubled bonus arrives at fight 5 at the earliest, one fight sooner than we tested. **That case has not been simulated.**

**Still open**

- **How do you steer someone between promotions?** Marks used to do that. Now the class pick does nearly all of it.

## What leaned on training marks

Levels replace marks, so these need rework in their own step:

| Where | What it said | What happens to it |
|---|---|---|
| TEAM.md, classes | Recipes of 3 and 7 marks | Done. You pick from three classes, then add one you turned down |
| TEAM.md, GROWTH.md, legend | Ten marks and two epithets | Done. One a run, picked after the second boss |
| GROWTH.md, late recruits | Arrive with 2, 4 or 7 marks | Done. They arrive at about the team's level, set per stage ([table](BREAK.md)) |
| RUN.md, festival | Two marks after fights 3 and 6 | Not needed. Everyone promotes around then anyway |
| PATH.md, Yard and old gladiator | A mark given or taken | A lesson given, a level taken |
| HOUSES.md, the Standard Bearer | Gives a mark to a fighter | Dropped. The Standard Bearer shares a class power instead |
| HOUSES.md, the Beastmaster | Meals work like marks | Beasts level like people, and eat the gear you win to choose a form |
| Past Lives, Scholar | Better level-ups, extra marks | Proposed: an extra level after fights 3 and 6 ([PAST_LIVES.md](PAST_LIVES.md)) |

## What the road can pay (draft)

Four kinds instead of three: **recruit, training, item pack, consumables.**

Each circuit's map has six road fights. This spread works: two recruits, one training, one item pack, one elite item pack, one consumables. Four of the six routes meet exactly one recruit, no route meets more than one training, and four routes avoid the elite.

For the big fight, you name the kind yourself before it starts. After fights 3 and 6 that can also be a [charm](CHARMS.md) (a proposal). So a team that passed up both recruits can still fill its fourth place by fight 4.

**A promise we can't keep:** the design said every route reaches a recruit by fight 3. On this map shape that forces a whole round to pay nothing but recruits. The version above replaces it.

**Elites** are the blood bouts we already have: one per circuit, danger 3, always avoidable.

## The five tiers

**Decided by Tyler, 2026-12-29:** "let's keep it simple: common, uncommon, rare, legendary, relic. White, green, blue, yellow, red." [Chants](RUN.md) use the same five.

What sits in each tier, and the prices, are proposals:

| Tier | Color | Weapons | Shop price | Where it comes from |
|---|---|---|---|---|
| **Common** | White | Steel, plain tomes, javelins, armor breakers | 5 | Everywhere |
| **Uncommon** | Green | Fine weapons (2 stronger than steel), reavers, trick weapons, Nosferatu | 10 | Everywhere |
| **Rare** | Blue | Silver, killer weapons, Fimbulvetr, Fenrir, charms | 20 | From fight 3 |
| **Legendary** | Yellow | Brave weapons, Wind Sword, Aura, Fortify | 35 | From fight 5 |
| **Relic** | Red | The famous ones, such as Garm and Siegmund, each bending a rule ([RELICS.md](RELICS.md)) | Never sold | Only from elites |

- **Steel is the floor.** Tyler, 2026-12-29: "Make steel the floor." Everyone starts with it, and there is no iron. Plain tomes hit as hard as steel.
- **Consumables** use the same tiers, at half the price, rounded up. None is legendary or a relic yet.
- **Charms** are all rare, and never sold.
- **Red text** needed a color of its own, because Sacred Stones' menus have white, green, blue and gold text, but no red. It is built.

## Item packs

The thirteen packs, and the rules for what is in one, are in [PACKS.md](PACKS.md).

**The relic pack** holds one relic that someone on your team can use. The eleven are in [RELICS.md](RELICS.md). It can replace one of an elite's three packs: 5% of the time in circuit 1, 15% in circuit 2, 30% in circuit 3. Beat all three elites and you see one in about 43% of runs.

## Consumables

The four kits are in [CONSUMABLES.md](CONSUMABLES.md).

## Tiers over a run (draft)

The same odds are used for packs, consumables and the shop. Relics are not on this table, because only elites pay them.

**These climb faster than the first draft.** Tyler, 2026-12-29: "I think we ramp rarity weighting as the rounds get further along." The numbers are a proposal.

| Reward from fight | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Common | 70% | 55% | 40% | 28% | 18% | 10% | 5% | 0% |
| Uncommon | 30% | 42% | 52% | 57% | 57% | 54% | 48% | 42% |
| Rare | 0% | 3% | 8% | 15% | 23% | 32% | 40% | 48% |
| Legendary | 0% | 0% | 0% | 0% | 2% | 4% | 7% | 10% |

## Does it fit in the game?

**Yes.** The game knows 206 kinds of item and has room for 49 more. Rarity costs nothing, because each step is its own kind of sword already. Rivals in circuit 1 still carry iron, so the four Fine weapons take places that the original never used.

| New kinds we would add | |
|---|---|
| Weapons and tomes in the packs | 16 |
| Charms in the packs | 6 |
| [Charms](CHARMS.md) outside the packs | 8 |
| Consumables | 8 |
| Training weapons | about 7 |
| **Total** | **45** |

Relics take none, because the game already has them. That leaves 4. **So tempering should go.** Its 16 kinds no longer fit, and it existed to rescue bad luck, which choosing packs does now.

**Work the packs don't show:** the firebombs don't exist in the game and need building. The Rapier, Sieglinde and Siegmund are locked to certain characters, and that has to come off.
