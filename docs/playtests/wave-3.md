# Playtest wave 3: real builds (version 0.4)

Date: 2026-12-30. Tester: a fresh Claude session (Fable 5.2) that did not build any of this.
Nothing was fixed. This page only says what was seen.

## The short version

- **No crash and no freeze** in two whole runs by hand and seven more bouts with dressed-up teams.
- **The game is now too easy for a strong build.** My first run won all nine bouts on the first try,
  in 23 turns in total. No bout lasted longer than three turns.
- **Three things break the balance:** criticals that stack up to 75%, magic against rivals who have
  almost no resistance, and roar that jumps from 3 to 10 with one good hit.
- **Builds do feel different.** A lance wall, a caster team, a crowd team and a hunter team each played
  in their own way. That part works.
- **A weak team still loses early.** My second run ended in bout 2. So the gap between a good build and
  a poor one is very wide.
- **Many rules can't be found in the game.** Roar, bracing, tricks, elements, Boo, Chant costs and class
  powers are not explained where you need them. A list is below.
- **The arenas that should move did nothing I could see** in two or three turns each.

## Method

**What I played.** Patch `the-roar-v0.4.ups`. I built branch `claude/project-thread-7ovr6a` myself and
the patch it made is the same file, byte for byte. I played through the headless emulator, one button
at a time, with the tests' own tools (`game/tests/game.py`, `fighting.py`, `building.py`, `resting.py`).
I looked at a picture of every new screen.

**What I read first.** The design pages RUN, REWARDS, PACKS, CHARMS, CHANTS, PAST_LIVES, CROWD and
`classes/classes.md`. No pull requests, no build logs, no review notes.

**One thing I could not avoid.** The notes of playtest waves 1 and 2 were put in front of me whole when
the session started. I was told to read only the hand-play tips. I can't unread them. Every finding
below is something I saw myself in version 0.4.

**Part 1, by hand from a new run.**

| Run | Start | Team | Result |
|---|---|---|---|
| 1 | Warlord, Steel Sword, was a Duelist | Vey (Blade), Cael (Surgeon), later Kesh (Blade) | Won 9 of 9, free |
| 2 | Warlord, Steel Lance, was a Soldier | Sen (Trapper), Moth (Mage), later Cael, Wick | Lost in bout 2 |

**Part 2, later bouts with dressed-up teams.** I took my own run 1 as it stood before bout 5 and before
bout 8, so levels and numbers are real. At turn 1 I wrote new classes, weapons, charms, pasts and
Chants into memory, the way `building.py` and `random_circuits.py` do.

| Build | Who | Pasts and Chants | Played |
|---|---|---|---|
| Criticals (run 1, earned in play) | Hero, Swordmaster, Assassin, Bishop | Duelist. Switch, Headliner, Shields Up | Bouts 5, 6, 7, 8 |
| A. Lance wall | General with Siegmund, legendary General, Paladin, Bishop | Soldier, Priest. Shields Up, Loyal Crowd, Scars | Bouts 5, 6 |
| B. Casters | Sage with Excalibur, Druid, Mage Knight, Rogue | Scholar, Thief. Boo, Stagehands, Trap Gallery | Bout 5 |
| C. Crowd | Legendary Berserker with Garm, legendary Hero, Warrior, Ranger | Performer, Brawler. Showstopper, Arm Me, Underdogs | Bout 5 |
| D. Hunters | Legendary Sniper with Nidhogg, legendary Wyvern Lord with Vidofnir, Rogue, Valkyrie | Thief, Sailor. Trap Gallery, Stagehands, Season Tickets | Bout 8 |

**Control.** Builds A, B and C met the very same bout 5: the same five rivals on the same sand, from the
same saved moment. Only the team's dress differed. Run 1's own team met a different bout 5.

**Blind spots.**

- Battle animations were off almost all the time. I can't speak for how fights look or how long they take on a phone.
- Dressed-up teams keep the numbers of the fighters they were made from. A real Sage would have other numbers than a Hero turned Sage. Treat exact damage as rough.
- Bout 7 was played with the critical build only, bout 6 with two builds, bout 8 with two. That is thin.
- One try per build. Luck was not measured. Nothing here is a win rate.
- I never saw a relic offered in play. All relics I used were written in.
- I did not test Suspend, the unlock record, the other houses (only Warlord), or sound.
- In part 2 my helper script walked through some rest screens blindly. It bought things and swapped a fighter. That is my tool, not the game. I say so where it matters.

## What happened, bout by bout

### Run 1: the critical build wins everything

