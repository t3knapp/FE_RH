# Arena classes

A proposal, not played, and nothing in it is approved. Full records are in `data/classes.json`, and [stats.md](stats.md) explains the numbers. It replaces the class and mark recipes in [TEAM.md](../TEAM.md) once Tyler agrees. These files are generated: edit `arena/classes/scripts/classes.py` in the project files and run `build.py` there. [looks.md](looks.md) says how fighters change with each pick.

## Promotion paths

Pick one at level 3. At level 6, add the power of one you turned down.

```mermaid
flowchart LR
  Crusher[Crusher] --> Berserker[Berserker] & Warrior[Warrior] & Hero[Hero]
  Archer[Archer] --> Sniper[Sniper] & Ranger[Ranger] & Warrior[Warrior]
  Blade[Blade] --> Swordmaster[Swordmaster] & Assassin[Assassin] & Hero[Hero]
  Trapper[Trapper] --> Rogue[Rogue] & Assassin[Assassin] & Ranger[Ranger]
  Spear[Spear] --> Paladin[Paladin] & GreatKnight[Great Knight] & WyvernLord[Wyvern Lord]
  Shield[Shield] --> General[General] & GreatKnight[Great Knight] & Paladin[Paladin]
  Mage[Mage] --> Sage[Sage] & Druid[Druid] & MageKnight[Mage Knight]
  Hexer[Hexer] --> Druid[Druid] & Sage[Sage] & Necromancer[Necromancer]
  Enchanter[Enchanter] --> MageKnight[Mage Knight] & Sage[Sage] & Valkyrie[Valkyrie]
  Surgeon[Surgeon] --> Bishop[Bishop] & Valkyrie[Valkyrie] & Necromancer[Necromancer]
```

## Starters

| Class | Weapon | Trick | Exact rule | Looks like | Slot | Unlock |
|---|---|---|---|---|---|---|
| Blade | Sword | +10 critical chance | Added to the base chance, under the ceiling. | Myrmidon M | 19 | Open from the first run |
| Crusher | Axe | +3 damage to a rival nobody has hit yet this turn | Counts on your turn only. Hitting back never gets it. | Fighter | 63 | Open from the first run |
| Shield | Lance | Teammates beside them take 2 less damage | Beside means the four tiles that touch. Two Shields do not add up. | Knight M | 9 | Open from the first run |
| Spear | Lance | +3 damage when a teammate stands on the target's other side | Directly opposite, one tile from the target. | Soldier | 78 | Unlocks as you play |
| Archer | Bow | +10 critical chance against anyone already hurt | Hurt means below full health. | Archer M | 25 | Open from the first run |
| Mage | Anima | Hits also burn for 2 at the start of the next turn | Burns do not add up. A burn can down someone. | Mage M | 37 | Open from the first run |
| Surgeon | Light, Staff | Heals a teammate beside them | Restores 5 + Pow health, instead of attacking that turn. | Monk | 68 | Open from the first run |
| Trapper | Sword | Hides a snare or spikes nearby, and can still attack | Within 3 tiles, one a turn, three out at most. A snare does 3 and holds for a turn, spikes do 9. | Thief | 13 | Open from the first run |
| Enchanter | Anima | Puts fire, frost or spark on a teammate's weapon, instead of attacking | The next 2 hits do 2 more damage each, so they can enchant one turn and attack the next. Fire burns, frost stops movement for a turn, spark jumps 5 damage to a rival nearby. | Pupil (super) | 57 | Unlocks as you play |
| Hexer | Dark | Curses a rival: cracked, blinded or lured, instead of attacking | Lasts 2 turns, so they can curse one turn and hit the cracked rival the next. Cracked takes 5 more from every hit, blinded hits for half, lured must chase the Hexer. | Shaman M | 45 | Unlocks as you play |

## Promoted classes

