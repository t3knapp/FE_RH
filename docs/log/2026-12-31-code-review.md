# 2026-12-31: code review before the 1.1 playtest

A review of the whole repository on `main` after pull request 102, asked for before the playtest. The aim: simple, stable, no bad habits.

## What happened

- All checks pass in both builds, without the community art and with it. The simulator's 403 tests pass.
- A second compiler and its analyzer found nothing wrong in our code.
- Nothing was found that stands in the way of the playtest.
- One weak spot: a damaged suspended run is loaded as if it were whole. Shown in the real game.
- Six habits to change. The clearest: files named after a round of work (`fixes2.c`, `join4.c`).
- No code was changed.

## Where it is

[reviews/code-review-1.1.md](../reviews/code-review-1.1.md), with what was done, the findings and a suggested order.

## What is next

- The join of 1.1 and the playtest can go ahead.
- The fix for the damaged run, with a test, is small and can come before or after.
