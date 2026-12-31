# 2026-12-31: four lines of text, after the playtest of 1.1

The playtest found four lines that say the wrong thing. The decision was made to fix all four, words only.

| Where | Before | Now |
|---|---|---|
| The gambler, after a run | Even losers open doors here. | Win or lose, doors open here. |
| The gambler, nobody in reach | Pick Wait. That makes them brace. | Pick Brace. They hold their ground. |
| The gambler, a captain kneels | Or spare them for 1 roar. | Spare them: it costs 1 roar. |
| Second class page | Also a Assassin | Also: Assassin |

- Tests first: three new ones in `test_gambler.py` (HisWords), and the row check in `test_levels.py` now expects "Also: name".
- `docs/arena/TUTORIAL.md` holds the same words as the game.
- The fresh review found one blocker: an older test looked for the old sparing words to check the number. The decision was made to change the words it looks for to "it costs 1 roar". It still checks the number against the rule.
- The guide still says "Wait" in two lines. That is in the backlog.

**Next:** decide on the playtest's faults 5 to 20, then build the one patch of 1.1.
