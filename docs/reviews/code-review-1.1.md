# Code review before the 1.1 playtest

2026-12-31, on `main` at `cd8e164` (after pull request 102). The aim that was given: code that is simple and stable, without bad habits. Nothing was changed. This page only says what was found.

## In short

- **Nothing stands in the way of the playtest.** No bug was found that a player would meet.
- Every check passes, in both builds: without the community art, and with it, as a playable version has it.
- One weak spot in the save is worth a small fix (finding 1).
- Six habits are worth changing, none of them urgent (findings 2 to 7). They are about how the code will hold up as it grows, not about how it plays today.

## What was done

| Check | Result |
|---|---|
| `python3 game/check.py GAME`, without the art | 66 of 66 steps pass: lint, format, types, build, 62 test files in the real game. 12 min 45 s on 4 cores |
| The same with `ROAR_ART` set to the community art | 66 of 66 pass. 12 min 58 s. Three test classes only run in this build |
| `python3 -m unittest` in `devtools/fightsim` | 403 tests pass. 2 min 11 s |
| A second compiler over all 114 C files (`arm-none-eabi-gcc -Wall -Wextra -Wshadow`) | No warning in our code |
| The same compiler's analyzer (`-fanalyzer`) | 9 places where a pointer could be empty. All 9 are safe, see "Looked at and fine" |
| Every hooked game function compared with ours (141 hooks) | Arguments and return types agree |
| Every function declared in one file and written in another | 4 declarations differ from the function, see finding 4 |
| One experiment in the real game: a damaged suspended run | It is loaded as if it were whole, see finding 1 |

**Read line by line:** the save (`save.c`), the record and unlocks (`roar.h`, `unlocks.c`, `trials.c` in part), the list of runs (`runs.c`), the hall (`hall.c`), starting and continuing (`start.c`, `day.c`, `run.c`, `team.c`), the title, the opening menu and options (`title.c`, `menu.c`, `options.c`), the gold legend and the new figures (`legend_look.c`, `figures.c`, `battle_look.c`), the heart of the fight rules (`rules.c` in part), and the build (`build.py`, `tools/rom.py`, `tools/hooks.py`, `tools/compiler.py`).

**Blind spots:** the other 30,000 lines of C were searched for patterns and sampled, not read line by line. Balance, feel and how screens look were not part of this. The tools found nothing there, and the tests play all of it, but a review by reading can't promise more than that.

## Findings

### 1. A damaged suspended run is loaded anyway (small fix, before or after the playtest)

The run that is switched off is saved with a checksum. `Save_ReadSuspend` works the checksum out and then doesn't look at the answer. `Save_IsValidSuspend` only looks at the first 8 bytes.

**Shown in the real game:** a run at the shop, one byte of both saved copies changed, switched off and on. The menu offered Continue. The run came back with a step that doesn't exist (200), and the day counted on from there.

A player only meets this if the save file itself is damaged, which is rare. Losing power in the middle of saving is already safe, because the older copy stays whole. The record (unlocks, hall) and the list of runs do check their sums, and have tests for it.

**The fix:** `Save_IsValidSuspend` adds up the saved run as `RecordIsWhole` does, in pieces, and says no if the sum is wrong. Then a damaged run is simply not offered. One test, after the pattern of `test_b36_power_lost_while_saving_leaves_the_save_before`.

### 2. The checks leave out the build that is played

`check.py` builds without the community art unless `ROAR_ART` is set. Every version that is handed over has the art. So the usual check tests a game that nobody plays, and three test classes (new faces, map figures, battle animations) are skipped without a word. Today both builds pass. The habit to change: before a version goes out, the check runs with the art, and says which of the two it ran.

Also: the first lines of `check.py` say "about a minute". It is 13 minutes now.

### 3. Files named after a round of work, not after what is in them

`fixes2.c`, `fixes3.c`, `fixes4.c`, `fixes5.c`, `join1.c` and `join4.c`, with their hooks, text and tables, and ten test files (`test_fixes1` to `5`, `test_join1` to `5`).

What is in them has nothing to do with the name. `join4.c` is what became of everyone at the end of a run. `fixes2.c` holds the words about pay, the last page of a run, a mark on the sand and how the Collector grows. Whoever looks for the last page of a run will not think of `fixes2.c`.

This is the clearest bad habit in the repository, and the cheapest to mend: move each part to the file it belongs to, or give the file the name of what it holds (`fates.c`, `last_page.c`). No behavior changes. For 1.1 and later: a fix goes into the file of the thing it fixes.

### 4. Declarations copied into `.c` files

