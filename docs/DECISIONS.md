# Decisions

<!-- Significant decisions only. Newest on top. -->

## 2027-01-01 - One lesson at a time, at its moment

- **Decided:** in a bout the gambler gives one lesson as the turn begins and one later in it, never two in a row. Only what the arena holds may follow the goal (B114, B156 to B161)
- **Why:** version 1.1 was played, and lessons came at odd times. The goal and the roar used up turn 1, so the rest waited and came at some unrelated moment
- **How:** each lesson has its own moment, and danger goes first. The first turn's later place is kept for bracing. His face is small over the map. A new lesson explains the Collector's full cases
- **Price:** moments that pass quickly, such as a gift in the air, are missed more often and come in a later bout
- **Rejected:** more lessons a turn, which is the pile again; saying a lesson late rather than waiting for its next moment

## 2027-01-01 - The enemy AI is repaired, not rebuilt

- **Decided:** four repairs. Rivals pick up what they stand on before they choose (B165). The Collector's weapons never land behind them (B74). Rivals count what the floor will do to them, and die on it only to bring down the noble (B16). They count the player's criticals in what hits back (B166)
- **Why:** in 96 measured fights the Collector froze on a weapon under their feet three times, and turned their back on the fight for one behind them in 36 of 218 turns. The rest of the AI held up, so a new one wasn't worth it
- **Stays:** the Collector goes for a weapon before anything else, even into fire. That is how they are lured
- **Rejected:** changing criticals themselves. Landing one is what the crowd cheers for

## 2026-12-31 - Full hands can swap with the sand

- **Decided:** with full hands, Take opens a list of what you carry, and the one you pick trades places with the one on the sand. For weapons and for potions (B167)
- **Why:** Take only said "Your hands are full", so a better weapon on the sand was out of reach
- **How:** what you put down is marked as put down. So it comes back after a win, and a Thief can't put their own weapon down and pick it up for the bonus every turn
- **Rejected:** weapons only, since full hands would then mean two things

## 2026-12-31 - Small faces are close-ups of the large ones

- **Decided:** close-ups for everyone in the health box and wherever else the game shows a small face (B155)
- **Why:** about ten of the 64 small faces were hardly more than dots for eyes. The Warlord woman's was the worst, and her artist doesn't let others edit it
- **How:** 32 by 32 dots are cut from the large face, and nothing is drawn anew. `close` in `tables/faces.toml` says where. This reads the artists' terms so that showing a part of a face is not editing it
- **Rejected:** touching up nine by hand and picking a new Warlord woman; replacing her alone, which leaves nine plain ones; close-ups for a few, which would look like two different games

## 2026-12-31 - Files are named for what they hold

- **Decided:** to do the save fix and the tidy-up of [the code review](reviews/code-review-1.1.md) before the playtest of 1.1
- **How:** a fix goes into the file of the thing it fixes, and its test into that thing's test file. What another file calls is declared once, in a header. Both rules are in `game/README.md`
- **Why:** `fixes2.c` to `fixes5.c` and `join1.c`, `join4.c` said when their code was written, not what it does. 23 copied prototypes could go stale, and two already differed from their function
- **Rejected:** leaving the old files and only adding no new ones. The old names would stay the place to look, and to add to

## 2026-12-31 - The picked figures in battle

- **Decided:** each picture. Also for the classes that the original draws only as a man or only as a woman: a Crusher, Spear, Rogue, Berserker and Warrior who is a woman, a Valkyrie who is a man, and the noble with a sword as a man. Those are worn from the start and by rivals too, in red. A woman who is a Necromancer keeps the original's figure (B130, B131, B133)
- **How:** the animations stand behind the original's 201 in a longer copy of its table. The build turns the artists' own files into the game's format. The look is chosen when a fight begins, so no class number is spent
- **How:** the artists' files hold one set of colors. The other side's is made by trading the cloth's colors, pair by pair, in `tables/looks.toml`
- **Proposed, decided by merging:** a Wyvern Lord with a sword shows the original's figure, since the picked one only has a lance. Someone without a weapon whose artist drew no such pose stands as if they had one. Capes hold still while someone waits
- **Proposed, decided by merging:** women have the original's own woman's figure in battle too, as on the map
- **Rejected:** taking over the original's animations, which would lose them for rivals and for builds without the pictures

