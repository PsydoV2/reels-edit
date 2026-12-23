#!/usr/bin/env python3
"""Procedural duotone flower stickers (no stock, no AI images).
THEME=orange OUT=<project>/assets/img tools/flowers.py  ->  {star_a,star_b,dahlia,branch_a,branch_b,branch_c,sprig}.png (+ *_rim.png for the dark world)
Themes are the RAMPS below (teal, orange); add a ramp to make another colour.
Each flower is painted as a luminance map (petals back to front, each with a soft shadow under it), mapped through a
colour ramp, then given the white "sticker" edge of the look (a thick white outline, heavier down-left)."""
import os, math
import numpy as np, cv2

OUT = os.environ.get("OUT") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", os.environ.get("OUTDIR", "img"))
os.makedirs(OUT, exist_ok=True)
SS = 2  # supersample

RAMPS = {
    "teal": [(0.00, (4, 30, 40)), (0.20, (9, 62, 78)), (0.42, (22, 122, 150)), (0.62, (48, 176, 208)),
             (0.80, (110, 218, 244)), (0.93, (190, 240, 252)), (1.00, (238, 252, 255))],
    "orange": [(0.00, (46, 12, 2)), (0.20, (104, 30, 4)), (0.42, (196, 70, 10)), (0.62, (248, 118, 34)),
               (0.80, (255, 172, 104)), (0.93, (255, 218, 184)), (1.00, (255, 244, 232))],
}
THEME = os.environ.get("THEME", "orange")
RAMP = RAMPS[THEME]


def duotone(L):
    xs = [p for p, _ in RAMP]
    out = np.zeros(L.shape + (3,), np.float32)
    for ch in range(3):
        out[..., ch] = np.interp(L, xs, [c[ch] for _, c in RAMP])
    return out


