# Playtest, wave 4: a whole run (version 0.5)

Date: 2026-12-30. Build: `the-roar-v0.5.ups`, built from branch `claude/project-thread-uxrb6e`. My build matched the shared patch byte for byte.

I came fresh. I read the design pages for the run, houses, bosses, stages, footing, teams, fighters and the Crowdpleaser. I read no pull requests, logs or earlier findings before I played.

Nothing was fixed. This page only reports.

## In short

- **No crash, no freeze, no stuck screen** in 22 bouts and about 100 turns across four houses.
- **The Warlord won all nine bouts on the first try** and went free. From bout 6 on the noble was a monster.
- **The other three houses all lost early in my hands.** Beastmaster in bout 5, Standard Bearer in bout 3, Crowdpleaser in bout 2.
- **The roar almost never reaches 5.** So nearly everyone who falls dies. I lost eleven helpers across the runs and saved one.
- **Arena tools are hidden.** Smash, Cut, Push, Let out, Pull in and Step in only show up in the menu when you happen to stop on the right tile. I found most of them by accident, in my second or third bout on that arena.
- **The Beast Pit's meat is the best rule in the game.** Clear, quick to learn, and it changes what you do.
- **Turn 1 has one right answer in every house: stand still.** It costs 2 roar and is still right.

## How I played

- By hand, through the test harness, one order at a time, with fight animations on. I looked at the screen as a player would and chose each move.
- **Warlord:** one whole run from the first screen to the freedom page.
- **Beastmaster, Standard Bearer, Crowdpleaser:** each from the first screen until the run ended.
- **Later bosses with those three houses:** the test tool can start a run at any bout, but it gives a team of level 1. So I wrote my Warlord helpers' numbers onto the team. These are looks at the rules, not fair fights. I say so where I use them.

Things I must own up to:

- In Warlord bout 6 my driver aimed a Heal at the wrong fighter. I put the two health numbers right by hand. That is the only time I changed the game's memory in a hand run.
- I went back to a saved turn several times when my driver slipped (wrong tile, a menu left open). I did not go back to undo a bad result in the Warlord run.
- After the Beastmaster lost bout 5, I played that bout once more to see if it was my mistake. After the Crowdpleaser lost bout 2, I played it twice more. Each is marked below.
- Twice my driver pressed A on a page before I had chosen. That picked Sniper for the Beastmaster's noble and Pinner for one beast.
- For the Standard Bearer I set the saved record to "nine runs played", so that the Beast Pit could turn up. On a first run it never does.

## The four runs

### Warlord: free, 9 of 9

Steel Lance, Soldier, with Berrin and Moth. Chant: Headliner.

| Bout | Arena | Rivals | Turns | What happened |
|---|---|---|---|---|
| 1 | Fire Lanes | Scratch team | 4 | Spared the captain, Dace |
| 2 | Sinking Floor | The Killers, blood bout | 4 | Moth fell at roar 5 and lived. The only save in all four runs |
| 3 | Trophy Hall | The Collector | 6 | Berrin died at roar 4. Dace joined after |
| 4 | Lion's Chain | The Pack | 4 | Moth died at roar 3. The lion bit nobody |
| 5 | Colonnade | | 4 | Never touched a pillar |
| 6 | Big Stage | The Favorite | 4 | Two statues pushed. Favorite never had a double turn |
| 7 | Fire Lanes | Long Reach, Harl comes back | 3 | One line charge killed two and took Harl from 85 to 4 |
| 8 | Cistern | Iron Wall, six rivals | 6 | Slowest bout. Rivals wait across the water |
| 9 | Hall of Mirrors | The Twins | 4 | One line charge downed both |

- 39 turns in all. The game's clock stood at about 88 minutes at the end, with animations on and my driver's waits included. A person would be a little quicker.
- Bouts 1 to 5 were close enough to be tense. From the noble's legend (Great Knight, "hits everyone in the line they charge") nothing could stop the team. Bout 7 was over in one attack.
- By bout 9 the noble had 50 health, power 29, speed 22, defense 20. The Twins' forecast against the noble was 1 damage.
- The freedom page is short and good: three lines for the three who lived. Berrin and Moth, who died, are not named anywhere. The design asks for a line on what became of each.
- After the page the game goes straight back to "Choose your house". No title, no pause.

