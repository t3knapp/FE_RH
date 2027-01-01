# The three big fights

Tyler, 2026-12-29, on five bosses that each bend one rule: "Yeah those sound okay for now, make the crowd throw more weapons than usual for collector".

**Accepted for now:** the five bosses and the idea behind each, two or three possible ones for each big fight picked at random, and the map showing which one you'll face. **Everything else here is a proposal,** and no number has been tested or played.

| Boss | The rule they bend | What it asks of you |
|---|---|---|
| **The Collector** | Weapons rain on the sand, and each one they grab makes them stronger | Can you get there first? |
| **The Beast Pit** | The gates keep opening | Can you finish quickly? |
| **The Twins** | One gets back up unless both go down together | Can you hold back, then strike twice? |
| **The Favorite** | The crowd is theirs too, and buys them extra turns | Can you win before the crowd does it for them? |
| **The Old Champion** | You built them | How good was your last team? |

**Each boss now has [a stage of their own to try](BOSS_STAGES.md),** asked for by Tyler. Tyler: "Those are all awesome." They replace the arenas named below.

## Rules for all of them

- **One bent rule each,** in one sentence on the road map from the circuit's first day. Everything else works as in any fight: your roar, criticals, tricks, the verdict.
- **Never the same boss twice in a run.**
- **You see it coming.** Whatever the boss will do next because of their rule shows on screen the turn before.
- **They replace the school twists** in [TEAMS.md](TEAMS.md). One rule a fight is enough.
- **Target:** a typical team wins about 80% of big fights, as in [RUN.md](RUN.md). The simulator sets health and stats to reach it.
- **Tested since:** [BOSS_SIMS.md](../devtools/BOSS_SIMS.md). **The Old Champion gets twice the health and 6 more attack** than they left with, which makes them about as hard as an ordinary last fight (84% won against 79%). So "no extra boost" below no longer holds. **The Collector stays as written:** nothing tried makes racing for the weapons pay, so the weapons are bait, because you know where the Collector is going. Tyler, 2026-12-30: "Sure let's call V1 good for now." It was played again with misses, and holds ([MISS_SIMS.md](../devtools/MISS_SIMS.md)): the Old Champion is at 86% against 79%. **What changed is the Twins against a Warlord alone,** see the next section.
- **In the real game** they were too hard with the simulator's numbers, so all are softer now ([BOSS_FIGHTS.md](../devtools/BOSS_FIGHTS.md)). What was chosen while building is in [QUESTIONS.md](../QUESTIONS.md) under 4b.

## Who can turn up where

| Big fight | Possible bosses | Your very first run |
|---|---|---|
| 1. The Governor's Games | The Collector | The Collector |
| 2. The Festival | The Favorite, the Beast Pit | The Favorite |
| 3. The Emperor's Games | The Twins, rarely the Old Champion | The Twins |