def sn(x):
    return np.clip(np.sin(np.pi * x), 0, 1)


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w * SS, h * SS
        self.L = np.zeros((self.h, self.w), np.float32)
        self.A = np.zeros((self.h, self.w), np.float32)

    def blend(self, x0, y0, a, lum, shadow=0.5, sh_off=(3, 5), sh_blur=9):
        """composite a patch (alpha a, luminance lum) at x0,y0 with a soft shadow on what is already under it"""
        h, w = a.shape
        sl = (slice(y0, y0 + h), slice(x0, x0 + w))
        if shadow > 0:
            k = int(sh_blur * SS) | 1
            sh = cv2.GaussianBlur(a, (k, k), 0)
            M = np.float32([[1, 0, sh_off[0] * SS], [0, 1, sh_off[1] * SS]])
            sh = cv2.warpAffine(sh, M, (w, h))
            self.L[sl] *= 1 - shadow * sh * (1 - a)
        self.L[sl] = self.L[sl] * (1 - a) + lum * a
        self.A[sl] = np.maximum(self.A[sl], a)

    def petal(self, cx, cy, ang, length, width, kind, shade, shadow=0.5, bend=0.0):
        cx, cy, length, width = cx * SS, cy * SS, length * SS, width * SS
        R = int(max(length, width) * 1.15) + 4
        x0, x1 = max(0, int(cx - R)), min(self.w, int(cx + R))
        y0, y1 = max(0, int(cy - R)), min(self.h, int(cy + R))
        if x1 <= x0 or y1 <= y0:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        dx, dy = xx - cx, yy - cy
        c, s = math.cos(ang), math.sin(ang)
        t = (dx * c + dy * s) / length
        v = (-dx * s + dy * c) / width
        v = v - bend * np.sin(np.pi * np.clip(t, 0, 1)) * 0.6          # a little sideways curl
        tc = np.clip(t, 1e-4, 1)
        tmax = np.ones_like(t)
        if kind == "lance":
            w = sn(tc ** 0.78) ** 0.95
        elif kind == "round":
            w = sn(tc ** 0.58) ** 0.62
            tmax = 1 - 0.09 * np.exp(-(v / 0.2) ** 2)
        elif kind == "dahlia":
            w = sn(tc ** 0.85) ** 0.8
        elif kind == "leaf":
            w = sn(tc ** 0.7) ** 1.3
        else:
            w = sn(tc)
        e = (w - np.abs(v)) * width                                    # ~px inside the side edge
        a = np.clip(e / 1.4 + 0.5, 0, 1) * np.clip(t * length / 1.4, 0, 1) * np.clip((tmax - t) * length / 1.4, 0, 1)
        a[(t <= 0) | (t >= tmax)] = 0
        u = np.clip(v / np.maximum(w, 1e-3), -1, 1)
        lum = np.nan_to_num(np.clip(shade(np.clip(t, 0, 1), u), 0, 1)).astype(np.float32)
        a = np.nan_to_num(a)
        self.blend(x0, y0, a.astype(np.float32), lum, shadow)

    def disc(self, cx, cy, r, lum, soft=1.2, shadow=0.0):
        cx, cy, r = cx * SS, cy * SS, r * SS
        R = int(r + 6)
        x0, x1 = max(0, int(cx - R)), min(self.w, int(cx + R))
        y0, y1 = max(0, int(cy - R)), min(self.h, int(cy + R))
        if x1 <= x0 or y1 <= y0:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        d = np.hypot(xx - cx, yy - cy)
        a = np.clip((r - d) / soft + 0.5, 0, 1).astype(np.float32)
        l = lum(d / max(r, 1e-3)) if callable(lum) else np.full_like(a, lum)
        self.blend(x0, y0, a, l.astype(np.float32), shadow)

    def stroke(self, pts, w0, w1, lum):
        """tapered polyline (a stem)"""
        pts = [(x * SS, y * SS) for x, y in pts]
        n = len(pts)
        for i in range(n - 1):
            w = (w0 + (w1 - w0) * i / max(1, n - 2)) * SS
            m = np.zeros((self.h, self.w), np.uint8)
            cv2.line(m, (int(pts[i][0]), int(pts[i][1])), (int(pts[i + 1][0]), int(pts[i + 1][1])), 255, max(1, int(round(w))), cv2.LINE_AA)
            a = m.astype(np.float32) / 255
            self.L = self.L * (1 - a) + lum * a
            self.A = np.maximum(self.A, a)

    def finish(self, name, edge=0.016, rim=True, pad=0):
        L = cv2.resize(self.L, (self.w // SS, self.h // SS), interpolation=cv2.INTER_AREA)
        A = cv2.resize(self.A, (self.w // SS, self.h // SS), interpolation=cv2.INTER_AREA)
        h, w = A.shape
        rs = np.random.RandomState(7)
        grain = cv2.GaussianBlur(rs.randn(h, w).astype(np.float32), (0, 0), 0.8) * 0.018
        rgb = duotone(np.clip(L + grain, 0, 1))
        S = max(w, h)

        def sticker(r_px, off):
            k = int(r_px) * 2 + 1
            d = cv2.dilate(A, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
            if off:
                M = np.float32([[1, 0, off[0]], [0, 1, off[1]]])
                d = np.maximum(d, cv2.warpAffine(d, M, (w, h)))
            return cv2.GaussianBlur(d, (0, 0), 0.9)

        for suffix, r, off in (("", S * edge, (-S * edge * 0.75, S * edge * 1.0)), ("_rim", S * edge * 0.55, None)):
            if suffix == "_rim" and not rim:
                continue
            Wm = sticker(max(2, r), off)
            out_a = np.maximum(Wm, A)
            col = rgb * A[..., None] + 255 * (1 - A[..., None])
            img = np.dstack([col[..., ::-1], out_a * 255]).clip(0, 255).astype(np.uint8)
            cv2.imwrite(os.path.join(OUT, name + suffix + ".png"), img)
        print("wrote", name, w, h)


def ph(rs):
    return rs.uniform(0, 6.28)


def star_flower(name, seed, size=720, petals=6, twist=0.0):
    rs = np.random.RandomState(seed)
    cv = Canvas(size, size)
    c = size / 2
    order = list(range(petals))
    order = order[::2] + order[1::2]                 # every other petal sits behind
    for j, i in enumerate(order):
        back = j < petals // 2 + petals % 2
        ang = twist + i * 2 * math.pi / petals + rs.uniform(-0.09, 0.09)
        ln = size * (0.43 if back else 0.40) * rs.uniform(0.93, 1.04)
        wd = size * 0.118 * rs.uniform(0.9, 1.1)
        p1, p2, dk = ph(rs), ph(rs), (0.9 if back else 1.0)

        def shade(t, u, p1=p1, p2=p2, dk=dk):
            l = 0.60 + 0.12 * t
            l -= 0.26 * np.exp(-(u / 0.085) ** 2) * (1 - 0.45 * t)          # mid vein
            l += 0.06 * np.cos(u * 10 + p1) * (1 - np.abs(u))               # streaks
            l += 0.045 * np.cos(u * 23 + p2 + t * 3)
            l += 0.13 * np.abs(u) ** 3                                      # lit edge
            l -= 0.30 * np.exp(-(t / 0.2) ** 2)                             # dark throat
            l += 0.10 * np.exp(-((t - 0.3) / 0.13) ** 2) * (1 - np.abs(u))  # pale ring near the centre
            return l * dk
        cv.petal(c, c, ang, ln, wd, "lance", shade, shadow=0.55, bend=rs.uniform(-0.25, 0.25))
    cv.disc(c, c, size * 0.05, lambda d: 0.78 - 0.35 * d, soft=3, shadow=0.3)
    for i in range(6):                                                       # stamens
        a = twist + (i + 0.5) * math.pi / 3 + rs.uniform(-0.15, 0.15)
        r = size * rs.uniform(0.065, 0.085)
        x, y = c + math.cos(a) * r, c + math.sin(a) * r
        cv.stroke([(c, c), (x, y)], 3.2, 2.4, 0.16)
        cv.disc(x, y, size * 0.012, 0.22, soft=2)
    cv.disc(c, c, size * 0.022, 0.2, soft=2)
    cv.finish(name, edge=0.017)


def blossom(cv, cx, cy, r, rs, rot=None, squash=1.0):
    rot = ph(rs) if rot is None else rot
    for i in rs.permutation(5):
        ang = rot + i * 2 * math.pi / 5 + rs.uniform(-0.1, 0.1)
        p1 = ph(rs)
        k = rs.uniform(0.9, 1.05)

        def shade(t, u, p1=p1, k=k):
            l = 0.46 + 0.32 * t
            l -= 0.10 * np.exp(-(u / 0.13) ** 2) * (1 - t)
            l += 0.05 * np.cos(u * 8 + p1) * (1 - np.abs(u))
            l += 0.08 * np.abs(u) ** 4
            l -= 0.30 * np.exp(-(t / 0.24) ** 2)
            return l * k
        cv.petal(cx, cy, ang, r * rs.uniform(0.94, 1.06), r * 0.47 * squash, "round", shade, shadow=0.45)
    cv.disc(cx, cy, r * 0.13, lambda d: 0.14 + 0.12 * d, soft=2, shadow=0.2)
    for i in range(9):
        a = ph(rs)
        rr = r * rs.uniform(0.2, 0.36)
        x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr
        cv.stroke([(cx, cy), (x, y)], 1.6, 1.2, 0.2)
        cv.disc(x, y, max(1.6, r * 0.03), 0.9, soft=1.5)


def bud(cv, x, y, ang, r, rs):
    def shade(t, u):
        return 0.42 + 0.3 * t - 0.12 * np.abs(u) ** 2
    cv.petal(x, y, ang, r * 1.5, r * 0.55, "plain", shade, shadow=0.3)
    cv.petal(x, y, ang, r * 0.7, r * 0.42, "plain", lambda t, u: 0.2 + 0.1 * t, shadow=0.0)


def bez(p0, p1, p2, p3, n=40):
    out = []
    for i in range(n + 1):
        t = i / n
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def branch(name, seed, w=1500, h=900, flip=False, density=1.0, scale=1.0):
    rs = np.random.RandomState(seed)
    cv = Canvas(w, h)
    main = bez((w * 0.02, h * 0.80), (w * 0.3, h * 0.72), (w * 0.55, h * 0.36), (w * 0.97, h * 0.24), 60)
    cv.stroke(main, 13 * scale, 4 * scale, 0.13)
    spots = []
    for k in range(int(9 * density)):
        i = int(rs.uniform(0.12, 0.98) * 60)
        x, y = main[i]
        side = -1 if k % 2 else 1
        ln = rs.uniform(90, 230) * scale
        a = math.atan2(main[min(60, i + 1)][1] - main[i - 1][1], main[min(60, i + 1)][0] - main[i - 1][0]) + side * rs.uniform(0.7, 1.25)
        ex, ey = x + math.cos(a) * ln, y + math.sin(a) * ln
        mx, my = x + math.cos(a - side * 0.35) * ln * 0.55, y + math.sin(a - side * 0.35) * ln * 0.55
        tw = bez((x, y), (mx, my), (mx, my), (ex, ey), 16)
        cv.stroke(tw, 6 * scale, 2.2 * scale, 0.14)
        for j in (6, 11, 16):
            if rs.rand() < 0.85:
                px, py = tw[j]
                spots.append((px + rs.uniform(-18, 18), py + rs.uniform(-18, 18), rs.uniform(44, 74) * scale))
        if rs.rand() < 0.7:
            bud(cv, ex, ey, a, rs.uniform(13, 20) * scale, rs)
    for i in range(8, 60, 7):
        if rs.rand() < 0.75 * density:
            x, y = main[i]
            spots.append((x + rs.uniform(-30, 30), y + rs.uniform(-34, 34), rs.uniform(48, 80) * scale))
    for i in rs.permutation(len(spots)):
        x, y, r = spots[i]
        if 0.06 * w < x < 0.94 * w and 0.1 * h < y < 0.9 * h:
            blossom(cv, x, y, r, rs, squash=rs.uniform(0.85, 1.0))
    if flip:
        cv.L, cv.A = cv.L[:, ::-1].copy(), cv.A[:, ::-1].copy()
    cv.finish(name, edge=0.0052, rim=True)


def dahlia(name, seed, size=820):
    rs = np.random.RandomState(seed)
    cv = Canvas(size, size)
    c, R, N = size / 2, size * 0.44, 170
    ga = math.pi * (3 - math.sqrt(5))
    for k in range(N, 0, -1):
        f = math.sqrt(k / N)
        a = k * ga + rs.uniform(-0.05, 0.05)
        ln = R * (0.20 + 0.34 * f) * rs.uniform(0.95, 1.05)
        wd = R * (0.045 + 0.085 * f)
        r0 = max(0.0, R * f - ln * 0.98)
        x, y = c + math.cos(a) * r0, c + math.sin(a) * r0
        dk = 0.72 + 0.28 * f

        def shade(t, u, dk=dk):
            l = 0.16 + 0.60 * t ** 1.15
            l += 0.10 * np.exp(-(u / 0.22) ** 2) * t          # raised mid rib
            l -= 0.14 * np.abs(u) ** 2
            l += 0.10 * np.abs(u) ** 6                        # thin lit rim
            return l * dk
        cv.petal(x, y, a, ln, wd, "dahlia", shade, shadow=0.62)
    cv.disc(c, c, R * 0.05, lambda d: 0.2 + 0.15 * d, soft=2, shadow=0.3)
    cv.finish(name, edge=0.016)


def sprig(name, seed, w=620, h=620):
    """three blossoms and two buds: the small filler cluster"""
    rs = np.random.RandomState(seed)
    cv = Canvas(w, h)
    st = bez((w * 0.1, h * 0.92), (w * 0.3, h * 0.7), (w * 0.5, h * 0.55), (w * 0.66, h * 0.3), 24)
    cv.stroke(st, 8, 3, 0.13)
    t2 = bez(st[12], (w * 0.62, h * 0.66), (w * 0.72, h * 0.66), (w * 0.84, h * 0.58), 12)
    cv.stroke(t2, 5, 2.4, 0.14)
    bud(cv, w * 0.86, h * 0.57, -0.3, 18, rs)
    bud(cv, st[-1][0] + 20, st[-1][1] - 40, -1.2, 16, rs)
    blossom(cv, w * 0.36, h * 0.62, 96, rs)
    blossom(cv, w * 0.68, h * 0.42, 86, rs)
    blossom(cv, w * 0.50, h * 0.33, 74, rs)
    cv.finish(name, edge=0.011)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    star_flower("star_a", 3, twist=0.2)
    star_flower("star_b", 11, twist=1.0)
    dahlia("dahlia", 5)
    branch("branch_a", 21)
    branch("branch_b", 34, flip=True, density=1.15)
    branch("branch_c", 55, w=1300, h=760, density=0.85)
    sprig("sprig", 8)