| Class | Theme | Weapons added | Power | As a legend | Exact rule | Looks like | Slot |
|---|---|---|---|---|---|---|---|
| Swordmaster | Criticals | Sword | +15 critical chance, and criticals hit for triple instead of double | Criticals also strike every rival beside the target | The splash is the plain hit, not the tripled one, and cannot be a critical itself. | Swordmaster M | 21 |
| Assassin | Finishing | Sword | Acts again after downing someone, once a turn | Acts again after every one they down | A full new move and attack. Downing someone while hitting back does not count. | Assassin M | 23 |
| Hero | The crowd | Sword, Axe | Their criticals and finishes give 1 extra roar | +1 attack for each point of roar above 5 | Extra roar only on your own turn, like all roar. A critical that also finishes gives 2 extra. | Hero M | 17 |
| Berserker | Staying hurt | Axe | +1 attack for every 4 health they've lost | Can't fall while the roar is 8 or more | As a legend they stop at 1 health instead of falling. | Berserker | 67 |
| Warrior | Being surrounded | Axe, Bow | +3 damage for each rival beside them | Hits everyone around them | The target counts if it stands beside them. As a legend every rival beside them takes the full hit. | Warrior | 64 |
| General | The wall | Sword, Lance, Axe | Teammates beside them take 3 less damage, and they take 2 less themselves | Teammates beside them can't be hurt | Replaces the Shield's 2, does not add to it. The legend does not cover the General, who still takes 2 less. | General M | 11 |
| Great Knight | The charge | Sword, Lance, Axe | +1 damage for each tile ridden before the hit | Hits everyone in the line they charge | Tiles actually moved that turn, up to their movement. | Great Knight M | 53 |
| Paladin | Hit and run | Sword, Lance | Moves again after attacking, their full distance | Can hit a second rival on the way out | It does not matter how far they moved before. The second hit must be on someone else. | Paladin M | 7 |
| Wyvern Lord | Above it all | Sword, Lance | Flies over pits and fire. Arrows hit 5 harder | Arrows are harmless, and nobody can hit back | Flying also passes over rivals and pillars. | Wyvern Lord M | 33 |
| Sniper | Safe shots | Bow | One more tile of range, and +10 critical chance against anyone who can't hit back | Shoots anyone they can see | Range 2 to 3. Can't hit back means off balance, already used their one answer, or out of reach. | Sniper M | 27 |
| Ranger | The hunt | Sword, Bow | +4 damage to anyone held, frozen, lured or already attacked by a teammate this turn | Their first hit each turn also holds the target | Held means no movement on their next turn. They can still attack. The bonus does not grow if several apply. | Ranger M | 29 |
| Rogue | Loose weapons | Sword | Once a fight, their hit or trap knocks a weapon onto the sand | Every hit and trap does | The rival fights on with 4 less attack. | Rogue | 51 |
| Sage | Spreading it | Anima, Light, Staff | Attacks, spells and tricks also land on one neighbor of the target | They cover a whole patch of sand | The neighbor takes half the damage and the whole trick. The patch is the target and the four tiles touching it. | Sage M | 39 |
| Druid | Draining | Dark, Anima, Staff | Heals for half the damage they deal | Heals for all of it, even past full health | Past full health stops at the 63 the game can store. | Druid M | 47 |
| Mage Knight | Elements | Anima, Staff | Their own attacks always carry fire, frost or spark | Two at once with their first hit each turn | They choose with each attack, and as a legend they choose both. The same effects as the Enchanter, without the +2 damage. | Mage Knight M | 41 |
| Bishop | Mercy | Light, Staff | Healing reaches every teammate within 2 tiles, and so does 5 health when they down a rival | Gets one fallen teammate back up, once a fight | The 5 health needs no staff and goes to the Bishop too. As a legend: back up at half health, on the tile where they fell or beside it. | Bishop M | 43 |
| Valkyrie | Encouragement | Light, Staff | After they act, one teammate beside them hits 3 harder this turn | Reaches anyone on the sand | Any action counts, attacking too. They choose who. Not themselves, and it does not add up on one teammate. | Valkyrie | 76 |
| Necromancer | The dead | Dark, Staff | Once a fight, a downed rival gets up and fights for you | Again and again, one at a time | Costs their attack that turn. Within 3 tiles, at half health, moves from your next turn, gone after the fight. | Necromancer | 79 |

## Stats

Starters at level 1, promoted classes at level 3 (average over every way in).

