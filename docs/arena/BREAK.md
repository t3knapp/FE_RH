# Break time: how a team comes together

**The Core is the leading option.** Tyler, 2026-12-28: "Yeah I think the core sounds good, well noodle on that idea some more." Its details are all still open, and the other three stay here for comparison.

Where this started. Tyler, 2026-12-28: "the break time needs fleshing out. I feel like decisions on the feel of the team happen there. Like do we start with full team or build up members? Should we be swapping teammates a bunch or growing same units in a run."

A run has nine fights, so **only eight breaks**. Each should change the team in a way you can feel.

**The same in every version:** the noble always stays, everyone alive trains one mark and heals a third for free, and you choose your road.

## The versions at a glance

| | You start with | People come and go | Weakish to monster | Every run different | The run feels like |
|---|---|---|---|---|---|
| **1. The Family** | Four | Only when someone dies | Best | Weakest | Raising four people you'd hate to lose |
| **2. The Core** | Three | One or two stay, the rest change | Strong | Strong | Building around a star |
| **3. The Revolving Door** | Two | Almost every break | Weakest | Best | Drafting a deck |
| **4. The Stable** | Four, up to six | You own six, send up to four | Spread thin | Medium | Running a gym |

## 1. The Family

You choose the whole team on day one and keep it.

**One break:** Sen is one mark from Assassin. You pick one of three: a sword for Sen, a lesson for Cael, or a charm. Nobody new is ever offered unless there is a gap.

- **Good:** the strongest growth, and a death really hurts.
- **Bad:** the biggest choice of the run is over before the first fight. One early death can sink you.
- **Conflicts:** the Warlord would only choose a team size once. A run would show four or five fighters, not the eight in [TEAM.md](TEAM.md).

## 2. The Core (leading)

You start with the noble and two others. After each win you are shown three things and keep one: usually a recruit, a piece of gear and a training boost.

**The fourth place fills by fight 3 or 4.** After that, taking a recruit means someone leaves, **and whoever leaves teaches one of their marks to someone who stays.** So swapping people feeds the ones you keep. Changing the team and growing a monster stop being opposites.

**One break, after fight 4:** the team is the noble, Orsa the Crusher, Brother Cael and little Sen. You are offered:

- **Vey,** a Blade with two pasts, one of which Orsa shares
- **A net**
- **A lesson,** which would bring Cael a mark closer to Bishop

Take Vey and someone goes. Sen leaves, and teaches Orsa a Wind mark on the way out. That puts Orsa a step nearer Berserker, and starts a shared past with Vey. But you walk away from the net, and the next fight is a captain you wanted to pin.

- **Good:** each pick touches growth, pasts and gear at once. Eight breaks might be three recruits and five other picks.
- **Bad:** the most to explain. Letting someone go must be quick, or it becomes a chore.
- **Conflicts:** small ones, listed below.

## 3. The Revolving Door

You start with the noble and one other. Every win offers three fighters, some of them rivals you just beat. They arrive ready to fight, at the strength of that part of the run.

**One break:** three faces, each with a class and two pasts. Take one, drop one, go.

- **Good:** the closest to a deck. Pasts would click together in new ways all the time.
- **Bad:** nobody is yours long enough to grow. Only the noble becomes a monster.
- **Conflicts:** Tyler's own test for growth, and most of [GROWTH.md](GROWTH.md). Marks and epithets would hardly matter for anyone but the noble.

## 4. The Stable

You own up to six and choose who fights each time. The others rest, heal and train.

**One break:** Orsa is wounded. Rest her and send Cael, or risk her because the next team is all armor?

- **Good:** wounds and enemy types give you a real decision before every fight.
- **Bad:** the most menus. Training is spread over six, so fewer of them become monsters.
- **Conflicts:** "teams to like 3 or 4 characters" and "no bench" in TEAM.md. **It also breaks the Warlord,** who could own six people and still fight alone for the full bonus.

## Why the Core

- It answers "swap or grow" with both, each feeding the other.
- Late recruits already fit: [GROWTH.md](GROWTH.md) has them arrive with two marks in circuit 1, four in circuit 2 and seven in circuit 3.
- **Every recruit stays a real question for the Warlord.** An empty place is strength, and taking gear instead keeps it.
- Matching pasts happens without being forced. If pasts are dealt at random from the eight, a new recruit shares at least one with a team of three (the noble's one past and two each for the others, all different) about 89% of the time. With only the noble and one other it is 64%.

## Two others or one at the start?

I ran the [fight simulator](https://github.com/t3knapp/FE_RH/pull/3) for fight 1, with 400 fights each, and rivals at the weaker fight 1 strength. Each figure is how often the team wins with the noble alive, give or take 5 points.

| Rivals in fight 1 | Noble and one other | Noble and two others | Warlord alone |
|---|---|---|---|
| Two | 58% | 84% | 90% |
| Three | 30% | 72% | 70% |
| Four or five, as written now | 5% | 34% | 37% |

Only the last column has the Warlord's bonus.

**Any start below four needs a smaller fight 1.** With one other, it has to be two rivals, and those need to be weaker still. A Warlord then walks through it alone, which spoils "expert challenge". **So I'd start with two others against three rivals,** and go back to four by fight 3. There, three people win 65% and a full team 89%, so filling the fourth place matters.

## What would have to change for the Core

| Document | Now | Would become |
|---|---|---|
| TEAM.md | Two fighters picked from five | Same, two at the start |
| TEAM.md | Buy fighters at the market | Recruits mostly come from the pick. The market is the backup, and always fills a gap |
| CROWD.md, TEAMS.md | Four or five rivals in every fight | Three in fight 1, four by fight 3 |
| PATH.md | Each fight has one fixed prize | The road shows what kind of pick it leads to, such as better recruits or better gear |
| RUN.md | 40 coins a run go on new fighters | Smaller purses, or more left for freedom |
| HOUSES.md | One extra mark per fighter per circuit | Must hold for picks and goodbyes too. Without it, a lesson every break makes a champion by fight 4 and doubles the Warlord's bonus two fights early |

**Still to test:** a small Warlord team spends the same eight picks on fewer people, so each one gets more. That could tip the balance back toward going alone.
