# The hack

The code of *The Colosseum* (working title), and how its parts fit together. **The game file, patches and pictures of the game never go into this repository.** It is public. The only exception is the two screenshots in the main readme, which Tyler asked for.

## How a piece plugs in

A piece is a set of files with its own name. `build.py` picks them up, so there is no list to edit.

| File | What goes in | Explained in |
|---|---|---|
| `src/<piece>.c` | Code | `src/roar.h` |
| `hooks/<piece>.txt` | Which game functions it replaces or wraps, which moments it listens to, its menu commands | `tools/hooks.py` |
| `text/<piece>.txt` | Words. `## NAME` becomes `MSG_NAME`. `## GAME_695` takes the place of the game's own message 0x695 | `text/foundation.txt` |
| `pictures/<set>.txt` | Drawings of ours, in letters. One with more than 15 colors fills the screen | `tools/pictures.py` |
| `portraits/<set>.png`, in a folder outside this repository | A community portrait that takes the place of our face in that set. Say where the folder is with `--art` or `ROAR_ART`. Without it, our own face is used | `tools/portraits.py` |
| `portraits/<name>.png`, in the same folder | A new face for someone in the game, under the name in `tables/faces.toml`. Without it they keep the original's | `tools/faces.py` |
| `map/figures.zip`, in the same folder | New figures for the map, standing and walking, by class in `tables/looks.toml`. Without them everyone has the original's | `tools/figures.py`, and `src/figures.c` for who wears which |
| `battle/<name>.zip`, in the same folder | How one of them fights, a folder for each weapon with the pictures and the artist's own script. The first build with them takes about a minute, later ones reuse the result. Without them everyone has the original's | `tools/animations.py` |
| `credits.txt` | Who made what is in the game, one line for each thing. The Credits screen shows it, and the readme must name everyone in it | The file itself |
| `tables/<piece>.toml` | Numbers, classes, people, items, tiles, fixed fights | `tools/tables.py` |
| `tools/scenes.py`, `tools/sprites.py` | How the arenas look: `scenes.py` paints a floor and what stands on it, `sprites.py` has the small drawings in letters | Their first lines |
| `arenas/<name>.toml` | A map drawn in letters, and where teams start | `arenas/colonnade.toml` |
| `tests/test_<piece>.py` | Tests that play the real game | `tests/game.py` |

**Rules that keep pieces from breaking each other**

- **A file is named for what it holds,** never for the round of work that made it. A fix goes into the file of the thing it fixes, and its test into that thing's test file.
- **What another file calls is declared once, in a header.** No prototypes of our own functions in a `.c` file: a copy can go stale without anyone noticing.
- **One function, one hook.** The build stops if two pieces hook the same game function. When a second piece needs it, the first makes a `moment` there and the second listens.
- **A moment passes one pointer.** For a number that several pieces change, such as damage, pass a struct and let each listener change it.
- **Say where a variable lives:** `RUN_DATA` is saved with a suspended fight, `SCRATCH_DATA` is not. Together they have about 5,000 bytes, of which a run gets 1,524. What is forgotten is nearly full: a screen can borrow the original's `gPrepItemTexts` for its texts, as `src/credits.c` does. Never keep a pointer in `RUN_DATA`: a new version moves what it points at.
- **What outlives a run goes at the end of `struct Record`.** Nothing in it ever moves, so new versions can read old saves.
- **The list of all runs** (`src/runs.h`) is the only thing in the place of the original's second and third game. Nothing else may go there, and `struct EndedRun` never changes, because old saves hold it.
- **Something locked is one row in `gLocks`,** in `src/unlocks.c`: what it is, and the step of the bar or the challenge that opens it. Ask `Unlock_IsOpen`. New rows go at the end, because the save knows them by their place. Tests begin with everything open. `Game.record` says otherwise.
- **A class can have its own battle poses,** with `moves` in its table: one number for each kind of weapon, from the original's list. Without it, it moves like the class it looks like.
- **A fight is named `ARENA_`, a person `PID_`, a class `JOB_`, an item `ITEM_`, a tile `TILE_`,** all from the tables. The original game's own names come from the decomp's headers.
- **A tile is only in an arena that uses it.** List tiles that code lays down later under `also`.
- **A tile has no picture in the tables.** The rules know plain `sand` or `water`. `src/arena_looks.c` picks the picture when a tile is drawn, by what it is, where it lies and what the arena is doing. A new kind of tile needs a drawing in `tools/scenes.py`, or the build stops.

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
