# Questions for Tyler, for the very end

Tyler, 2026-12-30: "If you have questions that you encounter. Go with your gut for now, note them in a doc for me to review at the very end."

**For everyone building:** add a row under your own piece only, so pull requests don't clash. Say what you chose and why in a line, and how hard it is to change. This page is public, so nothing private goes in.

## Foundation

| Question | What we chose | Why | To change it |
|---|---|---|---|
| What counts as version 1? | Milestones M0 to M6. The rest (M7) is later | The sign-off page parks vows, the tavern and unmarked stops, and new drawings are "a huge thread for later" | Easy: more pieces |
| Patrons and quarters were parked until a whole run is playable. In or out? | In, as the very last pieces | A whole run is playable by then, and they are in M5 and M6 | Easy: leave the PR out |
| Should we stop after the first fight and ask if it is fun? | No stop. The fight goes to your phone, and building goes on | "Keep going until you have a complete v1" | Say so any time after playing it |
| What does the noble look like for now? | Eirika, called "Noble" | The lord figure with a sword is hers. Ephraim's class number doubles as "something in the way" in the original code | Easy, in `tables/foundation.toml` |
| Rivals in fight 1 hold iron, though steel is the floor for you | Iron | The simulator's fight 1 rivals have 6 attack with the weapon counted. With steel they would have at least 8 | Easy: one word each. If you want no iron at all, their strength would have to go below zero |
| Should a new version of the game carry on a suspended fight? | No. The fight is dropped, unlocks stay | A changed version could misread the old numbers | Some work, for each version |
| The original shows a chapter title for eight seconds | Skipped. A bout fades straight in | Runs are short and start often. Titles are pictures, so each arena would need one | Easy to bring back, with art |
| Does your turn end by itself once everyone has acted? | No. You choose End | With everyone done, you may still want to buy an encore | Easy: one line, and it is in the options menu |
| The review's second look found one problem only half fixed. `CLAUDE.md` says to stop and ask you then | Fixed it and went on | The cause was clear, one word fixed it, and you said to go with my gut | Say so if you want to be asked after all |

## 1a Fight rules

## 1b The crowd

| Question | What we chose | Why | To change it |
|---|---|---|---|
| Everyone of yours is down, but the crowd let some of them live. Is the bout lost? | Yes, and the run with it | Nobody is left to win it. Living at 5 roar saves people, not a lost fight | Easy |
| A fast fighter strikes twice. Is a paid critical both strikes? | Only the first | "One attack" could mean either. The simulator that the price of 3 comes from has it as one | Easy |
| Does a missed attack count as attacking, for the crowd? | Yes | You took the risk, and the dice shouldn't cost you roar twice | Easy: one word |
| Does a critical that does no damage please the crowd? | Yes | The rule says "you land a critical", and says nothing of damage | Easy: one word |
| Rivals downed by a falling pillar | Paid like a trap: 1 roar, and on their turn only if you attacked | The page says "traps and fire", and a pillar is the same kind of thing | Easy |
| Where are the two things you can buy? | Encore is in the menu on empty ground, or on someone who has gone. Sure crit is under Attack, only when a rival off balance is in reach | No new buttons to learn. Both are gray with a reason when you can't afford them | Some work |
| The roar isn't shown during battle animations | Only on the map, at the top middle | You choose on the map, and the battle screen has no free spot | Some work |

## 1c The floor and the Trapper

## 1d Rivals who plan

## Join 1

## 2a Run and road

## 2b Rests, rewards and shop

## 2c Loot, captains, the Collector

## Join 2

## 3a Levels and classes

## 3b Tricks and troubles

## 3c Weapons, packs and relics

## 3d Consumables and charms

## 3e Pasts, Chants, epithets, mastery

## Join 3

## 4a Arenas

## 4b Bosses

## 4c Fighters and teams

## 4d Standard Bearer and Beastmaster

## 4e Crowdpleaser

## Join 4

## 5a Unlocks and challenges

## 5b The hall and champions

## 5c Patrons and quarters

## Join 5
