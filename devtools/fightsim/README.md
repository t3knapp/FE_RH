# Fight simulator

Compares combat rules by playing the same random fights under each one. A design tool, not hack code. Written for Python 3.11 or newer and tested on 3.13, nothing to install.

Run these from this folder:

```
python3 encore.py                    # 5,000 even fights, both sides with the same fighters
python3 encore.py --unlike           # different random fighters on each side
python3 encore.py --extra 1          # rivals bring one more
python3 encore.py 1200 --planner     # your side thinks ahead, about 5 minutes on 4 cores
python3 encore.py --crits            # the new base crits, and sure crits for 3 roar
python3 warlord.py 100               # the Warlord house at every team size and stage of a run, about a minute
python3 pasts.py Soldier 100 --same  # one of the Past Lives, with and without it, about a minute and a half
python3 pasts.py Duelist+Thief       # two at once, held by two armed teammates, to see whether they and their pair effect beat the two apart
python3 tricks.py                    # the Dirty Tricks set, every mix of tricksters and plain fighters, about 90 seconds
python3 classes.py 3 100             # every class at level 3 in the same place of the same teams, about 7 minutes. Levels 1, 3, 6, 9
python3 classes.py 6 80 --of Blade --without second   # what a second power adds, for one starter
python3 classes.py 1 60 --alone       # how many first-circuit gladiators one fighter beats alone, level by level
python3 beasts.py 3 200               # the Beastmaster: a Lord with three beasts against a Lord with three people, about 2 minutes. Levels 1, 3, 6
python3 beasts.py 3 200 --compare forms --claws 10   # or food, kinds, packs
python3 stages.py 120                # eight stages of a run, with poor or good gear, weaker or stronger powers, or one fighter short, about 10 minutes
python3 stages.py 100 --stage 8 --case typical "good gear" --details   # part of that, with who fell, when, and who did the damage
python3 runs.py 200                  # whole runs of nine fights, and how many finish, for every build and way to pay roar, about 4 minutes each
python3 runs.py 200 --shop --case "saves roar" "thinks ahead"   # part of that, with a shop that sells good gear
python3 chants.py 100 --only Boo Scars   # Chants, with and without each one, for random teams and teams that want it
python3 lives.py 100 --only Duelist  # Past Lives on today's classes, with two and three sharing. --runs plays whole runs, for Scholar
python3 mastery.py 400               # weapon mastery over whole runs, with steel as the floor. --perks weighs the four perks, and with --choices what a lance or an axe could do instead, --harder makes the rivals tougher
python3 bosses.py 150 --kind typical --fight 3   # the bosses against teams that really reach them. --hide 2 only keeps away for two turns
python3 firstfight.py 300             # the first real fight as the game has it: is a set-up worth a turn, and does whoever steps forward live? --nine does all nine fights
python3 mastery.py 400 --rule misses  # the same with hits that can miss, the design's rule. bosses.py takes it too
python3 -m unittest                  # the checks
```

The first three encore runs take about 20 seconds each on 4 cores.

