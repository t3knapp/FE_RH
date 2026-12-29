# Past Lives

**Proposed for version 1, 2026-12-29.** Tyler decided there is a system like this and that Brawler is in it. Of the eight pasts Tyler said: "These all seem cool", with Scholar needing a boost and Duelist looking too strong. The versions below came after that. Tyler hasn't approved them, or the name.

**Everyone in the arena was someone before the chains.** Fighters who share a past make each other better.

## How it works

- **Every fighter has two pasts,** always the same ones, so you learn who to look for.
- **Your noble has one,** picked at the start of a run. Every house picks from the same eight.
- **Two who share a past get the small bonus. Three get the big one as well,** and it covers the whole team. A fourth adds nothing.
- **It is counted when a fight begins.** Someone falling mid-fight doesn't switch it off, but a death can break your set for the next fight.
- **There is nothing to press.** You choose when you recruit, and it works by itself after that.

## The eight pasts

| Past | Two share it: for those who share it | Three share it: for the whole team | Points at three |
|---|---|---|---|
| **Soldier** (lances) | +2 damage with a lance to a rival a teammate already hit this turn | When a teammate attacks a rival next to someone holding a lance, the lance strikes too, once a turn each | +14 |
| **Sailor** (axes) | When an axe downs a rival, leftover damage carries to one rival beside them | Every axe hit also deals half damage to one rival beside the target | +14 |
| **Duelist** (swords) | +10 critical chance with swords | Everyone gets +10 critical chance with swords, so a Duelist has +20. Once a turn, a sword critical knocks the rival's weapon onto the sand | +16 |
| **Thief** (loose weapons) | Can use any weapon off the sand. The first hit with it gets +5 damage and +20 critical chance | Everyone gets that, and grabs weapons from up to two tiles away | +10 |
| **Brawler** (staying hurt) | +5 attack while under half health | Everyone gets the +5, and it starts below three quarters health | +6 |
| **Priest** (crowd) | When you spend roar, each Priest heals 4 for every point paid | Everyone heals, and takes 3 less damage from each hit until your next turn | +8 |
| **Performer** (crowd) | A Performer's first critical, first down and first undoing (three different troubles on one rival) each pay 1 more roar | Meeting the crowd's demand brings a second demand | **Not simulated** |
| **Scholar** (growth) | Each Scholar gains an extra level after fights 3 and 6 | Everyone gains it | +14, over whole runs |

**The small print**

- **Duelist:** the usual ceiling of 75% on critical chance still holds.
- **Priest:** only roar you choose to pay counts, not the roar lost each turn. Nobody heals past full health. Spending twice in a turn heals twice, but the 3 less damage doesn't add up.
- **Performer:** each of the three pays once a fight for the whole team, and only on your own turn. A critical you paid for doesn't count as the critical.
- **Scholar:** the pasts are counted at that break. The level comes on top of the one extra lesson a circuit. Recruits join without these levels, and the dead take theirs with them. Legends still need two epithets.

**What Scholar does to the pace.** The fight where someone first has the level for each step:

| | First class | Champion | Legend level |
|---|---|---|---|
| No extra lessons | 3 | 6 | 9 |
| Scholar | 3 | 5 | 7 |
| One lesson each circuit, as early as possible | 2 | 5 | 7 |
| Scholar and those lessons | 2 | 4 | 6 |

## What the simulator says

The points above are win rate gained with three sharing, against the same team with no past. The full numbers are in `docs/devtools/PAST_SIMS.md`, which arrives with [PR 33](https://github.com/t3knapp/fe_rh/pull/33).

- **Controls:** the same fights with and without the past: same team, rivals, tiles, dice and computer player. One past at a time, on a team built for it. 900 fights each way, over fights 3, 6 and 9. The margin is about 3 points.
- **What counts as balanced:** within 5 points of the middle past at three, so +7 to +17. The 5 points were set before the first round, and the range has stayed the same since.
- **Brawler is just under the range,** at +6. It needs no weapon, so random teams are arguably its fairer test, and there it gives +10. I would leave it.
- **Duelist and Priest are inside, but near the edges.** With this margin either could be out. Brawler and Priest also fade by fight 9 on their own teams.
- **Priest does nothing for someone who never spends roar.** That is on purpose: saving roar is already the stronger way to play.
- **Performer is only half tested.** Two sharing gives +4. Three sharing can't be simulated, because the simulator has no demands.
- **Scholar can't be compared with the others.** It was played over 200 whole runs, with a margin of 7, on random teams. Runs finished went from 51% to 65%. An extra level after fights 1, 4 and 7 instead was far too strong, at +34.
- **What none of this shows:** two pasts together, whether three of a kind is worth passing up better fighters, or whether it is fun. The computer thinks only one turn ahead.

## Still open

- **The name.** Others: Origins, Old Trades, Brands.
- **Which fighter has which pasts.** That comes with the list of fighters.
- **Pasts that click together.** Tyler wants mechanics "bigger than the sum of their parts". So far pasts mostly add up. One hidden extra for a fighter with two matching pasts clearly beat its parts in older tests: a Duelist and Thief whose sword critical takes the weapon and strikes again. It needs a new test with these numbers.
- **The Crowdpleaser.** If that house has no personal health, Brawler and Priest do nothing there, and Performer's extra roar becomes healing. They would need their own versions.
- **Beasts.** Which beast has which pasts is in [the first draft](https://claude.ai/artifact/KPkkrefKZDr2Sb3uaSNfQd). This page replaces the bonuses in that draft.
