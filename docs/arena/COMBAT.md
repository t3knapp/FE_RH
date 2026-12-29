# How a fight works

**Proposal, 2026-12-28.** Tyler: "I want this to feel somewhat fresh, not just FE combat. Let's think on how much to use, what to scrap and what to add."

**Settled so far:** the first version had sides trade moves one fighter at a time. Tyler leans the other way: "I think all at once would make the fights shorter which I like." So your whole team moves, then theirs.

Where this differs from [CROWD.md](CROWD.md), [BUILDS.md](BUILDS.md) or [TEAM.md](TEAM.md), those files stay as they are until Tyler agrees. The list of what would change is at the end. Try it: [Encore](https://claude.ai/artifact/XpenbzruYKy2C4EPjUHrZM), a small playable fight.

## Gameplay sets

Tyler wants several ways to fight, stored by name, to compare by playing.

| Set | In one line | Where it stands |
|---|---|---|
| **[Encore](https://claude.ai/artifact/XpenbzruYKy2C4EPjUHrZM)** | One fighter sets up, the next finishes, the crowd pays for one move more | "Seems kinda fun. Let's keep this as a possible gameplay set." The encore itself "feels too free". The rest of this file |
| **[Dirty Tricks](https://claude.ai/artifact/WcC5Dw8YfpGfJUQrEAdpXo)** | A trapper, an enchanter and a hexer pile troubles on rivals until they come undone | "Seems alright." The enchanter may be weak, being fixed. [DIRTY_TRICKS.md](DIRTY_TRICKS.md) |
| **[Bad Blood](https://claude.ai/artifact/M6qP8bkp3oEjvdRF897vfV)** | Both of the above together, plus poison that builds up and bursts | "Hmm poison seems strong." Poison is shelved. [BAD_BLOOD.md](BAD_BLOOD.md) |
| **[Low Blows](https://claude.ai/artifact/UaXCUWbg23r8J5tM6gLArP)** | Encore and Dirty Tricks together, without poison | "Demo is fine." [LOW_BLOWS.md](LOW_BLOWS.md) |
| **[Full Voice](https://claude.ai/artifact/35isvWiq2BRt43FEsQn4c2)** | Low Blows with a Lord on your side, the version 1 roar rules, and three Chants to pick | "Seems good! Fights are hard haha." [CHANTS.md](CHANTS.md) |
| **[Pocket Sand](https://claude.ai/artifact/FWP7XoHRzRHYgmh26bSYmw)** | Full Voice with a bag of one-use items and a Witch who curses your team | "Alright, maps will need to be a bit cooler as we go on." [POCKET_SAND.md](POCKET_SAND.md) |
| **[Bad Footing](https://claude.ai/artifact/Y2NwQhQE6zkE67PCXd1nNG)** | Pocket Sand in five arenas, from calm to wild | "Dude those levels are sick." [BAD_FOOTING.md](BAD_FOOTING.md) |
| **[Main Event](https://claude.ai/artifact/DYSc5Vr9VDEC2AaV5ieJzW)** | The five bosses, each on a stage of their own | New, waiting for Tyler to play it. [BOSS_STAGES.md](BOSS_STAGES.md) |

Tyler said "meh" to secret stances, stamina, and an arena that does the killing.

## Under every set

Tyler, 2026-12-28, on what to keep from Fire Emblem. This wins over anything below that disagrees.

- **The core weapon triangles stay.** Every new weapon is one of the existing types. "Good bones."
- **Speed matters.** Striking twice when much faster stays.
- **Everyone has a base chance to crit,** and some classes are built around it.
- **A sure crit always costs something.** See Crits below.
- **Special situational weapons stay,** like an armorslayer.
- **Rescue becomes a swap:** trade places with a teammate.
- **Support bonds: "meh".** Left out. Support *roles* are wanted, and are what Dirty Tricks is about.

### Crits

Tyler: "Yeah we need base crit and some classes will be built around it. I think situations that do certain crit we will need to be careful about it costing something for sure." The numbers are Claude's proposal. Tyler accepted the price for version 1.

- **Base chance:** a fighter's skill, in percent, so about 3 to 9 at first. Class, weapon and training add to it. The forecast shows it.
- **It grows.** A weakish unit crits now and then, and a finished crit class does it often. That is part of the "growing into a monster" feeling Tyler wants.
- **Damage:** double. Perhaps triple as the reward of a finished crit class.
- **Off balance** adds 30 to the chance of whoever hits next. It no longer makes the crit sure for free.
- **A sure crit costs 3 roar,** on someone off balance. It comes out of the same crowd that keeps your fallen alive and pays for an encore, so you can rarely afford both.
- **Rivals** have low chances and cannot buy a sure crit. The Killers are the exception, and the road map warns you.
- Any other source of a sure crit, such as the Huntmaster's mark, needs its own price before it goes in.

Why 3: in an early test, a price of 2 helped about twice as much and 4 hardly at all. Making the attacker end off balance instead looked like a price but set off chains of sure crits.

### Spending roar: encore and sure crits together

The roar rules are in [CROWD.md](CROWD.md), accepted by Tyler for version 1. This is why the prices are what they are.

**Encore now needs a roar of 4 or more, and still costs 3.** Before, 3 was enough, and fights start at 3, so it was there on turn one every time. Tyler: it "feels too free".

5,000 simulated even fights each, about 1.4 points of error, with the crit rules above:

| You can use | You win | Lost for good a fight |
|---|---|---|
| Neither | 55% | 2.30 |
| Sure crits | 60% | 2.29 |
| Encore as stored, on turn one only | 71% | 2.11 |
| **Encore needing 4** | **60%** | **2.35** |
| Encore needing 5 | 56% | 2.46 |
| **Both, encore needing 4** | **63%** | not reported |

At 4 it is worth as much as a sure crit, so choosing between them is a real choice. You can use it on turn one in about a third of fights, and only after earning roar that turn. At 5 it almost disappears, about once in four fights.

The simulator is in `devtools/fightsim`, in [PR 3](https://github.com/t3knapp/FE_RH/pull/3).

**The stored Encore mockup keeps its free sure crit,** because it is saved as Tyler played it.

### Small rulings

Questions the simulator raised. Tyler answered the first two on 2026-12-29.

- **A disarmed archer can't shoot.** Other disarmed fighters still fight on with 4 less attack. Not decided: whether a disarmed archer can still hit someone right next to them.
- **A Priest who gets back up can hit back straight away.** This was the first Priest from Past Lives. The [version now proposed](PAST_LIVES.md) heals instead, so nobody gets back up.
- **Still open:** may a fighter who strikes twice knock a rival off balance and then finish them alone, or does finishing take a teammate?

### Fits the growth curve

Checked by hand against the table in [GROWTH.md](GROWTH.md). It counts solid hits. Three things follow:

- **Damage can be 0.** Armor that beats an attack stops it completely, criticals included, so a legend really cannot be hurt by an ordinary gladiator. The simulator and the mockups still deal at least 1.
- **Grazes don't spoil the monster moments.** Two strikes down an ordinary circuit 1 gladiator (20 health) even if both graze, for a legend (14 and 14) and for a champion (11 and 11). In bout 1, grazes make fights a little longer than the table says.
- **Dirty Tricks deals fixed damage,** such as 14 for coming undone. That is most of a beginner's health and little to a legend. If Tyler picks that set, those numbers must grow with the trickster.

# Encore

As stored and as Tyler played it. "Under every set" above wins where they differ: the sure critical is no longer free, and an encore needs roar 4.

## The idea

**Keep the turns. Make each one a combination.** In normal Fire Emblem your fighters mostly hit things separately. Here one sets a rival up, the next finishes them, and the crowd can pay for one move more. Fights should end in about three or four turns.

## Keep, change, scrap, add

| Keep | Why |
|---|---|
| Your whole team moves, then theirs | Short fights, and room for combinations |
| Grid, movement, ranges | It works, and it suits a phone |
| The forecast before you strike | You always know the odds |
| Sword, axe, lance triangle | Everyone knows it, and it gets a bigger job below |
| Special weapons, like an armorslayer | The right tool at the right moment |
| Classes, stats, weapon wear | Your growth plans live here |
| Striking twice when much faster | It is the payoff for training Wind. Watch it: with no misses it gets stronger |
| Battle animations | Half the charm |

| Change | From | To |
|---|---|---|
| Misses | Nothing happens | A graze, for half damage |
| Criticals | Luck | Earned, by knocking someone off balance |
| Hitting back | Every time, free | Once a turn each |
| Wait | Does nothing | Brace: the next hit is halved and can't unbalance you |

| Scrap | Why |
|---|---|
| Winning by sitting still | You hit back only once a turn, and it earns no roar |
| Dodge tanks | Untouchable or dead, with nothing between |
| Terrain that helps you dodge | Arenas have hazards and pillars instead |
| Support bonds, fog, surprise reinforcements | Clutter on a one-screen fight with four people |

| Add | In one line |
|---|---|
| **Off balance** | Set someone up, then someone else finishes it |
| **Encore** | Spend the crowd's love to go twice |
| **Swap** | Trade places with a teammate next to you, instead of Rescue |
| **Reach** | Tap a rival to see everywhere they can hit |

## The rules

### Turns

- You move everyone in any order, then they do. Everyone's one hit back returns when your turn starts.
- **Teams start within reach of each other,** so nobody spends turns walking.

### Off balance

A solid hit, not a graze, knocks someone off balance if either is true:

- your weapon beats theirs, or
- they are caught between two of their enemies, on opposite sides. This is how bows, magic and even matchups get in on it.

Someone off balance cannot hit back, and **the next blow is a sure critical** for double damage. It ends when they are hit or when they next move, so finish them this turn or lose it. A counterattack can do it too.

**It works on you.** Two rivals can set up and finish one of yours in a single turn. Your answers: stay out of reach, don't get caught between two, or Brace.

### Encore

Once a turn, spend **3 roar** to send in someone who has already gone.

The roar also decides who lives, at 5 or more. So every encore is a bet with your own people's lives.

### Roar

As in [CROWD.md](CROWD.md), except that this stored set has a free sure critical and an encore from 3 roar.

## One turn

Roar is 5. Their spear has 20 health.

Your axe hits it for 11. Axe beats lance, so it is off balance. Your archer lands the sure critical and it goes down: roar 7. Your sword cuts their brute, sword beats axe, off balance. Everyone has gone.

For 3 roar the archer could finish the brute too. Roar drops to 4, the critical makes it 5, and only a kill makes it 6. Two rivals still have a turn to come, and the crowd saves nobody below 5. Pay, or stay safe?

## What each team type does with this

| Team | Here |
|---|---|
| Long Reach | Hits from where you can't hit back. Start close, use pillars, and rush |
| Iron Wall | Grazes barely scratch them. Unbalance, then double damage gets through |
| The Pack | Always trying to catch someone between two of them |
| The Killers | **Any** solid hit from them unbalances, so the second one is a critical. Strike first, or Brace |
| The Two Captains, the Giant | Two sides of you around one of them is easy, so they shake off the first unbalance each turn |

## What a quick test showed

Hundreds of simulated fights per setup, with a simple computer playing both sides. Good for finding broken rules, no use for telling whether it is fun.

- The mockup's fight, three against four, takes about 3.5 turns and the simple player wins about four in five.
- **Encore is too free as it stands.** Tyler: it "feels too free, like on the first turn of every fight I would use it I think." The simulator in `devtools/fightsim` agrees. Over 5,000 even matchups, using it on turn one wins 69% against 50% without it, for about 0.3 more fighters lost for good per win. An earlier note here said the win rate hardly moves. That came from one lopsided fight and was wrong. The fix is under "Spending roar" above.
- **Moving first is about fair when teams start close.** Equal teams: first mover wins 56% starting close, 41% from opposite walls, where walking up means being hit first.
- **A worry:** your toughest fighter can go down in one enemy turn if two rivals combine. That is fair in theory and may feel cheap. If it does, make their criticals one and a half times instead of double.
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
| Computer that sets up and finishes | **Medium.** It has to pick its order of moves, not only its targets |

Keeping normal turns removes the riskiest piece of the first version.

## Set aside, in case this isn't fresh enough

- **Trading moves one fighter at a time.** Tyler prefers whole-team turns.
- **Picking a strike** (quick, heavy, feint) against a hidden guard. Exciting in a duel, slow when every attack asks for it. Could be kept for duels.
- **Stamina** spent on moves and attacks. One more number to watch, and the roar already does this job.
- **Showing every enemy's full plan.** Turns it into a puzzle, and leaves the crowd little to gamble on.

## If Tyler agrees, this changes

- **TEAM.md:** the Huntmaster's gift (mark: the first hit unbalances), the Peerless (+15 critical), the Ghost (+20 avoid), the Reaper (counts counterattacks)
- **BUILDS.md:** showpieces unbalance more easily instead of raising a critical chance, and Red Ribbon already gives up hitting back
- **ARENAS.md:** starting tiles closer together
- **DESIGN.md:** new behaviors for the rules above, and milestone 2

## Questions for Tyler

1. Is no missing at all right, or do you want some luck back?
