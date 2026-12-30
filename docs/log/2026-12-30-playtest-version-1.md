# 2026-12-30: the last playtest of version 1

**What happened**

- A fresh tester played `the-roar-v0.6.ups` by hand: two runs in a row on an empty save, then the start of the other two houses on a full save. The report is [version-1.md](../playtests/version-1.md).
- Run 1 (Warlord) was won 9 of 9 on the first try. Run 2 (Beastmaster) was lost in bout 2.
- No crash or freeze. The full check passed on `claude/project-thread-iec63j` at a3cd697.
- Nine likely bugs. The first three: the kneeling captain can't be seen, a gift at the last blow is announced and lost, and "Uses N of M" turns black beside the "Rack is full" warning.
- The report has the table of B1 to B100, a check of the earlier fixes, and what would stop a new player in the first ten minutes.
- Nothing was fixed.

**Next**

- The lead thread decides which findings go into the last fixes.
- Units that vanish at the kneel happened in 5 of 6 kneels of an ordinary first Warlord run, played with animations off. That may be the way to reproduce it.
