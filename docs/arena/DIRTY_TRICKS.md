# Dirty Tricks

**A gameplay set, first version, 2026-12-28. Tyler has not played it yet.** Tyler: "What about more supporting roles, trappers, enchanters, debuffers".

Play it: [Dirty Tricks](https://claude.ai/artifact/WcC5Dw8YfpGfJUQrEAdpXo).

## The idea

**Winning comes from what you do to them before anyone swings.** Put three *different* troubles on a rival and they come undone: 14 damage, and the crowd erupts. No single trickster can easily do it alone, so the team has to.

## The team

| Role | Tricks | What makes it fun |
|---|---|---|
| **Trapper** | A snare (3 damage, stops them dead, held) or spikes (9 damage), hidden within 3 tiles. Three out at most | You see the road every rival means to take. They never see the trap |
| **Enchanter** | Fire, frost or spark, on a friend's weapon for 2 hits or **on a trap**, where it hits everyone beside it too | A frost snare in a doorway |
| **Hexer** | Crack (takes 5 more from everything), blind (hits for half), lure (must chase the hexer) | Luring a brute over the spikes |
| **Bruiser** | Hits for 10 | Collects on everyone's work |

**Tricksters move, do a trick, and still hit or brace.** In a team of four, a support turn cannot be a turn without a punch.

## Troubles

Held, burning (5 health a turn), frozen (cannot move), shocked (5 damage jumps to a rival nearby), cracked, blinded, lured. Most last two of the rival's turns. The third different one sets off all of them, then the rival starts clean.

## The crowd loves a setup

- +1 when a trap springs, +1 for downing someone, +2 for undoing someone, -1 each turn.
- **Glory:** each fighter is credited with what they caused. If the bruiser hits harder because the armor was cracked, the hexer gets that part. The fight ends by naming its star. Later this could feed epithets.

## Rivals

They walk the shortest road to the nearest of you, and you can see it. Roads change as your team moves, so bait first, traps last.

## What a quick test showed

About 45 simulated fights each, a small sample, with a computer that tries 110 random plans a turn and keeps the best.

| Team | Won | Turns | Lost for good a fight |
|---|---|---|---|
| Bruiser and three tricksters | 98% | 4.5 | under 0.1 |
| Bruiser and three plain fighters | 89% | 6.0 | 1.4 |

- **Tricksters pull their weight.** Their glory is 20 to 29 each, the bruiser's 27.
- They may be too strong, mostly because the roar stays near 8, so almost nobody dies for good.
- A person has not played it, and the computer was not playing cleverly.

## Not in the mockup yet

It has no weapon triangle, speed, criticals, special weapons or swap, which Tyler wants under every set (see [COMBAT.md](COMBAT.md)). How they could fit:

- **Speed:** frost also slows, so a slow bruiser strikes twice.
- **Criticals:** a hex that opens someone up to them.
- **Swap:** trade places with a teammate, so a rival's road runs over the trap.
- **Weapons:** the trapper fights with swords, the enchanter and hexer with the game's magic types.

## How hard to build

Judged from general knowledge of the game, not checked in its source.

| Part | Guess |
|---|---|
| Traps your side sets | **Easy to medium.** The game already has mines, set from an item, and light runes |
| Hexes, frozen, blinded | **Medium.** The game keeps one condition per unit. Several at once need our own storage |
| Enchanted weapons | **Medium.** The same storage, plus the damage calculation |
| Showing the road | **Medium to hard.** The computer decides as it goes, so it must be asked early and keep its word |
| Rivals who use tricks on you | **Hard.** Not designed yet |
