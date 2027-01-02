# Questions for Tyler, for the very end

Tyler, 2026-12-30: "If you have questions that you encounter. Go with your gut for now, note them in a doc for me to review at the very end."

**For everyone building:** add a row under your own piece only, so pull requests don't clash. Say what you chose and why in a line, and how hard it is to change. This page is public, so nothing private goes in.

## Foundation

| Question | What we chose | Why | To change it |
|---|---|---|---|
| What counts as version 1? | Milestones M0 to M6. The rest (M7) is later | The sign-off page parks vows, the tavern and unmarked stops, and new drawings are "a huge thread for later" | Easy: more pieces |
| Patrons and quarters were parked until a whole run is playable. In or out? | In, as the very last pieces | A whole run is playable by then, and they are in M5 and M6 | Easy: leave the PR out |
| Should we stop after the first fight and ask if it is fun? | No stop. The fight goes to your phone, and building goes on | "Keep going until you have a complete v1" | Say so any time after playing it |
| What does the noble look like for now? | Eirika, called "Noble" | The lord figure with a sword is hers. Ephraim's class number doubles as "something in the way" in the original code | Easy, in `tables/foundation.toml` |
| Rivals in fight 1 hold iron, though steel is the floor for you | Iron | The simulator's fight 1 rivals have 6 attack with the weapon counted. With steel they would have at least 8 | Easy: one word each. If you want no iron at all, their strength would have to go below zero |
| Should a new version of the game carry on a suspended fight? | No. The fight is dropped, unlocks stay | A changed version could misread the old numbers | Some work, for each version |
| The original shows a chapter title for eight seconds | Skipped. A bout fades straight in | Runs are short and start often. Titles are pictures, so each arena would need one | Easy to bring back, with art |
| Does your turn end by itself once everyone has acted? | No. You choose End | With everyone done, you may still want to buy an encore | Easy: one line, and it is in the options menu |
| The review's second look found one problem only half fixed. `CLAUDE.md` says to stop and ask you then | Fixed it and went on | The cause was clear, one word fixed it, and you said to go with my gut | Say so if you want to be asked after all |

## 1a Fight rules

| Question | What we chose | Why | To change it |
|---|---|---|---|
| If the first strike throws someone off balance, do they still hit back in that same exchange? | Yes. They can't from the next attack on | The design says it starts once the exchange is over. In the demo they could not answer | Easy, but it makes the winning weapon much safer to attack with |
| Does the triangle also change damage by 1, as in the original? | No, only the chance to hit, by 15 | The design names only the chance. The triangle already throws people off balance | Easy: one line |
| How many strikes when hitting back? | Always one, also with a brave weapon or for someone much faster | "Everyone hits back once a turn", and the design gives the second strike to the attacker | Easy |
| When does a lost balance end, for someone who acts without walking? | It ends too | Standing still and swinging would otherwise be worse than one step to the side | Easy |
| Does a hit for 0 damage throw someone off balance? | Yes, any hit that lands | Good footing against heavy armor is what makes armor beatable | Easy: one line |
| What happened to Wait? | It is Brace now, in the same place. After an attack nobody braces | Bracing costs nothing, so a plain Wait next to it would be a trap for beginners | Easy: a separate command |
| Does a critical on someone who braces get halved? | Yes: doubled, then halved | "The next hit does half", with no exceptions to learn | Easy |
| Luck, weapon weight, supports, weapon rank bonuses, and cover from terrain against being hit | They change nothing in a fight. Terrain that adds defense still does | The chance to hit in the design has none of them | Easy, one line each |
| Experience for fighting | Off. Weapon ranks don't grow either | Levels come from winning bouts, and mastery has its own rules | Easy |
| The forecast has room for one strike. What if the second is different? | A line below shows it: damage, chance to hit, critical. The large forecast (an option) has no room, so it only shows the first | A braced target takes half once, then full | Easy to drop |

## 1b The crowd

| Question | What we chose | Why | To change it |
|---|---|---|---|
| Everyone of yours is down, but the crowd let some of them live. Is the bout lost? | Yes, and the run with it | Nobody is left to win it. Living at 5 roar saves people, not a lost fight | Easy |
| A fast fighter strikes twice. Is a paid critical both strikes? | Only the first | "One attack" could mean either. The simulator that the price of 3 comes from has it as one | Easy |
| Does a missed attack count as attacking, for the crowd? | Yes | You took the risk, and the dice shouldn't cost you roar twice | Easy: one word |
| Does a critical that does no damage please the crowd? | Yes | The rule says "you land a critical", and says nothing of damage | Easy: one word |
| Rivals downed by a falling pillar | Paid like a trap: 1 roar, and on their turn only if you attacked | The page says "traps and fire", and a pillar is the same kind of thing | Easy |
| Where are the two things you can buy? | Encore is in the menu on empty ground, or on someone who has gone. Sure crit is under Attack, only when a rival off balance is in reach | No new buttons to learn. Both are gray with a reason when you can't afford them | Some work |
| The roar isn't shown during battle animations | Only on the map, at the top middle | You choose on the map, and the battle screen has no free spot | Some work |

## 1c The floor and the Trapper

| Question | What we chose | Why | To change it |
|---|---|---|---|
| When does a pushed pillar fall? In the demo it fell at once | After the rivals' turn, with stripes until then | The design says the floor acts once a turn, after the rivals, and shows it ahead | Some work, and the stripes would lose their point |
| Is pushing your whole action? | Yes, like an attack | 12 damage to everyone in a row is worth one | Easy |
| Does the pillar's own tile hurt too? | Yes. All striped tiles do the same | One rule for stripes: be somewhere else | Easy |
| A pillar does 12, spikes 9 and a snare 3, and people in the first fight have 10 to 19 health | Kept, as the design has them | They must stay under it for a whole turn. The playtest will tell if it is too much | Easy: numbers in `tables/floor.toml` |
| If both sides fall to one pillar, who is counted first? | The rivals. So the roar they pay can still save one of ours | The kinder order | Easy: swap two lines |
| If the last rival and your noble fall together? | The bout is lost | The noble must not fall | Easy |
| Three traps at most: for each Trapper, or for the team? | The team | Simple to see, and two Trappers would fill the floor | Easy |
| How long does a snare hold? | The rest of that turn, and the whole next one. They still hit whoever is beside them | If it only ended the walk, the rival would be free before you could use it | Easy: one number |
| Do our own people set off our traps? | No. Rivals who fly don't either | Traps should be fun to place, not a chore to remember | Easy |
| Can traps be seen? | You see them, the rivals never do | The design says rivals can't see them | Easy |
| Can you take the walk back after hiding a trap? | No. You can still attack, push or brace | Otherwise one Trapper could look everywhere first | Easy |
| What happens to a trap under a falling pillar? | It is gone | It is under a pile of stone | Easy |

## 1d Rivals who plan

| Question | What we chose | Why | To change it |
|---|---|---|---|
| Do rivals gang up on the noble? | No, not for a scratch. But a rival who has a fair chance to fell them takes it | Everyone hunting the noble would make every fight about hiding one person | Easy: one number, `FELLING_LORD` in `game/src/rivals.c` |
| What does a rival do who can't reach anyone? | Walks closer and braces, so your first hit on them is halved | The simulator's rivals did, and our win rates come from it | Easy: one line |
| May a rival step onto a marked tile? | Only if nobody can be attacked from any other tile, and only if the attack is worth what the floor will do to them | They used to take any attack, even one that killed them | Easy |
| Do rivals wait for each other? | Yes. If one can knock someone off balance and another gains from it, the first goes first. They plan one step ahead, no more | It is the same "one sets up, the next finishes" as yours, and you can still see it coming | Some work to make them plan further |

## Join 1

| Question | What we chose | Why | To change it |
|---|---|---|---|
| The last rival and the last of yours go down together, and the crowd lets the noble live. Won or lost? | Won | No rival is left and the noble lives. If the noble dies, or a rival still stands, it is lost | Easy |
| The original has an option that ends your turn once everyone has gone. It is off, but what if you turn it on? | The turn still waits while you could buy an encore, and ends by itself when you can't | An encore is for exactly that moment | Easy |
| One test of the floor failed once the rivals were joined in, and `CLAUDE.md` says to ask before touching a test | Changed how it is set up, not what it checks | It measured a rival with nobody in reach. Rivals now brace then, which halves the hit it measured | Say so if you want to be asked after all |

## Fixes 1, after the first playtest

| Question | What we chose | Why | To change it |
|---|---|---|---|
| One hit felled almost every rival, so setting someone up was worth nothing. And whoever stepped forward on turn 1 died. What changes? | Rivals have half again the health and three quarters of the attack, and start further apart. In fight 1 their health went from 10 to 16 up to 15 to 24, and their attack from 6 to 11 down to 5 to 8 | Before, 39% stood after the first hit, now 84%. Whoever went forward fell 75% of the time, now 8%. Wins went from 23 to 21 of 24, and turns from 4 to 5 ([numbers](devtools/STURDY_SIMS.md)) | Easy: two numbers |
| Should that count for all nine fights? | Yes, as a rule for all of them. It comes on top of the 0.65 in B67 of the design, which has a line about it now | Wins stay the same in fights 2 to 8. Fight 1 of a run gets about 11 points harder and may need a weaker team | Easy |
| Which weapons can the noble pick? | Steel sword, lance, axe or bow, once, on the first turn of a fight | The sign-off page says "a weapon you pick". No magic yet, since the noble has no magic to use it with | Easy |
| How do you drop a fight you suspended? | "Give up" in the map menu. It asks first, with the cursor on No. Holding Select while you press Start on the title still works too | You had to know the button before | Easy |
| Rescue, Trade and Discard | Gone from the menus. Whoever uses an item still can | Our rules have no carrying, and throwing away your only weapon ends the fight for that fighter | Easy to bring back |
| Do the options last when you start a new run? | Yes, they stay as you left them | They were reset every time | Easy |
| What is left of someone who fell? | A gravestone where they fell, or a heart if the crowd let them live | Both simply vanished before | Easy, and see the art list |
| When all of yours are down, the words said the noble had fallen, even if they lived | They say the bout is lost | True in every case | Easy: one line of text |
| A menu hides the roar meter for a moment. The design says it is always visible | It hides while a menu lies over it | It showed through the menu | Easy, but the menu has to move then |
| One older test carried a fighter with Rescue, which is gone. `CLAUDE.md` says to ask before touching a test | The test now sets up the carrying by itself. What it checks is unchanged | You said to go with my gut | Say so if you want to be asked after all |

## Fixes 2, after the circuit playtest

