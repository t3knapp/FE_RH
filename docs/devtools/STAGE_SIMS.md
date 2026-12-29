# Eight stages of a run

What the simulator says about losing people, 2026-12-29. Tyler: "how much churn in the team will there be? Would a typical run have you grab new units constantly?", then "8 distinct stages" with "low loot vs better loot and better abilities too". 120 fights a case, both sides the same tiles and dice in every case. Run again with `python3 stages.py 120`, about 10 minutes.

**Read the gaps, not the totals.** Rivals are tuned so the typical team wins about 80% at every stage with the noble alive. That 80% is an assumption, and easier or harder rivals would move everything here. Gaps have an error of 7 to 12 points.

## A typical team

| Stage | Level, team | Won | Clean win | Health left | Lost per win | Saved per win | Two or more lost | Noble dies |
|---|---|---|---|---|---|---|---|---|
| 1. First fight | 1, 3 | 85% | 52% | 46% | 0.43 | 0.01 | 4% | 15% |
| 2. Still untrained | 2, 3 | 78% | 48% | 46% | 0.42 | 0.01 | 3% | 22% |
| 3. Governor's Games, first class | 3, 3 | 79% | 48% | 49% | 0.43 | 0.00 | 3% | 21% |
| 4. The city, a full team | 4, 4 | 82% | 43% | 55% | 0.63 | 0.04 | 12% | 18% |
| 5. Before the second class | 5, 4 | 83% | 43% | 52% | 0.66 | 0.02 | 16% | 17% |
| 6. The festival, second class | 6, 4 | 84% | 53% | 58% | 0.50 | 0.15 | 8% | 16% |
| 7. The capital, fights 7 and 8 | 7, 4 | 83% | 41% | 52% | 0.65 | 0.19 | 13% | 17% |
| 8. The last fight, one legend | 9, 4 | 88% | 41% | 49% | 0.80 | 0.23 | 22% | 12% |

A clean win is one where nobody dies for good. "Lost per win" leaves out the noble, because their death ends the run. Stage 7 stands for fights 7 and 8.

**Added up over nine won fights, a typical run loses about 5 teammates.**

## What changes it

Teammates lost over nine won fights:

| Typical | Poor gear | Good gear | Weaker powers | Stronger powers | Both low | Both high | Saves roar |
|---|---|---|---|---|---|---|---|
| 5.2 | 6.0 | 4.0 | 7.4 | 3.2 | 8.0 | 2.4 | 2.8 |

Clean wins, by stage:

| | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Typical | 52% | 48% | 48% | 43% | 43% | 53% | 41% | 41% |
| Poor gear | 52% | 37% | 49% | 29% | 32% | 43% | 32% | 31% |
| Good gear | 52% | 58% | 68% | 51% | 52% | 68% | 54% | 46% |
| Weaker powers | 30% | 28% | 37% | 20% | 28% | 35% | 28% | 26% |
| Stronger powers | 68% | 58% | 73% | 57% | 57% | 67% | 68% | 57% |
| Both low | 30% | 25% | 24% | 22% | 16% | 33% | 19% | 16% |
| Both high | 68% | 70% | 82% | 70% | 71% | 82% | 67% | 63% |
| Saves roar | 58% | 58% | 68% | 63% | 53% | 74% | 63% | 60% |
| One short | 20% | 14% | 18% | 19% | 24% | 31% | 22% | 28% |

Won with the noble alive, by stage:

| | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Typical | 85% | 78% | 79% | 82% | 83% | 84% | 83% | 88% |
| Poor gear | 85% | 73% | 78% | 72% | 79% | 81% | 70% | 71% |
| Good gear | 85% | 83% | 92% | 88% | 92% | 92% | 88% | 87% |
| Weaker powers | 65% | 63% | 68% | 72% | 74% | 82% | 71% | 81% |
| Stronger powers | 88% | 88% | 93% | 90% | 92% | 89% | 87% | 86% |
| Both low | 65% | 50% | 52% | 59% | 60% | 78% | 54% | 57% |
| Both high | 88% | 92% | 92% | 91% | 96% | 93% | 95% | 95% |
| Saves roar | 79% | 80% | 81% | 86% | 81% | 88% | 86% | 78% |
| One short | 30% | 26% | 32% | 47% | 52% | 59% | 50% | 57% |

- **Powers matter more than gear for keeping people alive,** at these sizes of step.
- **Saving roar for the crowd** nearly halves the losses and hardly changes how often you win.
- **Going in one short** against the same rivals costs 25 to 55 points of winning.
- **The noble dies in 12 to 22% of fights.** If every fight were an 80% fight, few runs would reach the end, so real fights need to be easier than this or the noble safer.

## What the cases are

- **Gear is a stand-in,** because item packs aren't designed yet: more attack for everyone, fixed at each stage. Stage 1 has none. By stage, poor is 0, mid is 0, 1, 1, 2, 2, 3, 3, 4, and good is 0, 3, 3, 4, 5, 6, 6, 8. Mid is also what a recruit would bring.
- **Weaker powers** lack the newest trick or power but keep the class's stats. **Stronger powers** have the next promotion's power early.
- **Both low** and **both high** change gear and powers together. **Saves roar** never pays for an encore or a sure critical. **One short** drops one teammate.
- **At stage 8 only the noble is a legend,** since legends take two epithets.

## What it leaves out

Every fight starts with everyone fresh, at full health and at the usual roar of 3. Classes are random, so nobody has a team that fits together. Epithets, pasts, charms and items aren't in it, and the computer thinks one turn ahead and doesn't try hard to protect people.