### Beastmaster: lost in bout 5

Steel Bow, Brawler, with a Hound and a Dead one.

- **Bouts 1 to 3 won** in 4, 3 and 6 turns (Fire Lanes, Lion's Chain, the Collector).
- **Bout 4 won** in 4 turns, but two beasts died in one rivals' turn at roar 2, with all they had eaten.
- **Bout 5 lost on turn 2.** The noble stood one step too far forward. Three archers took all 24 health in one turn. I played it again with the noble kept back, and lost by turn 5. My beasts hit for 13 to 17. The rivals had 43 to 62 health, and bout 4's had 30 to 45.

Feeding, done on purpose six times:

- **The payoff is good.** At level 3 a page says "It takes a form" and shows what the beast became. The Hound that ate a lance became a Brute. The Dead one that ate a bow became a Spitter and really did strike from two tiles.
- **The moment of feeding says too little.** The page says "Eats it, for good. Food: Brute". Nothing says what Brute does. After the choice the thing is just gone. No line, no sound, no "the Hound grows".
- **You cannot look up what your own beasts ate.** The recruit page shows "Ate: Brute, Runed" for strangers. The team page shows nothing for yours.
- **A beast fed one thing gets one choice.** Two of my three "choices" at level 3 had a single row.
- **Feed in a fight** offered only the noble's own bow, the one weapon they had.
- Beasts can't use Vulneraries, so a "Consumables" reward is all for the noble.
- Losing a beast loses the food too. With the roar below 5 nearly always, that happened five times.

### Standard Bearer: lost in bout 3, to the Beast Pit

Steel Axe, Sailor, with Bram and Rook.

- **Bout 1 won** in 3 turns. The spared captain, Selka, was offered as a recruit at once. That felt good.
- **Bout 2 won** in 5 turns. Bram and Rook both died in one rivals' turn at roar 3. One of them burned in a lane where I had left him.
- **Bout 3, the Beast Pit, lost on turn 6.** I arrived with two new helpers and lost both by turn 4.
- **I could not see the house's rule at work.** Rook's forecast was 15 beside the noble and about 12 away from them. No word or mark on the screen says "fighting like the noble". I only saw it because I was looking for it.
- **Axes miss a lot.** Hit chances were 35 to 58 for most swings. I missed 7 of 15. A captain with 1 health lived through two turns of swings.

### Crowdpleaser: lost in bout 2

Steel Sword, Performer, with Wick and Moth.

- **Bout 1 won** in 4 turns, ending at roar 9. This house feels the most different. Every hit matters and every down is a relief.
- **Bout 2 was a blood bout and I lost it three times.** The first time the roar went from 10 to 1 in a single rivals' turn: four hits, at 2 roar each, and 1 for the new turn. Then I attacked, the rival hit back, and the run was over.
- The forecast does show it. For this house the number under "damage" is the roar a hit costs. I read it as health the first time.
- The second and third tries (braced, then with Moth hidden) lost too. A captain who strikes twice takes 4. Two more hits take the rest.
- The guide changes for this house ("When the roar is gone") and is clear. I only read it after I lost.

Leftovers of health in a house without health:

- Fighter picks still say "Health 15". Level pages say "Health 18 of 18".
- Dunmar's quirk is "Starts every bout at full health".
- The Heal staff still says "Heals 10 andtheir power." while the Vulnerary was rewritten for this house.

## Every boss

| Boss | Seen with | Readable? | Fair? | Fun? |
|---|---|---|---|---|
| The Collector | Warlord, Beastmaster | Half | Yes | Mild |
| The Beast Pit | Standard Bearer | Yes | Hard | Yes |
| The Favorite | Warlord, a look with the Standard Bearer | Half | Yes | Yes |
| The Twins | Warlord, a look with the Beastmaster | Yes, but only on the road map | Not for a strong team | Yes |
| The Old Champion | A look with the Crowdpleaser | Half | Can't say | Can't say |

**The Collector, Trophy Hall.** Six turns both times. The road says "Each weapon they grab feeds them." I never saw what feeding does. In the second fight the Collector walked from case to case for four turns and held the same three steel weapons at the end. Its three helpers were the real fight. You can smash a case: "Smash" shows up if you stop beside one. I found that in my second fight, by chance. Nothing tells you.

**The Beast Pit, Butcher's Yard.** The road says "More beasts come on turns 3 and 5." The screen before the bout says "Cut meat, and beasts go for it." Gates light up red the turn before beasts come. I cut meat twice. Both times every beast walked to it and nobody attacked that turn. This is the best rule I met: one line, one command, and you see it work. It is hard, though. Six beasts with 29 to 44 health against a team of level 3 and 4.

**The Favorite, Big Stage.** Pushing a statue is strong and clear. One did about 36 to a rival and took the rivals' roar from 3 to 1. The light is not clear. The rule is "Hold the light alone for 1 roar." I held it alone and my roar went from 3 to 1 that turn, because standing still cost more than the light paid. Nothing shows the 1 arriving. The light moved the next turn with no mark of where it would go. A second number marked FOE and a x2 sign sit by the roar and are not explained in the fight.

**The Twins, Hall of Mirrors.** "Both must go down together" is only on the road map. Twice a twin went down to one of my counters on their own turn and stood up again at 95 of 95. A strong team can't stop hitting back, so being strong works against you. I won when one line charge hit both. The mirrors have a "Step in" command. I never needed one. In the look with the Beastmaster both twins went straight for the noble.

**The Old Champion, Memory Lane.** Only a look, with a made-up champion and a dressed team. The screen before says "It changes on turns 3 and 5." On turn 3 the pillars were gone and fire lanes lay under my fighters. There was no mark on turn 2 of what was coming. Every other moving floor warns a turn ahead.

## Every arena

- **Fire Lanes.** Easy to read. I am still not sure when the fire burns. Rivals stood on striped tiles at the start of my turn unhurt. One of mine died in a lane between two of my turns. The tile says "Burns!".
- **Sinking Floor.** The outer ring is striped from turn 2. Every bout there ended on turn 3 or 4, before any floor mattered.
- **Lion's Chain.** Rivals walk around the striped reach. The lion bit nobody in three bouts. In the third I found "Let out" and "Pull in" beside a post. I never had a reason to use them.
- **Cistern.** The slowest arena. Rivals wait across the water and the roar sits at 0 to 2.
- **Colonnade.** A lane to block. "Push" appears beside a pillar. I never pushed one.
- **Trophy Hall, Butcher's Yard, Big Stage, Hall of Mirrors, Memory Lane.** See the bosses above.

## Pace

- A won run of nine bouts is 39 turns and under an hour and a half. That is a little over the aim of about an hour.
- A day between bouts is 5 to 8 pages. It never dragged.
- Bout 8 dragged. Six sturdy rivals, water, and a noble they could not hurt.
- Armored riders walk slowly enough to notice.

## Choices that never mattered

- **Turn 1.** In all four houses the best move was to stand still. One fast rival runs in alone and dies to counters. The rest arrive in pieces.
- **The crowd's demand.** I met it often. It gives 2 roar. The roar was back at 1 to 3 a turn later.
- **Spending roar.** Sure crit and encore cost 3. I could afford one perhaps once in three bouts, and used them only a handful of times.
- **Pillars, mirrors, the lion's chain, cases.** I won or lost without them.
- **Finish or spare the last boss.** Nothing comes after.
- **Rows that can't be used.** "Train" stays on the rest page when everyone has had their lesson. Pressing it does nothing.
- **My Chant.** Headliner mattered once. Arm Me and the others I took were never used.
- **My past.** I noticed Brawler once (17 damage where 12 was due). The others I never noticed.

## What stays of the original game

- The "Player Phase" banner and the diamond wipe.
- The goal window ("Beat them all", "Beat captain") and the terrain window ("Arena DEF 0 AVO 0").
- The "G" coin counter in the corner of every page.
- An "Affin" line in the weapon window.
- "Select a character to restore HP to." under a staff.
- Eirika's face for the noble in every house. Original map sprites and item icons.
- Beasts drawn as people and riders on the map. A Hound's face is an eye in a stone.
- Iron weapons from the original in rivals' hands, and on my rack after I finished a captain.
- The scrolling help line.

## Faults and oddities

Likely bugs:

1. **Attack on a tile with a weapon picks it up.** The menu offered "Take" and "Attack". I chose Attack and held the weapon afterwards. Seen twice (a Fire tome, a Steel Sword).
2. **A fighter on the top row covers the roar number.** Seen with my own unit and with the Collector.
3. **During "The captain kneels. Your call." the other units vanish** from the map.
4. **Sabra reached level 9 and got no legend page.** No reason was given. Dace did get one.
5. **Hand limits disagree.** A noble with a bow and a Vulnerary was told "Something has to make room" for a Firebomb. Later the same noble held three things.
6. **"Sure crit" is in the menu when it can't be paid for** (roar 0 or 2).

Text:

7. "Heals 10 andtheir power.", "Heals 20 andtheir power.", "power,from far away", "Restores allies tonormal status."
8. "Exp 0" on level pages after a bout.
9. "2:" and "3:" on the past page are not explained there.
10. The menu says "Wait". The guide says "Brace".
11. A tall rival's icon on the road map lies over the "Crowd:" line.
12. On the first road, circuit 1 offered the Cistern, Lion's Chain and Sinking Floor. The design puts those later.

Not explained in the game:

13. The arena commands (Smash, Cut, Push, Let out, Pull in, Step in). The guide's "The ground" entry does not name them.
14. Beasts and feeding. No guide entry. Nor for any house.
15. Bosses. No guide entry. The rule is one line on the road map.
16. Finishing a captain puts their weapon on your rack without a word.
17. The forecast for a line charge shows one target, not the line.

## Questions for Tyler

I went with my gut on each. These are proposals, not decisions.

1. **Should the fallen live more often?** In three houses the roar sat at 1 to 4. "They live at 5" came true once in twelve falls. My gut: start the roar higher, or lower the line.
2. **Should a counter be able to down a Twin?** My gut: no. A twin downed on their own turn should stay down until your next turn ends.
3. **Is the legendary Great Knight meant to end bouts in one attack?** My gut: "growing into a monster" is what you asked for, but bout 7 in three turns was past it.
4. **Is the Beastmaster meant to be this hard after circuit 1?** My gut: the step from bout 4 to bout 5 is too steep for a team that loses its growth when a beast dies.
5. **Should a blood bout be on offer in bout 2 for the Crowdpleaser?** My gut: no.
6. **Should arena commands be taught?** My gut: one line on the screen before the bout, as the Beast Pit has. It worked there.

## Pictures

In the shared folder, `arena/pictures`, as `wave-4-01` to `wave-4-20`. They are not in this repository.

| No. | Shows |
|---|---|
| 01 | The freedom page |
| 02 | The Twins kneel |
| 03 | Forecast of a line charge |
| 04 | "Heals 10 andtheir power." |
| 05 | The "Affin" window |
| 06 | A unit covers the roar |
| 07 | A road icon over the text |
| 08 | Units vanish at the kneel |
| 09 | The Collector covers the roar |
| 10 | The shop says "Food: Spitter" and no more |
| 11 | A Hound with an eye for a face |
| 12 | A smashed case |
| 13 | The Lion's Chain |
| 14 | "The run ends here" |
| 15 | The Beast Pit on the road map |
| 16 | Beasts go for the meat |
| 17 | The Crowdpleaser's roar with a heart |
| 18 | Memory Lane on turn 3 |
| 19 | The Big Stage: the light has moved, FOE 4 x2 |
| 20 | A road map |
