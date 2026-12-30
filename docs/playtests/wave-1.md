# Playtest, wave 1: the first real fight

2026-12-30. Patch `the-roar-v0.2.ups`, the Colonnade, played by hand by a fresh tester who had read only the design pages. No build notes, pull requests or review notes were read first.

**In short: nothing froze or crashed in eight fights, and every rule in the fight works. The trouble is in how it plays.** The first turn has one right answer, the rivals get far more out of "off balance" than you do, and the roar almost never reaches the 5 that keeps your people alive.

Pictures are in the project files under `arena/pictures/`, named `wave-1-…`. They are not in this repository.

## How it was tested

- The real game in an emulator, driven button by button, with a picture looked at after every step. Memory was only read, to keep score. Nothing was changed in memory.
- Eight whole fights. Each started from the title screen with Start, as a player would.

| Fight | How I played | Animations | Result | Who fell |
|---|---|---|---|---|
| 1 | Normal, learning the commands | On | Won on turn 5 | Kesh died, turn 1 |
| 2 | Hit, then encore to step back | Off | Won on turn 3 | Nobody |
| 3 | Defensive: back to the wall, brace, traps, never attack first | On | Lost on turn 4 | Orsa, Wick, then the noble |
| 4 | Aggressive: everyone forward | On, with backgrounds | Won on turn 3 | Kesh died, turn 1 |
| 5 | Losing on purpose | Off | Lost on turn 4 | Kesh, Wick, then the noble |
| 6 | Suspend, switch off, resume. Leftover commands | Off | Won on turn 5 | Kesh died. Wick was spared |
| 7 | Trying to set up a sure critical | Off | Lost on turn 2 | Kesh, then the noble |
| 8 | Sure critical and a pillar on a snared rival | Off | Won on turn 4 | Kesh died, turn 1 |

**Blind spots:** no sound, no real phone, one tester, eight fights. The dice were whatever the game rolled, so counts like "6 of 6" are small samples.

## What works

Worth saying, because it is most of the list in `docs/SIGNOFF.md`:

- Whole-team turns, the forecast, hits and misses, striking twice, the triangle, one hit back a turn, Brace and its mark.
- The roar meter: +1 for a downed rival, +1 for a trap when someone attacked, -1 a turn, -1 more after a turn without an attack, nothing for hitting back.
- Encore, with its two refusals ("one a turn", "costs 3, needs 4").
- Sure critical: the forecast shows 100 and 100, it costs 3, and pays only for the down.
- The verdict both ways: "The crowd says: die." 12 times and "live!" once.
- Snare, spikes, rubble (3 off each hit, shown in the forecast), and the Push preview, which even shows one pillar knocking over the next. That preview is the best-looking thing in the fight.
- Rivals who set one of yours up and finish them, and who step out from under a pillar. They are convincing.
- Suspend and resume, also after switching off without finishing the Suspend words. Roar, traps, stripes, brace marks and who had moved all came back right.
- Both endings, whether the noble falls on your turn or theirs.

## Bugs

Most serious first. None stops play.

### B1. Your Options are forgotten with every new fight

1. In a fight, open the map menu, Options, and set Animation to OFF. It works for that fight.
2. Win or lose. Press Start at the title for the next fight.
3. Animations are back on.

Seen going from fight 2 to fight 3. In a game you restart this often, setting it again every run will grate. The choice did survive suspend and resume.

### B2. Three commands of the original game are still in the menus: Rescue, Trade and Discard

Picture: `wave-1-02-leftover-commands.png`.

- **Discard** (unit menu, Item, the weapon, Discard, Yes) throws away a fighter's only weapon. I did it to Wick in fight 6. His menu was then only Trap and Brace for the rest of the fight. Nothing warns you.
- **Rescue** shows next to any teammate. In fight 3 Orsa picked up Kesh. It did what the original game does: Kesh left the map, Orsa slowed down and was struck twice, and Rescue does not brace. Orsa died carrying Kesh, and Kesh was put back down unhurt. Nothing broke, but none of this is in the design, and you can tuck a fighter away from the rivals.
- **Trade** shows next to any teammate. With one weapon each it only lets you swap swords.