| Bout | Rivals' health | Turns | Who fell |
|---|---|---|---|
| 1 to 3 (circuit 1, the Collector last) | 11 to 28, then 34 to 60 | 2, 3, 3 | nobody |
| 4 | 36 to 53 | 3 | nobody |
| 5 | 51 to 81 | 3 | Vey, saved |
| 6, "Their best" | 59 to 93 | 2 | nobody |
| 7, blood bout "The Killers" | 54 to 99 | 3 | the noble, saved |
| 8 | 52 to 91 | 2 | nobody |
| 9 | 70 to 99 | 2 | Kesh, saved |

- Vey had 25% critical at level 1, 51% in bout 2 and 56 to 75% from bout 3. Kesh reached the 75% ceiling at level 3 with a Slim Sword.
- A critical does triple damage. Rivals with 51 to 99 health fell to one attack.
- In bout 8, legendary Assassin Kesh downed four rivals in a single turn. All five were down in turn 2.
- The Collector (60 health) fell on turn 3. The last captain (99 health) fell on turn 2.
- Only the captain of bout 7 felt dangerous (99 health, power 20, speed 26, defense 17).
- Coins after each bout: 8, 14, 14, 28, 38, 14, 26, 43. I always had enough.

### Run 2: a plain team loses at once

- Bout 1 was won in 3 turns, but Sen fell at roar 4 and died. The rule "5 roar saves the fallen" worked as written.
- Bout 2 was a blood bout on the map of circuit 1. Three of mine fell and were saved, then Moth fell at roar 4 and the run was over. The rival captain had 2 health left.
- The end page said "Bouts won: 1 of 9". It did not list Sen, who had died one bout earlier.

### The four builds

| Build | Bout | Turns | Who fell | How it felt |
|---|---|---|---|---|
| A. Lance wall | 5 | 5 | nobody | Slow and safe. Rivals did 0 to 4 damage while the wall stood together. Rivals died on their own attacks. |
| A. Lance wall | 6 | given up on turn 5 | the noble and a General on one rival turn | The moment the wall opened, the captain cut through it. Roar was 4, one short of a save. |
| B. Casters | 5 | 4 | nobody | Everything melts. Nobody of mine went below half health. |
| C. Crowd | 5 | 3 | Kesh, saved | Roar 3 to 10 on the first attack. Then an encore every turn. |
| D. Hunters | 8 | 3 | Cael, saved | The noble never moved. They shot from the start tile all bout. |

So yes, they feel different. The wall waits, the casters burn and freeze, the crowd team snowballs, the
hunters never get touched. That is the best news of this wave.

## What breaks the game

1. **Criticals stack too high.** Three Duelists, the Blade's bonus, Swordmaster and a thin sword reach 75% at level 3. A critical triples. From bout 3 on, most attacks were one-hit kills.
2. **Rivals have almost no resistance.** In bout 5 the rivals had defense 7 to 13 and resistance 1 to 2. In bout 8, defense 9 to 16 and resistance 3. A caster hit for 25 to 27, twice, where a fighter hit for 10 to 17. In one rival turn the casters' answers took a brute from 57 to 7 and an archer from 51 to 1.
3. **Excalibur with a Sage.** One attack on a guard: the forecast said 14, the guard lost 42, the guard beside lost 21, both froze, and then a teammate got a free move. It lost no uses.
4. **Roar from 3 to 10 in one attack.** Legendary Hero with a Peacock Sword and a Performer team: one critical kill on turn 1 filled the roar. After that, an encore every turn and nobody can die.
5. **A second class gives its whole power.** A General who is "also a Paladin" rides on after attacking. A Druid who is "also a Necromancer" raises the dead. Every level 6 fighter has two powers.
6. **A Paladin's ride is a whole new move.** After attacking from the middle, Kesh rode seven tiles to the far corner.
7. **The legendary Sniper** shoots anyone on the sand from the start tile, twice, for 26 to 29, and nobody can answer.
8. **Raise brought a Guard back with full health** (61 of 61) on my side. In run 1 a raised archer came back at half. I don't know which is meant.
9. **Names come far too fast.** Bout 1 of run 1 gave three names (Giantslayer, the Ox, the Peerless). Bout 1 of run 2 gave four. Run 1 had three legends by bout 7. The design aims at one or two a run.
10. **Rival health grows, their danger doesn't.** Health goes from 11 to 28 on the first road to 70 to 99 at the end. But they still die in one or two attacks, and they seldom hurt a good team.

## What did nothing

