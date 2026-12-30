# Backlog

<!-- Things noticed outside the current task. Not worked on until a milestone picks them up. -->

## From the first playtest, not fixed yet

The report is in pull request 52, and these are its numbers.

- **U4 to U6, U8:** the help should say how many turns a snare holds. Nothing says that someone held isn't off balance, or why the roar didn't move. The off balance mark is small.
- **D5:** pillars never hit anyone, on either side.
- **D6:** Orsa's axe hits the captain's sword 44% of the time, so ending the fight with those two is a dull stretch.
- **D8:** the last archer walked up between two of yours, where a bow can't shoot.
- **The status pages** still show luck, travel, affinity, condition and funds, which our rules don't have. The terrain box shows avoid.
- **The title screen** is the original's, and both endings go there without a summary.

## Shelved ideas

- **The Long Siege** (shelved 2026-12-28 by Tyler, "for now and keep in our back pocket"). Defend one castle all game, with damage carried from battle to battle. Two chapters and the evening between them are playable, at version 7.1. Everything is on the branch [`claude/project-thread-3jmiwd`](https://github.com/t3knapp/FE_RH/tree/claude/project-thread-3jmiwd): design in `docs/`, prototype in `spikes/chapter-1`, next steps in `docs/NEXT.md`. Do not delete that branch.
- **Poison builds** (shelved 2026-12-29 by Tyler: "seems strong", "shelve the idea"). Rules, tests and a playable version: [arena/BAD_BLOOD.md](arena/BAD_BLOOD.md).

## Seen while building

- **The noble's menu offers Supply,** the original's store of spare items. In our game that is the rack, which should open between bouts only (piece 2b).
- **A pillar of the Colonnade may fall without a word.** The circuit playtest found rubble it hadn't made on turn 3 and saw no notice. A rival can push pillars too. Not reproduced: worth a look when 4a makes the floors move.
- **The mark "x2" covers part of a two-digit might** in the forecast. Probably the original's own look.
- **A weapon can be lost with a Big Belt.** Its wearer dies and drops one, a legendary Bishop gets them up, and they fill all five places again. After the bout there is no room for the one they dropped, and it is gone (`Sand_BoutEnds` in `loot.c`). It takes all of that in one bout.
