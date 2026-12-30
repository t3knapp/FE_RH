# Build plan for version 1

Tyler, 2026-12-30: "You don't need my approval to make a pr, please make em and keep going until you have a complete v1", and on questions: "Go with your gut for now, note them in a doc for me to review at the very end."

So this plan replaces the stops in `CLAUDE.md` section 2 (plan, wait, build) for version 1 only. Everything else in `CLAUDE.md` still holds: tests first, a fresh review of each piece, small scope. Questions go in [QUESTIONS.md](QUESTIONS.md).

**Version 1 is milestones M0 to M6 in [DESIGN.md](DESIGN.md).** Left for later: M7, shoving, new drawings (see below), rivals who use tricks, the tavern and unmarked stops, vows and testimonies, and story.

**Art comes after Tyler's first playtest.** Tyler, 2026-12-30: "We still have art to do as well but after first playtest". Until then every piece uses faces, figures, icons and tiles the original game already has, and lists each stand-in in [ART.md](ART.md).

## The order

Each wave ends with a game Tyler can play. Pieces inside a wave run side by side. A wave starts when the one before it is joined.

| Wave | Piece | Behaviors | Done when |
|---|---|---|---|
| **0. Foundation** | Setup, build, one empty arena | B41, B40 (saving our own numbers) | One command builds the game. A script starts it, walks a fighter around the Colonnade, suspends and resumes. Wrong game files are refused. CI is green |
| **1. The first real fight** (M2) | **1a Fight rules** | B80 to B87, B90 | Each rule is seen in the real game with set dice, and the forecast matches what happens |
| | **1b The crowd** | B6, B7, B9, B11, B88, B89 | The meter shows, every line of the table pays, an encore and a sure critical can be bought, the verdict stops the fight |
| | **1c The floor and the Trapper** | B16, B17, the traps in B91 | Pillars fall where the stripes said, snares and spikes work, rivals can't see them |
| | **1d Rivals who plan** | B79, the rival half of B16 | Rivals set someone up and finish them, and step off a marked tile |
| | **Join 1** | All of M2 | The fight in [SIGNOFF.md](SIGNOFF.md), start to finish, on the phone |
| **2. One circuit** (M3) | **2a Run and road** | B1 to B5, B11, B40, B54, B67, B68 | The same seed gives the same map, and every bout matches what the map showed |
| | **2b Rests, rewards and shop** | B10, B26, B28 to B30, B50, B53, B70, B98 | Three bouts in a row with money, wounds and recruits that add up |
| | **2c Loot, captains, the Collector** | B8, B12, B18, B19, B73, B74 | Weapons land, can be taken and are counted right. The Trophy Hall plays through |
| | **Join 2** | All of M3 | A whole circuit, from a new run to the first boss |
| **3. Builds** (M4) | **3a Levels and the 28 classes** | B20 to B24, B57, B58, B60, B69 | Every class power has a test, every promotion path can be taken |
| | **3b Tricks and troubles** | B51, the rest of B91, B92, B93 | Enchanter, Hexer and coming undone, whatever caused the trouble |
| | **3c Weapons, packs and relics** | B96, B97 | Every item can be won, used and worn out. Tier odds match the table |
| | **3d Consumables and charms** | B49, B99 | Every one works, once, and is gone or stays as it should |
| | **3e Pasts, Chants, epithets, mastery** | B25, B94, B95 | Each one changes the fight as its page says, alone and beside its neighbors |
| | **Join 3** | All of M4 | A circuit with a build that clicks |
| **4. A whole run** (M5) | **4a Four more arenas** | B16, B17 | Each floor acts as striped, and rivals cope with it |
| | **4b Four more bosses and their stages** | B75 to B78 | Each bent rule and each stage plays through |
| | **4c Fighters, team types, scratch teams** | B55, B56, B59 | 24 fighters, ten types with the two trickster teams made of plain casters, no two the same |
| | **4d Standard Bearer and Beastmaster** | B62 to B66 | A won circuit with each |
| | **4e Crowdpleaser** | B100 | The bar is the team's life in every place health is used |
| | **Join 4** | B33, B61, all of M5 | Nine bouts to freedom, with every house |
| **5. Between runs** (M6) | **5a Unlocks and challenges** | B36 to B38, B42, B71, B72 | Unlocks outlive a loss, a power cut and a new version |
| | **5b The hall and champions** | B39, B43 to B45, B78 | A winning fighter comes back as a rival with the laurel |
| | **5c Patrons and quarters** | B46 to B48 | Each deal pays or bites, never both |
| | **Join 5** | All of version 1 | Two runs in a row on one save, and the walkthrough for Tyler |

