# 2026-12-31: a community portrait for the gambler

Tyler found our drawing rough and picked a portrait by Eden.

## What happened

- `game/tools/portraits.py` reads a community sheet (128 by 112, 16 colors) and finds by itself where mouth and eyes belong.
- The build takes such sheets from a folder outside the repository, with `--art` or `ROAR_ART`. A sheet called like a file in `game/pictures/` replaces the face in it.
- Our own face stays for builds without the folder.

## What is next

- **The finished 1.1 has to be built with the folder,** or it has the old face.
- Later faces can use the same reader.
