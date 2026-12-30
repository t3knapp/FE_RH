# 2026-12-30: rests, rewards and the shop (piece 2b)

## What happened

- After a won bout the team now gains a level, picks one of three rewards, takes one rest action (recruit, train or patch up) and visits the shop. Before a big bout the player names its reward.
- All of it is one kind of page: `game/src/page.h`. A new page is a table of small functions. Every line on it is also kept as letters, and `game/tests/resting.py` reads and drives them.
- `game/src/gear.h` knows who may carry what, what it costs, and what a reward or the shop can roll. Pieces 3c and 3d add their items to the table in `gear.c`.
- Offers, recruits, half-given lessons and prizes not handed out yet are saved with the run. Switching off changes nothing and gives nothing twice.
- A script picked at random through twelve runs of these pages, with deaths, wounds and switching off in the middle. No freeze, and nobody ever carried too much.

## Good to know

- **Free places for items:** the original has 18 kinds that no longer do anything, 0xBC to 0xCD. The seven training weapons use some of them, so they don't count against the 49 new kinds. The game's own code still asks for 0xC1, 0xCC and 0xCD, so leave those alone.
- **A new kind of weapon has no look in battle.** The original finds it by item number in two places. `LooksLike` in `shop.c` lends the look of another weapon.
- A page opened from a page starts one frame later, or the same press of A would pick its first row too.

## What is next

- 3a: class changes at levels 3, 6 and 9, in `Rest_Level`, and the right classes for late recruits.
- 3c, 3d and 3e: packs, relics, consumables, charms and Chants, in the rewards and the shop.
