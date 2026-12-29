# Choosing your path

Tyler, 2026-12-28: "Well need a way to choose path I think you need some agency."

## The road map

At the start of each circuit you see its whole map: two rounds of three fights, then the big one. You start anywhere, and each fight leads to two of the next three.

```mermaid
graph TD
  A["Market, then Long Reach<br>danger 1, coins"] --> D
  A --> E
  B["Smith, then a scratch team<br>danger 1, coins"] --> D
  B --> F
  C["Yard, then Iron Wall<br>danger 3, a charm"] --> E
  C --> F
  D["Surgeon, then Killers<br>danger 2, a weapon"] --> G
  E["Tavern, then the Pack<br>danger 2, coins"] --> G
  F["Market, then Casters<br>danger 1, a fighter"] --> G
  G["The Governor's Games<br>Varr school"]
```

Six routes a circuit. Every step is one choice with two halves: **where you stop, and who you fight after.**

## Stops

You don't get to do everything any more. You get the stop on the road you took. That is the agency: a road with an easy fight may have no surgeon on it.

**Older draft.** Rests now cover the surgeon, the yard and hiring ([BREAK.md](BREAK.md)), and one shop before each big fight covers the market and the smith ([RUN.md](RUN.md)). That leaves the tavern and unmarked stops.

| Stop | What you can do there |
|---|---|
| **Market** | Buy fighters, weapons, items |
| **Smith** | Mend anything at half price. Temper one weapon |
| **Surgeon** | Heal fully, clear wounds |
| **Yard** | One lesson: an extra mark for one fighter |
| **Tavern** | A patron's deal, always. Rumors: see the big fight in full |
| **Unmarked** | An event with a choice. Could be good, could cost you |

**Wherever you are, free:** each fighter trains, everyone recovers a third of their health, and you can mend at full price. You also get one rest action: recruit, train or patch up ([draft](BREAK.md)). It would replace the yard, the surgeon and hiring here.

**At every rest** you can buy a vulnerary or a basic weapon. **Before each big fight** there is always a bigger shop for gear and mending ([RUN.md](RUN.md)).

## What you know

- **On the map, for every fight:** the arena, the team type, the danger and the prize.
- **For the next round only:** the actual fighters, their weapons, and the crowd's demand.
- **The big fight:** which school, from day one. The rest you learn at the tavern or on the day.

## Danger and prizes

**Decided by Tyler, 2026-12-28:** the map shows the *kind* of reward each fight pays (a recruit, gear or training), and after a win you keep one of three offers of that kind. See [BREAK.md](BREAK.md). The prizes and purses below, and the marks at the Yard and the old gladiator, are the older draft. [REWARDS.md](REWARDS.md) has the newer one.

| Danger | The fight | The prize |
|---|---|---|
| 1 | A fair fight | Normal purse |
| 2 | One more enemy, or a better captain | Purse and a half, a weapon, or a fighter |
| 3 | A **blood bout**: a full team type at its nastiest, or a returning champion | A charm and a double purse |

Each circuit has exactly one blood bout, on one road. You can always go around it.

## Unmarked stops

Two examples of about twelve:

- **A guard with a grudge.** Pay 5 coins, or your best weapon goes missing until after the fight.
- **An old gladiator** offers to teach an epithet's skill to someone. In return they take that fighter's last two marks.

## Why this shape

- Six routes is enough to plan around and small enough for a phone screen.
- You see trouble coming two fights ahead, so training and path choice feed each other: *"The big fight is Varr, all armor. I want the mage recruit on the right road, so I skip the smith."*
- Three circuits with fresh maps each run means the roads never repeat.
