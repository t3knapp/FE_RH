# The Colosseum

*Working title.* A gladiator roguelike, made as a romhack of Fire Emblem: The Sacred Stones (GBA).

You are a lesser noble enslaved by an empire, and the only way out is through the arena. Build a small team of gladiators and fight nine short bouts in front of a crowd that decides who lives. Between bouts you choose your road, your gear and what your fighters become, and every third bout is against a boss who bends the rules. Win the last one and you go free. Lose, and start again with more unlocked.

| ![A captain kneels between two burning lanes, and a menu asks whether to finish or spare them](docs/pictures/captain-kneels.png) | ![A map of the road ahead, with three first fights to choose from and a boss at the end](docs/pictures/road.png) |
|:---:|:---:|
| *The captain is beaten. Finish them, or spare them?* | *Pick your road by its arena, its rivals and its reward.* |

> **Version 1 is out.** A whole run can be played from the first bout to freedom, with four noble houses, 28 classes and five bosses. It is being playtested now. The art is still stand-ins from the original game, and new art comes next. The name and the balance can still change too.

## What makes it different

- **The crowd is a third player.** Bold play makes it roar and waiting makes it go quiet. Spend the roar on an extra move or a sure critical, or save it, because it takes a loud crowd to spare your fallen.
- **Four noble houses.** Fight almost alone, lead from the middle, feed beasts the gear you win, or live off the roar itself.
- **Weak recruits grow into monsters.** You steer them through 28 classes, scarce weapons and the pasts they share.
- **Nine bouts to freedom.** Three or four fighters on an arena that fits one screen, and a new road every run.

It keeps the parts of Fire Emblem that make a turn tense: the weapon triangle, speed and critical hits.

![Top-down sketches of ten small arenas, with pits, fire lanes, bridges, flooding floors and moving walls](docs/arena/arenas.png)

*Early arena sketches. Not every arena or rule in them is in version 1.*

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

## A fan project

This is an unofficial, free, personal fan project. It is not affiliated with or endorsed by Nintendo or Intelligent Systems, who own Fire Emblem and its art. There are no game files here, no ROM and no patch, so please don't add any. The two screenshots above are the only pictures of the game.

## Credits

- [The Sacred Stones decompilation](https://github.com/FireEmblemUniverse/fireemblem8u) by the Fire Emblem Universe community, which the code is written against
- [agbcc](https://github.com/pret/agbcc) by pret, the compiler
- [mGBA](https://mgba.io), which plays the game in our automatic tests

**Made with AI.** Tyler directs the design and plays it. The code, the design pages and the texts were written with [Claude Code](https://claude.com/claude-code), using two models: Claude Opus 5.6 for most of the design and all of the building and fixes, and Claude Fable 5.2 for the playtests and some early balance work. The working rules are in [CLAUDE.md](CLAUDE.md): design first, then small milestones, each with tests before code and a review.
