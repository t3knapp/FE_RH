"""The opening menu: under the stands, with the sand at the end of the way."""
import math
import numpy as np
from PIL import Image, ImageDraw
from common import *
from title import person, ramp_flat

VX, VY, F, S = 170, 84, 100.0, 4
HALF, SPRING, EYE, FAR = 2.2, 1.9, 1.55, 6.3
WALL = ["140c20", "201430", "30203c", "48304a", "684450", "8c6054", "b88860", "e0b878"]
SAND = ["b88850", "d8a860", "f0c880", "f8e0a8", "fff4d0"]


def tunnel(flick=0.0):
    ys, xs = np.mgrid[0 : H * S, 0 : W * S]
    dx = ((xs + 0.5) / S - VX) / F
    dy = (VY - (ys + 0.5) / S) / F
    big = 1e6
    zf = np.where(dy < 0, -EYE / np.minimum(dy, -1e-6), big)
    zw = np.where(np.abs(dx) > 1e-6, HALF / np.maximum(np.abs(dx), 1e-6), big)
    yw = EYE + dy * zw
    # the round of the vault: x*x + (y - SPRING)**2 = HALF**2
    a, b, c = dx**2 + dy**2, 2 * dy * (EYE - SPRING), (EYE - SPRING) ** 2 - HALF**2
    zv = (-b + np.sqrt(np.maximum(b * b - 4 * a * c, 0))) / np.maximum(2 * a, 1e-9)
    floor = (zf < zw) & (zf < big)
    wall = ~floor & (yw < SPRING)
    vault = ~floor & ~wall
    z = np.where(floor, zf, np.where(wall, zw, zv))
    x, y = dx * z, EYE + dy * z
    out = np.zeros((*z.shape, 3))
    # light: from the far end, and from a torch on each wall
    day = 1.15 * np.exp(-(FAR - z) / 2.3)
    day = np.where(floor, day * 1.25 * np.exp(-((x / 1.9) ** 2) * 0.5), day * 0.75)
    fire = np.zeros_like(z)
    for tx, tz in ((-HALF, 3.9), (HALF, 3.9)):
        d2 = (x - tx * 0.9) ** 2 + (y - 2.0) ** 2 + (z - tz) ** 2
        fire += (0.62 + flick) / (1 + 1.1 * d2)
    v = 0.12 + day + fire
    # blocks
    along = z / 0.8
    up = np.where(wall, y / 0.45, np.where(vault, np.arctan2(y - SPRING, x) * 4, x / 0.75))
    odd = np.floor(up) % 2 * 0.5
    seam = (up % 1 < 0.09) | ((along + odd) % 1 < 0.07)
    tone = np.sin(np.floor(up) * 12.9 + np.floor(along + odd) * 78.2) * 0.035
    v = v + tone - 0.10 * seam
    rib = ~floor & ((z % 2.6) < 0.42)  # arches that hold the stands up
    v = np.where(rib, v + 0.09, v)
    v = np.where(~floor & ((z % 2.6) >= 0.42) & ((z % 2.6) < 0.55), v - 0.12, v)
    out = ramp_flat(v, WALL)
    # what lies beyond
    open_ = z > FAR
    out[open_] = beyond(dx, dy)[open_]
    # the gate, pulled up
    gx, gy = dx * FAR, EYE + dy * FAR
    teeth = open_ & (gy > 2.95) & ((np.abs((gx * 2.2) % 1 - 0.5) < 0.17) | (np.abs((gy * 2.2) % 1 - 0.5) < 0.12))
    tips = open_ & (gy > 2.62) & (gy <= 2.95) & (np.abs((gx * 2.2) % 1 - 0.5) < 0.17 * (gy - 2.62) / 0.33)
    out[teeth | tips] = rgb(WALL[1])
    c = out.reshape(H, S, W, S, 3).mean((1, 3))
    return to_palette(c, WALL + SAND + BEYOND)


BEYOND = ["78b0d8", "a8d8f0", "7c5868", "a87868", "583858", "c84848", "4868a8", "e8c8a0"]


