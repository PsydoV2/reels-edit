"""wall.py: for a line like "these are some reels I like": one reel fills the frame, the camera pulls back to a wall of them, all playing, then drifts slowly up."""
import numpy as np, cv2
from plan import K, FR, REFS, WALL
W, H = 1080, 1920; TW, TH, G = 320., 320 * 16 / 9, 12.; Z0 = W / TW * 1.08; LOW = 77; BG = np.array([13, 13, 15], np.float32)
T_IN, PULL, DUR = next((r[0] for r in REFS if r[3] == 'wall'), 0), .22, 1.35                                # the cut; how long the first reel is held; the pull-back. LOW: it starts a touch low and close, so the caption falls clear of that reel's own caption
# plan.WALL: rows from top to bottom, five by five, (clip, second); the middle one is where it starts
GRID = WALL or []
F = {}
def load(reader, dims, last):
    n = round(last / FR) - round(T_IN / FR) + 2; from concurrent.futures import ThreadPoolExecutor
    def one(rc):
        r, c = rc; f, t = GRID[r][c]; p = K + f + ".mp4"; w, h = dims(p); z = []
        sizes = [720, 340] if (r, c) == (2, 2) else [480, 340] if abs(r - 2) <= 1 and abs(c - 2) <= 1 else [340]
        for s in sizes: hh = round(s * 16 / 9 / 2) * 2; z.append((s, hh, list(reader(p, s, hh, "scale=%d:%d:flags=area,fps=30000/1001" % (s, hh), t, n * FR + .1))))
        return rc, z
    with ThreadPoolExecutor(8) as ex:
        for rc, z in ex.map(one, [(r, c) for r in range(5) for c in range(5)]): F[rc] = z
def view(t):                                                          # zoom, and how far the wall has drifted
    u = min(1, max(0, (t - T_IN - PULL) / DUR)); e = u * u * u * (u * (6 * u - 15) + 10); z = np.exp(np.log(Z0) * (1 - e)); s = max(0, t - T_IN - PULL - DUR * .55); return z, 46 * s * s / (s + .8)
def draw(t, i):
    z, dy = view(t); low = LOW * (z - 1) / (Z0 - 1); out = np.zeros((H, W, 3), np.float32) + BG; rad = 13 * z * min(1, max(0, (Z0 - z) / .6))
    for (r, c), Z in F.items():
        x0 = W / 2 + ((c - 2) * (TW + G) - TW / 2) * z; y0 = H / 2 + ((r - 2) * (TH + G) - TH / 2 - dy) * z + low; w, h = TW * z, TH * z
        if x0 >= W or y0 >= H or x0 + w <= 0 or y0 + h <= 0: continue
        s, hh, fr = min((q for q in Z if q[0] >= w * .98), key=lambda q: q[0], default=Z[0]); im = fr[min(i, len(fr) - 1)]
        a, b, a2, b2 = max(0, int(x0)), max(0, int(y0)), min(W, int(np.ceil(x0 + w))), min(H, int(np.ceil(y0 + h))); k = w / s; M = np.float32([[k, 0, x0 - a + .5 * k - .5], [0, h / hh, y0 - b + .5 * k - .5]])
        p = cv2.warpAffine(im, M, (a2 - a, b2 - b), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        y, x = np.mgrid[b:b2, a:a2].astype(np.float32) + .5; dx, dy_ = np.abs(x - x0 - w / 2) - w / 2 + rad, np.abs(y - y0 - h / 2) - h / 2 + rad; d = np.hypot(np.maximum(dx, 0), np.maximum(dy_, 0)) + np.minimum(np.maximum(dx, dy_), 0) - rad
        q = np.clip(.5 - d, 0, 1)[..., None]; out[b:b2, a:a2] = out[b:b2, a:a2] * (1 - q) + p * q
    return out
def at(n):
    t = n * FR; i = n - round(T_IN / FR); a, b = view(t - FR / 2)[0], view(t + FR / 2)[0]; m = int(np.clip(np.ceil(abs(np.log(a / b)) * 1000 * .6 / 2.2), 1, 14))      # real shutter blur on the pull-back
    return sum(draw(t + ((k + .5) / m - .5) * .6 * FR, i) for k in range(m)) / m / 255
