# Training, skills and class goals

The detail behind [GROWTH.md](GROWTH.md). Tyler liked the direction on 2026-12-23; the tables below are Claude's first proposal and every number is a starting value.

## Points

- Each lull, every unit gets one free training focus. A **strength** gives 3 points, a normal subject 2, a **weakness** 1.
- **Tutoring** (1 hour) doubles one unit's gain that lull.
- Fighting through a chapter with a weapon gives 1 point in it.
- A unit who joins late brings one unspent focus for each lull they missed.

| Rank | Points |
|---|---|
| E | 0 |
| D | 3 |
| C | 8 |
| B | 14 |
| A | 21 |

Over seven lulls, a strong subject you started at D and keep fighting with reaches A after five, with two lulls left for something else. Two subjects can both reach C or B. Nobody gets everything.

## The nine subjects

Reaching a rank teaches the skill beside it. A unit equips up to three.

| Subject | D | C | B | A |
|---|---|---|---|---|
| **Sword** | Patience: +10 avoid when attacked | Darting Stance: +6 speed when attacked | Axe Breaker: +20 hit and avoid against axes | Vantage: strike first below half health |
| **Lance** | Strong Riposte: +3 damage when attacked | Steady Stance: +6 defense when attacked | Sword Breaker: +20 hit and avoid against swords | Quick Riposte: always strike twice when attacked above half health |
| **Axe** | HP Bonus: +5 health | Lance Breaker: +20 hit and avoid against lances | Fierce Stance: +6 attack when attacked | Axe Faire: +5 attack with axes |
| **Bow** | Uncanny Blow: +30 hit when attacking | Bow Range +1 | Bow Faire: +5 attack with bows | Deadeye: chance to put the target to sleep |
| **Magic** | Magic Bonus: +2 magic | Warding Stance: +6 resistance when attacked | Magic Range +1 | Magic Faire: +5 attack with magic |
| **Staves** | Imbue: heal by your magic each turn | Camaraderie: heal 10% a turn near allies | Drive Defense: allies within 2 tiles +4 defense | Power Staff: chance to act again after healing |
| **Armor** | Push Defense: +5 defense at full health | Obstruct: enemies cannot slip past you | Renewal: heal 30% each turn | Pavise: chance to block a physical hit |
| **Riding** | Avoid: +10 avoid | Canto: move again after fighting | Move Bonus: +2 move | Galeforce: chance to act again after a kill |
| **Siegecraft** | *Patch walls in battle* | *Fire ballistae* | *Patches restore twice as much* | - |

Siegecraft gives abilities, not skills to equip, so it never competes for the three slots. All the equippable skills exist in C-SkillSys. The siegecraft abilities are ours to build.

**Siegecraft replaces the special Mason and Sapper classes.** Anyone can learn to mend a wall or crew a ballista if you invest in them, so losing Odo or Wren hurts without closing a door.

## Class goals

A unit can change class at **level 8** (about chapter 4) once they meet the training. All are original Sacred Stones classes. The class skill is always on and does not use a slot.

| Goal | Training needed | Class skill | Best at |
|---|---|---|---|
| **General** | Lance C, Armor C | Guard Bearing: halves the first hit each enemy turn | Main gate |
| **Great Knight** | Lance C, Riding C | Barricade: after the first hit in a fight, damage is halved | Whichever gap opens next |
| **Swordmaster** | Sword B | Vigilance: +20 avoid | West breach |
| **Hero** | Sword C, Axe C | Last Word: if an enemy doubles you, you double back | Any single gap |
| **Warrior** | Axe C, Bow D | Lifetaker: heal after a kill on your turn | West breach, wyverns |
| **Sniper** | Bow B | High Ground: +2 range on a fort tile, which towers would be | Towers |
| **Ranger** | Bow C, Riding C | Opportunist: +4 damage if the foe cannot strike back | Water gate, chapter 5 |
| **Sage** | Magic B, Staves D | High Ground, as above | Towers, behind the east wall |
| **Bishop** | Staves C, Magic D | Amaterasu: allies within 2 tiles heal 20% each turn | Behind any line |
| **Valkyrie** | Staves C, Riding C | Staff Savant: +1 staff range | Reaching the hurt |
| **Assassin** | Sword C, Bow D | Lethality: chance to kill outright | Captains |
| **Falcon Knight** | Lance C, Riding C, already a flier | Winged Shield: no weakness to bows | Water gate, loot |
| **Great Lord** | Sword C, Riding D, Tamsin only | Inspiration: allies within 2 tiles deal 2 more and take 2 less | Beside whoever holds |

**Left out for now:** Paladin, Rogue, Berserker, Mage Knight, Wyvern classes, Druid, Summoner. More choices is not always more fun, and each is easy to add back.

## Who reaches what

The lull after which each unit first meets the training, with no tutoring, from a small calculation over every way to spend the lulls. Level 8 still applies, so anything before 4 waits for the level. "-" means out of reach without tutoring.

| Unit | Natural goals | A stretch | Out of reach |
|---|---|---|---|
| Tamsin | Great Lord 2, Swordmaster 3 | Great Knight 7 | General |
| Harrod | General 3 | Bishop 7 | Great Knight |
| Joss | Great Knight 3 | Swordmaster 5, Ranger 6 | General |
| Odo | Warrior 4 | General 7 | Swordmaster |
| Wren | Sniper 3, Warrior 4 | Ranger 5 | General |
| Pell | Bishop 2 | Sage 5, Valkyrie 5 | General |
| Bram | Warrior 2 | Sniper 5, Hero 5 | General |
| Kesh | Swordmaster 3, Assassin 3 | Hero 4 | General |
| Lio | Assassin 3, Swordmaster 4 | Sniper 5 | General |
| Ilse | Bishop 4, Sage 5 | - | General |
| Sefa | Falcon Knight 4 | Great Knight 4 | General |
| Dorran | Hero 5, Swordmaster 5 | General 7 | Sage |
| Vikt | Warrior 6 | Hero 6 | General |

**What this shows:** most units have a natural goal ready around chapter 4 and a stretch goal that costs most of the campaign. General is hard for anyone but Harrod. If he dies, Dorran and Odo are the only other routes, so that feels like a real loss. Tutoring brings more within reach.

## Two trade-offs to notice

- **Class or skills?** Bram can be a Warrior early by dipping into bows, or skip it to reach Axe A sooner.
- **Future or tomorrow?** Training armor for a General in chapter 4 is no help against climbers in chapter 2.

## Checked and unchecked

- **Checked:** in the original game, whether a unit can use a weapon depends on their own rank, not on their class (`CanUnitUseWeapon` in `src/bmitem.c`). So any unit can be trained in any weapon.
- **Not checked:** a class may have no battle animation for a weapon it never used, such as a Knight with a bow. We may need to fall back to the small map animation.
- **Not checked:** how these skills feel together. *Obstruct*, *Renewal* and *Guard Bearing* on one General could be too strong.