23 times a `.c` file declares a function of another file by hand, in place of including a header. `bout.c` does it 7 times. The compiler can't compare such a copy with the real function. Four copies are already different: `Bout_IsLost` and `Bout_IsWon` are declared with `void *` in `patrons.c` and `trials.c`, and written with `struct EventInfo *` in `bout.c`. That is harmless today. If one of them ever gets another argument, nothing will say so, and the game will call it wrongly.

The habit: a function that another file calls is declared once, in a header.

### 5. The order of rules is sometimes left to the alphabet

Pieces listen to moments (`listen strike Crowd_SeesStrike`), with a number for the order. Without a number it is 50. Among equal numbers the build sorts by the function's name. 157 of 235 listeners share their number with another listener of the same moment. Eight rules see a strike at 60: the Crowdpleaser's bar, beasts, Chants, deeds, mastery, pasts, powers and teams, in that order, because B comes before C.

Most of them don't care about each other. But nothing says which do. Renaming a function can change the order of two rules, and no build step would notice.

The habit: where the order matters, both listeners say so with their numbers and a comment, as `pasts.txt` does ("behind the crowd"). A cheap guard: the build prints the order of each moment into `build/`, and a test compares it with a list in the repository, so a changed order shows up in review.

### 6. The compiler is asked very little

The game's own compiler runs with two warnings switched on. A modern compiler finds nothing in our code today (see the table), so the code is clean. Keeping it clean costs one more step in `check.py`: the same pass as in this review. It needs two lines so that the original's headers can be read, and it takes under a minute.

### 7. Memory that isn't saved is nearly full

| Memory | Used | Room |
|---|---|---|
| Saved with a run (`RUN_DATA`) | 1,188 bytes | 1,524 |
| Forgotten when switched off (`SCRATCH_DATA`) | 3,504 bytes | 3,584 |

80 bytes are left of the second. The build stops when it is full, so nothing can go wrong without a word. But the next screen that needs a few texts will hit this. Some of it can be had back: screens that are never up together each keep their own texts (`menu.c`, `title.c`, `page.c`, `gambler_talk.c`, `road_map.c`).

## Looked at and fine

- **Saves from 1.0.** The record only grew at its end (lessons and the gambler's mode), and old records are read with zeros there. Tests cover a shorter, a longer and a first-version record. The list of runs lies where the game had its second and third save, which our game never writes. What the original left there doesn't read as a run, and a test says so.
- **Gold legends with the new figures.** Both builds pass every test of gold in every figure. A legend is found by their place in the team, so the copy that a battle makes of a fighter can't lead outside the team's memory.
- **The 9 places the analyzer named.** Each is a menu command that uses what its own "can this be chosen" check has just found (cutting meat, smashing a case, taking from the sand, trading places, a sprung trap). The command can't be chosen otherwise.
- **Dice with nothing to choose from.** Of the rolls whose range comes from a count, the hall, the bosses, the first Chant and the captains who return are guarded against zero. The offer of fighters at the start is not: it counts on five people being open. Twelve are in a first run, and a test holds that (`test_b36_a_first_run_offers_only_the_first_twelve`).
- **Strikes in one exchange.** At most five, and there is room for six.
- **Text buffers.** Six, all for a name and a few words, with room to spare.
- **The patch.** It holds what changed, and our own code and pictures behind the end of the game. Four of the game's tables are moved to make them longer (items, faces, map figures, battle poses), as is usual for hacks of this game. The names of the arenas are pictures drawn at build time in the letters of the game's own font. Nothing else of the original's pictures or text was seen to go in, but this was read in the tools, not measured in the patch.

## What is good, and worth keeping

- Functions are small: 2,078 of them, half are 6 lines or shorter, only 10 are longer than 60.
- No "to do" or "fix me" is left in code, tools or tests.
- The build refuses what would break quietly: two hooks on one game function, a variable without a home, a hook on a function too short for it, a record that outgrows its place.
- What must never move in a save says so where it is declared, and a compile-time check holds it to that.
- 33,500 lines of tests for 38,000 lines of game, all in the real game, none skipped but those that need the art.

## Done since

Findings 1, 3 and 4 are done, in the same pull request as this page. [The log](../log/2026-12-31-review-fixes.md) says what moved where. Findings 2, 5, 6 and 7 wait.

## Suggested order

1. Now, or right after the playtest: finding 1, with its test.
2. With the join of 1.1: finding 2 (the check says which build, and the release step runs it with the art).
3. One tidy-up pull request, no change in behavior: findings 3 and 4.
4. When next in the build tools: findings 5 and 6.
5. Finding 7 when the build first stops for it.
