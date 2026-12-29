# Progress

<!-- Read at the start of every session. Update at the end of every session or milestone. Newest entry on top. -->

## Current state

- **Done:** a draft of the whole game, opening with the order of steps (`docs/DESIGN.md`). The Warlord is finished
- **In progress:** design session. The class system has its own thread. Fixes to the simulator are in the Dev tools thread. No code until `docs/DESIGN.md` is approved
- **Next:** Tyler on shops and coins. Then settle the fight rules. Beast claws at level 6 wait for the item packs. The crowd house waits for those. Item packs are paused (`docs/arena/REWARDS.md`)
- **Blocked:** -

## Log

<!-- YYYY-MM-DD - what happened, what's next -->

2026-12-29 - Six nicknames in `docs/arena/TEAM.md` changed to fit the current fight rules: the Ox, Ghost, Reaper, Executioner, Kind and Closer. All twelve are still proposals. Next: Tyler on which to keep.

2026-12-29 - Legends are rare (Tyler). Working rule: level 9 and two epithets. Next: check in play or the simulator that this gives one or two a run.

2026-12-29 - Tyler played Bad Blood, the combined fight rules with poison, and shelved poison. Built Low Blows (`docs/arena/LOW_BLOWS.md`), the same fight without it and with fairer teams. Tyler: "Demo is fine." Next: whether off balance matters, and a Lord on the player's side in the next demo.

2026-12-29 - Brought `docs/arena/TEAM.md` and `GROWTH.md` in line with the new classes: levels and class picks, no marks. Still on the older draft: the unlock list in `PROGRESSION.md`, builds in `BUILDS.md` that use the Netter and Sellsword, and the training step in `RUN.md` and `PATH.md`.

2026-12-29 - Put the simulator's fixes in the classes as working numbers: Blade and Spear stronger, Hexer and Enchanter do a trick or attack, small gains for Warrior, General and Paladin, and a limit on the Mage Knight's legend. The Valkyrie then got a simpler power that also works for the support Lord. The Mage Knight's element now comes only with the first hit each turn. Next: Tyler on the working numbers.

2026-12-29 - Retuned Bishop, Valkyrie, Sage and Ranger so no class is a useless pick on the support Lord, who shares their class power with the square around them. Next: simulate them, Necromancer first.

2026-12-29 - Tyler settled the level 6 pick (a class turned down at level 3) and wants a visible change at every pick. Listed the art that takes in `docs/arena/classes/looks.md`. Nothing drawn. Next: Tyler on how far the champion look goes, and the simulation results.

2026-12-29 - Drafted 28 arena classes with stats, powers and promotion paths (`docs/arena/classes/`). The simulator thread is testing them. Next: Tyler on the level 6 pick, then tweak the paths.

2026-12-28 - Tyler shelved The Long Siege and pitched a gladiator arena roguelike. Drafted the whole design on paper. Checked arena layouts, class pacing and the coin budget with throwaway scripts. Next: Tyler's reactions.

2026-12-28 - Tyler wants shorter runs, teams of 3 or 4, small arenas and custom items. Second draft: nine bouts, four people, `docs/arena/BUILDS.md`. Money and pacing rechecked. Next: Tyler on the crowd, then deeper into builds.

2026-12-28 - Tyler likes the crowd and is unsure about shoving. Added the road map, enemy team types and a playable shoving mockup (project files, `arena/shoving/`). Combat rules moved to their own thread. Next: Tyler on shoving and the road map.

2026-12-28 - Rebuilt growth around "weak to monster" (`docs/arena/GROWTH.md`), with a worked stat curve. Fight rules continue on their own branch, `claude/project-thread-jh81vo`.

2026-12-28 - Designed three of the four houses (`docs/arena/HOUSES.md`) with four example teams each. The crowd house has its own brainstorm, and `docs/arena/CROWD_HOUSE_SKETCH.md` is only one candidate for it. Next: Tyler on the houses, then a simulator run of teams against enemy types.

2026-12-28 - Reworked the Warlord after Tyler pictured supports and tanks feeding the Lord: teammates who hold back lend strength. No house power depends on a weapon now. Next: Tyler on whether nobles choose their weapon.

2026-12-28 - Tyler brought back the Warlord who grows with each empty place, with no team cap and no bonus at four, and settled that players choose the noble's weapon. The lending version is gone. Next: Tyler on the Banner and the Beastmaster.

