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
| A solid hit on you | 2, or nothing if it does less than a third of that fighter's health |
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

## How it is built

**All of this is Claude's proposal,** built on 2026-12-30 (piece 4e) so that there is something to play. The choices are rows in [QUESTIONS.md](../QUESTIONS.md) under 4e.

- **In a bout everyone shows the roar as their health,** out of 10. What they really have only decides what a hit costs: less than a third of it is nothing.
- **Healing is a guard.** The next hit on that person that would cost something doesn't. One guard at a time, and a small shield shows it. It works with a full bar too.
- **Nothing the crowd sells can be bought with the last 2.** So spending never ends a run by itself.
- **When the bar is empty,** there is no verdict. The bout and the run are over, whoever was hit.

| What | In this house |
|---|---|
| Vulnerary, Raw Steak, healing staves, the Surgeon, the Bishop | A guard for whoever they would heal |
| Elixir | A guard for the whole team |
| Firewater | Costs 2 roar |
| Devil weapons, Eclipse | 1 roar a swing, never the last one |
| Weapons that drink, the Druid | A guard once the exchange is over. The Druid only when they attack, a legend also when they hit back |
| Ember Ring | Fire guards them |
| Pillars, traps, burning | The same rule as a hit: 2, or nothing under a third. A guard stops them |
| The edge of the Sinking Floor | Costs a hit, and that person is out of this bout. A guard or a captain's debt saves the roar, not the place |
| Rivals who are Showmen | Take 1 roar as the bout begins, and never the last one |
| Berserker | Goes by what is missing from the bar. A legend's hits cost 1 less while the roar is 8 or more |
| Shield and General | Take off twice as much, because only getting a hit under a third helps |
| Brawler | Goes by the bar: under half, or under three quarters |
| Priest | Roar you pay guards one of them, or two with three Priests |
| The Undying, a captain who owes you, Latona | The blow that would empty the bar costs nothing. Latona also saves you from the turn, once a circuit |
| Ivaldi | Spends all but 1, and nobody hits back |
| Chants | All cost 2. Loyal Crowd, Scars, Season Tickets, Headliner and Stagehands aren't offered. Arm Me gives weapons only |
| Sparing a captain | Costs 2 |
| The crowd's gift | Only when the bar has been under 8 in this bout and comes back to it. Always a weapon |
| The Yoke | Isn't offered |
| A win | Pays the purse and nothing for the roar, which you keep |

**Works as written, and may be too strong here:** Show-Offs and the Bouquet, because more roar is more life, and a legendary Hero, who hits harder with more roar.

**Does nothing here:** a Bishop's legend, and the epithet the Beloved, because nobody falls one at a time. So do three fighters' quirks: Ash hits harder for each friend who fell, Dunmar starts at full health, and Lark's encore costs the 2 that every encore costs here.

## Still open

- Every number above, and whether the armor experiment goes in. It is not built.
- What a win pays. Built without coins for leftover roar, which would pay twice for the same thing.
- Whether it is fun. Nobody has played it, and nothing in this form is simulated.
