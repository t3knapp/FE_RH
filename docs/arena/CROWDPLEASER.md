# The Crowdpleaser: roar as the team's life

**The direction, not a finished house.** Tyler, 2026-12-29: "Roar as life seems nuts in a good way. Let's explore it a bit". It is the last house to unlock, and the first real fight doesn't need it.

## What Tyler decided

- **The house plays with the crowd and turns it upside down,** and stalling must not win: "we need to be careful with the crowd lord and design it well or else doing anything but stall is suboptimal."
- **The bar carries over between fights:** "Yes. The balance on this is gonna be tougher and we may need to fix some stuff."
- **It doesn't grade how you fight.** Tyler turned down the ideas built on fair or dirty play ("odd to enforce such strict gameplay"), on one way to build ("a single build path, mobility") and on bloodlust ("Nah not really"). The [Villain sketch](CROWD_HOUSE_SKETCH.md) is one of those.

## The idea

**Nobody on this team has health of their own. The roar is everyone's life.**

- A hit on any of you comes out of the one bar. So does everything you spend.
- What fills it is what always fills the roar: downs, criticals, traps, undoing a rival.
- At 0 the run ends. The Lord is as safe as anyone, so protecting the Lord stops mattering and keeping the crowd happy is all that does.

Every other house asks whether to spend roar or keep it for the fallen. Here that is the same question as whether to take a hit.

## Working numbers

All proposals. Tyler hasn't reacted to any of them.

| Rule | Working number |
|---|---|
| The bar | 0 to 10. A new run starts at 10 |
| A miss | Costs nothing. The simulated runs below had grazes, which cost nothing either |
| A solid hit on you | 2, or nothing if it does less than a fifth of that fighter's health |
| A critical on you | 3 |
| Each new turn | 1, or 2 if nobody attacked |
| An encore, a sure critical | 2 each |
| Between fights | The bar stays where it ended. Only a rest fills it |
| Patch up at a rest | 4 back |
| Healers | Guard a teammate from the next hit. They never refill the bar |

## What the simulator says

Whole runs finished. Compare only within this table, because its computer player looks ahead less than in the other reports.

| Team | Ordinary house | Roar as life, never spends | Spends only to finish someone |
|---|---|---|---|
| Random | 23% | 27% | 15% |
| Crits | 19% | 17% | 30% |
| Traps and hexes | 14% | 7% | 9% |
| Speed and extra goes | 40% | 30% | 27% |
| Armor | 9% | 0% | 0% |

*Method: the repo's simulator, nine-fight runs with rests and recruits. The control is the ordinary house playing the same runs in the same program. 60 to 100 runs a row, so about 8 to 12 points either way, and smaller gaps mean nothing. Balanced would mean a random team finishes about as often as in the ordinary house, each build is near its own ordinary result, and none is at zero. Left out: real gear, items, pasts, epithets, routes, coins and the crowd's demand. Each build is one hand-picked team, and the computer spends by a fixed rule a person would beat.*

- **Waiting loses,** which was Tyler's first worry. Hiding one or two turns finished 0 of 100 runs.
- **A random team is about level with the ordinary house.**
- **Armor is the problem.** Slow teams lose more to the turn drain. An experiment that lets armor add to hits and hit back brought those teams up to their ordinary results. Tyler hasn't seen it.
- **Discounts break this house.** With everything at 1, the crit team went from 30% to 47%. Nothing may cost less than 2 here.

The full tables and scripts are in the project files under `arena/sims/roar-as-life`.

## What else has to change here

Everything that touches personal health needs its own version in this house. Proposals for the main ones:

- **Chants:** no encore under 2. Loyal Crowd, Scars and Season Tickets are left out, and Arm Me gives weapons only ([CHANTS.md](CHANTS.md)).
- **Pasts:** Brawler and Priest do nothing as written ([PAST_LIVES.md](PAST_LIVES.md)).
- **Items:** healing, Firewater and Pure Water need another effect ([CONSUMABLES.md](CONSUMABLES.md)). Show-Offs is a healing pack here ([PACKS.md](PACKS.md)).
- **Classes:** the Berserker, Druid, Bishop, Shield and General.
- **Bosses:** a boss who only gains damage does nothing to this house ([BOSSES.md](BOSSES.md)).
- **Recruits:** nobody dies one at a time, so Recruit only fills the fourth place or swaps someone.

## Still open

- Every number above, and whether the armor experiment goes in.
- What a win pays. Coins for leftover roar would pay twice for the same thing.
- Whether it is fun. Nobody has played it.
