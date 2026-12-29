# The noble houses

**Tyler, 2026-12-28:** a really strong Lord, a good support Lord, a beastmaster whose team is only monsters, and a house that plays with the crowd. All houses draw from **the same options**, and the house should make you *want* to build differently: "pushing into really good design is having different meta teams you can build for each house and that will be our challenge."

Tyler also chose the Warlord's power (stronger for each empty place, an ordinary Lord with a full team) and that players pick the noble's weapon. **Powers should be simple, and builds are what players drift to, never rules.**

The Warlord is settled. **Everything else here is a proposal:** names, the other powers, burdens, builds and numbers.

| House | The noble | The team | Power | Burden |
|---|---|---|---|---|
| **The Warlord** | A one-person army, or an ordinary Lord with a full team | Anything from nobody to three others | Stronger for each empty place | Every helper costs you strength |
| **The Banner** | Fights in the middle of the team | Three others, of different classes from the noble | Teammates in the square around the noble have the noble's class power too | The noble has to be up front |
| **The Beastmaster** | Leads the hunt from the front | You and three monsters | Beasts rush whoever you hit | Beasts eat, and can't use gear |
| **The crowd house** | Open | Open | Plays with the roar | Being brainstormed on its own |

## The same fighters, wanted for different reasons

The Warlord and the Banner see the same 24 fighters, classes, weapons and charms, at the same prices. Nothing is reserved for a house. What changes is what each one is worth to you:

| You find | The Warlord thinks | The Banner thinks |
|---|---|---|
| A surgeon | Maybe the one helper worth a place | Keeps the noble standing up front |
| A netter | Is holding one rival worth what I lose? | Stops them reaching my noble. Do they gain from my power? |
| A glass cannon | I already hit hard enough | Give them my power and watch |
| A shield | Someone to stand in the way of the archers | Protects the noble just by standing where my power reaches |
| A steel sword | Mine | Whoever hits hardest beside me |

I read Tyler's "only monsters" as still true for the Beastmaster, who picks from the beasts below instead.

## The noble's weapon

**Decided by Tyler, 2026-12-28:** the player chooses it at the start of each run. The house gives the power, the weapon gives the playstyle. So no power below depends on a weapon.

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
- **Places are counted when a bout begins.** Losing someone mid-fight doesn't make the noble stronger until the next one. A wounded fighter who rests still fills their place.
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

**Builds players might drift to.** None of this is a rule.

| Build | Who | Why it's tempting | What beats it |
|---|---|---|---|
| **The Lone Wolf** | Nobody | The full bonus, one upkeep, one set of gear. Freedom gets affordable | Casters. Probably Netters too: pinned with nobody to help |
| **The Shadow** | A Surgeon, or a Shield | Most of the bonus, and one person who fixes your worst weakness | The Pack, who go for the helper |
| **The Throne** | A Shield and a Surgeon | Tanks and healers don't need to be strong themselves, so the noble keeps the kills and the glory | Casters, who ignore armor |
| **The Late Court** | Alone early, a full team by circuit 3 | Save coins while the noble carries, then hire strong late recruits and become an ordinary Lord with money | The blood bouts in between |

## 2. The Banner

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

**Every class pick is a pick for the whole team.** Swordmaster on anyone else makes one person better at criticals. On this noble, it does that for whoever stands beside them. The Warlord asks "is this person worth a place?" The Banner asks "who would be deadly with my power?"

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

Every class has to be worth picking on this Lord, and still be good in the other houses. **Bold is a change** to make that true. The class thread owns the powers, and none of this is simulated.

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
| **Valkyrie** | **After they act, one teammate beside them** hits 3 harder this turn | Was useless without a staff. Now each hit sets up the next |
| **Necromancer** | A downed rival gets up and fights for you, **once a fight each,** one at a time | Probably too strong. Simulate it first |

