# Fight simulator

Compares combat rules by playing the same random fights under each one. A design tool, not hack code. Python 3.11 or newer, nothing to install.

Run these from this folder:

```
python3 encore.py                    # 5,000 even fights, both sides with the same fighters
python3 encore.py --unlike           # different random fighters on each side
python3 encore.py --extra 1          # rivals bring one more
python3 encore.py 1200 --planner     # your side thinks ahead, about 5 minutes on 4 cores
python3 encore.py --crits            # the new base crits, and sure crits for 3 roar
python3 -m unittest                  # the checks
```

The first three take about 20 seconds each on 4 cores.

- **`fight.py`**: the board, the rules in `docs/arena/COMBAT.md`, two computer players, and `compare`, which plays every matchup once per rule with the same units, tiles and dice seed.
- **`encore.py`**: an example of testing a rule.

## Testing a new rule

1. Write a `Mechanic` with `start` and `after_side`, as `Encore` does. If the rule changes what a blow does or what a fighter may do, it belongs in `Fight` itself.
2. Give `compare` a dictionary of them. Always include the rules without it.
3. Read `print_table`, then `difference` for the gap between two rules and its margin. A gap smaller than its margin means nothing.

## Reading the table

- **lost per fight**: your fighters who die for good because the roar was below 5, over all fights.
- **lost per win**: the same, counting only fights you won.
- **end roar**: what is left at the end, which is also your pay.

## The two players

The simple one takes the best-looking hit, one fighter at a time, and always plays the rivals. The planner plays out each choice through the rivals' reply. If a result holds for both, it probably isn't the computer playing badly.

**Checked:** with no encore and with encore at every chance, 600 fights each ended exactly as in the playable mockup, given the same dice.

**Not simulated:** hazards, shoving, striking twice, healing, the crowd's demands. You always move first. Trust differences between rules, not the exact numbers.
