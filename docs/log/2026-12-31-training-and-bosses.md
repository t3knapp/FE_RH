# 2026-12-31: training for an early class, easier bosses first

Second piece of version 1.1, on Tyler's "Training and boss order": B22, B58, B65, B73.

## What happened

- The first class is at level 4. One lesson brings it before the first boss, else it comes right after.
- The bosses go from easy to hard: the Collector, then the Favorite or the Beast Pit, then the Twins or the Old Champion. The Warlord needs no order of their own any more.
- New strengths, measured in the real game: the Collector's fight, the first blood bout, and the Beast Pit as a second boss.
- `measure.py` takes "all" before the numbers, to change the boss and those beside them together.

## Good to know

- `PIT_STRENGTH` is counted from beasts of the third bout, so it is higher than its neighbors in the table.
- The numbers of a later Collector are still in `collector.c`. No road leads there now, but 1.2 may want them.

## What is next

- Tyler's rows are in [QUESTIONS.md](../QUESTIONS.md) under "1.1, training and the order of the bosses".
- 1.2 brings more bosses, which gives the first big fight some surprise back.
