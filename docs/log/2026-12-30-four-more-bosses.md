# 2026-12-30: four more bosses and their stages

Piece 4b of [BUILD_PLAN.md](../BUILD_PLAN.md): B75 to B77, B78 with a stand-in for the champion, and the bosses of B73.

## What happened

- **The Beast Pit** in the Butcher's Yard, **the Twins** in the Hall of Mirrors, **the Favorite** on the Big Stage and **the Old Champion** in Memory Lane. The rules are in [BOSSES.md](../arena/BOSSES.md) and [BOSS_STAGES.md](../arena/BOSS_STAGES.md).
- **Every circuit ends with one of them.** Never the same twice in a run, and always the same three in a player's first run. The road map names them and their rule from the first day.
- **Every big fight was measured in the real game,** and all four bosses were too hard at first. See [BOSS_FIGHTS.md](../devtools/BOSS_FIGHTS.md).

- **Found by the review, fixed:** a Twin could get stuck for good on a mirror. And a Hero, a Show-Off weapon and the Bouquet still paid roar each time the same Twin went down.

## Good to know

- **For 5b:** `gChampion` in `old_champion.c` says who the Old Champion is. It isn't saved. Fill it from the record each time the game is switched on, before the road is dealt, or the last boss could change between two sittings. All zeros means there is none.
- **Anything that pays roar for a down** asks `Twins_DownPays` first.
- **Rivals who arrive later:** listen to the moment `more_rivals` and say that there are more, or the bout ends too early. `Bout_Spawn` brings one in, and `Floor_FreeNear` finds them a free tile.
- **A rival who acts twice:** `Rival_GoesAgain(steps)`. **One who has something to do on their own tile:** the moment `rival_stays`, because the game never performs a move to the same tile. **A rival who has something better to do than fight:** set `busy` in the moment that hands out errands.
- **A bout of fixed fighters** has nobody of a run in it, so `Is_OurPerson` says no for all of them.
- `game/tests/measure_bosses.py` plays any big fight with teams from the simulator. Run it again after any change to how rivals think, hit or stand.

## What is next

- The champion remembered from a real win (5b), with a name and the powers that are left out.
- Tyler's rows are in [QUESTIONS.md](../QUESTIONS.md) under 4b, and stand-in drawings in [ART.md](../ART.md).
