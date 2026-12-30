# The Roar

*Working title.* A gladiator roguelike, being designed as a hack of Fire Emblem: The Sacred Stones (GBA).

You are a lesser noble enslaved by an empire. Build a small team of gladiators and win a run of short fights in front of a crowd that decides who lives. Win the last fight and you go free. Lose, and start again with more unlocked.

> **Status: being built.** The first real fight can be played, from your own copy of the original game ([how](game/README.md)). Everything around it is still design, plus a simulator for testing its balance.

## What makes it different

- **The crowd is a third player.** Bold play makes it roar and waiting makes it go quiet. You can spend the roar on an extra move or a sure critical, or save it, because it takes a loud crowd to spare your fallen.
- **Short fights, small teams.** Three or four fighters on an arena that fits one screen. Your whole team moves, then theirs.
- **Weak recruits grow into monsters.** You steer them through class choices, scarce weapons and the pasts they share.
- **Every run is a new road.** You pick the next fight by its arena, its rivals and its reward, and a rule-bending boss waits at the end of each stretch.

It keeps the parts of Fire Emblem that make a turn tense: the weapon triangle, speed and critical hits. All of this can still change.

![Top-down sketches of ten small arenas, with pits, fire lanes, bridges, flooding floors and moving walls](docs/arena/arenas.png)

*Early arena sketches. Some rules in the key, such as shoving, may not make the first version.*

## Where to look

| | |
|---|---|
| [Design](docs/DESIGN.md) | The whole game, and where each part stands |
| [Arena pages](docs/arena/) | One page per system: the crowd, fights, houses, classes, items, bosses |
| [Progress](docs/PROGRESS.md) | What is done and what comes next |
| [Decisions](docs/DECISIONS.md) | What was decided, when and why |
| [Fight simulator](devtools/fightsim/) | Plays thousands of fights to test balance, with [reports](docs/devtools/) |
| [Sacred Stones library](docs/library/) | Stats and rules of the original game, for reference |

## Try the simulator

It needs Python 3.11 or newer and nothing else.

```
cd devtools/fightsim
python3 encore.py
```

This plays 5,000 random fights under a few versions of one rule and compares them. The [simulator's readme](devtools/fightsim/README.md) lists everything else it can do.

## No game files

There is no ROM, patch or game art here, so please don't add any. Once there is a build, playing it will take your own copy of the US version.

This is a personal fan project, not connected to or endorsed by Nintendo or Intelligent Systems.

## How it is made

The design and code are made with [Claude Code](https://claude.com/claude-code), an AI coding tool. The working rules are in [CLAUDE.md](CLAUDE.md): design first, then small milestones, each with a plan, tests before code, and a review.
