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

## From the playtest of version 1.1

The report is [playtests/version-1.1.md](playtests/version-1.1.md). Its faults 5 to 20 are not fixed yet.

- **The guide still says Wait.** "Choose Wait in the menu, in place of an attack. That is Brace." (`RULE_BRACE_ABOUT`) and "Pick Take or Wait there." (`RULE_SAND_1_ABOUT`), in `game/text/guide.txt`. The command is called Brace on the screen. Found by the review of the four wording fixes.

## Shelved ideas

- **The Long Siege** (shelved 2026-12-28 by Tyler, "for now and keep in our back pocket"). Defend one castle all game, with damage carried from battle to battle. Two chapters and the evening between them are playable, at version 7.1. Everything is on the branch [`claude/project-thread-3jmiwd`](https://github.com/t3knapp/FE_RH/tree/claude/project-thread-3jmiwd): design in `docs/`, prototype in `spikes/chapter-1`, next steps in `docs/NEXT.md`. Do not delete that branch.
- **Poison builds** (shelved 2026-12-29 by Tyler: "seems strong", "shelve the idea"). Rules, tests and a playable version: [arena/BAD_BLOOD.md](arena/BAD_BLOOD.md).

## Seen while building

- **`random_fights.py` gets stuck on seed 903** and calls it frozen. The game is fine: the Crowdpleaser has too little roar for "Spare them", and the random player never moves up to "Finish them".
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
- **From the review of fixes 3:** the guide says everyone gets the same for a win, and training and lessons differ. "Whole again" goes by full health and not by the candle. These have no test of their own, only pictures: the "x2", the numbers left out of the stat screen, the hand when you choose who goes again, and the element shown in green.
- **From the review of join 4:**
  - A pillar that empties one of the Giant's bars leaves the Giant at 1 health in place of the next full bar.
  - [CROWDPLEASER.md](arena/CROWDPLEASER.md) says a captain's debt saves the roar when someone falls over the edge. In the game only a guard or Latona does.
  - When one attack brings down both Twins, the line that says one of them is down is left out.
  - The computer player of `whole_runs.py` underrates fire and the lion in later circuits.
- **From the playtest of a whole run, not fixed:**
  - "Train" stays in the list of a rest, in gray, when nobody can train.
  - After the page about freedom comes "Choose your house" at once, without the title screen.

## From the review of join 5

- **A "first run" means two things.** The fixed bosses go by runs begun, patrons and the first Chant by runs that counted. Give up the very first run before a win, and the next one has random bosses but still no patrons.
- **No test reads the last pages of a team of five** for lines that are too long.

## From the last fixes of version 1

- **A blue tile that could not be chosen** (bug 8 of the [last playtest](playtests/version-1.md), seen once). It never came back: we compared the blue tiles with those the game accepts at more than 2,000 moments, in whole runs with all four houses. The one odd tile we met was the computer player pointing at a tile where a team mate stood. Worth a picture and the turn if it shows up again.
- **From the review:**
  - B on "Your weapon" goes back to the house, and in the very first run the opening page shows again on the way.
  - "Sure?" starts on Yes, so two quick presses of A still choose.
  - The bigger shop can have an empty place if the team can use very few weapons.
  - Reset the game with the buttons while a captain kneels in the rivals' turn, and a second picture of the captain might stand there until the question is answered. Seen only in the code.
  - The line "On their turn: 2 hits" shows under the small forecast. The large one has no room for it.
  - The short wait of the hall's page and of "Now open" has no test of its own.
- **Found by the review of the enemy AI repairs (2027-01-01) and left alone:**
  - A beast that fights anyone (the Menagerie) still strikes from a tile that burns next, whatever it costs them.
  - The crowd's gift at roar 8 lands anywhere, so in the Collector's fight it can still land behind them.
  - A Giant with bars left can't die to a pillar or fire, but weighs them as if they could.