| Question | What we chose | Why | To change it |
|---|---|---|---|
| **We changed older tests. Is that fine?** Your rules say to ask first | One expected a fighter the crowd saves to drop their weapon, which is no longer the rule. The one about graves now has a fighter without a weapon, since a weapon on the tile shows instead. One about rare rewards looks at 24 runs in place of 6, because 6 was too close to luck. The whole-circuit test uses another run, for the roads are dealt differently now. The one about later rivals knows that a blood bout is stronger. Nothing else they check is weaker | You said to go with my gut | Say so if you want to be asked |
| The crowd saves someone. Their weapon? | They keep it | It stayed on the sand and they could begin the next bout with empty hands | Easy |
| How hard is the Collector? | The three beside the Collector are 13% weaker than before. The Collector is the same. A computer player with a promoted team now wins 85%, and won 56% before ([how it was measured](devtools/CIRCUIT_1_REAL.md)) | The playtest never beat them, and the three decided the fight | Easy: one number |
| How hard is a blood bout? | Everyone in it is 14% stronger, and the captain 30% more on top. The computer player wins 68% of them, and all of the other second bouts | It paid the best pack and was as easy as any other | Easy: two numbers |
| Can the very first round have a danger 2 fight? | Yes, at most one of the three. Never a blood bout | It pays better, and there is always an easier one to pick. The computer won 14 of 14 | Easy |
| **What is an "ordinary gladiator" a nobody loses to (B58)?** | One of those in the first big fight. All ten starters lose to them, and the best, Crusher and Shield, win 2 fights in 5. For that the Shield starts with 20 health in place of 21. **Against the weaker numbers GROWTH.md once gave, six of ten would win, and against rivals of the second bout all ten do** | Nobody in a run has GROWTH.md's numbers any more, since rivals got sturdier. The first two bouts are easier on purpose | If you want nobodies to lose from the start: stronger rivals in bouts 1 and 2, or weaker starters |
| How many weapons in hand? | Two at most, wherever they come from: shop, reward or sand. Items on the sand keep the old limit, and what doesn't fit goes to the rack after the bout | The shop said two and the sand allowed four | Easy |
| How do you see the Collector grow? | A line says what they took and how much stronger they are, and their attack on the stat screen counts it | Nothing showed it | Easy |
| What does the last page of a run show? | Everyone in the last bout with class and level, who fell in it, bouts won and captains spared. Any button goes on | It went straight to the title | Easy. The hall of 5b may take its place |
| The three recruits | Three different starting classes, as long as enough are left | Two of three were the same fighter with another name | Easy |
| Two fights to choose from in the same arena? | Not any more in a round. No road leads through one arena twice either | With five arenas, one of the second round's is always one you could have had in the first | Easy |
| Left as they are | Thunder and Fire have the same uses since 3c, no reward is weaker than steel, and mending goes by the weapon's price. Encore isn't in the menu while nobody has gone yet. The gift that comes with the last blow stays lost | The first three were settled by piece 3c. The others are the rules as written | |

## Fixes 3, after the builds playtest

| Question | What we chose | Why | To change it |
|---|---|---|---|
| How high can critical go? | 40% before level 6, then 75%. Only our side has the lower ceiling | At level 3 the playtest had 75%, and a critical triples. Strong builds should bloom from the second circuit on | Easy, two numbers |
| How many names can someone earn? | One a bout for the whole team, the rarest that was earned, and none in the bout right after. Each keeps two, and a rarer one takes the place of a commoner | There were so many that none meant anything. A won run ends with about four | Easy |
| How much roar can one attack bring? | Four at most, whatever comes together. What a captain's end pays comes on top | One attack took it from 3 to 10 | Easy, one number |
| What is a second class worth? | Its power in a smaller form where the whole breaks the game: Swordmaster, Assassin, Paladin and Necromancer. All others are whole | Two whole powers at once beat everything | Easy for each. The pick page says what is smaller |
| How far does a legendary Sniper shoot? | Five tiles. It was the whole arena | They could stand in a corner and nobody reached them | Easy, one number |
| Where are the rules in the game? | "Guide" in the map's menu, with Rules, Classes and Team in it | That menu was full, and "End" fell off the screen | Easy |
| How much health does Raise give? | Always half. With a Grave Candle all of it, and then the game says so | The playtest saw someone get up whole, and nothing told why | Easy |
| Which numbers does the stat screen leave out? | Luck, body size, aid, travel and affinity | Our rules don't have them | Easy |
| **We changed older tests again** | Those that knew the old rules or titles: how far the legendary Sniper shoots, that the page for a class now names who picks, the Chants menu with one more row, and Team and Classes behind the guide. In two about names nobody is alone or outgrown any more, because a rarer name would push out the one they look at | The design changed first. Nothing else they check is weaker | Say so if you want to be asked |

## Fixes 4, after the whole-run playtest

**The first question is yours: should more of your people live when they fall?** The numbers are your table from 2026-12-29 ("Yeah those seem fine for v1"), so we left them alone. The playtest lost 11 of 12 who fell. The computer player, over 72 whole runs, does better but still loses most:

| Rule | Falls | Roar was 5 or more | Lived | Whole runs won |
|---|---|---|---|---|
| **As it is:** 5 roar saves, the drain begins on turn 2 | 138 | 39% | **39%** | 10 of 36 |
| 4 roar saves | 128 | 38% | **52%** | 10 of 36 |
| The drain begins on turn 3 | 147 | 55% | **55%** | 10 of 36 |

Same 12 seeds and the same three houses in each row (the Crowdpleaser has no falls). So either change saves about one more in seven, and neither made runs easier to win. Two thirds of all falls come on turns 1 to 3. **Our gut:** begin the drain on turn 3. It saves the most, and it needs no new number to remember. Easy to change, one number each. Margins are about 8 points.

| Question | What we chose | Why | To change it |
|---|---|---|---|
| How strong is a legendary Great Knight's charge? | All of it on the first in the line, **half** on those behind, and never both Twins at once. The tiles it reaches are marked | It ended bouts by itself from bout 6 on | Easy |
| Should felling a Twin by hitting back count? | Yes: a Twin who goes down on the rivals' own turn stays down through your whole next turn. They still get up at **full** health, as B76 says. Half health is the other way to go | They were up again before you could use it | Easy |
| Does waiting on turn 1 always pay? | Less than it did. Rivals who can't reach anyone on their first turn stay out of your reach instead of walking in one by one | The playtest called standing still "always right" | Easy, one line. 21 of 48 whole runs were won with it and 14 of 48 without, which is within luck. Bouts take a third of a turn longer |
| What do arena commands need? | One line before the bout (Push, Smash and the others), and a page for each in the guide | Nothing taught them | Easy, only text |
| Which arenas can a run begin with? | The Colonnade, the Fire Lanes and the Cistern. The Lion's Chain and the Sinking Floor come later | Those two punish you before you know the rules | Easy |
| Does the Crowdpleaser meet a blood bout in the first circuit? | No, a bout of danger 2 with a pack for it | The playtest lost it three times. They begin with nothing that could carry them through | Easy |
| What may the noble feed to a beast? | Anything but the last weapon they can fight with | One wrong press and they stand there with bare hands | Easy |
| Should the Standard Bearer get weaker and the Beastmaster stronger? | Neither. With a player who feeds beasts they win 40% and 33% of 48 runs each, the Warlord 46%. All four houses together win 34%, and you wanted about 1 in 3 | The gap was mostly a computer player who didn't feed. The Crowdpleaser is behind with 17%. We left that, because this player doesn't plan around the roar: worth a look when you play them | Easy, numbers. [WHOLE_RUNS.md](devtools/WHOLE_RUNS.md) |
| How many things can someone hold? | Two weapons, one item and one charm, the same everywhere. On the sand a second item used to go through | The playtest was told two different things | Easy |
| Does attacking pick up what lies under you? | No. Choose Take first, or Wait there | The menu offers both, and the playtest hadn't chosen it | Easy |
| What does the last page say of the dead? | Everyone who died in the run is named, in gray, up to eight | They were simply missing | Easy |
| How is a change shown that doesn't hurt? | Four red corners around it, and "Next" or "Changes" in the box about a tile. The Favorite's light and Memory Lane | Stripes mean danger, and these aren't | Easy |
| **We changed older tests** | Those that knew the old rules: the Great Knight's full damage behind the first, "Sure crit" in the menu when it can't be paid, feeding the only weapon, rivals who walk into reach on turn 1 (two tests, now on turn 2), and the Colonnade without its line. One about two messages in a row now gets the second from a captain, because attacking no longer picks things up | The design changed first. Nothing else they check is weaker | Say so if you want to be asked |

## 2a Run and road

| Question | What we chose | Why | To change it |
|---|---|---|---|
| **We changed two tests. Is that fine?** Your rules say to stop and tell you first | One about how the first arena fades in now asks for that fight by name, and checks the same as before. One about losing, `test_the_run_ends_when_the_noble_falls_last`, counted 9 people after pressing Start again. It now checks that a fresh bout is on: turn 1, everyone alive and at full health | Start used to open one fixed fight of 9 people. It now opens a new run, with 6 or 7 | Easy |
| What does a noble with a lance, axe or bow look like? | The class that carries that weapon, with the noble's own numbers. Only how far they walk and how heavy they are come from that class | The original can only draw a Lord with a sword. The next step is art, or the noble's classes in 3a | Needs art |
| Which arenas can turn up where? | Any of the five in any circuit. The big bout is always in the Trophy Hall | Only the Colonnade works fully so far. 4a makes the others' floors move | Easy |
| May the map show an arena twice in a circuit? | Yes, in the second round, but no road leads through it twice | Five road arenas can't fill six stops. You never fight in one twice in a circuit | Needs a sixth arena |
| Which teams can turn up? | Four team types and two scratch teams a circuit: Long Reach, Iron Wall, the Pack, the Killers | The other types need classes and tricks of wave 3 and 4 | 4c does it |
| How gentle is the very first round? | No blood bout and no Killers. No danger 2 either, until Fixes 2 changed that | A run shouldn't end on its first choice | Easy |
| How many rivals? | Three in bouts 1 and 2, four from bout 3. One more for danger 2 or 3. A blood bout is stronger too, see Fixes 2 | Your sign-off list says three, then four. PATH.md says "one more enemy" | Easy |
| Rivals' weapons | Iron while they are weak, steel once their numbers allow it | With steel, the first rivals would hit harder than the simulator's | Easy |
| Who is the boss of circuits 2 and 3? | Nobody yet: a strong team with no special rule | No boss may come twice, and 4b builds the others | 4b does it |
| Someone spared at the end of a bout | Half health at the start of the next, for that bout only. Nothing changes if they are patched up | BREAK.md | Easy |
| A dead fighter's gear | Goes to the rack of four. What doesn't fit is lost | The rack has four places, and a full one can't ask during the closing words | Some work |
| The crowd's demand | One a bout: someone down by turn 2, the noble strikes the last blow, or everyone standing draws blood. It pays 2 roar, once | The three of Full Voice, which you liked. No piece had it, and the map must show it | Easy |
| Do we ask before a bout starts? | Yes, a small menu: Fight, or Trade places | You wanted to place the team. One press goes past it | Easy |
| Does switching off while placing the team keep the places? | No, it comes back to that menu with everyone at their usual places | Nothing is lost but a few presses | Some work |
| The Warlord's power | Not in yet, and the screen says so | It is listed for the fourth join (B61) | Join 4 does it |

