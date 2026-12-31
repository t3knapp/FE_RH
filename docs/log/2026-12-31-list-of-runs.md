# 2026-12-31: the list of all runs

For version 1.1, on Tyler's "Alongside the hall of champions have a list of all runs. With W or L (blue or red) and some basic stats of the run like on the champions hall" (B151 to B154).

## What happened

- The hall of champions has another side. Left and Right turn it, from the opening menu and from the page of the team.
- Each run keeps 32 bytes on its own, where the original had its second and third game. 220 fit. Nothing of it stays in memory.
- A run given up at the title now reads its whole save first, so the list knows its team.
- Older saves work. Their wins and losses are in the totals, but those runs aren't on the list, for nobody wrote them down.

## What is next

- The noble's chosen face (B129, pull request 96) isn't kept with a run yet. `struct EndedRun` has a byte for it, `looks`. Whichever of the two merges second fills it.
