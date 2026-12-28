# Fight simulator

Compares combat rules by playing the same random fights under each one. A design tool, not hack code. Python 3.11 or newer, nothing to install.

```
python3 encore.py 5000        # about 20 seconds on 4 cores
python3 -m unittest           # the checks
```

- **`fight.py`**: the board, the rules in `docs/arena/COMBAT.md`, a simple computer that plays both sides, and `compare`, which plays every matchup once per rule with the same units, tiles and dice seed.
- **`encore.py`**: an example. A new rule is a `Mechanic` with `start` and `after_side`. Give `compare` a dictionary of them.

**Not simulated:** hazards, shoving, striking twice, healing, the crowd's demands. The computer picks the best-looking hit one fighter at a time and doesn't plan ahead, so trust differences between rules, not the exact numbers.
