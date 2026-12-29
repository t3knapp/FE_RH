# Break time: how a team comes together

**The Core is the leading option.** Tyler, 2026-12-28: "Yeah I think the core sounds good, well noodle on that idea some more." Its details are all still open, and the other three stay here for comparison.

Where this started. Tyler, 2026-12-28: "the break time needs fleshing out. I feel like decisions on the feel of the team happen there. Like do we start with full team or build up members? Should we be swapping teammates a bunch or growing same units in a run."

A run has nine fights, so **only eight breaks**. Each should change the team in a way you can feel.

**The same in every version:** the noble always stays, everyone alive gains a level and heals a third for free, and you choose your road.

## Decisions to make about the Core

In this order, because each one leans on those before it. **The first is decided, the second mostly, the fourth and fifth except for some details, and the rest are open.**

### 1. When do you choose your reward? Decided

**Before the fight.** Tyler, 2026-12-28: "Yeah let's do before a fight for reward."

The road shows what kind of reward each fight pays: a recruit, training, or things to fight with (item packs and consumables are [a draft](REWARDS.md)). You choose the road, and after a win you keep one of three offers of that kind. So a tough team can be guarding exactly what you need.

Most routes should reach a recruit before fight 3, and a team that passed them up can still ask for one from the big fight. See [REWARDS.md](REWARDS.md).

*Turned down: every win offering a mix of all three. More surprising, but some offers would be useless and the road would matter less.*

### 2. How does training work? Mostly decided

**Everyone gains levels from every fight.** Tyler, 2026-12-28: "exp (levels) is a static reward, like gold in slay the spire. A reward can give more. Maybe we auto promote at a certain level? So the extra exp leads to early promote."

**At a promotion you pick the class.** Tyler: "you get 2-3 options that vary in theme."

This replaces training marks and class recipes. Promoting by itself at a set level was a "maybe", and we work on it as the plan. The levels, the pacing and what else this changes are in [REWARDS.md](REWARDS.md).

### 3. What does someone leave behind when you let them go?

| Option | Good | Bad |
|---|---|---|
| **Nothing. They keep the gear they carry** (my pick now) | Simple, and Train stays worth picking | A goodbye is only a cost |
| **One lesson (about a level) for someone who stays** (my old pick) | Swapping people feeds your star | Recruits now join at about the team's level, so swapping someone would give you all of Train plus a new face |
| **Coins** | Simple | Selling people, and it says nothing about who they were |
| **One of their pasts** | Could build wild teams | Pasts are fixed on purpose. Has to wait for the Past Lives step |

### 4. What happens when a fighter goes down? Decided, details proposed

**In a fight you win, the crowd decides.** Tyler, 2026-12-29: "Yeah I like that balance, leave roar as is." The rule in [CROWD.md](CROWD.md) stays as written: at roar 5 or more they live and come back hurt, below that they die for good. Roar spent on attacks is roar you don't have when someone falls, and nothing is added to make saving easier.

**What "hurt" means:**