## 2026-12-31 - The legend is gold, and only the legend

- **Decided:** legends get a gold theme, on the figure and the panels. That is the figure on the sand and in battle, the name box and the battle panels
- **How:** only colors change, never a drawing, so it works with the original figures and the community's alike
- **Rejected:** gold for the figure alone, without the panels
- **It replaces** the older idea in [looks.md](arena/classes/looks.md) that a second class of Hero, General or Sage lends gold. That was never built, and would need another color

## 2026-12-31 - A list of all runs beside the hall

- **Decision made:** a list of every run with a blue W or a red L and its basic numbers, turned to from the hall with Left and Right (B151 to B154). Rejected: a row of its own on the opening menu, which would have made all rows lower
- **How:** each run has its own 32 bytes and check sum in the place of the original's second and third game, which we never use. So a damaged one costs only itself, and the record of unlocks is never at risk. Rejected: adding it to that record, where only about 23 runs would have fit
- **Also decided:** a run given up after a win is an L, as the bar already counts it

## 2026-12-31 - The picked figures on the map

- **Decided:** each picture, and that rivals keep the original figures. Trappers, Surgeons, Hexers and Enchanters look new on both sides, since the original has no such class (B130, B131)
- **How:** the look is chosen each time a figure is drawn, from the class, the first class and whether it's a man or a woman. No class number is spent on it, and a save doesn't know about it
- **Proposed, decided by merging:** women have the original's own woman's figure where it draws one. That goes for rivals too, and for captains on the road map
- **Rejected:** a class number for each look, since all 127 are taken

## 2026-12-31 - A face for everyone, and the noble is a man or a woman

- **Decided by Tyler:** every one of the 64 faces, picked one by one. And on a card, "Build all three steps": faces first, then figures on the map, then in battle (B128 to B134)
- **How:** new faces stand behind the original's 172 in a longer copy of its table. A captain's face belongs to the person, so it is the same on both sides
- **Decided by Tyler:** "We credit them for sure in the readme near the bottom." The names are there, and [ART.md](ART.md) says who made which
- **Decided by Tyler:** "That's fine" to four shades of the Standard Bearer's small picture, a man, being shown in the nearest one. His artist doesn't list it as free to edit. No other such face is changed at all
- **Proposed by Claude, Tyler decides by merging:** the choice is a screen of its own after the house, a woman first, and says that only the looks change
- **Rejected:** taking over the original's faces, which would lose them for builds without the pictures

## 2026-12-31 - The title and the opening menu

- **Decided by Tyler:** "Can we do a custom menu for the game at the beginning?", "Title screen no gambler, just the options", and "Menu and arenas are good" to the playable drawing of both (B135 to B140)
- **Decided by Claude:** the drawings are kept as letters in `game/pictures/`, written by the scripts in `devtools/title/`, so the build and its checks need no fonts and no numpy. Rejected: drawing them in the build
- **Decided by Claude:** the name of the game is a file of its own, because it will change
- **The font of the lettering** is Cinzel, under the Open Font License, which lies beside it

## 2026-12-31 - The arenas get their own look

- **Decided by Tyler:** "Menu and arenas are good", to pictures of all ten, and then the plan to build them, with a crowd that jumps from 8 roar on (B122 to B125)
- **How:** the rules keep their own map of plain sand, water and lanes. The picture of a tile is picked at the moment it is drawn. So rims, cliffs and footprints need no new rules, and old saves still work
- **The painter is part of the build** (`game/tools/scenes.py`). No tile of the original game is cut out any more
- **Rejected:** one kind of tile for each picture, which every rule about sand would have to know
- **Rejected for now:** fire and water that move. They change once a turn

