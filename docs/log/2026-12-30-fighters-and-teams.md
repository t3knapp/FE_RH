# 2026-12-30: fighters and team types

Piece 4c of [BUILD_PLAN.md](../BUILD_PLAN.md): B55, B56 and B59, the list of 24 fighters, and captains who come back.

## What happened

- **24 fighters** with a name, an origin, a class, two pasts and a quirk. 14 names are new. The list is [FIGHTERS.md](../arena/FIGHTERS.md).
- **Ten team types and scratch teams,** dealt from the run's seed. What each does is under "As built" in [TEAMS.md](../arena/TEAMS.md).
- **Every captain has a name** and one epithet that works. The map shows both.
- **A spared captain can join you, or lead a team again,** and owes you one then.
- **Rivals have a small badge beside their name.** What was there before was left over from another picture.
- The start page and the page of recruits show the quirk.
- `game/tests/bland_team.py` plays every type with a plain team.

**Found by the review, fixed:** a spared archer who came back could lead a scratch team with two more archers. The second of Two Captains had the first one's help text. Blood and traits did nothing for the Mirror's and the beasts' health. And no test played a captain who comes back to the end.

## Good to know

- Who is on a team is never kept. `Road_Muster` works it out again from the seed, so it must give the same answer every time. New dice go at the end, or every road changes.
- A new fighter needs a row in `fighters.toml`, `fighters.txt`, `pasts.c` and `quirks.c`.
- `Spared_Of(person)` says whether someone is a captain you spared. `Fighter_Of(unit)` gives a person's quirk its place to ask.
- The new pasts changed who suits whom in older tests. They choose other people now, or clear the shared pasts first.

## What is next

- 5a locks fighters, classes and pasts. Four fighters come with challenges: Dunmar, Marrek, Ash and Lark.
- 4b's bosses take the big fights. Their stops have no captain's name.
- Tyler's rows are in [QUESTIONS.md](../QUESTIONS.md) under 4c, and the stand-ins in [ART.md](../ART.md).
