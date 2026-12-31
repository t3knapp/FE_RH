"""The title: the Colosseum at dusk, and four who are led in. The game draws the sparks and the words itself."""

import math
import numpy as np
from PIL import Image, ImageDraw
from common import *

R, D, F, EYE, HORIZON = 10.0, 26.0, 236.0, 1.0, 127
TOP = 5.5
BAYS = 44
S = 4
STONE = ["180c28", "28143c", "3c1c4c", "58285c", "783864", "a05068", "c87068", "e89868", "f8c080"]
GLOW = ["601828", "a03020", "d85820", "f89030", "f8c858", "fff0a0"]
SKY = ["181038", "281850", "442068", "702c78", "a03c78", "d05868", "f08058", "f8b060", "f8d888"]


def facade(flick=0.0):
    ys, xs = np.mgrid[0 : H * S, 0 : W * S]
    x = (xs + 0.5) / S - W / 2
    y = HORIZON - (ys + 0.5) / S
    dx = x / F  # a ray (dx, 1) from (0, -D)
    a, b, c = dx**2 + 1, -2 * D, D**2 - R**2
    disc = b * b - 4 * a * c
    hit = disc > 0
    t = np.where(hit, (-b - np.sqrt(np.maximum(disc, 0))) / (2 * a), 1)
    th = np.arctan2(dx * t, D - t)
    h = EYE + y * t / F
    hit &= (h > 0) & (h < TOP)
    out = np.zeros((*x.shape, 3))

    bay = th / (2 * math.pi / BAYS)
    n = np.round(bay)
    u = bay - n  # -0.5 to 0.5
    light = 0.40 - 0.30 * np.sin(th * 1.0 + 0.15) * 1.0  # the last sun, from the left
    v = light + 0.0 * h
    tier = np.clip(np.floor(h / 1.45), 0, 3)
    k = h - tier * 1.45
    # joints of the stones
    row = np.floor(h / 0.29)
    joint = (np.abs((h / 0.29) % 1) < 0.16) | (np.abs((u * 6 + (row % 2) * 0.5) % 1) < 0.09)
    v = np.where(joint & (tier < 3), v - 0.045, v)
    # half columns between the arches
    e = 0.5 - np.abs(u)
    side = np.where(u > 0, -e, e)  # across the column, from left to right
    column = (e < 0.10) & (tier < 3) & (k > 0.0) & (k < 1.24)
    v = np.where(column, light + 0.17 - side * 2.6, v)
    v = np.where((e >= 0.10) & (e < 0.135) & (u < 0) & (tier < 3), light - 0.17, v)
    # ledges
    v = np.where((k > 1.24) & (tier < 3), light + 0.17, v)
    v = np.where((k > 1.24) & (k < 1.29) & (tier < 3), light - 0.2, v)
    v = np.where((k < 0.07) & (tier > 0), light - 0.17, v)
    # the top floor: panels, small windows, a cornice
    up = tier == 3
    v = np.where(up & (e < 0.05), light + 0.12, v)
    v = np.where(up & (h > TOP - 0.22), light + 0.24, v)
    v = np.where(up & (h > TOP - 0.29) & (h <= TOP - 0.22), light - 0.18, v)
    col = ramp_flat(v, STONE)
    # arches, lit from inside
    half, spring = 0.27, 0.62
    bayw = 2 * math.pi / BAYS * R
    r = half * bayw
    q = np.where(k < spring, np.abs(u) * bayw, np.hypot(u * bayw, k - spring))
    gate = (n == 0) & (tier == 0)
    arch = (tier < 3) & (q < r) & (k > 0.06) & ~gate
    ring = (tier < 3) & (q >= r) & (q < r + 0.13) & (k > spring - 0.02) & ~gate
    col[ring] = ramp_flat(light + 0.14, STONE)[ring]
    glow = 0.95 - k * 0.62 + 0.1 * np.cos(n * 2.4) + flick * np.sin(n * 5.1) - 0.10 * tier
    glow = np.where(u * bayw > r - 0.17, glow - 0.45, glow)  # how thick the wall is
    col[arch] = ramp_flat(glow, GLOW)[arch]
    # someone of stone in every arch of the second floor
    su = np.abs(u * bayw + 0.05)
    statue = (tier == 1) & ((k < 0.2) & (su < 0.2) | (k < 0.62) & (su < 0.13 + 0.05 * (k > 0.42)) | (np.hypot(su, k - 0.74) < 0.11))
    col[statue & arch] = rgb(STONE[1])
    rail = (tier == 2) & arch & (k < 0.2)
    col[rail] = rgb(STONE[2])
    win = up & (np.abs(u) < 0.10) & (np.abs(h - 4.78) < 0.15) & (n % 2 == 0)
    col[win] = rgb(GLOW[2])
    # the gate
    g = th * R
    gq = np.where(h < 1.45, np.abs(g), np.hypot(g, h - 1.45))
    col[(gq < 1.42) & (h < 3)] = ramp_flat(light + 0.05, STONE)[(gq < 1.42) & (h < 3)]
    blocks = (np.floor(np.arctan2(h - 1.45, g) * 6) % 2 == 0) & (h > 1.45)
    frame = (gq < 1.36) & (h < 3)
    col[frame] = ramp_flat(light + 0.24 + 0.0 * h, STONE)[frame]
    col[frame & blocks] = ramp_flat(light + 0.10, STONE)[frame & blocks]
    inside = gq < 1.0
    gl = 1.25 - gq * 0.35 - h * 0.12 + flick
    col[inside] = ramp_flat(gl, GLOW)[inside]
    bars = inside & (h > 1.55) & ((np.abs((g * 3.2) % 1 - 0.5) < 0.17) | (np.abs((h * 3.0) % 1 - 0.5) < 0.14))
    col[bars] = rgb(STONE[0])
    teeth = inside & (h > 1.34) & (h <= 1.55) & (np.abs((g * 3.2) % 1 - 0.5) < 0.17 * (h - 1.34) / 0.21)
    col[teeth] = rgb(STONE[0])
    out[hit] = col[hit]
    a = hit.reshape(H, S, W, S).mean((1, 3))
    c = (out * hit[..., None]).reshape(H, S, W, S, 3).sum((1, 3)) / np.maximum(hit.reshape(H, S, W, S).sum((1, 3)), 1)[..., None]
    return a > 0.5, to_palette(c, STONE + GLOW)


