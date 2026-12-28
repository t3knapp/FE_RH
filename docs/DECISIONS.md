# Decisions

<!-- Significant decisions only. Newest on top. -->

## 2026-12-27 - First cool class by chapter 3 or 4; separate time for each worker

- **Why:** Tyler, after playing version 6, worried that classes would come too late, and wanted the smith, healer and scavenger to work at the same time. Tyler also wants makeshift defenses. Claude suggested chapter 3 or 4 for the first class and fixed spots for defenses; Tyler: "Yeah, that sounds pretty good."
- **Still a proposal:** every number, ten chapters, and the new chapter 2 in `NEXT.md`.
- **Alternatives rejected:** one shared pool of hours; classes from level 8

## 2026-12-27 - Next is one full loop, story after it

- **Why:** Tyler: "let's work out the full loop" and "let's wait on story until full loop done". Chapter 2 uses a placeholder enemy.
- **Filled in by Claude, open to change:** everything in `LOOP.md`: jobs, prices, the five training subjects, and what is left out.
- **Alternatives rejected:** polishing chapter 1 alone; settling the story first

## 2026-12-24 - The prototype is C on the decomp's headers, not Event Assembler

- **Why:** one language for events, units and new rules, with the game's real names checked by the compiler. No .NET needed. One script goes from a clean ROM to a playable one.
- **Scope:** the chapter 1 spike only. The buildfile choice in `DESIGN.md` stands until Tyler and Claude revisit it. The open cost is the skill system add-on, which expects an Event Assembler buildfile.
- **Alternatives rejected:** Event Assembler with separately compiled C; building the whole decomp, which needs the ROM's data for every build

## 2026-12-24 - Learn by building chapter 1 first

- **Why:** Tyler: "start by building a first chapter and tweaking and learning what feels good and what doesn't." The raider stays.
- **Alternatives rejected:** building every system before playing anything

## 2026-12-24 - Castle layout and class list are the working versions

- **Why:** Tyler said "okay for now" to the castle map and named no missing classes. Both can still change.
- **Alternatives rejected:** none yet

## 2026-12-23 - Growth works like Three Houses

- **Why:** Tyler loved planning growth in Three Houses, wants it driven by weapon supply and choke points, and said to keep going with this plan.
- **Filled in by Claude, open to change:** nine subjects, skills per rank, class requirements, strengths, Siegecraft in place of special Mason and Sapper classes.
- **Alternatives rejected:** perks chosen one of two at set levels; scarce promotion items; a "hold or ride" split in every promotion

## 2026-12-23 - Small starting roster, others incapacitated

- **Why:** Tyler's idea: few units in chapter 1, some start incapacitated, and one starts near the nurse as the healing tutorial.
- **Filled in by Claude, open to change:** the nurse's hours get people back up; anyone left recovers after chapter 4; the whole named cast.
- **Alternatives rejected:** six able units at the start

## 2026-12-23 - Residents are green units who can die

- **Why:** Tyler's idea: the blacksmith, nurse and herbalist can be killed, and can be risked in battle for extra production about every two turns, collected at the end of the chapter. Wounds carry over and only the nurse heals between chapters.
- **Filled in by Claude, open to change:** the shelter or work choice, losing the bank when a resident dies, the cap of 4, small free production.
- **Alternatives rejected:** residents who exist only in the menu between chapters; a unit collecting items in person during battle

## 2026-12-23 - Remnants, residents, time, and new lose conditions

- **Why:** Tyler's ideas: play the remnants after a huge siege; a blacksmith, herbalist and nurse with limited time between chapters; rewards outside the gates and in ruins; an attackable infirmary near the throne; lose only by losing the throne or everyone. The second wave beats the reinforcements to the castle; whether relief comes stays unclear until the last chapter is cleared.
- **Filled in by Claude, open to change:** hours and salvage are separate resources, gates can be opened by the player.
- **Alternatives rejected:** stone as the only resource; losing when the lord dies

<!--
## YYYY-MM-DD - <decision>

- **Why:**
- **Alternatives rejected:**
-->

## 2026-12-23 - Personal project, no public release

- **Why:** Tyler's call ("this is for me"). Community release rules in `RESEARCH.md` no longer constrain the design.
- **Alternatives rejected:** releasing a patch on Fire Emblem Universe

## 2026-12-23 - Concept: The Long Siege

- **Why:** Tyler picked it from four options. Clear hook, one map to build, and the player's losses reshape it.
- **Alternatives rejected:** Grave Company (decaying undead army), Five Days (time loop), short roguelite. See `RESEARCH.md`.

## 2026-12-28 - Shelve The Long Siege

- **Why:** Tyler wants something more innovative, and chose an arena story with roguelike progression instead. This one stays in the back pocket.
- **Alternatives rejected:** going on to version 8 (`NEXT.md`)
