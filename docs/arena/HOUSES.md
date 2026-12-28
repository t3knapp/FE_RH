# The noble houses

**Tyler, 2026-12-28:** a really strong Lord, a good support Lord, a beastmaster whose team is only monsters, and a house that plays with the crowd. All houses draw from **the same options**, and the house should make you *want* to build differently: "pushing into really good design is having different meta teams you can build for each house and that will be our challenge."

Tyler also chose the Warlord's power (stronger for each empty place, an ordinary Lord with a full team) and that players pick the noble's weapon. **Powers should be simple, and builds are what players drift to, never rules.**

The Warlord is settled. **Everything else here is a proposal:** names, the other powers, burdens, builds and numbers.

| House | The noble | The team | Power | Burden |
|---|---|---|---|---|
| **The Warlord** | A one-person army, or an ordinary Lord with a full team | Anything from nobody to three others | Stronger for each empty place | Every helper costs you strength |
| **The Banner** | Barely fights | Four humans, one of them your star | Orders, and giving your own training away | Fragile, and always the target |
| **The Beastmaster** | Leads the hunt from the front | You and three monsters | Beasts rush whoever you hit | Beasts eat, and can't use gear |
| **The crowd house** | Open | Open | Plays with the roar | Being brainstormed on its own |

## The same fighters, wanted for different reasons

The Warlord and the Banner see the same 24 fighters, classes, weapons and charms, at the same prices. Nothing is reserved for a house. What changes is what each one is worth to you:

| You find | The Warlord thinks | The Banner thinks |
|---|---|---|
| A surgeon | Maybe the one helper worth a place | One of four, handy |
| A netter | Is holding one rival worth what I lose? | Stops them reaching my noble |
| A glass cannon | I already hit hard enough | My next monster |
| A shield | Someone to stand in the way of the archers | The noble's bodyguard |
| A steel sword | Mine | Whoever I'm raising |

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

*Never the fighter. The one the fighters would die for.*

**Low attack, about half of normal.** The noble gives one order a turn instead of attacking:

| Order | What it does |
|---|---|
| **Press** | One ally within two tiles deals +3 damage this turn. +10 critical chance as well once the noble is a champion |
| **Change places** | Swap with an ally up to three tiles away |
| **Hold** | Allies next to the noble take 2 less damage until your next turn |

An order counts as attacking for the crowd, so the noble is never dead weight on the meter.

**Give it away.** Once a circuit, the noble can give the day's mark to a fighter. **You choose who becomes the monster.** Someone given all three gets their first class at bout 2, champion at bout 4 and legend at bout 7. In return the noble falls behind: give two or more and the noble never reaches legend.

No fighter can get more than one extra mark a circuit, counting both this and a lesson at a Yard.

**The noble's own legend:** once a turn, an ally next to the noble who has already acted may act again. It comes late, if at all, and it is the same prize as an encore, so the fight design has the last word on it.

**Burden:** fragile, and rivals go for the noble first whenever they can reach. Protecting them is the puzzle of every map.

**What +3 is worth:** an untrained fighter needs four hits to down an ordinary gladiator, and three with Press. At legend it turns two hits into two hits, which is why the critical chance is added later.

**Builds players might drift to**

| Team | Who | How it wins | What beats it |
|---|---|---|---|
| **The Chosen One** | One Crusher on the way to Berserker, a Shield, a Surgeon | All the spare marks go to one person. Everyone else keeps them alive | Netters. Pin the one and there is no plan |
| **The Firing Line** | Two Archers and a Mage | Press for one volley, Hold when they arrive. Nothing gets close healthy | The Pack |
| **The Revolving Door** | Blade, Rider, Netter | Change places pulls each striker out after the hit, so rivals only ever reach someone fresh | Long Reach, who hit whoever you pull back |
| **The Phalanx** | Two Shields and a Crusher around the noble | Hold and armor make ordinary hits almost nothing. Shuffles forward as one | Casters, and the crowd: it is slow, so it pays badly |

## 3. The Beastmaster

*The empire keeps monsters for the show. You are the only one they listen to.*

**A hunter, not a helper.** The noble has to land a hit for the pack to move, so they fight up front. That is the difference from the Banner, who stands behind and gives orders. The weapon is open: a bow marks from safety, while a sword or lance hits harder and puts the noble in the middle of the pack.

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

**Where I expect trouble:** The Warlord and the Banner's Chosen One both put everything in one fighter, which this game's growth rewards. If they come out on top everywhere, the fix is enemies that punish a single star (Netters, casters), before touching the power.

**Keeping those two apart:** the Warlord's star is always the noble, and gets stronger the fewer people there are. The Banner's star is someone you found, starts as nobody, and is fed by marks and orders.

## Things I'd test first

1. **The Warlord alone:** does it feel like an expert challenge, or just unfair?
2. **Rivals going for the Banner first:** tense, or a chore?
3. **A pack of three rushing one rival on turn 1.** Teams start close together, so Sic 'em may be too much.
