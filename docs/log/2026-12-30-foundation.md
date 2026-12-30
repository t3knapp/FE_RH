# 2026-12-30: the foundation of the hack

Wave 0 of [BUILD_PLAN.md](../BUILD_PLAN.md), which is milestones M0 and M1.

## What happened

- `game/build.py` turns a clean US copy into the hack and its patch, and refuses anything else.
- The Colonnade is on screen. Pressing Start goes straight to it, with the noble, Orsa, Kesh and Wick against a captain and four rivals. They fight by the original game's rules for now.
- A fight switched off at any point goes on where it was, with our own numbers.
- Tests play the real game without a window, a third of a second to start each. GitHub runs what works without the game file.

## What is next

- Wave 1: fight rules, the crowd, the floor and the Trapper, rivals who plan. Side by side, then joined.
- Tyler, whenever it suits: run `pre-commit install` on each computer, and make the CI checks required on `main`.
