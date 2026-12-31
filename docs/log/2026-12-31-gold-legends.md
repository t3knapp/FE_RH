# 2026-12-31: the legend turns gold

The decision was made for a gold figure and gold panels, from a page with pictures. Built as B143 to B146.

## What happened

- `game/src/legend_look.c` changes colors as the game loads them: figures on the sand and on pages, the name box, the battle panels, and the fighter in battle. No drawing changes, and no rule asks for it.
- `game/src/legend_colors.c` says which colors turn gold in battle, one row for each look: the original's 18 classes, the seven beasts, and the community's figures that were picked.
- Every row for a community figure was checked against all its weapons' pictures. They fit.
- The review found the page about the fight with a yellow time plate, because it shares a set of colors with the legend. Fixed, with a test. Fable's look led to a gold body for the Hound.
- The second look found the legend and the roar meter in wrong colors after leaving a page, because the page still runs while the map comes back. Fixed, with a test.
- That fix left the page's set of colors behind for the next battle, so the legend came back from it in dark red for a moment. Fixed too, with a test.
- An older test in `test_join5.py` tapped A just as a page opened and closed it unseen, by luck of the moment, on main too. It now waits while a page opens. What it checks stayed the same.

## What is next

- **The community's battle figures aren't in the game yet.** When they are, look at a legend of each once in the real game. They have to keep the player's colors they came with, or their row no longer fits.
- `test_legend_look.py` plays every class and beast, so a figure without a row shows up there.
