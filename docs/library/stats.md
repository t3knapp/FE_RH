# How stats and fights work

What Sacred Stones does today, from the game's own code. The formulas come from the public decompilation, which builds a byte-for-byte copy of Tyler's version of the game. Fractions round down.

## What each stat does

| Stat | What it does |
|---|---|
| HP | Player units stop at 60, enemies at 120 |
| Pow | Damage, for weapons and magic alike. Also healing, and the reach of long-range staves |
| Skl | Hit chance (2 per point) and crit chance (1 per 2 points) |
| Spd | Avoid (2 per point), and attacking twice |
| Lck | Avoid (1 per point), hit (1 per 2 points), and lowers enemy crit (1 per point) |
| Def | Cuts damage from weapons |
| Res | Cuts damage from magic, and chance of being hit by status staves |
| Con | Offsets heavy weapons, and decides who can carry whom. Doesn't grow |
| Mov | Tiles per turn. Doesn't grow |

A unit's starting stats are its character's numbers plus its class's numbers. Luck comes from the character alone.

## The attack

| Number | Formula |
|---|---|
| Attack speed | Spd - (weapon weight - Con, if that is above 0). Never below 0 |
| Attack | Pow + weapon might, with triangle and effective bonuses added to the might |
| Damage | Attack - (Def or Res) - terrain. Most possible is 127 |
| Hit | weapon hit + Skl x 2 + Lck / 2, plus or minus 15 for the triangle, +5 at rank S |
| Avoid | attack speed x 2 + Lck + terrain |
| Crit | weapon crit + Skl / 2, +15 for some classes, +5 at rank S |
| Crit avoid | Lck |
| Attack twice | attack speed at least 4 higher than the target's |

- **The shown hit chance is not the real one.** The game averages two random numbers, so chances above 50 hit more often than shown and chances below 50 hit less often. Crits and class skills use one number and are exact.
- **A crit deals 3 times the damage.**
- **Order:** attacker, defender if in range, then whoever is fast enough attacks again. Brave weapons strike twice each time their user initiates or answers.

## Weapon triangle

Sword beats axe, axe beats lance, lance beats sword. Anima beats light, light beats dark, dark beats anima. The winner gets +15 hit and +1 damage, and the loser gets the opposite. Bows have no triangle.

Reaver weapons flip the triangle and double it. If both sides carry one, it goes back to normal.

**Effective weapons** multiply their might (with the triangle bonus) by 3. For Audhulma, Vidofnir, Garm, Nidhogg, Excalibur, Ivaldi, Sieglinde and Siegmund it is 2. The Fili Shield removes a flier's weakness, and the Hoplon Guard blocks crits.

## Special weapon effects

| Effect | Rule |
|---|---|
| Poison | 1 to 3 damage a turn |
| Drain (Nosferatu, Runesword) | Heals the user for the damage dealt |
| Eclipse | Halves the target's HP. Can't crit or attack twice |
| Devil Axe | (31 - Lck)% chance to hurt the user instead |
| Stone | Petrifies the target |
| Luna, Wretched Air | Ignore the target's defense |
| Light Brand, Wind Sword | Magic at 2 tiles, normal up close. The magic hit uses half the user's Pow and can't crit |
| Runesword | Always magic, with the same half Pow and no crit |
| Bolting, Purge, Eclipse, Shadowshot, ballistae | Can't be countered |

Magic and weapons that can't be countered lose a use even on a miss. Other weapons only lose one on a hit.

## Class skills

| Skill | Who | Rule |
|---|---|---|
| Sure Shot | Sniper | (level)% chance to hit for certain |
| Pierce | Wyvern Knight | (level)% chance to ignore defense |
| Great Shield | General | Chance to take no damage. The chance is the **attacker's** level, not the General's |
| Silencer | Assassin | Half of crits kill outright, a quarter against bosses. Some units are immune |
| Slayer | Bishop | Triple might against monsters |
| +15 crit | Swordmaster, Berserker, and the "super" Journeyman and Recruit | Always on |
| Canto | All mounted and flying classes | Uses leftover movement after acting |
| Steal | Thief, Rogue | Needs Spd at least equal to the target's. Not weapons |
| Pick | Rogue | Opens locks with no lockpick |
| Summon | Summoner, Necromancer | Makes one Phantom at a time |
| Dance | Dancer | Lets an ally act again |
| Triangle attack | Vanessa, Tana and Syrene | Two of them beside the target gives a sure crit |

