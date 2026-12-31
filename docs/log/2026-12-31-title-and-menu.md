# 2026-12-31: the title and the opening menu

For version 1.1, on Tyler's "Menu and arenas are good" (B122 to B127).

## What happened

- The game opens on our own title. Start leads to a menu: Continue, New run, Champions, Unlocks, Options.
- `src/title.c` and `src/menu.c` are the two screens, and `src/scene.c` shows a picture as large as the screen. `tools/pictures.py` makes such pictures from any set with more than 15 colors.
- The drawings are written by `devtools/title/write.py`. To rename the game, change `NAME` in `lettering.py` and run `write.py name`.
- A first look at the real screens found the hand on the options screen overwritten by our letters. Fixed, with a test.
- The fresh reviewer found one thing: no test looked at what the title shows. Now one compares every dot.

## What to know

- Whatever shows a scene must end it with `Scene_Close`, which also brings back the hand.
- In a test, `leave_title()` presses through the menu, where Start picks the first row. With Select it goes past it.

## What is next

- Tyler looks at it when version 1.1 is joined.
- Tyler's rows are in [QUESTIONS.md](../QUESTIONS.md) under "The title and the opening menu".