## 2b Rests, rewards and shop

| Question | What we chose | Why | To change it |
|---|---|---|---|
| A training reward gives 100, 60 or 40 exp. Does a small one use up someone's lesson for the circuit? | Yes, any extra lesson does | "Nobody gains more than one extra lesson a circuit" reads that way. It does make "40 for everyone" weak, because nobody can train at a rest after it | Easy: count exp in place of lessons |
| Which stats does your noble tend to raise? | Power most, then skill, speed and defense, resistance least | No page says. They have no class yet, so it is a guess between Spear and Blade | Easy: `tables/foundation.toml` |
| What do gear packs and consumables hold before their own pieces are built? | A pack is two weapons that someone can use. Consumables are a Vulnerary and a weapon. The big shop's extra item is an Elixir | The themed packs, relics and new items come in 3c and 3d | They replace it |
| What makes a blood bout's pack better, with no relics yet? | It rolls as if the fight were two later. Danger 2 rolls one later, as the design says | It has to be worth the harder fight | Easy: one number |
| Recruit, look at the three, take nobody. Is the rest action gone? | Yes | Otherwise you would always look first and then choose something else | Easy |
| How many can you swap in from one roll when your team is full? | All three, if as many leave | The design lets you make room by letting someone go, and names no limit | Easy |
| Can someone who died or left turn up as a recruit? | Only when there are not three others left | Dead is dead, but there are just ten fighters so far | Easy, once there are more |
| What class is a late recruit? | Their starting class, with the right level | Class changes come with 3a | 3a does it |
| Going on from the shop with someone who has no weapon | With coins for steel it asks first. Then they get a training weapon for free | It might be a mistake. The design gives the free weapon to someone with no coins, but refusing to go on would be a trap | Easy |
| Are the free weapons called training weapons? | Wood Sword, Lance, Axe and Bow, and Spark, Glow and Gloom for magic | "Training Sword" is too wide for the box in battle | Easy: `text/shop.txt` |
| How long do basic weapons last? | 15 uses, the plain tomes and the Heal staff too | The design says 15 for steel | Easy: `tables/rest.toml` |
| Plain tomes are weaker here than steel, though the design has them equal | Left as in the original for now | Tomes hit resistance, which is low, and 3c sets the numbers of all weapons | Easy |
| Trading during a fight can leave someone with three weapons | They can use them that fight. Afterwards what is too much goes to the rack | Blocking a trade in the middle of a fight would need its own message and rules | Some work |
| A team that all use swords has only four plain ones to win. What fills six places in a reward? | The same sword twice, before anything above its tier | The tier table is what makes early rewards modest | Easy. More weapons in 3c make it rare |
| A swap when hands and rack are full | The old item is lost, and the page says so first | Nobody should have to sell or sort to move on | Easy |

## 2c Loot, captains, the Collector

| Question | What we chose | Why | To change it |
|---|---|---|---|
| How do you pick something up? | End a move on it. Or choose Take first, which is free, and then strike with it | Without Take, a weapon could never be used on the turn you reach it | Easy |
| What do people drop when they fall? | Rivals drop all they carry, a finished captain only their weapon. Yours drop the weapon in their hand | Rivals only have what they fight with. Yours keep their potions if they live | Easy |
| Your fighter falls and nobody took their weapon. Is it lost? | No. Spared, they have it back after the bout. Dead, it goes to the rack if there is room | [BREAK.md](arena/BREAK.md): their gear stays with you | Easy |
| Do ordinary rivals pick things up? | Only the crowd's gift | A race for the gift is fun. Rivals who swap weapons all fight are only confusing | Easy |
| What is the gift at 8 roar? | A silver weapon that somebody of yours can use, with 10 uses. One time in three an Elixir with 1 use | Strong enough to run for, but not for a whole run | Easy: numbers |
| Finishing a captain pays 2 roar. Also when you only hit back, or a pillar did it? | Yes, always | The page doesn't tell them apart | Easy |
| A captain and your fighter fall under the same pillar. Who is first? | The captain, so finishing them can bring the roar that saves yours | It is the kinder order | Some work |
| What does a spared captain do for you later? | We remember them, and a fighter who owes you spares the first of yours they bring down. **But nobody brings them back yet** | They need a place in a later circuit's teams, which piece 4c makes | Later piece |
| Where does a captain's bout turn up? | Nowhere on the road yet, only in a test fight. All bouts of a run are melees | The road map has to show it, and 4a brings the other bout types | Later piece |
| How many glass cases? | Five | The demo had four, but the rule says up to five weapons | Easy: draw the map |
| How much does each weapon add for the Collector? | 1 in the first big fight, 2 later | [BOSSES.md](arena/BOSSES.md) says so. The demo had 3 | Easy: two numbers |
| Your hands are full and you step on a thrown weapon. Then? | It goes out of the arena | So being there first always counts. Not for what your own people dropped | Easy |
| You hold several of the crowd's weapons after the win. Which one stays? | You choose the kind | As in BOSSES.md. A gift for 8 roar doesn't count, you keep that | Easy |
| What if a captain gets caught in one snare after another? | From the second on, it holds them only for the turn they are in | From the demo's boss stages: one Trapper held the Collector for ten turns | Easy |
| Only the Collector is built so far, and no boss may come twice. Who leads the other two big fights? | An ordinary strong team, "Their best", also in the Trophy Hall | The four others come with piece 4b | Later piece |
| Older tests brought a captain down and didn't expect to be asked | Their setup now makes that captain an ordinary rival. What they check is the same | The question holds the game up until you answer | Say so if you want to be asked after all |

## Join 2

| Question | What we chose | Why | To change it |
|---|---|---|---|
| Hands and rack are full after a bout, or a dead fighter's gear doesn't fit. Is the rest lost? | **No, this changes the answer under 2a.** After the page about levels, the game asks who takes each thing. You can leave it behind | Picking up weapons fills hands quickly. In the first 20 circuits played by chance, gear was lost without a word | Easy |
| What does the map say about a big bout that has no boss yet? | "Their best. No tricks. Only strong." | You should know the rule from the first day, also when there is none. 4b replaces it | 4b does it |
| The road said "Item pack" and "Supplies", and naming a prize said "A gear pack" and "Consumables" | Gear pack and Consumables everywhere | One thing, one name | Easy: `text/road.txt` |
| With sturdier rivals a run's first fight got harder: a simple computer player won 79%, and 90% before. Leave it? | No. The setting in B67 went from 0.65 to 0.5, and the same player wins 92% | A run shouldn't end in its first fight one time in five | Easy: one number, `FIGHT_1_STRENGTH` |
| Does the Collector get sturdier too, with half again the health and three quarters of the attack? | Yes, like every rival | In the simulator that gives 81% won in the first big bout, and the design aims for 80% | Easy |
| Captains in the last bouts have up to 99 health. Above 80 the battle screen shows "??" until they drop below | Left as the original does it. The map and the forecast show the number | The original's health bar ends at 80. Stopping there would make the last captains weaker than planned | Easy: `RIVAL_HEALTH_MOST` |
| Who stands in front, where you can reach them on turn 1? | The last of the rivals, never the captain, in every arena | The captain in front would fall first | Easy |
| The noble's menu still had the original's "Supply" | It is gone | It is a second store of gear that our rack doesn't know. What went in there would have been lost | Easy |
| Two older tests had to change. `CLAUDE.md` says to ask first | The test of B67 now expects the sturdier numbers and 0.5. The tests of the fixed first fight ask for it by name, since Start opens a run now, and expect steel to last 15 uses, as in 2b | They followed rules that changed. None checks less than before | Say so if you want to be asked after all |

## 3a Levels and classes

| Question | What we chose | Why | To change it |
|---|---|---|---|
| Your noble has no starting class. What do they grow into? | The classes that go with the weapon you picked: a sword noble grows like a Blade, a lance noble like a Spear, and so on | The paths need a start, and the weapon is your choice | Easy |
| Does a nobody really lose one on one against an ordinary gladiator (B58)? See also Fixes 2 | Six of the ten starters do. The Hexer is even, and the Crusher, Shield and Spear come out ahead | Rivals now have half as much health again but hit a quarter softer, and the classes were made before that | Some work: their numbers, or let it be |
| Does every legend down that gladiator in one hit? | The Warrior with Berserker does, with a steel axe. Lighter ones need their second strike | The same change to rivals' health | Easy |
| How strong are recruits who join late? | They arrive with the classes for their level, picked for them, and the page says which. After fight 8 they are still champions, never legends | Legends are meant to be rare and yours | Easy |
| Can you leave the page where you pick a class? | No, you must pick. You can read about each one first | There is no reason to say no, and nothing to lose by accident | Easy |
| Whom can a Necromancer raise? | Any fallen rival within 3 tiles, but no captain. One stands at a time for the whole team | Raised captains would be the strongest fighters on the sand | Easy |
| What does the crowd say when a raised one falls? | Nothing. No verdict, no roar, no weapon on the sand | They are dead already | Easy |
| What counts as distance for a Great Knight's charge? | What the walk cost, so rough ground counts double | It is the number the game keeps | Some work |
| When does a Druid heal? | After the exchange, not between strikes | The battle picture has no room for it | Some work |
| A Mage's fire and a weapon with a trouble of its own? | The weapon's trouble wins | One blow, one trouble | Easy |
| When do "once a turn" powers come back? | At the start of your turn | So hitting back on the rivals' turn can use them up only once | Easy |
| A legendary Warrior or Great Knight strikes twice. Do the extra hits come twice? | Yes, with every strike that lands | Being fast should count | Easy |
| Does a Sage's splash work when hitting back? | Yes, as in the simulator | It was tested that way | Easy |
| Which element does a Mage Knight start with? | Fire, and frost second for a legend. "Element" in the menu changes it | Fire is the plainest one | Easy |
| Do falling stones hurt flyers? | Yes. The traps on the ground don't | They come from above | Easy |
| Does a Sniper's longer reach count for other weapons? | Only for bows | It is an archer's skill | Easy |
| Where do you read the classes that lie ahead? | Start, on any screen between fights, or "Classes" in the map's menu. From there you reach everyone's deeds, pasts and Chants | It fits beside "Team", which has the deeds | Easy |