def beyond(dx, dy):
    """Sand in the sun, the wall round it, and the stands."""
    out = np.zeros((*dx.shape, 3))
    px, py = dx * FAR * 11.6, dy * FAR * 11.6
    out[:] = rgb("78b0d8")
    out[py > 22] = rgb("a8d8f0")
    rim = 17 + (px / 22) ** 2 * 3
    stands = (py < rim) & (py > 3)
    out[stands] = rgb("583858")
    sx, sy = dx * F, 1000 - dy * F  # in dots of the screen, so that every head is one dot
    row, part, col = np.floor(sy / 3), np.floor(sy) % 3, np.floor(sx + 1000)
    seat = np.floor((col + row % 2) / 2)
    who = np.floor(np.abs(np.sin(seat * 91.7 + row * 47.3) * 9999)) % 6
    head = stands & (part == 0) & ((col + row) % 2 == 0) & (who != 5)
    for k, c in enumerate(("c84848", "a87868", "4868a8", "7c5868", "e8c8a0")):
        out[stands & (part == 1) & (who == k)] = rgb(c)
    out[head] = rgb("e8c8a0")
    out[head & (who == 1)] = rgb("a87868")
    out[(py < rim + 0.2) & (py > rim - 1)] = rgb("e8c8a0")
    out[(py <= 4) & (py > -1.5)] = rgb("a87868")
    out[(py <= 4) & (py > 3)] = rgb("e8c8a0")
    out[(py <= -1.5)] = rgb("f8e0a8")
    mark = np.sin(np.floor(px) * 12.9898 + np.floor(py) * 78.233) * 43758.5
    out[(py < -4) & (mark - np.floor(mark) > 0.94)] = rgb("f0c880")
    out[(py <= -1.5) & (py > -2.6)] = rgb("d8a860")
    return out


FLAME = ("""
...o....
..oo.o..
..oyoo..
.ooyyo..
.oywyoo.
.oywwyo.
..owwo..
""", """
....o...
.o.oo...
..ooyo..
..oyyoo.
.ooywyo.
.oywwyo.
..owwo..
""")


def torch(im, x, y, frame):
    for j, r in enumerate(FLAME[frame % 2].strip("\n").split("\n")):
        for i, c in enumerate(r):
            if c != ".":
                im.putpixel((x + i, y + j), rgb({"o": "f08030", "y": "f8c848", "w": "fff4d0"}[c]))
    d = ImageDraw.Draw(im)
    d.rectangle((x + 1, y + 7, x + 6, y + 8), fill=rgb("b88860"))
    d.rectangle((x + 2, y + 9, x + 5, y + 10), fill=rgb("684450"))
    d.rectangle((x + 3, y + 11, x + 4, y + 17), fill=rgb("48304a"))


def back(frame=0):
    im = Image.fromarray(gba(tunnel(0.05 * (frame % 2))))
    ImageDraw.Draw(im).ellipse((VX - 7, VY + 21, VX + 7, VY + 25), fill=rgb("b88850"))
    person(im, "noble", VX - 7, VY + 22)  # you, about to walk out
    for x in (VX - 59, VX + 49):
        torch(im, x, VY - 24, frame)
    return im


def plate(im, x, y, on, long=84):
    """A bronze plate. The game writes on it."""
    d = ImageDraw.Draw(im)
    fill, top, low = ("e0a028", "f8e878", "885010") if on else ("48304a", "8c6054", "201430")
    d.rectangle((x, y, x + long, y + 17), fill=rgb("140c20"))
    d.rectangle((x + 1, y + 1, x + long - 1, y + 16), fill=rgb(fill))
    d.line((x + 1, y + 1, x + long - 1, y + 1), fill=rgb(top))
    d.line((x + 1, y + 1, x + 1, y + 16), fill=rgb(top))
    d.line((x + 2, y + 16, x + long - 1, y + 16), fill=rgb(low))
    d.line((x + long - 1, y + 2, x + long - 1, y + 16), fill=rgb(low))
    for cx in (x + 3, x + long - 4):  # its nails
        d.point((cx, y + 8), fill=rgb(top))
        d.point((cx + 1, y + 9), fill=rgb(low))


COIN = ("""
..kkkk..
.kYYYGk.
kYwYYGgk
kYYGYGgk
kYYYGGgk
kYGGGGgk
.kGGggk.
..kkkk..
""", """
...kk...
..kYGk..
.kYwGgk.
.kYGYgk.
.kYYGgk.
.kYGGgk.
..kGgk..
...kk...
""", """
...kk...
...YG...
...YG...
...YG...
...YG...
...YG...
...YG...
...kk...
""")


def coin(im, x, y, turn=0):
    for j, r in enumerate(COIN[(0, 1, 2, 1)[turn % 4]].strip("\n").split("\n")):
        for i, c in enumerate(r):
            if c != ".":
                im.putpixel((x + i, y + j), rgb({"k": "281420", "Y": "f8e878", "w": "f0f0e8", "G": "e0a028", "g": "885010"}[c]))


def box(im):
    """Only for a question. The same bronze as the plates."""
    d = ImageDraw.Draw(im)
    for k, c in enumerate(("140c20", "885010", "f8e878", "885010", "140c20", "281838")):
        d.rectangle((9 + k, 4 + k, 230 - k, 27 - k), fill=rgb(c))