## 2026-12-31 - Training brings the first class sooner, and easier bosses come first

- **Decided by Tyler:** "We should make it so you need to pick training to hit the evo before first boss though", "Yeah we may need to scale bosses. We could also rank them and the easy ones come earlier", and then the plan in [TRAINING_AND_BOSSES.md](arena/TRAINING_AND_BOSSES.md)
- **So:** the first class is at level 4 in place of 3. The Collector comes first, the Favorite or the Beast Pit second, the Twins or the Old Champion last. The first boss's team gets weaker
- **Rejected by Tyler:** training alone with the bosses left to chance, and neither
- **Known price:** the first big fight always has the same boss until 1.2 brings more

## 2026-12-31 - Community portraits, read from a folder outside the repository

- **Decided by Tyler:** "we're gonna use community art for the gambler this is rough", and then the pick: H, a grey-haired mercenary by Eden
- **How:** the build takes the untouched sheet from a private folder (`--art`). The repository only has the artist's name. Without the folder it uses our own drawing, so GitHub's checks still build
- **Why:** the repository is public, and much community art is edited from the original game's
- **Rejected:** the sheet, or letters made from it, in the repository

## 2026-12-30 - One legend a run, picked after the second boss

- **Decided by Tyler:** "Can we have you choose a single unit to be legend after 2nd boss?", and then "Only move the legend" out of two plans. Classes stay at levels 3 and 6
- **Rejected by Tyler for now:** both classes coming from bosses too. The first two bosses would have to be a quarter weaker
- **Proposed by Claude, Tyler decides by merging:** the noble can be the legend, nobody replaces one who dies, and recruits never are one. Epithets keep their skills
- **It replaces** level 9 and two epithets, which was never Tyler's rule

## 2026-12-30 - How the crowd's moments look

- **Decided by Tyler:** "Yes, build it", to drawings of a thumb, a roar meter with a bar, a kneeling captain, and earned roar on the battle screen (B101 to B104). Tyler on the last: "I want in the battle screen if you earn roar for it to display there very briefly after the fight"
- **Decided by Tyler:** Claude may draw. "I don't wanna publish to FE universe so don't worry about that." And: "Fable reviews the art first too for obvious mistakes"
- **Decided by Claude:** the crowd's thumb has a gold cuff and the player's a blue one, because the two can disagree when a captain kneels
- **Decided by Claude:** the roar of an attack is counted as soon as its blows are over, still on the battle screen, so what it shows is what was counted. Rejected: working it out twice, which would go wrong with the next rule that pays
- **Drawings are written in letters** in `game/pictures/`, and the build turns them into tiles. Rejected: picture files, which can't be read in a pull request

## 2026-12-30 - The version 1 patch can be downloaded

- **Decided by Tyler:** "Make a brief installation section near the top, and provide the build file, but no instructions"
- **Then, the same day,** to Claude's look at how four similar hacks do it: "Yeah you can go e instruction then in the install section. Mention legally obtained copy too for safety. Keep it brief and professional". So the section has three short steps, which replaces the rule against steps in the readme
- **Claude's reading:** the build file is the patch, never a patched game or a ROM
- **Proposed by Claude, Tyler decides by merging:** the patch goes on the releases page and not into the repository, because a release can be deleted and the repository's history can't. Rejected: committing it, which would also mean switching off the checks that keep game files out
- **Known risk:** the patch holds some floor tiles of the original game, as the build copies them into our arenas

## 2026-12-30 - The working title is The Colosseum, and what the readme holds

- **Decided by Tyler:** "For now change the working title to the colosseum." It was The Roar
- **The readme gives no steps for installing or patching.** It only says that this is a romhack of Sacred Stones. Tyler: "I want to avoid getting the repo taken down"
- **Two screenshots are in the readme,** because Tyler asked for "a couple of cool screenshots". No other picture of the game goes into the repository
- **Proposed by Claude, Tyler decides by merging:** the steps for building the hack leave `game/README.md` too, and are kept in the private project files. Rejected: leaving them public, which is handier but is what the readme now avoids
- Files that the build makes keep the old name, because this changes no game code