| Class | HP | Pow | Skl | Spd | Def | Res | Con | Mov |
|---|---|---|---|---|---|---|---|---|
| Blade | 19 | 5 | 5 | 6 | 1 | 0 | 8 | 5 |
| Crusher | 19 | 6 | 3 | 3 | 2 | 0 | 11 | 5 |
| Shield | 21 | 4 | 3 | 2 | 5 | 0 | 13 | 4 |
| Spear | 17 | 6 | 4 | 4 | 3 | 0 | 6 | 5 |
| Archer | 15 | 4 | 6 | 4 | 1 | 0 | 7 | 5 |
| Mage | 13 | 4 | 4 | 4 | 0 | 3 | 6 | 5 |
| Surgeon | 15 | 2 | 3 | 4 | 1 | 4 | 6 | 5 |
| Trapper | 15 | 3 | 4 | 6 | 1 | 1 | 6 | 6 |
| Enchanter | 14 | 3 | 3 | 4 | 1 | 3 | 5 | 5 |
| Hexer | 15 | 4 | 3 | 3 | 1 | 3 | 7 | 5 |
| Swordmaster | 24 | 8 | 10 | 11 | 3 | 2 | 9 | 6 |
| Assassin | 22 | 8 | 8 | 11 | 3 | 2 | 8 | 6 |
| Hero | 25 | 10 | 6 | 8 | 4 | 2 | 11 | 6 |
| Berserker | 25 | 12 | 5 | 7 | 3 | 2 | 13 | 6 |
| Warrior | 24 | 11 | 7 | 6 | 4 | 2 | 13 | 6 |
| General | 29 | 8 | 5 | 3 | 10 | 2 | 15 | 5 |
| Great Knight | 26 | 11 | 6 | 5 | 8 | 1 | 13 | 6 |
| Paladin | 25 | 9 | 6 | 7 | 8 | 2 | 11 | 7 |
| Wyvern Lord | 24 | 12 | 6 | 6 | 7 | 1 | 11 | 7 |
| Sniper | 20 | 10 | 11 | 6 | 3 | 2 | 8 | 6 |
| Ranger | 21 | 7 | 9 | 10 | 3 | 2 | 9 | 7 |
| Rogue | 20 | 6 | 7 | 12 | 3 | 3 | 7 | 6 |
| Sage | 19 | 9 | 5 | 7 | 2 | 7 | 7 | 6 |
| Druid | 21 | 9 | 6 | 6 | 3 | 7 | 8 | 6 |
| Mage Knight | 20 | 8 | 6 | 8 | 3 | 5 | 8 | 7 |
| Bishop | 22 | 5 | 5 | 6 | 4 | 9 | 7 | 6 |
| Valkyrie | 21 | 6 | 5 | 8 | 3 | 7 | 6 | 7 |
| Necromancer | 21 | 8 | 5 | 6 | 4 | 7 | 7 | 6 |

## Growths

Chance per level. Always three of the five, plus 1 health.

| Class | HP | Pow | Skl | Spd | Def | Res |
|---|---|---|---|---|---|---|
| Blade | 100 | 70 | 80 | 90 | 30 | 30 |
| Crusher | 100 | 100 | 50 | 50 | 60 | 40 |
| Shield | 100 | 70 | 40 | 30 | 100 | 60 |
| Spear | 100 | 80 | 60 | 60 | 70 | 30 |
| Archer | 100 | 80 | 90 | 60 | 40 | 30 |
| Mage | 100 | 100 | 50 | 60 | 10 | 80 |
| Surgeon | 100 | 60 | 50 | 60 | 30 | 100 |
| Trapper | 100 | 60 | 70 | 90 | 40 | 40 |
| Enchanter | 100 | 80 | 60 | 60 | 20 | 80 |
| Hexer | 100 | 90 | 50 | 40 | 40 | 80 |
| Swordmaster | 100 | 70 | 90 | 100 | 20 | 20 |
| Assassin | 100 | 70 | 80 | 100 | 30 | 20 |
| Hero | 100 | 80 | 70 | 70 | 50 | 30 |
| Berserker | 100 | 100 | 60 | 80 | 30 | 30 |
| Warrior | 100 | 100 | 60 | 50 | 60 | 30 |
| General | 100 | 80 | 40 | 20 | 100 | 60 |
| Great Knight | 100 | 90 | 40 | 50 | 90 | 30 |
| Paladin | 100 | 80 | 60 | 80 | 50 | 30 |
| Wyvern Lord | 100 | 90 | 50 | 60 | 80 | 20 |
| Sniper | 100 | 90 | 100 | 60 | 30 | 20 |
| Ranger | 100 | 80 | 80 | 80 | 30 | 30 |
| Rogue | 100 | 60 | 80 | 100 | 30 | 30 |
| Sage | 100 | 100 | 60 | 50 | 10 | 80 |
| Druid | 100 | 90 | 50 | 40 | 50 | 70 |
| Mage Knight | 100 | 90 | 60 | 80 | 30 | 40 |
| Bishop | 100 | 70 | 50 | 50 | 30 | 100 |
| Valkyrie | 100 | 70 | 50 | 80 | 20 | 80 |
| Necromancer | 100 | 90 | 50 | 40 | 40 | 80 |

## Gains

First pick at level 3, then as second pick at level 6.

