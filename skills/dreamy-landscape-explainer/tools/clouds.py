"""Soft cumulus banks as RGBA pictures: a 3D density field (puffs + eroding billow noise), lit by marching light through it.
   clouds.py recipe.json outdir   -> outdir/bank0.png ...   (called by `dream world`; a few seconds a bank, four at a time)"""
import os
for k in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ.setdefault(k, "2")
import sys, json, time, hashlib, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np, cv2
from PIL import Image
cv2.setNumThreads(2)


def hexrgb(h): h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def _w(n, c):                                              # interpolation matrix: n samples over cells of size c, eased
    p = np.arange(n) / c; i = p.astype(int); t = p - i; t = t * t * (3 - 2 * t); M = np.zeros((n, i.max() + 2), np.float32)
    M[np.arange(n), i] = 1 - t; M[np.arange(n), i + 1] = t; return M


def noise3(rng, shape, cell, octaves, gain=.58):
    Z, Y, X = shape; S = int(np.hypot(Z, X)) + 2; out = np.zeros(shape, np.float32); amp, tot = 1., 0.
    for o in range(octaves):
        c = max(cell / 2 ** o, 1.6); Ms, My = _w(S, c), _w(Y, c); g = rng.random((Ms.shape[1], My.shape[1], Ms.shape[1])).astype(np.float32)
        n = np.einsum("yg,zgx->yzx", My, np.tensordot(Ms, np.tensordot(g, Ms, (2, 1)), (1, 0)), optimize=True)      # (Y, S, S)
        R = cv2.getRotationMatrix2D((S / 2, S / 2), 27 + 41 * o, 1); R[:, 2] += [(X - S) / 2, (Z - S) / 2]              # turned, so no grid shows
        for y in range(Y): out[:, y] += amp * (1 - np.abs(2 * cv2.warpAffine(n[y], R, (X, Z)) - 1))
        tot += amp; amp *= gain
    return out / tot


BOX, W0 = (330, 170, 420), 400
def field():
    """One billow-noise block shared by every bank (each takes its own flipped, shifted piece). Made once, about 10 s, then read from disk."""
    p = os.path.join(tempfile.gettempdir(), "dreamscape-noise-v1.npy")
    if not os.path.exists(p): np.save(p + ".tmp.npy", noise3(np.random.default_rng(5), BOX, W0 * .12, 5).astype(np.float16)); os.replace(p + ".tmp.npy", p)
    return np.load(p, mmap_mode="r")