## 2026-12-30 - How unlocks are kept

- **Decided by Claude,** under Tyler's "Go with your gut for now"
- **What outlives a run is saved in two copies,** and saving always writes over the older one. If the power goes out while saving, the other one is still whole. Rejected: one copy, which one bad moment could empty
- **Nothing in the record ever moves.** New fields go at its end, so a new version can read an old save (B42)
- **Everything locked is one row in one table,** with what it is and what opens it. The lists, the news and the locks themselves all read that table. Rejected: a rule of its own in each piece
- **The rows keep their order for good once a version is out,** because the save counts them by their place. New rows go at the end

## 2026-12-30 - How hard a whole run is

- **Decided by Claude,** under Tyler's "Go with your gut for now", toward Tyler's "Yeah 1/3 sounds okay for now"
- **Rivals are tuned first, a house's own numbers last.** Otherwise a wall in the middle of the run looks like a weak house. Only the Crowdpleaser's own number changed: a hit costs roar from a third of someone's health on
- **The Beastmaster stays as it is,** though the computer player wins least with it. That player never feeds a beast on purpose. Rejected: making the house stronger for a player who doesn't use it
- **Measured with a computer player in the real game,** and checked on seeds the tuning never saw ([WHOLE_RUNS.md](devtools/WHOLE_RUNS.md)). Rejected: going by the simulator alone, which has smaller boards and no stages

## 2026-12-30 - How the hack is put together

- **Decided by Claude,** under Tyler's "Go with your gut for now". Each can be changed later
- **Each piece is its own set of files,** and the build joins them. So several can be built side by side without touching the same file. Rejected: one big file per kind, which every piece would edit
- **Each arena takes the place of an original chapter.** The game then loads, saves and resumes it by itself. Rejected: one chapter whose map we swap
- **Arena tiles are cut from the player's own game when building,** so no game art is in the public repository
- **Our numbers live where the game kept its link cable data,** in memory and in the save. Link play is gone. A run is saved in two copies beside the game's own two, so switching off while saving can't ruin both
- **All names and addresses of the original game are in `game/symbols.txt`.** It is large, but no piece ever has to add to it. It holds no part of the game

## 2026-12-30 - Version 1 of the design is called good

- **Decided by Tyler:** "Sure let's call V1 good for now. Before building we need to figure out git"
- **What it answered:** whether the Collector can stay as it is. The sign-off list had been put to Tyler twice before, so we read it as yes to all of it: no shoving in version 1, no setting up and finishing alone, the first real fight as proposed, normal milestones, and a set-up or a paid critical always landing
- **Not done by it:** the status in `docs/DESIGN.md` is still `DRAFT`, because only Tyler changes that line. No code until then, and not before git is sorted
- **Alternatives rejected:** none named

## 2026-12-30 - Attacks can miss

- **Decided by Tyler:** "You should be able to miss." It answers the question of whether no missing at all is right
- **Why:** not given. The question offered "some luck back"
- **Alternatives rejected:** a graze for half damage in place of every miss, which all demos and simulations had until now
- **Also decided by Tyler, same day:** "Idk, let's lean on the FE feeling for hit and miss % to start". So the chance to hit is the game's own rule: weapon hit plus twice skill, minus twice the target's speed, 15 either way for the triangle, rolled the game's way. Claude's first proposal, about 80% against an equal and never under 50%, is turned down
- **Proposed by Claude, not decided:** attacks always hit someone off balance, held or frozen, and so does a paid critical. Luck, dodging ground and weapon weight are left out ([SIGNOFF.md](SIGNOFF.md))
- **Follows from it:** the simulator's results were all played with grazes and need a new run

## 2026-12-29 - Charms version 1

