"""The stage's background: near-black plaster with soft light from above, fine grain, a few hairline scratches. Writes assets/tex/stage.jpg (1200x2040, so it can drift).
Run again only to change the look: python3 tools/texture.py [strength, 1 = as shipped]"""
import os, sys
import cv2, numpy as np
k = float(sys.argv[1]) if len(sys.argv) > 1 else 1
W, H = 1200, 2040; r = np.random.default_rng(7)
def cloud(cell):                                                   # smooth noise with blobs about `cell` px wide
    n = cv2.resize(r.normal(size=(H // cell + 3, W // cell + 3)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); return n / n.std()
wall = sum(a * cloud(c) for c, a in ((260, .9), (90, .8), (34, .7), (13, .65), (6, .7)))
wall /= wall.std()
fine = cv2.GaussianBlur(r.normal(size=(H, W)).astype(np.float32), (0, 0), 1.1); fine /= fine.std()
lit = cv2.resize(wall, (W, H)); relief = np.roll(lit, 2, 0) - np.roll(lit, -2, 0); relief = cv2.GaussianBlur(relief, (0, 0), .8); relief /= relief.std()   # light catches the bumps from above
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
light = np.exp(-(((x - W / 2) / 620) ** 2 + ((y - 800) / 640) ** 2))  # brightest behind the graphics, nearly black at the edges
scr = np.zeros((H, W), np.float32)
for _ in range(46):
    p = r.uniform((0, 0), (W, H)); a = r.normal(.9, .5); l = r.uniform(60, 420); q = p + l * np.array([np.cos(a), np.sin(a)])
    cv2.line(scr, tuple(int(v) for v in p), tuple(int(v) for v in q), float(r.uniform(.25, 1)), 1, cv2.LINE_AA)
scr = cv2.GaussianBlur(scr, (0, 0), .7)
g = 7 + 13 * light + k * (.35 + .65 * light) * (4.2 * wall + 3.6 * relief + 2.6 * fine + 9 * scr)
g = np.clip(g, 2, 70)
o = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../assets/tex/stage.jpg")
cv2.imwrite(o, np.dstack([g * 1.0, g * .985, g * 1.0]).round().astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95]); print(os.path.abspath(o), os.path.getsize(o) // 1024, "KB, mean", round(float(g.mean()), 1))
