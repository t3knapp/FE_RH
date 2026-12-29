# Whole runs

How often a run finishes, 2026-12-29. Tyler agreed that about 1 in 3 decent runs should succeed "for now". 300 runs a build, from `python3 runs.py 300` in `devtools/fightsim`.

| Build | Finishes | Fights won | Teammates lost |
|---|---|---|---|
| **Typical** | **35%** | 5.7 | 3.2 |
| Poor gear | 27% | 5.2 | 3.6 |
| Good gear | 56% | 6.7 | 2.8 |
| Weaker powers | 20% | 4.1 | 4.1 |
| Stronger powers | 57% | 7.0 | 2.2 |
| Weak in both | 11% | 3.7 | 4.2 |
| Strong in both | 69% | 7.4 | 1.6 |
| Typical, but saves roar for the crowd | 47% | 6.4 | 2.1 |
| Typical, played carelessly | 17% | 4.0 | 3.3 |

The error is 4 to 6 points. Fights and losses are averages over all runs, including those that end early.

- **Nearly every failed run ends with the noble's death,** not a lost last fight.
- **Saving roar for the crowd pays off over a run:** 47% finish, against 35%.
- **Careful play doubles the odds.** Careless takes the best-looking hit. The others think one turn ahead.

These are from before paid crits stopped earning crit roar. Under the new rule the typical build finishes 37%, so the rivals stay as they are.

## Is saving roar simply better than spending it?

**No. Spending carelessly is worse than saving, but a careful spender does at least as well as the saver.** 300 runs a plan, 200 with a shop.

| How you pay roar | Finishes | With a shop | Teammates lost | Roar left after a win | Coins at the end |
|---|---|---|---|---|---|
| Whenever you can | 37% ±5 | 46% ±7 | 3.0 | 2.9 | 39 |
| Never | 46% ±6 | 53% ±7 | 2.2 | 6.6 | 66 |
| Only if 5 is left, or it ends the fight | 45% ±6 | not run | 2.2 | 4.5 | 53 |
| Only when it looks better after the rivals' reply | 52% ±6 | 62% ±7 | 2.1 | 5.5 | 61 |

- **Spending is a skill.** The thinker finishes 15 points more than the careless spender. The lead over never spending, 6 and 9 points, is about the size of the margin.
- **It still mostly saves.** The thinker ends 64% of won fights at 5 or more, the careless spender 12%, the saver 85%.
- **Roar gets high in about half of fights at most.** It reaches 7 in 44% of the thinker's fights and 8 in 29%.
- **Coins barely punish spending well:** 61 against 66.

**How it was tested**

- **Control:** same seeds, starting teams, rivals and shop for every plan. Only how roar is paid differs. What happens later in a run then follows from that.
- **The thinker** compares each purchase with not buying, by playing out the rivals' next turn, and values each roar kept. How much was picked on 180 other runs.
- **The shop** is a stand-in: a set of good gear for 10, 10 and 20 coins before fights 3, 6 and 9. Purses are 3, 5 and 7, plus 1 for each roar left.
- **What balanced means here:** the best plan should both spend and save. If never spending came first, the things to buy would be too weak. If spending whenever you can came first, 5 roar would protect too little.
- **What it can't show:** a person's plans over several turns, Chants, items, or a team built to spend.

## How it is tuned

The aim was a typical team winning about 95% of the six ordinary fights and 80% of the three big ones (Claude's proposal). Each fight's rivals were tuned against the teams that really reach it. Typical runs then won:

| Fight | 1 | 2 | **3** | 4 | 5 | **6** | 7 | 8 | **9** |
|---|---|---|---|---|---|---|---|---|---|
| Won, with the noble alive | 93% | 91% | **84%** | 97% | 93% | **82%** | 96% | 90% | **77%** |
| Rival strength, against the rivals in `warlord.py` | 0.57 | 0.81 | **1.36** | 1.1 | 1.36 | **1.6** | 1.31 | 1.27 | **1.53** |

**Tuning against fresh teams gave far too easy a game:** 74% of typical runs finished. Extra lessons bring promotions early, and that outweighs the wounds. So rivals must be tuned with training in mind.

After the tuning, one rule was corrected: you name a big fight's reward before it, not after seeing who died. That moved the typical build from 38% to 35%, so the rivals stayed as they were.

## What a run does here

- **Wounds:** everyone heals a third for free. Whoever the crowd saves starts the next fight at half.
- **After each win:** the road pays a recruit one time in three and a lesson one in six. You name a big fight's reward beforehand. Then one rest action: fill gaps first, then Patch up if half a fighter's health is missing in all, else Train.
- **Recruits** come at the team's level with middling gear. One extra lesson per fighter per circuit, the noble first.
- **The run ends** when the noble dies or the last fight is lost. Any other loss just pays nothing.
- **Only the noble becomes a legend,** and only for the last fight.

## What it leaves out

Gear is still a stand-in that only adds attack. Items, epithets, pasts, coins, routes and elites aren't in it. Classes and recruits are random, so nobody builds a team that fits together, which a person would.