### B3. Suspend talks about a choice that does not exist

Picture: `wave-1-05-suspend-words.png`.

1. Map menu, Suspend, Yes.
2. The original game's shopkeeper says "Next time, choose Resume Chapter to finish this battle."
3. Back at the title, Start goes straight back into the fight. There is no Resume choice, and no way I could find to drop the fight and start a new one. I tried holding Select with Start. It resumed.

The resume itself is right. The words and the missing way out are the problem.

### B4. The scrolling help line runs into itself

Picture: `wave-1-04-help-line-overlaps.png`.

Open Encore or Push and watch the line at the bottom. Where the text repeats, the end of one copy is drawn over the start of the next: "Which one? It hits th? It hits the stripes." Seen with "Choose who goes again." and "Which one? It hits the stripes." The shorter "Hide it where?" was clean.

### B5. Two pillars change colour while a move range is shown

Picture: `wave-1-03-pillars-change-colour.png`.

Select the noble on turn 1. The pillars outside the coloured range, on the right, pulse between sand colour and a dark olive, in time with the range. The red range is also painted over the outer wall.

### B6. The word ROAR pokes out above menus

Open a unit's Item menu, or Equip and Discard. The menu covers the roar number, but the label ROAR is still drawn on top of the menu's edge. It is in the right half of `wave-1-02-leftover-commands.png`.

## Odd looks and leftovers

- **The title screen** is still the original game's, and both endings drop you there with no summary: no turns, no roar left, no word on who lived.
- **The status pages** still show Luck, Trv, Affin, Cond, Lv, E and Exp. The Status screen shows "Funds 0G". The terrain box shows AVO, which our rules don't have.
- **A snared or off-balance fighter** shows "Cond ---" on their page. The marks on the map are the only sign.
- **Battle backdrop:** with animation 1 the fight is drawn over the arena itself, with red stripes and trap marks showing behind the fighters. I liked it. With animation 2 there is a grey hall of columns, which fits the Colonnade well.
- **The goal box** in the top right covers a rival standing at the top of the map until you move the cursor there. This is how the original game behaves.

## Unclear

- **U1. A spared fighter vanishes.** In fight 6 the crowd said "live!" for Wick. Wick then left the map and the Unit list, exactly as a dead fighter does. Apart from one line of text there is nothing to tell them apart, and that line is gone in a moment. Something lasting is needed, even a word in the closing message.
- **U2. Thumb up and thumb down look the same at a glance.** Picture: `wave-1-07-thumb-up-and-down.png`. Same colour, same size, about 12 pixels. On a phone I would not trust myself to read it. The whole promise is "you know the answer before you take the risk", so this small picture carries a lot.
- **U3. Why is my hit so weak?** A rival with nobody to attack braces. The forecast then shows half your damage and gives no reason. The blue diamond over the rival is the only hint, and it is the same diamond your own people wear. In fight 1 I thought Wick's sword did 5. It does 10.
- **U4. How long does a snare hold?** The help says "this turn and the next". In play that meant the rival's turn it was sprung in and the rival's next turn. On my second turn after, the mark was gone and Orsa's hit was back to 46. I had planned around it still holding.
- **U5. Held is not off balance.** A snared rival is always hit, but Sure crit is not offered on them. That matches the rules as written. A player will expect it, because both come with a mark and a sure hit.
- **U6. Why didn't the roar move?** Spikes went off in fight 3 and the roar stayed put, because nobody of mine had attacked that turn. Right by the rules. Nothing on screen says so.
- **U7. The noble's weapon.** `docs/SIGNOFF.md` says "an ordinary Lord with a weapon you pick". The fight starts with a steel sword and no choice.
- **U8. The off-balance mark** is a small gold curl over the head. It is easy to miss next to the brace diamond, and it sits under the cursor when you point at the fighter.

## Dull or unfair moments

These matter more than the bugs. Most serious first.

### D1. Turn 1 has one right answer, and it is a trap for a new player

Picture: `wave-1-01-first-turn.png`.

Only Kesh can reach a rival on turn 1, and only the axe rival, from the tile above it. Not attacking costs roar. So everyone will do it.

