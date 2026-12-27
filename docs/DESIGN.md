# Design

**Status:** DRAFT

<!-- Only Tyler changes this to APPROVED. No implementation code until then. -->

> Concept chosen 2026-12-23: The Long Siege. Chapters and map are in [CAMPAIGN.md](CAMPAIGN.md), characters and classes in [CAST.md](CAST.md), background in [RESEARCH.md](RESEARCH.md). Numbers are starting proposals.

## 1. Goal

A short, original hack of Fire Emblem: The Sacred Stones (US). You command the remnants of a garrison that barely beat a first wave. The second wave will reach the broken castle before your reinforcements do, if they come at all. Damage, wounds and losses carry from chapter to chapter, time between assaults is short, and the best supplies lie outside the walls. It is a personal project for Tyler to play, sized for a few evenings.

Working title: **The Long Siege**.

**Principle:** fun is the focus, and much of that fun is progression and planning how a unit grows. The model is Three Houses style training, planned around weapon supply and choke points. See [GROWTH.md](GROWTH.md) and [TRAINING.md](TRAINING.md).

## 2. Non-goals

- A full-length campaign, route splits or a world map
- New weapon types or a rework of core combat math
- Random maps or roguelite runs
- A new engine, or support for other Fire Emblem games
- A public release

## 3. Behaviors

**Castle**

- **B1:** The castle has a fixed list of sections (walls, gates, towers). Each is either intact or breached, and some start the game breached.
- **B2:** An intact wall or closed gate blocks movement. A breached section can be walked through by anyone.
- **B3:** A player unit next to an intact gate can open or close it. Anyone can walk through an open gate.
- **B4:** A section breached during a chapter is still breached at the start of the next chapter.
- **B5:** Saving, turning the game off and loading keeps the state of every section.
- **B6:** Restarting a chapter puts sections, caches, wounds and salvage back to how they were when it began.
- **B7:** Each standing tower holds a ballista the player can use. A breached tower has none.
- **B8:** During a chapter, a unit with Siegecraft D can restore health to a damaged section that is still standing, but cannot rebuild a breached one.

**Pushing out**

- **B9:** Caches of weapons, equipment and salvage sit outside the walls and in ruined parts of the castle. A unit standing on one can collect it.
- **B10:** A collected cache stays empty for the rest of the game. An uncollected one is still there next chapter.

**Between chapters**

- **B11:** Each lull gives a fixed number of hours, plus one for each optional objective met. Unspent hours are lost.
- **B12:** Every resident's job costs hours, and some cost salvage. A job the player cannot afford is refused, and nothing is spent. Unspent salvage carries over.
- **B13:** The repair crew's job repairs a breached section. It is always available. It is intact next chapter.
- **B14:** The blacksmith's job restores a weapon's uses or improves it.
- **B15:** The herbalist's job makes healing items or a one-chapter stat tonic.
- **B16:** Units start the next chapter with the health they ended the last one with. The nurse is the only way to heal between chapters.
- **B17:** An enemy that reaches the infirmary can sack it. The nurse then has no job to offer in the next lull, and is back for the one after.

**Residents in battle**

- **B26:** Before each chapter the player sets each living resident to shelter or work. A sheltered resident is not on the map and cannot be hurt, but makes nothing.
- **B27:** A working resident stands at their station as a green (other) unit that enemies can attack and kill.
- **B28:** A working resident banks one production action every second turn, up to 4 per chapter. No player unit has to be near them.
- **B29:** When the chapter is cleared, the player spends each surviving resident's banked actions. They cost no hours or salvage and add to what the lull provides. A resident who died gives nothing, including what they had banked.
- **B30:** A resident who dies is gone for the rest of the game, along with their lull jobs. Losing residents never loses the game.

**Incapacitated units**

- **B31:** Some units start the game incapacitated. They are listed in the roster but cannot be deployed.
- **B32:** The nurse can get an incapacitated unit up, as a lull job or a banked action. They can be deployed next chapter.
- **B33:** Any unit still incapacitated after chapter 4 recovers without the nurse.
- **B34:** In chapter 1, the nurse heals one wounded unit during battle as a tutorial. This happens once.

**Assaults**

- **B18:** Enemies marked as sappers go for the nearest standing section and attack it instead of chasing units.
- **B19:** The campaign is 8 chapters on the same map, played in a fixed order. Clearing the last one brings the reinforcements and the ending.
- **B20:** Every chapter can be started and cleared with all sections intact and with all sections breached.
- **B21:** The game is lost when an enemy seizes the throne or when no player unit able to fight is left alive. Nothing else loses it.
- **B22:** Any unit can die for good, including the lord, and the campaign continues.
- **B23:** Reinforcements are announced at least one turn before they arrive.

**Classes**

- **B35:** From level 8, a unit can change to any class in `TRAINING.md` whose training they meet, and to no other.
- **B36:** Units with Siegecraft C can fire ballistae. No others can.
- **B37:** Enemy sappers and Vikt deal extra damage to walls and rubble.

**Growth**

- **B38:** Each lull, every living unit has one free training focus. It adds 3 points in a strength, 2 in a normal subject and 1 in a weakness.
- **B39:** Tutoring costs 1 hour and doubles one unit's training that lull.
- **B40:** A unit who fights in a chapter gains 1 point in the weapon they used most.
- **B41:** Reaching a rank teaches the skill listed for it. The player can see every reward in advance.
- **B42:** A unit can equip up to three learned skills before a battle. Only equipped skills and the class skill have an effect.
- **B43:** Every level-up raises at least two stats, unless fewer than two can still rise.
- **B44:** Before each lull ends, the player sees a scout report: which sections the next assault targets, its main enemy types, and one line on the assault after.
- **B45:** A unit who joins late has one unspent training focus for each lull they missed.
- **B46:** Each unit can hold one trinket. Trinkets can be moved between units in the lull.
- **B47:** A unit who dies leaves a keepsake: a trinket that gives its holder one skill the dead unit had learned.

