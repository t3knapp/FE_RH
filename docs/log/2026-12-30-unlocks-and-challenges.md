# 2026-12-30: unlocks and challenges

Piece 5a of [BUILD_PLAN.md](../BUILD_PLAN.md): B36, B37, B38, B42, B71 and B72. The rules are in [PROGRESSION.md](../arena/PROGRESSION.md).

## What happened

- **A record that outlives every run** is saved in two copies, so switching off while saving never empties it. Old saves are read too.
- **The unlock bar** counts bouts won and runs ended, and opens the steps of the design in order.
- **17 challenges** open relics, Chants, beasts, legends and four fighters.
- **Locks** on houses, classes, pasts, packs, relics, consumables, Chants, beasts and fighters. What you open can turn up in the same run, except houses and the noble's past.
- **Three pages:** what has just opened, what comes next at the end of a run, and a list of everything with your progress.
- **Join 4 is merged in:** the Crowdpleaser is step 9 of the bar, and at the end of a run the unlocks follow the page about what became of everyone.

- **The reviewer found five rare cases,** all fixed: some lost runs earned nothing, and two challenges opened though they weren't done.

## Good to know

- `Trials_BoutEnds` has to run before `Bar_BoutEnds`. After that one, nobody can tell that the Crowdpleaser lost.
- **For 5c:** `Trials_BoutEnds` takes everyone of the team who isn't on the sand for fallen. Once a fifth person can sit out a bout, it must only look at those who fight, or Shields Up never opens.
- Something locked is one row in `gLocks` in `game/src/unlocks.c`. The lists and the news read the same table.
- A fighter needs no row. They come once both of their pasts and the class they start as are open.
- `Unlock_IsFirstRun` says whether this is the player's very first run.
- Tests begin with everything open. `Game.record` in `game/tests/game.py` starts one with a record of your own, made in `game/tests/saving.py`.
- What a row of a page says must be quick to work out. When rolling gear asked about every single item, pages became so slow that presses were lost.
- The battle pictures hide whoever is attacking. So count people on the sand by their health, never by whether they are hidden.
- `random_circuits.py` starts three of every four circuits with some things still locked.

## What is next

- 5b adds the hall. Its fields go at the end of `struct Record`.
- 5c adds patrons and quarters after that.
- Whether the bar fills at a good pace is not known. The design's numbers come from arithmetic, not from play.
- Tyler's rows are in [QUESTIONS.md](../QUESTIONS.md) and [ART.md](../ART.md) under 5a.
