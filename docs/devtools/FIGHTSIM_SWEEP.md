# Fight simulator sweep, 2026-12-28

A read of everything in `devtools/fightsim` as of PR 4 (commit 6166dd0, which includes PR 3), plus probes: 9,920 random fights with rule checks switched on, odd command line inputs, and reruns of stored numbers. All 86 tests pass. Nothing found overturns a balance result already reported, but two findings shift numbers and are marked **changes numbers**.

Each item says what goes wrong and what to do. "Fix" items are for the fix pass. "Tyler" items are rule questions, not bugs.

## A. Results that are wrong or can mislead

1. **Pairs of pasts can measure nothing. Changes numbers.** In `pasts.py A+B`, the two teammates who share B get A's weapon with `--same`, or a random one without. Soldier, Sailor and Duelist only work with their own weapon. Measured over 300 teams: `Soldier+Duelist --same` gives the Duelist pair a sword 0 times, and without `--same` both hold one 4 times in 300. So the second past shows as worth nothing, and "do they add up" reads as no. Pairs whose second past is Thief, Brawler or Priest are fine. *Fix: arm the pair with the second past's weapon, and refuse a pair that cannot be armed.*
2. **The rival toughness numbers no longer match the code. Changes numbers.** `EVEN` in `warlord.py` is typed in as 0.66, 1.05, 1.2, 1.04. Running `--even-out` today gives 0.65, 1.03, 1.2, 1.07. The search itself is rough: 120 fights a step is about 7 points of error around the 80% target. Every Warlord and Past Lives table sits on these. *Fix: search with more fights, store the result with how it was made, and test that the stored numbers still hit the target.*
3. **Fights that never end are counted as losses, silently.** In Dirty Tricks, 6 of 40 fights with three plain fighters ran out the clock, and 2 of 40 with the full trickster team. That makes weak teams look worse than they are, by different amounts per team. The main engine has the same rule, though none of 9,920 fights hit it. *Fix: count them in a column of their own in every table.*
4. **Tables with no margin of error.** `warlord.py` prints win rates from 100 to 200 fights (7 to 10 points of error) and `tricks.py` from 40 (about 15 points), with no margin shown and no paired difference, though the fights are paired. "The buffer is weakest" and "solo is best in bout 1" were read off these. *Fix: print margins and paired differences as `encore.py` does.*
5. **Nothing notices when a code change moves the balance numbers.** PR 3's rounding of move scores changed which moves get picked, and the Past Lives numbers were not rerun after it. *Fix: a stored-results test: a small fixed run of each tool whose numbers are saved, so any change to them fails until someone updates the file and says so.*
6. **`saved` is overcounted when a Priest gets back up.** The fighter counts as saved and is also standing. No table prints it today. *Fix.*

## B. Crashes and traps

7. `encore.py 1`, `encore.py 0` and `pasts.py Soldier 1` crash with a Python error. So does an unknown past such as `pasts.py Scholar`, which the design names. *Fix: plain error messages.*
8. An `Encore` that costs more than it needs (cost 5, need 3) drives the roar to minus 2. Nothing keeps roar at 0 or above in one place. *Fix.*
9. `pasts.py --behind --sizes 1` weakens a rival instead of a teammate, because it assumes the second unit is yours. *Fix.*
10. A rule that stores state on itself instead of on the fight will be corrupted by the planner, which plays on copies. Only a comment warns of it. *Fix: a test helper that any new rule can be run through.*

## C. Safety net that is missing

11. **Tests only run when someone remembers.** No CI. *Fix: a GitHub check that runs the tests on every pull request, with node present so the mockup comparison cannot be skipped.* This needs no new dependency. A linter (ruff) would be one, so it waits for Tyler's yes.
12. **Rule checks during random fights.** My probe checked, after every action: roar in range, nobody sharing a tile or standing in a pillar, nobody dead acting or being hit. All held, bar item 6. *Fix: keep it as a test, so each new rule gets it for free.*
13. **Repeatability.** Results are identical under three different hash seeds and with Windows-style process start. Verified by hand today. *Fix: keep as a test.*
14. Not tested at all: the command lines and printing, and the players' judgment (hand-picked weights).
15. `README.md` and the code cite `docs/arena/COMBAT.md`, which is in neither pull request nor on main. It lives on the combat design branch.

## D. Rule questions for Tyler, not bugs

16. A disarmed rival loses 4 attack but keeps their weapon's reach and its place in the triangle. A disarmed archer still shoots from two tiles.
17. A Priest who gets back up can hit back in the same exchange (1 of 18 times it came up).
18. The sure crit is always bought when affordable, even when it drops the roar below the line that saves your fallen.
19. Someone who strikes twice can finish a rival they unbalanced with their own first blow.

## Left alone on purpose

The Dirty Tricks rules themselves, which are a port checked against the playable copy. The two engines being separate. Speed.
