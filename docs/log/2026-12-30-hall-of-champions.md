# The hall of champions (piece 5b)

**What happened**

- Fighters on a winning team enter the hall, never the noble. It keeps twelve. The record grew by 240 bytes.
- In some runs one of them leads a blood bout, with their name, face, class and epithets. The laurel is on the road map, on the sand and on their name card.
- The Old Champion is now a real fighter of yours: the best of the last team that won. Beaten, they retire.
- New: `game/src/hall.c` (the rules and the laurel), `game/src/hall_page.c` (the pages), `game/tests/test_hall.py`.
- `random_circuits.py` now gives half of its runs a full hall, picked by chance.

**Measured in the real game**

- The same blood bouts, once with an ordinary captain and once with someone from the hall. 24 of each, bout 2, with the test team of `bland_team.py` made stronger (2.5 times the health, 7 more attack), so that it wins about half.
- Ordinary captain: 14 of 24 won. Someone from the hall: 8 of 24.
- In bouts 5 and 8 that team lost all of them, both ways. So nothing is known about the later circuits.
- Balanced would be: harder than an ordinary blood bout, but still won often enough to be tempting.

**What is next**

- Patrons and quarters (5c) add their part of the record after the hall.
