# Levels and the 28 classes (piece 3a)

**What happened**

- All 10 starting tricks and 18 class powers work in the real game, and the 18 legends too. Each has a test (B22, B57).
- At level 3 a fighter picks a class, at level 6 the power of one they turned down, at level 9 with two names a power loses its limit. Every way through is tested (B22, B23, B60).
- Recruits who join after later fights have picked already.
- Start opens the page of classes ahead on every screen between fights and on the road map, "Classes" in the map's menu opens it in a fight (B24). From there you get to deeds, pasts and Chants.
- The troubles (3b), weapons and packs (3c) and pasts and Chants (3e) are merged in, so the powers were tested with them.
- Every class swung each of its weapons with battle animations on. None got stuck.
- `random_fights.py` now gives half of its fights random classes and legends.

**What we found**

- Rivals have half as much health again and hit softer since the first playtest. So four of the ten starters don't lose to an ordinary gladiator any more, against B58. It is in QUESTIONS.md for Tyler.

**What is next**

- Join 3 puts the charms (3d) with these. The Banner Ring's reach should ask the same function as `Is_Beside`, and `Power_GoesOn` moves behind 3d's moment `goes_on`.
- The simulator's numbers for classes were made with the old rivals. Whole circuits with strong teams will tell more.
