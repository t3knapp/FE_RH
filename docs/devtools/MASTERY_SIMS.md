# Weapon mastery

> Played with grazes. What changes now that hits can miss: [MISS_SIMS.md](MISS_SIMS.md).

2026-12-29. Would mastery make strong runs run away, and would anyone still pick a class with a new weapon? From `python3 mastery.py 400` in `devtools/fightsim`. **Mastery is Claude's suggestion.** On 2026-12-29 Tyler answered "Kk sounds good" when asked whether a new class's weapon should start with some practice already, read as a yes to that. These results are without it, see [Fixes tried](#fixes-tried).

**The rule tested:** after 3 fights with a kind of weapon, +2 damage with it. After 6, a perk too: swords +10 critical chance, lances +5 damage when hitting back, axes shove the rival one tile after the exchange (or unbalance them against something solid), bows ignore up to 3 defense. The sizes of the perks are guesses. Magic gets the +2 but has no perk yet.

## Results

| | Runs finished | Against no mastery | Teammates lost |
|---|---|---|---|
| No mastery | 43% | | 2.6 |
| +2 only | 49% | +6 ±6 | 2.3 |
| **+2 and perks** | **52%** | **+9 ±6** | 2.3 |
| Same, and recruits arrive with the first step | 52% | +9 ±6 | 2.2 |

**It helps, and it does not make teams that are ahead run away.** Mastery starts to matter in fight 4, so runs are split by whether anybody had died before it:

| | Without | With mastery | Gain |
|---|---|---|---|
| Nobody dead yet (191 runs) | 54% | 60% | +6 ±9 |
| Somebody dead (150 runs) | 46% | 62% | +16 ±10 |

If anything the teams behind gain more, but that gap (10 ±13) is inside its margin. A small snowball can't be ruled out, a big one can.

**People still pick a class with a new weapon, but mostly for its power, not the weapon.**

| | No mastery | Mastery |
|---|---|---|
| Everyone takes a first class with a new weapon if there is one | 45% | 55% |
| Everyone takes one without | 50% | 57% |
| The gap | 5 | 2 |
| Fighters who left their first weapon by fight 9, any class | 24% | 16% |
| What being allowed to change weapon adds, in runs finished | +4 ±5 | 0 (52% either way) |

- **Mastery doesn't punish the choice of class,** because a Hero can go on using a sword. Both gaps are inside the margin.
- **It does make the new weapon itself close to worthless.** A weapon one tier better no longer tempts anyone with a practiced arm, two tiers better still does.
- **So a new class should feel new through its power,** or the new weapon should start with some practice.

## The four perks

Fights 6 and 9 on their own, 200 of each, by teams where three of four hold the weapon. Points of fights won with the noble alive:

| Weapon | Without | +2 adds | The perk adds | Both |
|---|---|---|---|---|
| Swords, +10 critical | 76% | +12 ±5 | +4 ±4 | **+15 ±5** |
| Bows, ignore 3 defense | 74% | +6 ±5 | +10 ±4 | **+15 ±5** |
| Axes, shove | 78% | +2 ±4 | +5 ±4 | +7 ±5 |
| Lances, +5 hitting back | 81% | +4 ±4 | +1 ±3 | **+4 ±4** |

- **The lance perk does almost nothing,** and lances gain the least. The bow perk may be a little too good.
- All four save teammates, 0.17 to 0.34 a fight.
- Each row has its own team and its own rivals, evened out to about the same start, and is compared with itself without mastery. The gap from swords or bows to lances is larger than the margins. Smaller gaps aren't.

## Fixes tried

2026-12-30. Tyler said "Yeah go ahead and sim" to a new lance perk, and to a new class's weapon starting with 3 fights of practice. **These fights use grazes.** Tyler decided the same day that attacks can miss, so expect the totals to move.

**Lances: hit the rival right behind your target too, for a full plain hit.** Same method as the perk table above, with 300 of each fight:

| Lance perk | Won | The perk adds | With the +2 |
|---|---|---|---|
| None | 84% | | +5 ±4 |
| +5 when hitting back (now) | 84% | 0 ±3 | +6 ±4 |
| Rival behind takes half | 88% | +4 ±3 | +10 ±4 |
| Strike an attacker first, once a turn | 89% | +5 ±3 | +10 ±3 |
| **Rival behind takes it all** | **91%** | **+7 ±3** | **+12 ±4** |

That puts lances with swords and bows (+15), ahead of axes (+7). It's never a graze or a critical. A legendary Great Knight already does this, so the perk is worth nothing to them. The strike first perk may look a little too good, because the computer's rivals don't see it coming.

**A new class's weapon: 2 fights of practice, not 3.** 400 whole runs each, the same ones as above:

| Practice in the new weapon | Of fighters with a choice, use it in fight 9 | Runs finished | Against none |
|---|---|---|---|
| None | 26% | 52% | |
| **2 fights** | **53%** | 53% | +1 ±5 |
| 3 fights | 74% | 57% | +4 ±6 |

- **With 3, nearly everybody drops their old weapon at once:** 83% in fight 3, because the new one starts ahead of the one they have used twice.
- **With 2 it's a real choice,** about half and half, and it doesn't make runs easier.
- Switching is judged by damage over the next three fights, so a person who likes a weapon will do otherwise.

## Steel as the floor

Everyone starts with steel, and nothing weaker exists. Rivals had to be retuned, by less than expected, because the older stand-in gear reached steel by fight 6 anyway:

| Fight | 1 | 2 | **3** | 4 | 5 | **6** | 7 | 8 | **9** |
|---|---|---|---|---|---|---|---|---|---|
| Before | 0.57 | 0.81 | **1.36** | 1.1 | 1.36 | **1.6** | 1.31 | 1.27 | **1.53** |
| With steel | 0.62 | 0.76 | **1.42** | 1.17 | 1.48 | **1.67** | 1.4 | 1.29 | **1.58** |

That is 4% tougher on average, from 6% weaker to 9% tougher. `runs.py`, the Chants and the Past Lives still use the older gear, so don't compare totals across pages.

## How it was tested

- **Control:** the same 400 runs in every row, with the same starting people, rivals and offers of weapons, and no mastery. Only the rule named differs. What happens after that follows from it.
- **Ahead or behind** is read from the run without mastery, so mastery has no say in which group a run is in.
- **Weapons** follow [REWARDS.md](../arena/REWARDS.md): a pack after half of wins, one of three to keep, better tiers later, three fights before a good weapon breaks. Nobody plans further than three fights ahead when choosing one.
- **The computer** plays each turn through the rivals' reply and spends roar only when that looks better.
- **What balanced means here:** rivals are tuned so that a typical team wins about 95% of ordinary fights and 80% of the big ones without mastery. Mastery on top makes the game easier, so it needs tougher rivals. It is healthy if the gain is similar for teams ahead and behind.
- **Margins** are 95%. With 400 runs they are about 6 points, 9 to 10 for the halves.
- **What it can't show:** changing weapons during a fight, which would make a second weapon worth more. Killer and trick weapons, charms, the shop, Past Lives, and a person building a team on purpose. Shields and Spears always gain a weapon with their first class, so for them there was no choice to compare. Shoving is out of version 1, so axes got another perk in [MISS_SIMS.md](MISS_SIMS.md#the-perks).
