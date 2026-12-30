# The Roar

*Working title.* A gladiator arena roguelike, built as a hack of Fire Emblem: The Sacred Stones (GBA).

You are a lesser noble enslaved by an empire. Build a small team of gladiators, win a run of short fights in front of a crowd that decides who lives, and go free if you win the last one. Lose, and start again with more unlocked.

**Status: design.** There is no hack code yet, and there won't be until the design is approved.

## Where to look

- [docs/DESIGN.md](docs/DESIGN.md) - the whole design, and where each part stands
- [docs/SIGNOFF.md](docs/SIGNOFF.md) - what is left to choose, and the first real fight
- [docs/arena/](docs/arena/) - one page per system: the crowd, fights, houses, classes, items, progression
- [docs/PROGRESS.md](docs/PROGRESS.md) - the current state
- [docs/DECISIONS.md](docs/DECISIONS.md) - what was decided, when and why
- [devtools/fightsim/](devtools/fightsim/) - a simulator that plays thousands of fights to test balance. Its reports are in [docs/devtools/](docs/devtools/)

## No game files

This repository holds no ROM, no patch and nothing taken from the game. To play a build you need your own copy of the US version. Never add a game file here.

## How the work is done

[CLAUDE.md](CLAUDE.md) has the rules: design first, then small milestones, each with a plan, tests before code, a review and a pull request.
