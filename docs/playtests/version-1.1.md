# Playtest, version 1.1

Played 2026-12-31 by a fresh tester on the head of pull request 103 (`claude/project-thread-i6qps4` at deb2590), built with the community art. Nothing was fixed. This page only reports.

## In short

- **No crash, no freeze, no garbled screen and no lost save** in two runs on one save, about 14 bouts, with the game switched off and on four times.
- **Nothing found has to hold 1.1 back.** Four small faults in the words are worth fixing first, because every new player reads them. They are 1 to 4 below.
- **The new pieces hold together.** Title, menu, Credits, the gambler, the crowd's moments, the arenas, the faces and figures, the legend in gold, unlocks at the end, the hall and the list of runs all worked, alone and where they meet.
- **Run 1 was lost to the second boss on the first try,** 5 of 9. Played again from that bout it was won, 9 of 9, after one more loss to the Twins.
- **The biggest finding about play is not a bug.** Rivals walk into the arena's fire and into the lion, and a team built on criticals ends most later bouts in three or four turns.

## How it was played

- The real game in the emulator, through the test harness, one button at a time, with a picture after nearly every button in the opening and the first bout.
- An empty save. Run 1: Warlord, a woman, Steel Sword, Duelist, with Vey and Teval.
- **Bout 1 and every screen between bouts up to bout 6 were played by hand.** From bout 2 on, the fights were played by a small helper that follows plain rules: attack when the forecast is good, weakest rival first, otherwise brace. It never used an encore, a sure critical, a trap, a swap or an item. So what this page says about how hard the game is, is rough.
- **Three times a bout was played again from a saved moment:** bout 2 (the helper had played it badly), the second boss after the loss, and the Twins after the loss. The loss to the second boss was first played on to its end: last page, unlocks, title, list of runs, and the start of run 2.
- Run 2, after the loss: Warlord, a man, lance, Soldier. One turn, then Suspend, switched off, Continue, and Reset tutorial from Options in the middle of the bout.
- Run 2, after the win: Beastmaster, with quarters, up to the first turn.
- **Not played:** the Standard Bearer, the Crowdpleaser, the Beast Pit, the Old Champion, a champion from the hall as a captain, a blood bout, patrons (none came up), what quarters and charms do in a fight, the crowd's gift landing, and every command that costs roar.
- The full check was not run again here. The code review ran it on this same commit, in both builds.

Pictures are in the project files, `arena/pictures/version-1.1-01` to `18`.

## Worth fixing before 1.1

All four are words. None needs a change to a rule.

1. **After a won run the gambler says "Even losers open doors here."** He says the same line after a win and after a loss. Picture 12.
2. **"Pick Wait. That makes them brace."** The command is called Brace on the screen, and there is no Wait. The hand also starts on Swap, not on Brace. Picture 16.
3. **"Or spare them for 1 roar"** reads as a gain, straight after "Finish them: 2 roar". Sparing costs 1. In bout 1 the roar went from 5 to 4 and nothing said why.
4. **"Also a Assassin"** on the page for a second class.

## Faults, worst first

