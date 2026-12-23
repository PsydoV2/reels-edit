"""Paint a style's grounds as stop-motion stills: a few versions of each, cycled every few frames so paper "boils".

    textures.py <style.json> <out_dir> <W> <H> [--n 6] [--seed 7]

For every ground in style["grounds"] (except "footage") it writes <out_dir>/<name><i>.jpg, i = 0..n-1.
A ground is a recipe, all keys optional:
  color       base colour                       "#EBEBEB"
  center      colour at the centre (soft radial) "#f4f2ee"
  vignette    0..1 darkening at the edges        0.25
  grid        [step_px, alpha, wobble_px]        [64, 0.07, 1.5]   ink-coloured hand-drawn grid
  dots        [step_px, alpha, radius_px]        [44, 0.10, 2]     dot grid
  patches     [count, alpha]                     [5, 0.25]         dot-matrix patches (old print)
  weave       0..1                               0.5               paper fibre
  grain       0..1                               0.35              film grain (changes every still)
  scratches   count                              12                hair lines, dust, flecks (change every still)
  ink         colour for lines and dust          "#0a0a0a"
  glow        [x, y, radius, colour, alpha]      a soft light, x and y in 0..1 of the frame
"""
import json, sys, os, argparse
import numpy as np, cv2

ap = argparse.ArgumentParser()
ap.add_argument("style"); ap.add_argument("out"); ap.add_argument("W", type=int); ap.add_argument("H", type=int)
ap.add_argument("--n", type=int, default=6); ap.add_argument("--seed", type=int, default=7)
a = ap.parse_args()
st = json.load(open(a.style)); os.makedirs(a.out, exist_ok=True)
W, H = a.W, a.H
rgb = lambda h: np.array([int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)], np.float32)[::-1]   # BGR for cv2