- **The arenas.** Cistern, Lion's Chain, Sinking Floor and Fire Lanes showed no notice and no effect in the two or three turns my bouts lasted. Either they start too late or they don't run. I could not tell which.
- **Hidden traps.** Rivals did not step on my snare (run 2, bout 1) or my spikes (build D, bout 8). They stopped beside them. One blade did step on spikes in run 2, bout 2, and one captain in build B.
- **Sparing a captain.** I spared four in run 1. None came back, none was in a recruit list, and nothing said what sparing gave me.
- **The Hexer's curses.** My Druid (once a Hexer) attacked three times. I saw no curse and no word about one.
- **The Rogue's knock-loose.** Two attacks, nothing shown.
- **Mage burns.** In run 2 no burn showed after Moth's hits, on screen or in memory. A Firebomb did burn.
- **Stagehands, Underdogs, Showstopper, Scars, Loyal Crowd, Season Tickets.** I owned each for one bout and never saw a sign that one of them fired. Some may have. The game didn't say.

## Rules you can't find in the game

Roar and the crowd:

- No page says what raises roar, what lowers it, that 5 saves the fallen, or what an encore costs.
- Bracing for a turn cost 2 roar (3 to 1). Nothing says that standing still bores the crowd.
- The first Chant is picked before roar, encores or sure criticals have been explained.
- The Chant menu shows names only. No cost, no words. Boo took 2 roar at once, with no "are you sure".
- I never learned from the screen what Boo does to the rival.
- The Chant menu lists only Chants you can call now. With three quiet Chants there is no Chant command at all.
- Arm Me stays in the menu after it was used, though it is once a fight.
- Encore fires at once when only one fighter has gone. No cost shown, no question.
- "Danger 1" and "Blood bout" on the map are not explained. Nor is the green crowd wish, such as "down someone by turn 2".

Fighting:

- "Wait" is called "Brace", and the forecast says "Braced: half". Bracing and "one answer per turn" are explained nowhere.
- The forecast gives no reasons. Critical jumped by about 30 when the target could not hit back (15% to 46%, 51% to 75%). A General showed "hit 100, crit 38" once and "hit 73, crit 8" next turn against the same rival.
- The stat page shows critical 5 where the forecast shows 25.
- The Devil Sword's cost of 3 health is not in the forecast. It struck twice and cost 6.
- Finish them or Spare them: the menu says nothing about what each gives.
- Sparing the captain does not end a "Beat them all" bout if others still stand. Nothing says so.
- Teval healed 9 health during a rival turn in build A. I could not find out why.
- When Vey's sword broke on the rivals' turn, no notice came.

Classes, tricks and troubles:

- A starter's power (Blade +10 critical, Crusher and so on) is shown nowhere. "Classes" and "Team" open "Deeds and names".
- "Element" offers Fire, Frost, Spark with no words. After you pick, nothing shows which one is on.
- "Enchant" asks "Whose weapon, or which trap?" and then uses up the turn. No word on what it did or for how long. A small flame by the fighter is the only sign.
- Frozen and burning show as small marks on the fighter. No page says what frozen, burning or the third trouble do, or what "coming undone" is. I never saw anyone come undone.
- Excalibur asks "Whom does the wind carry?". I had to try it to learn that a teammate gets a free move.
- In smoke, a caster's Attack command is simply missing. No reason given.
- The Firebomb burned my own Druid beside the captain. The text says "a rival and all beside them". True, but easy to miss.
- A second class adds only the power, not the weapons. Cael, "also a Necromancer", still could not use Flux. Not said.
- "Pick a class" at level 3 shows a face but no class name, and the numbers come only after you pick.
- The Team page shows "Sword 4, Axe 2" with no words, and not the second class.
- Showy weapons (Peacock Sword, Ribbon Bow) show only numbers in a fight. Their special rule can't be read there.

Between bouts:

- Past rows "2:" and "3:" are not explained on the pick screen.
- Three look-alike things: Trade places before a bout, the Swap command (free, but uses the action), and Switch (a Chant, 1 roar).
- The Mend list doesn't say whose sword. Mending costs 3 coins even for one missing use.
- When "one lesson each per circuit" turns over is unclear.
- A captain's weapon goes to whoever finished them, even if they can't use it (a bow to a swordsman). If hands are full it drops, unseen.

## Text that runs over or reads wrong

- The map menu has ten rows when Encore is listed. "End" runs off the bottom of the screen. (`wave-3-03`)
- In the forecast "×2" is drawn over the Mt number. (`wave-3-04`)
- Physic: the text stops at "Restores HP to". (`wave-3-06`)
- "Kesh is now a Assassin", "Also a Assassin", "is now also a Assassin".
- "Pasts, names and Chants": the line under it ends mid-sentence, "What they did before, the names".
- "Moves 6 to 6" on Before and after.
- "Uses 11 of 15 Rack is full. It is lost!" runs together.
- The house screen says "Their power isn't built yet."
- Heal still says "Restores some HP."
- Stat pages still show leftovers of the old game: Str beside Pow, Luck, Aid, Trv, Affin, Cond, weapon ranks D and A. (`wave-3-08`)
- The item box in a fight shows "Affin" and cuts "Peacock Sword" to "Peacock".
- The title screen is still the old game's.
- The encore picker's hand is hard to see. (`wave-3-12`)