## How each piece is tested

1. **Scripted tests in the real game.** The game runs in the mGBA emulator without a window. Tests press buttons and read memory. Each names its B-number. Dice are set by the test, never the rules.
2. **Pictures.** Every piece saves screenshots of each new screen, menu, icon and floor change, at the moments that matter, and looks at every one. Look for: wrong colors, leftover tiles, text over the edge of its box, flicker between two frames in a row, icons in front of menus, and battle animations on as well as off.
3. **CI without the game file:** lint, formatting, type check, table checks, and compiling all C code. The real-game tests run where the game file is, and each PR says when they last ran.

**Test points.** Each join thread, before it opens its PR:

- runs every test, then plays the wave by script with battle animations on and takes a picture every few seconds
- suspends and resumes in the middle of a turn, and loses on purpose
- checks that the patch applied to a clean game gives the same file as the build
- plays 20 fights with random buttons, to look for freezes
- puts the patch in the project files

**Then Fable tests** after joins 1, 2, 3, 4 and 5, in a fresh thread. It gets the patch and the design pages, not our notes on what was built. It plays by hand through the emulator and writes down bugs, odd looks, unclear text and dull spots. The next wave's join thread fixes bugs it finds. After join 5, a last thread fixes what is left, and Fable checks those fixes.

## Threads

- **One thread per piece.** The coordinator opens and closes them. The lead (this plan's thread) writes the briefs and says when a wave can start.
- **A thread is done** when its PR is open, CI is green, the review found no blocker, and its questions, stand-in art and log are written. Then it closes. PRs merge at the end, so waiting for a merge doesn't keep a thread open.
- **At most five at once.**

**What keeps them apart.** Each piece owns its own files, named after it, and `build.py` picks them up by name:

| File | Holds |
|---|---|
| `game/src/<piece>.c` | Its code |
| `game/hooks/<piece>.txt` | Where it plugs into the game, and which of our moments it listens to |
| `game/text/<piece>.txt` | Its words |
| `game/tables/<piece>.toml` | Its numbers |
| `game/tests/test_<piece>.py` | Its tests |

[game/README.md](../game/README.md) says how the files work. What to install is in the private project files, in `arena/build-steps/`.

Shared files (`game/build.py`, `game/src/roar.h`, `game/tests/game.py`) belong to the foundation. A piece that needs a change there keeps it small and says so in its PR. The join thread sorts out clashes.

### How the pieces of a fight talk

The four pieces of wave 1 run side by side, so what they tell each other is fixed first, in [game/src/fight.h](../game/src/fight.h) and `game/hooks/fight.txt`.

- **1a owns the exchange:** every sum, every strike and the turn's start and end. It tells the others through moments. It puts those calls in and pushes them before its rules are finished, because 1b, 1c and 1d merge its branch as soon as they are there.
- **1b owns the roar,** the encore, the sure critical and the verdict. **1c owns traps and the floor. 1d owns what rivals choose.**
- Rivals weigh their attacks with the game's own practice battle, which goes through the same sums as the forecast. So 1d never copies a rule.
- Until 1a's calls are there, start with what doesn't need them: the meter (1b), pillars and stripes (1c), stepping off marked tiles (1d).

## Branches and PRs

- **Nothing is rebased, force-pushed or deleted.** Tyler's rules on the repository forbid it. Branches move forward by merging.
- **Every PR goes into `main`.** Pieces of a wave start from the last join (wave 1 from the foundation). The join thread merges its wave's pieces into its own branch and adds fixes there.
- **Tyler merges at the very end, in the order below, with "Create a merge commit".** Until earlier ones are merged, a PR also shows their changes, so each PR links to a comparison with only its own.

1. The foundation. The design (PR 42) and the readme (PR 44) are merged already
2. Wave 1's pieces in any order, then join 1
3. The same for waves 2 to 5, then the last fixes

**For the walkthrough,** each PR says in plain words what it adds, what to read, and what can be skipped.

## Never in the repository

The game file, patches, built games, screenshots, and anything taken from the game's art, music or text. The only exception is the two screenshots in the main readme, which Tyler asked for. Patches and pictures go in the project files. Every thread checks `git status` and the size of its changes before each commit.
