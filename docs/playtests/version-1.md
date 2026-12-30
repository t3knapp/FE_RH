# Playtest, version 1: the last one before Tyler plays

Played 2026-12-30 by a fresh tester, by hand, on `the-roar-v0.6.ups` (built from `claude/project-thread-iec63j` at a3cd697, and the build matched the shared patch byte for byte). I read no pull request, log or review note before I had finished playing. Nothing was fixed. This page only reports.

## In short

- **No crash, no freeze, no lost save** in about 14 bouts by hand. The full check passes on this branch (55 of 55 steps).
- **Run 1, the very first run on an empty save, was won 9 of 9 on the first try** (Warlord, lance, Soldier). Only the Collector in bout 3 was hard. Every boss after it fell in 2 to 4 turns.
- **Run 2 on the same save was lost in bout 2** (Beastmaster). A Giant stood up twice at full health and nothing had told me it would.
- **Seven things look like bugs.** The worst: the downed captain can't be seen while you choose to finish or spare, a gift thrown as the bout ends is announced but never arrives, and a line of text turns black on blue.
- **What would stop Tyler in the first ten minutes** is not a bug. The game starts on "Choose your house" under the old Fire Emblem title, with no word about who you are, what a run is, or what Brace, Encore and the roar do. See the last section.

## How I played

- The emulator and the test harness, as `game/README.md` says, driven one key at a time, with a picture after nearly every key. Battle animations off after the first bout.
- **Run 1:** empty save. Warlord (the only house open), Steel Lance, Soldier, with Orsa and Teval. All 9 bouts by hand.
- **Run 2:** the same save, straight after. Beastmaster (opened by run 1), Steel Bow, Sailor, with a Dead one and a Hound. Lost in bout 2. I also suspended and resumed in that bout.
- **A full save** (everything open, 9 runs, twelve in the hall), written with the tests' own tools: the start of a Crowdpleaser run and two turns of its first bout, the start of a Standard Bearer run and its road, the guide, and two small checks of old faults.
- **Not played by hand:** a returning champion, the Old Champion, the Beast Pit itself, the Mirror, a blood bout, a bout won with a patron's deal, charms and relics, and most troubles. Those are "tests only" in the table below.

## Bugs

Ordered by how much they would bother a player.

1. **The kneeling captain can't be seen.** In 5 of 6 kneels the captain was not drawn, or sat under the "Finish them / Spare them" menu, and my own units vanished too. Seen with the Collector, Enzo, the Favorite, Bruna and the Twins. Units also vanish under "The bout is yours" and under the Suspend question. This is the fault that could not be reproduced before. Pictures 08, 10, 19.
2. **A gift thrown as the bout ends never arrives.** "The crowd throws you a gift: a Silver Sword" came up after the last blow in four bouts (two Silver Swords, a Silver Lance, an Elixir). The line reads as if I got it. It was not in a hand or on the rack afterwards. Once the gift's mark was still drawn over the black screen on the way to the next bout. Pictures 13, 14.
3. **"Uses N of M" is drawn in black on dark blue** whenever the red line "Rack is full. It is lost!" shows. 3 of 3 times. On that same page the hand starts on the best weapon, so one tap throws it away. Picture 18.
4. **A beast's portrait is broken in the weapon window.** Velvet the Spider showed a grey face cut into pieces. Picture 24.
5. **A piece of the roar display ("FOE 3", "x2 4") is drawn over the portrait** in the item and weapon windows on the Big Stage. Picture 16.
6. **A unit on the top row still covers the roar number.** Picture 15.
7. **"The Favorite" is cut to "he Favorit"** in the forecast. Picture 17.
8. **A tile shown blue could not be chosen.** In the Trophy Hall the noble could not move to (9,7) beside the Collector though it was in the blue range. One turn later the same tile worked. Seen once.
9. **B on the "Now open" page leaves it,** like A. Small.

## Wrong or missing on the screen