## What worked well

- The road map. The pack screen with a look inside, colors by tier and "For:".
- "Who takes it?" and "What makes room for it?", with the charm slot and "Rack is full. It is lost!".
- Promotion with "Before and after". The choice to become a legend.
- The pay line: "Purse 3, roar 5: 8 coins."
- "One encore a turn is all the crowd will pay for." Clear help in the right place. (`wave-3-13`)
- Charm and consumable texts in the item list: Thrown Rose, Caltrops, Smoke Bomb, Firebomb. Short and exact.
- The Smoke Bomb's cloud on the sand, the flames on the burning, the heart where someone was saved.
- Arm Me offers silver weapons that fit the team, and marks where the gift lands.
- Take from the sand and attack in one turn. The Bishop's wide heal. Headliner. Switch. Beggar's Bowl, Cracked Mirror, Wind Sword, Rapier, Headstone.
- The Paladin's ride, the Wyvern Lord's flight, the wall of Generals: each is felt at once.
- Give up asks first.
- The end pages: "You are free" with bouts won and captains spared, and "The run ends here".

## Can a new player understand it without the design pages?

| Thing | Verdict |
|---|---|
| Promotions | Mostly yes. Before and after is clear. The class name is missing on the first pick. |
| Legends | Yes, the choice is clear. They come too often to feel special. |
| Charms and consumables | Yes. The best-explained part of the game. |
| Relics | Half. Their numbers show, their special rule doesn't. I never saw one offered in play. |
| Chants | No. Names without costs or words in the fight. Quiet Chants give no sign. |
| Tricks (Element, Enchant, Trap, Raise) | Half. Trap and Raise are clear. Element and Enchant are not. |
| Troubles and coming undone | No. Marks appear, nothing explains them. I never saw the undone state. |
| Roar | No. The most important number has no rules page. |

## What I would look at first

1. Put a ceiling on stacked critical well below 75%, or make a critical less than triple.
2. Give rivals resistance in step with their defense.
3. Slow roar down so one hit can't fill it.
4. Check that the moving arenas start early enough to matter in a three-turn bout.
5. One rules page for roar, and costs in the Chant menu.
6. Fewer names per bout.

These are a tester's guesses. The numbers behind them are one try each.

## Pictures

In `/mnt/project-files/arena/pictures`, not in this repository.

| File | Shows |
|---|---|
| `wave-3-01-pick-pasts-2-and-3` | Past rows "2:" and "3:" with no words |
| `wave-3-02-road-map` | The road map |
| `wave-3-03-map-menu-end-cut-off` | Ten rows, "End" off the screen |
| `wave-3-04-forecast-x2-over-might` | "×2" over the Mt number |
| `wave-3-05-forecast-braced-half` | "Braced: half" in the forecast |
| `wave-3-06-physic-text-cut` | "Restores HP to" |
| `wave-3-07-pick-a-class-no-name` | A face, no class name |
| `wave-3-08-rival-stat-page-leftovers` | Old labels on the stat page |
| `wave-3-09-brace-in-menu-cond` | Brace in the menu, "Cond ---" |
| `wave-3-10-raised-archer` | Raise in run 1 |
| `wave-3-11-become-a-legend` | The legend choice |
| `wave-3-12-encore-picker` | Who goes again, hand hard to see |
| `wave-3-13-one-encore-a-turn` | The help text for a second encore |
| `wave-3-14-switch-chant` | Switch |
| `wave-3-15-trap-menu` | Snare and Spikes |
| `wave-3-16-you-are-free` | The end of a won run |
| `wave-3-17-bout-is-lost`, `wave-3-18-the-run-ends-here` | The end of a lost run |
| `wave-3-19-brace-menu-general` | A General's menu |
| `wave-3-20-element-menu-no-words` | Fire, Frost, Spark |
| `wave-3-21-boo-choose-who` | Boo |
| `wave-3-22-wind-whom-carry` | Excalibur's question, two frozen guards |
| `wave-3-23-smoke-bomb-text`, `wave-3-24-smoke-on-the-sand` | Smoke Bomb |
| `wave-3-25-guard-gets-up` | Raise in build B |
| `wave-3-26-firebomb-burns-ours-too` | Flames on the captain and on Cael |
| `wave-3-27-thrown-rose-text` | A charm's text |
| `wave-3-28-arm-me-list` | Arm Me |
| `wave-3-29-enchant-whose-weapon` | Enchant's question |
| `wave-3-30-spikes-nobody-steps-on` | Rivals standing beside the spikes |
