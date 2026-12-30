# Ready for sign-off

2026-12-30. Tyler: "Kk feels like we're getting close to building yeah?"

**Yes.** Every design page was read again and brought in line with what Tyler decided. What is left is this page: six things to settle before the first real fight, a proposal for that fight, and a longer list that can wait.

## Tyler's answer

**Tyler, 2026-12-30: "Sure let's call V1 good for now. Before building we need to figure out git"**

It came as a reply to a question about one boss, after the whole list had been put to Tyler twice. We read it as yes to every open recommendation on this page:

| Item | Now |
|---|---|
| 1. Shoving | Out of version 1 |
| 2. Missing | Tyler's own words, below. A set-up and a paid critical always land |
| 3. Setting up and finishing alone | No. It takes a teammate or an encore |
| 4. The first fight | As proposed below |
| 5. How to build | Normal milestones |
| The Collector | Stays as it is, with the weapons as bait |

**Two things stay with Tyler:**

- **The status line.** `docs/DESIGN.md` still says `DRAFT`, because only Tyler changes it. Tyler's words above are a yes to version 1, and the line is theirs to flip.
- **Git comes first.** Nothing gets built until that is sorted, which the thread on making the repository public has.

The rest of this page is as it was put to Tyler.

## Before the first real fight

### 1. Shoving: in or out?

**Recommend: out of version 1.**

- Nothing needs it. The five arenas and the five boss stages you liked all work without it.
- Rivals who shove well are the hardest thing on the whole build list.
- It can come back later on a few weapons or one class.

