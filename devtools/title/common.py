"""Shared drawing helpers. Everything is 240 by 160, with the colors a Game Boy Advance can show."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).parent
W, H = 240, 160
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32


def rgb(h):
    """The closest color the machine can show: 5 bits each for red, green and blue."""
    return tuple(round(int(h[i : i + 2], 16) / 255 * 31) * 255 // 31 for i in (0, 2, 4))


def gba(a):
    """5 bits a color."""
    a = np.clip(np.asarray(a, float), 0, 255)
    v = np.round(a / 255 * 31).astype(int)
    return (v * 255 // 31).astype(np.uint8)


def to_palette(a, colors, dither=0.0):
    """Nearest color of a palette, with a little ordered dither."""
    p = np.array([rgb(c) for c in colors], float)
    h, w = a.shape[:2]
    b = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w, None] - 0.5
    d = ((a[:, :, None, :] + (b * dither)[:, :, None, :] - p) ** 2 * np.array([0.9, 1.2, 0.7])).sum(-1)
    return p[d.argmin(-1)]


def ramp(t, colors, spread=1.0):
    """t from 0 to 1 over a row of colors, dithered between neighbours."""
    p = np.array([rgb(c) for c in colors], float)
    h, w = t.shape
    b = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]
    x = np.clip(t, 0, 1) * (len(p) - 1)
    i = np.floor(x + (b - 0.5) * spread + 0.5).astype(int)
    return p[np.clip(i, 0, len(p) - 1)]


def poly(mask_size, points, s=8):
    w, h = mask_size
    im = Image.new("L", (w * s, h * s))
    ImageDraw.Draw(im).polygon([(x * s, y * s) for x, y in points], fill=255)
    return np.asarray(im.resize((w, h), Image.BOX)) > 127
