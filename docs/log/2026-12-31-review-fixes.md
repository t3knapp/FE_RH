# 2026-12-31: the save fix and the tidy-up from the code review

Three findings of [the review](../reviews/code-review-1.1.md) are done: 1, 3 and 4. The choice was made to do them before the playtest.

## The save fix (B40)

- A suspended run whose checksum is wrong is no longer offered. Start begins a new run instead.
- New test, seen failing first: `test_run.SwitchingOff.test_b40_a_damaged_run_is_not_offered`.

## Files named for what they hold

Nothing plays differently. The order in which rules run is the same as before, line for line in `build/moments.c`.

| Was | Is now |
|---|---|
| `src/fixes2.c` | `pay.c`, `last_page.c`, `marks.c`, and the end of `collector.c` |
| `src/fixes3.c` | `forecast.c`, `stat_screen.c`, `marks.c`, and the end of `rules.c` |
| `src/fixes4.c` | `marks.c`, `stat_screen.c` |
| `src/fixes5.c`, `fixes5.h` | `page_ask.c`, `faces.c`, `forecast.c`, `teams_box.c`, `room.c`, `room.h` |
| `src/join1.c` | `turn_end.c` |
| `src/join4.c` | `last_page.c` |
| `hooks/`, `text/`, `tables/` of the same names | The file of the piece each line is about. All 186 messages read the same as before |
| `tests/test_fixes1.py` | `test_fight_screen.py` |
| `tests/test_fixes2.py` to `test_fixes5.py` | The test file of what each class tests. A new one: `test_guide.py` |
| `tests/test_join1.py` to `test_join5.py` | `test_whole_fight.py`, `test_whole_circuit.py`, `test_whole_builds.py`, `test_whole_run.py`, `test_between_runs.py` |

- Two functions have new names: `Fixes4_PutMarks` is `Coming_PutMarks`, `Join1_EndTurnByItself` is `Turn_EndsByItself`.
- Tests moved word for word. Every test from before is there after, with the same body: 1,556 with the new one. Two classes, `InTheBout` and `Winners`, used to run a second time because `test_fixes5` imported them. Now they run once. Five test classes have a new name, because their file already had one of that name: `OverAWeapon`, `MeterOnTop`, `FirstRoads`, `GuideCoversAll`, `TheirTurn`.
- What several test files use to look at the screen is in `tests/seeing.py`.
- Pictures that tests save keep their old names, such as `fixes2_pay`.

## One declaration each

- The 23 prototypes that `.c` files had copied are gone. Each function is declared once, in a header.
- `Bout_IsWon` and `Bout_IsLost` were declared in two ways. Now there is one.

## What is next

- Findings 2, 5, 6 and 7 of the review wait.
- Message numbers and the place of some variables changed, so a fight suspended in an older build is dropped, as with any new build.
