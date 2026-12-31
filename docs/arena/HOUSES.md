# The noble houses

**Tyler, 2026-12-28:** a really strong Lord, a good support Lord, a beastmaster whose team is only monsters, and a house that plays with the crowd. All houses draw from **the same options**, and the house should make you *want* to build differently: "pushing into really good design is having different meta teams you can build for each house and that will be our challenge."

Tyler also chose the Warlord's power (stronger for each empty place, an ordinary Lord with a full team) and that players pick the noble's weapon. **Powers should be simple, and builds are what players drift to, never rules.**

**The order you get them in,** from Tyler, 2026-12-29: "I think warlord is a simple first house yeah. Then the beastmaster, standard bearer and crowdpleaser." Claude reads the last two as names for the support Lord's house, called the Banner until now, and the house that plays with the crowd.

The Warlord is settled. **Everything else here is a proposal:** the other powers, burdens, builds and numbers. Tyler likes the ideas behind the Standard Bearer and the Beastmaster, and picked a direction for the Crowdpleaser.

| House | The noble | The team | Power | Burden |
|---|---|---|---|---|
| **The Warlord** | A one-person army, or an ordinary Lord with a full team | Anything from nobody to three others | Stronger for each empty place | Every helper costs you strength |
| **The Standard Bearer** | Fights in the middle of the team | Three others, of different classes from the noble | Teammates in the square around the noble have the noble's class power too | The noble has to be up front |
| **The Beastmaster** | The keeper, and the only one with hands | You and up to three monsters | Beasts eat the gear you win and become it | What they eat is gone |
| **The Crowdpleaser** | As safe as anyone | Three others, none with health of their own | The roar is the whole team's life, and carries over between fights | Every hit and everything you spend comes out of one bar ([direction](CROWDPLEASER.md)) |

## The same fighters, wanted for different reasons

The Warlord and the Standard Bearer see the same 24 fighters, classes, weapons and charms, at the same prices. Nothing is reserved for a house. What changes is what each one is worth to you:

| You find | The Warlord thinks | The Standard Bearer thinks |
|---|---|---|
| A surgeon | Maybe the one helper worth a place | Keeps the noble standing up front |
| A netter | Is holding one rival worth what I lose? | Stops them reaching my noble. Do they gain from my power? |
| A glass cannon | I already hit hard enough | Give them my power and watch |
| A shield | Someone to stand in the way of the archers | Protects the noble just by standing where my power reaches |
| A steel sword | Mine | Whoever hits hardest beside me |

I read Tyler's "only monsters" as still true for the Beastmaster, who picks from the beasts below instead.

## The noble's weapon

**Decided by Tyler, 2026-12-28:** the player chooses it at the start of each run. The house gives the power, the weapon gives the playstyle. So no power below depends on a weapon.

## The noble's looks

**Decided by Tyler, 2026-12-31:** after the house, the player says whether the noble is a man or a woman. Each house has a face for both. Nothing else changes.

## 1. The Warlord

*The best fighter of a house that lost anyway.*

**Settled by Tyler, 2026-12-28** ("Yeah lock it in"): the power and its bonus, below. The name and the builds are still suggestions.

**Alone at the Top.** The noble gets stronger for each empty place on the team. That is the whole power. The first two places each give the full bonus, the last about half, and everything doubles from the day the noble becomes a champion.

| Team, noble included | Before champion | Champion and legend |
|---|---|---|
| Four | None. An ordinary Lord | None |
| Three | +3 health, +2 attack, +1 speed, +1 defense | +6, +4, +2, +2 |
| Two | +6 health, +4 attack, +2 speed, +2 defense | +12, +8, +4, +4 |
| Alone | +7 health, +5 attack, +2 speed, +2 defense | +15, +10, +5, +5 |

- **You can start with two, one or no fighters,** and hire or let people go as the run changes.
- **Places are counted when a bout begins.** Losing someone mid-fight doesn't make the noble stronger until the next one.
- **There is no cap and no other rule.** The cost is built in: fewer hands, fewer bodies to hide behind, and if the noble dies the run ends.

Otherwise the noble trains, changes class and becomes a legend like anyone else, so they still grow from weakish to monster. They just get there sooner when they stand alone.

