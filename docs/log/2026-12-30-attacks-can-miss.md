# 2026-12-30: attacks can miss

Tyler, on item 2 of the sign-off list: "You should be able to miss."

## What happened

- B81 in `docs/DESIGN.md` now says an attack can miss. SIGNOFF.md, LOW_BLOWS.md, COMBAT.md, TEAM.md (the Ghost and the Executioner), CHARMS.md (Thrown Rose) and CROWDPLEASER.md follow.
- Tyler, later the same day: "Idk, let's lean on the FE feeling for hit and miss % to start". The chance to hit is now the game's own rule, read from `docs/library/stats.md`, and grazes are gone. Claude's 50% floor is dropped.
- Proposed, not decided: an attack on someone off balance, held or frozen always hits, and so does a paid critical.
- The stored demos and the simulator still use grazes.

## What is next

- Tyler on the proposal, and on sign-off items 1 and 3 to 6.
- The Dev tools thread: put hit and miss in the simulator and run the main results again.
