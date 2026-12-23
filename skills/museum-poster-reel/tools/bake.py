"""Bake every static texture once, so the page never runs a live filter on a big layer.

    bake.py <project>/assets/img                 the bloom map of each gold object and the blurred foreground props that are there
    bake.py <project>/assets/img --textures      also a new paper tile and new film grain (they already come with the template)

Run it after swapping an object (tools/prep_images.py). Gold objects: magnet, telephone, hourglass, framed-bust (.webp).
Foreground props: envelopes, lilies (.webp). A dollar scan or any other note: dollar-scan.jpg -> dollar.jpg."""
import pathlib, sys, cv2, numpy as np
A = pathlib.Path(sys.argv[1]); TEXTURES = "--textures" in sys.argv
rs = np.random.RandomState(20260101)

def wrapblur(x, s):
    p = int(s * 3) + 2; p = min(p, x.shape[0])
    y = cv2.GaussianBlur(np.pad(x, p, mode='wrap'), (0, 0), s); return np.ascontiguousarray(y[p:-p, p:-p])


def textures():
    # ---- paper: seamless 1024 tile, cream, with mottling, tooth and fibres
    N = 1024
    base = np.array([207, 231, 243], np.float32)            # BGR of #f3e7cf
    mot = wrapblur(rs.randn(N, N).astype(np.float32), 60); mot /= np.abs(mot).max()
    mot2 = wrapblur(rs.randn(N, N).astype(np.float32), 14); mot2 /= np.abs(mot2).max()
    tooth = wrapblur(rs.randn(N, N).astype(np.float32), 0.7); tooth /= tooth.std()
    fib = np.zeros((N * 3, N * 3), np.float32)               # draw on a 3x3 canvas so fibres wrap
    def fibres(n, lo, hi, val, th):
        for _ in range(n):
            x, y = rs.uniform(N, 2 * N), rs.uniform(N, 2 * N); a = rs.uniform(0, np.pi); L = rs.uniform(lo, hi); k = rs.uniform(-0.012, 0.012)
            pts = []
            for s in np.linspace(0, L, 12): pts.append((x, y)); x += np.cos(a) * L / 12; y += np.sin(a) * L / 12; a += k * L / 12
            for dx in (-N, 0, N):
                for dy in (-N, 0, N):
                    cv2.polylines(fib, [np.array([(px + dx, py + dy) for px, py in pts], np.int32)], False, float(val), th, cv2.LINE_AA)
    fibres(520, 14, 60, -1.0, 1); fibres(300, 10, 46, 1.0, 1); fibres(36, 40, 120, -1.6, 1)
    fib = cv2.GaussianBlur(fib, (0, 0), 0.6)[N:2 * N, N:2 * N]
    specks = (rs.rand(N, N) > 0.9993).astype(np.float32); specks = wrapblur(specks, 0.9) * 6
    L = 10 * mot + 5.5 * mot2 + 4.2 * tooth + 9 * fib - 12 * specks
    paper = base[None, None, :] + L[..., None] * np.array([1.15, 1.0, 0.9], np.float32)
    paper += (wrapblur(rs.randn(N, N).astype(np.float32), 90) * 60)[..., None] * np.array([-1.0, 0.1, 0.5], np.float32)   # slow warm/cool drift
    cv2.imwrite(str(A / "paper.jpg"), np.clip(paper, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])

    # ---- film grain: 6 neutral tiles for an overlay blend
    for i in range(6):
        g = rs.randn(512, 512).astype(np.float32); g = 0.72 * g + 0.5 * wrapblur(g, 0.8) / 0.55
        cv2.imwrite(str(A / f"grain{i}.png"), np.clip(128 + 30 * g, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 9])

if TEXTURES: textures()

# ---- pre-blurred foreground props (depth of field)
def blurred(name, sigma, scale, out):
    if not (A / f"{name}.webp").exists(): return
    im = cv2.imread(str(A / f"{name}.webp"), cv2.IMREAD_UNCHANGED).astype(np.float32)
    im = cv2.resize(im, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    p = int(sigma * 3.2); im = cv2.copyMakeBorder(im, p, p, p, p, cv2.BORDER_CONSTANT, value=0)
    a = im[..., 3:4] / 255; pm = cv2.GaussianBlur(im[..., :3] * a, (0, 0), sigma); ab = cv2.GaussianBlur(a, (0, 0), sigma)[..., None]
    rgb = pm / np.maximum(ab, 1e-4); o = np.dstack([rgb, ab * 255])
    cv2.imwrite(str(A / out), np.clip(o, 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 88]); print(out, o.shape[1], "x", o.shape[0], "pad", p)
blurred("envelopes", 9, 0.7, "envelopes_blur.webp")
blurred("lilies", 6, 0.7, "lilies_blur.webp")
blurred("lilies", 2.2, 0.7, "lilies_soft.webp")

# ---- bloom maps for the gold: the highlights only, blurred, to lay over the object with a screen blend
def bloom(name, thr=105, sigma=20, scale=0.5):
    if not (A / f"{name}.webp").exists(): return
    im = cv2.imread(str(A / f"{name}.webp"), cv2.IMREAD_UNCHANGED).astype(np.float32)
    im = cv2.resize(im, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA); a = im[..., 3:4] / 255
    lum = (0.114 * im[..., 0] + 0.587 * im[..., 1] + 0.299 * im[..., 2])[..., None]
    k = np.clip((lum - thr) / (255 - thr), 0, 1) ** 1.2 * a
    p = 66; hi = cv2.copyMakeBorder(im[..., :3] * k, p, p, p, p, cv2.BORDER_CONSTANT, value=0)
    hi = cv2.GaussianBlur(hi, (0, 0), sigma) * 3.0 + cv2.GaussianBlur(hi, (0, 0), 6) * 0.8
    al = np.clip(hi.max(2, keepdims=True) / 255, 0, 1); rgb = np.clip(hi / np.maximum(al, 1e-3), 0, 255)       # straight alpha: colour / strength
    cv2.imwrite(str(A / f"{name}_bloom.webp"), np.dstack([rgb, al * 255]).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 88]); print(name + "_bloom.webp", hi.shape[1], "x", hi.shape[0], "pad", p, "scale", scale, "peak alpha", round(float(al.max()), 2))
for n in ("magnet", "telephone", "hourglass", "framed-bust"): bloom(n)

# ---- the dollar: crop the scan to the note, 1600 wide
d = cv2.imread(str(A / "dollar-scan.jpg")) if (A / "dollar-scan.jpg").exists() else None
if d is not None:
    g = cv2.cvtColor(d, cv2.COLOR_BGR2GRAY); m = g < 232; ys = np.where(m.mean(1) > 0.5)[0]; xs = np.where(m.mean(0) > 0.5)[0]
    d = d[ys.min() + 4:ys.max() - 3, xs.min() + 4:xs.max() - 3]; d = cv2.resize(d, (1600, round(1600 * d.shape[0] / d.shape[1])), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(A / "dollar.jpg"), d, [cv2.IMWRITE_JPEG_QUALITY, 92]); print("dollar.jpg", d.shape[1], "x", d.shape[0])
