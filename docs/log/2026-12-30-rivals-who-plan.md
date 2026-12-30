# Rivals who plan (piece 1d)

**What happened.** Rivals now choose with our own rules in `game/src/rivals.c`, in place of the original game's.

- Before each rival acts, everyone who hasn't acted yet is weighed again, and the one with the best plan goes. Someone off balance is hit first, then whoever can set someone up for a teammate goes, then the rest.
- The sums come from the game's practice battle, so they are the forecast's own. The worth of felling someone, of being hit back and of standing in the open comes from `devtools/fightsim/fight.py`.
- Attacks from unmarked tiles always win over attacks from marked ones. With no attack, a rival walks closer, ends on an unmarked tile if there is one, and braces.
- They don't know about traps.

**For later pieces**

- **Four more arenas (4a):** a marked tile that kills, like the Sinking Floor, should never be an attack spot. Marks don't say how bad they are yet.
- **Teams (4c):** a rival with a staff still uses the original game's choices, and those ignore marked tiles.
- **Consumables (3d):** rivals don't use items on themselves.
- Rivals see that someone stands between two of them. They don't plan the second place ahead.

**Next:** join 1.