- They start the next fight at **half health** (Claude's draft, no objection from Tyler). The free healing between fights doesn't help, but Patch up at a rest does. Healing in the fight works as usual.
- **If they go down again, the crowd can save them again.** Tyler, 2026-12-29: "Nah let them bes saved by crowd again, that is good crowd management". So it is the same roar rule every time.
- After that one fight they are fine again, unless they went down in it.

They always fight. Sitting out was in the draft, but a hurt fighter is worth far more than an empty place (numbers below).

The dead fighter's gear stays with you. Replacing them is the next decision.

*Turned down: nobody dies in a win. Falling twice in a row means death whatever the roar.*

### 5. What do you do at a rest? Decided, details proposed

Tyler, 2026-12-29: "I would penalize there and make it between 3 choices. So death costs a rest "action" and you may lose your cool synergy if you don't roll well."

**After every win you get two things:** the reward the road promised, and one rest action. Everyone also heals a third for free, as before.

| Action | What it does |
|---|---|
| **Recruit** | One roll of three random fighters. Take as many as you have empty places |
| **Train** | One extra lesson for one fighter, still at most one per fighter per circuit |
| **Patch up** | Everyone is back to full health and nobody is hurt any more |

The three actions are Claude's suggestion. How recruiting works is Tyler's, 2026-12-29: "But I'd go same levelish I think. And make recruit fill multiple slots but you don't get two rolls only one roll of 3 to choose from. We'd hard bake in level and gear offered per stage. Mid gear, not horrible but not sick".

**What a recruit brings, by stage (numbers proposed).** Their level is that of a teammate who never had an extra lesson:

| After fight | Level | Classes | Weapon |
|---|---|---|---|
| 1 | 2 | Starting class | Common |
| 2, 3, 4 | 3, 4, 5 | First class | Common, uncommon from fight 4 |
| 5, 6, 7 | 6, 7, 8 | Both classes | Uncommon |
| 8 | 9 | Both, one as a legend | Uncommon, and a common item |

They never bring rare gear, a charm or an epithet. Their classes are already picked, so you get what you roll. If legend ends up needing epithets, the last row changes.

**How it fits the rest**

- **A recruit from the road** works the same way: one roll of three, fill what's empty. It saves you the rest action.
- **The fourth place** needs no rule of its own. You start with the noble and two others, and the first Recruit fills it.
- **With a full team** you can still recruit by letting someone go first.
- **A Warlord** can leave places empty.
- **The old stops on the road** overlap with this: the yard is Train, the surgeon is Patch up, and hiring is Recruit. I'd drop those three. Whether a market and a smith stay is decision 6.

**Can a run recover?** Yes, now always. However many people die in a fight you win, one rest makes you four again. A script played whole runs at the simulator's death rates. The road paid a recruit in a third of its fights and at every big one:

| Rest actions spent on Recruit, of 8 | Easier fights | Closer fights |
|---|---|---|
| Road pays recruits too | 2 | 3 |
| Road never does | 4 | 6 |

That counts filling the fourth place, and assumes you win every fight.

**Does a death still cost enough?** I think so. In the fight simulator, 300 fights a row against rivals a random team of four beats 71% (level 3) and 64% (level 6) of the time:

| Change to a team of four | Level 3 | Level 6 |
|---|---|---|
| One fighter has a level's worth of extra stats | +13 | +10 |
| One fighter is hurt | -12 | -8 |
| Two are hurt | -23 | -18 |
| One place is empty | -54 | -40 |

The error is 5 to 7 points. Reading it:

- **Going in short is close to losing,** so after a death you will nearly always recruit. The price is the training or healing you gave up, about 10 points either way. Training lasts, healing covers one fight.
- **You also lose their extra lessons and epithets,** and the classes you chose for them.
- **The roll may not fit.** If pasts are dealt at random, one past you want shows up among the three about 58% of the time, and the exact pair about 10%.
- **A second death in the same fight costs no extra action.** It only costs what those people had, and a worse pick from the same three.
- **Someone you never invested in is cheap to lose.** That seems right, but watch whether players start throwing people away.

Not tested: a run of fights in a row, epithets, gear, or how much a matching team is worth.

**Watch for:** a Warlord alone can train only once a circuit and never recruits, so most of their rests offer only Patch up. They may need a better use for it.

### 6. Where do shops and coins fit?

| Option | Good | Bad |
|---|---|---|
| **One shop before each circuit's big fight, and you can turn down all three offers for a few coins** (my pick) | A way to fix bad luck, and a Warlord who wants nobody still gets something | Coins need a careful budget, since they also buy freedom |
| **A shop at every break** | Most control | Takes the sting out of the offers, and more menus |
| **No shops. Coins only buy freedom** | Simplest | Bad luck stays bad luck |

**After these:** which items turn up. That waits for classes, houses and Past Lives, so items can mesh with them.

## The versions at a glance

| | You start with | People come and go | Weakish to monster | Every run different | The run feels like |
|---|---|---|---|---|---|
| **1. The Family** | Four | Only when someone dies | Best | Weakest | Raising four people you'd hate to lose |
| **2. The Core** | Three | One or two stay, the rest change | Strong | Strong | Building around a star |
| **3. The Revolving Door** | Two | Almost every break | Weakest | Best | Drafting a deck |
| **4. The Stable** | Four, up to six | You own six, send up to four | Spread thin | Medium | Running a gym |

## 1. The Family

You choose the whole team on day one and keep it.

**One break:** Sen is one level from Assassin. You pick one of three: a sword for Sen, a lesson for Cael, or a charm. Nobody new is ever offered unless there is a gap.

- **Good:** the strongest growth, and a death really hurts.
- **Bad:** the biggest choice of the run is over before the first fight. One early death can sink you.
- **Conflicts:** the Warlord would only choose a team size once. A run would show four or five fighters, not the eight in [TEAM.md](TEAM.md).

## 2. The Core (leading)

You start with the noble and two others. After each win you keep one of three offers, all of the kind the road promised.

**The fourth place fills early.** After that, taking a recruit means someone leaves. *The older draft below has whoever leaves teach a lesson to someone who stays. Decision 3 now leans against that.*

**One break, after fight 4:** the team is the noble, Orsa the Crusher, Brother Cael and little Sen. You took the road that paid a recruit, and skipped the one that paid gear. You are offered:

- **Vey,** a Blade with two pasts, one of which Orsa shares
- **A Netter,** who could pin the next captain
- **A Hexer** nobody shares a past with

Take Vey and someone goes. Sen leaves, and teaches Orsa a lesson on the way out. That puts Orsa a level nearer champion, and starts a shared past with Vey. But you walk away from the Netter, and the next fight is a captain you wanted to pin.

- **Good:** each pick touches growth, pasts and gear at once. Eight breaks might be three recruits and five other picks.
- **Bad:** the most to explain. Letting someone go must be quick, or it becomes a chore.
- **Conflicts:** small ones, listed below.

## 3. The Revolving Door

You start with the noble and one other. Every win offers three fighters, some of them rivals you just beat. They arrive ready to fight, at the strength of that part of the run.

**One break:** three faces, each with a class and two pasts. Take one, drop one, go.

- **Good:** the closest to a deck. Pasts would click together in new ways all the time.
- **Bad:** nobody is yours long enough to grow. Only the noble becomes a monster.
- **Conflicts:** Tyler's own test for growth, and most of [GROWTH.md](GROWTH.md). Levels and epithets would hardly matter for anyone but the noble.

## 4. The Stable

You own up to six and choose who fights each time. The others rest, heal and train.

**One break:** Orsa is wounded. Rest her and send Cael, or risk her because the next team is all armor?

- **Good:** wounds and enemy types give you a real decision before every fight.
- **Bad:** the most menus. Training is spread over six, so fewer of them become monsters.
- **Conflicts:** "teams to like 3 or 4 characters" and "no bench" in TEAM.md. **It also breaks the Warlord,** who could own six people and still fight alone for the full bonus.

## Why the Core

- It answers "swap or grow" with both, each feeding the other.
- Late recruits already fit: [GROWTH.md](GROWTH.md) has them arrive partly grown, now at about the team's level.
- **Every recruit stays a real question for the Warlord.** An empty place is strength, and taking gear instead keeps it.
- Matching pasts happens without being forced. If pasts are dealt at random from the eight, a new recruit shares at least one with a team of three (the noble's one past and two each for the others, all different) about 89% of the time. With only the noble and one other it is 64%.

## Two others or one at the start?

I ran the [fight simulator](https://github.com/t3knapp/FE_RH/pull/6) for fight 1, with 400 fights each, and rivals at the weaker fight 1 strength (0.65). Each figure is how often the team wins with the noble alive, give or take 5 points.

| Rivals in fight 1 | Noble and one other | Noble and two others | Warlord alone |
|---|---|---|---|
| Two | 66% | 91% | 94% |
| Three | 44% | 83% | 84% |
| Four or five, as written now | 10% | 50% | 54% |

Only the last column has the Warlord's bonus.

**Any start below four needs a smaller fight 1.** With one other, it has to be two rivals, and even then a third of runs would end or stumble at the first fight, while a Warlord walks through it alone. **So I'd still start with two others against three rivals,** and go back to four by fight 3. There, three people win 57% and a full team 83%, so filling the fourth place matters.

**Fight 1 will need fine tuning.** The numbers are so small that a nudge matters: with three rivals at 0.7 instead of 0.65, both the noble with two others and the Warlord alone drop to 60%. At 0.65 the Warlord finds a three-rival fight 1 easy alone, which isn't the expert challenge we want.

## What would have to change for the Core

| Document | Now | Would become |
|---|---|---|
| TEAM.md | Two fighters picked from five | Same, two at the start |
| TEAM.md | Buy fighters at the market | Recruits mostly come from the pick. The market is the backup, and always fills a gap |
| CROWD.md, TEAMS.md | Four or five rivals in every fight | Three in fight 1, four by fight 3 |
| PATH.md | Each fight has one fixed prize | Decided: the road shows a kind of reward, and you pick one of three |
| RUN.md | 40 coins a run go on new fighters | Smaller purses, or more left for freedom |
| HOUSES.md | One extra lesson per fighter per circuit | Must hold for every source of lessons. Without it, a lesson every break makes a champion by fight 4 and doubles the Warlord's bonus two fights early |

**Still to test:** a small Warlord team spends the same eight picks on fewer people, so each one gets more. That could tip the balance back toward going alone.
