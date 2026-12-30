# 2026-12-30: consumables and charms

Piece 3d of version 1: B49, B99, and the consumables of B53.

## What happened

- All fourteen charms and all twelve consumables do what their pages say, except a beast eating a Raw Steak (4d).
- Kits and charms are rewards now. A charm can be named after big fights. The bigger shop rolls a consumable, where an Elixir held its place.
- Fighters trade places with the command Swap (B99).
- `game/src/charms.h` is what other pieces ask: who carries which charm, how far "beside" reaches, and what smoke stops.
- Going on after an action (Spare Hand, the wind of Excalibur, riders) is one moment, `goes_on`. Whoever is first gets it.
- Pictures found two things the tests didn't: smoke hid everyone in it, and a friend healed with the Spare Hand was gone from the map until the turn ended. Both are fixed, and the second has a test.
- A fresh review found seven things to fix. Each got a test that failed first. Among them: a trick made free by the Spare Hand could undo troubles and lose the harm, and a Big Belt that changed hands left its third weapon behind.
- The re-check found two more cases: that third weapon came back if the power went out at the wrong moment, and a free trick after an encore gave back a roar with the Chant Stagehands. Both are fixed, with tests that failed first. No reviewer has seen these two last fixes.
- For pages one after another: two `PROC_CALL`s in a row that each open a page open both at once. Put a `PROC_YIELD` between them.

## What is next

- Raw Steak for beasts, and items for someone without health of their own (4d, 4e).
- What unlocks when: every charm and consumable can turn up from the first run on (5a).
- Nothing here is simulated. The pages say to test the Broken Chain and the Unfinished Book first.
