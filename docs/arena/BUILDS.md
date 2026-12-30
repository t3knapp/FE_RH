# Builds, custom weapons and charms

> **Older draft, kept for its ideas.** The weapons and charms that made it into gear packs are in [PACKS.md](PACKS.md), and the other charms are in [CHARMS.md](CHARMS.md). Those two win where they differ from this. Tempering is gone, because the game has no room for its items ([REWARDS.md](REWARDS.md)). Push and Pull wait for Tyler's choice on shoving. The Sellsword and Netter classes no longer exist.

Tyler, 2026-12-28: "The builds are gonna require custom items and some new mechanics I think."

Yes, and the game can take it. The trick is to add **a few new mechanics and use each one everywhere**, not one special rule per item.

## Six keywords

Everything new in combat is one of these. Learn six words and you can read every item, class skill and epithet.

| Keyword | What it does | How hard to make |
|---|---|---|
| **Push** | Moves the target one tile away | Medium. Same code as the shove command |
| **Pull** | Moves the target one tile closer | Medium. Push, backwards |
| **Swap** | Trade places | Medium |
| **Pin** | The target cannot move next turn | Easy to medium. The game already has timed conditions such as sleep |
| **Burn** | 3 damage at the start of the next two turns | Easy to medium. Close to the game's poison |
| **Showy** | +1 roar when it downs someone | Easy, once the roar exists |

## Trick weapons

They are uncommon and cost the same as plain steel, but break sooner and hit softer. You buy the trick.

| Weapon | Type | Keyword |
|---|---|---|
| Boss Shield | Lance | Push |
| Maul | Axe | Push two, but you strike second |
| Harpoon | Lance, two tiles | Pull |
| Chain Hook | Axe, two tiles | Pull |
| Weighted Net | Lance, two tiles | Pin, almost no damage |
| Trident | Lance | Hits harder against anyone pinned |
| Torch | Axe | Burn |
| Fire Arrows | Bow | Burn |
| Feint Blade | Sword | Swap after a hit |
| Peacock Sword | Sword | Showy |
| Gale | Magic | Push |
| Undertow | Dark magic | Pull |

## Tempering

Once a circuit the smith can temper one plain iron or steel weapon for 10 coins. **Weighted** adds Push, **Hooked** adds Pull. So a build doesn't have to wait for luck.

The game stores only two things about each weapon: which kind it is, and its uses left. It can't remember "this sword, but better". The way around it is to make each tempered weapon its own kind and swap one for the other. Sixteen extra kinds cover swords, lances, axes and bows in iron and steel.

## Charms

One per fighter, never for sale. They come from patrons, returning champions and the big bouts. Each changes how someone plays instead of adding a number. A run shows you about five.

| Charm | Effect |
|---|---|
| Lead Sandals | Counts as four heavier for shoving and being shoved |
| Butcher's Hook | Can **pull** an enemy two tiles away one tile closer |
| Ember Ring | Fire heals you instead |
| Cracked Mirror | The first hit you take each bout also hurts the attacker |
| Beggar's Bowl | Weapons on their last three uses hit for +5 |
| Long Tether | Trade places with an ally within three tiles instead of moving |
| Red Ribbon | Your criticals give +2 roar, not +1. You cannot counterattack |
| Broken Chain | +1 to every stat for each captain you have spared this run, up to 3 |

## Builds that click

The fun is finding a combination that feels unfair. Classes, epithets, charms, weapons and arenas should keep producing them. Some I'm aiming for:

| Build | Pieces | What it does |
|---|---|---|
| **The Bull** (only if shoving comes in) | Crusher, the old Ox, Lead Sandals | Shoves nearly anyone two tiles. In the Well, that is a win a turn |
| **The Fisher** | Netter, Butcher's Hook | Pulls people off their platform and pins them in the fire lane |
| **The Salamander** | Shield, Ember Ring, the Wall | Stands in the fire and dares them |
| **The Scrapper** | Sellsword, the Scavenger, Beggar's Bowl | Buys nothing all run. Fights with whatever just fell |
| **The Darling** | Swordmaster, Red Ribbon, a showpiece | A roar engine that keeps everyone else alive, and dies if looked at |
| **The Last One** | Berserker, the Undying | At their best on 1 health |
| **The Merciful** | Anyone, Broken Chain | Spare captains early and grow one monster |

**If shoving is dropped:** the Bull goes, and the Fisher becomes a pin-and-burn build. Push and Pull could stay on a few weapons. The Salamander, Scrapper, Darling, Last One and Merciful don't need it.

**Three rules for keeping it good**

1. Every piece is useful alone. A combination is a bonus, not a requirement.
2. You see half the pieces of any build in a run, so you follow what you find instead of a guide.
3. Every build has an arena or a school that is bad for it. The Bull is useless in an arena with nothing to be pushed into.

## Can the game take it?

Read from the game's source, and from what the siege prototype already did.

| What | Verdict |
|---|---|
| New weapons and items with new numbers, names and pictures | **Easy.** The game knows 206 kinds and there is room for 255. We can also reuse ones we don't need. This plan adds about 40 |
| Charms and epithets that change damage, hit, avoid, criticals | **Easy.** The prototype's skills already do this |
| Things that happen on a turn or when someone falls | **Medium** |
| Moving people: Push, Pull, Swap | **Medium.** Not built before by us. The rules are simple, showing it nicely takes work |
| Enemies who use and avoid hazards well | **Hard.** The one real unknown, so it gets tested first |
| New battle animations | **Not planned.** Trick weapons borrow the look of existing ones |
