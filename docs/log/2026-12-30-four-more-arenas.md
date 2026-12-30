# 2026-12-30: the arenas that move, and captain's bouts

Piece 4a of [BUILD_PLAN.md](../BUILD_PLAN.md): B16, B17, and the captain's bouts of B3 and B19.

## What happened

- **Fire Lanes, the Cistern, the Lion's Chain and the Sinking Floor** do what [BAD_FOOTING.md](../arena/BAD_FOOTING.md) says. Everything is striped a whole turn ahead.
- **Rivals know how bad a stripe is.** They never end a move on a ring about to fall if there is any way off it, not even to attack. Fire and the lion they avoid, unless it's their only way to attack.
- **Captain's bouts:** one stop of each round is won once the captain is down. They bring one more rival. The road map says what wins each bout.
- **A line under the menu** before a bout says what the arena does.

- **Measured** after merging join 3 for the last time: ordinary second bouts are won 80% of the time by the computer player, all of them before. The Collector stays at 80%. See [CIRCUIT_1_REAL.md](../devtools/CIRCUIT_1_REAL.md).
- **Found by the review, fixed:** with six rivals, two began on the same tile. And rivals walked into fire to pick up a gift.

## Good to know

- `src/moving.c` says what changes and when, and `floor.c` shows it and hurts people. The run remembers two bytes: how often the floor has acted, and how long the chain is. Everything else follows from those.
- `Moving_Kind` is the one place that says how an arena behaves. A boss's stage that borrows a floor is one more line there.
- `Floor_Danger(x, y)` says how bad a tile is. Ask it instead of `IS_MARKED` for anything a rival plans.
- `gBout.kind` is a run's too now. In a captain's bout, rivals can still stand when the bout is won.
- Anything that lies on a tile has to leave it before the tile is gone: `Sand_LeavesHoles` does it for weapons.

## What is next

- None of it is simulated on the real 15 by 10 boards. The numbers are the demo's.
- Fighters with staves (4c) go by the original's own plan. They stay off edges that fall, but don't know fire or the lion.
- Tyler's rows are in [QUESTIONS.md](../QUESTIONS.md) under 4a, and stand-in drawings in [ART.md](../ART.md).
