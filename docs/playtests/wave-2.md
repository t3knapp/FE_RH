# Playtest, wave 2: one whole circuit

Played 2026-12-30 by a fresh tester, by hand, on `the-roar-v0.3.ups` (built from `claude/project-thread-iqz867`, and the build matched the shared patch byte for byte). Nothing was fixed.

## The short version

- **No crash, no freeze, no stuck screen** in three circuits and every screen between bouts.
- **I never beat the Collector.** Three circuits, three runs ended in the third bout. Two of those were honest tries. Both were over by turn 3.
- **The road fights are too easy and the big fight is a wall.** Road rivals have 16 to 28 health and hit for 2 to 6. The Collector's three teammates have 40 to 49 health, hit for 7 to 15, and often hit twice.
- **So I can't say if the Collector is fun.** The fight is decided by the teammates before the weapons matter. I never saw the Collector get stronger.
- **Road, rest and shop choices feel real,** with holes listed below. The best moment of the whole test was the big shop selling an Armorslayer and a Hammer just before an armored boss.
- **One thing that looks like a real bug:** a fighter the crowd saves can start the next bout with empty hands.

## How I played

| | |
|---|---|
| By hand | Every move went through buttons. I looked at a picture of every new screen. A small script pressed the buttons for me and read health and roar from memory so I didn't have to squint |
| Fresh | Before playing I read only RUN, PATH, BREAK, REWARDS, CROWD and BOSSES. No PRs, logs or earlier findings |
| Battle animations | On, the whole time |
| Luck | No retries inside a fight. What happened, happened |

**Where my playing was sloppy, so weigh the results:**

- Twice I attacked without reading the forecast and lost someone to the hit back (Teval, Wick). A careful player would not.
- Twice my script pressed A through screens I had not read. Once it picked an elite pack blind and once it began a new run by itself. I replayed the first from a saved moment. The second became run 3, so its fighters and first road were not chosen by me.
- Once a script mistake made my team skip a turn. It cost roar, not the fight.

**What I did not see:** a consumables reward, a danger 2 fight, the Sinking Floor and the Cistern, a gift I could use, the Collector after more than one grab, and the screens after beating the Collector by hand. For that last one I used the builders' shortcut that starts a run after three wins. It is marked below.

## The three circuits

| | Run 1 | Run 2 | Run 3 |
|---|---|---|---|
| Noble's weapon | Axe | Sword | Sword |
| Start | Orsa, Cael | Dunmar, Moth | Wick, Dunmar |
| Bout 1 | Iron Wall, Fire Lanes. Paid training. Won turn 3 | Iron Wall, Fire Lanes. Paid a gear pack. Won turn 4 | Iron Wall, Fire Lanes. Paid a recruit. Won turn 4 |
| Rest 1 | Train | Recruit | Train |
| Bout 2 | Long Reach, Lion's Chain. Paid a recruit. Won turn 3 | The Pack, a blood bout, Colonnade. Paid an elite pack. Won turn 4 | The Killers, Colonnade. Paid a gear pack. Won turn 5, Wick died |
| Rest 2 | Train | Patch up | Recruit |
| Bout 3, the Collector | **Lost on turn 3.** Honest try | **Lost on turn 2.** Honest try | **Lost on turn 4, on purpose,** by standing still to watch |
| Coins earned | 16 | 13 | 11 |

Each run had a new map. All three began with an Iron Wall fight in the Fire Lanes, but that was my pick twice and the script's once.

## The big finding: the step up to the Collector

| | Road fights 1 and 2 | The Collector's bout |
|---|---|---|
| Rival health | 16 to 28, captains 25 to 37 | 40 to 49, the Collector 60 |
| What a rival's hit did to my fighters | 2 to 6 | 7 to 15 |
| Rivals hitting twice | The blade captain only | Most of them, against most of mine |
| My fighters' health | 13 to 23 | 15 to 23 |
| What my hit did | 9 to 17, so two hits a rival | 10 to 16, so three or four hits a rival |

What that did in play:

- **Run 1, turn 2:** I put three fighters on their mage and left it on 9 health. On their turn a blade killed Cael and a brute killed Moth, each in one go. Turn 3 the noble died.
- **Run 2, turn 1:** I braced everyone. Teval, my shield, went from 23 to 5 while braced. Turn 2 he died, and the noble died on the rivals' turn right after.
- **Roar never recovers.** With 40 health each, nobody goes down in the first turns, so roar sits at 0 or 1 by turn 2 or 3. Every fall in all three Collector bouts was "The crowd says: die." The verdict rule, the heart of the design, does not get to work in this fight.
- **Rivals get big criticals on someone off balance.** I saw 36 and 37 on their forecasts. With their damage that ends a fighter.

