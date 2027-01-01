# 2026-12-31: Swap with the sand

From the notes on playing version 1.1: an option to drop a weapon for one on the ground (B167).

## What happened

- With full hands, Take opens a list of what the fighter carries of the same kind. The one picked trades places with the one on the sand. It works for weapons and for items, and it is free
- What was put down is marked as such in `struct OnSand`, so it is no find for a Thief or a Scavenger, and it goes back to its owner after the bout. If they can't hold it all, the rest goes to the rack
- The crowd's weapons in the Collector's fight stay the crowd's when they are put down
- Two older tests expected Take to refuse with full hands. They now expect the list, and still check that waiting there leaves the thing where it is

## What is next

- Nothing open. Rivals don't know that you can swap, so they don't plan for it
