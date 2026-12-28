# Loop prototype (spike)

**Shelved on 2026-12-28.** Tyler moved on to an arena idea and keeps this one in the back pocket. Version 7.1 is the last build, and nothing is half done. See "Picking it up again" at the end.

A playable version of [chapter 1](../../docs/chapters/01-vanguard.md), followed by [chapter 2](../../docs/chapters/02-ladders.md), built to learn what feels good. [LOOP.md](../../docs/LOOP.md) is the plan for joining them. Tyler declared it a spike on 2026-12-24 and extended it to the loop on 2026-12-27. By our rules it is never merged as it is, and it ends with a note in `docs/DESIGN.md` on what we learned.

## Change something

| To change | Edit |
|---|---|
| Stats, positions, gate health, turn counts | `tuning.toml` |
| Anything the game says | `text.txt` |
| The map | `map.txt` (the legend is below) |
| Furniture and other small pictures | `art.txt`, drawn in letters |
| What happens on which turn | `src/chapter.c`, and `src/ladders.c` for chapter 2 |
| What one battle leaves for the next | `src/siege.c` |
| The evening menus | `src/evening.c` |
| Training and what skills do in a fight | `src/training.c` |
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

This plays the chapter by script in about ten seconds: the opening, patching, the caches, the talks, the raider, winning, losing by doing nothing, losing the throne, losing Tamsin, losing everyone, what chapter 2 remembers, its ladders and toppling them, the evening, finding, mending and forging, the barricade, training and skills. Name tests after the ROM to run only those. Without the real game, `testing/make_stand_in.py` makes a substitute with blank menus; build from it with `--stand-in`. It is for tests only and must not be shared.

## Make the patch for Tyler's phone

Tyler plays on an Android phone, in Pizza Boy Pro, so each version goes out as a small patch that they apply to their own US copy. It can be made without the game:

1. Build the decomp twice (`make fireemblem8.gba -k`), in two copies of its folder: one with a `baserom.gba` of 16 MB of `0x00`, one with 16 MB of `0xFF`.
2. `python3 tools/make_patch.py path/to/first path/to/second build/the-long-siege-v7.1.ups`

The script compares the two results and stops if the version relies on any byte the decomp does not know. The patch carries the checksums of the clean game and of the result.