## 3b Tricks and troubles

| Question | What we chose | Why | To change it |
|---|---|---|---|
| How much does fixed damage grow? (B93 left it open) | Half again in the second circuit and double in the third: snare 3, 5, 6. Spikes 9, 14, 18. Fire and sparks 5, 8, 10. Coming undone 14, 21, 28 | Rivals' health grows by about as much, so a trap stays worth the same. Not tested in the simulator yet | Easy: two numbers |
| Do the 5 more from Crack and the 2 more from an enchantment grow too? | No | They add to a weapon's hit, and weapons get better by themselves | Easy |
| How long does each trouble last? | Held and frozen: one turn of theirs. The others: two. The turn in which it happens doesn't count | "Most last two of the rival's turns", and a snare holds "for a turn" | Easy: two numbers |
| Can a captain be stopped over and over? | Only the first time costs them a turn. After that a trap only ends the walk they are on. Frost on your own turn still makes them easy to hit and counts as a trouble, but it is gone when their turn begins | Else one Trapper with an Enchanter could hold a captain all fight. Snares had this rule already, now frost does too | Easy |
| What does a spark do? | 5 damage to the nearest of their own within 2 tiles, who is shocked too. It doesn't jump on from there | The page says it jumps to one rival nearby. If the second one counts as shocked, sparks help you undo them | Easy |
| Does a spark still jump from someone the hit just felled? | Yes | A strong hit shouldn't cost you the spark | Easy |
| What does an enchanted trap do to those beside it? | They get the element's trouble, but not the trap's damage or snare | The page says it "hits everyone beside it too" and gives no number | Easy |
| Does hitting back use up an enchanted hit? | Yes. A miss doesn't | The next two hits, whoever starts it | Easy: one line |
| Can the Enchanter enchant their own weapon? | Yes | Else they are no use when alone | Easy |
| Can your own fighters be lured, or come undone? | No | The design says so until there are rivals with tricks. A lure on your own fighter would take them out of your hands | Later piece |
| How do you see troubles? | A small mark beside the fighter: flame, snowflake, bolt, broken shield, crossed eye, heart. The info screen says what each does | A fighter can have several at once | Easy, see ART.md |
| When can you have an Enchanter or a Hexer? | **Not yet in a run.** They only turn up in a test fight | They unlock as you play, and that and later recruits belong to later pieces | Later piece |

## 3c Weapons, packs and relics

| Question | What we chose | Why | To change it |
|---|---|---|---|
| Do rivals still carry iron, though steel is your floor? | Yes, in circuit 1. So the Fine weapons take four unused places, and iron keeps its own | Rivals with steel in the first fights would hit too hard | Easy, but fight 1 needs new numbers |
| Iron from a rival had 45 uses, and your steel has 15 | What you take from the sand has at most 10 uses left | Otherwise iron would be better than the floor | Easy: one number |
| How strong is each weapon? | Steel 8 to 11, Fine 2 more, silver 13 or so. All of them are in [ITEMS.md](arena/ITEMS.md) and `game/tables/weapons.toml` | Built from the packs page. Not simulated since | Easy: one table |
| Tomes | Fire, Lightning and Flux have as much might as steel, which made rivals' and your casters stronger than in wave 2 | "Plain tomes hit as hard as steel" is in the design | Easy: one table |
| Killer weapons | +20 critical | You haven't answered this one. +30 did more damage than silver and got the roar on top | Easy |
| Weapon ranks | Anyone who can use a kind of weapon can use every weapon of it | You liked mastery better than ranks that lock weapons | Some work |
| How often does a pack hold a third item? | One in four | The design says "sometimes" | Easy: one number |
| Can you look into a pack before you take it? | Yes. It shows every item, who can use it, and the uses if it is worn | A name alone says too little | Easy |
| No pack fits, for example a team with only staves | "Odds and ends" takes its place: two weapons somebody can use | You always see three packs | Easy |
| A pack has nothing as high as the roll | You get the next one down, as the design says. So fewer blue and yellow items turn up late than the table of odds promises | Several packs stop at green or blue | Easy: roll again, or fill the gaps with more items |
| How often is the Junk Heap's rare roll the Beggar's Bowl? | Half the time | The design names no number | Easy: one number |
| Mending a nearly broken weapon from the Junk Heap costs little | Left alone | It is the best trick of that pack, and a rest has only so much coin | Easy, if it is too good |
| Which packs are open in a first run? | All thirteen for now | Unlocks come with 5a | 5a does it |
| Can the same relic turn up twice in a run? | Not while someone has it, or it lies in the rack | Two of one would add up | Easy |
| A relic pack with nobody who can use any relic | You see a normal pack | The design says someone must be able to use it | Easy |
| Ivaldi: what if the spell misses? | You keep your roar. If you strike twice, only the first strike has the roar in it | Losing eight roar to one bad roll would feel awful | Easy: one line |
| Siegmund, off balance | You don't hit back | Off balance always means that | Easy, but it would make Siegmund nearly safe |
| Nidhogg and Duelists knock weapons loose. Can it happen to yours? | No, only to rivals | Nobody of theirs has such a weapon yet | Some work |
| Gleipnir: do several rivals hang on one chain? | It is always one pair, and only a hit from a weapon pulls it. Fire and traps don't | One pair can be shown and planned. More would add up fast | Some work |
| Audhulma on a captain | A captain can't move but still attacks, as the design says. Everyone else loses the turn | Captains should stay a threat | Easy |
| Can the Sleep staff miss? | Yes, as in the original | It holds someone from far away | Easy |
| Light Brand and Runesword | The Light Brand has half the strength and no critical from two tiles. The Runesword is magic at any distance, always with half the strength and no critical | Both as in the original | Easy |
| Yours falls, and a rival who lost their own weapon walks by. Can they take it? | No. They only take what rivals dropped or the crowd threw. The Collector leaves relics alone too, but still shows off your other weapons | A relic was lost for good that way, and it "has to stay" | Easy |
| Do elite packs still roll two fights later, now that relics exist? | Yes, for the colors. The chance of a relic goes by the circuit you are in | An elite should pay well even without a relic | Easy: one number |
| Can you keep the training tome of a caster in circuit 1? | Yes, and it never breaks. It has 5 might, against 8 for Fire | It is a safety net, not a prize | Easy |
| When do you see what a Devil weapon cost you? | After the exchange, on the map | The battle picture has no room for a second number | Some work |
| "Peacock Sword" and "Parade Lance" | They are "Peacock" and "Parade" | The box in battle cuts off longer names | Easy |
| Checks of earlier pieces that this changed | Six numbers: a killer weapon's critical, the might of Fire (twice) and iron's uses (three times). And three checks of the packs, which were a list and are pages now. "Better things later" counts two in five, not half, because of the packs that stop early | The old numbers were stand-ins | Say so if you want to go through them |

**Not here yet:** Vidofnir can turn up, but does nothing beyond a good lance until 3e brings the pasts. the Dragonstone comes with the beasts (4d). Sieglinde's rule comes with the class powers (3a). The charms are in the packs, and 3d makes them work.

## 3d Consumables and charms

| Question | What we chose | Why | To change it |
|---|---|---|---|
| What do Lead Sandals and Butcher's Hook do now that nobody can be shoved? | They stay out. Neither was among the 45 items | The fourteen charms cover what they were for, and only four item places are left | Some work: an effect and an item place each |
| Does trading places cost the action? (B99) | Yes. With a Long Tether it doesn't, once a turn, and only if you haven't walked | Rescue cost an action too. The Tether would be a walk of three tiles on top of a walk | Easy |
| Does a Firebomb or a Powder Keg burn our own? | Yes, everyone in the red tiles, and whoever threw it if they stand too close | "Everyone beside them burns." You see the red tiles before you throw | Easy: one line |
| When does the Rabbit's Foot hop? | On the rivals' turn, after the whole exchange, to the free tile with the fewest rivals beside it. Never onto a tile that is marked for something to land on | It is an escape. On your own turn it would only get in the way | Easy |
| What does the Red Ribbon do for a critical you paid for? | Nothing | Else it hands back part of what an encore cost, as with the Bouquet | Easy |
| Does the Broken Chain's defense work against magic? | No, only against weapons | The page says defense | Easy: one line |
| How often can the Spare Hand be used in one turn? | Once a fight, and after it no second staff, trick or item that turn. Attack, trade places or Brace | "Still attack" is the point of it. Two heals in a turn would be another charm | Easy |
| What does smoke stop? | Bows, magic and thrown weapons, into and out of the nine tiles. Staves, enchantments and curses: staves and enchantments for friends still work, curses and the Sleep staff don't | "Nobody can shoot or cast", but healing your own in there seemed fair | Easy |
| When is a Bouquet used up? | By the next one felled without a critical you paid for, or when the turn ends | A critical you paid for pays nothing extra, and it would be mean to lose the flowers to it | Easy |
| A Bouquet and a Show-Off's weapon bring down the same rival. Do both pay? | No, 2 roar together, and the Bouquet is used up | CONSUMABLES.md says the two don't stack | Easy: one line |
| Who is offered a Tall Plume or a Grave Candle? | Only a team with a class that helps those beside it, or that raises the dead | You are only offered what someone can use. So the pack Grave Goods is rare without a Necromancer, a Bishop or a dark mage, and its test has a dark mage on the team now | Easy: a list of classes |
| What can the reward "a charm" hold? | Three of all fourteen, whatever is unlocked | What unlocks when is piece 5a | Piece 5a |
| May the bigger shop's fourth thing be any consumable? | Yes, by the same odds as the kits. It was always an Elixir, as a stand-in, and the test that said so now asks for any consumable at its price | B53 says consumables | Easy |

## 3e Pasts, Chants, epithets, mastery