**How it plays:** every recruit is a real question. Is this person worth more than what the noble loses?

**Does it hold up?** Tyler's aim: going alone is an expert challenge, and one or two helpers is the sweet spot. The [fight simulator](https://github.com/t3knapp/FE_RH/pull/6) played each team size against rivals set so that an ordinary full team wins about 80%. This is how often each wins with the noble alive, give or take about 5 points:

| Bout | Alone | One helper | Two helpers | Full team |
|---|---|---|---|---|
| 1 | 54% | 82% | 82% | 84% |
| 3 | 21% | 61% | 76% | 80% |
| 6 | 58% | 80% | 78% | 82% |
| 8 | 69% | 79% | 80% | 76% |

Two helpers match a full team at every bout. One helper does too, except at bout 3, where they are about 18 points behind. Going alone is the hard way for most of the run, though only about 7 points behind by bout 8, so watch that one. (These replace earlier numbers, which came from badly tuned rivals.) An earlier flat bonus let the noble go alone too easily in bout 1 and left them helpless by bout 6.

**Casters are the natural enemy.** Alone, the noble wins only 6% to 32% against a team of them, depending on the bout, because the bonus doesn't raise resistance. That is worth keeping: it is a reason to bring someone, and the road map shows casters coming.

Not simulated: nets, hazards, healing, charms, legend powers, coins and wounds. Healing should help a noble with one helper, and nets should hurt one alone, so test again once those exist.

**Newer, and worse for going alone.** Those figures are single fights at full health. Over whole runs with steel as the floor, a Warlord alone wins about 15% of third fights and reaches fight 6 in about 6% of runs ([BOSS_SIMS.md](../devtools/BOSS_SIMS.md)). An expert challenge should be hard, but that looks closer to a dead end. The power is Tyler's and stays as it is. What could change is the first circuit's rivals for a team of one, and that is on [the list for Tyler](../SIGNOFF.md).

**Builds players might drift to.** None of this is a rule.

| Build | Who | Why it's tempting | What beats it |
|---|---|---|---|
| **The Lone Wolf** | Nobody | The full bonus, and every coin and lesson goes to one fighter | Casters. Probably Netters too: pinned with nobody to help |
| **The Shadow** | A Surgeon, or a Shield | Most of the bonus, and one person who fixes your worst weakness | The Pack, who go for the helper |
| **The Throne** | A Shield and a Surgeon | Tanks and healers don't need to be strong themselves, so the noble keeps the kills and the glory | Casters, who ignore armor |
| **The Late Court** | Alone early, a full team by circuit 3 | The noble carries early, then one Recruit fills the team with people at your level | The blood bouts in between |

## 2. The Standard Bearer

*They don't fight for you. They fight like you.*

**Tyler likes it,** 2026-12-29: "Yeah that sounds fun! Maybe make the area of effect a square around them so it includes diagonal to them. I'm okay retuning some specs so that nothing is a useless choice on this lord." The square is our working rule. The details are proposals.

**Follow Me.** Teammates around the noble have the noble's class power too. That is the whole power.

Around means the eight tiles of the square, corners included. It counts where they stand when a hit lands, theirs or a rival's. The noble is an ordinary fighter otherwise, from any starting class.

(Class powers that say "beside" still mean the four tiles that touch.)

| Level | What the noble shares |
|---|---|
| 1 | The trick of their starting class |
| 3 | The class power they pick, in place of the trick |
| 6 | A second one as well, from a class they turned down |
| 9 | No more than that. The legend version stays their own |

**Every class pick is a pick for the whole team.** Swordmaster on anyone else makes one person better at criticals. On this noble, it does that for whoever stands beside them. The Warlord asks "is this person worth a place?" The Standard Bearer asks "who would be deadly with my power?"

**What it costs.** To share, the noble has to be up front, and if they die the run ends. There is no added weakness, and rivals don't need a special reason to go for them.

**How it reads with the other classes**

- **Having the same power twice does nothing.** So you want teammates of other classes, and each pairing is a new combination.
- **"Once a turn" is once for the whole team.** An Assassin's extra action goes to whoever earns it first. Otherwise four people could each act twice. **"Once a fight" is once each,** or sharing it would give nothing.
- **The legend version isn't shared,** because of the General: "teammates beside them can't be hurt" would make the noble and everyone around them unkillable.

