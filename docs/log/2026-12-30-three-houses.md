# 2026-12-30: the Warlord, the Standard Bearer and the Beastmaster

Piece 4d of [BUILD_PLAN.md](../BUILD_PLAN.md): B1, B61 to B66, and the Dragonstone of B96. The rules are in [HOUSES.md](../arena/HOUSES.md).

## What happened

- **The first page of a run asks for your house.** All three can be picked.
- **The Warlord** gets health, attack, speed and defense for each empty place, from the first step of a bout to its end. The pages say how much. They can send helpers away at any rest.
- **The Standard Bearer** shares the powers of their classes with whoever stands around them, by the same moment as Sieglinde.
- **The Beastmaster** starts with up to two of five beasts. They eat weapons in three ways: with one tap at a break, by ending a move on one, or out of the noble's hands. Claws grow at once. Forms come at levels 3 and 6, a legend at 9 with two names.
- **Recruits, packs and the shop** know about beasts. The Dragonstone can be found.
- Seven beasts in two sizes stand in the places of the original's monsters.

## Good to know

- Ask `game/src/beasts.h`. `Is_OurBeast` says no for someone a Necromancer raised.
- **A beast keeps its belly and its forms where people keep their practice.** Anything that reads practice has to ask `Is_Beast` first.
- Claws are an item. Their uses are the tier of the best thing they ate. Anything that moves, drops or counts gear has to skip `Is_Claw`.
- `Team_Roster` gives the people who can come along, by the house. 4c adds its fighters to the first list in `team.c`.
- `Class_Offers`, `Class_Picks` and `Class_SayOffer` work for classes and forms alike.
- A beast's attack from further than its claws reach is never shown as a battle picture. The original has none, and waits forever.
- The Warlord's health in a bout is higher than after it. Tests that compare the two need another house.
- The original's code for the weapon triangle can't be wrapped, so `Beasts_Triangle` replaces it.

## What is next

- 5a: `Beast_IsOpen` says which kinds can turn up. Winged and Horned ones are to be unlocked by beating one, and all are open now.
- Nothing here is simulated in this form. Suspects for too strong: a Warlord alone in the first circuit, and a legendary Pinner against a boss.
- Tyler's rows are in [QUESTIONS.md](../QUESTIONS.md) and [ART.md](../ART.md) under 4d.