Which skills are cheap to hand out: Canto, Steal, Dance, +15 crit, Silencer, ballista use and lockpicks are switches on the class, so any class can have them. Sure Shot, Pierce, Great Shield, Slayer and Pick are written into the code for those exact classes. Summon is a switch, but the character must also be on a short list.

A Phantom always carries an axe. It is an Iron Axe up to summoner level 5. Above that it can be a Devil Axe (6%), from level 11 a Killer Axe (20%), and from level 16 a Tomahawk (11%).

## Staves, healing and status

| Item | Heals |
|---|---|
| Heal, Physic, Fortify | 10 + Pow |
| Mend | 20 + Pow |
| Recover, Elixir | Everything (80) |
| Vulnerary | 10 |

- Physic, Fortify, Rescue and the status staves reach Pow / 2 tiles, and never less than 5.
- Status staff hit chance: (user's Pow - target's Res) x 5 + 30 + Skl - 2 x distance.
- Sleep, Silence, Berserk and Petrify last 5 turns. Physical attacks on a petrified unit always hit and get +30 crit.
- Barrier and Pure Water give +7 Res, fading by 1 a turn.
- The code can also give +10 to attack, defense, crit or avoid as a status. Only four unused dancer rings (items 125 to 128) do it.

## Carrying units

A foot unit can carry anyone with Con below its own. A mounted unit can carry up to 25 - Con for men and 20 - Con for women. Carrying someone halves Skl and Spd.

## Growing

- 100 experience is a level. Level 20 is the most, or 10 for trainees.
- On level-up each stat has its growth rate as a percent chance to rise by 1. A growth over 100 gives 1 for sure and the rest as a chance.
- **Player units use their character's growths, not their class's.** Changing class never changes how a player unit grows in this game. Generic enemies use the class's growths.
- Metis's Tome adds 5 to all growths, once.
- Caps come from the class. Luck always caps at 30 and movement at 15.

**Promoting** needs level 10 and the right item. It adds the new class's gains, sets the level to 1, and adds the new class's weapon experience. Ross, Ewan and Amelia promote on their own at level 10 for their first step. That is tied to the three characters, not to the trainee classes.

**Experience from a fight** is (31 + target level - own level) / class power, where promoted units count as 20 levels higher. A kill adds 20 plus a bonus for the level gap, +20 for thieves and +40 for bosses. A fight with no damage dealt gives 1. Dancing gives 20. A staff gives 10 + (cost per use / 20), halved once promoted.

**Weapon ranks** go up with use.

| Rank | E | D | C | B | A | S |
|---|---|---|---|---|---|---|
| Points | 1 | 31 | 71 | 121 | 181 | 251 |

Unpromoted classes stop at A and trainees at C. Each unit can have one S.

## How enemies get their stats

- A generic enemy is its class's base stats, plus about growth x (level - 1), varied by roughly an eighth either way.
- Promoted generics get 9 extra levels of growth on top, or 19 on Hard.
- The chapter then adjusts the levels. On Hard, enemies gain 1 to 4 extra levels of growth, more in later chapters. On Normal, generic enemies are built 2 levels lower than the map data says, and on Easy 4 lower. The prologue and chapter 1 have no such cut, and chapter 5x cuts 2 on Easy only.
- Bosses use fixed numbers, listed in [enemies.md](enemies.md). On Hard they also get the extra levels.

## Supports

Bonuses apply within 3 tiles. Add both partners' rows, multiply by the support level (C 1, B 2, A 3), then halve.

| Affinity | Attack | Defense | Hit | Avoid | Crit | Crit avoid |
|---|---|---|---|---|---|---|
| Fire | 1 | 0 | 5 | 5 | 5 | 0 |
| Thunder | 0 | 1 | 0 | 5 | 5 | 5 |
| Wind | 1 | 0 | 5 | 0 | 5 | 5 |
| Ice | 0 | 1 | 5 | 5 | 0 | 5 |
| Dark | 0 | 0 | 5 | 5 | 5 | 5 |
| Light | 1 | 1 | 5 | 0 | 5 | 0 |
| Anima | 1 | 1 | 0 | 5 | 0 | 5 |

## Limits in the save file

| Thing | Largest a saved unit can hold |
|---|---|
| Class number | 127, and all 127 are taken |
| Item number | 255, and 0 to 205 are taken |
| Uses left on an item | 63 |
| HP | 63 |
| Pow, Skl, Spd, Def, Res, Lck | 31 |
| Level | 31 |

An item stores only its number and its uses. Anything else about it, such as an upgrade, needs its own item number.
