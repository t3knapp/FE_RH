# Bad Footing: five arenas

**Tyler, 2026-12-29: "Dude those levels are sick. I want more."** The numbers are still proposals. [Play it](https://claude.ai/artifact/Y2NwQhQE6zkE67PCXd1nNG). Tyler, 2026-12-29: "Pocket sand is alright, maps will need to be a bit cooler as we go on, that is super open." Read as: too little on the map to fight around.

The fight is [Pocket Sand](POCKET_SAND.md) on a slightly bigger board, 9 by 8 tiles. Real arenas are 15 by 10, so the layouts would be stretched. None of these need shoving.

| When | Arena | What it does | What it asks |
|---|---|---|---|
| Circuit 1 | **The Colonnade** | Push a cracked pillar over: 12 damage to anyone under it (half as much again in circuit 2, and double in circuit 3, like the fire and the bite), and it knocks over the next one | Where do they have to walk? |
| Circuit 1 | **Fire Lanes** | Two sets of lanes take turns burning, for 8 | Can you hold them in the wrong lane? |
| Circuit 2 | **The Cistern** | The low ground floods for two turns, then drains for two. In water: slow, 3 more from hits, no burning, and sparks hit everyone | Do you wait, or wade in? |
| Circuit 2 | **The Lion's Chain** | Each turn the lion bites the weakest in its reach, on either side, for 12. Two winches change the reach | Who is weakest right now? |
| Circuit 3 | **The Sinking Floor** | The outer ring falls after turn 2, the next after 3, the next after 5. Anyone on it is gone | Can you pin someone on the edge? |

**In the game (2026-12-30):** all five are built, on 15 by 10 tiles. The maps are in `game/arenas/`, the numbers in `game/tables/floor.toml` and `moving.toml`. What was chosen on the way is in [QUESTIONS.md](../QUESTIONS.md) under 1c and 4a.

## Rules for all five

- **The floor acts once a turn, after the rivals.** Striped tiles show it a whole turn ahead.
- **Rivals see it too.** They never stay on a ring about to fall if they can leave it, and they avoid the rest unless it's the only way to hit you. Held or frozen, they can't step out. That is where snares and frost shine.
- **A rival the floor finishes pays roar like a trap:** only if you attacked that turn. Your own fallen live at 5 roar.
- **Rubble** is slow to cross and takes 3 off every hit for whoever stands on it.

## The tension to watch

**Tyler said "meh" to "an arena that does the killing"** on 2026-12-28. These are meant to help you do the killing. In tests the floor did 0 to 26 of the damage a rival team takes, and that team has 136 health. If one still feels like the arena wins the fight, cut it.

## Fairness

| Arena | Orsa, Kesh, Wick | Kesh, Sen, Vey | Floor's damage a fight, to you / to them |
|---|---|---|---|
| Bare sand (control) | 89% | 82% | 0 / 0 |
| Colonnade | 92% | 66% | 0 / 23 to 26 |
| Fire Lanes | 93% | 75% | 4 to 7 / 10 to 14 |
| Cistern | 90% | 81% | 0 / 0, fights last a turn longer |
| Lion's Chain | 79% | 81% | 7 to 12 / 15 to 16 |
| Sinking Floor | 91% | 74% | 1 / 0 to 2 |

*Method: a computer that thinks one turn ahead, 100 fights a row with the same random seeds, no Chants, and a Firebomb, Smoke Bomb and Elixir. The control is the same board with nothing on it. A gap under about 12 points can't be told from luck, so only the Colonnade for the second team is clearly harder. "Fair" means the computer wins clearly more than half, but not nearly always. Blind spots: only two teams, one rival team, and a computer that never sets something up two turns ahead, so it hardly ever drops anyone off the Sinking Floor.*

## Left out

Rivals don't push pillars or turn winches yet. The bosses have [stages of their own](BOSS_STAGES.md).