- **Kesh left forward died in the rivals' first turn 6 times out of 6** (fights 1, 4, 5, 6, 7, 8). The roar is 4 after the kill, one short of mercy, so it is always "die".
- **The one time I spent the encore to walk Kesh back (fight 2), the fight was a walkover:** three turns, nobody fell.

So the first fight is either "lose your best fighter at once" or "easy", and which one depends on knowing a trick. Starting the teams one tile closer, or one tile further apart, or a roar of 4 at the start so the kill reaches 5, would each change this. That is a design choice, not mine to make.

### D2. Off balance is a weapon for the rivals and nearly useless for you

This is the question `docs/SIGNOFF.md` asks: does off balance earn its place? From eight fights:

- **Rivals used it on me in every fight.** One hits, the next gets a sure hit and 30 more critical chance. It killed Kesh most times, and in fight 7 it took the noble from 12 health to 0 in one rival turn. It works, and it is frightening.
- **I got a rival off balance and still standing three times in eight fights.** Each had 1, 2 and 6 health left. Any ordinary hit would have finished them.
- **The reason is the numbers.** Rivals have 10 to 16 health. My hits do 10 to 16. A set-up needs its target to live through the first blow, and almost nothing does. My people have 15 to 19 health against hits of 5 to 10, so they always live through the first blow, which is why it works so well against me.
- **Flanking is hard here.** A rival counts as caught when two of mine are on opposite sides. Next to a pillar or a wall, one of those sides is stone.

### D3. I bought one sure critical in eight fights, and it bought nothing

Fight 8, turn 3: the noble on one side of the captain, Orsa on the other. The noble's hit left the captain on 6, off balance. Orsa paid 3 roar for the sure critical and killed him.

But an attack on someone off balance already always hits, and Orsa's plain hit does 15. The 3 roar changed nothing. For the price to mean something the target has to have more health left than one plain hit, and see D2: they never do.

### D4. The roar never got high enough to matter

- **Falls: 13. "Die": 12. "Live": 1.**
- The roar reached 5 in three of the eight fights, never went past it, and fell back to 4 at the next turn each time.
- It starts at 3 and loses 1 a turn. A kill gives 1. To stand at 5 you must be two kills ahead of the clock and never spend. An encore needs 4 and costs 3, so the first encore puts mercy out of reach for the rest of the fight.

The design wants you torn between spending and safety. In practice safety was never on offer, so I spent, or had nothing to spend. Gifts at 8 would never have appeared.

### D5. The pillars never hit anyone

I pushed a pillar four times. Rivals stepped off the stripes every time, as designed. In fight 8 I did what the design suggests, a snared rival under the stripes, with the two-pillar chain. The rival died to a hit back before the pillar came down. So in eight fights the Colonnade's one trick did no damage at all. It did leave rubble, which mattered twice.

A pillar falls after the rivals have moved, and a snare is sprung during their move. To line the two up you must guess a turn ahead where a rival will step. That may be the puzzle intended. Today it feels like the floor does nothing.

### D6. The captain is a slog for Orsa

Fight 1, turns 3 to 5: the captain alone against three of mine. Orsa's axe shows 44 against him and missed four times running. The noble shows 71 and missed once. Meanwhile he hits at 100 for 5 a turn and the roar ran down to 0. Three turns of the same exchange with nothing to decide. A fast swordsman who cannot be hit by the team's strong arm may be fine later in a run. As the last rival of the first fight it is the dull stretch.

### D7. Hiding loses, as intended, but it loses fast

Fight 3: everyone back against the wall, braced, with a snare and spikes out. Roar was 1 by turn 2 and 0 by turn 3. Orsa died on turn 2, Wick on turn 3, the noble on turn 4. That is the design working. It may be harsher than needed: I got one turn of warning before people began to die for good.

### D8. The last archer gives up

Fight 8, turn 4: the archer, alone, walked between the noble and Orsa and stood there. It cannot shoot at one tile, so it did nothing and was cut down.

## Not tested

- A pillar landing on someone, and its 12 damage. See D5.
- The noble falling at 5 roar or more and being spared. The roar was never that high when the noble fell.
- A fighter of mine and the last rival falling in the same exchange.
- Sound, and a real phone.