5. **Lessons come in piles.** Turn 3 of bout 1 opened with three in a row, six boxes: the thumb, a weapon on the sand, the crowd's wish. Turn 2 of the first boss had five: the pillar, the set-up, two hits, the sure critical, medicine. By then nothing of it stays. Picture 17.
6. **His face covers our own team.** He sits on the left in a bout, where our fighters start. On the road he covers the last column, with the boss in it.
7. **He points at things that are not there.** "The box says who has to fall" comes before the box is drawn. "The crowd has a wish. Read it up there": no wish was on the bout's screen in any picture taken. It is on the road only, as far as could be seen.
8. **The lesson about legends comes after you have picked who.** That choice also has no "Sure?", though the first Chant and the quarters have one.
9. **A second class brings its power but not its weapons, and nothing says so.** Wick, "also a Ranger", could not take the Fine Bow. The noble, "also a Hero", could not use axes. The page for a first class lists "Swords, Bows". The page for a second class lists nothing.
10. **A new save shows the Tutorial row as OFF** before the gambler has asked. He then teaches.
11. **The first to die went without a word.** Vey fell in turn 4 of bout 1, in one turn of the rivals, from 14 health. No lesson and no line said that this is for good.
12. **Three captains with the same crowd name on one road screen,** twice. There are four names for all captains: the Ox, Giantslayer, the Ghost, the Wall.
13. **A run that only stands at "Choose your house" counts as a run.** The menu offers Continue, and New run warns "This ends the run you have". B does not lead from that page back to the menu.
14. **A charm you already hold is offered again** (Spare Hand, twice).
15. **A Raw Steak is offered to a team with no beasts.** Known from version 1.
16. **"Iron Sword, Uses 10 of 46."** A weapon picked up from a rival shows the original game's number.
17. **"Who takes it?" starts on the noble** even when the noble can't use the thing. After the first pick of a fighter the hand moves down a row, and after the second it jumps to "That's my team". Known from version 1.
18. **A rival Blade is still a "Duelist" in the forecast.** Known from version 1.
19. **The ground in a battle is green grass** in every arena, on sand, stone and boards alike.
20. **The rows for relics on "Now open" say only "It can turn up now"** (Vidofnir, Latona, Ivaldi). Classes, packs and Chants say what they are.

## How it played

- **Rivals walk into the arena's own dangers.** In the Fire Lanes the captain burned for 8 in bout 1, a Shield went from 54 to nothing in bout 5 and a Crusher from 67 to nothing in bout 8. On the Lion's Chain the lion took 10 from a Blade, and in bout 4 it brought the captain to their knees on the rivals' own turn. That bout was won in turn 3 without a blow at the captain.
- **Criticals decide the later game.** Three Duelists, a Swordmaster and a Killing Edge showed 54 to 75 in the forecast, for three times the damage. From bout 6 on most rivals fell in one exchange. The second boss fell in turn 4 and the Twins in turn 3.
- **Rivals grow much faster than we do.** Their health was 10 to 26 in bout 1, 45 to 62 in bout 5, 56 to 86 at the second boss and 95 each for the Twins. Ours was 30 to 40 at the end. A team without criticals has little to answer that with. Both losses came that way.
- **The Twins' rule works and can be learned.** The first try downed one Twin four times and lost. The second wore both down first and won.
- **Uses run out.** The noble's first sword was at 5 of 15 after four bouts. It adds a small job to every shop.
- **The first bout of run 2 was far weaker than that of run 1:** rivals with 6 to 14 health, on both saves. It may be the danger of the stop that was picked.

## What worked

- Title, "Press Start", the menu with its help line, Credits and their scrolling, Champions and Unlocks on an empty save.
- The gambler's welcome, "Teach me" or "I know it all", and every lesson in its place. In run 2 he kept quiet. Reset from Options in a bout set all lessons back, and he began again at once.
- A woman or a man, with the right face in the bout, on the last page and in the list of runs.
- The thumb, the kneeling captain and the roar in the battle picture. The captain was drawn every time. Picture 6.
- Our own fighters stay drawn under "The bout is yours" and under the Suspend question.
- All five arenas that came up, the new figures in battle, and the legend in gold on the sand, in the name box and in battle. Pictures 10 and 11.
- One legend after the second boss, with a choice of two powers.
- A first class at level 4 before the first boss, after one lesson. Second classes at level 6.
- A spared captain came back in green on a later road, and one stood among the recruits.
- The last page of a lost run and of a won one, "Now open" after it, the hall with the best of the team, and the list of runs with W and L, the bout number, who fell and who beat you. Pictures 13, 14 and 18.
- Suspend, switched off, Continue: same turn, same roar, same marks.
- The first Chant and the quarters ask "Sure?" now.
- "Rack is full. It is lost!" is red, and the line beside it can be read.

## Old faults, looked at again

| From the last playtest | Now |
|---|---|
| The kneeling captain can't be seen | Fixed |
| Units vanish under the Suspend question | Fixed |
| "Uses N of M" black on blue | Fixed |
| A stray A picks the first Chant for the whole run | Fixed, it asks |
| No opening words, the old title screen | Fixed |
| A gift thrown as the bout ends is lost | Not seen, not tried |
| A unit on the top row covers the roar | Not tried |
| The forecast leaves out a rival's second strike | Not checked |
