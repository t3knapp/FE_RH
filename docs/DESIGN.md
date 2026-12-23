# Design

**Status:** DRAFT

<!-- Only Tyler changes this to APPROVED. No implementation code until then. -->

> Concept chosen 2026-12-23: The Long Siege. Chapters, map and cast are in [CAMPAIGN.md](CAMPAIGN.md), background in [RESEARCH.md](RESEARCH.md). Numbers are starting proposals.

## 1. Goal

A short, original hack of Fire Emblem: The Sacred Stones (US) in which the whole game is the defense of one fortress. Damage to the fortress carries from chapter to chapter, so each player ends up defending a different map. It is a personal project for Tyler to play, sized for a few evenings.

Working title: **The Long Siege**.

## 2. Non-goals

- A full-length campaign, route splits or a world map
- A skill system, new weapon types or a rework of core combat math
- Random maps or roguelite runs
- A new engine, or support for other Fire Emblem games
- A public release

## 3. Behaviors

**Fortress**

- **B1:** The fortress has a fixed list of sections (walls, gates, towers). Each is either intact or breached.
- **B2:** An intact wall or gate blocks movement. A breached one can be walked through.
- **B3:** A section breached during a chapter is still breached at the start of the next chapter.
- **B4:** Saving, turning the game off and loading keeps the state of every section.
- **B5:** Restarting a chapter puts every section back to how it was when that chapter began.
- **B18:** Each standing tower holds a ballista the player can use. A breached tower has none.

**Repairs**

- **B6:** Clearing a chapter awards stone: a fixed amount, plus a bonus for each optional objective met.
- **B7:** Between chapters the player can spend stone to repair breached sections. A repaired section is intact in the next chapter.
- **B8:** A repair the player cannot afford is refused, and nothing is spent.
- **B9:** Unspent stone carries over.
- **B10:** During a chapter, the mason can restore health to a damaged section that is still standing. The mason cannot rebuild a breached one.

**Assaults**

- **B11:** Enemies marked as sappers go for the nearest standing section and attack it instead of chasing units.
- **B12:** The campaign is 8 chapters on the fortress map, played in a fixed order.
- **B13:** Every chapter can be started and cleared with all sections intact and with all sections breached.
- **B14:** Each chapter shows its win and loss conditions. The game is lost if the lord dies or an enemy seizes the keep.
- **B15:** Reinforcements are announced at least one turn before they arrive.

**Build**

- **B16:** One command turns a clean US ROM and the repo into the hacked ROM.
- **B17:** The build refuses a base ROM whose checksum is wrong, and says why.

## 4. Architecture

```
maps, events, tables, text, graphics (repo) --+
C source for the siege code ------------------+--> build script --> hacked ROM
clean US ROM (local only, never committed) ---+
```

- **Siege state:** one permanent event flag per section, plus the stone count. The game already saves 200 permanent flags, so section state should need no save format change. Where the stone count lives is still open.
- **Chapter start:** reads the section flags and applies the breached tiles to the shared map.
- **Breach:** when a wall or gate falls, sets that section's flag.
- **Sappers:** the original game already has an enemy AI script that seeks out and attacks breakable walls (`gAiScript_AttackWallsSnags` in the decomp), so B11 should not need new AI code.
- **Wall health:** the original game gives all breakable walls in a chapter one shared starting health value. Different health per section would need code; the plan assumes one value.
- **Repair screen:** runs between chapters, spends stone and clears flags.
- **Chapter data:** each chapter has its own enemies, events and dialogue, and points at the same map.

## 5. Stack and why

Proposed, to be proven by the first milestone after setup:

- **Base:** Fire Emblem: The Sacred Stones (US), the community default with the most tools and assets.
- **Buildfile with Event Assembler:** all content is text in git, so it can be diffed, reviewed and rebuilt.
- **C, using the fireemblem8u decomp as reference:** for siege state and the repair screen.
- **Python:** build script, data checks and tests.
- **mGBA:** play testing, and scripted tests in the emulator if a spike shows that works.

Checks that need the ROM run on Tyler's machine. CI covers what works without it: lint, format, type check, data checks and unit tests.

## 6. Milestones

- **M0: Setup** - hooks, pre-commit, CI, docs skeletons, one passing test
- **M1: Build pipeline** - covers B16, B17. A clean ROM goes in; a ROM with one changed line of text comes out.
- **M2: Lasting damage** - covers B1 to B5, B11 and B18, with a placeholder map and two test chapters
- **M3: Repairs** - covers B6 to B10
- **M4: First playable** - covers B14, B15. The real fortress map and chapters 1 to 3. Decide here if the idea is fun before making more.
- **M5: Full campaign** - covers B12, B13. Chapters 4 to 8 and a balance pass.

## 7. Open questions and risks

**Questions for Tyler**

1. Who makes the art? (Story: Tyler gives outlines; Claude drafts dialogue from them for Tyler to edit.)
2. How hard should it be? The draft assumes roughly Sacred Stones hard mode.
3. Is a clean US ROM available on the PC? M1 needs one.

**Risks**

- **Repetition:** eight chapters on one map must each pose a new problem. M4 is the checkpoint.
- **Death spiral:** a bad chapter leaves more breaches, which makes the next one harder. The fixed stone award, sallying out through breaches, and B13 are the guards.
- **Balance range:** intact and ruined fortresses must both be fair, so playtesting costs more per chapter.
- **Emulator tests:** we have not shown that scripted tests in mGBA work for this. Without them, some behaviors need a manual checklist, which the testing rules would have to allow.
