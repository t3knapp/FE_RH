# 2026-12-30: pasts, Chants, epithets and practice (piece 3e)

## What happened

- Built B25, B94 and B95, weapon practice, and the page to read deeds and Chants (the deeds half of B24). The branch holds piece 3b, tricks and troubles, so that merges first.
- Two new screens at the start of a run: who your noble was, and a first Chant.
- "Team" is a new line in the map's menu, and in the shop. "Chant" is there once you own one of the four that you call for. With nine lines the menu starts at the top of the screen.
- A hit that carries on, a lance that joins in and a Priest's healing all go through 3b's queue, so they are shown one after the other once the exchange is over.
- `random_fights.py` gives every second team pasts, names, practice and Chants by chance. `random_circuits.py` does it for every third run, and counts which names are earned.

## Tests that changed

- `test_run.py`, `test_join2.py`, `test_rest.py`: they walk through the start of a run, which has two more screens now.
- `test_trouble.py`: the test of coming undone puts out the pasts first. Moth and Wick are both Performers, so the crowd paid one more there.
- Two of this piece's own tests expected something wrong. A lance hits the second rival for the full plain damage. And the crowd really does save someone at 4 roar if they own Scars, because Scars had just paid the fifth.

- `random_circuits.py`: three Scholars learn more, so a fighter can gain two levels at once. The script asks the game how many are due.

## The review

It found five things that had to be fixed: the box with a new name covered the Collector's menu, two boxes could open at once, a lance that joins in could land a critical, two deeds showed no progress, and six rules had no real test. All are fixed, each with a test, and a second look confirmed it. The smaller notes are in the pull request.

## What is next

- **Join 3:** whoever holds Vidofnir counts as two people for their pasts. A listener for the moment `past_counts` that asks `Relic_CountsTwice` does it. And `KnockLoose` in `pasts.c` can give way to `Weapon_KnockLoose` from 3c.
- **3a:** `Deeds_Open` in `deeds.h` opens a fighter's page of deeds from any other page.
- Watch how often names come. See QUESTIONS.md.
