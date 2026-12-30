# 2026-12-30: the run and the road

Piece 2a of [BUILD_PLAN.md](../BUILD_PLAN.md): B1 to B5, B11, B40, B54, B67 and the map's half of B68.

## What happened

- Start begins a run: house, weapon, up to two of five fighters, then the road map, placing the team, and the bout. After a win the team keeps its health, stats and gear, and the day leads to the next bout. Nine wins end the run.
- `game/src/run.h` is what the other pieces share: the run, its dice, the team, the rack, the road and the order of the screens. Pieces 2b and 2c build on it.
- Five more arenas, plain and unmoving for now. Four team types and scratch teams, with the simulator's strength for each bout.
- The crowd's demand, which no other piece had.

## Learned

- The original heals the whole team in two places each time a map loads. Both are replaced.
- It takes some chapter numbers for chance meetings on its world map, and then the bout never starts. `GetBattleMapKind` is replaced, so any arena number works.
- A screen may ask for 128 sprites a frame. One more and the game hangs. The road map uses about 90.
- An opening scene has to draw the arena itself before it fades in.

## What is next

- 2b and 2c finish on top of this, then join 2.
- 4a takes over the four road arenas, 2c the Trophy Hall, and 4c the team types.
