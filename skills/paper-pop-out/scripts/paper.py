#!/usr/bin/env python3
"""paper.py OUT.png [--leaf|--plain]: the warm paper background of the paper pop-out style, 1080x1920.

Near-white warm paper (#F2F1ED) with fine grain, and with --leaf a soft out-of-focus palm shadow falling from the top
left, like window light through a plant. Static, generated once and cached by
paperkit in ~/.cache/paper-pop-out, so it costs nothing at render time.
"""
import math, os, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920


def frond(d, x0, y0, ang, length, n=24, leaf=230, spread=58, width=26):
    """one palm frond: a curved stem with leaflets on both sides, drawn as filled polygons"""
    pts = []
    for i in range(n + 1):
        u = i / n
        a = ang + 0.55 * u          # the stem bends as it goes
        pts.append((x0 + math.cos(a) * length * u, y0 + math.sin(a) * length * u + 60 * u * u))
    d.line(pts, fill=255, width=12)
    for i in range(2, n):
        u = i / n
        (x, y), (x2, y2) = pts[i], pts[i + 1]
        t = math.atan2(y2 - y, x2 - x)
        ll = leaf * (1 - 0.55 * u) * (0.85 + 0.3 * math.sin(i * 1.7))
        for side in (-1, 1):
            a = t + side * math.radians(spread - 14 * u)
            tip = (x + math.cos(a) * ll, y + math.sin(a) * ll + 18)
            nx, ny = -math.sin(a) * width * (1 - 0.4 * u), math.cos(a) * width * (1 - 0.4 * u)
            mid = (x + math.cos(a) * ll * 0.45, y + math.sin(a) * ll * 0.45)
            d.polygon([(x, y), (mid[0] + nx, mid[1] + ny), tip, (mid[0] - nx, mid[1] - ny)], fill=255)


def main():
    out = sys.argv[1]
    leaf = "--plain" not in sys.argv
    rng = np.random.default_rng(7)
    img = np.empty((H, W, 3), np.float32)
    img[:] = (242, 241, 237)
    # a little light falloff: brighter top left, a touch darker bottom right
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    img *= (1.0 - 0.035 * ((xx / W) * 0.4 + (yy / H) * 0.6))[..., None]
    if leaf:
        m = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(m)
        frond(d, -160, 120, math.radians(18), 900)
        frond(d, -60, -140, math.radians(48), 760, leaf=200)
        frond(d, 980, -220, math.radians(122), 620, leaf=170, spread=52)
        m = m.filter(ImageFilter.GaussianBlur(18))
        s = np.asarray(m, np.float32) / 255.0
        img *= (1.0 - 0.085 * s)[..., None]
    img += rng.normal(0, 3.2, (H, W, 1)).astype(np.float32)      # fine grain, same on all channels
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(out, optimize=True)
    print(out)


if __name__ == "__main__":
    main()