**Build**

- **B24:** One command turns a clean US ROM and the repo into the hacked ROM.
- **B25:** The build refuses a base ROM whose checksum is wrong, and says why.

## 4. Architecture

```
maps, events, tables, text, graphics (repo) --+
C source for the siege code ------------------+--> build script --> hacked ROM
clean US ROM (local only, never committed) ---+
```

- **Siege state:** one permanent event flag per section, per cache and per resident (alive or dead), plus one for the infirmary. The game already saves 200 permanent flags, so these should need no save format change. Where the salvage count lives is still open.
- **Chapter start:** reads the flags and applies breached tiles and remaining caches to the shared map.
- **Breach:** when a wall or gate falls, sets that section's flag.
- **Gates:** opening and closing needs a new unit command.
- **Residents:** placed by the chapter start as green units if alive and set to work. They hold still. Banked actions follow from the turn count, and are spent on the lull screen, so battle needs no new command for them.
- **Lull screen:** a new menu between chapters that lists the residents, spends hours and salvage, and applies the results.
- **Wounds:** the original game refills health between chapters in a few known places (`bmio.c`, `bmsave.c`, `eventcall.c` in the decomp). B16 means changing those.
- **Incapacitated units:** in the party from the start, with a marker that keeps them out of deployment. Falling in battle is still permanent death, not incapacitation.
- **Losing:** the original game already ends when no player units are left. A lord's death ends it only because their death entry says so, so B22 is a data choice.
- **Sappers:** the original game already has an enemy AI script that attacks breakable walls (`gAiScript_AttackWallsSnags`), so B18 should not need new AI code.
- **Wall health:** the original game gives all breakable walls in a chapter one starting health value. The plan accepts that.
- **Map size:** the original map buffer holds at most 1,023 tiles, so the plan is 32 wide by 30 tall (960).
- **Chapter data:** each chapter has its own enemies, events and dialogue, and points at the same map.

## 5. Stack and why

Proposed, to be proven by the first milestone after setup:

- **Base:** Fire Emblem: The Sacred Stones (US), the community default with the most tools and assets.
- **Buildfile with Event Assembler:** all content is text in git, so it can be diffed, reviewed and rebuilt.
- **C, using the fireemblem8u decomp as reference:** for siege state, gates and the lull screen.
- **C-SkillSys add-on:** supplies most skills and the screen to equip them. A spike must show it builds and works with our code before we depend on it.
- **Python:** build script, data checks and tests.
- **mGBA:** play testing, and scripted tests in the emulator if a spike shows that works.

Checks that need the ROM run on Tyler's machine. CI covers what works without it: lint, format, type check, data checks and unit tests.

## 6. Milestones

Before M0, a chapter 1 prototype, if Tyler declares it a spike: see [PROTOTYPE.md](PROTOTYPE.md). Tyler wants to start by building and tweaking a first chapter, so what it teaches may change the milestones below. The proposed next step is [LOOP.md](LOOP.md): one full loop of battle, evening, battle.

- **M0: Setup** - hooks, pre-commit, CI, docs skeletons, one passing test
- **M1: Build pipeline** - covers B24, B25. A clean ROM goes in; a ROM with one changed line of text comes out.
- **M2: Lasting damage** - covers B1, B2, B4 to B7 (sections only for B6), B18, B21, B22, with a placeholder map and two test chapters
- **M3: Pushing out** - covers B3, B8, B9, B10, B36, B37
- **M4: The lull** - covers B11 to B17, B31 to B33, and the rest of B6
- **M5: Residents in battle** - covers B26 to B30
- **M6: Training** - covers B35, B38 to B45
- **M7: Trinkets** - covers B46, B47
- **M8: First playable** - covers B23, B34. The real map and chapters 1 to 3. Decide here if the idea is fun before making more.
- **M9: Full campaign** - covers B19, B20. Chapters 4 to 8 and a balance pass.

## 7. Open questions and risks

**Questions for Tyler**

1. Do the class goals in TRAINING.md look right, and is any favorite class missing?
2. Who makes the art? (Story: Tyler gives outlines; Claude drafts dialogue from them for Tyler to edit.)
3. How hard should it be? The draft assumes roughly Sacred Stones hard mode.
4. Is a clean US ROM available on the PC? The prototype and M1 need one.

**Risks**

- **Repetition:** eight chapters on one map must each pose a new problem. The chapter 1 prototype is the first checkpoint and M8 the second.
- **Death spiral:** breaches, wounds and deaths all carry over, so one bad chapter can sink a run. Fixed hours, supplies outside the walls, new recruits and B20 are the guards.
- **Stalling to heal:** if wounds carry over, players may drag out a won fight to heal up. The same goes for production, which is why B28 has a cap. Turn limits on defense chapters help; chapters 3, 5 and 7 need another answer.
- **Story with no safe characters:** if the lord can die, every later scene needs a version without them.
- **Balance range:** an intact castle and a ruined one must both be fair, so playtesting costs more per chapter.
- **Emulator tests:** we have not shown that scripted tests in mGBA work for this. Without them, some behaviors need a manual checklist, which the testing rules would have to allow.