def bank(seed, aspect=1.9, lit="#fff0dc", shade="#a9a6b4", sun=(.6, .45, .6), W=400, puff=.30, n=15, erode=.62, dens=34., tall=1.):
    rng = np.random.default_rng(seed); X = W; Z = int(W / aspect); Y = min(160, int(Z * .55))
    zz, yy, xx = np.arange(Z)[:, None, None], np.arange(Y)[None, :, None], np.arange(X)[None, None, :]
    f = np.full((Z, Y, X), -1., np.float32); pts = []
    u = np.linspace(-.78, .78, n) + rng.normal(0, .04, n); env = np.clip(1 - np.abs(u) ** 2, .12, 1) * (.4 + .7 * rng.random(n))
    for a, e in zip(u, env):
        r = Z * puff * (.5 + .55 * e); c = np.array([X * (.5 + a * .5), Y * (.5 + rng.normal(0, .06)), r * .6 + Z * .05]); pts.append((*c, r))
        while c[2] < Z * (.10 + .74 * e * tall):                            # each puff buds from the one below it
            d = np.array([rng.normal(0, .55), rng.normal(-.1, .35), rng.uniform(.5, 1)]); q = r * rng.uniform(.70, .90); c = c + d * r * .62; r = q
            if c[2] + r > Z * .95 or r < Z * .05: break
            pts.append((*c, r))
    for cx, cy, cz, r in pts:
        x0, x1 = max(0, int(cx - 1.9 * r)), min(X, int(cx + 1.9 * r)); z0, z1 = max(0, int(cz - 1.9 * r)), min(Z, int(cz + 1.9 * r))
        if x1 <= x0 or z1 <= z0: continue
        d = 1 - np.sqrt(((xx[..., x0:x1] - cx) / r) ** 2 + ((yy - cy) / r) ** 2 + ((zz[z0:z1] - cz) / r) ** 2)
        s = f[z0:z1, :, x0:x1]; np.maximum(s, d.astype(np.float32), out=s)
    B = field(); o = [int(rng.integers(0, b - q + 1)) for b, q in zip(BOX, f.shape)]; nz = B[o[0]:o[0] + Z, o[1]:o[1] + Y, o[2]:o[2] + X].astype(np.float32)
    if rng.random() < .5: nz = nz[:, :, ::-1]
    if rng.random() < .5: nz = nz[:, ::-1]
    f -= np.clip(1 - (zz / Z - .02 - .16 * nz) / .13, 0, 1.4)               # a ragged underside, not a ruled line
    d = np.clip((f - erode * (1.55 - 2.0 * nz) + .16) * 3.0, 0, 1)
    ed = lambda q, m: np.clip(np.minimum(q, m - 1 - q) / (m * .07), 0, 1)
    d = (d * ed(xx, X) * np.clip((Z - 1 - zz) / (Z * .05), 0, 1)).astype(np.float32)
    sx, sy, sz = sun; M = np.float32([[1, 0, sx / sz], [0, 1, -sy / sz]])   # light marches down through the slices
    L = np.empty_like(d); acc = np.zeros((Y, X), np.float32)
    for z in range(Z - 1, -1, -1): L[z] = acc; acc = cv2.warpAffine(acc + d[z], M, (X, Y), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
    k = dens / W; T = .75 * np.exp(-L * k) + .25 * np.exp(-L * k * .2)        # second term: light scattered inside
    a = 1 - np.exp(-d * k * 4); tr = np.cumprod(1 - a, axis=1); tr = np.concatenate([np.ones_like(tr[:, :1]), tr[:, :-1]], 1); w = tr * a
    al = w.sum(1); g = np.maximum(al, 1e-4); t = np.clip((w * T).sum(1) / g * 1.12, 0, 1); am = .45 + .55 * (np.arange(Z) / Z)[:, None]
    C = hexrgb(shade) * (.70 + .45 * am)[..., None] * (1 - t[..., None]) + hexrgb(lit) * t[..., None]
    im = np.dstack([np.clip(C, 0, 1), np.clip(al * 1.02, 0, 1)])[::-1]
    return Image.fromarray((im * 255).astype(np.uint8)).resize((W * 3, Z * 3), Image.BICUBIC)


def _one(a):
    i, q, R, out = a; pal = R["clouds"][1 if q.get("alt") else 0]; asp = max(1.25, q["size"][0] / q["size"][1])
    kw = dict(seed=q.get("seed", R.get("seed", 1) * 100 + i), aspect=round(asp, 3), lit=pal[0], shade=pal[1], sun=q.get("sun", R.get("cloud_sun", [.6, .45, .6])), tall=q.get("tall", 1.), n=q.get("n", 15), erode=q.get("erode", .62), puff=q.get("puff", .30))
    key = f"{out}/bank{i}.key"; h = hashlib.md5((json.dumps(kw) + open(os.path.realpath(__file__)).read()).encode()).hexdigest()
    if os.path.exists(key) and open(key).read() == h and os.path.exists(f"{out}/bank{i}.png"): return f"bank {i}: kept"
    t = time.time(); bank(**kw).save(f"{out}/bank{i}.png"); open(key, "w").write(h); return f"bank {i}: {time.time() - t:.1f}s"


if __name__ == "__main__":
    R = json.load(open(sys.argv[1])); os.makedirs(sys.argv[2], exist_ok=True); field()
    with ProcessPoolExecutor(4) as ex: print(*ex.map(_one, [(i, q, R, sys.argv[2]) for i, q in enumerate(R.get("banks", []))]), sep="\n")
