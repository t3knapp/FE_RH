# Chants

Tyler, 2026-12-29: "What do you think about purchasing roar modifiers? Like thinks that affect cost of using roar, add new abilities to be used by roar, etc."

You buy them during a run and they change what the crowd does for you, a bit like relics in Slay the Spire. The name is Tyler's pick: "Chants is good." The normal roar rules are in [CROWD.md](CROWD.md).

**Decided by Tyler, 2026-12-29:**

- **Extra turns stay at one a turn, whatever you own.** "Yeah extra turns at one for sure."
- **Three slots to start.** "Yeah have maybe 3 slots to start."
- **The twelve below are the starting list.** "All sound okay for a start, grade them in the sim and tier them accordingly."
- **Five tiers, the same as for loot:** common (white), uncommon (green), rare (blue), legendary (yellow), relic (red).

**Still open:** the tiers below are a proposal. Prices belong with the shop in [RUN.md](RUN.md) and aren't set.

## Why the game needs them

Without Chants, saving beats careless spending, and a thoughtful spender does at least as well as a saver. Simulated runs finished, with paid crits earning no crit roar:

| Plan | Runs finished |
|---|---|
| Spends whenever it can | 37% |
| Keeps 5 or ends the fight | 45% |
| Never spends | 46% |
| Spends only when the fight looks better after the rivals' reply | 52% |

*Method: 300 runs a plan with the same seeds, starting teams and rivals, so only the spending differs. Margin 5 to 6 points, so the lead of 52 over 46 could be luck. Balanced here means the best plan both spends and saves. Left out: Chants, items, and a person's longer plans.*

Still, both things you can buy cost 3, so keeping 5 for your fallen means having 8 first. Cheap things to buy make spending a real choice. They also give coins something to buy besides weapons.

## Twelve to start from

**New moves, each once a turn**

| Chant | Effect | Who wants it |
|---|---|---|
| Shields Up | 1 roar: someone who has gone also braces | Anyone who spends |
| Boo | 2 roar: one rival hits for half next turn | A lone Warlord |
| Switch | 1 roar: two neighbors trade places | Tanks with archers or mages |
| Arm Me | 2 roar, once a fight: pick a weapon or healing, and it lands next turn | Special weapons, the Beastmaster |

*In the game, the last row of the Chant menu, "What they do", opens a page with all you own. Each move shows its price in the menu.*

**Cheaper or stronger**

| Chant | Effect | Who wants it |
|---|---|---|
| Stagehands | An encore costs 2 if that fighter only moves or does a trick | Tricksters |
| Showstopper | Sure crits do triple damage, still for 3 roar | Slow, heavy hitters |
| Loyal Crowd | Your fallen live at 4, not 5 | Big spenders |
| Headliner | Encores on your Lord cost 2, everyone else's cost 4 | The Warlord |

**New ways to earn**

| Chant | Effect | Who wants it |
|---|---|---|
| Trap Gallery | The first trap sprung each turn pays 2 | Trappers |
| Underdogs | The first down each turn pays 1 more while rivals outnumber you | Small teams |
| Scars | Each fighter's first attack while under half health pays 1, once a fight | Berserkers |
| Season Tickets | Each point left after a win is 2 coins, but no encores | Savers |

## Tiers

**A proposal from the simulator's grades,** 2026-12-29. Tyler asked for the grades and picked the five tiers. Full tables: [CHANT_SIMS.md](../devtools/CHANT_SIMS.md).

| Tier | Chants | Why |
|---|---|---|
| **Legendary**, yellow | Shields Up | The only one that clearly helps finish runs: 60% against 51% (+8, give or take 6) |
| **Rare**, blue | Underdogs, Loyal Crowd | Each saves about 0.4 teammates a fight, for any team. Underdogs also wins 5 points more fights |
| **Uncommon**, green | Scars, Trap Gallery | About 4 points more fights won and 0.2 fewer dead for the team that wants them. Trap Gallery does little for anyone else |
| **Common**, white | Headliner, Boo, Stagehands, Showstopper | 0 to 2 points, even for the team that wants them |
| **Not graded, placed by feel** | Switch (common), Arm Me and Season Tickets (uncommon) | See below |
| **Relic**, red | None yet | None of these changes the game enough. A relic should bend a rule |

- **Boo, Stagehands and Showstopper may be better than this.** The computer bought them once in five to twelve fights, so they are rarely used, not proven weak. A person should try them.
- **Switch:** the computer only tried it at the end of a turn, and a person would use it in the middle.
- **Arm Me:** its items don't exist yet.
- **Season Tickets:** it costs 5 points of wins and pays in coins, so it needs the real shop.
- **None is too strong,** Headliner included.

**How it was tested**

- **Controls:** each Chant alone, in the same fights with and without it: same team, rivals, tiles, starting dice and computer player. 900 fights a Chant, at fights 3, 6 and 9, with random teams and with a team that wants it. Then 200 whole runs for the five that did best.
- **Margin:** 1 to 3 points on fights and 4 to 7 on runs. Only bigger gaps count, so the order inside a tier means nothing.
- **What balanced means:** the yardstick was set before the results. For the team that wants it, under 3 points more wins and no lives saved is weak, 3 to 10 is healthy, over 15 is too strong.
- **Left out:** two Chants together, prices, items, and a clever person.

An earlier test on the Low Blows mockup, 100 fights a row, also had Shields Up ahead of Boo and Switch.

## Play it

[Full Voice](https://claude.ai/artifact/35isvWiq2BRt43FEsQn4c2) is a playable fight. Tyler, 2026-12-29: "Full voice seems good! Fights are hard haha." Your Lord and three fighters of your choice meet a captain and four others. You pick three of ten Chants. If the Lord dies, you lose. It follows [CROWD.md](CROWD.md), with one of three demands each fight.

**Left out:** gifts at 8 roar, sparing or finishing the captain, Arm Me, Season Tickets, and rivals who use tricks.

**Is it a fair fight?** A computer that thinks one turn ahead won 60 to 87% without Chants with most of the teams tried, and 33 to 37% with the two tried that have neither the axe nor the fast sword. With five sets of three Chants, two teams went from 80 to 82% up to 78 to 92%.

*Method: 60 fights a row from the same 60 random seeds, only the team or the Chants differ. Margin up to 12 points, so the effect of the Chants on wins can't be told from luck here. Fair means the computer wins clearly more than half, but not nearly always. This tests that the demo is playable, not that Chants are balanced. For that, see the tiers above.*

## Keeping them from breaking

- **An encore still needs 4 roar,** whatever it costs. Otherwise it is there on turn one.
- **Nothing adds roar at the start of a fight,** for the same reason.
- **Discounts don't add up.** The biggest one counts.
- **A hit is halved only once,** so Shields Up and Boo can't cut it to a quarter.
- **No cheaper sure crit.** Tyler wants a sure crit to cost something, and one that downs someone already pays 1 back.

**A crit you paid for earns nothing for being a crit.** Tyler, 2026-12-29: "Yeah paid crits gen no roar for sure." It still earns 1 for a down. Before that, a Hero got 4 roar back for 3.

**The house where roar is the team's life** is stricter, because every discount and every way to earn is also healing. From its own rough tests: no encore may cost under 2 there. Arm Me gives weapons only, and Loyal Crowd, Scars and Season Tickets are left out (all three reasoned, not tested).
