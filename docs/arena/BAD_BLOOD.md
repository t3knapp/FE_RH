# Bad Blood

**Shelved by Tyler, 2026-12-29.** After playing it: "Hmm poison seems strong", then "idk if we keep it. Shelve the idea". The rest of the set lives on as [Low Blows](LOW_BLOWS.md). This page keeps the poison rules and what the tests found, in case it comes back.

The version Tyler played is still there: [Bad Blood](https://claude.ai/artifact/M6qP8bkp3oEjvdRF897vfV).

**If it comes back, start weaker.** In the mockup the poisoned weapons gave up nothing, though the rule below says they should hit 2 softer. Ideas not finished testing: only a *teammate's* hit sets it off, or a double strike poisons once.

| Part | Where it stands |
|---|---|
| Triangle, speed, special weapons, base criticals | Decided by Tyler |
| Traps, enchanted weapons, curses, three troubles | "Yeah dirty tricks sounds good" |
| Poison and damage over time as builds | Tyler asked for it, played it and shelved it |
| Off balance | "Keep off balance for now, we will try it out" |
| Encore and sure criticals for roar | Proposed, no answer yet |
| Shoving | Left out of this set. Tyler hasn't decided |

## The rules in one place

1. **Your whole team moves, then theirs.** Teams start close.
2. **Attack minus defense,** down to 0. A bad roll is a graze for half. Four or more faster strikes twice.
3. **Everyone hits back once a turn.** Brace halves the next hit and keeps your balance.
4. **Criticals** deal double. The chance is skill plus class, up to 75%.
5. **Off balance:** a solid hit with the winning weapon, or on someone caught between two enemies. They can't hit back, and the next blow is 30 points likelier to be a critical, or certain for 3 roar. It ends when they are hit or move. It works on you too.
6. **Tricks:** the Trapper sets a trap and can still attack. The Enchanter and the Hexer do a trick **or** attack, as in the [class library](classes/classes.md).
7. **Troubles:** held, burning, frozen, shocked, cracked, blinded, lured, **poisoned.** The third different one undoes them: 14 damage and all their poison at once. Then they start clean.
8. **Encore:** once a turn, needs 4 roar and costs 3.

**Roar:** +1 for a critical, a sprung trap or downing someone, +2 for undoing someone. Each turn -1, and -1 more if nobody attacked.

## Poison

**A number on the rival.** Three things happen to it:

- **Every hit from a poisoned weapon adds to it.** 2 at level 1, 3 at level 3, 4 at level 6, 5 at level 9. A graze counts, and so does a hit that armor stops completely.
- **When the rivals' turn starts, they lose that much health and it halves,** rounded down. Armor and resistance don't help.
- **Any hit on your own turn makes it bite at once,** then it halves. A critical, or being undone, makes *all* of it bite: 6 poison is 6, 3 and 1, so 10.

Hitting back never sets it off. The poison is on the rival before the new hit adds more, so the first poisoned hit only plants it.

**The price:** poisoned weapons hit 2 softer than plain ones. They are swords, axes, lances and bows already in Sacred Stones (Poison Sword, Toxin Lance, Poison Axe, Poison Bow), so they keep their place in the triangle.

**Burning is the quick one.** A flat amount for two turns, never adding up. 5 from an enchanted weapon. A Mage's own burn is 2 for one turn and doesn't count as a trouble. Fire starts strong and stays the same, poison starts weak and grows. Fire's 5, spikes' 9 and undoing's 14 still need to grow with the fighter, which was already open.

**On your fighters** the same rules apply once rivals carry poison. Antitoxin, or any healing, clears it. The mockup's rivals don't use it.

## Running away must lose

Four things make it a bad plan: poison halves, hits set it off early, a turn without an attack costs 2 roar, and **a rival who falls to poison or fire earns no roar if nobody attacked that turn.**

Win rates over 100 fights each, up to 10 points of error, four fighters with poisoned weapons, rivals tuned for average teams. Tested with somewhat stronger poison (3, 4, 6 and 8), which should favor running:

| Plan | Level 1 | Level 3 | Level 6 | Level 9 |
|---|---|---|---|---|
| **Keep attacking** | **73%** | **75%** | **72%** | **76%** |
| Poison everyone, then run until it fades | 70% | 64% | 60% | 72% |
| Attack one turn, run the next | 46% | 57% | 50% | 62% |

Attacking also ends with clearly more roar (2.1 to 2.8, against 0.9 to 1.7) and in 3 to 4 turns, not 5 to 6. At most levels the win rate alone doesn't clearly separate the first two plans. The roar and the length do.

**The halving matters most.** At level 6, before hits set poison off, four runs were compared:

| How poison fades | Attack | Run whenever anyone is poisoned |
|---|---|---|
| **Halves** | 53% | **21%** |
| Drops by 1 a turn | 70% | 53% |
| Never fades | 76% | 68% |

Archers were the main worry, because they can shoot and back off. In the same early version, with poisoned bows they won 71% attacking and 41% running at level 3, and 96% against 51% at level 9.

## Is it a real build?

Won with no, some and all fighters holding poison, at the working numbers above for four and the stronger ones for one and two:

| Holding poison | Level 1 | Level 3 | Level 6 | Level 9 |
|---|---|---|---|---|
| Nobody | 39% | 25% | 20% | 27% |
| One | 39% | 44% | 27% | 35% |
| Two | 50% | 56% | 49% | 57% |
| Four, working numbers | 53% | 62% | 55% | 59% |

- **One is a taste, two is a build.** Hits from anyone set it off, so plain fighters help too.
- **It may still be too strong.** Four holders gain 14 to 37 points. A real run won't often hand you four such weapons, and they wear out. If it is too much, lower the amount before touching the rest.
- **It mixes with tricksters.** Two poisoned weapons beside a Hexer and an Enchanter raised how often rivals come undone from 0.2 to 1.0 a fight at level 1, and wins from 71% to 84% (stronger numbers).

## What it feeds and feeds on

| | How they mesh |
|---|---|
| **Off balance** | It raises the critical chance, and a critical makes all the poison bite. Poison, unbalance, finish |
| **Three troubles** | Poison is one that plain fighters can add. A poisoned blade with fire on it is two in one hit |
| **The crowd** | 3 roar buys the critical that sets everything off. Downing someone that way is on your turn, so it pays |
| **Speed** | Two strikes plant twice, and the second sets off the first |

**Classes that want it.** No new class is needed.

| Class | Why |
|---|---|
| Swordmaster, Blade | Criticals set off everything |
| Assassin | A rival who falls to poison your hit set off counts as downed, so the Assassin goes again |
| Warrior | As a legend, poisons everyone around them |
| Ranger | Hits harder on someone a teammate already struck |
| Trapper, Rogue | Fast, with swords, and a snare is a trouble |
| Sniper | Safe shots, so the one to watch for running |

**Past Lives.** No new past needed either.

| Past | With poison |
|---|---|
| Soldier | Three of them strike along with a teammate, so every lance sets the poison off or adds more |
| Duelist | +20 critical chance with swords |
| Sailor | Leftover damage carries on, but the poison doesn't |
| Thief | Picks up a poisoned weapon nobody else in the team could use |

**The Beastmaster.** The Venomous form in [HOUSES.md](HOUSES.md) has its own simpler poison, 3 damage for two turns. If this version returns, its legend must change: poison that lasts until the fight ends is the version where running away worked (68%).

## Not known yet

- Whether it is fun. The simulator can't say.
- Poison on your own team, bosses with a lot of health, and healing rivals.
- **Orsa's team without poison loses most fights** in the mockup when a simple computer plays it (33%, against 83 to 100% for the teams with poison). Try both. If tricks alone feel weak, that is worth knowing.

## How hard to build

Judged from general knowledge of the game, not checked in its source. Sacred Stones already has poison, 1 to 3 damage a turn, but keeps only one condition per unit. The number on each rival needs the same extra storage as the other troubles, so **medium,** and mostly shared with work Dirty Tricks needs anyway.

The test scripts are in the project files under `arena/sims/bad-blood`. The simulator in `devtools/fightsim` doesn't have poison yet.
