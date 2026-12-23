#!/usr/bin/env python3
"""Turn your own pictures into paper cutouts for one project.

    cut.py <project folder> hall tv      only these jobs
    cut.py <project folder>              every job whose picture is in <project>/src

Put the pictures in <project>/src under the file names in JOBS below. Each subject sits on a flat green or magenta screen
(clouds on black); a sheet with several objects needs clear space between them. This keys the screen out, removes the
spill, splits sheets into single objects, resizes each to the size the film shows it at, and glues a hand-cut off-white paper
border under it. Writes assets/img/<name>.webp and manifest.json. For the job in TRACE it also writes the whole picture, the
picture with a hole in it and the cut line that the scissors follow in scene 2.
"""
import json, os, sys
import numpy as np, cv2

if len(sys.argv) < 2: sys.exit(__doc__)
ROOT = os.path.abspath(sys.argv[1])
SRC, OUT = os.path.join(ROOT, "src"), os.path.join(ROOT, "assets", "img")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)
PAPER = np.array([226, 236, 241], np.float32)      # BGR of #f1ece2


def sstep(lo, hi, x):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def key(img, screen):
    """BGR uint8 -> (BGR float, alpha float 0..1) with the screen colour removed."""
    f = img.astype(np.float32)
    b, g, r = f[..., 0], f[..., 1], f[..., 2]
    if screen == "green":
        ex = g - np.maximum(r, b)
        a = 1 - sstep(14, 56, ex)
        g2 = np.where(ex > 0, g - ex * 0.92, g)
        f = np.dstack([b, g2, r])
    elif screen == "magenta":
        ex = np.minimum(r, b) - g
        a = 1 - sstep(14, 56, ex)
        r2 = np.where(ex > 0, r - ex * 0.92, r)
        b2 = np.where(ex > 0, b - ex * 0.92, b)
        f = np.dstack([b2, g, r2])
    elif screen == "black":                       # clouds: brightness is the alpha
        l = f.max(axis=2) / 255.0
        a = sstep(0.05, 0.55, l)
        f = np.clip(255 * (0.50 + 0.50 * sstep(0.15, 0.95, l))[..., None] * np.array([1.0, 0.985, 0.97], np.float32), 0, 255)
    else:
        raise ValueError(screen)
    return f, a.astype(np.float32)


def parts(a, n, min_frac=0.002):
    """The n biggest connected pieces of the alpha, in reading order."""
    m = (a > 0.5).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
    k, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    idx = [i for i in range(1, k) if st[i, cv2.CC_STAT_AREA] > min_frac * a.size]
    idx.sort(key=lambda i: -st[i, cv2.CC_STAT_AREA])
    idx = idx[:n]
    H = a.shape[0]
    rows = max(1, round(np.sqrt(len(idx) / (a.shape[1] / H)))) if len(idx) > 2 else 1
    idx.sort(key=lambda i: (int((st[i, 1] + st[i, 3] / 2) / (H / rows)), st[i, 0]))
    out = []
    for i in idx:
        x, y, w, h = st[i, :4]
        sel = cv2.dilate((lab == i).astype(np.uint8), np.ones((9, 9), np.uint8))
        out.append((x, y, w, h, sel))
    return out


