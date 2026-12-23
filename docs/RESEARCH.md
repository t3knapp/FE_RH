# Research and concepts

Notes behind `docs/DESIGN.md`. Surveyed 2026-12-23. Hack descriptions come from their forum threads; none of them were played for this survey, so treat quality judgements as other players' opinions.

## What already exists

| Hack | What it does | What we can learn |
|---|---|---|
| [Vision Quest](https://feuniverse.us/t/fe8-complete-fire-emblem-vision-quest-v3-by-pushwall-1-oct-22/3815) (complete) | 41 chapters, 62 characters, farmers turned bandits, pared-down skills | A full original campaign is a huge amount of content |
| [Cerulean Crescent](https://feuniverse.us/t/fe8-cerulean-crescent-31-chapters-complete-2-0-update-release-the-birds/13666/578) (complete) | 31 chapters, [praised](https://feuniverse.us/t/top-5-complete-romhacks-in-your-opinion/31549) for personal weapons, interlude chapters and funny flavor text | Small touches with a strong voice get remembered |
| [Dark Stone](https://feuniverse.us/t/fire-emblem-dark-stone-fe8-but-you-play-as-the-bad-guys-overhaul-with-a-new-story/26078) (complete) | Sacred Stones from Lyon's side, 32 chapters, bosses and monsters playable | "Play as the villains of FE8" is taken, and done well |
| [The Lonely Mirror](https://feuniverse.us/t/fire-emblem-the-lonely-mirror-concept-for-fe8-rom-hack/5712) (complete) | Choices change recruits, maps and events; 48 route combinations | Branching multiplies map count (55 maps) |
| [Hetja's Quest](https://feuniverse.us/t/fe8-hetjas-quest-v0-8-03-000-10-31-2025/20622) (in progress) | Roguelite on FE8 with a node labyrinth and a hub | The GBA roguelite niche already has a strong entry |
| [Illusory Dungeon](https://feuniverse.us/t/fire-emblem-illusory-dungeon-a-fire-emblem-rogue-like-fe8/20754) (beta) | Eight random chapters, random recruits | Same niche |
| [Embrace of the Fog](https://feuniverse.us/t/lt-complete-2-0-embrace-of-the-fog-community-roguelite/21272) (complete, Lex Talionis engine) | Roguelite with 355 characters, 100+ maps | Same niche, without GBA limits |
| [Asymmetry](https://feuniverse.us/t/fe8-asymmetry-v1-5-complete/36317) (complete) | 8 chapters, elemental weapons, no dialogue | A short hack built on one mechanical idea can be finished |
| [Monster Mash](https://feuniverse.us/t/fe8-complete-fire-emblem-monster-mash-one-chapter-hack/25506) (complete) | One chapter with a disposable skeleton army | One map is a legitimate release |

One hacker's [lessons learned](https://feuniverse.us/t/reflections-on-romhacking-lessons-i-wish-id-known-going-in/23668): build only what you will finish, avoid cast bloat, start maps hard and ease off, give every threat a counterplay, and log asset credits as you add them.

## Concepts

"Prior art" means what a handful of searches turned up, not proof that nothing else exists.

### The Long Siege (recommended)

You hold one fortress for the whole game. Every chapter is a new assault on the same map, and damage carries over: a wall breached in chapter 2 is still open in chapter 5, and the enemy comes through it. Between assaults you have too little stone and time to repair everything, so you choose what to give up.

- **Why it is good:** your own losses redesign the map. It turns defense chapters, often the least liked type, into the whole point.
- **Why it is feasible:** one map to draw and polish, about eight chapters, a small cast.
- **Main risk:** repetition. Each assault needs its own problem: ladders, sappers, a night raid, a traitor, fliers, a sally out of the gate.
- **Prior art:** none found with a persistent map.

### Grave Company

A disgraced necromancer raises fallen enemies as units. The dead have no growths and rot away after a few maps, so the army is spent, not raised.

- **Why it is good:** permadeath flips from a loss into a resource.
- **Why it is feasible:** FE8 already has animated monster classes.
- **Main risk:** balance. Snowballing or running dry are both easy to hit.
- **Prior art:** Dark Stone and Monster Mash have playable monsters; Hetja's Quest has recruitable enemies. None found with a decaying army.

### Five Days

A city falls in five days, and you relive them. Units reset each loop, but knowledge stays: a door code, an ambush location, who the traitor is. Each fact opens a new option on a map you already know.

- **Why it is good:** replaying a map with new knowledge suits a tactics game.
- **Why it is feasible:** five maps.
- **Main risk:** the most writing and event scripting per map of the four, and replaying must stay fun.
- **Prior art:** none found.

### Short roguelite

Random maps, random recruits, one-hour runs.

- **Why it is good:** very replayable.
- **Main risk:** crowded. Hetja's Quest, Illusory Dungeon and Embrace of the Fog are already here, and it needs the most systems code.

### Set aside

- **Sacred Stones rebalance or reskin:** quick, but FEE3 does not accept them (see below).
- **Full original campaign:** 30 to 40 chapters is too much for a first hack.

## Ways to build it

| Route | Good | Bad |
|---|---|---|
| **FEBuilderGBA** | GUI, biggest tutorial base, many ready patches | Edits a binary ROM, so git diffs, review and tests are poor |
| **Buildfile + C** (proposed) | Everything is text in git; a script applies it to a clean ROM; C for new mechanics | Steeper start; maps and events come from separate tools |
| **[fireemblem8u](https://github.com/FireEmblemUniverse/fireemblem8u) decomp** | Change the game's C source directly; actively maintained (last commit 2026-12-12) | Existing patches target the original ROM layout and may not apply; the repo carries no license file |
| **[C-SkillSys kernel](https://github.com/FireEmblemUniverse/fe8u-cskillsys)** (add-on to a buildfile) | Skills, combat arts and more in C, MIT licensed | Setup includes Wine and Haskell; long list of incompatible patches; more than a no-skills hack needs |
| **Lex Talionis engine** | No GBA limits, easy item and skill editors | Not a ROM hack; PC only |

Community default base is the US version of Sacred Stones ([getting started](https://feuniverse.us/t/getting-started/10320)).

## Facts checked in the decomp source

- The game keeps 25 bytes (200) of permanent event flags in each save (`include/bmsave.h`, `permanentFlags[0x19]`), separate from the per-chapter flags. Remembering which walls are down could use these with no change to the save format.
- A chapter holds at most 64 trap entries, and breakable walls are one kind (`include/bmtrick.h`).
- The map is unpacked into a 2,048-byte buffer at two bytes per tile plus a two-byte header (`src/bmmap.c`), so a map can hold at most 1,023 tiles. 32x30 fits.

## Community rules

These matter only if the hack is ever released. As of 2026-12-23 it is a personal project.

Fire Emblem Universe (FEU) is where hacks are normally released. FEE3 is its yearly showcase.

- **[FEU AI policy](https://feuniverse.us/t/ai-policy-updated-2026-10/38008):** no AI-generated art or music. AI use in code, writing or translation must be disclosed.
- **[FEE3 2026 rules](https://feuniverse.us/t/fee3-2026-announcement-thread/36932):** generative AI content in the submitted project is prohibited. The rule does not mention code, so ask the hosts. 2026 submissions closed on September 7; 2027 rules are not out yet.
- **ROMs:** never commit or share one. We release a patch, and players supply their own copy.
- **Assets:** use only assets marked free to use, and credit every one.