| Class | HP (3) | Pow (3) | Skl (3) | Spd (3) | Def (3) | Res (3) | HP (6) | Pow (6) | Skl (6) | Spd (6) | Def (6) | Res (6) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Swordmaster | 3 | 2 | 3 | 3 | 1 | 1 | 5 | 3 | 4 | 5 | 2 | 1 |
| Assassin | 3 | 3 | 2 | 3 | 1 | 1 | 5 | 4 | 3 | 5 | 2 | 1 |
| Hero | 4 | 3 | 1 | 2 | 2 | 1 | 6 | 4 | 2 | 4 | 3 | 1 |
| Berserker | 4 | 4 | 1 | 3 | 0 | 1 | 6 | 5 | 2 | 5 | 1 | 1 |
| Warrior | 5 | 4 | 1 | 1 | 1 | 1 | 7 | 5 | 2 | 3 | 2 | 1 |
| General | 6 | 3 | 1 | 0 | 3 | 1 | 8 | 4 | 2 | 2 | 4 | 1 |
| Great Knight | 5 | 4 | 1 | 1 | 2 | 0 | 7 | 5 | 2 | 3 | 3 | 0 |
| Paladin | 4 | 2 | 1 | 3 | 2 | 1 | 6 | 3 | 2 | 5 | 3 | 1 |
| Wyvern Lord | 5 | 4 | 1 | 1 | 3 | 0 | 7 | 5 | 2 | 3 | 4 | 0 |
| Sniper | 3 | 4 | 3 | 1 | 1 | 1 | 5 | 5 | 4 | 3 | 2 | 1 |
| Ranger | 4 | 2 | 2 | 3 | 1 | 1 | 6 | 3 | 3 | 5 | 2 | 1 |
| Rogue | 3 | 2 | 2 | 4 | 1 | 1 | 5 | 3 | 3 | 6 | 2 | 1 |
| Sage | 3 | 4 | 1 | 2 | 1 | 2 | 5 | 5 | 2 | 4 | 2 | 2 |
| Druid | 5 | 3 | 1 | 1 | 2 | 2 | 7 | 4 | 2 | 3 | 3 | 2 |
| Mage Knight | 4 | 3 | 1 | 3 | 2 | 0 | 6 | 4 | 2 | 5 | 3 | 0 |
| Bishop | 5 | 2 | 1 | 1 | 2 | 3 | 7 | 3 | 2 | 3 | 3 | 3 |
| Valkyrie | 4 | 2 | 1 | 3 | 1 | 2 | 6 | 3 | 2 | 5 | 2 | 2 |
| Necromancer | 4 | 3 | 1 | 1 | 2 | 2 | 6 | 4 | 2 | 3 | 3 | 2 |

## Shared by the support Lord

Tyler decided that the support Lord shares their class power with teammates in the square around them, diagonals too. The rest is a proposal. What counts is where the teammate stands when the hit lands. "Beside" in a power still means the four tiles that touch. Until level 3 the Lord shares their trick. Legend powers are never shared. These work differently when shared, the rest work as written.

| Class | Shared |
|---|---|
| Surgeon | Anyone in the square can give up their attack to heal 5, with no staff |
| Assassin | One extra action a turn for the whole team |
| Wyvern Lord | A teammate flies on any move that ends in the square around the Lord |
| Sniper | The extra tile of range works with any weapon |
| Rogue | Each teammate gets their own one a fight |
| Necromancer | Each teammate gets their own one a fight, but only one risen rival stands at a time |

## Fixes to test

Proposals after the simulations. They are not in the rules above.

| Class | Fix |
|---|---|
| Valkyrie | Teammates beside them always hit 3 harder, with no action needed. As a legend, everyone on the sand. The current power adds nothing when the support Lord shares it |

## Depends on something undecided, or needs watching

| Class | Depends on | To watch |
|---|---|---|
| Trapper | traps and troubles in the final fight rules | - |
| Enchanter | traps and troubles in the final fight rules | - |
| Hexer | traps and troubles in the final fight rules | - |
| Assassin | a price that fits the encore, which is the same prize | Close to a free encore, but about average in the simulator |
| Berserker | - | Healing them makes them weaker, which should feel like a choice |
| Warrior | - | Adds only a little as a second class in the simulator |
| General | - | The legend only brings a weak class up to average in the simulator |
| Paladin | - | Adds only a little as a second class in the simulator |
| Sage | - | Doubles every curse and enchantment |
| Mage Knight | traps and troubles in the final fight rules | All three elements at once won about 91% in the simulator, so the legend carries two. That wins 78%, level with their other legends |
| Bishop | - | Overlaps with the Priest past |
| Necromancer | - | Not too strong in the simulator. Nor is sharing it with the support Lord |