2026-12-28 - The simulator tested the Warlord. The flat bonus fails late, so a bonus that doubles at champion is suggested and waits for Tyler. Tyler wants to finish the Warlord before the other houses.

2026-12-28 - The Warlord is settled (`docs/arena/HOUSES.md`), with weaker fight 1 rivals as a working number. The Banner, the Beastmaster and the crowd house are parked. Next: whichever Tyler picks.

2026-12-28 - Four versions of break time to react to (`docs/arena/BREAK.md`). Nothing else changes until Tyler picks one.

2026-12-28 - Tyler leans toward the Core for break time and wants to think about it more. Details stay open. Tyler is reviewing the simulator code first.

2026-12-28 - Reworked `docs/DESIGN.md` into one page for the whole game with an order of steps, and brought in the fight rules (`docs/arena/COMBAT.md`, `docs/arena/DIRTY_TRICKS.md`) from their branch. Next: step 2, break time.

2026-12-28 - Tyler agreed to the order of steps: simulator, break time, fight rules, Past Lives, the other houses, then approve and build one real fight. Break time can run beside the simulator. Its five decisions are listed in `docs/arena/BREAK.md`, and the first is with Tyler.

2026-12-28 - The simulator's rivals were retuned (PR 6). Replaced the Warlord and break time numbers with new runs. The locked Warlord bonus is unchanged, and so is the suggestion to start with two others.

2026-12-28 - First break time decision made: rewards are chosen before the fight, by kind, on the road map. Next: training, with Tyler now.

2026-12-28 - Tyler replaced training marks with levels from every fight, and a pick of two or three classes at each promotion. Drafted rewards and item packs, then paused items: Tyler wants classes, houses and Past Lives first. New order in `docs/DESIGN.md`. Next: the class list, in its own thread.

2026-12-28 - Added a lookup library of what already exists in Sacred Stones (`docs/library/`): classes, stats and fight rules, items, enemies. Facts only, read from the game file. Next: the class system thread builds on it.

2026-12-29 - Class structure settled. Reworked the support Lord to one rule: teammates beside the noble have the noble's class power too. Giving levels away is dropped. Next: Tyler's reaction.

2026-12-29 - Tyler likes the support Lord's rule. Sharing now reaches the full square, and every class power was checked for whether it is worth sharing. Next: agree the changed powers with the class thread.

2026-12-29 - Rebuilt the Beastmaster around beasts eating the gear you win. Nine foods, seven beasts, three example packs. Next: Tyler's reaction.

2026-12-29 - The simulator played the support Lord. Sharing both powers after level 6 is fine, General and Sniper gain most, and the Valkyrie needs a new power. Results are on the houses page.

2026-12-29 - Tyler decided beasts can eat weapons off the ground mid-fight. Claws are one step weaker than the real weapon. The exact rules went to the simulator thread.

2026-12-29 - Tyler settled that the crowd decides who lives in a won fight, with roar unchanged. Drafted what hurt means, and Tyler's rest choice: one of three actions, where replacing the dead costs one. The simulator found beasts far too weak, so claws went up to 7, 10 and 13. Then Tyler settled recruits: one roll of three fills every gap, at about the team's level with middling gear. Next: what someone you let go leaves behind, then shops and coins.

2026-12-29 - Tyler: someone you let go leaves nothing behind. Next: shops and coins. Rests now cover hiring and healing, so the coin budget in `docs/arena/RUN.md` needs new numbers.

2026-12-29 - Tyler set the target: about 1 decent run in 3 succeeds, for now. The Dev tools thread tunes the rivals to it. Next: Tyler on coins and freedom.

2026-12-29 - The simulator now records clean wins, health left, who fell and when, damage and downs per fighter, and moves used. It also plays a typical team at eight stages of a run, with better and worse gear and powers (`docs/devtools/STAGE_SIMS.md`). A typical run loses about five teammates over nine wins. Gear is a stand-in until item packs are designed.

2026-12-29 - The simulator plays whole runs, with wounds, deaths, recruits and rests carried over (`docs/devtools/RUN_SIMS.md`). Rivals are tuned so 35% of typical runs finish, after Tyler agreed on about 1 in 3 for now. Strong builds finish 69%, weak ones 11%.