- **Decided by Tyler, 2026-12-31:** "We could also rank them and the easy ones come earlier", and then this order. [How they were ranked](TRAINING_AND_BOSSES.md#3-the-bosses-from-easy-to-hard).
- **The first run is fixed:** the Collector, the Favorite, the Twins, with every house.
- **The Twins are only in the last big fight now.** So a Warlord alone doesn't meet them earlier either: alone they were won 45% of the time in the second, against 59% for an ordinary big fight.
- **The Old Champion** needs a run you've won with at least one other fighter. After that, about one last fight in four.

## 1. The Collector

*Never bought a weapon in their life. Never needed to.*

**The bent rule: the crowd throws a weapon every turn, and each one the Collector grabs makes them stronger.**

**What the crowd does**

- Normally it throws one gift a fight, and only at roar 8. Here **one weapon lands every turn from turn 2 to turn 6,** whatever the roar. The usual gift at 8 still comes on top.
- The tile is marked the turn before.
- **At roar 5 or more it lands nearer you. Below 5, nearer the Collector.** It's the same line as the verdict, so there is nothing new to learn. You start at 3, so the first one favors them.
- **It never lands behind the Collector.** Every tile is at least as near to one of yours as the Collector is, unless none of those is free. So their greed brings them to you. If no such tile is nearer to the side that the roar favors, it lands as near to that side as it can.

**What the Collector does**

- **They always go for the nearest weapon they can reach,** before anything else. They pick it up by ending their move there, and can still attack.
- **If one lies under their feet as their go begins,** they pick it up, and then go on as if it had just begun.
- **Each one is +1 damage in the first big fight, +2 in the second.** Five at most.
- **They fight with whichever one beats yours.** Hold a sword and they pull out a lance.
- Weapons dropped by the fallen count too, theirs and yours.

**What you can do about it**

- **Get there first.** Anyone who ends a move on a weapon takes it. If your hands are full, it goes out of the arena, unless you choose Take first and swap. But what you leave can end up in a glass case, and then it's gone for good.
- **Use their greed.** You know where they're going, so put a trap or your best fighter there.
- **Land a critical** and their newest weapon flies out onto a tile beside them. A sure critical works too.
- **Mind where people fall.** Down their teammate next to them and you've fed them.

**After a win you keep one of the thrown weapons you're holding.** The crowd wants the rest back. Otherwise this fight would hand you five weapons in a game where they're scarce.

**Their team:** two or three ordinary fighters with different weapons. **Arena:** the Pit, or any with open sand. **Softer since the playtest** (a proposal): their numbers are 1.27 times an ordinary gladiator's in the first circuit and 1.37 in a later one. They began at 1.55 and 1.73. Measured in the real game in [WHOLE_RUNS.md](../devtools/WHOLE_RUNS.md).

## 2. The Beast Pit

*Nobody is in charge of this one. That's the show.*

**The bent rule: the gates open every two turns and more beasts come out.**

- Two beasts at the start, two more on turn 3, and the last two on turn 5. **Then the pit is empty.** Down all six to win.
- The gate about to open rattles the turn before.
- **Standing on a gate doesn't block it.** The beast comes out on the nearest free tile.
- The last pair is the worst: a Winged and a Horned one.
- Beasts carry nothing, so no weapons drop, and there is no captain to finish or spare.

**What you can do about it:** clear each pair before the next arrives. A fast team only ever faces two. A slow one faces four, then six. Each down pays roar as usual, so this is the best fight for extra turns.

**Arena:** the Menagerie, whose gates already work this way.

## 3. The Twins

*They share a name, a birthday and a grudge.*

**The bent rule: down one, and they get back up at full health unless the other goes down too.**

- A downed Twin gets up **at the start of your next turn.** So you have the rest of your turn, plus any hits you land back on theirs, to down the other one.
- *Proposal, 2026-12-30:* a Twin you down **on their own turn**, by hitting back, stays down through your whole next turn. Before, they got up again before you could do anything with it.
- **Only a Twin's first down pays roar.** Otherwise you could knock one over again and again for coins.
- **Their weapon falls beside them.** Take it and they get up unarmed, for 4 less attack. An archer can't shoot at all.
- Neither kneels until both are down. Then you finish or spare them as a pair.

**What you can do about it:** wear both down evenly, then do it all in one turn. Save 4 roar for an extra turn. It's the one fight where hitting the weakest rival first is wrong.

**Their team:** just the two of them, both captains, with weapons that cover each other. **Arena:** the Shifting Walls, which keep trying to split them up, and you too.

**A change to talk about:** the first idea was "in the same turn". Counting their turn too is a bit kinder. Without it, a Warlord alone with no roar has one attack a turn and could hardly ever win.

**A name to change:** the road team called the Twins becomes **the Two Captains.**

## 4. The Favorite

*They've already sold the statues.*

**The bent rule: the Favorite has a roar meter too, and spends it on extra turns.**

| Their meter | |
|---|---|
| Starts at | 3, like yours |
| Each new turn, from turn 2 | +1. The crowd never gets bored of them |
| They or a teammate down one of yours | +1 |
| They or a teammate land a critical | +1 |
| **You down one of theirs** | **-1** |
| At 4 or more | The Favorite goes twice on their next turn, never more. It costs them 3 |

- Their meter sits next to yours. **At 4 it turns red and says "x2", so you have a whole turn to answer the double turn.**
- Only the Favorite gets extra turns, not the teammates.
- **Your own roar works as always,** and your fallen still live at 5.

**What you can do about it:** left alone, they go twice on turn 2 and again on turn 5. Down one of their teammates while it is red and the meter falls to 3, which cancels it. Or brace, block, and get out of reach.

**Their team:** three ordinary fighters. They are your way of taking the crowd back. **Arena:** the Podium in the second big fight, the Grand Colosseum in the last.

## 5. The Old Champion

*You remember them. You gave them that sword.*

**The bent rule: this one isn't made up. It's the best fighter from your last winning team,** with the class, powers and gear they had when they walked free.

- **As you left them, with twice the health and 2 more attack.** Without that they went down too easily in the simulator. It was 6 more attack until the real game was measured, see [BOSS_FIGHTS.md](../devtools/BOSS_FIGHTS.md).
- They lead a team built around their class, as in [TEAMS.md](TEAMS.md).
- The map shows their name, their gear and the laurel from the start of the last circuit. You know this build. Now beat it.
- **It counts as the run's one returning champion,** so nobody from the hall turns up on the road that run.
- Beat them and they retire for good. Their name stays in the hall, marked as retired.

**Who it is:** the best fighter on that team, never the noble. Chosen by Tyler, 2026-12-29, so nobles still never return as rivals. "Best" is a proposal: the highest level, then the most rivals downed in that run.

**If a Warlord won alone,** there is nobody to send, so the game looks back to the last winning team that had other fighters. If there is none, this boss doesn't turn up.

**The danger:** a finished monster could be far too strong for an average team. If tests say so, their gear stays and their stats come down.

## Against the two odd cases

| Boss | A Warlord alone | The Crowdpleaser, where roar is the team's life |
|---|---|---|
| **Collector** | Hard. One pair of hands against a weapon a turn, so use traps, criticals and the marked tile | A solid hit costs this house the same however strong it is, so extra damage would do nothing. **Fix: from three weapons on, the Collector's hits cost 1 more** |
| **Beast Pit** | Hard early, and it gets worse: up to six against one. Each down pays, so extra turns come often | Swingy. Six downs are six life, but every beast that bites costs some. **Test this one first** |
| **Twins** | Possible only through hitting back or an extra turn. Taking the fallen weapon helps | Extra turns cost life, and that is the price of the double down |
| **Favorite** | The double turn all lands on one person. But they earn little, because there is nobody else to down | Works as written. The Favorite's meter is separate from the team's life |
| **Old Champion** | One finished monster against another | Works as written |

**And the Beastmaster:** the Collector's fight is a feast, because a beast eats any weapon it ends its move on. The Beast Pit is the opposite: no weapons, so no food.

## To test in the simulator

1. Each boss against typical teams at its big fight: is it near 80%?
2. The Collector: how many weapons do they get, and does arriving first matter?
3. The Beast Pit for the Crowdpleaser and for one or two fighters.
4. The Twins for a Warlord alone: do they win at all?
5. Waiting: hiding for two turns should do worse against all five.