10. **The forecast does not show a rival's second strike.** The Favorite, Bruna, Osric and the Giant each hit twice where the forecast showed one hit. My own "x2" shows.
11. **The Giant has three lives and nothing says so before.** The road map says "The Giant" and no more. In the bout the Giant's health read full again after a blow that should have downed them, twice. I saw no line about it. There may be one that passes too fast. The health box shows one bar.
12. **Hit above 100** in the weapon window (102, 105, 108, 125). The "Affin" box is still there, and page 3 of the stat screen is the original's.
13. **Attack in the weapon window is not the damage in the forecast,** and no line says why.
14. **The Warlord's noble shows lower numbers on "Growing stronger" than in the fight** (27 health in the fight, 25 on the page). It is the house's bonus, but it reads as a loss.
15. **Brave Axe says "30/30".** Every other weapon says "Uses 15 of 15".
16. **Class names change.** A Blade is a "Duelist" in a fight, a Spear a "Lancer", a Crusher a "Brute", a Mage a "Caster". The same recruit came up as a Rogue at one rest and a Ranger at the next (Sen), and a Necromancer then a Bishop (Mirel).
17. **A reward of two things shows one help line.** "Vulnerary, Raw Steak" says "Heals half your health". The Vulnerary heals a third.
18. **A Raw Steak can't go to a beast.** The beasts are grey on "Who takes it?". Only the noble can hold it. I never found out what it is for.
19. **The Crowdpleaser's team shows "HP 10/10"** in the health box and the unit list, though the house line says nobody has health.
20. **The unit list from the map menu is the original's,** with an "Exp" column that is always 0.
21. **The title screen is the original game's.**

## Unclear

- No opening words at all. Start leads to "Choose your house".
- The road map's symbols are never explained.
- "A full team: nothing extra." I could not tell what it refers to.
- "A challenge you met opened it" never says which challenge.
- "Steel Lance for whoever is first!" can't be closed with a key.
- Smash gives no line about what it did.
- The turn does not end by itself when everyone has acted.
- The first Chant and the quarters are picked with one tap, no "are you sure", and the first Chant in the list had a heavy cost twice ("But no more encores"). I took it both times by a slip.
- When choosing fighters the hand jumps to "That's my team" after the second pick. A third tap ends the choice.
- A Spear noble was offered in a first run though the Spear class is locked until 3 points. A Wyvern Lord was offered after bout 1.
- "Sure crit" was offered to Vey at roar 3 on turn 1 against the Twins, and not at roar 8 on turn 2. I could not see why.
- Nothing on the sand shows who is near enough to the Standard Bearer.
- Two fresh starts on the same full save dealt the same five fighters and the same road. If the seed comes from the clock on a phone this won't matter.

## Balance, as it felt

- **The rider noble does everything.** Rivals brace and hold back turn after turn, so each bout became hit and run with the Warlord's Paladin while the roar drained.
- **Levels come fast.** One level every bout, and the long lesson after bout 1 made a Paladin at level 3.
- **Recruits with criticals end bouts.** Yorick (Assassin) and Vey (Swordmaster) had 75% critical and 100% hit, and a kill gave them another action. Two rivals a turn each.
- **The second class at level 6 adds about 5 to most numbers.**
- **The Collector is the only wall.** Won on turn 7, and a Hand Axe looked like the only safe answer. The Favorite fell on turn 4. The Twins, 95 health each, both fell on turn 2.
- **Fire burns for 16,** much more than any rival hit in circuit 1.
- **The roar rarely reached 5.** Three of mine fell, at roar 4, 4 and 2, and all three died. I never saw the crowd save anyone.
- **The Beastmaster's first team is weak for its road.** Level 2 beasts hit for 5 to 11 and met a Giant with 26 health, three times over, in bout 2.

## B1 to B100

"Hand" means I saw it happen while playing. "Tests" means only the tests show it, and they pass. Dropped behaviors (B13 to B15, B27, B31, B32, B34, B35, B52) are left out.