def ramp_flat(v, colors):
    p = np.array([rgb(c) for c in colors], float)
    return p[np.clip(np.round(v * (len(p) - 1)), 0, len(p) - 1).astype(int)]


def sky():
    y, x = np.mgrid[0:H, 0:W]
    t = (y / 118) ** 1.25 * 0.86
    t += 0.42 * np.exp(-(((x - 120) / 95) ** 2) - ((y - 66) / 17.0) ** 2)  # the light of the arena on the air
    t += 0.10 * np.exp(-((x - 10) / 60.0) ** 2) * (y / 110)
    a = ramp(t, SKY, 0.45)
    # long thin clouds, lit from below
    rng = np.random.default_rng(5)
    for cx, cy, wide_, th in ((34, 70, 46, 3), (6, 82, 40, 3), (214, 76, 44, 3), (236, 90, 30, 2), (60, 57, 24, 2), (188, 61, 22, 2)):
        for yy in range(cy - th, cy + th + 1):
            half = wide_ * (1 - abs(yy - cy) / (th + 1)) + rng.integers(-4, 5)
            off = rng.integers(-5, 6)
            for xx in range(int(cx - half + off), int(cx + half + off)):
                if 0 <= xx < W:
                    a[yy, xx] = rgb("a03c78" if yy < cy else "f08058" if yy == cy + th - 1 else "702c78" if yy < cy + 1 else "d05868")
    for sx, sy in rng.integers((0, 0), (W, 46), (46, 2)):
        a[sy, sx] = rgb("d8c0e8" if (sx + sy) % 3 == 0 else "886098")
    return a


def ground():
    y, x = np.mgrid[0:H, 0:W]
    d = np.maximum(y - 124, 1)
    a = np.zeros((H, W, 3))
    fall = np.exp(-(((x - 120) / (16 + d * 1.5)) ** 2)) * (1.05 - d / 62)
    n = np.random.default_rng(2).random((H, W)) * 0.05
    # paving: rows closer together far away, and joints that run to the gate
    row = np.floor(60 / d)
    seam = (np.floor(60 / d) != np.floor(60 / (d + 1)))
    lane = np.floor((x - 120) / d * 1.9 + 0.5 * (row % 2))
    lane2 = np.floor((x - 119) / d * 1.9 + 0.5 * (row % 2))
    t = 0.15 + 0.70 * fall + n - 0.09 * (seam | (lane != lane2))
    a[:] = ramp(t, STONE[:4] + ["8c3848", "c05840", "e89048", "f8c868"], 0.7)
    return a


