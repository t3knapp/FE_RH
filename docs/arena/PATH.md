# Choosing your path

Tyler, 2026-12-28: "Well need a way to choose path I think you need some agency."

## The road map

At the start of each circuit you see its whole map: two rounds of three fights, then the big one. You start anywhere, and each fight leads to two of the next three.

```mermaid
graph TD
  A["Long Reach<br>danger 1, a recruit"] --> D
  A --> E
  B["A scratch team<br>danger 1, consumables"] --> D
  B --> F
  C["Iron Wall, a blood bout<br>danger 3, an elite pack"] --> E
  C --> F
  D["The Killers<br>danger 2, a pack"] --> G
  E["The Pack<br>danger 2, training"] --> G
  F["Casters<br>danger 1, a recruit"] --> G
  G["The Governor's Games<br>The Collector"]
```

Six routes a circuit. Every step is one choice with two halves: **who you fight, and what kind of reward it pays.**

## Between fights

**You don't get to do everything.** After each win you take the reward that road promised, and one rest action: recruit, train or patch up ([BREAK.md](BREAK.md)). Every rest sells basics, and the bigger shop opens before each big fight ([RUN.md](RUN.md)).

That replaces the older stops. The market, smith, surgeon and yard are gone, because the rest actions and the shops do their jobs. Two ideas from that draft are still open, as proposals:

- **The tavern,** where a patron always has a deal, and rumors show the big fight in full.
- **Unmarked stops,** with an event and a choice. Two examples of about twelve: a guard with a grudge (pay 5 coins, or your best weapon goes missing until after the fight), and an old gladiator who teaches someone an epithet's skill and takes a level from them in return.

Where those two sit on the map now that stops are gone is not designed.

## What you know

- **On the map, for every fight:** the arena, the team type, the danger and the prize.
- **For the next round only:** the actual fighters, their weapons, and the crowd's demand.
- **The big fight:** which boss, and the rule they bend, from day one ([BOSSES.md](BOSSES.md)).

## Danger and rewards

**Decided by Tyler, 2026-12-28:** the map shows the *kind* of reward each fight pays, and after a win you keep one of three offers of that kind. The kinds, and how many of each a circuit has, are in [REWARDS.md](REWARDS.md).

| Danger | The fight | What is different about the reward |
|---|---|---|
| 1 | A fair fight | Nothing |
| 2 | One more enemy, or a better captain | Its offers roll one fight later on the tier table |
| 3 | A **blood bout**, also called an elite: a full team type at its nastiest, or a returning champion | An elite pack, the only place a relic can turn up |

Each circuit has exactly one blood bout, on one road. You can always go around it. Purses are the same for every road fight in a circuit ([RUN.md](RUN.md)). The middle row is a proposal to make danger 2 worth taking. It can turn up in the first round too, a blood bout can't. **In a blood bout everyone is 14% stronger** and the captain another 30% on top, also a proposal: a computer player wins it 68% of the time in the first circuit, and all of the others ([CIRCUIT_1_REAL.md](../devtools/CIRCUIT_1_REAL.md)). From the second circuit on it is 6% and 22%, which is won just as often ([WHOLE_RUNS.md](../devtools/WHOLE_RUNS.md)).

## Why this shape

- Six routes is enough to plan around and small enough for a phone screen.
- You see trouble coming two fights ahead, so rewards and path choice feed each other: *"The big fight is the Twins. I want the recruit on the right road, so I skip the pack."*
- Three circuits with fresh maps each run means the roads never repeat.
