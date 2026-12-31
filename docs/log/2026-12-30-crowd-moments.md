# 2026-12-30: the crowd's moments

Tyler: "Yes, build it", to drawings of the thumb, the meter, the kneeling captain and earned roar on the battle screen.

## What happened

- B101 to B104 went into the design, then tests, then code. Fable looked at the drawings and at the real screens, and its finds are fixed.
- Our first own pictures. They are written in letters in `game/pictures/`, and `game/tools/pictures.py` turns them into tiles.
- An attack is now counted while the battle screen is still up, so it can say what was earned. The falls still come later, on the map. `moment fall_pays` says beforehand what they will pay.
- A fresh review found three rare mistakes, all fixed: a blow that spends all the roar, the last blow on the second Twin, and the Collector's case over the battle's backdrop.

## For whoever is next

- Something that listens to `strike` must not draw on the map while the battle screen is up. Ask `Proc_Find(gProc_ekrBattle)`. The game never clears `gpProcEkrBattle`.
- `docs/ART.md` says which color sets and tiles are taken now.

## What is next

- Tyler looks at it on the phone. Then the other pieces of version 1.1.
