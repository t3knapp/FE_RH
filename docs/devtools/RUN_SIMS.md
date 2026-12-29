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
