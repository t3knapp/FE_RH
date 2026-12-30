# Low Blows

**The working fight rules, 2026-12-29.** Tyler: "Demo is fine." Play it: [Low Blows](https://claude.ai/artifact/UaXCUWbg23r8J5tM6gLArP). Pick four of six fighters.

It is [Bad Blood](BAD_BLOOD.md) without poison, which Tyler shelved. [Encore](COMBAT.md), [Dirty Tricks](DIRTY_TRICKS.md) and Bad Blood stay stored as they were played.

| Part | Where it stands |
|---|---|
| Triangle, speed, special weapons, base criticals | Decided by Tyler. Special weapons aren't in the mockup |
| Traps, enchanted weapons, curses, three troubles | "Yeah dirty tricks sounds good" |
| Off balance | "Keep off balance for now, we will try it out" |
| Encore and sure criticals for roar | Accepted for version 1: "Yeah those seem fine for v1" |
| Shoving | Left out of this set. Tyler hasn't decided |
| Poison | Shelved: "idk if we keep it. Shelve the idea" |

## The rules in one place

1. **Your whole team moves, then theirs.** Teams start close.
2. **Attack minus defense,** down to 0. An attack can miss (Tyler, 2026-12-30: "You should be able to miss."). The demo still has the older rule, a graze for half damage. Four or more faster strikes twice.
3. **Everyone hits back once a turn.** Brace halves the next hit and keeps your balance.
4. **Criticals** deal double. The chance is skill plus class, up to 75%.
5. **Off balance:** a hit with the winning weapon, or on someone caught between two enemies. They can't hit back, and the next blow is 30 points likelier to be a critical, or certain for 3 roar. It ends when they are hit or move. It works on you too.
6. **Tricks:** the Trapper sets a trap and can still attack. The Enchanter and the Hexer do a trick **or** attack, as in the [class library](classes/classes.md).
7. **Troubles:** held, burning, frozen, shocked, cracked, blinded, lured. The third different one undoes them for 14 damage, then they start clean. Burning is as it was in Dirty Tricks: 5 a turn for two turns, never adding up.
8. **Encore:** once a turn, needs 4 roar and costs 3.

**Roar:** as in [CROWD.md](CROWD.md), without the demand, gifts, coins and kneeling captains. One difference: here a sprung trap always pays. In the agreed rules it pays only if someone of yours attacked that turn.

**With missing:** no grazes at all, and the chance to hit is the game's own (Tyler, 2026-12-30: "let's lean on the FE feeling for hit and miss % to start"). It is spelled out in [SIGNOFF.md](../SIGNOFF.md). Proposed and open: an attack on someone off balance, held or frozen always hits. The results below were played with grazes and need a new run.

## Is it fair without poison?

In Bad Blood, the only team without poison won 33% when a simple computer played it. That was partly a weak team: Orsa and the three tricksters hit too softly. They are now a little stronger, and the fast sword and the bow stay as they were, minus the poison.

All 15 possible teams, 40 fights each, up to 15 points of error:

| Team | Won | Won with nobody falling |
|---|---|---|
| With Orsa and Kesh (6 teams) | 75 to 85% | 23 to 33% |
| With Orsa, without Kesh (4) | 75 to 78% | 3 to 13% |
| With Kesh, without Orsa (4) | 50 to 80% | 3 to 5% |
| With neither (1) | 43% | 0% |

- **Three tricksters and Orsa went from 33% to about 75%.**
- **Orsa matters most now.** A team needs someone who can stand in front. That may be fine, or make Orsa an automatic pick.
- The computer rarely uses enchantments and curses, so teams that lean on them are probably better than this in a person's hands.

**What off balance does:** the same fights with and without it, 60 each, up to 12 points of error. Two teams won 85% against 72%, and 72% against 52%. For the other two it made no difference.

## Not known yet

- This demo has a captain and no Lord. The later ones have both, as Tyler asked: [Full Voice](CHANTS.md), [Pocket Sand](POCKET_SAND.md), [Bad Footing](BAD_FOOTING.md) and [Main Event](BOSS_STAGES.md).
- Whether it is fun, and whether off balance is noticed now that poison doesn't drown it out.
- Rivals who use tricks. They don't yet.
- The fixed damage of traps, fire and undoing still has to grow with the fighter.

The test script is in the project files under `arena/sims/bad-blood`.