| Question | What we chose | Why | To change it |
|---|---|---|---|
| What does an axe get after 6 fights of practice? | +10 hit | Shoving is out, and the shove didn't help in the tests anyway. +10 puts axes level with the other weapons, +15 puts them ahead | Easy: one number |
| What does a lance get? | An attack also hits the rival right behind, for a plain hit | The first idea, +5 when hitting back, did nothing. This one is level with swords and bows | Some work |
| How much practice does a new class's weapon start with? | 2 fights | With 3, three in four fighters drop their old weapon at once. With 2 it is about half | Easy: one number |
| Where do the two new choices come at the start of a run? | House, weapon, your noble's past, two fighters, first Chant, road | You know your past before you pick fighters who share it | Easy |
| Who has which past? | Orsa: Sailor, Brawler. Kesh: Duelist, Scholar. Wick: Thief, Performer. Teval: Soldier, Priest. Ystra: Soldier, Performer. Cael: Priest, Scholar. Moth: Performer, Scholar. Sen: Thief, Sailor. Vey: Duelist, Thief. Dunmar: Soldier, Brawler | Each past turns up two or three times, and mostly with someone who has the weapon for it. 4c brings more fighters | Easy: one table |
| What is a duel, for the Peerless? | You down someone, and nobody else stands within two tiles of you | It can be seen on the map | Easy. **It may come too often, see the next row** |
| How often do names come? | About one a bout for the whole team, when a computer pressed buttons by chance against weakened rivals. The Peerless and Giantslayer came most | Not a fair measure of a person's play. But names are half of what makes a legend, and legends should be rare, so please watch it | Easy: harder deeds |
| Who is two levels higher? | Captains, now two levels above their team. Only the shown level, not their strength | Without it, Giantslayer could never be earned | Easy: one number |
| One dead captain, two names? | Yes. Downing and finishing one can make you Giantslayer and the Executioner at once | Each deed is judged alone | Easy |
| When does the Scavenger's deed count? | You down someone with a weapon you took off the sand in that bout, and the bout is won | "Win the fight with it" had to mean something exact | Easy |
| Which weapon counts as found? | The last one that each fighter took, for that bout only | It needs one byte each. A weapon taken in an earlier bout is an ordinary one | Some work |
| Can Thieves use any weapon? | Yes, any that they hold in a fight, not only ones off the sand | The game can't mark a weapon as found | Some work |
| Do an axe's splash and a lance's extra hit work when hitting back? | No, only when you attack | Else rivals would lose too much on their own turn | Easy |
| What does the second demand with three Performers ask? | After first blood, all blood. After all blood, the last blow. After the last blow, nothing, for the fight is over | It has to be something that can still be done | Easy |
| When a teammate's lance joins in, can it miss? | Yes, it is an ordinary strike without a critical. It never costs anyone their balance | It is free, so it shouldn't be sure | Easy |
| What does Arm Me offer? | A silver sword, lance, axe or bow with 10 uses, or an Elixir with one, if somebody can use it. It lands on the free tile nearest to your noble | Weapons that somebody wants, and within reach | Easy: one list |
| When does Stagehands pay back? | At once when that fighter ends their encore without attacking, using a staff or an item | You see it. The encore costs the full price first | Easy |
| Can Switch move a rival? | No, only two of yours who stand side by side. Held or frozen ones can't | A rival pulled into your line is a shove, and shoves are out | Easy |
| What do Chants cost? | 8, 12, 16 and 20 coins by tier. The first of a run is free, one of three, never a rare one | A steel weapon is 5, a rare one 20 | Easy: four numbers |
| Where are they sold? | Two in the bigger shop before each big bout. With three owned, a new one takes the place of one you pick | A run has three bigger shops, so two each time leaves something to turn down | Easy |
| Where do you read all this? | "Team" in the map's menu, and in the shop. Everyone's names, pasts, practice and deeds, and your Chants | One place for all of it. The menu is full now: a tenth line would not fit on the screen | Some work |

## Join 3

| Question | What we chose | Why | To change it |
|---|---|---|---|
| An Assassin uses the Spare Hand, then downs someone and gets a second go. May that go be a trick or an item? | No, their hands are full for the turn, so they can only move and attack. After an encore they may | The charm is meant for one trick beside an attack | Easy |
| Does the Spare Hand make Heal, Raise and Get up free too? | Yes, like any trick | They are what a Surgeon, Necromancer or Bishop does instead of attacking | Easy |
| Which charms does the game offer? | Those someone on the team can use, by their own classes. A power that Sieglinde only shares doesn't count | You could sell Sieglinde or lose its owner, and be left with the charm | Easy |
| Where does a recruit's second class stand? | In the box below, with their pasts | Two class names don't fit in the row | Easy |

## 4a Arenas

| Question | What we chose | Why | To change it |
|---|---|---|---|
| How do the demo's 9 by 8 boards fit the real 15 by 10 arenas? | Stretched. Five fire lanes with two walls in them, a pool in the middle of the Cistern with one way in from the top and one from the bottom, the lion in the very middle with a winch on each side | Every team has a way across in every phase, and the middle is what you fight over | Easy: each arena is a drawing made of letters in `game/arenas/` |
| Does someone who flies get wet? | No. Fire, the lion and a falling edge still get them | They aren't in the water, but the rest would be a free pass | Easy: one line |
| Can a rule that saves someone at 1 health save them from the falling edge? | No. The crowd still lets them live at 5 roar, and they are out of the bout | The page says "Anyone on it is gone" | Easy |
| What happens to a weapon that lies on the edge when it falls? | It slides to the nearest free tile | Losing a good weapon to the floor would feel like a bug | Easy |
| Who does the lion bite if two are equally weak? | The rival | It should help you when nothing else decides | Easy: one line |
| How long can the lion's chain get? | From one tile to four. It starts at two | At four it covers most of the middle. At zero the arena would be plain | Easy: three numbers |
| Can rivals turn a winch? | No | The design page leaves it out for now | Some work |
| Do rivals step into fire to pick something up? | No, only to attack. The Collector does, for what he wants to show | Greed is his weakness, and theirs is only a sword on the sand | Easy: one line |
| How do rivals treat water? | They wade in if it is worth it, and count 3 more damage for each of yours who could reach them there | Water hurts nobody by itself. Avoiding it at any price would lock half the arena | Easy |
| May the moving arenas make the second bout harder? | Yes, nothing was tuned. The computer player won 80% of ordinary second bouts, and all of them before | The second playtest found the road fights easy, and 20 fights are few. It never uses the floor against rivals, and you will. See [CIRCUIT_1_REAL.md](devtools/CIRCUIT_1_REAL.md) | Easy: fire and bite damage are two numbers |
| How often is a bout won by downing the captain alone? | One stop in each round of three. Never a blood bout, never in a run's first round | Often enough to plan the road by, and the first bouts stay plain | Easy |
| Isn't that much easier? | They bring one more rival | You don't need to down them all, so there is one more in the way. Not simulated | Easy: one line |
| Where do you see what wins? | At the top right of the road map, for the stop under the hand | The box below was full | Easy |
| Where do you read an arena's rule? | One line under the menu before the bout, and one word in the corner for the tile under the cursor, such as "Burns!" or "Falls!" | The stripes say where and when, and the words say what | Easy |

## 4b Bosses

| Question | What we chose | Why | To change it |
|---|---|---|---|
| May a Warlord alone meet the Twins in the second big fight? | No, only the Collector or the Favorite | They win 45% there, against 59% for an ordinary big fight, and 1 in 5 of those fights never ends | Easy |
| How strong is the Old Champion? | Twice the health and 2 more attack than they left with. The design had 6 more | In the simulator 6 was right. In the real game they downed someone with nearly every blow, and a simple player won 46% | Easy: two numbers |
| Racing the Collector for weapons doesn't pay in the tests. Change it? | No, it stays as written | Sooner, more or stronger weapons didn't help. They work as bait instead, and a person may race better than the computer | Some work |
| Where does the Favorite's meter say that they go twice? | A plate beside your roar turns red and says "x2" | The design lights up their name, but no name is on screen during a fight. The plate always is | Easy |
| When is the Beast Pit? | Only in the first big fight, as in [BOSSES.md](arena/BOSSES.md) | The last pair, a Winged and a Horned one, belongs to it. So the first big fight is this or the Collector | Easy: one number to let it come later |
| When does cut meat stop working? | When a beast has eaten it. Beasts that eat do nothing else that turn | The demo's rule. It is the one way to win a turn there | Easy |
| Twins: whose weapon falls if someone down gets up and goes down again? | Only what they hold. A weapon nobody took goes back to their hand as they get up | Otherwise one Twin could arm your whole team | Easy |
| Beat the Twins and they kneel. One choice or two? | One choice for the pair | [BOSSES.md](arena/BOSSES.md) says "as a pair" | Easy |
| Who goes through a mirror? | Anyone, as a command. You may walk on after it, if you have steps left | Walking through by itself would surprise people | Some work |
| Does the Old Champion bring every power they had? | Not yet. Ten second classes fight as you knew them. Shields, healing, Valkyrie and everything legendary don't | Each power needs rules for the rival's side. The gear, the class and the numbers are always theirs | Some work for each |
| The Old Champion has no name in the box on screen | It says "Champion", with their class | Names are fixed when the game is built | Some work |
| Who is the Old Champion until a run can be won and remembered? | Nobody. The boss never comes | The next piece remembers the last winning team | Comes with that piece |

## 4c Fighters and teams

| Question | What we chose | Why | To change it |
|---|---|---|---|
| Who are the 24 fighters? The design named ten | 14 new names, and an origin, two pasts and a quirk for everyone. They are in [FIGHTERS.md](arena/FIGHTERS.md) | You need people to come to know. **Please read the list and rename whomever you like** | Easy: two tables |
| The ten who had pasts already | Most have other ones now. Kesh was a duelist and a performer, Orsa a sailor and a soldier | Twelve fighters have to suit the first run, which has only four pasts | Easy |
| Orsa's quirk was about shoving | Orsa is never knocked off balance | There is no shoving in version 1, and it still says "heavy" | Easy |
| Ystra picks up weapons without stopping. Everyone does by now | Ystra takes them from two tiles away | It keeps the idea | Easy |
| Dunmar's class is "your choice" in the design | Crusher | A choice needs a page of its own | Some work |
| What are the special captain, the last one standing and the crowd's darling called? | Marrek, Ash and Lark | They needed names | Easy |
| How strong are quirks? | Small: 2 to 4 damage, or a rule bent a little | Class and pasts should decide what a team is | Easy. Not simulated |
| Trickster teams wait for rivals who use tricks | The Coven is plain casters whose captain drains health from the second circuit on. The Netters' captain throws a net | The plan says plain casters for version 1 | Later work: rivals who curse |
| What can a captain's epithet be? | The Ox, Giantslayer, the Ghost or the Wall, with the same effect as for your people | Those four mean something on a rival, and you can read them on the map | Easy to add one |
| How does a spared captain come back? | Every second recruit roll has one, if you have spared any. Otherwise they lead one team in each later circuit, a tenth stronger, and owe you one | The design says both can happen and gives no numbers | Easy |
| Does a spared captain keep the class they had? | Yes. One from the Giant, the Mirror or a returned one joins as the nearest starting class | Everyone on a team starts as one of the ten | Easy |
| How many bars does the Giant have, and how big? | Three, each 85% of a usual captain's health. A blow never goes through to the next bar | With less, a plain team beat them every time in five turns | Easy: `game/tables/teams.toml` |
| What wins against the Giant, Two Captains and the Menagerie? | Always down them all. A captain's bout is never one of those | Downing one of two, or the handler, would skip what is special about them | Easy |
| The Mirror is "one level up" | The same classes as your team, with the usual strength of that bout. A team that is bigger than usual has less health each | Copying your weapons and charms too would punish good finds | Some work |
| Four or five in a scratch team, but the first two bouts are tuned for three rivals | Four with less health each, so the team costs the same | "Built to a points budget" | Easy |
| Old faces in the third circuit | One scratch team there has two gladiators exactly as strong as in the second bout | You notice how far you have come | Easy |
| Where is there room for the captain's name on the map? | Under the team's name. The danger went to the top line, the trait is beside what the crowd wants | The box was full | Some work |
| Schools with favorite types (Varr, Oline, Sable, Imperial) | Not in version 1 | They would only be a word on the map | Some work |

