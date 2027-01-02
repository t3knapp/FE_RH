# Design

**Status:** APPROVED - TK 12/29/26

<!-- Only Tyler changes this to APPROVED. No implementation code until then. -->

**In one breath:** you are a lesser noble enslaved by an empire. Build a small team of gladiators, win a run of short fights in front of a crowd that decides who lives, and go free if you win the last one. Lose, and start again with more unlocked.

**The tiebreaker** (Tyler, 2026-12-28): "this should be a good rougelike first, that borrows FE animations and mechanics."

## Where it stands

**Tyler, 2026-12-30: "Sure let's call V1 good for now. Before building we need to figure out git".** We read that as a yes to version 1 of this design and to the recommendations in [SIGNOFF.md](SIGNOFF.md). The status line above is still Tyler's to change, and nothing is built until git is sorted.

| Step | Where it stands | Still open |
|---|---|---|
| **1. Trust the simulator** | Done. It is merged, with tests, and has graded classes, houses, Chants, pasts, mastery and bosses ([reports](devtools/)) | Fixes for two bosses and the lance perk, in the Dev tools thread |
| **2. Break time between fights** | Decided: the Core, rewards chosen before a fight, levels from every fight, one of three rest actions, the crowd decides who lives | Purses and the bigger shop are proposals ([RUN.md](arena/RUN.md)) |
| **3. Classes** | The structure is decided. Ten starters and eighteen promoted classes are in [the class library](arena/classes/classes.md), tested in the simulator | Tyler hasn't gone through the list class by class |
| **4. Houses** | The Warlord is locked in. The Standard Bearer and the Beastmaster are decided as ideas, with proposed details. The Crowdpleaser has a direction: [roar as the team's life](arena/CROWDPLEASER.md) | The last three houses' details. None is needed for the first fight |
| **5. Past Lives** | The idea is decided. [Eight pasts](arena/PAST_LIVES.md) are proposed and simulated | The final eight, and the name |
| **6. Fight rules** | One working set: [Low Blows](arena/LOW_BLOWS.md) with the version 1 roar rules. Off balance is in on trial | Nothing for version 1. Shoving is out of it |
| **7. Items** | [Packs](arena/PACKS.md), [consumables](arena/CONSUMABLES.md) and [charms](arena/CHARMS.md) are accepted for version 1. [Relics](arena/RELICS.md) are "in a good spot" | Killer weapons at +20 or +30. Weapon mastery |
| **8. Progression** | [Drafted](arena/PROGRESSION.md). The mix of a bar and challenges, and about 11 runs to open everything, are accepted | The single challenges |
| **9. Approve the design, then build one real fight** | Version 1 called good by Tyler. [What that fight holds](SIGNOFF.md) is agreed | Git first (Tyler). Then the status line, and Milestone 0 |
| **Later: artwork for new features** | "A huge thread for later" (Tyler). The list so far is in [looks.md](arena/classes/looks.md) | Knowing what the features are |
| **Later: the UI** | "Much later but very important" (Tyler) | The same |

**The order was Tyler's:** "before items let's talk classes and houses as I want to design items to fit the class, house and past lives mechanics for meshing" (2026-12-28).

**Doesn't hold anything up:** story, tone, and the three houses after the Warlord. The first fight needs none of them.

## The systems

**Decided** means Tyler said so. **Proposed** is Claude's idea, open to change, and that includes nearly every number and name.

### The crowd ([details](arena/CROWD.md))
- **Decided:** a crowd meter is at the heart of the game ("Crowd mechanic is sick").
- **Accepted for version 1** ("Yeah those seem fine for v1"): one pot from 0 to 10, starting at 3. Bold play raises it, waiting drains it. Spend 3 on an encore or a sure crit, or keep it at 5 so your fallen live. What is left after a win is coins.
- **Chants** ([list](arena/CHANTS.md)): Tyler's idea. You buy things that change what roar does. Decided: three slots to start, and extra turns stay at one a turn. Twelve to start from ("all sound okay for a start"), to be graded in the simulator and put in five tiers: common, uncommon, rare, legendary, relic.
- **Checked:** saving roar beats careless spending, but a thoughtful spender finishes at least as many simulated runs ([numbers](arena/CHANTS.md)). Chants are meant to make spending more tempting.

### Fights ([rules](arena/COMBAT.md), [Dirty Tricks](arena/DIRTY_TRICKS.md))
- **Decided:** whole teams take turns and fights are short. Weapon triangle, speed and special weapons stay. Everyone can crit, some classes are built around it, and a certain crit must cost something. No support bonds.
- **The working rules: [Low Blows](arena/LOW_BLOWS.md)** with the version 1 roar rules. It combines the two sets Tyler played first, Encore ("seems kinda fun", but too free) and Dirty Tricks ("Yeah dirty tricks sounds good"). Off balance is in on trial: "Keep off balance for now, we will try it out".
- **Played and liked on top of that:** [Full Voice](https://claude.ai/artifact/35isvWiq2BRt43FEsQn4c2) with a Lord and Chants ("seems good! Fights are hard haha"), [five arenas](arena/BAD_FOOTING.md) ("Dude those levels are sick") and [a stage for each boss](arena/BOSS_STAGES.md) ("Those are all awesome").
- **Decided, 2026-12-30:** attacks can miss ("You should be able to miss."), and the chances follow Fire Emblem's own rules to start ("let's lean on the FE feeling for hit and miss % to start"). Every demo and simulation so far had a graze for half damage in place of a miss, so their numbers need a new run.
- **Decided, small rulings:** a disarmed archer can't shoot. A paid critical earns no roar for being a critical.
- **Shelved by Tyler:** [poison as a build](arena/BAD_BLOOD.md), and poison weapons are out.
- **Out of version 1:** [shoving](https://claude.ai/artifact/6D9pr6y4GknBEY6225shyj). It can come back later on a few weapons or one class.
- **Agreed for version 1:** one fighter can't knock a rival off balance and cash it in alone. Off balance starts once the exchange is over.

### Break time ([four versions](arena/BREAK.md))
- **The plan, and everything since builds on it:** the Core ("Yeah I think the core sounds good"). Start with your Lord and two others, and fill the fourth place by fight 3 or 4.
- **Decided:** the road shows what kind of reward a fight pays, and after a win you keep one of three of that kind.
- **Decided:** every fight gives exp, and a training reward gives more. At a promotion you pick from two or three classes that vary in theme.
- **Decided for classes:** at level 6 a fighter adds one of the two classes they turned down at level 4. A fighter visibly changes whenever a class is chosen, even if that means new art ([list](arena/classes/looks.md)).
- **Tyler's ideas, now the plan:** promoting automatically at set levels, so extra exp means promoting early. Item packs, relic packs and consumables as rewards ([how they roll](arena/REWARDS.md)).
- **Decided:** steel is the floor. Everyone starts with it, it costs 5, and there is no iron.
- **Decided:** loot has five tiers. Common is white, uncommon green, rare blue, legendary yellow and relic red. Chants use the same five.
- **Decided:** Chants, bought during a run, change what roar can do. Three slots to start. How you get them is [a working proposal](arena/RUN.md#chants).
- **Decided:** the crowd decides who lives in a won fight, even twice in a row. After a win you also take one of three rest actions, and replacing the dead uses it. Recruits come from one roll of three, at about the team's level with middling gear ([details](arena/BREAK.md)).
- **Decided:** someone you let go leaves nothing behind.
- **Decided:** every rest sells vulneraries and basic steel weapons, so nobody goes into a fight bare handed. **Leaning:** one bigger shop before each circuit's big fight ([prices and purses](arena/RUN.md)).

### Growing a team ([growth](arena/GROWTH.md), [fighters and classes](arena/TEAM.md), [builds](arena/BUILDS.md))
- **Decided:** three or four on a team. Weakish units grow into monsters. Legends are rare. You steer growth and classes, with scarce weapons and items.
- **Replaced:** training marks and class recipes. Levels and a class pick at each promotion took their place.
- **Proposed:** promotions at levels 4 and 6, and nicknames earned by deeds. **Decided by Tyler, 2026-12-30:** one legend a run, whom you pick after the second boss.
- **Proposed, half answered:** weapon mastery, where a fighter gets better with a kind of weapon by using it ([TEAM.md](arena/TEAM.md)). Asked whether a new class's weapon should start with some practice, Tyler said "Kk sounds good".

### Past Lives ([the eight](arena/PAST_LIVES.md))
- **Decided:** a second big mechanic built on what fighters have in common. Some tie into the crowd, some into weapons. Brawler is one of them.
- **Proposed for version 1:** the name, two pasts for each fighter, a bonus when two or three share one, and these eight: Soldier, Sailor, Duelist, Thief, Brawler, Priest, Performer and Scholar. Seven have been simulated with three sharing. Performer hasn't.
- **The gap:** Tyler wants mechanics that are "bigger than the sum of their parts". In simulated fights the pasts only add up so far.

### Houses ([details](arena/HOUSES.md))
- **Decided:** four houses, all using the same recruits, each with several good ways to build. Players pick the Lord's weapon each run.
- **The Warlord: finished.** Stronger for each empty place on the team, doubled once the Lord is a champion. An ordinary Lord with a full team.
- **The support Lord:** decided as a house. Teammates in the square around the noble have the noble's class power too ("that sounds fun!"), and no class should be a useless pick for them. The details are proposals.
- **The beastmaster:** decided as a house with only monsters. They eat the gear you win and become what they ate ("that sounds sick"). The details are proposals.
- **The Crowdpleaser,** the house that plays with the crowd: decided that there is one, and that stalling must not win. **The direction is roar as the team's life** ("Roar as life seems nuts in a good way. Let's explore it a bit"): nobody has health of their own, and the bar carries over between fights (decided). The numbers are [proposals](arena/CROWDPLEASER.md).

### A run ([the run and money](arena/RUN.md), [choosing your path](arena/PATH.md))
- **Decided, for now:** about 1 decent run in 3 succeeds ([how](arena/RUN.md)).
- **Decided:** win the tournament and you go free, with everyone on your team who survives it. Coins buy gear and Chants, never freedom.
- **Decided:** on the shorter side, and you choose your path. Patrons offer optional side goals with a catch.
- **Proposed:** nine fights in three circuits, about an hour, six routes in each. Coins from purses and roar, spent on basics at any rest and at one bigger shop before each big fight.

### Rivals and arenas ([bosses](arena/BOSSES.md), [their stages](arena/BOSS_STAGES.md), [enemy teams](arena/TEAMS.md), [arenas](arena/BAD_FOOTING.md))
- **Decided:** team types such as long range, big armor, mobility and all crit, mixed with random teams. Several small arenas with interesting features.
- **Accepted for now:** five bosses for the three big fights, each bending one rule: the Collector, the Beast Pit, the Twins, the Favorite and the Old Champion. The map shows which one is coming. **Decided by Tyler, 2026-12-31:** the easier ones come earlier. The crowd throws more weapons than usual for the Collector.
- **Played and liked:** five arenas (the Colonnade, Fire Lanes, the Cistern, the Lion's Chain, the Sinking Floor) and a stage for each boss. None needs shoving. An arena should help you do the killing, not do it for you ("meh" to that).
- **Proposed:** ten team types and four rival schools. Fight 1 rivals are a third weaker, as a working number. The [ten older arena sketches](arena/ARENAS.md) lean on shoving and wait for that choice.

### Between runs ([details](arena/PROGRESSION.md))
- **Decided:** the first run is simple. It shows the crowd and the other core features, with maybe a few pasts and how to buy things. The Warlord is the first house, then the Beastmaster, the Standard Bearer and the Crowdpleaser. Some Chants, loot and characters unlock later too, along with some classes and higher tiers. Fighters from a winning team return as rare rivals. Small upgrades, new arenas and vows.
- **Decided:** unlocks come from a mix. A bar that fills every run, even a loss, opens houses and packs. Challenges open extras such as characters, some relics and strange Chants. Unlocks are options, and some may be stronger.
- **Proposed:** what is in the first run, eleven steps on the bar, and every challenge.

### Tools
- **The simulator** plays thousands of fights to test balance. It lives in `devtools/fightsim`, and its reports are in [devtools/](devtools/). It can't tell us what is fun.
- **Everything decided, with dates:** [DECISIONS.md](DECISIONS.md). **The shelved siege idea:** [BACKLOG.md](BACKLOG.md).

---

# Reference for building

Everything from here down is for step 9. It follows the decisions and proposals above, and changes when they do.

## 1. Goal

A roguelike hack of Fire Emblem: The Sacred Stones (US), for Tyler to play on a phone. You are a lesser noble, enslaved by an empire, who builds a team of three or four gladiators and fights for freedom. A run takes about an hour. Short fights on one-screen arenas, in front of a crowd that decides what you earn and who lives.

Working title: **The Colosseum** (Tyler, 2026-12-30: "For now change the working title to the colosseum"). It was The Roar before.

**Four ideas carry it**

1. **The crowd is the third player.** Careful play is poor and deadly, so you attack.
2. **The arena is a weapon.** One screen, with a floor that moves and shows it a turn ahead. It helps you do the killing and never does it for you.
3. **Weak people become monsters, and you made them.** You pick their class at each promotion. Epithets are earned by what a fighter does on the sand.
4. **One prize: freedom.** Win the last fight and everyone still standing walks out with you. Heroes from a winning run can return to face you.

**What makes it different:** Sacred Stones already has roguelites, such as [Hetja's Quest](https://feuniverse.us/t/fe8-hetjas-quest-v0-8-03-000-10-31-2025/20622) and [Illusory Dungeon](https://feuniverse.us/t/fire-emblem-illusory-dungeon-a-fire-emblem-rogue-like-fe8/20754). They play normal Fire Emblem on random maps. Two searches found no gladiator one, which is not proof there is none. From gladiator games: a [Mortal Glory review](https://medium.com/p/233498db71dc) praises agonizing over small winnings and complains that walking toward the enemy is boring, which is why our arenas are one screen.

**The pillars of a roguelike, and where each one lives**

| Pillar | Here |
|---|---|
| Variety | Four houses, about 24 fighters of whom you see eight, eight pasts, five arenas and five boss stages to start, ten enemy team types and random teams |
| Choosing your path | A road map each circuit: six routes, each a mix of stops, fights and prizes |
| Builds that click | Classes, pasts, packs, Chants, charms and epithets |
| Scarcity | One currency, worn weapons, wounded fighters |
| Consequences | The verdict, and who doesn't make it out |
| Rising stakes | A big fixed bout ends each circuit |
| One more go | One-screen fights, unlocks that work at once, champions who return |

## 2. Non-goals

- A long scripted campaign, towns or a world map
- Randomly generated maps. Arenas are hand-made, and the mix is random
- Permanent stat upgrades between runs
- Support bonds, a convoy, or more than one currency
- New battle animations for ordinary attacks. We use what the game has. Class changes are the exception: every class pick shows, "even if it means new art" (Tyler)
- Poison, and iron weapons
- A public release

## 3. Behaviors

**Starting**

- **B1:** A new run offers the noble houses unlocked so far, four in all, each with its own power and burden, then five fighters or beasts, of whom you take two (up to two for the Warlord). Every house with a human team draws from the same fighters.
- **B2:** A run has 9 bouts in circuits of 3. Bouts 3, 6 and 9 are fixed. The player picks the others on a road map, where each fight leads to two of the next three.
- **B3:** The map shows arena, team type, danger and kind of reward for every fight in the circuit, and fighters and demand for the next round. The bout matches what was shown.
- **B4:** No arena appears twice in one circuit. *Proposal, 2026-12-30:* a run's first three stops are always the Colonnade, the Fire Lanes and the Cistern, in any order. The Lion's Chain and the Sinking Floor come from the second bout on.
- **B5:** The same run seed gives the same roads, teams, fighters and shops.

**The crowd**

- **B6:** The roar starts every fight at 3, stays between 0 and 10, and is always visible with the current verdict. Nothing raises the start. Roar does not carry over to the next fight.
- **B7:** The roar changes exactly as the tables in CROWD.md say. Hitting back adds nothing. A sure crit that was paid for adds nothing for being a crit. Traps and fire on the enemy's turn add roar only if a player fighter attacked that turn. One attack never adds more than 4 in total, whatever pays for it. What the player's thumb gives for finishing a captain comes on top.
- **B8:** Reaching roar 8 drops one gift per bout, on a tile marked one turn earlier.
- **B9:** When a player fighter falls to 0 health, they live if the roar is 5 or more, and die for good if not.
- **B10:** A fighter who fell and lived starts the next bout at half health, unless patched up at a rest first. If they fall again, B9 decides again.
- **B11:** If the noble dies, the run ends. If the noble falls and lives, the bout goes on.
- **B12:** A downed captain gives the player a choice to finish or spare, with the effects in CROWD.md.
- **B101:** The meter shows a thumb, up when the fallen live and down when they die, the number, and a bar of ten steps with a white line where the thumb turns. For the Crowdpleaser a heart takes the thumb's place.
- **B102:** When the crowd judges a fallen fighter, a large thumb with a gold cuff shows above its words, and neither covers whoever stands on the sand if there is room elsewhere.
- **B103:** A beaten captain is seen on one knee while the player decides. Beside the choice is the player's own thumb, with a blue cuff: down on Finish, up on Spare.
- **B104:** After the blows of an attack that earned roar, the battle screen shows the meter with the new total and how much was earned, for about a second. It shows nothing if nothing was earned. What follows on the map, such as a splash that brings someone else down, shows on the meter there.

*B101 to B104 are decided: Tyler, 2026-12-30, said yes to [building the drawings](DECISIONS.md) and asked "in the battle screen if you earn roar for it to display there very briefly after the fight".*

**The look of the arenas**

- **B122:** Each of the ten arenas has its own approved look: the floor, the pillars or what stands there, the stands and the crowd in them. None shows a tile of the original game.
- **B123:** The picture always matches the rules, also after switching off. Lanes catch fire and go out, the pool fills and drains, the rings fall into the pit, the spotlight moves, cases show what kind of weapon they hold and break, gates that open next turn show it, meat drops, and Memory Lane turns into its three arenas.
- **B124:** The stripes, a snare, spikes and rubble are easy to see on every floor.
- **B125:** The crowd jumps up and down while the roar is 8 or more, and sits still below that.

*B122 to B125 are decided: Tyler, 2026-12-30, "Menu and arenas are good", and yes to the plan for building them, the jumping crowd included. No rule, number, layout or starting place changes with them.*

**The legend in gold**

- **B143:** From the moment the player makes someone a legend, their figure is gold on the sand and on every page that shows the team. On the sand it gleams for a moment every two seconds or so. Once they have moved, they turn gray like anyone else.
- **B144:** In battle their clothes and armor are gold, on whichever side they stand. Rivals never turn gold, and neither does a champion of the player's who comes back as a rival.
- **B145:** The name box on the sand and the panels on their side of the battle screen are gold. The words stay easy to read.
- **B146:** The gold is still there after switching off, and gone with a new run. It changes no rule and no number.

*B143 to B146 are decided: on 2026-12-31 the decision was made to give legends a gold figure and gold panels, from [the page with this look](https://claude.ai/artifact/4YsiY1DDFEADGwifzx1zCB).*

**The old gambler** ([his lessons](arena/TUTORIAL.md))

- **B111:** On an empty save, the old gambler greets the player before the house choice and asks if they are new. "Teach me" turns his lessons on, "I know it all" turns them off. This takes the place of the page "Before you begin".
- **B112:** While he is turned off he gives no lesson in any run. Options has a row for him: on, off, or reset, which is the same as "Reset tutorial" (B147).
- **B113:** Each lesson comes the first time its moment arrives, and never a second time, also after the game was switched off or a new run began. Once all were given he is silent. Only a reset brings them back.
- **B114:** One lesson comes as the player's turn begins, and at most one more later in that turn, after someone has gone somewhere. Two never follow each other at once, except that on the turn that has the goal, the lesson on what the arena holds may come right after it. No more than two come when a screen between bouts opens.
- **B115:** A lesson that has to wait is dropped for now if its moment has passed. It counts as not given.
- **B116:** No lesson comes up while the rivals act, except a kneeling captain's.
- **B117:** The lesson on the thumb comes before turn 3's first move at the latest.
- **B118:** Start ends a talk at once, and the lesson counts as given.
- **B119:** A save from version 1.0 still loads with all it knew. Its owner is asked the same first question when the next run begins.
- **B120:** Every number he names is the rule's. In the Crowdpleaser's house he holds back each lesson that isn't true there.
- **B121:** Every line of his fits its box, and his face and box leave the roar in sight.

- **B156:** If several lessons are due at once, a boss or a house goes first, then danger, then what is new on the sand, then tips. On a bout's first turn the later place is kept for bracing until he has told it, and only danger may take it.
- **B157:** The lesson on pillars comes as the first turn begins in an arena that has them, before anyone walks. The one on the roar comes on turn 2 and also says that it sinks. Those on a Trapper, an Enchanter and a Hexer come when the player moves one.
- **B158:** The lesson on the crowd's wish comes on the road map, which shows the wish. The one on legends comes before the player chooses who.
- **B159:** When the Collector's first case is full, a lesson says that it is why they hit harder, and that Smash or a critical ends it. It is new for saves from 1.1 too.
- **B160:** In a bout and on the road map his face is no larger than two tiles by two, on the corner of his box. On the other screens it is large.
- **B161:** The guide calls bracing by the command's name, and says what a full case adds: 1 damage in the first circuit, 2 from the second on.

*B111 to B121 are decided: Tyler, 2026-12-31, picked "Build all of it" for the page with all his lessons and these rules.*

*B114 was changed and B156 to B161 were decided on 2027-01-01, after version 1.1 was played. Until then two lessons could come in a row, and some came on top.*

**Faces and looks** ([where each picture comes from](ART.md))

- **B128:** Every fighter, captain, boss and patron shows the face that was picked for them wherever the game shows a face. A captain has the same face as a rival and after joining you.
- **B129:** After the house, the player chooses whether the noble is a man or a woman, and sees the face of each. Each house has two faces of its own. The choice survives switching off, and a save from an earlier version still loads.
- **B130:** Trappers, Surgeons, Hexers and Enchanters have figures of their own on the map and in battle, on both sides, in that side's colors.
- **B131:** Someone on the player's team who has a second class shows the picked figure of their first class, on the map, walking and in battle. A rival never does.
- **B132:** A look changes pictures only. Hits, damage, range and movement stay the same.
- **B133:** Every look works with every weapon its class can hold, near and far, for a hit, a miss, a critical and being hit, and without a weapon.
- **B134:** A build without the folder of community pictures works as before, with the original's pictures.
- **B155:** Wherever the game shows someone's small face, it is a close-up of their picked face: the same dots as in the large one, neither drawn anew nor made smaller. Everyone with a community face has one, so all are of one kind.

*B128 to B134 are decided: Tyler, 2026-12-31, picked "Build all three steps" for the plan with these rules, after picking each picture. The faces (B128, B129) come first, then the map, then battle.*

*B155: 2026-12-31, the decision was made for close-ups for everyone, since about ten of the artists' small faces were hardly more than dots for eyes, and not all may be redrawn.*

**The title and the opening menu**

- **B135:** The game opens on a title of its own, after the original's warning and its makers' names: the name of this game, the Colosseum at dusk, and "Press Start". It stays until the player presses something. The original's opening film, title and parade of classes never show.
- **B136:** Start or A on the title opens a menu: Continue, New run, Champions, Unlocks, Options and, at the bottom, Credits. Continue is only there while there is a run to go on with. The coin starts on the first row.
- **B137:** Continue brings the run back exactly where it was. New run starts one. If that would end a run, the menu asks first, with the coin on "No, wait", and nothing is lost until the player says yes. Holding Select while pressing Start on the title still goes past the menu, straight into a new run, without asking.
- **B138:** Champions, Unlocks, Options and Credits open, and closing them comes back to the menu on the same row. B leaves the menu for the title, and leaves the question for the menu.
- **B139:** What is changed in Options from the menu holds in the next run and after switching off.
- **B140:** The name on the title is a drawing of its own, made from one line of text. Another name changes that one file and nothing else.
- **B141:** Credits opens a screen that says for each thing we use what it is and who made it, and no more. It is as long as it has to be, and Up and Down move through all of it. Everything on it fits its place.
- **B142:** The screen shows what is in `game/credits.txt`, and everyone in that list is named in the readme's Credits too, except the creator of this game, who is only named in the game.
- **B147:** Once the old gambler has given a lesson, New run shows its own rows first, with "Reset tutorial" among them. It makes him forget all he has said and turns him on, so every lesson comes once more. Nothing else changes, and a line below says so. While there is nothing to reset, the row isn't there.

*B135 to B140: Tyler, 2026-12-31, said "Menu and arenas are good" to the playable drawing of both, and "Title screen no gambler, just the options". The question before a run ends was in that drawing. The rest is Claude's proposal.*

*B141 and B142: Tyler, 2026-12-31, "In the main menu of the game, we have a section at the bottom called credits, and clicking opens a screen with all assets used and credited correctly", and "Keep it brief, asset and who it was made by". On the creator: "Sure, you can put tilernap as the creator." One list for the screen and the readme is Claude's proposal.*

*B147: 2026-12-31, the decision was made that the save keeps what was mentioned, that the lessons stop once all were given, and that a button only resets them. It took the place of a box that turns the tutorial on or off for one run.*

**The list of all runs**

- **B151:** A run that ends, and counts for the bar (B71), goes on a list: won or lost, its number, the house, how many of the nine bouts were won, the noble's face, level and weapon, the others with their levels, who fell, who the last bout was lost to, and how many captains were spared. A run given up after at least one win counts as lost, and says so.
- **B152:** The hall of champions and the list are two sides of one screen. Left and Right turn it, from the opening menu and from the page of the team. Both names stand on top, and the one that is up is lit. The top of the list also has all wins and losses, with those from before there was a list.
- **B153:** The newest run comes first, and the last 220 stay. A won run has a blue W, a lost one a red L.
- **B154:** The list holds after switching off. If one run in it is damaged, only that one can't be read. What else is saved never changes because of it.

*B151 to B154 are decided: a list of every run beside the hall, with a blue W or a red L and its basic numbers. The decision was made to turn to it with Left and Right.*

**In a fight**

*B79 to B92 are the working rules in [LOW_BLOWS.md](arena/LOW_BLOWS.md) and [CROWD.md](arena/CROWD.md). Off balance (B86) is in on trial.*

- **B79:** The player's whole team acts, in any order, then the rivals' whole team. Both teams start within reach of each other. *Proposal, 2026-12-30:* on the first turn, a rival who can reach nobody stops where none of the player's team can attack them, if there is such a tile.
- **B165:** A rival whose go begins on the thing they want (the Collector on a weapon, a rival on the crowd's gift, or a rival without a weapon on one) picks it up, and then goes on as if their go had just begun.
- **B166:** When a rival weighs an attack, the player's chance of a critical counts in what hits back: as more damage, and as the risk of falling to it.
- **B80:** Damage is the attacker's power plus the weapon, minus the target's defense, or resistance for magic, and never below 0. The forecast shows damage and the chances to hit and to land a critical before the player commits.
- **B81:** An attack can miss, and a miss does nothing (Tyler, 2026-12-30: "You should be able to miss."). There is no graze. The chance is the game's own, from [the library](library/stats.md) (Tyler: "let's lean on the FE feeling for hit and miss % to start"): the weapon's hit plus twice the attacker's skill, minus twice the target's speed, with 15 more for the winning weapon of the triangle and 15 less for the losing one, kept between 0 and 100. The game rolls it its own way, so a shown chance above 50 lands more often than shown. An attack on someone off balance, held or frozen always hits, and so does a critical paid for with roar.
- **B82:** An attacker at least 4 faster than the target strikes twice.
- **B83:** Each fighter hits back at most once during the other side's turn. A fighter off balance, or out of reach, doesn't hit back at all.
- **B84:** A fighter can brace in place of attacking. The next hit on them is halved and can't unbalance them. No hit is halved more than once, whatever else applies.
- **B85:** The weapon triangle is the game's own: sword beats axe, axe beats lance, lance beats sword, and the same for the three kinds of magic.
- **B86:** A solid hit knocks the target off balance if the attacker's weapon beats theirs, or if the target stands between two of its enemies on opposite sides. Off balance, they can't hit back, and the next blow on them is 30 points likelier to be a critical. It starts once that exchange is over, so the same fighter's second strike doesn't gain from it. It ends when they are hit or when they move, and it works the same on both sides.
- **B87:** A critical deals double damage. The chance is the fighter's skill plus what class, weapon and past add, and never above 75% unless roar is paid. For the player's fighters the ceiling is 40% until they reach level 6.
- **B88:** For 3 roar, the player makes one attack on a rival who is off balance a certain critical. It earns no roar for being a critical. Rivals can't buy one.
- **B89:** Once a turn, with the roar at 4 or more, the player pays 3 for an encore: a fighter who has already acted acts again. Nothing raises that to more than one a turn, and nothing makes it available below 4.
- **B90:** A fighter whose weapon is knocked loose fights on with 4 less attack. A disarmed archer can't shoot.
- **B91:** A Trapper hides a snare (3 damage, held for a turn) or spikes (9 damage) within 3 tiles, one a turn and three out at most, and can still attack. An Enchanter or a Hexer does their trick in place of attacking. Rivals can't see a trap.
- **B92:** The third different trouble on a rival undoes them: 14 damage, 2 roar, and they start clean. Until rivals with tricks are designed, the player's fighters never come undone.
- **B99:** A fighter can trade places with a teammate beside them (proposed, in place of Rescue).
- **B93:** The fixed damage of traps, fire and undoing grows with the circuit. The amounts are not set yet.

**On the sand**

- **B13 to B15:** *Out of version 1: shoving. The old wording is in [CROWD.md](arena/CROWD.md).*
- **B16:** The floor acts once a turn, after the rivals, and every change is striped on its tiles a whole turn before it happens. A rival ends on a marked tile only if it is their only way to attack and the attack is worth more than what the floor will do to them. They die for an attack only if it has a fair chance to bring down the noble. Whoever can't get off the marked tiles strikes all the same. *Proposal, 2026-12-30:* harmless changes are shown a turn before too: Memory Lane has four red corners around the part that changes, and the box about a tile there says so.
- **B17:** Each arena can be crossed by both teams in every phase, or becomes crossable the turn after.
- **B18:** A fallen unit's weapon stays on its tile with the uses it had. Any player fighter who ends a move there can take it. One of the player's own whom the crowd saves keeps theirs (a proposal, after the playtest of the first circuit). *Proposal, 2026-12-30:* attacking from that tile leaves it there, because Take is in the menu as well.
- **B19:** Each bout type ends when its own win condition is met.
- **B167:** With full hands, Take shows a list of what the fighter carries of the same kind: weapons, or items. The one picked trades places with the one on the sand. It is free, like Take, and B goes back with nothing changed. What was put down lies there as the player's own: rivals leave it, and it is back after a win. The Collector may still put it on show, and then it is gone. A weapon that the player's own put down doesn't count as found on the sand for the Thief, the Scavenger or the unlocks. Ending a move there with full hands changes nothing: it stays, or leaves the arena in the Collector's fight.

**The day between**

*B20 to B24, B57, B62 and B65 follow the levels draft in [REWARDS.md](arena/REWARDS.md). The class step may change them.*

- **B20:** After each won bout every living fighter, wounded or not, gains the same fixed exp, whatever they did in it.
- **B21:** Each level-up raises health and three stats, skipping any at its cap.
- **B22:** A fighter who reaches the first class level promotes at once, and the player picks from two or three unlocked classes. That is level 4, so only a fighter with a lesson has one for the first boss. Everyone else picks right after it (Tyler, 2026-12-31: "We should make it so you need to pick training to hit the evo before first boss though").
- **B23:** A fighter who reaches the champion level promotes at once, and the player adds one of the classes that fighter turned down at the first promotion. Four powers are smaller as a second class: a Paladin rides half as far, an Assassin acts again once a fight, a Swordmaster's criticals only double, and a Necromancer raises only someone beside them. Becoming a legend in that class brings the whole power back.
- **B24:** Every fighter's exp to the next promotion, the classes it can offer, and all deeds with progress can be read at any time.
- **B25:** Doing a deed can grant its epithet at the end of the bout, up to two per fighter. The crowd gives at most one name a bout, for the rarest deed done in it, and none in the bout right after.
- **B26:** Every purchase shows its price first. One the player cannot afford is refused and nothing changes.
- **B27:** *Dropped with upkeep.*
- **B28:** Each fighter carries at most two weapons, one item and one charm. The rack holds four spares. Everyone starts with a steel weapon, and a fighter with no weapon and no coins gets a free training weapon, 3 weaker than steel.
- **B29:** After a won bout, coins equal the circuit's purse plus one for each point of roar left. A lost bout pays nothing. Coins do not carry over to the next run.
- **B30:** Everyone recovers a third of their health each day.

- **B68:** The road map shows the kind of reward for every fight. After a win the player is offered three of that kind and keeps one. At least four of a circuit's six routes reach a recruit before its big bout, and the player names the reward kind for a big bout before it starts.

- **B70:** After each won bout the player takes one rest action on top of the reward: recruit, train (one lesson for one fighter) or patch up (everyone at full health, no wounds). Recruit offers one roll of three random fighters, and the player takes up to as many as there are empty places. A recruit's level and gear come from a fixed table by stage.

**Freedom**

- **B31:** *Dropped. Freedom can't be bought.*
- **B32:** *Dropped, for the same reason.*
- **B33:** Winning the last bout ends the run in freedom for the noble and every teammate still alive. *Proposal, 2026-12-30:* the last page names the dead of the run too, up to eight, and says that they fell.
- **B34:** *Parked: the uprising ([why](arena/RUN.md)).*
- **B35:** *Dropped. Nobody is left behind any more.*

**Between runs**

- **B36:** Unlocks survive losing, starting a new run and turning the game off.
- **B37:** An unlock can be used in the run where it was earned, except a house or a noble's past, which are picked at the start. What a run opened is shown on its last pages, never between fights.
- **B38:** Everything locked is listed with what opens it, and the progress so far.
- **B71:** Each fight won adds one point to the unlock bar, and a run that ends after at least one finished fight adds two more, won or lost. The bar opens the steps in PROGRESSION.md in order.
- **B72:** Doing a challenge in PROGRESSION.md opens its reward for good, even if the run is lost.
- **B39:** The fighters on a winning team, but not the noble, enter the hall. It keeps twelve, and the thirteenth replaces the oldest.
- **B40:** A run can be suspended at any point and resumed exactly.

**Champions and patrons**

- **B43:** At most once a run, a blood bout can be a team led by a fighter from the hall, with the name, face, class and epithets they had.
- **B73:** Each big fight's boss is picked from the ones BOSSES.md allows there, never repeats in a run, comes no earlier than its place from easy to hard (Tyler, 2026-12-31: "rank them and the easy ones come earlier"), and is shown on the road map with its rule from the circuit's first day.
- **B74:** Against the Collector, a weapon lands every turn from turn 2 to turn 6 on a tile marked the turn before, nearer the player's team at roar 5 or more and nearer the Collector below. It is never further from the player's team than the Collector is, unless nothing nearer is free. Each weapon the Collector takes raises their damage, up to five. A critical on them knocks out the newest.
- **B75:** In the Beast Pit, two beasts start, two enter on turn 3 and two on turn 5, and the fight is won when all six are down.
- **B76:** A downed Twin gets up at full health at the start of the player's next turn unless the other is down too. Only the first down of each pays roar. *Proposal, 2026-12-30:* a Twin downed on the rivals' own turn stays down through the player's next turn, and gets up as the one after begins.
- **B77:** The Favorite's own meter changes as BOSSES.md says. At 4 or more the Favorite acts twice on the next rival turn, and 3 is taken off.
- **B78:** The Old Champion has the class, powers and gear that the best fighter of the last winning team, never the noble, had at the end of that run. Without such a fighter this boss never appears.
- **B44:** A returning champion shows the laurel on the map and on their name card, and nobody else does.
- **B45:** A returning champion is scaled to the circuit, and is stronger than their team by the amounts in PROGRESSION.md.
- **B46:** A patron's deal is shown in full (goal, prize, cost) before the bout, and declining it changes nothing.
- **B47:** An accepted deal applies its extra difficulty in that bout. Its prize or penalty is applied at the end, never both.
- **B48:** One quarters upgrade can be chosen per run, from those unlocked.
- **B49:** A charm has its effect only while a fighter carries it.
- **B94:** The team holds at most three Chants and never the same one twice. Each works as [CHANTS.md](arena/CHANTS.md) says. Where two discounts apply, only the bigger one counts.
- **B95:** Pasts are counted when a fight begins. Two fighters who share one have its small bonus, three give the whole team its big one as well, and a fourth adds nothing.
- **B96:** A relic never breaks and can't be knocked loose. Relics come only from elites and are never sold.
- **B97:** Each item in a reward rolls its tier by the table in [REWARDS.md](arena/REWARDS.md) for that fight. Every item in an offered pack can be used by someone on the team, except for the Beastmaster, where one item fits the Lord.
- **B98:** A Vulnerary heals a third of the user's health, three times. A new one refills the one a fighter holds.
- **B50:** The team never has more than four people, noble included, or five with the extra bunk, and at most four fight.
- **B53:** Every rest sells vulneraries and a steel weapon, plain tome or Heal staff for every weapon type, and costs no rest action. The bigger shop comes before bouts 3, 6 and 9, and adds other weapons, consumables, Chants and mending. Charms and relics are never sold.
- **B54:** Each circuit has exactly one blood bout, and at least one route avoids it. *Proposal, 2026-12-30:* the Crowdpleaser's first circuit has none (B100).
- **B55:** A team of a given type always holds at least two of its signature fighters, and two teams of one type in a run are never identical.
- **B56:** A scratch team stays within its circuit's points budget and the limits in TEAMS.md.
- **B57:** After the second boss (bout 6) is beaten, the player makes one fighter on the team a legend, the noble included, and picks which of their two class powers becomes its legend version (Tyler, 2026-12-30: "Can we have you choose a single unit to be legend after 2nd boss?"). It costs no level and no epithets. A run has one legend: if they die or leave, nobody takes their place, and recruits never are one. *Proposal, 2026-12-30:* a legendary Great Knight's charge does full damage to the first in the line and half to those behind, and never downs both Twins.
- **B58:** An untrained fighter loses a plain one-on-one against the first boss. (Until 1.1 it was any gladiator beside that boss. They got weaker, see [TRAINING_AND_BOSSES.md](arena/TRAINING_AND_BOSSES.md).) A legend downs an ordinary circuit 1 gladiator in one hit. Fight 1 rivals are weaker than ordinary, see B67.
- **B59:** Every circuit 3 road map has a fight that includes ordinary circuit 1 gladiators at their old strength.
- **B60:** Becoming a first class, champion or legend shows the old and new numbers side by side.
- **B51:** Each trouble (held, burning, frozen, shocked, cracked, blinded, lured) does the same thing whatever caused it: a trap, a class trick, a weapon or an item.
- **B52:** *Dropped. Tempering needed 16 kinds of item, and the packs and charms leave room for 4.*

**Houses**

- **B61:** The Warlord's noble has the bonus in HOUSES.md for each empty place on the team when the bout begins, and none with a team of four. It doubles from the day the noble becomes a champion. They may start with two, one or no fighters.
- **B66:** The player picks the noble's weapon at the start of a run, in every house.
- **B67:** One setting scales the health, attack, speed and defense of every fight 1 rival. It starts at 0.65 of an ordinary circuit 1 gladiator or captain. *Proposed 2026-12-30, after the first playtest: on top of that, every ordinary rival in all nine fights has half again the health and three quarters of the attack ([numbers](devtools/STURDY_SIMS.md)). That makes fight 1 harder, so its setting is 0.5 instead of 0.65.*
- **B62:** A teammate in the eight tiles around the Standard Bearer's noble when a hit lands, theirs or a rival's, has all the noble's class powers too, but never a legend version. The same power twice does nothing. A power used once a turn is once for the whole team, and one used once a fight is once each. *Proposal, 2026-12-30:* the stat screen of whoever shares the powers says which.
- **B69:** No fighter gains more than one extra lesson a circuit from any source.
- **B63:** The Beastmaster is only ever offered beasts. Beasts cannot carry weapons, items or charms. A beast eats a weapon at a break, by ending its move on one, or from the noble beside it. The weapon is gone.
- **B64:** Eating heals a beast for a third of its health, and its claws follow the best weapon it has eaten, by the table in HOUSES.md.
- **B65:** At level 4 a beast takes a form from the last three different foods it ate, or Brute if it ate nothing. At level 6 it adds another food from its belly. The table in HOUSES.md says which weapon is which food.
- **B100:** The Crowdpleaser's team has no health of its own. Hits and spending come out of one shared bar, which carries over between fights, and the run ends when it is empty. The amounts are in [CROWDPLEASER.md](arena/CROWDPLEASER.md). *Proposal, 2026-12-30:* no page or line shows anybody's health in numbers. Where a number helps, it says how hard a hit they shrug off. And the first circuit has no blood bout.

**Build**

- **B41:** One command turns a clean US ROM and the repo into the hacked ROM, and refuses a wrong ROM.
- **B42:** A new version of the hack keeps the unlocks of an older one.

## 4. Architecture

```
          +--------------------- one run -----------------------+
new run ->| roads  -> bout (arena + type + school) -> verdicts   |-> freedom or death
          |    ^                                       |        |         |
          |    +------------ the day between <---------+        |         v
          +-----------------------------------------------------+   permanent record
                                   ^                                      |
                                   +------------- unlocks, hall ----------+
```

| Part | Job | How sure we are |
|---|---|---|
| **Tables** (text files in the repo) | Fighters, classes, arenas, bouts, schools, prices | Sure. The siege prototype works this way |
| **Bout builder** | Fills an arena from the tables and the run's seed | New. The game builds units from short records we can write at run time |
| **Arena machinery** | Fire, falling pillars, flooding, gates, a floor that drops away | Likely. The game has timed fire, arrow and gas traps and tile changes. The prototype changed tiles mid-battle |
| **Fight rules** | Hit and miss, one hit back, Brace, off balance, sure criticals | Likely. All inside the damage calculation, which the prototype already changed for skills |
| **Encore** | A second action for roar | Likely. The game's dancers already give someone a second move |
| **Tricks and troubles** | Hidden traps, enchanted weapons, curses, several troubles at once | Medium. The game has mines and light runes, but keeps one condition per unit, so several need our own storage |
| **Rivals who plan** | Set someone up and finish them, and step off a marked tile | **The hard part.** The computer has to pick its order of moves, not only its targets |
| **Shove** (not in version 1) | A command, and enemies who use it | The command is likely, enemies who shove well is hard |
| **Roar and verdict** | Meter on screen, a stop when someone falls | New. The choke point is the game's one function that kills a unit (`UnitKill`) |
| **The day screen** | Rewards, rest action, shop | Likely. The prototype's evening menu is the same kind of screen |
| **Chants, pasts, mastery** | A few bytes for the team and each fighter | Sure, the same way as epithets |
| **Epithets and lessons** | A few bytes per fighter. Levels and exp use the game's own | Sure. The game's support counters are saved with each unit, and the prototype already stores training there |
| **Permanent record** | 644 bytes | Likely. Room checked in the source, see PROGRESSION.md |

**Limits read from the source:** 51 player units and 50 enemies saved, 64 traps on a map, stats up to 31 and health up to 63.

## 5. Stack and why

- **Base:** Sacred Stones (US). Tyler's file is known to be clean, and patches already work on the phone.
- **C on the fireemblem8u decomp's headers, built by one Python script.** Proven by the siege prototype, with scripted tests that play the real game in mGBA. We would reuse the method and copy pieces over deliberately, not merge the prototype.
- **Delivery:** a UPS patch in the project files, as before.
- **Not using the C-SkillSys add-on for now.** Our skills are few and odd. Its setup is heavy.
- **Art:** the game's own portraits, animations and tiles, plus small tiles of ours for the arenas. New drawing for champion outfits and a few class gaps comes later ([looks.md](arena/classes/looks.md)).

## 6. Milestones

- **M0: Setup** - hooks, pre-commit, CI, docs skeletons, one passing test
- **M1: Build and one empty arena** - B41
- **M2: The first real fight** - B6, B7, B9, B11, B16, B19, B79 to B92. One fixed fight on the Colonnade, with a Lord and three beginners against a captain and four rivals. What is in and out is in [SIGNOFF.md](SIGNOFF.md). **Stop and decide here:** if this fight isn't fun, nothing around it matters. It could also be a spike, if Tyler declares one.
- **M3: One circuit** - B1 to B5, B8, B10, B12, B17, B18, B26, B28 to B30, B40, B50, B53, B54, B67, B68, B70, B73, B74. Three bouts with the first boss, the road map, rewards, the rest action, the shop
- **M4: Builds** - B20 to B25, B49, B51, B57, B58, B60, B69, B93 to B99. Levels, classes, epithets, pasts, packs, Chants, charms, relics
- **M5: A whole run** - B33, B46, B47, B55, B56, B59, B61 to B66, B75 to B77, B100. Nine bouts, team types and scratch teams, the five arenas and the boss stages, patrons, the houses finished by then, the way out
- **M6: Progression** - B36 to B39, B42 to B45, B48, B71, B72, B78. Unlocks, the hall, returning champions, the Old Champion, quarters
- **After version 1: Art** - B101 to B104 first, the crowd's moments. Then B128 to B134, faces and looks. Then B143 to B146, the legend in gold
- **M7: The rest** - more arenas, bout types, vows and testimonies

## 7. Open questions and risks

**Waiting for Tyler:** git, and the status line. What can wait until the first fight has been played is listed in [SIGNOFF.md](SIGNOFF.md).

**Risks**

- **Rivals must handle the floor and plan a turn.** If they stroll under a falling pillar, the arenas are a joke. If they can't set someone up and finish them, off balance only works one way. Test both in M2.
- **The roar could be a chore.** It must follow from playing boldly, not from ticking boxes. Few rules, all visible.
- **Snowballing, and its opposite.** Good runs earn about double, and with four people one death is a quarter of the team. Middling recruits at the team's level push back on the second. Nothing pushes back on the first yet, except that coins buy little. It may not be enough.
- **Too much for one screen.** Roar, verdict, demand and next hazard have to fit on 240 by 160 pixels beside a full map.
- **Repetition.** Five arenas, five boss stages and nine bouts a run to start. Team types, bosses, flips and twists must carry the variety.
- **Scope.** Big for a hobby hack. M2, M3 and M5 are each a playable place to stop.
- **Interesting is not the same as balanced.** Builds that click can break the game. In a private roguelike that is mostly fine, as long as no one build wins every run.
- **A symbol on the name card** needs a spare corner in a crowded window. Mock it up before M6.
