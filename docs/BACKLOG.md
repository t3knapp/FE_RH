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
- **A weapon can be lost with a Big Belt.** Its wearer dies and drops one, a legendary Bishop gets them up, and they fill all five places again. After the bout there is no room for the one they dropped, and it is gone (`Sand_BoutEnds` in `loot.c`). It takes all of that in one bout.
- **Found by the builds playtest and left alone:**
  - The Devil Sword's price in health is not in the forecast.
  - The captain's weapon goes to whoever finished them, even if they can't use it.
  - With one person who could go again, the encore is spent at once, with no question. The map's menu has no room for its price.
  - On the stat screen, R still visits the places of the numbers we blanked.
  - "Affin" and "Peacock" are cut off in the box about an item during a fight.
  - Rivals don't know our hidden traps and step on them only by chance. The guide says so.
  - The forecast doesn't say why a number is what it is.
- **When our weapon breaks in the rivals' turn,** we have not seen whether the game says so. In our own turn it does.
- **A Dead One that falls over the sunken edge gets up over the hole** and stands there (`Beast_GetsUp` in `beast_blows.c` doesn't ask what killed them). Found by a fight by chance, `random_fights.py 1 6`. It would do better to stay down there, or to get up on the nearest ground.
- **From the review of fixes 3:** the guide says everyone gets the same for a win, and training and lessons differ. "Whole again" goes by full health and not by the candle. These have no test of their own, only pictures: the "x2", the numbers left out of the stat screen, the hand when you choose who goes again, and the element shown in green.
- **From the review of join 4:**
  - A pillar that empties one of the Giant's bars leaves the Giant at 1 health in place of the next full bar.
  - [CROWDPLEASER.md](arena/CROWDPLEASER.md) says a captain's debt saves the roar when someone falls over the edge. In the game only a guard or Latona does.
  - When one attack brings down both Twins, the line that says one of them is down is left out.
  - The computer player of `whole_runs.py` underrates fire and the lion in later circuits.
- **From the playtest of a whole run, not fixed:**
  - "During 'The captain kneels' the other units vanish" (finding 3). We could not make it happen: about 16 set-ups by hand (with and without battle scenes, on either side's turn, a charge that fells the captain first or second, on the Fire Lanes, the captain last), and 155 times in whole runs with the scenes off. Everyone stayed. The tester's picture (wave-4-08) shows only the one who had moved.
  - "Train" stays in the list of a rest, in gray, when nobody can train.
  - After the page about freedom comes "Choose your house" at once, without the title screen.

## From the review of join 5

- **A quick A can close the page about what became of everyone** before it is read. A short wait before it takes a button would help. The script that plays runs in a row met it once.
- **A "first run" means two things.** The fixed bosses go by runs begun, patrons and the first Chant by runs that counted. Give up the very first run before a win, and the next one has random bosses but still no patrons.
- **No test reads the last pages of a team of five** for lines that are too long.