# Four who are led in, seen from behind. Drawn in dots: # dark, l lit edge, c cloak, m metal
PEOPLE = {
    "noble": """
.....###......
....####l.....
....####l.....
.....##l......
...cccccc.....
..#cCcccccl...
..#cCccCccl...
.##cCccCccl...
.#lcCccCccl...
.#lcCccCccl###
.##cCccCccc.m.
..#cCccCccc.m.
..#cCccCccccm.
...cCccCccccw.
...cCccCcccc.m
..ccCccCcccccm
..cccccCcccccm
...##l.###l...
...##l..##l...
...##l..##l...
...##l..##l...
..###l..###l..
""",
    "axe": """
......................
.....###..............
....#####l............
....#####l............
.....###l.............
..#########l....mm....
.###########l..mmmm...
.############l.mmmmw..
###l#######l##.mmm#w..
###l#######l.##.m##...
##l.#######l..##.#....
##l.#######l...###....
##l.########....##....
.##.########....#.....
..#.bbbbbbbb...##.....
....########...#......
....####l###l..#......
....###l.###l.##......
....###l.###l.#.......
....###l.###l.#.......
....###l.###l.........
...####l.####l........
""",
    "spear": """
..............m.
..............m.
.....###.....mmw
....####l....mmw
....####l.....#.
.....##l......#.
...#######l...#.
..#########l..#.
..##bbbb####l.#.
..#bb####b#####.
..#bbbbbbb#..##.
..#bb####b#...#.
..##bbbbb##...#.
...#######l...#.
...#######l...#.
...########...#.
...###l####l..#.
...###l.###l..#.
...##l...##l..#.
...##l...##l..#.
...##l...##l..#.
..###l...###l.#.
""",
    "small": """
...............
...............
...............
.....###.......
....#ccc#l.....
...#ccccc#l....
...#ccccc#l....
...##ccc##l....
..#########l...
..##########l..
..#l######l#l..
..#l######l#l..
..##bbbbbb##...
...########....
...########l...
..##########l..
..##########l..
..##########l..
...###l.###l...
...##l...##l...
...##l...##l...
..###l...###l..
""",
}
INK = {"#": "180c28", "l": "f08058", "c": "802838", "C": "501830", "m": "8c7890", "w": "f8c080", "b": "3c1c4c", "s": "a05068"}


def person(im, name, x, feet, flip=False):
    rows = PEOPLE[name].strip("\n").split("\n")
    for j, r in enumerate(rows):
        if flip:
            r = r[::-1]
        for i, c in enumerate(r):
            if c != ".":
                im.putpixel((x + i, feet - len(rows) + 1 + j), rgb(INK[c]))
    wide_ = max(len(r) for r in rows)
    return x + wide_ // 2


def flags(im, wave=0):
    d = ImageDraw.Draw(im)
    for k in range(-5, 6):
        th = k * 2 * math.pi / BAYS * 2 + math.pi / BAYS * 0
        dist = D - R * math.cos(th)
        x = W / 2 + F * R * math.sin(th) / dist
        if abs(th) > 1.3:
            continue
        y = HORIZON - (TOP - EYE) * F / dist
        x, y = round(x), round(y)
        tall = round(150 / dist)
        d.line((x, y - tall, x, y), fill=rgb("180c28"))
        long = round(100 / dist)
        for i in range(long):
            lift = round(math.sin((i + wave) * 1.1 + k) * 0.7)
            deep = 3 if i < long - 2 else 2
            for j in range(deep):
                im.putpixel((min(239, x + 1 + i), y - tall + 1 + j + lift), rgb("c83038" if j + 1 < deep else "801c38"))


def scene(flick=0.0, wave=0):
    a = sky()
    g = ground()
    a[125:] = g[125:]
    # the town, far off
    rng = np.random.default_rng(12)
    x = 0
    while x < W:
        w_, tall = int(rng.integers(4, 11)), int(rng.integers(3, 10))
        a[125 - tall : 125, x : x + w_] = rgb("3c1c4c")
        a[125 - tall, x : x + w_] = rgb("783864")
        if w_ > 6:
            a[125 - tall - 1, x + 2 : x + w_ - 2] = rgb("3c1c4c")
        if w_ > 5 and tall > 5 and x + 2 < W:
            a[125 - tall + 3, x + 2] = rgb("f89030")
        x += w_ + int(rng.integers(0, 3))
    mask, f = facade(flick)
    a[mask] = f[mask]
    im = Image.fromarray(gba(a))
    flags(im, wave)
    # shadows fall toward us, away from the gate
    d = ImageDraw.Draw(im)
    spots = (("small", 80, 143), ("spear", 95, 142), ("noble", 114, 145), ("axe", 135, 142))
    for name, x, feet in spots:
        mid = x + 7
        lean = (mid - 120) * 0.45
        shade = poly((W, H), [(mid - 4, feet), (mid + 4, feet), (mid + 5 + lean, 157), (mid - 5 + lean, 157)])
        px = np.asarray(im).astype(float)
        px[shade] = gba(px[shade] * (0.5, 0.45, 0.65))
        im.paste(Image.fromarray(gba(px)))
    for name, x, feet in spots:
        person(im, name, x, feet)
    # the chain that joins them
    for x0, x1 in ((91, 97), (106, 115), (125, 136)):
        for x in range(x0, x1 + 1):
            y = 132 + round((x1 - x0) * 0.35 * math.sin((x - x0) / (x1 - x0) * math.pi))
            im.putpixel((x, y), rgb("f8c080" if (x - x0) % 3 < 2 else "684858"))
    return im