- **Decided by Tyler:** all eight charms outside the packs stay. Asked whether to cut or change any, Tyler said "Kk sounds good"
- **Still proposals:** where charms come from, which are in the first run, and the small print ([CHARMS.md](arena/CHARMS.md)). Nothing is simulated yet

## 2026-12-29 - Consumables version 1

- **Decided by Tyler:** the twelve consumables and what each one does: "Yeah let's try those out, they seem fine"
- **Still proposals:** their prices, which are in the first run, and the rules that keep them in line ([CONSUMABLES.md](arena/CONSUMABLES.md)). Nothing is simulated yet
- **Alternatives rejected:** none

## 2026-12-29 - No tests for document changes

- **Decided by Tyler:** "Yeah definitely no tests for markdown and doc changes"
- **Why:** GitHub gives private repositories a limited number of free test minutes, and about 60% of ours went on changes to documents alone
- **Exception:** the tests still run when `docs/arena/classes/data/` changes, because the fight simulator reads the class stats from there
- **Also, not decided by Tyler:** the tests run on Python 3.13 only, not 3.11 as well. Claude's call, because both versions ran the same tests. Easy to undo

## 2026-12-29 - Steel is the floor, no poison, and a shop for basics

- **Decided by Tyler:** "Relics are in a good spot." "Take poison weapons out." Packs shouldn't be useless: "Once in a while is okay but not consistently." The shop has vulneraries and basic weapons, "so that you don't go to a fight bare handed". "In shop offer steel as 5 and no iron. Make steel the floor." "We don't need to ensure an upgrade, I think we ramp rarity weighting as the rounds get further along."
- **Proposed by Claude:** the new odds and Fine weapons between steel and silver ([REWARDS.md](arena/REWARDS.md)), a weak training weapon only as a safety net, basics at every rest with their prices ([RUN.md](arena/RUN.md)), and trick weapons replacing poison as a beast food
- **Alternatives rejected:** a rule that packs must hold an upgrade (Tyler), and iron as the common tier (Tyler)

## 2026-12-29 - Gear packs version 1, and what relics are

- **Decided by Tyler:** the pack themes ("Those look fine for v1"), and putting tomes in most packs ("Spread magic")
- **Why:** with one magic pack, a Mage had one thing to hope for where a sword fighter had eleven
- **Also decided, on relics:** "They should be strong but not trivialize the run. Strong is augmenting house mechanics or backgrounds for some. Maybe include a fat stat stick in there for one."
- **Alternatives rejected:** keeping magic in a pack of its own
- **Proposed by Claude:** the eleven relics in `arena/RELICS.md`, every item, number and tier in `arena/PACKS.md`, and killer weapons at +20 critical

## 2026-12-29 - A simple first run, and more unlocks later

- **Decided by Tyler:** the first run shows the crowd and other core features, with maybe a few pasts and how to buy things. Some Chants, loot, houses and characters unlock later. The full progression design comes after weapons and items
- **Why:** "I want the game to feel simple to start"
- **Order of the houses, from Tyler:** the Warlord first, then the Beastmaster, the Standard Bearer (the Banner until now) and the Crowdpleaser (the crowd house)
- **Replaces:** all four houses open from the first run

## 2026-12-29 - A bar and challenges open things

- **Decided by Tyler:** "Yeah mix, lock some of the relics behind challenges". A bar that fills every run opens houses and packs, and challenges open extras. On strength: "unlocks will give options and it's okay if some are stronger naturally"
- **Proposed by Claude:** the first run, the eleven steps, the points and each challenge (`arena/PROGRESSION.md`). Tyler gave the pace, about 11 runs to open everything, a thumbs-up
- **Why:** a lost run still gets you somewhere, and challenges are a reason to try a strange build
- **Alternatives rejected:** only a bar, which can feel like a grind, and only challenges, where you can get stuck

## 2026-12-29 - Chants