| | Result | Note |
|---|---|---|
| B1 | Hand | Houses, five to pick from, take two |
| B2 | Hand | 9 bouts, 3 circuits, the road |
| B3 | Hand | The bout matched the map every time |
| B4 | Hand | First stops were Colonnade, Fire Lanes, Cistern |
| B5 | Hand, partly | Same save, same start: same fighters and road. The rest by tests |
| B6 | **Not quite true** | Starts at 3 and stays in 0 to 10. But a unit on the top row covers it (bug 6) |
| B7 | Hand, partly | Gains and the drain seen. The exact tables by tests |
| B8 | **Not quite true** | A gift at the last blow is announced and lost (bug 2). Otherwise seen |
| B9 | Hand, half | "The crowd says: die" three times. "Live" only by tests |
| B10 | Tests | |
| B11 | Hand, half | The noble died and the run ended. Falling and living by tests |
| B12 | Hand | But see bug 1 |
| B16 | Hand | Fire Lanes, Cistern, Sinking Floor, Big Stage, mirrors, Trophy Hall |
| B17 | Tests | I was never blocked |
| B18 | Hand | Take, and the question after the bout. Attack no longer picks up |
| B19 | Hand | "Beat them all" and "Down their captain" |
| B20, B21 | Hand | |
| B22, B23 | Hand | First class, and a second class at level 6 |
| B24 | Hand | Deeds and names page |
| B25 | Hand | Rake became "the Scavenger" |
| B26 | Hand, half | Prices shown. I never tried to buy without coins |
| B28 | Hand | Two weapons and one item. "Something has to make room" |
| B29 | Hand | "Purse 3, roar 16: 19 coins" |
| B30 | Tests | |
| B33 | Hand | "You are free". I did not check that the page names the dead |
| B36 | Hand, partly | Run 2 had what run 1 opened. Switching off by tests |
| B37 | Tests | |
| B38 | Hand | The list with points |
| B39 | Hand | "They enter the hall". The limit of twelve by tests |
| B40 | Hand | Suspended in bout 2 of run 2, resumed the same |
| B41 | Hand, half | One command built the patch. Refusing a wrong game by tests |
| B42 | Tests | |
| B43 to B45 | Tests | No returning champion met by hand |
| B46 | Hand | The Widow: goal, prize and cost. Picture 22 |
| B47 | Tests | I took the deal and lost the bout |
| B48 | Hand | |
| B49 | Tests | |
| B50 | Hand, half | "Who leaves?". The extra bunk by tests |
| B51 | Tests | |
| B53 | Hand | Small shop and big shop |
| B54 | Hand | One blood bout on the road, with a way round. Picture 25 |
| B55, B56 | Tests | |
| B57 | Hand | "Become a legend" with two names |
| B58, B59 | Tests | |
| B60 | Hand | Old and new numbers side by side. Picture 07 |
| B61 | Hand | Seen as the gap in item 14 |
| B62 | Tests | Nothing on the screen shows it |
| B63 | Hand | Only beasts offered. Eat and Feed both seen |
| B64 | Hand, half | Feed healed 7 of 19. Claws by tests |
| B65 | Tests | Lost before level 3 |
| B66 | Hand | No test carries its number |
| B67 | Tests | |
| B68 | Hand | |
| B69 | Tests | |
| B70 | Hand | Recruit, Train, Patch up |
| B71 | Hand | 11 points after run 1 (9 and 2), 14 after run 2 (1 and 2) |
| B72 | Hand | Things opened by challenges in run 1 |
| B73 | Hand | The boss and its rule on the road from day one |
| B74 | Hand | |
| B75 | Tests | Its line on the road seen |
| B76 | Hand, half | "Both must go down together". Getting up by tests, both fell in one turn |
| B77 | Hand | "The Favorite goes twice!" |
| B78 | Tests | |
| B79 | Hand | |
| B80 | **Not quite true** | The forecast leaves out a rival's second strike (item 10) |
| B81 | Hand | Several misses |
| B82 | Hand | |
| B83 to B86 | Hand | "Braced: half", "Off balance: no answer" |
| B87 | Hand, half | 75 seen as the top. The limit of 40 before level 6 by tests |
| B88, B89 | Hand | "One encore a turn is all the crowd will pay for" |
| B90 to B93 | Tests | I met Trappers and never saw a snare |
| B94 | Hand, half | First Chant and the Chant command. The rest by tests |
| B95 | Hand, half | The past's lines. The counting by tests |
| B96, B97 | Tests | |
| B98 | Hand | |
| B99 | Hand | "Trade places" and Swap |
| B100 | Hand, partly | Roar 10 with a heart, "No damage", the roar is the health. Carrying over by tests |