On the phone: open [UniPatcher](https://f-droid.org/en/packages/org.emunix.unipatcher), pick the patch, the US game file (unzipped) and a new name for the output, tap the button at the bottom, then open the new file in Pizza Boy. Never commit the patch: `.gitignore` blocks it.

## Playing it

Press Start at the title and the chapter begins. If a chapter is suspended, the game's own menu opens instead, to resume or restart it. It also opens once chapter 2 is saved: Restart Chapter begins chapter 2 again. Holding Select until the title fades opens that menu any time. Holding L skips to the evening after a typical chapter 1 (`[skip_to_evening]` in `tuning.toml`), and writes to the third save file.

## Not in it yet

Class changes, stakes, archer towers, trinkets, gates you can open, new art or music. Portraits are borrowed from the original game.

## Map legend

- **Castle:** `#` top of a wall, `F` its front, `G` main gate, `_` tiled floor, `q` cobbles, `s` stairs, `P` pillars you can stand behind, `r` rubble (rocks when outdoors)
- **Throne hall:** `H` throne, `c` carpet, `W` window
- **Things to use:** `N` infirmary, `C` chest
- **Furniture nobody can cross:** `b` bed, `e` bed with someone in it, `t` table, `S` shelves, `X` crate, `B` barrel, `x` wreckage, `f` forge, `a` anvil, `R` weapon rack, `w` well, `i` brazier, `y` training dummy, `(` `)` cart, `l` timber, `h` herbs, `n` flowers
- **Outside:** `.` grass, `=` road, `M` enemy camp, `A` tent, `T` forest, `^` thicket nobody can cross, `~` river, `v` burned house

## Version log

- **7.1** (2026-12-28): fixes from a review on the real game. A dropped weapon keeps its 5 uses; the game used to make it new. Whoever could not climb while a ladder was down comes once it is up, instead of never. Medicine goes to the most hurt who have none, after Mirel's healing. Fenn stands inside the garden in chapter 2, not in its only doorway. The tip about Topple comes at the start of chapter 2. Suspended battles from version 7 do not fit: the ladders would send everyone again.
- **7** (2026-12-27): chapter 2 is a crowd. Up to 20 enemies, one up each side every turn from turn 3, and Topple pushes a ladder down for two turns. Mirel, Gunda and Fenn have their own hours and share the salvage; the tutor is free. Fenn scavenges, and Gunda mends, fits and forges weapons and builds barricades. Three enemies carry a steel weapon with 5 uses left and drop it. Training rank now decides which weapons somebody can use.
- **6** (2026-12-27): the evening. Spend 4 to 6 hours on waking people, healing, repairs, medicine and tutoring, then everyone trains one subject. Skills count in battle, and units have their first ones from chapter 1 on. Every choice can be undone until the last unit has trained. Chapter 2's western soldiers start closer to the breach, because from further away they walked to a broken gate instead.
- **5** (2026-12-27): chapter 1 leads into chapter 2, "Ladders", in the same castle. Wounds, each half of the gate, opened chests, items, levels and deaths carry over. No evening yet, so nobody heals. Holding L at the title skips to chapter 2.
- **4** (2026-12-27): fixes from a review on the real game. The captain carries a javelin and hits the gate from behind the brigands, so Odo patching alone still wins but loses the gate and the infirmary. Harrod has a javelin that reaches over the gate. A suspended game now opens the game's menu, with Resume Chapter first, and Restart Chapter no longer plays the original story. The title is a picture and now says "Ch.1: The Vanguard". Gunda and Fenn have faces in the unit window. The camera shows the infirmary when it is sacked.
- **3** (2026-12-27): doing nothing no longer wins. Each half of the gate has 36 health instead of 45, so it falls on turn 4 if nobody patches it. Once it is down, the captain rides straight for the throne and stops for nobody. Fixed: an enemy who reached the throne as the very last move of turn 6 did not count, and you won.
- **2** (2026-12-25): Tyler found the castle "boring and way too empty". It now has a throne hall, an infirmary with beds, a storeroom, a smithy, a herb garden and a wrecked barracks, in the game's richer castle tiles plus our own furniture. Gunda gives a hand axe, Fenn a vulnerary, and the storeroom has a javelin. The way into the throne hall is three tiles wide instead of two. The gate tip says when Patch appears.
- **1** (2026-12-24): as designed on paper. The raider starts one step closer, so that he reaches the infirmary on turn 5 as planned.

## What Tyler said

- Version 1 (2026-12-25): "it works and is a good proof of concept". The castle felt boring and empty. It was not clear whether fixing the gate is an action: the tip told them to choose Patch before the command existed.

## Seen in scripted runs of version 7.1, on the real game

The player of the next table, blocking the throne stairs, three runs each: nothing 0 of 3, heal only 0 of 3, gate and wall 3 of 3, a mended lance and a forged sword 3 of 3, both barricades 3 of 3. With the infirmary sacked, so that Mirel has no hours: gate and wall 3 of 3, wall and stairs barricade 2 of 3, whether blocking or spread out.

Still open from the review:

- Topple is strong and a little dull: one unit a side can hold a ladder with no fighting.
- Six or seven enemies wait outside the gate, so much of the crowd is seen and not fought.
- A mage at the foot of a ladder hits whoever stands at its top and cannot be reached.
- The captain's javelin reaches the tile behind the gate, and nothing says so.
- Brigands cannot hurt Harrod once he has trained lances and armor.

## Seen in scripted runs of version 7, on the real game

The same simple player, chapter 2 from the evening. Three runs each way. It never topples a ladder.

| Evening | Won on the stairs | Won spread out |
|---|---|---|
| Nothing | 0 of 3 | not run |
| Heal only | 1 of 3 | 0 of 3 |
| Mirel only: wake Bram and Kesh, heal | 2 of 3 | not run |
| Everyone busy, but nobody healed | 0 of 3 | 0 of 3 |
| Everyone busy: mend gate and wall | 3 of 3 | 3 of 3 |
| Everyone busy: mend a steel lance, forge a sword | 2 of 3 | 3 of 3 |
| Everyone busy: both barricades | 3 of 3 | 3 of 3 |
| Everyone busy: killing edge for Kesh, mend gate | 3 of 3 | 3 of 3 |

Before the two mages were added, standing on the stairs won even after an evening of doing nothing. An enemy below a toppled ladder does not wait there: he walks round to the main gate.

## Seen in scripted runs of version 6, on the real game

A simple scripted player played chapter 2 from the evening (hold L), who either blocked the throne stairs or roamed. Four runs for each split, six without an evening.

| Evening | Won | Units alive at the end |
|---|---|---|
| Nothing | 1 of 6 | |
| Heal only | 4 of 4 | 1 to 2 |
| Heal, mend gate and wall, medicine, tutor Harrod | 4 of 4 | 1 to 3 |
| Heal, mend gate or wall, wake Bram and Kesh, tutor Tamsin | 8 of 8 | 2 to 5 |
| Heal, mend gate and wall, wake Pell and Bram | 4 of 4 | 1 to 6 |
| Heal, wake Wren, Bram and Kesh, tutor Tamsin | 4 of 4 | 4 to 7 |

So waking people looks stronger than repairs. A person who uses the choke points may find otherwise.

## Seen in scripted runs of version 4, on the real game

| Plan | Result |
|---|---|
| Do nothing | Loses every time |
| Odo patches, everyone else stands still | Wins, gate lost, infirmary sacked |
| Three units stand on the throne stairs | Wins, gate lost, infirmary sacked |
| Gaps held, Odo fetches the hand axe and patches | Wins, half the gate lost |
| Odo and Harrod together at the gate | Wins, and saved the gate in 1 run of 4 |

The storeroom javelin is too far away to matter in this chapter.

## Seen in scripted runs of version 1

- A soldier nobody blocks reaches the throne on turn 6, the last possible turn.
- Doing nothing at all for six turns also wins, because enemies stop to fight whoever is near. That may be too easy.
- Without patching, the gate falls on turn 5, as planned. With Odo patching every turn it ends near 25 of 45 on each half.
- Battle animations could not be tested without the real game file.

## Picking it up again

1. Follow "Build it" and "Check it" above. All 22 checks passed on version 7.1.
2. Tyler had played up to version 6. Versions 7 and 7.1 are unplayed, and "Still open from the review" lists what to weigh first.
3. Next in the plan was version 8 in [NEXT.md](../../docs/NEXT.md): chapter 3, the first class changes, stakes and the archer tower. It was never approved.

`tools/check_patch.py` applies a patch and compares it with the build. `testing/play_chapter_two.py` is the scripted player behind the tables above.

**Useful for another hack on Sacred Stones:** `build.py` (adds code, maps, text and units to the game), `tools/make_patch.py` and `tools/check_patch.py`, `testing/harness.c` with the `Game` class in `testing/test_chapter.py`, `tools/art.py` and `tools/make_map.py` (pictures and maps from letters), `src/evening.c` (menus between battles), `src/training.c` (training and skills), and `src/siege.c` (carrying things from one battle to the next).
