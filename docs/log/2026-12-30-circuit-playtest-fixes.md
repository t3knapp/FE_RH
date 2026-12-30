# 2026-12-30: what the circuit playtest found

The second playtest ([wave-2.md, PR 58](https://github.com/t3knapp/FE_RH/pull/58)) played three circuits and never beat the Collector. This fixes what it found.

## What happened

- **Bugs:** a fighter the crowd saves keeps their weapon. Two weapons that land together no longer turn into one. Healing gives no exp. Everybody holds two weapons at most, however they got them.
- **The Collector:** a line and the stat screen say what they took and what it adds. A tile where something will land has red corners, so it no longer looks like a weapon that is there. The three beside the Collector are 13% weaker.
- **The road:** no two fights to choose from share an arena, one of the first three can be danger 2, and a blood bout is really harder.
- **Around a run:** the last words say what a win paid, and a run ends with a page of who was there. B goes back while you choose a weapon, a past and fighters. The three recruits are three different classes, and their page says who joined.
- **Small:** archers don't stop beside you when they needn't, "no answer" stands in the forecast against someone off balance, and nobody is called "Rival".
- **Found on the way:** what lies on the sand turned black after you looked at the team or the classes in a fight. someone raised by a Necromancer could get up on the tile where the Necromancer stood. And the build could refuse a hook because an address looked like a jump, which came and went with the size of our code.
- **Measured in the real game,** by a computer player: [CIRCUIT_1_REAL.md](../devtools/CIRCUIT_1_REAL.md).

## Good to know

- `game/tests/measure.py` plays first circuits in a build of its own. Anything that changes how hard bouts 1 to 3 are should run it again. It takes about ten minutes.
- **My first numbers were wrong.** The player ran from a lone Collector for 20 turns, and that counted as a loss. Read how fights were lost before you trust a win rate.
- `End_Open` in `fixes2.c` is the last page of a run. Piece 5b's hall can take its place.
- Seeds deal other roads than before, because the arenas take one roll more.

## What is next

- The numbers for later circuits (`COLLECTOR_TEAM_LATER`) went down by the same share. Nobody has measured them.
- Tyler's rows are in [QUESTIONS.md](../QUESTIONS.md) under Fixes 2.