- **Decided by Tyler:** during a run you can buy things that change roar, called Chants, with three slots to start and the same five tiers as loot
- **Proposed by Claude:** one free pick of three at the start, two more from the first two shops, a swap at the last (`arena/RUN.md`)
- **Why:** with only three shops, slots filled there alone would come too late to matter

## 2026-12-29 - Five bosses that each bend one rule

- **Why:** Tyler: "Yeah those sound okay for now, make the crowd throw more weapons than usual for collector". The Favorite, the Twins, the Collector, the Beast Pit and the Old Champion, two or three possible for each big fight, shown on the map. Tyler also chose that the Old Champion is your best other fighter, not your old Lord.
- **Filled in by Claude, open to change:** every rule detail and number in `arena/BOSSES.md`, which boss can appear where, and dropping the school twists
- **Alternatives rejected:** the old Lord returning as the Old Champion

## 2026-12-29 - Five loot tiers

- **Decided by Tyler:** "common, uncommon, rare, legendary, relic. White, green, blue, yellow, red." Chants use the same five
- **Proposed by Claude:** which weapons sit in each tier, prices of 5, 10, 20 and 35, and relics only from elites (`arena/REWARDS.md`)
- **Why:** Tyler: "let's keep it simple"
- **Replaces:** three rarities with a separate relic pack

## 2026-12-29 - Win the tournament and go free, and coins only buy gear

- **Decided by Tyler:** "Yeah let's keep it simple. The winner of the tournament goes free." Survivors go free with the noble. Coins no longer buy freedom
- **Proposed by Claude:** smaller purses, one coin per point of roar left, one shop before each big fight, no upkeep, no coins carried between runs, and the uprising parked (`arena/RUN.md`)
- **Why:** Tyler asked what happens if you never reach 100 coins, and why you would keep fighting once you have them
- **Alternatives rejected:** buying freedom with coins, for the noble or for others

## 2026-12-29 - About 1 run in 3 succeeds

- **Decided by Tyler, for now:** "Yeah 1/3 sounds okay for now", for a decent run
- **Proposed by Claude:** easier road fights and three hard big ones, and better than half for a strong build (`arena/RUN.md`)
- **Why:** with every fight at 80%, only about 1 run in 5 finishes
- **Alternatives, not picked:** a second chance for the noble (kept in reserve), or a noble who only dies if the whole team loses

## 2026-12-29 - Legends are rare

- **Why:** Tyler: "Yeah I feel like it should be rare." On levels alone, everyone who survives to the last fight would become one.
- **Filled in by Claude, open to change:** it takes level 9 and two epithets, aiming for one or two legends a run
- **Alternatives rejected:** level 9 alone

## 2026-12-29 - A death costs a rest action

- **Decided by Tyler:** at a rest you pick one of three actions, and replacing the dead uses it. The recruits are random, so "you may lose your cool synergy if you don't roll well"
- **Also Tyler:** one Recruit can fill every empty place, but from a single roll of three. Recruits are "same levelish", with level and "mid gear" fixed for each stage
- **Suggested by Claude, open:** the three are Recruit, Train and Patch up, on top of the road's reward
- **Why:** losing someone should cost more than the person
- **Alternatives rejected:** a free replacement at every break, one person per action, recruits a level or two behind

## 2026-12-29 - The crowd decides who lives in a fight you win

- **Decided by Tyler:** a fighter who goes down lives or dies by the roar rule as written, with no change to roar ("Yeah I like that balance, leave roar as is"). Saved fighters come back hurt, the rest die
- **Also Tyler:** a hurt fighter who falls again can be saved again ("that is good crowd management")
- **Proposed by Claude:** hurt means starting the next fight at half health (`arena/BREAK.md`)
- **Why:** roar spent on attacks is roar you can't save people with, so it is a real choice
- **Alternatives rejected:** making saving easier, nobody dying in a win, and certain death on a second fall

## 2026-12-29 - Beasts eat the gear you win