## 4d Standard Bearer and Beastmaster

The Warlord is in here too.

| Question | What we chose | Why | To change it |
|---|---|---|---|
| Can a Warlord send someone away? | Yes, at any rest, for free. "Let someone go" is only there for the Warlord | Being alone is the point of that house, and you may have a helper you no longer want | Easy |
| The Warlord's extra health goes when the bout ends. What if they are hurt by then? | The extra health is what is lost first, and what is left of it goes. A Warlord who comes with 5 and isn't hit leaves with 5 | Otherwise a wounded Warlord would leave the arena nearly dead | Easy |
| Powers that work once a turn: does each person beside the Standard Bearer get one? | No. They use up the Bearer's own, as with Sieglinde | One power, one use | Easy |
| What are the beasts called? | Bramble, Rake, Needle, Velvet, Old Tam, Mourn, Rattle, Crook, Gaze, Wisp, Gale, Soot, Tusk and Bellow. Two for each kind | They need names, so that you can mourn one | Easy: `game/tables/beasts.toml` |
| Winged and Horned ones have to be unlocked. And until unlocks are built? | They already turn up as recruits, but never on the first page | So that they get played. Piece 5a locks them | Easy |
| How sure do claws hit? | 80 to 90, about like steel | The design gives only their damage | Easy, one number each. Not simulated |
| Does a nearly broken weapon feed as well as a new one? | One tier lower with four uses or fewer left | The design says junk feeds as the tier you rolled, and four uses is what the junk heap leaves | Easy |
| A beast ends its move on a weapon that the noble dropped. Does it eat it? | No, it leaves it alone | You would lose your own weapon by accident | Easy |
| A captain is finished by a beast. Who gets the captain's weapon? | It lies there, and comes along after a win | Beasts have no hands. A beast may eat it off the sand | Easy |
| Can a beast take the same form twice? | Only Brute, and only if it has eaten nothing else by level 6. The second one adds just the numbers | The design says plain if there is nothing new | Easy |
| Shellcracker and Runed on one beast? | Half of the target's resistance counts | It is what both say, one after the other | Easy |
| What do those forms do for an Eye? | Runed does nothing, since it hits resistance anyway. Shellcracker ignores half the resistance | The rule is about whatever stops the blow | Easy. The page could warn about Runed |
| Does a legendary Pinner stop a captain too? | Yes, and the Collector | Nothing in the design says otherwise | Easy. Watch it with bosses |
| Do beasts get better with practice? | No | Practice is with weapons, and food makes them better | Easy |
| Packs for a Beastmaster | The first thing fits the noble, the others can be food | "One fits the Lord". Packs full of staves hardly ever come up for that reason, so Leeches are rare unless you buy a staff | Easy: let packs of only food come up |
| What has a recruit eaten? | Up to three foods by chance, and its forms are made from them. The page shows those in green | You see what you get | Easy |

## 4e Crowdpleaser

The whole list is in [CROWDPLEASER.md](arena/CROWDPLEASER.md), "How it is built".

| Question | What we chose | Why | To change it |
|---|---|---|---|
| What does healing do, when nobody has health? | It guards: the next hit on that person costs nothing. One guard at a time | The page says healers guard and never refill the bar. Items and staves now do the same, so that a Vulnerary isn't dead weight | Some work |
| Can you spend the last of the bar? | No. Everything costs 2, and you need at least 3 | Pressing Encore should not be able to end a run | Easy: one line |
| Does a Chant for 1 roar cost 1? | No, 2 | "Nothing may cost less than 2 here", from the simulations | Easy |
| What ends the run? | The empty bar, whoever was hit, and the turn drain too | B100 | Decided |
| What about the noble falling? | Doesn't matter here. Only the bar does | "The Lord is as safe as anyone" | Decided |
| Do Shield and General help at all? | They take off twice as much as in other houses | A hit costs 2 however hard it is, so 2 less damage would nearly never change anything | Easy, one number |
| What does burning cost? | 2 a turn for someone with 15 health or less, and nothing for the rest | The same share as for a hit. It does 5 a turn in the first circuit, and more later | Easy. Not simulated |
| When does the crowd throw its gift? | When the bar comes back to 8 after being lower | The run starts with 10, so the gift would come for free in each bout | Easy |
| Does patching up fill it? | 4, up to 10. Nothing else fills it between bouts | The page's number | Easy, one number |
| Do you get coins for leftover roar? | No | You keep the roar itself | Easy: one line |
| Slow, armored teams never finished a run in the simulations. Is that solved? | No. The experiment that helped them isn't built | You haven't seen it, and it changes how armor works | Some work |
| Show-Offs, the Bouquet and a legendary Hero | Work as in any house | Nothing says otherwise. They are the first suspects for too strong | Easy |

## Join 4

The measurements are in [WHOLE_RUNS.md](devtools/WHOLE_RUNS.md), with their margins and blind spots.

| Question | What we chose | Why | To change it |
|---|---|---|---|
| How many whole runs should be won? | About 1 in 3, for a decent computer player. It wins 31% of them (29 of 95). By house: Standard Bearer 54%, Warlord 33%, Crowdpleaser 22%, Beastmaster 13% | "Yeah 1/3 sounds okay for now" | Easy: the strengths below |
| How strong are rivals on the road, now that nine bouts are played? | Bouts 4, 5 and 7 are easier: 105, 133 and 126 in place of 123, 148 and 133. Bout 8 is a little harder, 130 in place of 126 | The computer player won only 68% of fourth bouts and 69% of seventh ones. The road should be near 95% | Easy, one number a bout |
| How strong is the Collector's team? | 127 in place of 135 in the first circuit, 137 in place of 151 later | With fewer names the Collector was beaten only 62% of the time. The aim is about 80%. At 122 a lone Shield would have beaten an ordinary gladiator, against B58, so it is 127 | Easy, two numbers |
| How well do rivals resist magic? | Two thirds as well as they turn aside steel. It was next to nothing | The playtest's casters hit for double | Easy, one number. Guards take less of it, so that a mage is still the answer to armor |
| When does a hit cost the Crowdpleaser roar? | From a third of that fighter's health on. It was a fifth | This house won about 1 run in 20, and now 5 of 23. A quarter gave 5 of 24 and a third 8 of 24, before the other changes | Easy, one number |
| Is the Beast Pit too hard, and the last Favorite? | Both a little easier: 97 in place of 105, and 145 in place of 149 | The Pit was won only half the time, the last bout about 70% | Easy, one number each |
| Is the Beastmaster too weak? | We left the house alone | It won 11 of 60 runs, the fewest. But the computer player never feeds its beasts on purpose, and that is what the house is about. Changing its numbers for that player could make it too strong for you | Open. Watch it when you play |
| **We changed older tests again** | The Crowdpleaser's tests know the third in place of the fifth, and the tests of the rivals' strength know the new numbers for bouts 4, 5, 7 and 8 | They followed numbers that changed. None checks less than before | Say so if you want to be asked after all |
| Do pillars get stronger later? | Yes: 12, then 18, then 24, like the fire and the lion | Later on, 12 was hardly worth a turn | Easy, one number |
| What does falling over the edge cost the Crowdpleaser? | A hit, and that person is out of this bout | There is no health to lose, and just putting them back would make the edge harmless | Easy |
| And a team of Showmen? | They take 1 roar as the bout begins, never the last one | Roar is that house's life | Easy |
| What became of everyone, on the page of freedom | One line for each of the 24 fighters and 14 beasts, one for each house's noble, and a shorter truth for the dead. All are Claude's words | B33 asks for one line each | Easy: `game/text/last_page.txt`. Rewrite any you like |
| The guide in the map's menu says other things in the Crowdpleaser's house | What roar is there, what things cost, and that nobody falls alone | The rules are different there | Easy: `game/text/crowdpleaser.txt` |
| How does the computer player play a Warlord? | With three people. With two it won 1 run in 12 | The design says fewer people make the noble stronger. For this player that isn't enough to make up for them | Open. Worth a look when you play a Warlord alone |

## 5a Unlocks and challenges

| Question | What we chose | Why | To change it |
|---|---|---|---|
| Does giving up a run count for the bar? | Yes, two points, if at least one bout was won | "A run that ends after at least one finished fight". So giving up is no worse than losing | Easy |
| You lose the very first bout. Does the run count? | Yes, two points. That bout was finished | Otherwise the worst luck would give nothing at all | Easy |
| Can you win a point twice by switching off? | No. Each bout and each end counts once | So nobody is tempted to do it | Leave it |
| The first Chant of a player's very first run | It comes after the first bout won, on a page of its own | A first run starts without one, so that there is less to read | Easy |
| Who can join you in a first run? | Twelve fighters. The others come once both of their pasts and the class they start as are open | The design opens pasts and classes, but never says when their people come | Easy: give someone a row of their own |
| Which fighters are earned by a challenge? | Dunmar, Marrek (spare five captains), Ash (win a bout as the last one standing) and Lark (three demands of the crowd in a run) | The design names only Dunmar, and describes the others | Easy |
| Can captains you spared join before their pasts are open? | Yes | You earned them in the arena | Easy |
| Season Tickets are for winning a big bout without spending roar. Is sparing a captain spending? | Yes, as with the roar you pay for it | It costs roar | Easy |
| Ivaldi is for winning with the roar at 10, and the Crowdpleaser begins a run at 10 | It counts for them too. They earn it by a win that costs them nothing | The design makes no exception, and that house opens late | Easy: leave that house out |
| When does a spared captain count? | When the bout is over, together with its point | A bout that you start over can't count the same captain twice | Leave it |
| Where is the list of everything locked? | Under "Unlocks" on the team page and at the end of a run | It has to be easy to find, and in no one's way | Easy |
| How does the list tell a class from a past? | A word behind the name, such as "Hexer, a class" | "Thief" and "Hexer" say nothing by themselves | Easy |
| What is left out, since the thing itself isn't in version 1? | Vows, testimonies, the other kinds of fights and the twists. Their challenges aren't on the list | A lock with nothing behind it would be a broken promise | They get a row once they are built |

