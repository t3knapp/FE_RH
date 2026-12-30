# 2026-12-30: loot, captains and the Collector

Piece 2c of [BUILD_PLAN.md](../BUILD_PLAN.md): B8, B12, B18, B19, B73 and B74, from [CROWD.md](../arena/CROWD.md), [BOSSES.md](../arena/BOSSES.md) and [BOSS_STAGES.md](../arena/BOSS_STAGES.md).

## What happened

- **Weapons on the sand.** Whoever falls leaves their weapon there. End a move on it and it is yours, or choose Take first and strike with it.
- **Gifts.** At 8 roar, once a bout, the crowd throws a silver weapon or an Elixir. It blinks where it lands until your next turn. Rivals go for it too.
- **Captains kneel.** Finish them for 2 roar and their weapon, or spare them for 1 roar. Spared captains are remembered.
- **Captain's bouts** end when the captain is down. They are only in a test fight so far.
- **The Collector** waits in the Trophy Hall at the end of the first circuit. A weapon lands every turn from 2 to 6. They always go for the nearest one, put it in a glass case, and hit harder for it. A critical knocks the newest loose. Smashing a full case takes a turn and ends that weapon's damage for good.
- **Bosses** come from a list and never twice in a run. Only the Collector is on it so far.

## For whoever comes next

- **4b, bosses:** add a row to `sBosses` in `road.c`: which circuits, which arena, how strong. The first run's fixed order isn't in yet, because there was nothing to choose from.
- **4c, teams:** `gSpared` in `loot.h` lists the captains the player let live. When one is back, call `Captain_Owes`.
- **4a, arenas:** `gBout.kind` says how a bout is won. The road doesn't set it yet.
- A tile of ours can have its own kind of ground now: `terrain` beside `on` and `draw`.
- `fight.h` has `Errand`: a place a rival wants to go to, even before attacking.

## What is next

- Join 2.
- Tyler's rows are in [QUESTIONS.md](../QUESTIONS.md) under 2c, the stand-in art in [ART.md](../ART.md).