- **Decided by Tyler:** the Beastmaster's monsters eat gear, and what they eat decides what they become ("Yeah that sounds sick"). They can also eat weapons off the ground mid-fight ("Yeah beasts eating off ground is fine")
- **Working rule:** claws of 7, 10 and 13 for common, uncommon and rare food. The first draft made them a step weaker than the weapon, and simulated beasts then lost almost every fight
- **Why:** beasts can't use weapons, so half the rewards were useless to this house. Now every weapon is a choice
- **Alternatives rejected:** meat, bone and blood as a separate daily meal

## 2026-12-29 - The support Lord shares their class

- **Decided by Tyler:** teammates around the Lord have the Lord's class power too ("Yeah that sounds fun!"). No class should be a useless pick on this Lord, and powers can be retuned for it
- **Working rule, a "maybe":** the area is the full square, corners included
- **Why:** every class pick for the Lord becomes a pick for the whole team
- **Alternatives rejected:** giving orders, and giving the Lord's training away

## 2026-12-29 - The second class is one you turned down, and every pick shows

- **Why:** Tyler: "Yeah I think we stick with turned down classes. I want visual changes when chosen, even if it means new art"
- **Filled in by Claude, open to change:** one champion outfit per class, colored by the second class; map figures before battle scenes; the second class brings its power and stats but not its weapons (`arena/classes/looks.md`)
- **Alternatives rejected:** new options at level 6, which means many more pairings to balance

## 2026-12-28 - Classes and houses before items

- **Decided by Tyler:** "before items let's talk classes and houses as I want to design items to fit the class, house and past lives mechanics for meshing". Item packs are paused with a draft saved. Artwork and the UI are their own work, later
- **Why:** items are where the other systems should meet
- **Alternatives rejected:** designing item packs now, as part of break time

## 2026-12-28 - Levels from every fight, and you pick the class

- **Decided by Tyler:** every fight gives exp, like gold in Slay the Spire, and a training reward gives more. At a promotion you pick from two or three classes that vary in theme
- **Leaning, not decided:** promoting automatically at a set level ("Maybe we auto promote at a certain level?")
- **Why:** growth is steady for everyone, and extra exp means becoming a monster sooner
- **Alternatives rejected:** training marks and class recipes, which this replaces

## 2026-12-28 - You choose your reward before the fight

- **Decided by Tyler:** the road shows what kind of reward each fight pays. After a win you keep one of three offers of that kind.
- **Why:** it ties rewards to the path choice Tyler asked for, and all three offers are something you were after
- **Alternatives rejected:** every win offering a mix of a recruit, gear and training

## 2026-12-28 - A roguelike first, and a second big mechanic

- **Decided by Tyler:** "this should be a good rougelike first, that borrows FE animations and mechanics." Beside the crowd there is a crew system built on what fighters have in common. Brawler is one of its groups.
- **Why:** Tyler wants "the feeling of choice and ability for mechanics to mesh together and be bigger than the sum of their parts", with Slay the Spire as the example.
- **Leaning, not decided:** the Core for break time. "I think the core sounds good, well noodle on that idea some more."
- **Alternatives rejected:** team moves, stolen arts and scars as the second mechanic

## 2026-12-28 - What fights keep from Fire Emblem

- **Decided by Tyler:** whole-team turns and short fights. The weapon triangle, speed and special weapons stay. Everyone has a base chance to crit, some classes are built around it, and a certain crit must cost something
- **Why:** Tyler wants fights "somewhat fresh, not just FE combat", on "good bones"
- **Still open:** Encore, Dirty Tricks or a mix, shoving, and every price and number
- **Alternatives rejected:** trading moves one fighter at a time, support bonds, secret stances, stamina, an arena that does the killing

## 2026-12-28 - The Warlord is settled

