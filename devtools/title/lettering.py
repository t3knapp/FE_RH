"""The name of the game in carved gold. Change NAME and run write.py: any words work, in one or two lines.

The letters are Cinzel (Open Font License), drawn at the size that fits the width, then cut by hand rules."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from common import HERE, rgb

NAME = ("THE", "COLOSSEUM")  # a small line, or None, and a big one
FACE = str(HERE / "cinzel-latin-900-normal.woff2")
LIT = ["fff8d0", "f8e080", "f0b840", "d08828"]  # the face of the letters, top to bottom
EDGE, DEEP, LINE = "fffff0", "8c4818", "28102c"


def mask_of(words, size, gap):
    f = ImageFont.truetype(FACE, size * 4)
    x, spots = 0, []
    for c in words:
        spots.append((c, x))
        x += f.getlength(c) + gap * 4
    im = Image.new("L", (int(x) + 16, size * 6))
    d = ImageDraw.Draw(im)
    for c, at in spots:
        d.text((at + 4, size), c, font=f, fill=255)
    im = im.resize((im.width // 4, im.height // 4), Image.BOX)
    m = np.asarray(im) > 105
    rows, columns = np.where(m.any(1))[0], np.where(m.any(0))[0]
    return m[rows[0] : rows[-1] + 1, columns[0] : columns[-1] + 1]


def carve(m, depth=2):
    """Colors for a mask: light on the upper left edges, dark on the lower right, a dark line and a drop below."""
    p = 5
    m = np.pad(m, p)
    h, w = m.shape
    out = np.zeros((h, w, 4), np.uint8)
    roll = lambda a, y, x: np.roll(np.roll(a, y, 0), x, 1)

    def put(where, color):
        out[where] = (*rgb(color), 255)

    around = np.zeros_like(m)
    for y in (-1, 0, 1):
        for x in (-1, 0, 1):
            around |= roll(m, y, x)
    for k in range(depth + 1):
        put(roll(around, k, 0), LINE)
    for k in range(1, depth + 1):
        put(roll(m, k, 0), DEEP)
    rows = np.where(m.any(1))[0]
    top, tall = rows[0], len(rows)
    for y in rows:
        put(m & (np.arange(h) == y)[:, None], LIT[min(3, int((y - top) / tall * 4))])
    lit = m & ~(roll(m, 1, 0) & roll(m, 0, 1))
    dark = m & ~(roll(m, -1, 0) & roll(m, 0, -1))
    put(dark, "a86020")
    put(lit, EDGE)
    return Image.fromarray(out)


def lettering(small=NAME[0], big=NAME[1], width=226, tallest=30):
    size = 60
    while True:
        m = mask_of(big, size, 1)
        if m.shape[1] <= width - 10 and m.shape[0] <= tallest:
            break
        size -= 1
    b = carve(m)
    if not small:
        return b
    s = carve(mask_of(small, 15, 3), 1)
    im = Image.new("RGBA", (max(b.width, s.width), b.height + s.height - 9))
    im.alpha_composite(b, ((im.width - b.width) // 2, s.height - 9))
    im.alpha_composite(s, ((im.width - s.width) // 2, 0))
    d = ImageDraw.Draw(im)  # a line on each side of the small word
    y = s.height // 2
    for x0, x1 in ((im.width // 2 - s.width // 2 - 50, im.width // 2 - s.width // 2), (im.width // 2 + s.width // 2, im.width // 2 + s.width // 2 + 50)):
        d.rectangle((x0 - 1, y - 1, x1 + 1, y + 2), fill=rgb(LINE))
        d.line((x0, y, x1, y), fill=rgb("f8e080"))
        d.line((x0, y + 1, x1, y + 1), fill=rgb("a86020"))
    return im
