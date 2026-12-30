# 2026-12-30: the fight rules

Piece 1a of [BUILD_PLAN.md](../BUILD_PLAN.md): B80 to B87 and B90, from [LOW_BLOWS.md](../arena/LOW_BLOWS.md).

## What happened

- Fights in the Colonnade now go by our rules: plain sums, one hit back a turn, Brace in place of Wait, off balance, double criticals up to 75%, and a loose weapon that costs 4 attack.
- The forecast, the rivals' choices and the real blows use the same code, so they can't disagree.
- The other pieces hear of each blow, strike, fall and turn through `game/src/fight.h`.
- Marks over fighters show who is off balance, braced or disarmed. A line under the forecast shows a second strike that differs from the first.
- Nothing in the game disarms anyone yet. The rule is ready for the piece that does.

## What is next

- Join 1, with the crowd, the floor and the rivals.
- Tyler's rows are in [QUESTIONS.md](../QUESTIONS.md) under 1a.
