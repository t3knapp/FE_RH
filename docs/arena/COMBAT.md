# How a fight works

**Proposal, 2026-12-28. Tyler has not reacted to it yet.** Tyler: "I want this to feel somewhat fresh, not just FE combat. Let's think on how much to use, what to scrap and what to add."

Where this differs from [CROWD.md](CROWD.md), [BUILDS.md](BUILDS.md) or [TEAM.md](TEAM.md), those files stay as they are until Tyler agrees. The list of what would change is at the end. Try it: [Trading blows](https://claude.ai/artifact/XpenbzruYKy2C4EPjUHrZM), a small playable fight.

## The idea

**Keep how Fire Emblem looks and reads. Change its rhythm.** Normal Fire Emblem is your whole team, then their whole team. With four a side, that means one side can be half gone before it moves. Here the sides trade: you move one fighter, they move one. Every move is a setup, a threat or an answer.

## Keep, change, scrap, add

| Keep | Why |
|---|---|
| Grid, movement, ranges | It works, and it suits a phone |
| The forecast before you strike | You always know the odds |
| Sword, axe, lance triangle | Everyone knows it, and it gets a bigger job below |
| Classes, stats, weapon wear | Your growth plans live here |
| Striking twice when much faster | It is the payoff for training Wind. Watch it: with no misses it gets stronger |
| Battle animations | Half the charm |

| Change | From | To |
|---|---|---|
| Turns | All of yours, then all of theirs | One each |
| Misses | Nothing happens | A graze, for half damage |
| Criticals | Luck | Earned, by knocking someone off balance |
| Hitting back | Every time, free | Once a round each |
| Wait | Does nothing | Brace: the next hit is halved and can't unbalance you |

| Scrap | Why |
|---|---|
| Enemy phase | Sitting still and countering is what the crowd hates |
| Dodge tanks | Untouchable or dead, with nothing between |
| Terrain that helps you dodge | Arenas have hazards and pillars instead |
| Rescue, supports, fog, surprise reinforcements | Clutter on a one-screen fight with four people |

| Add | In one line |
|---|---|
| **Off balance** | Set someone up, then someone else finishes it |
| **Encore** | Spend the crowd's love to go twice |
| **Next** | You see which rival moves next |

## The rules

### Trading turns

- A round is over when everyone has gone once. You choose which of yours goes. Moving and attacking work as usual.
- If one side has more fighters left, the extras go one after another at the end.
- The rival who goes next is marked, so you can hit them first, get out of the way, or ignore them. After each rival moves, the next is marked, and one who is off balance is picked first.
- You open round 1. After that you open at roar 5 or more, and they open otherwise.
- **Teams start within reach of each other.** See "What a quick test showed".

### Off balance

A solid hit, not a graze, knocks someone off balance if either is true:

- your weapon beats theirs, or
- they are caught between two of their enemies, on opposite sides. This is how bows, magic and even matchups get in on it.

Someone off balance cannot hit back, and **the next blow is a sure critical** for double damage. It ends when they are hit or when they next move. It works on you too, and a counterattack can do it.

So a move asks a question: finish the one I shook, or save my own?

### Encore

Once a round, right after one of your fighters goes, spend **3 roar** to go again before they reply. Anyone can take it, even someone who has gone.

The roar also decides who lives, at 5 or more. So every encore is a bet with your own people's lives.

### Roar

Changes to the table in CROWD.md: "turn" becomes "round", and a counterattack earns nothing. Criticals still give 1, but now you make them happen.

## One exchange

Roar is 5. Their spear is marked next, their captain has already gone.

You could axe the spear: axe beats lance, off balance. But the spear goes next and would shake it off. So you spend 3 roar. Encore: your archer puts a sure critical into the spear before it can move, and it goes down. A critical and a kill bring the roar back to 4.

One short. If anyone of yours falls now, they die.

## What each team type does with this

| Team | Here |
|---|---|
| Long Reach | Hits from where you can't hit back. Cross in one trade of moves, not one phase |
| Iron Wall | Grazes barely scratch them. Unbalance, then double damage gets through |
| The Pack | Always trying to catch someone between two of them |
| The Killers | **Any** solid hit from them unbalances, so the second one is a critical. You can see it coming and answer it |
| The Twins, the Giant | Need two moves a round, or two sides trade badly. An open problem |

## What a quick test showed

Thousands of simulated fights, with a simple computer playing both sides. Good for finding broken rules, no use for telling whether it is fun.

- The mockup's fight, three against four, lasts about 4 rounds and 17 moves, with about 3 criticals. The simple player wins roughly two in three.
- **Starting distance matters a lot.** With equal teams starting at opposite walls, whoever moved first won only 24%, because walking up means getting hit first. Starting a few tiles closer made it 43%. So arenas should place teams within reach.
- Not tested: hazards, shoving, striking twice, healing, growth, or a person playing well.

## Shoving

None of this needs it. If Tyler wants it, it fits: a shove into a wall or another fighter could knock someone off balance, so it would matter in arenas without pits.

## How hard to build

Judged from the siege prototype's code and general knowledge of the game. Not yet checked in the source.

| Part | Guess |
|---|---|
| Graze, sure criticals, one hit back, Brace | **Easy to medium.** All inside the damage calculation we already changed for skills |
| Encore | **Easy to medium.** The game's dancers already give someone a second move |
| Off balance mark over a fighter | **Medium.** Like the icons for poison and sleep |
| **Trading turns** | **The hard one.** The game runs a side at a time, and saving, the computer's orders and turn events all lean on that. Test it first |
| Computer that recovers, sets up and finishes | **Medium to hard** |

If trading turns proves impossible, everything else still works with normal phases, and "recovers when they move" makes setups last through your whole turn.

## Set aside, in case this isn't fresh enough

- **Picking a strike** (quick, heavy, feint) against a hidden guard. Exciting in a duel, slow when every attack asks for it. Could be kept for duels.
- **Stamina** spent on moves and attacks. One more number to watch, and the roar already does this job.
- **Showing every enemy's full plan.** Turns it into a puzzle, and leaves the crowd little to gamble on.

## If Tyler agrees, this changes

- **CROWD.md:** the roar table, and rounds instead of turns
- **TEAM.md:** the Huntmaster's gift (mark: the first hit unbalances), the Peerless (+15 critical), the Ghost (+20 avoid), the Reaper (counts counterattacks)
- **BUILDS.md:** showpieces unbalance more easily instead of raising a critical chance, and Red Ribbon already gives up hitting back
- **ARENAS.md:** starting tiles closer together, hazards counted in rounds
- **DESIGN.md:** behaviors B7 and B16, new ones for the rules above, and milestone 2

## Questions for Tyler

1. Trading turns, or keep whole-team turns?
2. Is spending roar on an encore a good bet, or should the roar only protect people?
3. Is no missing at all right, or do you want some luck back?
