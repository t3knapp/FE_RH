# One full loop

> This describes version 6. Since version 7 the evening works as in part 4 of [NEXT.md](NEXT.md).

How one battle, one evening and the next battle play in the prototype. Agreed direction (Tyler, 2026-12-27): "let's work out the full loop", with story left until it works. Numbers are starting guesses. Building it needs Tyler's OK, because the first spike covered chapter 1 only.

## The question it answers

Do you play chapter 1 differently because of the evening, and chapter 2 differently because of what you chose?

## 1. Battle: what chapter 1 leaves behind

| Carried over | How |
|---|---|
| Health | Everyone starts chapter 2 with the health they ended with |
| The main gate | Each half keeps its health. A broken half stays broken |
| The west wall | Still down |
| Deaths, levels, items, weapon uses | As in any Fire Emblem |
| Caches and the storeroom | Opened ones stay empty |
| Gunda and Fenn | If one died, they are gone |
| The infirmary | If it was sacked, Mirel has no job this evening |

You start with **2 salvage**, and the west wing cache holds 2 more.

## 2. Evening

You get **4 hours**, plus 1 if the main gate stands and 1 if you opened a west wing cache.

**First, the scout report:** "Ladders. They will come at the west and the east together, and at the gate. The first ladders go up on turn 3."

**Then you spend hours, in any order:**

| Job | Hours | Salvage | What you get |
|---|---|---|---|
| Wake Wren (archer), Pell (cleric), Bram (fighter) or Kesh (myrmidon) | 1 each | 0 | They fight in chapter 2, at half health |
| Mirel tends the wounded | 1 | 0 | The three most hurt, including anyone just woken, are fully healed |
| Repair the main gate | 1 | 2 | Both halves back to full |
| Repair the west wall | 1 | 2 | The breach closes, so the west needs a ladder too |
| Fenn makes medicine | 1 | 0 | Two vulneraries |
| Tutor one unit | 1 | 0 | Their training counts double tonight |

Waking people and healing are both Mirel's jobs, so a sacked infirmary takes both away. Unspent hours are lost. Unspent salvage is kept.

**Last, everyone who is awake trains one subject for free.** The rules are those in [TRAINING.md](TRAINING.md): 3 points in a strength, 2 in a normal subject, 1 in a weakness, doubled by tutoring. The game shows what you will gain before you choose.

| Subject | D, at 3 points | C, at 8 points |
|---|---|---|
| Sword | +10 avoid when attacked | +6 speed when attacked |
| Lance | +3 damage when attacked | +6 defense when attacked |
| Axe | +5 health | +20 hit and avoid against lances |
| Armor | +5 defense at full health | - |
| Siegecraft | Can patch walls | - |

What that means tonight:

- **Tamsin** has sword D. Training sword takes her from 3 points to 6. With a tutor she reaches 9 and gains the C skill now.
- **Harrod** is the same with lances. Training armor instead also gets him to 6, with nothing new until later.
- **Joss** learns sword D for free, since it is a strength. But he needs a sword.
- **Odo** starts with 1 point in axes, so one evening gets him axe D.
- **Anyone else** learns to patch only with a tutor, because siegecraft is not their strength.

### Why it should be a hard choice

- Everything you might want adds up to about 10 hours. You have 4 to 6.
- Two salvage buys one repair. Fixing both the gate and the wall needs the cache.
- Repairs mean fewer places to hold. Waking people means more hands to hold them. Healing and training make the four you have better.

## 3. Battle: chapter 2 reads all of it

See [chapter 2](chapters/02-ladders.md). The enemies are the same in every run. The number of openings is not.

| If you | Then in chapter 2 |
|---|---|
| Leave the west wall down | Three tiles open from turn 1 |
| Repair it | One ladder, one tile wide, from turn 3 |
| Leave the gate broken | The gate group walks into the courtyard |
| Repair it | They have to break it again |

## Left out on purpose

- **Residents working during battle**, and Gunda's jobs. One battle does not wear out a weapon, so she has nothing to offer yet.
- Trinkets, class changes, choosing which skills to equip, ballistae, opening gates.
- Bow, magic, staves and riding training. Wren and Pell can still train the five subjects above.
- Any story. Chapter 2's enemies are plain soldiers and brigands.

## How we will know

- **Good:** you hesitate over the evening, and you want to replay it to try another split.
- **Rethink:** one split is always right, or the evening takes longer than three minutes.
- **Quick retries:** holding L at the title will start at the evening with a typical chapter 1 result, so you can try splits without replaying the battle.

## Order of work

1. Chapter 1 leads into chapter 2 on the same map, with everything in the first table carried over.
2. The evening screen, with waking, healing, repairs and medicine.
3. Training and the skills it teaches.
4. Tuning: scripted runs of several splits. Each should be winnable, and doing nothing should lose.

Each step is playable, so you get a patch after every one.