- **`fight.py`**: the board, the rules in `docs/arena/COMBAT.md`, two computer players, and `compare`, which plays every matchup once per rule with the same units, tiles and dice seed.
- **`encore.py`**: an example of testing a rule.
- **`warlord.py`**: an example of testing a house. It has the growth numbers, rival teams by circuit, and which of those numbers are guesses (marked `*`). Rivals are made tougher or weaker so an ordinary full team wins, with the Lord alive, about 80% of fights. `--as-written` turns that off, and `--foes` picks a kind of rival team.
- **`tricks.py`**: the Dirty Tricks set, which has its own rules and so its own small engine. 900 random fights matched its playable copy exactly, whole board, every turn. How well your side plays depends on `--looks`, so compare teams at the same number.
- **`pasts.py`**: an example of testing bonuses that a team shares. `--same` gives the teammates the past's weapon, `--behind` makes whoever shares a past pay for it with a weaker teammate, `--save` never spends roar, and `--first` plays Duelist, Thief and Priest as first written.
- **`classes.py`**: the arena classes. Stats come straight from `docs/arena/classes/data/classes.json`, so a changed number there counts at once. The rules of tricks and powers are written out in the code, so a changed rule needs a change here. Readings and guesses are marked `*`. Rivals are evened out so a random team wins about 63%. `--ward` sets how well they resist magic, which decides much of how good casters look. `fight_of(..., shared=...)` and `play(..., shared=...)` make the first fighter a support Lord who lends those powers to teammates close by, and the switches at the top of `ClassFight` try out rule changes, for example `changes={'charges': 3}`.
- **`beasts.py`**: the Beastmaster's beasts, food and forms, from `docs/arena/HOUSES.md`, on top of `classes.py`. The Lord, the rivals, the tiles and the dice are the same as for a team of people.
- **`stages.py`** ([results](../../docs/devtools/STAGE_SIMS.md)): a typical team at eight stages of a run, built from `classes.py`. Gear is a stand-in until item packs are designed: more attack, fixed for each stage in `GEAR`. Rivals are evened out so the typical team wins about 80% with the noble alive, so read the gaps between cases before the totals.
- **`runs.py`** ([results](../../docs/devtools/RUN_SIMS.md)): whole runs, with wounds, deaths, recruits, lessons and the rest action carried over, as `docs/arena/BREAK.md` and `RUN.md` have them. `TOUGH` is how strong the rivals of each fight are. `--tune .95 .8` works it out again, for the typical teams that really reach each fight, in about 20 minutes. `stages.py` keeps its own rivals, because it compares cases at full health.
- **`chants.py`** ([results](../../docs/devtools/CHANT_SIMS.md)): what roar can buy with each Chant. `offers` lists it and `pay` does it, so a new purchase goes there. Your side buys only what looks better after the rivals' reply.
- **`lives.py`** ([results](../../docs/devtools/PAST_SIMS.md)): Past Lives on the class rules and today's roar rules. `pasts.py` keeps the earlier version with plain fighters.
- **`mastery.py`** ([results](../../docs/devtools/MASTERY_SIMS.md)): weapon mastery, and runs where steel is the floor and weapons come from packs. Its `TOUGH` belongs to those runs only.
- **`bosses.py`** ([results](../../docs/devtools/BOSS_SIMS.md)): the five bosses of `docs/arena/BOSSES.md`. Each is a kind of fight with one bent rule. `--drops`, `--grip`, `--prize`, `--health` and `--attack` try out changes. `--even-out` works out how strong each must be, in about 40 minutes.
- **`firstfight.py`** ([results](../../docs/devtools/STURDY_SIMS.md)): the first real fight, with the numbers and the floor of `game/tables/foundation.toml` and `game/arenas/colonnade.toml`. A changed number there counts at once. `RULE` is how much sturdier rivals are than `warlord.py` has them.
- **Hit and miss** ([results](../../docs/devtools/MISS_SIMS.md)): `Misses` in `fight.py` is the rule of B81 in `docs/DESIGN.md`. Only `mastery.py` and `bosses.py` have rivals tuned for it, with `--rule misses`. Everything else still plays with grazes, half damage on a bad roll.
- **`record.py`**: what every fight writes down for its result besides who won. In your own code, call `go` rather than `act` for an extra move, or it won't be counted.

`encore.py`, `warlord.py`, `pasts.py`, `tricks.py` and `stages.py` take `--details`: who fell and on which turn, damage and downs for each fighter, and how often each move was used.

## Tests

`python3 -m unittest` runs in about a minute, and on every pull request. Besides the rules themselves:

- **`test_stability.py`**: legal boards after every move, planning that changes nothing, the same results in every process, and clear errors. Add a new rule to `RULES` there and it gets all of that.
- **`test_numbers.py`**: small fixed runs of every tool against `numbers.json`. It fails when a change moves the balance numbers, on purpose or not. Its first lines say what to do then.

## Testing a new rule

1. Write a `Mechanic` with `start` and `after_side`, as `Encore` does. If the rule changes what a blow does or what a fighter may do, it belongs in `Fight` itself.
2. Give `compare` a dictionary of them. Always include the rules without it.
3. Read `print_table`, then `difference` for the gap between two rules and its margin. A gap smaller than its margin means nothing.

## Reading the table

- **lost per fight**: your fighters who die for good because the roar was below 5, over all fights.
- **lost per win**: the same, counting only fights you won.
- **clean win**: won, and nobody died for good.
- **health left**: percent of the whole team's full health at the end, in all fights, with the fallen as none.
- **end roar**: what is left at the end, which is also your pay.
- **unfinished**: fights that ran out of turns. They count as not won.
- **37% (-36 ±9)**: 37%, which is 36 points below the comparison in the same fights, give or take 9. If the margin is bigger than the gap, it means nothing.

## The two players

The simple one takes the best-looking hit, one fighter at a time, and always plays the rivals. The planner plays out each choice through the rivals' reply. If a result holds for both, it probably isn't the computer playing badly.

**Checked:** `test_mockups.py` plays the same fights in the playable mockups' own code, kept in `mockups/`, and compares how they end. It needs node, and is skipped without it. It covers the rules the mockups have. Crits, striking twice, magic and the Warlord are newer than the mockups, so only the other tests check those.

**Not simulated:** hazards, shoving, nets, healing, charms, epithets, legend powers, wounds and money carried between bouts, the crowd's demands. Striking twice and magic exist, but only `warlord.py` and `pasts.py` use them. You always move first. Trust differences between rules, not the exact numbers.
