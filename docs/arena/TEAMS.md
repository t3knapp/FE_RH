# Who you fight

Tyler, 2026-12-28: "For variety we can develop some enemy team architypes as well as random teams to make it feel fresh ( long range fighters, big armor, mobility focused, all crit etc)"

How these teams fight here doesn't depend on shoving, which is undecided. The fight rules are in [LOW_BLOWS.md](LOW_BLOWS.md). In version 1 the trickster teams are plain casters, as [BUILD_PLAN.md](../BUILD_PLAN.md) says. What was built, with its numbers, is under [As built](#as-built).

## Team types

Each one asks a different question, and has an answer you could work out before the fight.

| Team | Who | The question it asks | A good answer |
|---|---|---|---|
| **Long Reach** | Three archers and mages, one guard | Can you cross open sand? | Speed, pillars, split up |
| **Iron Wall** | Three heavies and a healer | Can you hurt armor? | Magic, armor-breakers, hazards. They're slow |
| **The Pack** | Four fast blades and riders | Can you protect your weakest? | Backs to a wall, one tough fighter |
| **The Killers** | All critical hits, thin health | Do you dare let them attack? | Strike first, from range |
| **The Coven** | Hexers who drain and weaken | Can you finish quickly? | High resistance, rush the healer |
| **Netters** | Pin one of yours, then all pile on | Can everyone stand alone? | Stay close, free the pinned |
| **The Menagerie** | One handler, three beasts | Whom do you go for? | Down the handler and the beasts turn on everyone |
| **The Two Captains** | Two strong captains, nobody else | Can you focus? | Down one and the other goes wild: hits harder, guards less |
| **The Giant** | One huge fighter with several health bars | Can you last? | Hazards, pinning, taking turns |
| **The Mirror** | The same classes as your team, one level up | What is *your* weakness? | You tell me |

**They have bad days too.** Long Reach on the Shifting Walls is easy. The Pack on the Crossing is stuck. The map shows both arena and team, so spotting a good match is a skill, and a bad match pays better.

## Keeping a team type fresh

A type is a recipe, not a fixed list. For each fight the game builds one:

1. **Two or three signature fighters** from the type's pool
2. **One or two fillers** who cover its weakness or don't
3. **A captain** with a name and one epithet you can read
4. **From the second circuit, one trait:** *veterans*, *well fed* (more health), *showmen* (the crowd likes them: your roar starts 1 lower), *desperate* (stronger under half health), or *hired help* (one fighter from another type)

So the second Long Reach you meet could have a healer, a captain who never misses, and fire arrows.

## Scratch teams

About **one fight in three** is a random team: four or five fighters thrown together. Fair, by rules:

- They are built to a points budget for that circuit, so random never means impossible.
- Always one who fights up close and at most two who fight from range.
- One is a wild card: a class two circuits early, or someone holding a trick weapon.
- They pay normal coins but leave the most interesting weapons on the sand.

## As built

Version 1 has all ten types and the scratch teams. The numbers are proposals, and most are in `game/tables/teams.toml`.

| Team | What it does in the game |
|---|---|
| **The Coven** | Casters and at most one healer. From the second circuit their captain's magic drains health. They have 88% of the usual strength, because few people resist magic |
| **Netters** | From the second circuit their captain throws a net. 88% of the usual strength too |
| **The Menagerie** | One handler and three beasts. When the handler falls, the beasts are loose: they attack whoever is nearest, each other too, and the crowd likes it |
| **The Two Captains** | Each has 94% of a usual captain's strength, for they have nobody else. When one falls, the other does 4 more damage and takes 3 more |
| **The Giant** | Three health bars, each 85% of a usual captain's health. One blow never goes through to the next bar. Two keepers at 80% strength |
| **The Mirror** | The classes of your own team, with the strength that is usual for the bout |

| Trait | What it does |
|---|---|
| **Veterans** | 8% more of everything |
| **Well fed** | 20% more health |
| **Showmen** | Your roar starts 1 lower |
| **Desperate** | +3 damage from anyone under half health |
| **Hired help** | One of them comes from another type |

- **A captain has a name and an epithet:** the Ox, Giantslayer, the Ghost or the Wall. Each does for them what it does for your people. No name comes twice in a run, unless you spared them.
- **"Down their captain" never comes with** the Giant, the Two Captains or the Menagerie. It would skip what is special about them.
- **A scratch team costs what any team costs** at that bout. With four people, each has a little less health. The wild card holds a trick weapon in the first two circuits, or has a class that others only get later.
- **Old faces:** every third circuit has one scratch team with two gladiators exactly as strong as in the second bout of the run.
- Schools have no favorite types yet.

### Can everyone beat them?

- **How it was tested:** a computer player with four plain people, or three in the first circuit, played each type on the Colonnade: 4 to 8 bouts each at the second, fifth and eighth bout. The people had no pasts, powers, charms or special weapons. Their numbers were raised until some of the bouts against the four older types were won.
- **What was compared:** the seven new types with the four older ones, by bouts won and by the health the rivals had left.
- **What came of it:** at first the Coven, the Netters and the Two Captains were never beaten, and the Giant always was. Their numbers were changed, twice. In the last rounds every one of those four was beaten at each of the three bouts, about as often as the older types. The numbers in the game now lie between the last two rounds, and were not played again.
- **Blind spots:** few bouts each, so a difference under about a third says little. The player is a simple one, there was only one arena, and no trait was left out. The Mirror mirrors the plain team, so a real team with strong classes meets something else.
- **What would count as balanced:** no type that is won against half as often as the average, or never.
- **To play it again:** `game/tests/bland_team.py`.

## Schools and types

Rival schools have favorite types. The big fights no longer belong to a school with a twist of its own. They have bosses instead, in [BOSSES.md](BOSSES.md).

| School | Favors |
|---|---|
| **Varr** | Iron Wall, the Giant |
| **Oline** | Long Reach, Netters |
| **Sable** | The Coven, the Killers |
| **Imperial** | The Mirror, the Two Captains |

## Champions

A returning champion from your own past leads a team built around their class: a Swordmaster brings Killers, a General an Iron Wall. See [PROGRESSION.md](PROGRESSION.md).

## Rules

- No team type twice in one circuit, on any road.
- The first fight of a run is never danger 3, the Killers, or the Giant.
- Every type must be beatable by any four people without a special item. Test this by playing each with a bland team.
- Captains keep a low critical chance, except in the Killers. One critical from a captain takes about half a legend's health.