**You should see it.** The noble carries a banner with their class's emblem, and adds a second emblem at level 6. Teammates in reach show the same emblem. That sits on top of the change of looks every promotion gets, and belongs to the artwork step.

### Three teams a player might build

None of this is a rule, and all three use the same recruits as any house.

| Team | The noble shares | Who they'd want | A turn looks like | What beats it |
|---|---|---|---|---|
| **The Raiders** | Spear, then **Paladin** (move again after attacking), then **Great Knight** (+1 damage per tile moved before the hit) | People who hit hard and can't take a hit: a Blade, a Crusher, a Mage | Run in, hit from the noble's square, and leave. Rivals find only the noble in reach | Long Reach and Netters |
| **The Showstoppers** | Blade, then **Swordmaster** (+15 critical chance, triple damage), then **Hero** (extra roar) | Slow, heavy hitters whose triple is huge: a Crusher, an Archer, a Hexer to crack armor first | Everyone attacks around the noble, hoping for the big one. The crowd loves it, and roar pays | The Pack. Nobody here can take a beating |
| **The Living Wall** | Shield, then **General** (whoever is beside you takes 3 less) | People who like being in the thick of it: a Warrior, a Berserker, a Surgeon | March as one block. Teammates now protect the noble back, which no other team can do | Casters who burn, and a bored crowd: it is slow |

The same recruit changes jobs. A Crusher rides with the Raiders, gambles with the Showstoppers and holds the line in the Wall.

### What each class gives the team

Every class has to be worth picking on this Lord, and still be good in the other houses. **Bold is a change** to make that true. The class thread owns the powers and keeps tuning them, so [its library](classes/classes.md) has the last word on numbers.

| The Lord picks | Everyone around them | Worth it? |
|---|---|---|
| **Swordmaster** | +15 critical chance, criticals hit for triple | Strong, best with heavy hitters |
| **Assassin** | One of you acts again after downing someone, once a turn | Strong. Watch it |
| **Hero** | Criticals and finishes give 1 extra roar | Good. The whole team works the crowd |
| **Berserker** | +1 attack for every 4 health they've lost | Good, and risky |
| **Warrior** | +2 damage for each rival beside them | Good when surrounded |
| **General** | Teammates beside them take 3 less damage | Strong. The Lord gets covered back |
| **Great Knight** | +1 damage for each tile moved before the hit | Good. Charge in to the Lord's side |
| **Paladin** | Move again after attacking | Strong |
| **Wyvern Lord** | **They fly on any move that ends around the Lord.** Arrows hurt them more | Depends on the arena: great over pits and past front lines |
| **Sniper** | **One more tile of range with any weapon,** and more criticals against anyone who can't hit back | Was useless for swords and axes. Now a lance hits from two tiles |
| **Ranger** | +4 damage to anyone held, frozen, lured, **or already attacked by a teammate this turn** | Was useless without a trickster. Now it rewards ganging up |
| **Rogue** | Knock a weapon loose, **once a fight each** | Was one for the whole team, so nothing gained |
| **Sage** | **Any attack** also lands on one neighbor, for half | Was spells only |
| **Druid** | Heal for half the damage they deal | Strong for everyone |
| **Mage Knight** | Their attacks carry fire, frost or spark | Strong. Waits for the fight rules |
| **Bishop** | Healing reaches every teammate within 2 tiles, **and downing a rival heals them for 5** | Was useless without a staff |
| **Valkyrie** | **Teammates beside them** hit 3 harder, always on | Was useless without a staff. Now packing together pays |
| **Necromancer** | A downed rival gets up and fights for you, **once a fight each,** one at a time | Good, and not too strong in the simulator |

**Until level 4** the Lord shares their starting trick. The class powers take its place after that, so it's never more than two things at once. Nine of the ten work for anyone. The Surgeon's didn't, so **shared, anyone can give up their attack to heal a teammate for 5, no staff needed.** That and the Bishop and Valkyrie changes fix the healer Lord.

The class thread agreed to all of these on 2026-12-29.

### What the simulator says

