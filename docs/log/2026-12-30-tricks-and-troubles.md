# 2026-12-30: tricks and troubles

Piece 3b of version 1: B51, the rest of B91, B92 and B93.

## What happened

- `game/src/trouble.h` is the one way to give, end or ask about a trouble. Whatever causes one, it does the same.
- The Enchanter puts fire, frost or spark on a weapon or a trap. The Hexer cracks, blinds or lures. Both take the place of attacking.
- The third different trouble undoes a rival for 14 damage and 2 roar. Fixed damage grows by circuit. The amounts are ours, see [QUESTIONS.md](../QUESTIONS.md).
- Small marks beside fighters show troubles, and the info screen explains them.
- A run needs 208 bytes less than before: 904 of 1,524. Fighters have 10 places a side in place of 16, and rubble and falling pillars are written down shorter. So no arena may be larger than 16 by 16, and the build checks it.

## What is next

- Nobody can have an Enchanter or a Hexer in a run yet. That needs the classes (3a) and what unlocks as you play (4c, 5a).
- The classes' powers change `Trick_Knows` in `game/src/tricks.c`, and listen to the moments in `game/hooks/trouble.txt`.
- The amounts for later circuits are worth a run in the simulator.
- Pillars still do 12 in every circuit. The arenas (4a) should ask `Harm_Now` for those and for the fire lanes.
