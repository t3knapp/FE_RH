# What carries over between runs

Tyler, 2026-12-28: "I think we lock some classes and evolving to higher tier classes behind progression. Let's think of other things we can add to progression."

Then, on a first list of ideas: "Yeah all sound awesome. Let's start with 4 houses. Hall of champions show up as rare rivals [...] Patrons are maybe optional side goals you can complete for a bonus but they either add difficulty or negativity on failure."

## Tyler's direction: a simple first run

Tyler, 2026-12-29:

> For chants and loot, houses and some characters we should lock them behind progression.
>
> I want the game to feel simple to start, showcasing the crowd mechanics and other core features. Maybe a few backgrounds and how to buy things in a first run.
>
> As you unlock you get weird houses, more specific weapons and characters to round it out. Once we finish designing weapons and items we should think about how progression works

- **The first run** is simple. It shows the crowd and the other core features, with maybe a few pasts ("backgrounds", as Claude reads it) and how to buy things.
- **The first house** is the Warlord. Then come the Beastmaster, the Standard Bearer and the Crowdpleaser.
- **Unlocked later:** the weird houses, more specific weapons, more characters and more Chants.
- **When we design it:** after weapons and items, as step 8 in [DESIGN.md](../DESIGN.md).

**Everything below is an older draft.** Where it disagrees with this, this wins. The full unlock list waits for step 8.

**Decided by Tyler**

- Some classes and the higher tier are locked behind progression.
- Four noble houses. Tyler first said "let's start with 4 houses", and now wants some locked at first.
- Champions from winning teams return as rare rivals leading a team, with a symbol on their name card and a small boost in stats and items over their team.
- Patrons are optional side goals, with extra difficulty or a penalty for failing. They live in [RUN.md](RUN.md).
- Vows, new arenas and twists, and small upgrades are in.

**Still proposals:** every detail below that is not in that list.

## Rules I'd hold to

1. **New options, not bigger numbers.** Run 10 should be more interesting than run 1, not easier. No permanent +2 strength for your side.
2. **You can aim for it.** Every lock shows what opens it, so a losing run still has a goal.
3. **It opens on the spot.** Unlock Warrior in bout 3 and you can use it later in the same run.
4. **Every run gives something.** Even a bad one.

## 1. Classes

> **Being reworked.** This list is from the older draft. Sellsword, Netter and Rider are gone, and the classes under "champion" are now picked at level 3, so locking them would leave nothing to choose from. The new proposal is in [the class library](classes/classes.md): seven starting classes are open from the first run, and Spear, Enchanter, Hexer and the legend step unlock later.

**Open from the start:** Blade, Shield, Crusher, Archer, Mage, Surgeon.

**First classes to unlock:** spare a captain who fights that way, and they teach it.

| Class | Spare |
|---|---|
| Sellsword | Any captain from the Varr school |
| Netter | A netter from the Oline school |
| Hexer | A hexer from the Sable school |
| Rider | A mounted captain from the Imperial School |

**The champion tier** opens for good the first time you win the Governor's Games (bout 3), with Warrior as the first. Each other champion has a feat:

| Champion | Feat |
|---|---|
| Warrior | Win the Governor's Games |
| Swordmaster | Win a duel without being hit |
| Assassin | One fighter downs three in one bout |
| General | Win a bout where a Shield took five hits and stayed up |
| Hero | Win a bout where everyone you brought downed someone |
| Berserker | Win with the fighter who ends it under a third health |
| Sniper | One archer downs three without being attacked |
| Ranger | Win the Crossing without anyone using a bridge |
| Great Knight | Win a bout with a Rider and a Shield both down to a third health or less |
| Sage | Down a captain with magic in a single turn |
| Bishop | Win a bout at roar 8 with no captain finished |
| Druid | Drain 30 health in one bout |

**Legend,** the last step, opens for good the first time you win the Festival (bout 6), for every champion class you have. Each fighter still has to earn it with level 9 and two epithets. See [GROWTH.md](GROWTH.md).

## 2. Noble houses

Four in all ([HOUSES.md](HOUSES.md)). The Warlord is there from the first run, because it's simple. Then the Beastmaster, the Standard Bearer and the Crowdpleaser unlock, in that order (Tyler, 2026-12-29). What opens each one waits for step 8. The Beastmaster unlocks more kinds of beast by beating them in a beast hunt.

## 3. The hall of champions

When you win, **the fighters on your team** go into the hall. Not the noble. Later, now and then, one of them comes back **as a rival captain leading their own team.**

- **You'll know them.** A laurel on their name card, both on the road map and when you select them. Their name, face, class and epithets are the ones you gave them.
- **A cut above their team.** Two levels higher, +2 to their two best stats, and one weapon a grade better. Small on purpose: the scare is that they play the build you made.
- **Scaled to where you meet them.** They keep the build but not the level, so an old hero can turn up in circuit 1 without ending your run.
- **Rare.** At most one a run, in about one run in three.
- **Your choice.** They are a blood bout on one road, so you can go around them.
- **What you win:** a charm. Spare them and they can turn up when you recruit.

The hall holds twelve. When it is full, the oldest name fades.

## 4. Arenas, bouts and twists

Eight arenas are open from the start. The Shifting Walls open when you first reach the city, and the Sea Battle when you first reach the capital. Endurance, Standards and Re-enactments open by winning a second, fourth and sixth bout against the same school, counted across runs. Twists, such as night or fire that burns twice, arrive after your first freedom.

## 5. Vows

Chosen at the start of a run, after your first freedom. Harder rules, and a mark beside your win for keeping one.

- **Vow of Silence:** no demands are shown
- **Vow of Mercy:** you may never finish a captain
- **Vow of Steel:** nothing better than plain steel
- **Vow of the Few:** never more than three on the team
- **Vow of the Unloved:** thumbs up needs 7, not 5

## 6. Quarters

Small upgrades to where your team sleeps, opened by winning main events. **You choose one per run**, so they add a choice instead of stacking into easy wins.

- **Extra bunk:** a fifth person on the team. Still only four fight
- **Whetstone:** the first mend at each shop is free
- **Infirmary cot:** wounded fighters fight at full health
- **Practice posts:** one free lesson per run, anywhere
- **A friend at the gate:** once a run, take a road that isn't connected

## 7. Testimony

Each noble knows one piece of why their house fell. Winning with a noble gives their testimony. Together the four tell the real story. Tyler's story outlines would go here, a page at a time, without long scenes in the way of a run.

## How it might feel

Guesses: run 1 opens the champion tier or dies trying. First freedom around run 3 to 5. Every class by run 12 or so. Vows, twists and the testimonies carry it after that.

## Does it fit in the save?

Yes, with room to spare. Read from the game's source, not yet tried:

| What | Bytes |
|---|---|
| Classes, houses, arenas, bouts, twists, vows, quarters, testimonies | 24 |
| Fighters met, charms seen | 12 |
| Hall of champions: 12 entries of 48 (the game saves a fighter in 36) | 576 |
| Counters, version, checksum | 32 |
| **Total** | **644** |
| **Available:** the block for Link Arena teams, which this game has no use for | **2,164** |

That block sits apart from the three save files, so starting or losing a run does not touch it. Erasing all save data does. Link Arena has to come off the menu, or it would write over it. A version number in the block lets a new patch keep old unlocks.
