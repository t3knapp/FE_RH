# From nobody to monster

Tyler, 2026-12-28: "What will make this fun is that growing into a monster feeling from weakish units."

This is now the test for everything about growth. The earlier draft failed it: one level a bout and two stats a level is a gentle slope. Over nine bouts you would end up *better*, not frightening. Here is the steeper version.

## The arc

| | When | What you feel |
|---|---|---|
| **Nobody** | Level 1, fight 1 | One on one, an ordinary gladiator is a coin flip. Two would finish you. You win by ganging up and using the arena |
| **Somebody** | Level 3, fight 3 | You pick a class. You trade evenly, then better. A power, a new look |
| **Champion** | Level 6, fight 6 | You add a second class. Fighters who scared you in fight 1 go down in a single exchange |
| **Legend** | Level 9 and two epithets, fight 9 | Rare. One of your powers loses its limit. Other teams build their plan around you |

Those are the fights without extra training. With one extra lesson each circuit, the same steps come at fights 2, 5 and 7, so the fighter you train is a monster for longest. See [REWARDS.md](REWARDS.md).

## The same fight, four times

A Crusher who becomes a Warrior and adds Berserker, against an **ordinary gladiator from circuit 1**. These are average stats with a plain weapon, before any trick or power:

| | Health | Attack | Speed | Defense | Hits to down them | Hits it takes to down you |
|---|---|---|---|---|---|---|
| Level 1, Crusher | 19 | 11 | 3 | 2 | **3** | **3** |
| Level 3, Warrior | 26 | 17 | 5 | 4 | 2 | 5 |
| Level 6, champion | 35 | 25 | 12 | 7 | **1** | 12 |
| Level 9, legend | 43 | 31 | 15 | 11 | **1** | **They can't hurt you** |

And against what you actually meet at the end:

| Level 9, legend against | Hits to down them | Hits it takes to down you |
|---|---|---|
| An ordinary circuit 3 gladiator | 2, in one round | 6 |
| A circuit 3 captain | 3, over three rounds | 4 |

So you tower over the crowd, and captains can still kill you. That gap is the point. The gladiator here has 20 health, 10 attack, 4 speed and 3 defense. This is plain arithmetic with attack minus defense, no criticals, and nobody has played it.

**The simulator agrees.** One fighter alone against ordinary circuit 1 gladiators wins this often ([PR 14](https://github.com/t3knapp/FE_RH/pull/14)):

| Level | One | Two | Three | Four |
|---|---|---|---|---|
| 1 | 52% | 1% | 0% | 0% |
| 3 | 100% | 89% | 58% | 31% |
| 6 and 9 | 100% | 100% | 100% | 100% |

**In the game now** (2026-12-30, [CIRCUIT_1_REAL.md](../devtools/CIRCUIT_1_REAL.md)): rivals got sturdier, and nobody in a run has exactly these numbers. Against someone from the first big fight all ten starters lose more often than they win.

**Fight 1 rivals are weaker: a working number.** In the fight simulator, a team of these gladiators beat every bout 1 team almost every time. So fight 1 rivals and their captain have **0.65 times** the ordinary circuit 1 numbers: about 13 health, 6 attack, 3 speed and 2 defense. You can beat one of them one on one, but they come four or five at a time. It is one setting, meant to be changed after playing. Ordinary gladiators are back by bout 3. Bout 2 has not been tested.

**Later rivals have to keep up.** In full team fights the simulator needed rivals at about one and a half times their written strength from level 3 on to keep things close. That is not decided.

## Where the power comes from

**Three big jumps, not a slope.** More than half of all growth arrives on three days, so you feel it happen.

| | Health | Attack | Speed | Defense |
|---|---|---|---|---|
| First class, level 3 | +4 | +3 | +2 | +2 |
| Champion, level 6 | +6 | +4 | +4 | +3 |
| Legend, level 9 and two epithets | +5 | +3 | +2 | +2 |
| Each level | +1 | +1 to three of the other five stats | | |

Amounts shift by class: a General gets the defense, a Swordmaster the skill and speed. Exact numbers are in [the class library](classes/classes.md).

**The rest is yours.** You pick both classes, deeds add the epithets, and you find the charm and the weapon. The numbers make someone strong. The combination makes them a monster you can take credit for.

## Legends

**Decided by Tyler:** legends are rare.

**The working rule, not Tyler's yet:** a fighter becomes a legend at level 9 if they also hold two [epithets](TEAM.md). The aim is one in a normal run and two in a great one, which nobody has tested. Someone who reaches level 9 without them stays a champion and becomes a legend at the first break after the second epithet. Their card shows from the start of the run what is still missing.

A legend keeps both classes, and you choose **which of their two powers loses its limit.** The Assassin acts again after every rival they down, not once a turn. The General's neighbors can't be hurt at all. All eighteen are in [the class library](classes/classes.md).

Powers that make criticals certain are left out on purpose. Tyler wants those to cost something, and the fight design owns them.

## Making you see it

- **The day of a jump** gets its own moment: old figure, new figure, the numbers side by side, and the crowd saying the name.
- **You look different** (decided by Tyler: every class pick shows, even if it means new art). At level 3 the game already has nearly every figure. The champion look at level 6 is new art. See [looks.md](classes/looks.md).
- **Old faces come back.** Every circuit 3 map has at least one fight that includes ordinary circuit 1 gladiators, the same ones, no stronger. This is where you find out what you've become. Without it, enemies grow as fast as you do and you never notice.
- **They react.** From circuit 3, the other team's first fighter goes for your legend, and ordinary gladiators keep their distance.

## Keeping it earned

- **Extra training is limited** to one lesson per fighter per circuit, so one or two people pull ahead and the others carry them.
- **Levels alone don't make a legend.** Everyone who stays reaches level 9 by the last fight, so the two epithets decide who gets there.
- **Losing them hurts, but doesn't end you.** New fighters arrive at about the team's level, with middling gear and no epithets ([table](BREAK.md)), so a late one has little time to become a legend.
- **The first run still gets there.** Legend is locked until you win the Festival (bout 6), and opens on the spot, in time for the last circuit.
