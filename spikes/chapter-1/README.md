# Chapter 1 prototype (spike)

A playable version of [chapter 1](../../docs/chapters/01-vanguard.md), built to learn what feels good. Tyler declared it a spike on 2026-12-24. By our rules it is never merged as it is, and it ends with a note in `docs/DESIGN.md` on what we learned.

## Change something

| To change | Edit |
|---|---|
| Stats, positions, gate health, turn counts | `tuning.toml` |
| Anything the game says | `text.txt` |
| The map | `map.txt` (the legend is below) |
| What happens on which turn | `src/chapter.c` |
| New rules, such as Patch | `src/hooks.c` |

Raise `version` in `tuning.toml` and add a line to the log below for every version Tyler plays.

## Build it

```
python3 build.py path/to/your/game.gba
```

This writes `build/the-long-siege.gba`. Your game file is only read. It must be the unchanged US version, and the build checks. Never commit a game file: `.gitignore` blocks them.

**What to install**, on Linux:

1. Python 3.11 or newer, and `binutils-arm-none-eabi` with `gcc-arm-none-eabi`
2. The [Sacred Stones decomp](https://github.com/FireEmblemUniverse/fireemblem8u) in `build/fireemblem8u`, at commit `9b69898c1e27fa9e17283372aeb46b6bd160ee17`. Only its headers are used.
3. The [agbcc](https://github.com/pret/agbcc) compiler, built and installed into the decomp (`./build.sh`, then `./install.sh path/to/fireemblem8u`)

## Check it

```
gcc -O2 -DM_CORE_GBA -DENABLE_VFS -o build/harness testing/harness.c -lmgba
python3 testing/test_chapter.py build/the-long-siege.gba
```

This plays the chapter by script in about ten seconds: the opening, patching, both caches, the raider, winning, losing the throne, losing Tamsin, and losing everyone. Without the real game, `testing/make_stand_in.py` makes a substitute with blank menus; build from it with `--stand-in`. It is for tests only and must not be shared.

## Make the patch for Tyler's phone

Tyler plays on an Android phone, in Pizza Boy Pro, so each version goes out as a small patch that they apply to their own US copy. It can be made without the game:

1. Build the decomp twice (`make fireemblem8.gba -k`), in two copies of its folder: one with a `baserom.gba` of 16 MB of `0x00`, one with 16 MB of `0xFF`.
2. `python3 tools/make_patch.py path/to/first path/to/second build/the-long-siege-v1.ups`

The script compares the two results and stops if the version relies on any byte the decomp does not know. The patch carries the checksums of the clean game and of the result.

On the phone: open [UniPatcher](https://f-droid.org/en/packages/org.emunix.unipatcher), pick the patch, the US game file (unzipped) and a new name for the output, tap the button at the bottom, then open the new file in Pizza Boy. Never commit the patch: `.gitignore` blocks it.

## Playing it

Press Start at the title and the chapter begins. Hold Select while you press Start for the original menu, which can resume a suspended chapter.

## Not in it yet

Lasting damage, the time between chapters, training, skills, trinkets (so the captain drops nothing), gates you can open, new art or music. Portraits are borrowed from the original game.

## Map legend

`#` wall, `G` main gate, `_` floor, `=` road, `r` rubble, `H` throne, `N` Mirel, `C` cache, `^` thicket nobody can cross, `T` forest, `~` river, `v` burned house, `M` enemy camp, `.` grass

## Version log

- **1** (2026-12-24, not yet played by Tyler): as designed on paper. The raider starts one step closer, so that he reaches the infirmary on turn 5 as planned.

## Seen in scripted runs of version 1

- A soldier nobody blocks reaches the throne on turn 6, the last possible turn.
- Doing nothing at all for six turns also wins, because enemies stop to fight whoever is near. That may be too easy.
- Without patching, the gate falls on turn 5, as planned. With Odo patching every turn it ends near 25 of 45 on each half.
- Battle animations could not be tested without the real game file.