Tyler, 2026-12-28: "not sure about shoving but maybe can be convinced if you show me". [The demo that showed it](https://claude.ai/artifact/6D9pr6y4GknBEY6225shyj).

### 2. Missing: answered, with one part open

**Decided by Tyler, 2026-12-30:** "You should be able to miss." And on how often: "Idk, let's lean on the FE feeling for hit and miss % to start".

**So the game's own rule is the rule,** and grazes are gone:

- **Chance to hit** = the weapon's hit, plus twice your skill, minus twice the target's speed.
- **The triangle** gives the winning weapon 15 more and the losing one 15 less.
- **The dice are the game's own.** It rolls twice and averages, so a shown 80 really lands about 92 times in 100, and a shown 30 about 18.

| Fight 1, with steel | Shown | Really lands |
|---|---|---|
| Your Blade's sword against a rival | 79 | about 91% |
| Your Crusher's axe against a rival | 65 | about 76% |
| A rival's lance against your Blade | 64 | about 74% |
| A rival's lance against your Shield | 72 | about 84% |

*Arithmetic from the class library and the game's weapon numbers, not played. Rivals are the fight 1 ones: 3 speed, about 3 skill. Before the triangle.*

**What we leave out of the game's rule, as proposals:** luck, which our fighters don't have. Ground that helps you dodge, which the arenas don't have. And a weapon's weight slowing you down.

**Something to watch:** fast fighters get hard to hit late in a run, as in Fire Emblem. A level 9 Swordmaster would be missed by ordinary rivals more often than not. That is the feeling you asked for, and the dodge tank we first cut. Judge it by playing.

**Still open: can a set-up miss?** I recommend no. An attack on someone off balance, held or frozen always hits, and so does a critical you paid roar for. The game itself already works this way for a petrified unit: attacks on it always hit and get 30 more critical chance, which is our off balance almost word for word.

Every demo and simulation so far used grazes, so the win rates on these pages need a new run before they mean anything.

### 3. Can one fighter set up and finish alone?

**Recommend: no.**

A fast fighter strikes twice in one attack. If the first strike knocks the rival off balance, the second would get the bonus to its critical chance. So would both strikes of a Brave weapon.

With "no", off balance starts once the exchange is over. It always takes a second fighter, or an encore, to cash it in. That keeps "one sets up, the next finishes" as the heart of a turn.

### 4. What is in the first fight?

**Recommend: the proposal below.**

### 5. A normal milestone or a spike?

**Recommend: normal milestones.** Setup first, then an empty arena, then the fight, each with a plan you approve. The rules are written as testable behaviors, and the siege prototype already taught us the method. A spike would be faster to start but is never merged, so we would build it twice.

### 6. Approve the design

**Only you can do this:** change `**Status:** DRAFT` to `**Status:** APPROVED` at the top of [DESIGN.md](DESIGN.md).

Approving says the direction is right and the first fight can be built. It doesn't freeze the proposals. Anything marked as a proposal can still change, design page first.

## The first real fight

**One fixed fight, in the game itself, on your phone.** Small enough to build quickly, and big enough to answer the only question that matters yet: is a turn of this fun?

| | |
|---|---|
| **Where** | The Colonnade, the first arena of circuit 1, on one screen. Built in two passes: standing pillars first, then pillars you can push over |
| **Your side** | An ordinary Lord with a weapon you pick, and three beginners with steel: Orsa (axe), Kesh (fast sword) and Wick (sword and traps) |
| **Their side** | A captain and four rivals with mixed weapons, one of them an archer. The same shape as the Full Voice demo, which you called hard |
| **You lose if** | The Lord dies |

**In it, because these are the core**

- Your whole team moves, then theirs. Teams start close.
- The forecast, hits and misses, striking twice when faster.
- The weapon triangle, and off balance. This is where you judge whether off balance stays.
- Everyone hits back once a turn. Brace.
- Base criticals.
- The roar on screen: what raises it, what drains it, an encore, a sure critical.
- The verdict: your fallen live at 5 or more.
- Wick's snare and spikes.
- Rivals who set one of yours up and finish them, and who step out from under a pillar.

**Left out, on purpose**

- Levels, classes, rewards, rests, the road, the shop and coins.
- Chants, pasts, packs, consumables, charms, relics and epithets.
- The crowd's demand, gifts, and captains who kneel.
- Bosses, the other houses and unlocks.
- The Enchanter, the Hexer and coming undone. They are the second pass, once the first plays right.

**Done when** every rule above has a scripted test that plays it in the real game, the patch runs on your phone, and you have played it. Then we stop and decide: is it fun, and does off balance earn its place?

## Can wait until after that fight

None of these blocks building. Roughly in the order they will come up.

| Choice | Recommendation |
|---|---|
| **Fight 1 against three rivals,** four from fight 3 | Yes. You start with three people |
| **The Enchanter's fix:** an enchanted weapon also hits 2 harder | Yes. It is in the class library as a working number |
| **Killer weapons:** +20 or +30 critical | +20, so silver and killer are a real choice |
| **Weapon mastery:** better with a weapon the more you use it | Yes, once the Dev tools tests are back. You said yes to practice for a new class's weapon, never plainly to mastery itself |
| **A Warlord alone** reaches fight 6 in about 6% of simulated runs | Keep the power. Make the first circuit's rivals lighter for a team of one |
| **Past Lives:** the final eight, and the name | Keep the eight and the name |
| **The shop:** purses, prices, how you get Chants | As drafted in [RUN.md](arena/RUN.md), then tune by playing |
| **The twelve epithets** | As drafted, then count how often each deed happens |
| **Rivals who use tricks** | Design them after the first fight shows how tricks feel |
| **Trap and fire damage** that grows over a run | A table by circuit, set in the simulator |
| **The Standard Bearer and the Beastmaster:** details | As drafted. Test beast claws again with the packs |
| **The Crowdpleaser:** every number | [The direction](arena/CROWDPLEASER.md) is yours. Numbers after the other houses |
| **The challenges** | As drafted |
| **Patrons, the tavern, unmarked stops, quarters, vows** | Park them until a whole run is playable |
| **Story and tone** | Any time. Nothing waits for it |

## What I changed on my own reading

These follow from your decisions, but you never said them in so many words. Say if any is wrong.

- **Tempering is gone.** The game has room for 49 new kinds of item, the packs and charms you accepted use 45, and tempering needed 16.
- **The old stops on the road are gone:** market, smith, surgeon, yard. Rest actions and the two shops do their jobs.
- **The Beloved epithet** no longer raises the starting roar. The roar always starts at 3.
- **"No new art" is no longer a non-goal,** because you want class changes to show.
- **New small proposals** to close gaps: where the last four charms unlock, Chant prices by tier, and a slightly better reward for a danger 2 fight.

## One more thing, when the design phase ends

You asked to be reminded: **make the repository public.** Settings, then Danger Zone, then Change visibility: <https://github.com/t3knapp/FE_RH/settings>. That also gets the checks on pull requests running again. I'll go through everything committed since 2026-12-29 for game files and secrets first. The daily copy on your PC isn't set up yet either.