## Were the earlier fixes real?

The four earlier reports mark nothing as fixed themselves. The fix logs do, so I checked against those.

**Really fixed, seen by hand:**

- Rescue, Trade and Discard are gone. Suspend says what happens. The roar hides under menus.
- A gravestone where someone fell. "Braced: half" and "no answer" in the forecast. The noble's weapon is chosen.
- A line says what a win paid. A lost run ends with a page of who was there.
- B goes back at weapon, past and fighters.
- Three recruits are three classes, and the row says "Velvet joined you".
- Nobody is called "Rival".
- The "x2" no longer covers the damage.
- The guide is in the map menu, with entries for the houses, beasts and feeding, the big fights and captains.
- **Attack on a tile with a weapon no longer picks it up.** Tried on purpose: the tome stayed on the sand.
- The menu says "Brace", as the guide does.
- No "Exp 0" on the level pages. The past page explains "2 or 3".
- A tall rival's icon no longer lies over the "Crowd:" line.
- The first stops are the three plain arenas.
- Hand limits agreed everywhere I looked.

**Not fixed:**

- A unit on the top row covers the roar number.
- Units vanish while a captain kneels. It was logged as "never did so for us". It did for me in 5 of 6 kneels, in an ordinary first run.
- A gift at the last blow is wasted. Reported small in the second playtest. Now it happens often, because the last blow is often what takes the roar to 8.

**Could not tell by hand:** options kept from run to run, a saved fighter keeping their weapon, the reason given when there is no legend page, the staff texts, the word when a finished captain's weapon goes to the rack. "Sure crit" listed when it can't be paid for: not seen wrong, but see the Vey item above.

## What would make Tyler stop in the first ten minutes

1. **Nothing says what this is.** The old title, then "Choose your house" with one house. No line about the arena, freedom, nine bouts or the crowd. The guide is good, but it sits in the map menu inside a fight, where nobody will look first.
2. **The first bout teaches nothing and takes no thought.** Three rivals with 6 to 14 health who brace and wait. Brace, the roar, Sure crit and Encore all show up without a word.
3. **One tap too many picks for the whole run.** Pages close on A while they open, and the lists for the first Chant, the quarters and the fighters have no "are you sure". I lost choices this way about ten times, and I was being careful.
4. **Battle animations are on,** so each exchange is slow on a phone until you find Options.
5. **Then the Collector.** After two bouts that play themselves comes one that needs the hit and run trick and seven turns. A first-time player will likely lose there, a quarter of an hour in, with no hint what to do better.
6. **If they pick another house next, bout 2 can be a Giant with three lives.**

If only one thing is done before Tyler plays, I would make it a short opening page: who you are, nine bouts to freedom, the roar, and "the guide is in the menu".

## Pictures

In the project's shared files, `arena/pictures/`, all named `version-1-NN-...png`:

01 choose house, 02 road map, 03 Fire Lanes start, 04 move range, 05 lanes flip, 07 promotion numbers, 08 captain kneels unseen, 09 Trophy Hall, 10 Collector kneels unseen, 11 now open, 12 road in circuit 2, 13 gift at roar 10, 14 gift mark over black, 15 unit covers roar, 16 foe box over item menu, 17 Favorite's name cut, 18 black uses line, 19 Twins kneel on turn 2, 20 pages after a won run, 21 quarters, 22 the Widow's deal, 23 Mourn gets up, 24 broken beast portrait, 25 road on a full save.
