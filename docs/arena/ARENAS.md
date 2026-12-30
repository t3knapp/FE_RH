# Arenas

Ten arenas, each exactly one phone screen (15 by 10 tiles), so you always see the whole fight and nobody spends three turns walking. Each one has a single trick you can learn, and every trick is shown a turn before it happens.

**Older sketches.** The arenas for version 1 are the [five you can play](BAD_FOOTING.md) and the [five boss stages](BOSS_STAGES.md), none of which need shoving. Tyler liked both sets. The ten sketches here lean on shoving, which is undecided, and wait for that choice. The Fire Lanes and the Cistern already have newer versions among the five.

![All ten arenas](arenas.png)

Sketches only: the layouts below pass a check for size, room for both teams, and a walkable path in every phase, but nobody has played them.

## Reading the sketches

`#` wall, `.` sand, `P` pillar, `A` tiles where you can place your three or four, `E` where the other team starts, `^` spikes, `O` pit, `~` deep water, `G` beast gate. Other letters are the moving parts, explained beside each arena.

**Shoving someone** into spikes costs them 8 health. Into a pit or deep water, they are out of the bout. See [CROWD.md](CROWD.md).

## First circuit: the provinces

### 1. The Pit

Four spikes and a pillar gate in the middle. Nothing moves. This is where you learn shoving.

```
###############
##...........##
#A..^.....^..E#
#A...........E#
#A....P.P....E#
#A....P.P....E#
#A...........E#
#...^.....^...#
##...........##
###############
```

### 2. The Well

A pit in the center. The rim (`o`) crumbles into it at the start of turn 4, so late fighting happens on narrow ground.

```
###############
#A...........E#
#A..P.....P..E#
#A....ooo....E#
#....oOOOo....#
#....oOOOo....#
#A....ooo....E#
#A..P.....P..E#
#A...........E#
###############
```

### 3. Fire Lanes

Lanes `1` burn on odd turns and lanes `2` on even turns, for 6 damage to anyone standing there. Cross in step, or shove someone who isn't.

```
###############
#A..1..2..1..E#
#A..1..2..1..E#
#...1..P..1...#
#A..1..2..1..E#
#A..1..2..1..E#
#...1..P..1...#
#A..1..2..1..E#
#A..1..2..1..E#
###############
```

### 4. The Menagerie

You start in the middle and the other side is behind the gates. One pair opens on turn 1, the next on turn 3. The gate about to open rattles first. Mostly used for beast hunts.

```
#####G###G#####
#.............#
#...P.....P...#
#.....A.A.....#
G....A...A....G
G....A...A....G
#.....A.A.....#
#...P.....P...#
#.............#
#####G###G#####
```

## Second circuit: the city

### 5. The Crossing

A chasm with two bridges. Bridge `a` is out on odd turns, bridge `b` on even turns. Anyone standing on a bridge when it draws back falls. Good for archers, terrifying for everyone else.

```
###############
#A....OOO....E#
#A....aaa....E#
#A....OOO....E#
#A....OOO....E#
#A....OOO....E#
#A....OOO....E#
#A....bbb....E#
#.....OOO.....#
###############
```

### 6. The Cistern

The low ground (`l`) floods on turns 3 and 4, drains, and floods again on 7 and 8. In water, moving costs three times as much and nobody can shove. Heavy fighters want the fight finished first.

```
###############
#A....lll....E#
#A..P.lll.P..E#
#A..lllllll..E#
#...lllllll...#
#...lllllll...#
#A..lllllll..E#
#A..P.lll.P..E#
#A....lll....E#
###############
```

### 7. The Podium

A raised stage (`=`) reached only by its six stairs (`s`). End your turn with a fighter on it and nobody from the other team, and the roar rises by 1. The crowd wants to see you up there, where everyone can reach you.

```
###############
#A.....s.....E#
#A...=====...E#
#...s=====s...#
#...s=====s...#
#A...=====...E#
#A.....s.....E#
#A...........E#
#A...........E#
###############
```

### 8. The Shifting Walls

Walls `x` stand on odd turns and walls `y` on even turns. A choke point lasts one turn. You are never crushed: a wall does not rise under a fighter.

```
###############
#A...x...y...E#
#A...x...y...E#
#....P...P....#
#A.xxx.y.xxx.E#
#A.yyy.x.yyy.E#
#....P...P....#
#A...y...x...E#
#A...y...x...E#
###############
```

## Third circuit: the capital

### 9. The Sea Battle

The arena is flooded for two ships joined by two planks (`-`). At the start of turn 4 the ships grind together and the whole gap closes. Every edge is a shove away from the water.

```
~~~~~~~~~~~~~~~
~AA....~....EE~
~AA.P..-..P.EE~
~AA....~....EE~
~......~......~
~......~......~
~AA....~....EE~
~AA.P..-..P.EE~
~AA....~....EE~
~~~~~~~~~~~~~~~
```

### 10. The Grand Colosseum

For the last bout only. It uses the tricks you have already met, one after another: spikes from the start, fire (`1`) from turn 3, a crumbling center (`o`) on turn 5, and beast gates on turn 7.

```
####G#####G####
#A..^.....^..E#
#A....1.1....E#
#.....1.1.....#
#..P.ooooo.P..#
#..P.ooOoo.P..#
#.....1.1.....#
#A....1.1....E#
#A..^.....^..E#
####G#####G####
```

## Getting variety from ten maps

- **Bout type** changes the goal on the same map: a duel in the Fire Lanes is nothing like holding out there.
- **Flips:** a map can appear mirrored left to right.
- **Twists,** unlocked over several runs, change one rule: a night bout, a floor that burns twice, a gate nobody announced.
- A run has 9 bouts. No arena appears twice within one circuit, and later circuits can bring back earlier arenas with tougher schools.
