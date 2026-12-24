# Chapter 1 prototype plan

The simplest version of [chapter 1](chapters/01-vanguard.md) you can play, built to learn what feels good. Not started: it waits for Tyler to declare it a spike (see `CLAUDE.md`, section 3).

## The question it answers

Is holding this castle with four units fun for six turns, and do you want to do it again?

## What is in

| Part | How |
|---|---|
| The castle map, from the sketch, with an existing castle tileset | Map data |
| Tamsin, Harrod, Odo, Joss with the stats on paper | Tables, stand-in portraits |
| Eight enemies on the planned timings | Events and existing enemy behavior |
| Main gate that can be broken | The original game's breakable walls |
| Enemies that go for the gate | The original game's wall-attacking behavior |
| Joss's healing scene | A scripted event |
| Survive 6 turns; lose on the throne or on everyone | Events and one setting per character |
| Two west wing caches | Events or chests |
| **Patch**, Odo's command | New code |
| **The raider** sacking the infirmary, shown as a message | Event, and maybe new code |

## What is out

Lasting damage, the lull, training, skills, trinkets, gates you can open, ballistae, real art and music. If chapter 1 is fun without them, they have something to stand on.

## How we tweak it

1. Claude builds a version. You play it, ideally twice.
2. You say what felt good, slow, unfair or boring. Rough notes from a phone are fine.
3. Claude changes numbers or positions and lists exactly what changed.

Unit stats, enemy positions, gate health and turn counts live in one small file so changes are quick. Each version gets a number and a line in a log.

**Stop and rethink** if after about five versions it still is not fun. That is cheaper to learn here than in chapter 5.

## How it is built

- **Method:** buildfile. Event Assembler applies text files and compiled C to a clean ROM.
- **Checked on 2026-12-24 in the cloud workspace:** the Event Assembler core ([ColorzCore](https://github.com/FireEmblemUniverse/ColorzCore)) and the compiler from the decomp community ([agbcc](https://github.com/pret/agbcc)) both build there. Nothing has been applied to a ROM yet.
- **Where it lives:** `spikes/chapter-1/`. By our rules it is never merged as it is, and it ends with a note in `DESIGN.md` on what we learned.

## What Tyler needs

- **The game:** your own copy of Fire Emblem: The Sacred Stones, **US version**, as a `.gba` file. Its SHA-1 must be `c25b145e37456171ada4b0d440bf88a19f4d509f`; the build checks this and says so if it is wrong. The European and Japanese versions will not work.
- **Where to put it:** a new folder on your PC with only that file in it. Never in the GitHub repository. `.gitignore` should block `.gba` files before any building starts.
- **To play:** the [mGBA](https://mgba.io) emulator.
