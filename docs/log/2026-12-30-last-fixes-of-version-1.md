# The last fixes of version 1

## What happened

- Everything built so far came together in one branch: pull requests 45 to 80, with all playtest reports.
- Seven of the eight bugs of the [last playtest](../playtests/version-1.md) are fixed, each with a test that failed before. The eighth, a blue tile that could not be chosen, never came back and is in the [backlog](../BACKLOG.md).
- New: a page before the very first run, "Sure?" before the first Chant and the quarters, a line for rivals who strike twice on their turn, and the Giant's three health bars wherever one looks.
- No weapon stands twice in the shop or in "Odds and ends". Only a team that can use very few weapons ever saw that.
- From the backlog: a quick A no longer closes the last pages. The Dead One over a hole was already right.
- No numbers of the balance changed. The computer player won 18 of 48 whole runs, and 18 of 48 before.

## What we learned

- The roar display has to be put before the fighters in a frame. Drawn after them, a fighter shines through wherever the hand is empty.
- The game's figures go in groups, and the marks over fighters come too late for all groups but the last.
- Video tiles from 0x300 on belong to portraits as soon as a menu opens. 0x5E, 0x5F, 0x7E and 0x7F are now the Favorite's roar.
- The text in the health box has two sets of tiles, and clearing it changes over. It has to be put on the map again.

## Next

Tyler plays version 1.0, merges the one pull request, and goes through [QUESTIONS.md](../QUESTIONS.md).