- **Decided by Tyler:** the first two empty places each give the full bonus, the last about half, and all of it doubles once the noble is a champion. "Yeah lock it in."
- **Why:** Tyler: "I don't want solo strat to dominate." In the simulator, two helpers match a full team, one helper mostly does, and going alone is hard but possible.
- **Working number, easy to change:** fight 1 rivals have 0.65 times the ordinary strength (0.66 until the simulator was retuned the same day)
- **Alternatives rejected:** the same bonus for every empty place all run, which was too good in bout 1 and useless by bout 6

## 2026-12-28 - Houses: strong Lord, support Lord, beastmaster, and a crowd house

- **Decided by Tyler:** those four, the last still being brainstormed. The beastmaster has only monsters and is separate from the support Lord. All houses share the same recruits and options. Each house should support several different strong teams, which players find for themselves. The strong Lord gains strength for each empty place on the team and is an ordinary Lord with a full one. Players choose the noble's weapon each run.
- **Filled in by Claude, open to change:** every name, power, burden, example team and number
- **Alternatives rejected:** the earlier Duelist, Castellan, Scholar and Huntmaster; recruits that belong to one house; teammates who lend the strong Lord their strength; weapons fixed by house

## 2026-12-28 - Growth goes from weak to monster

- **Why:** Tyler: "What will make this fun is that growing into a monster feeling from weakish units."
- **Filled in by Claude, open to change:** three big jumps, a legend step, old enemies coming back, every number
- **Alternatives rejected:** the earlier even slope of two stats a level

## 2026-12-28 - The crowd is in, shoving is undecided, paths and team types are in

- **Why:** Tyler: "Crowd mechanic is sick, not sure about shoving but maybe can be convinced if you show me." Tyler also wants to choose a path between fights, and enemy team types (long range, big armor, mobility, all crit) mixed with random teams.
- **Filled in by Claude, open to change:** the road map, stops, all team types beyond those four
- **Alternatives rejected:** two offers with every shop open each day

## 2026-12-28 - Shorter runs, teams of 3 or 4, small arenas, custom items

- **Why:** Tyler: "Let's keep it on the shorter side. One way is to keep teams to like 3 or 4 characters I think and the maps not too large but with interesting features." And that builds need custom items and new mechanics.
- **Filled in by Claude, open to change:** nine bouts, about an hour, no bench, six keywords, the items themselves
- **Alternatives rejected:** twelve bouts with a team of eight; a run of five hours

## 2026-12-28 - Four houses, champions as rare rivals, patrons as risky side goals

- **Why:** Tyler: "all sound awesome", on houses, a hall of champions, patrons, small upgrades, new arenas and vows. Then, more exactly: four houses to start; members of a winning team, not nobles, return as rare rivals leading a team, with a symbol on the name card and a small stat and item boost; patrons are optional, with added difficulty or a cost for failing.
- **Filled in by Claude, open to change:** which four houses, the numbers, the patrons themselves, one upgrade per run
- **Alternatives rejected:** freed fighters returning as helpers; no upgrades at all

## 2026-12-28 - Classes and champion tiers unlock across runs

- **Why:** Tyler: "I think we lock some classes and evolving to higher tier classes behind progression."
- **Filled in by Claude, open to change:** which are locked, what opens them, and everything else in `arena/PROGRESSION.md`
- **Alternatives rejected:** starting every run from nothing

## 2026-12-28 - Design in depth before any code

- **Why:** Tyler: "We should design way more fleshed out first before any code now that we have a way to edit the rom and test."
- **Alternatives rejected:** starting with a prototype, as with The Long Siege

## 2026-12-28 - New concept: a gladiator arena roguelike

- **Why:** Tyler wants something more innovative. Tyler's outline: a lesser noble, class chosen at the start, enslaved by an empire; a team of gladiators; freedom as the goal; roguelike progression; several custom arenas; steering growth and classes; scarce weapons and items.
- **Filled in by Claude, open to change:** the crowd, shoving, one-screen arenas, epithets, the three ways out
- **Alternatives rejected:** continuing The Long Siege, which is shelved and kept

<!--
## YYYY-MM-DD - <decision>

- **Why:**
- **Alternatives rejected:**
-->