def paint(g, rng, still):
    base = rgb(g.get("color", "#111111")); ink = rgb(g.get("ink", "#0a0a0a"))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 1.414
    im = np.ones((H, W, 3), np.float32) * base
    if g.get("image"):          # a scanned paper or any picture as the base, cropped to fill, nudged a little each still
        src = cv2.imread(os.path.join(os.path.dirname(os.path.abspath(a.style)), "img", g["image"]))
        if src is not None:
            sh, sw = src.shape[:2]; k = max(W / sw, H / sh) * 1.06; src = cv2.resize(src, (int(sw * k) + 2, int(sh * k) + 2))
            ox, oy = rng.integers(0, src.shape[1] - W + 1), rng.integers(0, src.shape[0] - H + 1)
            im = src[oy:oy + H, ox:ox + W].astype(np.float32) * g.get("image_mix", 1) + im * (1 - g.get("image_mix", 1))
    if "center" in g:
        c = rgb(g["center"]); k = np.clip(1 - r * 1.4, 0, 1)[..., None]; im = im * (1 - k) + c * k
    if g.get("glow"):
        gx, gy, gr, gc, ga = g["glow"]; d = np.sqrt((xx - gx * W) ** 2 + (yy - gy * H) ** 2) / (gr * max(W, H))
        k = (np.exp(-d * d * 2.2) * ga)[..., None]; im = im * (1 - k) + rgb(gc) * k
    big = cv2.resize(rng.normal(0, 1, (9, 16)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    im += big[..., None] * (3 if base.mean() > 128 else 1.5)                     # uneven paper / light
    if g.get("weave"):
        f = rng.normal(0, 1, (H, W)).astype(np.float32)
        wv = cv2.GaussianBlur(f, (1, 9), 0) * 2 + cv2.GaussianBlur(f, (9, 1), 0) * 2
        im += (wv * g["weave"] * (4 if base.mean() > 128 else 2))[..., None]
    if g.get("grid"):
        step, al, wob = g["grid"]; L = np.zeros((H, W), np.float32); ox, oy = rng.integers(0, step, 2)
        for X in range(int(ox), W, int(step)):
            pts = np.array([[X + wob * np.sin(y / 130 + X), y] for y in range(0, H + 20, 20)], np.int32); cv2.polylines(L, [pts], False, 1, 1, cv2.LINE_AA)
        for Y in range(int(oy), H, int(step)):
            pts = np.array([[x, Y + wob * np.sin(x / 150 + Y)] for x in range(0, W + 20, 20)], np.int32); cv2.polylines(L, [pts], False, 1, 1, cv2.LINE_AA)
        L = cv2.GaussianBlur(L, (3, 3), 0)[..., None] * al; im = im * (1 - L) + ink * L
    if g.get("halftone"):       # print dots that grow toward one corner: [step_px, alpha, colour]
        step, al, hc = g["halftone"]; D = np.zeros((H, W), np.float32)
        for y in range(0, H + step, step):
            for x in range((y // step % 2) * step // 2, W + step, step):
                rad = step * 0.48 * max(0.0, min(1.0, 1.15 - (x / W * 0.55 + y / H * 0.7)))
                if rad > 0.6: cv2.circle(D, (x, y), int(rad), 1, -1, cv2.LINE_AA)
        D = D[..., None] * al; im = im * (1 - D) + rgb(hc) * D
    if g.get("dots"):
        step, al, rad = g["dots"]; D = np.zeros((H, W), np.float32)
        for y in range(int(step / 2), H, int(step)):
            for x in range(int(step / 2), W, int(step)): cv2.circle(D, (x, y), int(rad), 1, -1, cv2.LINE_AA)
        D = D[..., None] * al * np.clip(0.35 + r, 0, 1)[..., None]
        dc = ink if base.mean() > 128 else np.array([255, 255, 255], np.float32); im = im * (1 - D) + dc * D
    if g.get("patches"):
        cnt, al = g["patches"]; P = np.zeros((H, W), np.float32); pr = np.random.default_rng(11)   # patches stay put
        for _ in range(int(cnt)):
            cx, cy = pr.integers(0, W), pr.integers(0, H); s = pr.integers(5, 9); n = pr.integers(5, 12)
            for i in range(-n, n):
                for j in range(-n, n):
                    if i * i + j * j < n * n * pr.uniform(.4, 1): cv2.circle(P, (int(cx + i * s * 2), int(cy + j * s * 2)), int(s * .6), 1, -1, cv2.LINE_AA)
        dc = ink if base.mean() > 128 else np.array([255, 255, 255], np.float32); P = P[..., None] * al; im = im * (1 - P) + dc * P
    if g.get("scratches"):   # these change every still: that is the "boil"
        sc = im.copy(); lc = ink if base.mean() > 128 else np.array([235, 235, 235], np.float32)
        for _ in range(int(g["scratches"])):
            k = rng.integers(0, 3); c = sc.copy()
            if k == 0:
                X = int(rng.integers(80, W - 80)); cv2.line(c, (X, 0), (X + int(rng.integers(-14, 14)), H), lc.tolist(), 1, cv2.LINE_AA); al = rng.uniform(.08, .3)
            elif k == 1:
                p = np.cumsum(rng.normal(0, 9, (9, 2)) + rng.normal(0, 7, 2), 0) + [rng.integers(60, W - 60), rng.integers(60, H - 60)]
                cv2.polylines(c, [p.astype(np.int32)], False, lc.tolist(), 1, cv2.LINE_AA); al = .35
            else:
                cv2.ellipse(c, (int(rng.integers(0, W)), int(rng.integers(0, H))), (int(rng.integers(2, 7)), int(rng.integers(2, 6))), float(rng.uniform(0, 180)), 0, 360, lc.tolist(), -1, cv2.LINE_AA)
                c = cv2.GaussianBlur(c, (5, 5), 0); al = .4
            sc = sc * (1 - al) + c * al
        im = sc
    if g.get("vignette"): im *= (1 - g["vignette"] * np.clip(r - 0.25, 0, 1) ** 1.6)[..., None]
    if g.get("grain"): im += rng.normal(0, 1, (H, W, 1)).astype(np.float32) * 9 * g["grain"]
    return np.clip(im, 0, 255).astype(np.uint8)


for name, g in st.get("grounds", {}).items():
    if name == "footage" or not isinstance(g, dict): continue
    for i in range(a.n):
        cv2.imwrite(os.path.join(a.out, f"{name}{i}.jpg"), paint(g, np.random.default_rng(a.seed * 100 + i), i), [cv2.IMWRITE_JPEG_QUALITY, 90])
    print(f"ground {name}: {a.n} stills")
