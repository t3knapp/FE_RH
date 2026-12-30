# The hack

Builds *The Colosseum* (working title) from your own copy of Fire Emblem: The Sacred Stones (US). **The game file, patches and pictures of the game never go into this repository.** It is public. The only exception is the two screenshots in the main readme, which Tyler asked for.

## What to install

On Linux, with Python 3.11 or newer:

```
apt install binutils-arm-none-eabi gcc-arm-none-eabi libmgba-dev gcc
pip install ruff mypy pillow
sh game/get_tools.sh
```

The last one fetches the headers and source of the [decomp](https://github.com/FireEmblemUniverse/fireemblem8u) and the [compiler](https://github.com/pret/agbcc) into `game/build/fireemblem8u`. Read the source there to learn how the original game does something.

## Use it

| To | Run |
|---|---|
| Build | `python3 game/build.py path/to/game.gba` writes `game/build/the-roar.gba` and `the-roar.ups` |
| Check everything | `python3 game/check.py path/to/game.gba` |
| Play 20 fights by chance | `FE8_ROM=path/to/game.gba python3 game/tests/random_fights.py`, after a build. It looks for freezes |
| Play 20 whole circuits by chance | `FE8_ROM=path/to/game.gba python3 game/tests/random_circuits.py`, after a build. It also adds up money, gear, wounds and levels. About two and a half minutes. `random_circuits.py 12 0 late` plays 12 from fight 4 or 7 on, with strong builds, relics and charms. `random_circuits.py 8 0 whole` plays all nine bouts, one house after the other |
| Play every team type with a plain team | `FE8_ROM=path/to/game.gba python3 game/tests/bland_team.py 6 5`, after a build: six bouts for each, at the fifth bout. Two to six minutes |
| Try 600 strong builds by chance | `FE8_ROM=path/to/game.gba python3 game/tests/random_builds.py`, after a build. Does each first strike do what the forecast said? About half a minute |
| Measure how often fights are won | `python3 game/tests/measure.py path/to/game.gba runs 48`, then the same with `big 2`. A computer player plays whole first circuits in a build of its own. See [CIRCUIT_1_REAL.md](../docs/devtools/CIRCUIT_1_REAL.md) |
| Play three runs in a row on one save | `FE8_ROM=path/to/game.gba python3 game/tests/runs_in_a_row.py`, after a build: the first run is lost, the second won, and the third meets one of its winners. It switches off at every screen. Four saves, about five minutes |
| Measure how many whole runs are won | `python3 game/tests/whole_runs.py path/to/game.gba 12`: twelve runs with each house, in a build of its own. About ten minutes. `ROAR_SAVE`, `ROAR_DEALS` and `ROAR_ROAD` choose what earlier runs left, how many offers are taken, and blood bouts. See [WHOLE_RUNS.md](../docs/devtools/WHOLE_RUNS.md) |
| Measure how often each boss is beaten | `python3 bosses.py 24 --kind typical --rule misses --save teams.json` in `devtools/fightsim`, then `FE8_ROM=path/to/game.gba python3 game/tests/measure_bosses.py teams.json 24`, after a build. About a quarter of an hour. See [BOSS_FIGHTS.md](../docs/devtools/BOSS_FIGHTS.md) |
| Compare a strong team with an ordinary one | `FE8_ROM=path/to/game.gba python3 game/tests/strong_team.py 24 3 5 8`, after `measure.py path/to/game.gba runs 1`. About a minute and a half for each bout number. See [STRONG_TEAMS_REAL.md](../docs/devtools/STRONG_TEAMS_REAL.md) |
| Run one test file | `python3 game/check.py path/to/game.gba test_foundation` |
| Check without the game | `python3 game/check.py --no-game`, as GitHub does |

## How a piece plugs in

A piece is a set of files with its own name. `build.py` picks them up, so there is no list to edit.

| File | What goes in | Explained in |
|---|---|---|
| `src/<piece>.c` | Code | `src/roar.h` |
| `hooks/<piece>.txt` | Which game functions it replaces or wraps, which moments it listens to, its menu commands | `tools/hooks.py` |
| `text/<piece>.txt` | Words. `## NAME` becomes `MSG_NAME`. `## GAME_695` takes the place of the game's own message 0x695 | `text/foundation.txt` |
| `tables/<piece>.toml` | Numbers, classes, people, items, tiles, fixed fights | `tools/tables.py` |
| `arenas/<name>.toml` | A map drawn in letters, and where teams start | `arenas/colonnade.toml` |
| `tests/test_<piece>.py` | Tests that play the real game | `tests/game.py` |

**Rules that keep pieces from breaking each other**

- **One function, one hook.** The build stops if two pieces hook the same game function. When a second piece needs it, the first makes a `moment` there and the second listens.
- **A moment passes one pointer.** For a number that several pieces change, such as damage, pass a struct and let each listener change it.
- **Say where a variable lives:** `RUN_DATA` is saved with a suspended fight, `SCRATCH_DATA` is not. Together they have about 5,000 bytes, of which a run gets 1,524. Never keep a pointer in `RUN_DATA`: a new version moves what it points at.
- **What outlives a run goes at the end of `struct Record`.** Nothing in it ever moves, so new versions can read old saves.
- **Something locked is one row in `gLocks`,** in `src/unlocks.c`: what it is, and the step of the bar or the challenge that opens it. Ask `Unlock_IsOpen`. New rows go at the end, because the save knows them by their place. Tests begin with everything open. `Game.record` says otherwise.
- **A class can have its own battle poses,** with `moves` in its table: one number for each kind of weapon, from the original's list. Without it, it moves like the class it looks like.
- **A fight is named `ARENA_`, a person `PID_`, a class `JOB_`, an item `ITEM_`, a tile `TILE_`,** all from the tables. The original game's own names come from the decomp's headers.
- **A tile is only in an arena that uses it.** List tiles that code lays down later under `also`.

**Limits:** 5 sets of 15 colors and 1,024 small pieces per arena. 255 people. Health to 63 and stats to 31.

## Writing a test

```python
from game import Game

with Game.start("first") as game:          # a fight from tables/, straight from the title
    game.act("kesh", (9, 2), "Wait")       # walk, then a command by name
    game.screenshot("kesh_waits")          # a picture in build/shots
    self.assertEqual(game.unit("kesh").at, (9, 2))
```

Each game starts in a third of a second, so give each test its own. To test something that depends on dice, set them: write to `gRNSeeds`. Never change the rules for a test.
