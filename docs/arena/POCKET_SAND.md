# Pocket Sand

Tyler, 2026-12-29: "Pocket sand is alright, maps will need to be a bit cooler as we go on, that is super open." A gameplay set: [play it](https://claude.ai/artifact/FWP7XoHRzRHYgmh26bSYmw). It is [Full Voice](CHANTS.md) with one-use items. Tyler, 2026-12-29, on the twelve items: "Yeah let's try those out, they seem fine."

You pick three fighters, three items and three Chants. A Vulnerary always comes along. The rules are in [CONSUMABLES.md](CONSUMABLES.md).

## Changed from Full Voice, so every item has a job

- **A Witch replaces the Blade.** Whoever she attacks is burned, cracked or blinded for two turns, in that order. Without her, Smelling Salts and Pure Water would do nothing.
- **Your Lord starts with a nearly broken silver lance:** 4 more damage for four hits, hitting back included. Then they use a plain one. Without it, the Whetstone would do nothing.
- **Firebombs burn your own people too.** Your fighters never come undone.

## Left out

- **Who carries what.** The bag is shared, so items are easier to use here than in the real game, where each fighter holds one.
- Beasts, who could eat the Raw Steak, and wear on every other weapon.
- Everything Full Voice leaves out. Rivals don't set traps or use items.

## Is it fair, and does any item break it?

The computer won 79% with the starting team and only a Vulnerary, and 81% with no items at all. Each item was then added alone.

| Added | Won |
|---|---|
| **Powder Keg** | **91%** |
| Firebomb, Elixir, Raw Steak or Whetstone | 83% each |
| Smelling Salts | 79%, used 3 times in 160 fights |
| Caltrops, Bouquet | 79%, never used, so this says nothing about them |
| Forced on turn 1: Hoplon Shield, Smoke Bomb, Pure Water (Lord) | 86%, 83%, 83% |
| Forced on turn 1: Firewater (Kesh, Orsa) | 78%, 73% |

- **Only the Powder Keg clearly stands out.** The five rivals start close together, which is its best case.
- **The Vulnerary didn't win more fights,** but nobody fell in 18% of them, up from 12%.
- **Other teams, Vulnerary only:** 54% (Sen, Vey, Moth) to 77% (Kesh, Wick, Moth).

*Method: a computer that thinks one turn ahead, no Chants, the same random seeds in every row. 160 fights a row, 120 for forced items and other teams. The control is the same team with only the Vulnerary. A gap under about 10 points can't be told from luck. "Fair" means the computer wins clearly more than half, but not nearly always. An item "breaks" the fight if it alone moves wins well past that margin. Blind spots: the computer never plans two turns ahead, so it undervalues Firewater, Smoke Bomb and Bouquet, and one fight can't show what an item is worth over a run.*