Each fight was played by a computer and counts as won only if the Lord lives. The gain is over the same Lord sharing nothing. The [full tables](https://github.com/t3knapp/FE_RH/pull/14) are in PR 14, "Second round".

| Shared at level 3 | Gain in wins, in points |
|---|---|
| General | +27, give or take 11 |
| Sniper | +19, give or take 11 |
| Hero, Mage Knight, Great Knight | +10 to +12, give or take 5 to 8 |
| Sage, Necromancer, Bishop, Rogue, Berserker, Warrior, Paladin | +6 to +9, give or take 5 to 11 |
| Wyvern Lord, Ranger, Swordmaster, Druid, Assassin | +3 to +4, give or take 5 to 7. Not proven useful yet |
| **Valkyrie** | **+1, give or take 5. The clear miss, with its old power** |

- **A Mage Knight Lord wins most often,** 86%. The Necromancer and Assassin, our two worries, are not too strong when shared.
- **The Valkyrie has a new power since,** teammates beside them always hit 3 harder. Shared, it gains 5 points, give or take 6, where the old one lost 2. Better, but not proven.
- **Before the first class,** sharing the Archer, Spear or Mage trick gains nothing measurable. It lasts two or three fights, so I'd leave it.
- **Leaves out** pits, gear, Past Lives and more than one fight in a row. The Wyvern Lord can't shine without pits to fly over, and a person may place the team better than the computer does.

### Does the square make it too easy?

**A little easier, and mostly in a good way.** I checked every position around one rival:

| | Four tiles | The square |
|---|---|---|
| The Lord attacks a rival up close. How many teammates can hit the same one with the power? | None | Two |
| The Lord stays two tiles back. How many can hit up close with it? | Two | Two |
| How far from the rival can the Lord stay and still share with someone up close? | Two tiles | Three tiles, for one teammate |

The first row is the big one. With four tiles, a Lord who fought up close could never share against the rival they were fighting. The square fixes that.

Eight tiles sounds like a lot, but there are only ever three teammates to fill them. The Lord is still within three tiles of the fight, and most rivals can walk that.

**It has to count when the hit lands.** If it counted from where someone starts, the Lord could sit at the back and send everyone off with the power.

### One power or both after level 6?

**Both, is my pick.** The second pick should be the moment the whole team turns into monsters, the way the Warlord's bonus doubles at the same point. Sharing one at a time would need a menu every turn, and level 6 would only add a choice.

**The simulator agrees it isn't too much.** Over all 60 builds at level 6, sharing one power gains 6 points and sharing both gains 9, each give or take 2. If single pairs turn out too strong in play, the fallback is one at a time, chosen at the start of your turn.

### What about giving their levels away?

The old Standard Bearer gave their own training to a teammate. **With levels it doesn't hold up, so I'd drop it.**

- **It moves levels around without adding any.** Three gifts a circuit put three teammates a level ahead and leave the noble at level 1.
- **The noble would never promote.** No new class and no new look, on the one person who is there all run.
- **A level 1 noble in fight 9 is a way to lose the run in one hit.**
- **Without a limit it snowballs.** One star fed every level is a champion at fight 4 and a legend at fight 5, instead of 6 and 9. With the limit of one extra lesson per circuit, it is the same boost anyone gets from a training reward.
- **It fights the new power,** which gets better when the noble promotes.

The old orders go too: that was three rules, and "press" is what the Valkyrie does now.

### Where it could go wrong

- **Archers have it easier.** With an archer around them the noble can stay up to four tiles from the target. Up close it is three at most.
- **Too strong, to watch:** the Mage Knight, which already wins most.
- **Standing still.** The Living Wall must not become the best way to play. The crowd's drain for waiting has to bite.
- **Some powers wait for the fight rules:** Trapper, Enchanter, Hexer, Ranger and Mage Knight.

The class numbers behind the simulation are working numbers, and nobody has played any of this.

**Earlier versions:** orders and giving training away, above. Before that, lending strength to the Lord, which Tyler turned down for the Warlord.

## 3. The Beastmaster

*The empire keeps monsters for the show. You are the only one they listen to.*

**Tyler likes the core of it,** 2026-12-29. Asked whether beasts should eat the gear you win, and become something based on what they ate: "Yeah that sounds sick". Only monsters on the team is Tyler's too. **Also decided:** beasts can eat weapons off the ground in the middle of a fight ("Yeah beasts eating off ground is fine"). The other details below are proposals.

**You Are What You Eat.** Beasts can't use weapons. They eat them. That is the whole power, and it does three things:

1. **It heals them,** for a third of their health.
2. **Their claws grow with the best thing they ever ate.** Feed one a rare axe and it hits that hard for the rest of the run.
3. **They turn into it.** At levels 4 and 6 a beast takes a new form from what is in its belly.

Whatever they eat is gone for good. So every weapon you win asks: **wear it or feed it?** Your Lord is the only one who can hold it.

### How it fits with levels

Beasts gain a level from every fight, like everyone else.

| Level | People | Beasts |
|---|---|---|
| 1 | A starting class with a trick | A kind of beast with a trick |
| 3 | Pick one of three classes | Pick a form from the last three different foods it ate |
| 6 | Add a class you turned down | Add another food from its belly, or plain if there is nothing new |
| 9 | One power loses its limit | The same |

One difference: a beast's choices are ones **you put there.** Win an armor buster pack before fight 6 and you can still raise something that cracks armor.

### Where food comes from

- **Item packs,** which is where the good food is.
- **The sand.** A beast that ends its move on a dropped weapon eats it on the spot. Most rivals carry plain gear, so this is mostly healing and basic forms.
- **The Lord's hand.** In a fight, the Lord can give up their attack to feed a weapon they carry to a beast beside them.

The sand matters early. There may be only one pack before fight 3, which is two or three weapons for up to three hungry beasts.

### What each food makes

| Food | Form | What it does | As a legend |
|---|---|---|---|
| **Plain** swords, lances, axes | Brute | +3 damage | Hits everyone beside it |
| **Armor breakers** | Shellcracker | Ignores half the target's defense | Ignores all of it |
| **Horse-killers** | Pinner | Whoever it hits moves half as far next turn | They can't move at all |
| **Crit weapons** | Frenzied | +15 critical chance, criticals hit for triple | Criticals also strike everyone beside the target |
| **Bows and thrown weapons** | Spitter | One more tile of reach, but 2 less damage from there | Two more, same cost |
| **Reavers** | Turncoat | Always wins the triangle against swords, lances and axes | And those it beats can't hit back |
| **Trick weapons** | Nasty | Its first bite each turn leaves the trouble it ate, such as burning | Every bite does |
| **Tomes** | Runed | Hits resistance instead of defense | Magic does half damage to it |
| **Staves** | Leech | Heals for half the damage it deals | The rest of the pack heals too |

**Poison is out.** Tyler, 2026-12-29: "Take poison weapons out." The Venomous form went with it, and Nasty is its replacement, a proposal nobody has simulated. The results below still have Venomous, and Slow Death with poison.

The class thread went over these forms. They gain the same stats as any class change, and criticals stay under the same ceiling as everyone else's.

A relic gives the best claws there are.

### The beasts

| Beast | Its trick | Good at | Fights as |
|---|---|---|---|
| **Hound** | +3 damage to anyone a teammate already attacked this turn | Fast, breaks easily | Sword |
| **Spider** | Rivals beside it lose 2 movement | Tough | Axe |
| **Dead one** | Gets back up once a fight, at a quarter of its health | Huge health, slow | Axe |
| **Bones** | Can't be hit by criticals | All-round | Sword |
| **Eye** | Floats over pits, attacks from two tiles | Magic, fragile | Dark |
| **Winged** | Flies, but no further than people walk. Arrows hit it 5 harder | Reaching the back line | Lance |
| **Horned** | +1 damage for each tile it moved before the hit | Charging | Axe |

| Level 1, untested | Health | Attack, without claws | Skill | Speed | Defense | Resistance | Movement |
|---|---|---|---|---|---|---|---|
| Hound | 15 | 4 | 4 | 6 | 1 | 0 | 6 |
| Spider | 18 | 4 | 3 | 3 | 3 | 0 | 5 |
| Dead one | 24 | 5 | 1 | 1 | 2 | 0 | 4 |
| Bones | 16 | 4 | 5 | 4 | 2 | 0 | 5 |
| Eye | 14 | 4 | 3 | 3 | 1 | 4 | 5 |
| Winged | 16 | 4 | 3 | 5 | 2 | 0 | 5 |
| Horned | 20 | 5 | 2 | 3 | 3 | 0 | 6 |

<!-- Growths, from the class thread: attack/skill/speed/defense/resistance. Hound 70/60/100/40/30, Spider 80/50/50/80/40, Dead one 100/30/30/80/60, Bones 80/90/60/40/30, Eye 100/50/50/20/80, Winged 80/50/80/60/30, Horned 100/30/50/80/40. Forms gain +4/3/1/2/2/1 at level 3, +6/4/2/4/3/1 at 6, +5/3/1/2/2/1 at 9 (health first). -->

You start with two of five. All seven have map figures and battle animations in Sacred Stones already. The Gorgon egg from the old draft is parked, because the game has no battle animation for it.

### What the rewards mean here

| Reward | For the Beastmaster |
|---|---|
| **Recruit** | One roll of three beasts at about your level, **already fed.** You see what is in their bellies, and a later one arrives in a form |
| **Training** | Works the same |
| **Item pack** | The best reward in this house. The Lord keeps one, the beasts eat the rest |
| **Relic pack** | One of you gets a relic. Which one? |
| **Consumables** | The weak one. Only the Lord carries an item, though they can use medicine on a beast beside them |
| **Charms** | Only the Lord can wear one |

### What the Lord does in a fight

**The keeper.** The Lord is an ordinary fighter of any starting class, and the only one with hands. They use weapons and medicine, and they feed the pack. A spare weapon in their second slot is a heal waiting to be thrown.

That is a different kind of support from the Standard Bearer. **The Standard Bearer's Lord makes the team strong by where they stand. This one does it by what they give up.**

The old "Sic 'em" order is out, to keep it to one rule. If the Lord feels idle in play, it is the first thing to bring back.

### You should see it

Every form has to show, like any class change. **There is a catch: in Sacred Stones only the Hound's two forms fight with different art.** Every other beast and its bigger version share one animation in different colors.

- **Level 3:** one color per food, drawn into the map figure and recolored in battle. Seven beasts times nine foods is too much to draw one by one.
- **Level 6:** the bigger version of the beast, with both foods showing. The Hound grows three heads. The other six need new drawing to feel like a real change.
- **Spitters** need a new attack animation, because claws only reach one tile.

### Past Lives

**Beasts have pasts already,** from [the Past Lives draft](https://claude.ai/artifact/KPkkrefKZDr2Sb3uaSNfQd): the Hound is a Duelist and a Brawler, Bones a Soldier and a Duelist. Claws count as the weapon type in the table above.

Eating also fixes the one past that did nothing here. A Thief gets a bonus on the first hit with a weapon off the sand. **For a beast, that is the first hit after eating off the sand.**

### Three packs a player might raise

None of this is a rule.

| Pack | Beasts and food | How it wins | What beats it |
|---|---|---|---|
| **The Feeding Frenzy** | A Hound, Bones and a Dead one on **crit weapons**, then **staves**. A Duelist Lord with a sword | Three Duelists, so sword criticals knock weapons onto the sand. The pack eats them, heals and keeps going | Iron Wall. Teeth bounce off armor |
| **The Slow Death** | A Spider, a Dead one and an Eye on **horse-killers** and **trick weapons** | Slow them, burn them, and let it work. Nothing gets away | The Coven's magic, and a crowd that wants blood |
| **The Raid** | Two Winged and a Horned on **tomes** and **armor breakers** | Over the pits and onto the back line in one turn, hitting whatever is weakest about them | Long Reach. Arrows hurt |

The first one is the kind of loop we want: past, form and food all feed each other.

### The exact rules, for testing

| Rule | Working number |
|---|---|
| Claw damage, before the beast's own attack | Nothing or common eaten: 7. Uncommon: 10. Rare: 13. Legendary: 14 and relic: 16, both untested. A person's plain, steel and silver swords are 5, 8 and 13 |
| Eating off the sand | End a move on a fallen rival's weapon. Heals a third of full health, and the weapon is gone. The beast can still attack that turn |
| Feeding from the Lord's hand | The Lord gives up their attack, and must be on one of the four tiles beside the beast. Heals the same |
| When claws grow | At once |
| When forms change | Only between fights, at levels 4 and 6 |
| Half movement | Rounded down, for the rival's next turn |

### Where it could go wrong

- **Claws never wear out.** Everyone else's good weapon lasts about three fights. They were a step weaker for that reason, but the simulator showed beasts need strong claws just to keep up. Watch whether one lucky rare pack carries a beast all run.
- **Eating off the sand could snowball.** Every rival who falls is a heal. In simulated fights it didn't, so a third stays.
- **A Lord with nothing.** If feeding is always better than wearing, it isn't a choice. The Lord's death still ends the run, which should keep one good weapon in their hands.
- **No belly, no form.** A beast that reaches level 4 having eaten nothing becomes a Brute.
- **More menus.** Feeding has to be one tap on the reward screen.

### What the simulator says

One Lord with three beasts, against the same rivals as that Lord with three people. A win needs the Lord alive.

| Level | Three people | Beasts, first draft | Beasts, stronger claws |
|---|---|---|---|
| 1 | 53% | 12% (claws 3) | 50% (claws 7) |
| 3 | 52% | 33% (claws 5) | 49% (claws 10) |
| 6 | 52% | 25% (claws 5) | 46 to 55% (claws 10 to 13) |

The error is about 9 points, 11 at level 6. So the working claws are now 7, 10 and 13. Played again with those:

- **Level 6 hangs on what people carry by then.** With steel weapons people won 51%, against 38% for beasts with claws of 13 and 28% with claws of 10. So claws wait for the item packs before they change again.
- **The Spitter is fixed at level 3.** With 2 less damage from range it wins 53%, where all nine forms are 48 to 55%. At level 6 it leads a little, 51% against an average of 43%. Leech trails there with 35%, Venomous and Turncoat with 38%.
- **The three packs are even at level 3 and split at level 6** (claws of 10):

| Pack | Level 3 | Level 6 |
|---|---|---|
| Feeding Frenzy | 50% | 56% |
| Slow Death | 50% | 46% |
| Raid | 52% | 38% |

The error is 5 points at level 3, 7 for forms and packs at level 6, and about 9 for the steel test. The Raid loses something because the simulator has no pits for its Winged to fly over.

Nobody has played this in a real game. All results: [CLASS_SIMS.md](../devtools/CLASS_SIMS.md).

### What the items step has to provide

- **Every weapon belongs to exactly one food.** The nine foods follow the draft pack themes, so an armor buster pack feeds an armor cracker.
- **Every pack holds something worth eating,** and one weapon the Lord can use.
- **At least one pack on offer in circuit 1,** or a start with a weapon to spare.
- **Consumables need a reason to exist here.** Maybe one treat in each kit that beasts can eat.

## The design challenge: several good teams per house

Rules to hold every house to. The teams above are first guesses at passing them, and none has been played.

1. **At least four teams that win in different ways.** Swapping one class is not a new team.
2. **Each has something that beats it,** from the ten enemy team types, and you can see it coming on the road map. So you route around it or patch the hole.
3. **What you find decides which one.** No team can be planned in full on day one. You see about eight recruits and a few charms, and steer.
4. **You can change your mind at bout 3.** First class to champion should leave two of a house's teams open.
5. **The house's power fits all of its teams, but differently.** If one team uses it far better than the rest, change the power, not the team.
6. **A team that is best in one house is only fine in another.** That is what makes the house matter when everyone shares the same options.

**How we'd check:** play every team against every enemy type in the fight simulator. No team should win most against all ten, and no house should have one team far ahead of its others.

**Where I expect trouble:** The Warlord puts everything in one fighter, which this game's growth rewards. If that comes out on top everywhere, the fix is enemies that punish a single star (Netters, casters), before touching the power. The Standard Bearer's danger is the opposite: one class power so good to share that every run picks it.

**Keeping those two apart:** the Warlord's star is always the noble, and gets stronger the fewer people there are. The Standard Bearer has no star. The noble's power is worth more the more people can use it.

## Things I'd test first

1. **The Warlord alone:** does it feel like an expert challenge, or just unfair?
2. **Staying beside the Standard Bearer's noble:** a fun puzzle on every map, or a leash?
3. **Wear it or feed it:** a real choice every time, or is feeding always right?
