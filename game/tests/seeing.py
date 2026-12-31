"""What is on the screen right now, read from the game's memory. For any test that looks instead of acts."""

import struct

from fighting import Fight

from game import Game, symbol


def words(game: Fight) -> str:
    """What the box on the screen says."""
    raw = game.read(symbol("sMsgString"), 120).split(b"\0")[0]
    return raw.replace(b"\1", b" ").replace(b"\3", b"").decode("ascii")


def movement(game: Fight) -> dict[tuple[int, int], int]:
    """How far each tile is for whoever is picked up"""
    rows = game.u32(symbol("gBmMapMovement"))
    return {
        (x, y): cost for y in range(10) for x, cost in enumerate(game.read(game.u32(rows + 4 * y), 15)) if cost < 120
    }


def small_sprites(game: Game) -> list[tuple[int, int]]:
    """Where those of eight dots are"""
    sprites = [struct.unpack_from("<3H", game.read(0x07000000, 1024), i * 8) for i in range(128)]
    return [(x & 0x1FF, y & 0xFF) for y, x, _ in sprites if y & 0x300 != 0x200 and x >> 14 == y >> 14 == 0]


def sprites(game: Game) -> list[tuple[int, int, int, int, int]]:
    """Everything drawn as a figure of its own, the frontmost first: left, top, tile, layer, colors"""
    found = [struct.unpack_from("<3H", game.read(0x07000000, 1024), i * 8) for i in range(128)]
    return [
        (x & 0x1FF, y & 0xFF, look & 0x3FF, look >> 10 & 3, look >> 12) for y, x, look in found if y & 0x300 != 0x200
    ]


def covered(game: Game, at: tuple[int, int]) -> bool:
    """Whether a box of the game's lies over this tile of the map"""
    tiles = [game.read(symbol(f"gBG{layer}TilemapBuffer"), 0x800) for layer in (0, 1)]
    x, y = at
    places = [(2 * y + down) * 32 + 2 * x + across for down in (0, 1) for across in (0, 1)]
    return any(struct.unpack_from("<H", layer, 2 * place)[0] for layer in tiles for place in places)


def messages(game: Game, frames: int) -> set[str]:
    """Every message that is looked up in that time"""
    said = set()
    for _ in range(frames // 3):
        said.add(game.message)
        game.wait(3)
    return said