**Until level 3** the Lord shares their starting trick. The class powers take its place after that, so it's never more than two things at once. Nine of the ten work for anyone. The Surgeon's didn't, so **shared, anyone can give up their attack to heal a teammate for 5, no staff needed.** That and the Bishop and Valkyrie changes fix the healer Lord.

The class thread agreed to all of these on 2026-12-29.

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

It could be too much. Check these pairs first: Swordmaster with Assassin, Sage with Mage Knight, and anything with Necromancer. **If the simulator says so, fall back to one at a time,** chosen at the start of your turn.

### What about giving their levels away?

The old Banner gave their own training to a teammate. **With levels it doesn't hold up, so I'd drop it.**

- **It moves levels around without adding any.** Three gifts a circuit put three teammates a level ahead and leave the noble at level 1.
- **The noble would never promote.** No new class and no new look, on the one person who is there all run.
- **A level 1 noble in fight 9 is a way to lose the run in one hit.**
- **Without a limit it snowballs.** One star fed every level is a champion at fight 4 and a legend at fight 5, instead of 6 and 9. With the limit of one extra lesson per circuit, it is the same boost anyone gets from a training reward.
- **It fights the new power,** which gets better when the noble promotes.

The old orders go too: that was three rules, and "press" is what the Valkyrie does now.

### Where it could go wrong

- **Archers have it easier.** With an archer around them the noble can stay up to four tiles from the target. Up close it is three at most.
- **Too strong, to check first:** Assassin, Mage Knight and Sage. Too much at once is likelier here than in any other house.
- **Standing still.** The Living Wall must not become the best way to play. The crowd's drain for waiting has to bite.
- **Some powers wait for the fight rules:** Trapper, Enchanter, Hexer, Ranger and Mage Knight.

Nothing here has been simulated, because the class numbers are still being tested. When they settle: the noble with three teammates of other classes, with the power on and off.

**Earlier versions:** orders and giving training away, above. Before that, lending strength to the Lord, which Tyler turned down for the Warlord.

## 3. The Beastmaster

*The empire keeps monsters for the show. You are the only one they listen to.*

**A hunter, not a helper.** The noble has to land a hit for the pack to move, so they fight up front. The Banner's noble shares by standing beside people, this one by attacking. The weapon is open: a bow marks from safety, while a sword or lance hits harder and puts the noble in the middle of the pack.

**Sic 'em.** The last rival your noble hit is the prey. Beasts going for the prey move 2 tiles further and get +10 critical chance. Hit the right one first and the pack arrives all at once.

**Only monsters.** You choose two from five at the start, and the third place fills on the road. The market has a pen instead of a block, a fighter as a prize becomes a beast, and a captain who owes you sells you theirs at half price.

### The beasts

All of these are in Sacred Stones with their own map figure, battle animation and face. All but the egg already come as a pair, a weak form and a strong one. Their numbers would be ours, because the base game gives no stat gain when a monster changes form.

| Beast | First form, then second | On the sand | Fights as |
|---|---|---|---|
| **Hound** | Mauthe Doog, Gwyllgi | Fastest thing here, often criticals, breaks easily | Sword |
| **Spider** | Bael, Elder Bael | Heavy, poisons | Axe |
| **Dead one** | Revenant, Entombed | Huge health, slow, weak | Axe |
| **Bones** | Bonewalker, Wight | The only beast that can use weapons off the sand | What it holds |
| **Eye** | Mogall, Arch Mogall | Floats over pits, dark magic | Dark |
| **Winged** | Gargoyle, Deathgoyle | Flies, hates arrows | Lance |
| **Horned** | Tarvos, Maelduin | Charges, hits hard | Axe |
| **The egg** | Gorgon Egg, Gorgon | Cannot move or fight until it hatches at its first change. Then it turns people to stone | Dark |

In the base game claws, fangs and eyes sit outside the weapon triangle. Tyler wants the triangle to matter, so here each counts as an existing type.

Open at first: Hound, Spider, Bones and Eye. Win a beast hunt against one of the others to unlock it. The Cyclops and the Draco Zombie stay as things you fight.

