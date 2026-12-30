# Classes come from beating bosses

**A plan for version 1.1. Nothing is built.** Once Tyler approves it, [DESIGN.md](../DESIGN.md) and the pages it changes are updated first, then tests, then code.

**From Tyler, 2026-12-30:**

> Maybe beating a boss gives the power up to new class, feels more earned

> Can we have you choose a single unit to be legend after 2nd boss?

Everything below that isn't in those two quotes is Claude's proposal.

## What changes

| After | Version 1 | Version 1.1 |
|---|---|---|
| Bout 2 | First class, at level 3 | Only a level |
| **Bout 3, first boss** | Only a level | **Everyone alive picks a first class** |
| Bout 5 | Second class, at level 6 | Only a level |
| **Bout 6, second boss** | Only a level | **Everyone alive adds a second class. Then you make one of them a legend** |
| Bout 8 | Legends, at level 9 with two nicknames | Only a level |

Version 1's days are those without extra lessons. With lessons they came up to two bouts sooner.

So you fight the first boss as nobodies and the second with one class. You have both classes and your legend for bouts 7, 8 and 9.

## The rules

1. **The legend.** You pick anyone alive on the team, the noble included. Then you pick which of their two powers loses its limit, as now. It is one legend a run. If they die or you let them go, nobody takes their place.
2. **Levels stay.** Everyone still gains one after each win, and it still raises health and three stats. A lesson, and the Scholar past, give levels too. They no longer bring a class sooner.
3. **People who join late have what the bosses have paid so far.** After the first boss they come with a first class, after the second with both, picked for them as now. They are never the legend. Their level and gear stay as they are.
4. **Nicknames keep their skills.** They no longer decide who becomes a legend.
5. **Legends aren't locked any more.** The lock opened by winning bout 6, which is now the moment you pick one. So that line leaves the list of unlocks.
6. **On the day itself:** the level page first, then the classes one fighter at a time, then the legend. After that your prize and the rest, as now.

## What follows from it

- **Warlord:** the noble's bonus doubles with the second class, so from bout 7 on. It was bout 6, or 5 with a lesson.
- **Standard Bearer:** the noble shares their starting trick for three bouts, not two, before class powers take its place. The legend's version still isn't shared.
- **Beastmaster:** beasts take a form on the same two days, so there is one more bout to feed them before each. One beast can be the legend.
- **Critical hits** stay capped at 40% until the second class, so through bout 6.
- **Rivals don't change.** Someone from the hall of champions keeps going by level.
- **The page that shows what lies ahead** says "after the next boss" where it counted exp.

## The first two bosses have to get easier

This is the price of the change. The bosses are tuned for teams that already have the class they would now be paying out. Left as they are, the first boss was won 5 times in 23 in the simulator, against 20 in 23 today.

| Rivals, compared with today | |
|---|---|
| Bout 3, first boss | About a quarter weaker |
| Bout 5 | About a seventh weaker. Lessons used to bring the second class by then |
| Bout 6, second boss | About three tenths weaker |

**With that, runs are won as often as today:** 54% against 52% in the simulator, a gap of +2 ±9.

| Bouts won, in % | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | Whole runs |
|---|---|---|---|---|---|---|---|---|---|---|
| As today | 96 | 95 | 87 | 94 | 97 | 86 | 96 | 97 | 80 | 52 ±8 |
| New, with easier rivals | 96 | 95 | 88 | 98 | 92 | 91 | 98 | 100 | 78 | 54 ±8 |
| The same without any legend | 96 | 95 | 88 | 98 | 92 | 91 | 97 | 92 | 62 | 40 ±8 |

**Are legends too strong?** One legend for three bouts is worth about 14 whole runs in 100, most of it in the last fight. That is a real reward and not a free win. It is the average over random legends. Single ones were not compared again.

**One older rule gives way.** B58 says a beginner loses one on one to an ordinary gladiator from the first big fight. With those a quarter weaker, some beginners will win. I would keep the rule for the boss alone. Bringing one rival fewer in place of weaker ones was tried, and isn't enough: 48% won, or 64% with the rest a tenth weaker.

### How it was measured

- **Tool:** whole runs in `devtools/fightsim`, with misses and weapon mastery. Only the day of each class was changed, in a script outside the repository.
- **Control:** the same 160 runs in each row (seeds 3000 to 3159), with today's class days and today's strengths.
- **Varied:** the class days, then the strength of bouts 3, 5 and 6 (0.74, 0.86 and 0.71 of today's). Those numbers were found on other seeds.
- **Margin:** 95% of the time. About ±8 points for one row, ±9 or ±10 for a gap between two.
- **Counts as balanced:** no gap to today that is bigger than its margin.
- **Blind spots:** it plays ordinary big fights, not the five bosses. It has no nicknames, houses, charms or cap on criticals. In it the noble is always the legend, and "today" has one in every last fight, which the real game doesn't promise. Its runs are won more often than the real game's 1 in 3, so only the gaps count.
- **So the real numbers come from the real game.** The tool that plays whole runs there sets them, with every house, before you get a version to play. The aim stays about 1 run in 3.

## How it would be built

1. The design pages, with B22, B23, B24, B57, B58, B61, B65, B69, B87 and the lock on legends.
2. Tests first: what each boss pays, one legend only, recruits, beasts, all four houses, switching off on every new page, and a lesson that brings no class.
3. The code. Mostly `promote.c`, `level.c`, `recruit.c`, `ahead.c` and `fixes3.c`, their words in `game/text/`, and the strengths in `road.c` and two tables.
4. Whole runs in the real game to set the strengths, then the full check, a fresh review and a pull request.

A run saved in version 1.0 that is under way may have to start over. What you unlocked stays.