The road fights taught me the wrong lesson. In them I could walk forward and trade hits. Here that loses the run in two turns.

**I can't tell whether a better player wins.** The builders' own tool that plays circuits by chance says in its first lines that it weakens the rivals "or hardly any circuit would be won this way". That matches what I felt.

## Is the Collector fun?

**I don't know yet, and that is the finding.**

- In two honest tries the Collector never attacked anyone. The teammates won the fight.
- In run 3 I stood still to watch. The Collector walked to the first weapon on turn 2 and took it. Nothing on screen changed: same weapons listed, same attack on the stat screen. **I could not see that they had grown.**
- A marked tile and a weapon that has landed look the same to me: a small weapon picture on the sand. The line "Steel Axe for whoever is first!" helps, but it passes quickly.
- The idea reads well on the road map: "Each weapon they grab feeds them."
- **The Trophy Hall has a good toy.** Stand next to a ruin and Push, and it falls along three striped tiles ("Which one? It hits the stripes."). I only found it by accident, and never got a rival onto the stripes.

## Do the choices feel real?

### The road: mostly yes

- **Good:** the map is easy to read once you move the hand. Team, arena, danger, prize and the crowd's demand are all there. Far fights say "Too far off to see who is there." A fight you can't reach says "The road doesn't lead there."
- **Good:** the prize is what I chose by. "I want the recruit from the road, so I train at the rest" is a real plan, and I made it.
- **Thin:** in all three maps every first-round fight was danger 1. The first step is only a choice of prize.
- **Thin:** the blood bout was not hard. The Pack hit for 2 to 5. Its elite pack was one blue weapon (a Silver Sword) next to two ordinary pairs.
- **Odd:** two fights in the same round were in the same arena, twice (two in the Sinking Floor, two in the Cistern).
- **Odd:** the pictures beside each fight (book, flask, key, shield, red ball, gold ball) mean nothing until you move the hand onto them.

### The rest: yes

- I used all three actions and each time I had to think. Train when healthy, Patch up when Dunmar came back hurt, Recruit after Wick died.
- "One lesson each per circuit" is shown and enforced. "Everyone is fine already" and "Someone needs it" on Patch up are helpful.
- **A healer weakens Patch up.** With Cael's staff I never wanted it.

### The shop: the small one is thin, the big one is good

- **Small shop:** with 5 to 8 coins it is "buy a Vulnerary or not". Fine, but not much of a choice.
- **Big shop:** 13 to 16 coins against three weapons, an Elixir and the basics. I could not have everything. In run 2 it sold an Armorslayer and a Hammer, both 5 coins, before a boss in heavy armor. That felt like finding the answer.
- **Mending is never worth it.** Every mend cost 3, whether the weapon had 9 uses left or 14 of 15. A new one costs 5 and leaves you with two.
- **Uses run low fast.** A steel weapon has 15 uses and I spent 4 to 6 a fight. That pressure is good.
- **You can't use a Vulnerary between bouts.** I bought one for a hurt fighter and had to spend a turn in the fight on it.

### Finish or spare: one side has nothing to show

- Finish pays now: 3 more coins and their weapon.
- Spare should pay later. I spared three captains and looked at three recruit lists after. None was marked as a captain I spared. A "Teval, Shield" turned up after I spared a shield captain, but Teval turned up again in run 3 where I had spared no shield.
- In circuit 1 "their weapon" is an iron lance or iron bow nobody on my team could use.

## Bugs and things that look wrong

Ordered by how much they hurt. "Unsure" means I saw it once and did not dig.