### How a beast grows

**You feed it.** This replaces training: one meal a day, the same clock as everyone else, and the same three big jumps from [GROWTH.md](GROWTH.md).

| Meal | Its next level surely raises | Fed mostly this, it becomes a |
|---|---|---|
| **Meat** | Health and attack | **Brute:** hits everyone in front of it |
| **Bone** | Defense and resistance | **Shell:** the noble and beasts beside it take less damage |
| **Blood** | Speed and skill | **Stalker:** moves again after it hits |

- **3 meals, first change:** a new color, and the temper it was fed most. A tie is your choice.
- **7 meals and an epithet, second change:** the second form. A scrappy hound becomes a Gwyllgi. Unlocked by winning the Governor's Games, like the champions.
- **10 meals and two epithets, legend:** black and gold, and the temper breaks a rule. A Brute hits everyone around it, a Shell's neighbors cannot be hurt, a Stalker acts again after every kill.

Eight kinds and three tempers make 24 monsters to raise. **Epithets work as they are**, and "Fang the Undying" is the point of the house.

**Packs players might drift to**

| Pack | Beasts | How it wins | What beats it |
|---|---|---|---|
| **The Hunt** | Two Hounds and a Winged, all Stalkers | Your hit picks one rival, three beasts land on them and get out again | Iron Wall. Fangs bounce off armor |
| **The Nest** | Spider and Dead one as Shells, an Eye | A wall of bodies you and the Eye fight from behind. Wants a bow, magic or a long lance | Long Reach and the Coven |
| **The Storm** | Two Winged and an Eye | Fights from over the pits, where nobody can follow | Archers, badly |
| **The Hatchery** | The egg, a Spider Shell, a Horned Brute | Two fight as three until the egg hatches at bout 3. Then you have a Gorgon far earlier than anything like it | Anyone, for the first two bouts |

### What beasts can't do

- **No weapons, charms or items,** and none from the rack. Claws and fangs never wear out and get stronger with each form. Bones is the exception, and only for weapons lying on the sand.
- **No healer.** The noble can carry medicine and use it on a neighbor.
- **They eat.** 3 coins a day each instead of 1. For a full team that is about 80 coins a run, against 32 for humans. The 48 extra roughly match the weapons you don't buy for three fighters, about 45 of the usual 60.

Wounds, the verdict, prices of freedom and the hall of champions work as for people. A beast from a winning run can return at the head of a wild pack.

## The design challenge: several good teams per house

Rules to hold every house to. The teams above are first guesses at passing them, and none has been played.

1. **At least four teams that win in different ways.** Swapping one class is not a new team.
2. **Each has something that beats it,** from the ten enemy team types, and you can see it coming on the road map. So you route around it or patch the hole.
3. **What you find decides which one.** No team can be planned in full on day one. You see about eight recruits and a few charms, and steer.
4. **You can change your mind at bout 3.** First class to champion should leave two of a house's teams open.
5. **The house's power fits all of its teams, but differently.** If one team uses it far better than the rest, change the power, not the team.
6. **A team that is best in one house is only fine in another.** That is what makes the house matter when everyone shares the same options.

**How we'd check:** play every team against every enemy type in the fight simulator. No team should win most against all ten, and no house should have one team far ahead of its others.

**Where I expect trouble:** The Warlord puts everything in one fighter, which this game's growth rewards. If that comes out on top everywhere, the fix is enemies that punish a single star (Netters, casters), before touching the power. The Banner's danger is the opposite: one class power so good to share that every run picks it.

**Keeping those two apart:** the Warlord's star is always the noble, and gets stronger the fewer people there are. The Banner has no star. The noble's power is worth more the more people can use it.

## Things I'd test first

1. **The Warlord alone:** does it feel like an expert challenge, or just unfair?
2. **Staying beside the Banner's noble:** a fun puzzle on every map, or a leash?
3. **A pack of three rushing one rival on turn 1.** Teams start close together, so Sic 'em may be too much.