def sticker(f, a, width, border, holes=True):
    """Resize to `width`, erode the edge a touch, add the paper border. -> BGRA uint8."""
    s = width / f.shape[1]
    interp = cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC
    f = cv2.resize(f, None, fx=s, fy=s, interpolation=interp)
    a = cv2.resize(a, None, fx=s, fy=s, interpolation=interp)
    a = cv2.erode(a, np.ones((3, 3), np.uint8))
    a = cv2.GaussianBlur(a, (0, 0), 0.7)
    if border <= 0:
        return np.dstack([np.clip(f, 0, 255), a * 255]).astype(np.uint8)
    pad = border * 2 + 6                          # placed() below repeats this sum
    f = cv2.copyMakeBorder(f, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=(0, 0, 0))
    a = cv2.copyMakeBorder(a, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
    m = (a > 0.35).astype(np.uint8)
    if holes:                                    # paper shows through nothing: fill the gaps
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (border * 2 + 1,) * 2))
    d = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (border * 2 + 1,) * 2)).astype(np.float32)
    e = cv2.GaussianBlur(d, (0, 0), border * 0.55)
    h, w = e.shape                               # scissor wobble: low-frequency noise on the threshold
    nz = cv2.resize(rng.random((max(2, h // 46), max(2, w // 46))).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    e = e + (nz - 0.5) * 0.36
    pa = sstep(0.47, 0.53, e)
    grain = (rng.random((h, w, 1)).astype(np.float32) - 0.5) * 9
    paper = np.clip(PAPER + grain, 0, 255) * np.ones((h, w, 3), np.float32)
    rgb = f * a[..., None] + paper * (1 - a[..., None])
    alpha = np.maximum(pa, a)
    return np.dstack([np.clip(rgb, 0, 255), alpha * 255]).astype(np.uint8)


PAD = 44


def shadow(c):
    """Soft contact shadow baked under the piece (cheaper than a CSS filter on every sub-frame). Adds PAD on every side."""
    c = cv2.copyMakeBorder(c, PAD, PAD, PAD, PAD, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0)).astype(np.float32)
    a = c[..., 3] / 255
    def off(dy, sig, k):
        return cv2.GaussianBlur(np.roll(a, dy, axis=0), (0, 0), sig) * k
    sh = np.maximum(off(14, 13, 0.42), off(4, 3, 0.34))
    oa = a + sh * (1 - a)
    rgb = c[..., :3] * (a / np.maximum(oa, 1e-4))[..., None]
    return np.dstack([rgb, oa * 255]).clip(0, 255).astype(np.uint8)


def trim(rgba, margin=4):
    ys, xs = np.where(rgba[..., 3] > 8)
    y0, y1 = max(0, ys.min() - margin), min(rgba.shape[0], ys.max() + margin + 1)
    x0, x1 = max(0, xs.min() - margin), min(rgba.shape[1], xs.max() + margin + 1)
    return rgba[y0:y1, x0:x1]


def placed(rgba, margin=4):
    """top left corner that trim() keeps"""
    ys, xs = np.where(rgba[..., 3] > 8)
    return max(0, xs.min() - margin), max(0, ys.min() - margin)


def trace(img, piece, x0, y0, s, border, st):
    """The uncut picture behind a piece, lined up with it: whole, with the piece punched out, and the cut line."""
    tx, ty = placed(piece); pad = border * 2 + 6
    raw = cv2.resize(img, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC); H, W = raw.shape[:2]
    dx, dy = round(pad + PAD - tx - x0 * s), round(pad + PAD - ty - y0 * s)      # where the raw picture sits, in the piece's own pixels
    sil = cv2.morphologyEx((st[..., 3] > 235).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    c = max(cv2.findContours(sil, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)
    full = np.zeros_like(sil); cv2.drawContours(full, [c], -1, 1, -1)
    hole = cv2.GaussianBlur(cv2.warpAffine(full.astype(np.float32), np.float32([[1, 0, -dx], [0, 1, -dy]]), (W, H)), (0, 0), 0.8)
    cv2.imwrite(os.path.join(OUT, "raw.jpg"), raw, [cv2.IMWRITE_JPEG_QUALITY, 92])
    cv2.imwrite(os.path.join(OUT, "rawhole.webp"), np.dstack([raw, ((1 - hole) * 255).astype(np.uint8)]), [cv2.IMWRITE_WEBP_QUALITY, 90])
    P = c[:, 0, :].astype(np.float32); P = np.roll(P, -int(np.argmax(P[:, 1] - P[:, 0] * 0.8)), axis=0)      # start bottom left
    sm = np.stack([np.convolve(np.r_[P[-9:, k], P[:, k], P[:9, k]], np.ones(19) / 19, "valid") for k in (0, 1)], 1)
    if sm[len(sm) // 8, 1] > sm[0, 1] - 5: sm = sm[::-1]                      # and go up the left side first
    pts = sm[np.linspace(0, len(sm) - 1, 220).astype(int)]
    json.dump({"dx": dx, "dy": dy, "w": W, "h": H, "pts": [[round(float(x), 1), round(float(y), 1)] for x, y in pts]}, open(os.path.join(OUT, "raw.json"), "w"))
    print("raw.jpg, rawhole.webp, raw.json: the cut line of", TRACE)


TRACE = "editor"
# name: (source file, screen, [(piece name, shown width px, paper border px)], holes filled under the paper)
JOBS = {
    "hall":   ("hall.png", "green", [("hall", 1240, 22)], True),
    "trees":  ("trees.png", "magenta", [("cypress", 300, 16), ("oak", 560, 18)], True),
    "editor": ("editor.png", "green", [("editor", 760, 18)], True),
    "tv":     ("tv.png", "green", [("tv", 900, 18)], True),
    "tower":  ("tower.png", "green", [("tower", 900, 20)], True),
    "clouds": ("clouds.png", "black", [("cloud1", 600, 12), ("cloud2", 600, 12), ("cloud3", 600, 12), ("cloud4", 600, 12)], True),
    "birds":  ("birds.png", "green", [("bird%d" % i, 190, 7) for i in range(1, 7)], True),
    "news":   ("newspaper.png", "green", [("news", 1000, 0)], True),
    "desk2":  ("typewriter_laptop.png", "green", [("typewriter", 760, 0), ("laptop", 620, 16)], True),
    "props":  ("props.png", "green", [("reel", 330, 12), ("camera", 330, 14), ("hand", 380, 14), ("plane", 420, 12)], True),
    "houses": ("houses.png", "green", [("houses", 1240, 18)], True),
}


def run(names):
    man_path = os.path.join(OUT, "manifest.json")
    man = json.load(open(man_path)) if os.path.exists(man_path) else {}
    for n in names:
        fn, screen, pieces, holes = JOBS[n]
        p = os.path.join(SRC, fn)
        if not os.path.exists(p):
            print("skip (no source):", fn); continue
        img = cv2.imread(p, cv2.IMREAD_COLOR)
        f, a = key(img, screen)
        if screen == "black":
            a = cv2.GaussianBlur(a, (0, 0), 1.2)
        ps = parts(a, len(pieces))
        if len(ps) != len(pieces):
            print("!!", n, "found", len(ps), "pieces, wanted", len(pieces))
        for (name, width, border), (x, y, w, h, sel) in zip(pieces, ps):
            m = 12
            x0, y0, x1, y1 = max(0, x - m), max(0, y - m), min(a.shape[1], x + w + m), min(a.shape[0], y + h + m)
            ff, aa = f[y0:y1, x0:x1], (a * sel)[y0:y1, x0:x1]
            piece = sticker(ff, aa, width, border, holes)
            out = trim(piece)
            if name != "reel":                       # it spins: its shadow is a still disc in the page
                out = shadow(out)
            if name == TRACE:
                trace(img, piece, x0, y0, width / ff.shape[1], border, out)
            cv2.imwrite(os.path.join(OUT, name + ".webp"), out, [cv2.IMWRITE_WEBP_QUALITY, 92])
            man[name] = {"w": int(out.shape[1]), "h": int(out.shape[0])}
            print(name, out.shape[1], "x", out.shape[0])
    json.dump(man, open(man_path, "w"), indent=1, sort_keys=True)


if __name__ == "__main__":
    run(sys.argv[2:] or list(JOBS))