1. **A saved fighter can go into the next bout unarmed.** Dunmar fell at roar 6: "Dunmar falls. The crowd says: live!" His Steel Axe stayed on the sand. My noble picked it up. After the win it was on the rack, and Dunmar held nothing. Nothing told me. I only saw it in "Hands and rack" at the shop. I did not test what happens if nobody picks it up.
2. **How much one fighter can hold is not the same everywhere.** At the shop, Dunmar with two weapons got "Something has to make room." On the sand, my noble with two weapons and a Vulnerary took a third weapon with Take.
3. **Two things on one tile: only one came back.** A runner died where Dunmar had fallen. Take gave me the axe. The runner's sword was gone. Unsure.
4. **Using a staff earns exp.** Cael had "Exp 11" after one Heal. The design says a fight gives one level and nothing else counts. Nine heals would be a free level.
5. **No screen says what a win paid.** Coins just change in the corner. I worked out "purse 3 plus roar" from the design page.
6. **A run that ends goes straight to the title.** "The bout is lost. The run ends here." Then nothing about who lived or what was earned.
7. **Two of three recruits were the same fighter with another name.** Sen and Wick, both Trappers, same five stats, same health, same sword.
8. **Thunder makes Fire pointless.** Both cost 5. Thunder has might 8 and 35 uses, Fire might 5 and 15 uses. Weapons from the game's own list keep their old uses (20, 30, 35, 45) and the new basics have 15.
9. **A gear pack offered a Slim Sword, might 3,** below the steel floor. And a Lancereaver was in four of the four pack screens I saw, once when I already held one.
10. **Encore is missing from the menu at roar 1** but shown greyed at roar 3, with a good help line ("An encore costs 3 roar, and the crowd wants at least 4").
11. **Rival archers walk next to my fighters,** where they can't shoot back, and stay there.
12. **You can't go back from choosing fighters to choosing the weapon.** B does nothing. I started run 2 with a sword by a slip.
13. **After you take a recruit, their row reads "Joined you"** without the name.
14. **Every arena starts the same.** Mine at the same three or four tiles on the left, rivals at the same tiles on the right. The Fire Lanes had no fire. The arenas differ only in where the pillars are.
15. **A pillar in the Colonnade was lying down as rubble** on turn 3 of one fight, and I had not pushed it. A rival may have. Nothing told me. Unsure.
16. **A fallen friend's weapon shows as a small blue card,** not as a sword or a tome. Rivals' weapons show as what they are. Unsure if meant.
17. **One rival is called "Rival".** The others are Guard, Runner, Duelist, Brute, Caster.
18. **The forecast shows "--" for a captain who should hit back.** I think it is the off balance rule. Nothing on the screen says so.
19. **The "x2" mark sits on top of a two-digit might,** so 11 reads as "1 x2". This may be the original game.
20. **The gift at roar 8 came as the bout ended** (the last blow took roar to 8), so it was wasted. Small.

## Things that work well

- The roar meter with its thumb. Blue with the thumb up at 5 and over, red below. I always knew.
- "The captain kneels. Your call." with Finish and Spare. It also works in the middle of a fight and on the rivals' turn.
- "Braced: half" on the forecast.
- Trade places before a bout.
- Take is free and you can still act.
- The Trapper's Snare and Spikes ("Hide it where?"). A guard walked into my snare on the next turn.
- Encore ("Choose who goes again").
- "Give up? The run ends here." with No as the first answer.
- Gear packs name who each weapon is for, and color them by tier.
- "What makes room for it?" and "Goes to the rack."
- The fighters offered at the start change from run to run.

## After the Collector (not played by hand)

I started a run with the builders' shortcut at the moment after a third win. It went: levels, the prize I named, a rest, the small shop, then a map headed "Circuit 2" with new fights. There was no screen marking that a circuit was won.

## What I'd look at first

1. The strength of the Collector's teammates against a team that has had two easy fights. Either the road should hurt more, or the third bout less.
2. The fallen fighter's weapon (bug 1).
3. A sign on the Collector for each weapon grabbed.
4. A pay line after a win and a summary when a run ends.
5. Something to show for sparing a captain.

## Pictures

In the project's shared folder, `arena/pictures/`, named `wave-2-01` to `wave-2-21`. They are not in this repository.

| Picture | Shows |
|---|---|
| 01 pick fighters, 02 road map | The start of a run |
| 03 captain kneels | Finish or spare |
| 04 training reward, 05 rest | The three lessons, the three actions |
| 06 recruits two alike | Sen and Wick |
| 07 big shop, 08 name your prize | Before the big fight |
| 09 Collector first turn, 10 Collector stats | The Trophy Hall and the boss |
| 11 crowd says die, 12 run ends | Run 1's end |
| 13 gear pack, 14 elite pack | The two kinds of pack |
| 15 fallen fighter's axe on rack | Bug 1 |
| 16 two weapons needs room | Bug 2 |
| 17 push stripes | The ruin you can push |
| 18 encore help | The greyed Encore and its help |
| 19 fallen pillar and dropped sword | Bugs 15 and 16 |
| 20 Collector grabs first weapon | Nothing shows it |
| 21 circuit two map | After the shortcut |
