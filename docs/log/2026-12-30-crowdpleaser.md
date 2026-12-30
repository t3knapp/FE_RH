# 2026-12-30: the Crowdpleaser

Piece 4e of [BUILD_PLAN.md](../BUILD_PLAN.md): B100. The rules as built are in [CROWDPLEASER.md](../arena/CROWDPLEASER.md).

## What happened

- **The fourth house can be picked.** In its bouts everyone's health is the roar, and what a hit costs goes by the page's numbers.
- **Healing became a guard** everywhere: items, staves, class powers, weapons that drink, pasts and charms.
- **The bar carries over,** patching up gives 4 back, and an empty bar ends the run, by a blow, a trap or a new turn.
- About sixty texts say something else in this house.
- **Join 3 was merged in twice,** the second time with the fixes after the circuit playtest (#67). The page after a bout names only the purse here, because no roar is paid out. A Beastmaster's beasts are left out where #67 asks who has hands for a weapon.

## Good to know

- Ask `game/src/crowdpleaser.h`. `Bar_Covers(unit)` is yes for one of ours in a bout of this house. Then their `curHP` is the roar and `maxHP` is 10, and what they really have is put away until the bout ends.
- **Anything new that takes health** goes through a blow or `Floor_Hurts`, and it is right by itself. `HARM_PRICE` is for what someone's own things cost.
- **Anything new that heals** goes through `AddUnitHp` or `Heal_Later`, and it guards by itself. Ask `Can_BeMended`, not whether health is missing.
- **Anything new that costs roar** goes through `Crowd_Price` and `Crowd_Affords`.
- A text that should differ gets a `BAR_` twin in `text/crowdpleaser.txt` and a line in `src/crowdpleaser_words.c`.
- A new Chant that makes no sense here goes into `Chant_Fits`.
- `random_fights.py` and `random_circuits.py` play this house too.

## What is next

- Join 4: whole runs of nine bouts with this house.
- Nothing here is simulated in this form. Suspects for too strong: Show-Offs, the Bouquet, a legendary Hero. For too weak: slow, armored teams.
- Tyler's rows are in [QUESTIONS.md](../QUESTIONS.md) and [ART.md](../ART.md) under 4e.
