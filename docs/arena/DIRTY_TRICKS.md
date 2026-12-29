# Dirty Tricks

**A gameplay set, first version, 2026-12-28.** Tyler: "Dirty tricks seems alright", and "seems like buffer may be weak but idk". Tyler: "What about more supporting roles, trappers, enchanters, debuffers".

Play it: [Dirty Tricks](https://claude.ai/artifact/WcC5Dw8YfpGfJUQrEAdpXo).

## The idea

**Winning comes from what you do to them before anyone swings.** Put three *different* troubles on a rival and they come undone: 14 damage, and the crowd erupts. No single trickster can easily do it alone, so the team has to.

## The team

| Role | Tricks | What makes it fun |
|---|---|---|
| **Trapper** | A snare (3 damage, stops them dead, held) or spikes (9 damage), hidden within 3 tiles. Three out at most | You see the road every rival means to take. They never see the trap |
| **Enchanter** | Fire, frost or spark, on a friend's weapon for 2 hits (+2 damage each, not in the mockup yet) or **on a trap**, where it hits everyone beside it too | A frost snare in a doorway |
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

## Is each trickster worth a spot?

Tyler suspected the buffer (the enchanter) is weak. The simulator, in [PR 3](https://github.com/t3knapp/FE_RH/pull/3) as `tricks.py`, plays exactly like the mockup in 900 of 900 fights. This replaces an earlier, smaller test here.

Rivals at 1.4 times health and power, a computer that plans well, 150 fights each, up to 8 points of error:

| The bruiser with | You win | Lost for good a fight |
|---|---|---|
| Three plain fighters | 12% | 3.5 |
| Enchanter, two plain | 40% | 2.8 |
| Hexer, two plain | 48% | 2.5 |
| Trapper, two plain | 57% | 1.2 |
| Any two tricksters, one plain | 78 to 79% | not reported |
| All three | 94% | 0.03 |

- **Tyler is half right about the enchanter.** It is the weakest single pick, and with careless play it barely helps (50% to 55%, against 64% for the hexer and 68% for the trapper, with rivals at 1.15 times). In the full team it adds as much as the hexer.
- **Working fix, waiting for Tyler: an enchanted weapon also hits 2 harder.** One enchanter then wins 56% planned and 67% careless. The full team moves only from 85% to 89% in careless play. Three enchanted hits instead of two barely helped.
- **The bigger problem is fighters.** Any trickster beats a plain fighter by a lot, and swapping the bruiser for a second trapper went from 81% to 96% (only 60 fights, rivals at 1.55 times). So the triangle, speed and crits go in before any trickster is weakened, since those should help fighters most.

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
