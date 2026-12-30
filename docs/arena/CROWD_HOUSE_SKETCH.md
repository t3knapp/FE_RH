# The Crowdpleaser: one early sketch

This is the house that plays with the crowd, called "the crowd house" in older notes.

**Not chosen.** Tyler, 2026-12-28: "Don't get too locked into an idea with the crowd house yet. [...] I want a breadth of ideas that interact with the crowd mechanic for sure." Tyler later turned down ideas built on fair or dirty play, and the direction is now [roar as the team's life](CROWDPLEASER.md). This sketch is kept for its stalling test, which any crowd house should pass.

## The Villain

*They blame your house for something terrible. They bought tickets to watch you die.*

**The roar is upside down.** The same meter from 0 to 10, now filled by boos. Everything it does stays the same, for a different reason:

- **5 or more, your fallen live.** A villain they love to hate is worth keeping for next week. One who bores them isn't.
- **8 or more, someone throws something at you.** A knife, a bottle. It misses, and you keep it. That is your gift.
- **Pay** is the same. They came to boo, and they paid to.

**Loathed.** Your whole team gets +2 critical chance for each boo on the meter. Being hated is what makes you strong, right there in the fight.

**What earns boos**

| On your turn | Boos |
|---|---|
| **Gang up:** a second fighter hits the same rival this turn | +1 |
| **Dirty trick:** hit a rival who is held, burning, hexed or otherwise in trouble | +1 |
| **No mercy:** down a rival who was under half health before the blow, or is a lower level than you | +1 |
| **Break their heart:** do what the crowd is begging you not to | +2 |
| Finish a kneeling captain | +3 |
| Down a higher-level rival alone, with no tricks | -1, they can't help cheering |
| Spare a captain | -2 |
| Each new turn, from turn 2 | -1 |
| You end a turn without attacking | -1 more |

Criticals and getting everyone to attack earn nothing here. Downing weaker rivals does, so a finished monster is still paid for walking through nobodies.

**The demand becomes a plea.** "Leave the old one be!" "Fight their champion fairly!" Every plea is broken by *doing* something. A plea that waiting could break, such as "first blood by turn 2", never appears.

**Burden:** the meter starts at 3 even when your noble fights, and playing fair pays nothing. Sparing costs double.

### Why stalling loses

Tyler: "we need to be careful with the crowd lord and design it well or else doing anything but stall is suboptimal." Three rules answer that:

1. **Boos only come from something you do to a rival, on your turn.** Waiting, hiding, blocking and striking back earn nothing.
2. **Each rival pays each kind of boo once a bout.** You can't keep the last one alive and torment them for boos.
3. **Every turn costs a boo, two if nobody attacks.** Fewer boos also means fewer criticals, so waiting makes you weaker.

A quick check: 4,000 fights for each plan, four against four, no map, starting at 3. The noble's side is slightly better than ordinary, and one fighter is a hexer.

| Plan | Wins | Fighters dead per fight | Boos at the end | Average pay |
|---|---|---|---|---|
| **Attack at once, dirty** | 97% | 0.02 | 8.0 | **36.6** |
| Attack at once, one rival each | 91% | 1.69 | 4.7 | 25.7 |
| Hide a turn, then attack | 96% | 0.95 | 6.1 | 31.1 |
| Hold a doorway a turn, then attack | 97% | 0.73 | 5.9 | 30.7 |
| Hold a doorway four turns, then attack | 94% | 1.11 | 3.9 | 24.2 |
| Hold a doorway and never attack | 70% | 1.60 | 0.0 | 9.8 |

So the nasty plan beats every waiting plan on pay and on lives. The win rates of the first six barely differ, so **the crowd is doing the work here, not the danger**. Rule 2 matters too: in a first version that started at 4, tormenting the last rival without that rule paid 41.5 against 39.2 for a straight win. With the rule it paid 33.6.

**For the fight simulator:** repeat this with a map, trappers and real enemy behavior. Stalling should lose on pay and on deaths in every circuit. If waiting even one turn ever wins, the drain goes up.