## 5b The hall and champions

| Question | What we chose | Why | To change it |
|---|---|---|---|
| How often does someone from the hall come back? | In 1 run in 3 of those without the Old Champion. With the Old Champion, that is about half of your runs once you have won | The design says 1 in 3 for the road, and 1 last fight in 4 for the Old Champion | Easy: `HERO_ONE_IN` in `game/tables/hall.toml` |
| What do you win against them? | A charm. It takes the place of the better pack that a blood bout pays | The design says "a charm". Both would be too much | Easy |
| "One weapon a grade better" | Their weapon is always an uncommon one. If they had an uncommon one when they won, it is that one | Their team carries common ones. A rare one in the first circuit would end runs | Easy |
| Which epithets still work when they are your rival? | Those that change a fight for whoever holds them: the Ox, Giantslayer, Ghost, the Wall, the Undying, Peerless and the Closer. The others are only shown | The rest are about your roar, your coins or your road, and a rival has none of those | Easy |
| When do they have their second class and their legend? | From level 6 and from level 9, like your own fighters | They keep the build but not the level | Easy |
| Do they turn up when you recruit, before they came back as a rival? | Not while they can still come back. Beat them and spare them, and they can | Otherwise the same person could be on both teams | Leave it |
| What do they bring when they join you? | Their class, epithets and build, at the level a recruit has | "Spare them and they can turn up when you recruit" | Easy |
| The Old Champion was beaten. Do they stay in the hall? | Yes, with "Beaten once more, and retired". They never come back, on the road or as a boss | You still want to see the name | Easy |
| The Old Champion was a captain you spared once. Do they also lead a team on that run's road? | No. Their name goes to nobody that run, so the last circuit has no Two Captains then | Otherwise you could spare them on the way, and bring them along against themselves | Leave it |
| You win with a Warlord alone. Who is the Old Champion then? | The best fighter of the last team that had one | The design says so | Leave it |
| Do beasts enter the hall? | Yes. On the road they come back with claws one grade better than their team's, and as the Old Champion with the claws they won with. What they had grown into isn't kept | They fought too. There was no room to save what they ate | Hard |
| Where can you look at the hall? | On the team page, under "Hall of champions", and once at the end of a run you won | It has to be easy to find, and in no one's way | Easy |
| How hard are they? | A test team won 8 of 24 bouts against them in the first circuit, and 14 of 24 of the same bouts with an ordinary captain. In later circuits that team lost all of them either way, so we don't know the difference there | 24 bouts are few. They show that it is harder, not by how much | Easy: `HERO_MORE` in `game/tables/hall.toml` |

## 5c Patrons and quarters

| Question | What we chose | Why | To change it |
|---|---|---|---|
| How often does a patron come? | Before about two of three bouts, never before the first or the last one | Often enough to matter, and still something to look forward to | Easy, one number |
| How many different patrons in a run? | Three, picked by the run's seed. Not all seven | They can only remember you if you meet them again | Easy, one number |
| Third offer after two kept promises: how much better? | 10 coins on top of the usual prize | The design says "better" and no more | Easy, one number |
| Why do the Gambler and the Animal Trader stay away from big bouts? | A big bout has its own rules, and one more enemy would break them | A boss fight is hard enough | Easy |
| The Wine Merchant, and you have fewer than 8 coins | They take your dearest weapon that is no relic. If there is none, your last coins | The design says a weapon, but not which one | Easy |
| The Gambler doubles the pay. The coins for roar too? | Yes, the purse and the roar | "Double" should mean all of it | Easy |
| The Gambler wants your next purse if you lose | Left out | A lost bout ends the run, so there is no next purse | Leave it |
| The Animal Trader's beast | It comes at the start of turn 3, as far from everyone as it can, and attacks whoever is nearest. In a bout against all, it has to go down too. Win before turn 3 and you never see it, and still get the prize | It should trouble both sides, and never appear right beside you | Easy |
| The Physician's promise when the crowd lets someone live | Broken. Falling is falling | "Nobody falls" is the promise | Easy |
| The Censor wants the roar under 5. When? | Only as the bout ends. So spending roar at the end helps | Otherwise one good turn would ruin it | Easy |
| Who sits out for the Old General? | You choose, but never the noble. They still get their level | Sitting out is the cost. Falling behind for good would be too much | Easy |
| Are the prizes the right size? | Measured since, see Join 5: a computer player that takes every deal wins 14 of 47 whole runs, and 20 of 47 without any | Each deal has a catch, and some are better turned down | Easy: the prizes are numbers |
| When do quarters open, and which? | All five at once, after your first won run | The design says that they wait for the first win, and no more | Easy: a row for each in the list of locks |
| The quarters called Whetstone | Now "Grindstone" | There is an item called Whetstone already | Easy |
| Does the grindstone mend a relic for free? | Relics never wear, so there is nothing to mend. Anything else, yes, even the dearest | One weapon at each shop, whichever you like | Easy |
| Practice posts: when? | Once in the run, at a rest of your choice, and you still do one thing there | "One free lesson" | Easy |
| A friend at the gate: when? | Once, on the way from the first round of a circuit to the second. The arena there can be the one you just fought in | That is the only place where a road can be missing | Easy |
| The infirmary cot in the Crowdpleaser's house | It can't be picked there | Nobody in that house has wounds of their own | Easy |
| The Widow, before the Beast Pit | She stays away. No captain leads there, so nobody could be spared and the prize would be free | Each deal has to have a catch | Easy |
| Which patrons stay away from the Crowdpleaser? | The Physician and the Censor | There the roar is everyone's health, and nobody falls | Easy |

## Join 5

The measurements are in [WHOLE_RUNS.md](devtools/WHOLE_RUNS.md), with their margins and blind spots.

| Question | What we chose | Why | To change it |
|---|---|---|---|
| Do unlocks, patrons and the hall change how many runs are won? | Not enough to change the usual strengths. With everything in, 18 of 48 runs are won. A very first run was won 7 times in 24, and 4 in 16 with the last fixes | "Yeah 1/3 sounds okay for now" | Easy: the same strengths as in join 4 |
| How hard is a blood bout after the first circuit? | Everyone in it is 6% stronger, and the captain another 22%. It was 14% and 30%, as in the first circuit | The computer player won 11 of 28 there, and not one of 64 runs that went for blood in every circuit. Now it wins 21 of 30, about as often as in the first circuit (41 of 60) | Easy, two numbers |
| Where does someone from the hall wait in a Crowdpleaser's run? | In the second or third circuit, never the first | They wait in a blood bout, and that house has none in its first circuit since Fixes 4 | Leave it, unless that blood bout comes back |
| Your save from version 0.5 | It loads, and what it counted stays. A run you were in the middle of starts over, and houses, classes and items are locked until you earn them | A run in progress has another shape now. Nothing was locked in 0.5, so there was nothing to keep | Leave it |
| **We changed older tests again** | The Merchant's test keeps the captain on the sand, for in a captain's bout it was over without them. The test of later blood bouts knows their new number | One stood on a bout that the road no longer deals there, the other followed a number. Neither checks less than before | Say so if you want to be asked after all |

## Fixes 5, the last of version 1

| Question | What we chose | Why | To change it |
|---|---|---|---|
| What does the page before the very first run say? | Five plain lines: win 9 bouts to go free, each bout says who you must beat, your fallen live at roar 5 and up, where the Guide is, and that Options can skip battle scenes | The tester's first ten minutes had no opening words. The story is yours to write | Easy: `game/text/gambler.txt` |
| When does the game ask "Sure?" | Before the first Chant and before the quarters. Not in the shop | Those two are for the whole run, and a stray press picked them | Easy |
| Which answer does the hand start on? | Yes | Two presses for someone who knows what they want. "No, look again" would stop a quick double press too | Easy: one number |
| The last pages can't be closed for a second | The opening page, what became of everyone, who enters the hall, and what is now open | A quick A closed them unread | Easy: one number |
| A fast rival strikes twice, but only on their own turn. How does the forecast say so? | A line below it: "On their turn: 2 hits" | On your turn they hit back once, and that is what the numbers above are | Easy |
| How do you learn that a Giant has three health bars? | The road says "Giant, 3 bars", a line says so before turn 1, the health box shows "x3", and the forecast says how many come after | The tester lost a run to it without knowing | Easy |
| A gift earned with the last blow | Isn't thrown, and nobody announces it | It would land a turn after the bout is over | Some work, if you would rather have it |
| Where do questions and the kneeling menu show? | Where they cover the fewest fighters. The captain stays in sight | They covered the people you decide about | Easy |

## 1.1, one legend after the second boss

| Question | What we chose | Why | To change it |
|---|---|---|---|
| Can the noble be the legend? | Yes | You asked for "a single unit", and the noble is one | Easy: one line |
| What if the legend dies or you let them go? | Nobody takes their place | It makes the pick matter, and losing them hurt | Easy: one line |
| Can you put the pick off, or skip it? | No. The page stays until you pick, but the second question leads back to the first | Waiting gains nothing | Easy |
| Does a legend still have to be unlocked? | No. The line "Legends" in the unlocks still opens with your first win of fight 6, and now only tells you about them | That win is the moment you pick one anyway | Easy to drop the line |
| **We changed older tests** | Four tests asked for level 9, two names or the unlock. They now ask for the pick after fight 6 | The rule changed first, on your word | Say so if you want to look at each |

## Version 1.1: unlocks at the end of a run

You asked for this: "The unlocks we save to the end of a run to display." These are the choices we made on the way. The plan was started without your approval, so say so if you want any of it otherwise.

