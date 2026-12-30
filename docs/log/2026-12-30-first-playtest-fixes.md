# 2026-12-30: what the first playtest found

The playtest report is in pull request 52. Its letters and numbers are used here.

## What happened

- **Fixed:** options last from run to run (B1). Rescue, Trade and Discard are gone from the menus (B2). Suspend says what really happens, and "Give up" drops a fight (B3). The help line stands still when it fits (B4). The roar meter hides under menus (B6).
- **B5, pillars that change color:** the pillars never did. The red of a rival's range lay over them, and the game makes that pulse. It no longer covers stone.
- **B4 as described, words running into each other,** didn't show up again here. Long lines still scroll, as in the original.
- **Clearer now:** a gravestone or a heart where someone of yours fell (U1), the hand on blue or red (U2), "Braced: half" under the forecast (U3), and a weapon to pick for the noble (U7).
- **Fight 1 is tuned** (D1, D2). Rivals have more health and less attack, and start in depth. The rule for all nine fights and its numbers are in [STURDY_SIMS.md](../devtools/STURDY_SIMS.md).
- **One older test changed how it is set up,** not what it checks: it used Rescue to carry someone.

## For later pieces

- **2a and join 2:** use the rule in STURDY_SIMS.md after the strength and the shape of a rival, and start rivals in depth in every arena.
- `firstfight.py` reads the game's own tables, so a changed number there shows at once.
- A class can name its battle poses with `moves` in its table.

## What is next

- The rest of the report is in [BACKLOG.md](../BACKLOG.md).
- Tyler's rows are in [QUESTIONS.md](../QUESTIONS.md) under Fixes 1.