| Question | What we chose | Why | To change it |
|---|---|---|---|
| Can something that opened in the middle of a run be used in that run? | Yes, as before. It is only told at the end, so it can turn up before the list has named it | You asked for when it is shown, not for when it opens | Easy: open it when the run ends. But then no run gets anything from what it opened |
| When are they shown if a run is given up from the title screen? | As the next run starts, as before | That way of giving up has no last pages | Easy |
| Does the list say which challenge opened something? | Yes, in place of "A challenge you met opened it" | At the end, the fight in which you met it is long past | Easy |

## The crowd's moments (art, version 1.1)

You said yes to the drawings. These are the choices underneath.

| Question | What we chose | Why | To change it |
|---|---|---|---|
| How long is earned roar on the battle screen? | About a second: it drops in with the old number, turns to the new one with "+2", and leaves | "very briefly after the fight" | Easy: one number |
| What if the fight is shown on the map, not on the battle screen? | Nothing new. The meter up there hops, as before | It is always in sight there | Easy |
| Roar that comes a moment later, for a demand met by the fall or a Hero's down | It is in the number on the battle screen already | Else you would see "+1", and two more on the map | Leave it |
| A blow that earns roar and spends all of it | Nothing drops in | "+1" beside a 0 only confuses | Easy |
| Where does the large thumb stand? | Right above the words, and both go where they cover the fewest fighters. Your own is beside the menu | You decide about people, so you should see them | Easy |
| In the Favorite's fight there is no room for the wide meter | Ours is narrower there: thumb, number and a thin bar | Their own meter is beside it | Easy, if theirs moves |
| The heart with 3 roar or less | Pale on red. In the drawing you saw it was red on red | It was hard to see on the real screen | Easy |
| **We changed older tests** | The helpers that find the meter on the screen look for the new one. What they check stayed the same | They looked for the original's hand | Leave it |

## 1.1, training and the order of the bosses

| Question | What we chose | Why | To change it |
|---|---|---|---|
| How much weaker is the first boss's fight? | A fifth. The plan you approved said about a tenth | In the real game a tenth left it at about half won. Now it is 72% with one trained and 95% with two | Easy: two numbers |
| The first circuit's blood bout became a wall, as nobody has a class in bout 2 | Its captain has no extra strength any more: 28 of 42 won. It was 5 of 22 without this, and 16 of 21 in 1.0 | It pays the best pack, so it should be hard, but not lost | Easy: one number |
| Can beginners beat a gladiator alone (B58)? | Some can now, in the first boss's fight. Nobody beats the boss alone | With a team that has few classes, those beside the boss had to get weaker | Leave it |
| Are the Twins really the hardest of the four? | They come last, as you approved. But in whole runs the computer player beat them 32 times in 35, more often than any other boss | A simpler player found them the hardest, so it depends on who plays. All in all it is still 1 run in 3 | Easy: make them stronger, or swap them with the Favorite |
| Does a recruit from before the first boss have a class? | No, they get it right after that boss, like the others | Else recruiting would beat training | Easy |
| **We changed older tests** | Those that asked for a class at level 3 (one of the gambler's too), for the old places of the bosses, for the blood bout's old numbers, and the duel of B58 | The rules changed first, on your word | Say so if you want to look at each |

## The old gambler (version 1.1)

You said yes to the whole page of lessons. These are the choices underneath.

| Question | What we chose | Why | To change it |
|---|---|---|---|
| Does your save from 1.0 get the lessons? | He asks once, as the next run starts. "I know it all" keeps him quiet | You know the rules already, but may want to hear him | Leave it |
| Does he interrupt with two lessons in a row? | Not in a bout any more: one as the turn begins, one later in it. Only what the arena holds may follow the goal. When a screen opens, still two (B114) | Changed after version 1.1 was played: in a pile, lessons came late | Some work |
| Trading places: when does he tell you? | When one of the two is under half health | Two neighbors are there on turn 1, when it is no use yet | Easy |
| Where is his switch? | Last row in Options, now called Tutorial: on, off, reset | "just the options" | Easy |
| Where is "Reset tutorial"? | Under New run, and in Options as "Reset". Both do the same: he forgets what he said, and is turned on | The decision was that the button only resets | Easy |
| When is it there? | Once he has given a lesson. New run then takes one more press | On a first run there is nothing to reset | Easy |
| What does a reset do to the hello? | Nothing. He says every lesson once more, but doesn't ask again who is new | He has the answer already | Easy |
| His face hides part of the screen | In a bout and on the road it is small, on the corner of his box, at the side with fewer fighters. On a page it is large (B160) | Changed after version 1.1 was played: the large face covered the team | Easy |
| **We changed older tests** | Three tests of the page "Before you begin" are gone with the page. One test of old saves now expects the older of the two copies to keep its old size after one save | He took that page's place, and each save writes over the older copy only | Say so if you want to look at each |
| **The dropped weapon** | He speaks when a rival loses their weapon, and ends with "Fetch it before they do." The approved page had one of yours lose it | In the rules only rivals can lose theirs, so the lesson would never have come | Easy: one line, or leave the lesson out |

## The legend in gold (version 1.1)

The page with the pictures was approved. These are the choices underneath.

| Question | What we chose | Why | To change it |
|---|---|---|---|
| What turns gold on the seven beasts? | Spider: the legs. Eye: the ball. All others: the body, and the Hound's mane in a paler gold | They weren't on the page. Each keeps some of its own colors, so it is still clear what it is | Easy: one row of colors each |
| Does the gleam show everywhere? | Only on the sand. On pages and in battle the gold is still | In battle there is enough that flashes | Some work |
| The small box of a fight on the map, with animations off | Stays blue | It wasn't in the plan | Easy |
| Someone raised by a Necromancer, or a rival who was turned | Never gold | Only the player's own team can have the legend | Leave it |

## Faces (version 1.1)

You picked all of them. These are the choices underneath.

| Question | What we chose | Why | To change it |
|---|---|---|---|
| Where do patrons show their face? | Small, in the corner of their offer, and again when the deal is over | Their lines are too long for a box at the side | Some work |
| Who is first on the new screen? | A woman. The hand starts there | Pressing on gives what it gave before | Easy |
| Tamsin's small picture had no eyes | We drew two | The artist left them out, and lets others edit it | No longer shown: small faces are close-ups now (B155) |
| Hild, Moth, Oda and Pol have a few colors too many | The closest ones became one | The game has room for 15. All four may be edited | Leave it |
| **We changed older tests** | Those that walk from the house to the weapon now pass the new screen. What they check stayed the same | There is one more screen | Leave it |

## Figures on the map (version 1.1)

You picked these too. These are the choices underneath.

| Question | What we chose | Why | To change it |
|---|---|---|---|
| Do rivals who are women look like women? | Yes, with the original's own woman's figure, in classes where it draws one. Captains on the road map too | It would be odd if only our side did | Easy |
| Hexer, Sniper and Valkyrie looked odd when picked | We turned the order of three pictures around | Their artists drew them the other way round than the class whose steps they take | Easy, in `tables/looks.toml` |
| Which figure does someone show with a first class and no second? | The original's for that class | The new look comes with the second | Easy |

## Figures in battle (version 1.1)

The pictures are all picked. These are the choices underneath.

| Question | What we chose | Why | To change it |
|---|---|---|---|
| A Wyvern Lord with a sword? | The original's Wyvern Lord | The picked one was only drawn with a lance | Pick another figure, or have one drawn |
| Someone without a weapon, whose artist drew no such pose? | They stand as if they held one | Better than an empty place | Easy |
| Capes that wave while waiting | They hold still | The game has one order for it, made for its own capes | Some work |
| The Warrior and the Ranger who are men | New in battle, the original's on the map | Nothing better was found for the map | Easy, once there is a picture |
| **We changed older tests** | Three watched the screen at the wrong moment. What they check stayed the same | Fights take a few frames more or less with the new figures | Leave it |
| What do rivals wear? | Red, in the classes that look new on both sides. We chose the reds | The artists drew one set of colors | Easy, in `tables/looks.toml` |

## The title and the opening menu (version 1.1)

You said "Menu and arenas are good". These are the choices underneath.

| Question | What we chose | Why | To change it |
|---|---|---|---|
| What is left of the original's opening? | The warning and the makers' names. Its film, its title and its parade of classes are gone | They show the other game | Easy |
| When is Continue there? | Only while there is a run to go on with | A row that does nothing is in the way | Easy |
| New run, while you have one? | It asks, with the coin on "No, wait" | A slip would cost you an hour | Easy |
| Select with Start on the title | Still goes straight into a new run, without asking | It was there before the menu | Easy to drop |
| Unlocks, opened from the menu | Challenges you count within one run show 0 there, even with a run waiting | The menu looks at no run until you pick Continue | Some work |
| What do the credits say? | What a thing is and who made it, from `game/credits.txt`. New art comes with its line | You said "Keep it brief, asset and who it was made by" | Easy |
| Who is in the credits? | You as tilernap, first and only in the game, not in the readme. Then the original game's makers, the artists, the letters of the title, the code we build on, and Claude | You said "you can put tilernap as the creator" | Easy: one line each |
| How do you change the game's name? | One line in `devtools/title/lettering.py`, and then its script writes `game/pictures/name.txt`. The script needs numpy, the game doesn't | You plan to rename it | Easy |
| **We changed older tests** | The helpers that press through the title now know the menu, one test of whole runs waits for the house page instead of pressing on, and one of the shop waits until it is open. What they check stayed the same | A run no longer begins right after the title | Leave it |

## The list of all runs (version 1.1)

| Question | What we chose | Why | To change it |
|---|---|---|---|
| Which number does a run have? | How many had ended with it, so W and L together are the newest number | Runs given up before the first win don't count anywhere, and would leave gaps | Easy |
| What stands beside "Lost to"? | The kind of team or the boss, not the captain's name | It says more about what went wrong | Some work |
| How many of the dead are named? | The first four, then "+2" | The line is full | Leave it |

## The arenas (art, version 1.1)

| Question | What we chose | Why | To change it |
|---|---|---|---|
| When does the crowd jump? | From 8 roar on, half of them at a time | It shows a high roar without a look at the meter | Easy: one number |
| What does a gate look like before beasts come out? | Two eyes behind it and a red frame | You have one turn to step away, so it must stand out | Easy: a drawing |
| What is left of a golden statue? | Two legs on its base, in gold | Heaps of gold looked like something to pick up | Easy: a drawing |
| What is left of a glass case? | The base with shards in it | Broken stone made no sense there | Easy: a drawing |
| What does a case show? | A sword, lance, axe, bow, staff or book, by the weapon inside | It says what the Collector has. The very weapon would be too small to know | Some work |
| Do fire and water move? | No. They change once a turn | Room and time went into every state first | Some work |
