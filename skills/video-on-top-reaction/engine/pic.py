#!/usr/bin/env python3
"""pic.py: the picture without words -> assets/v/pic.mp4 (1080x1920, 29.97). The speaker, the split, the references, the burns, the hook's light.
Every move is sampled across the shutter, so the blur is the real path of the camera, not a filter.
   pic.py            bake all      pic.py --at 1.1,1.2 out.jpg [cols]   a sheet of exact frames      pic.py --range a,b out.mp4"""
import sys, subprocess, collections, json, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
from plan import *
W, H = 1080, 1920; CX0, CWD = CROP
clamp = lambda x, a=0., b=1.: min(b, max(a, x))
def ramp(u, p=3.1):                                                     # slow, fast, slow: a speed ramp; the peak sits dead centre
    u = clamp(u); return u ** p / (u ** p + (1 - u) ** p)
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
# ---------------------------------------------------------------- the camera: locked. No tracking, no drift, no push between moves
def anchor(t, n): return np.array(EYE, float) + next((np.array(q[1:3], float) for q in SHIFT if n < q[0]), 0)      # one point of the 4K frame, nudged where a recording sits a pixel or two off, so the room never moves
def hold(i, t):
    return np.array(LAY[CAM[i][2]], float)
def cam_i(t): return max(k for k in range(len(CAM)) if t >= CAM[k][0] - (CAM[k][1] / 2 if CAM[k][1] else 1e-4))
def cam(t, i=None):
    t = max(t, 0); fixed = i is not None
    i = cam_i(t) if i is None else i; c, d, L = CAM[i]
    if d and t < c + d / 2: e = ramp((t - c) / d + .5); v = hold(i - 1, t) * (1 - e) + hold(i, t) * e; s = np.exp(np.log(hold(i - 1, t)[0]) * (1 - e) + np.log(hold(i, t)[0]) * e); v[0] = s
    else: v = hold(i, t)
    return v
def CAM_AT(t): return CAM[max(k for k in range(len(CAM)) if t >= CAM[k][0] - CAM[k][1] / 2 - 1e-4)]
# ---------------------------------------------------------------- pictures in
def reader(path, w, h, vf, ss=None, t=None):
    c = ["ffmpeg", "-v", "fatal"] + (["-ss", "%.4f" % ss] if ss is not None else []) + ["-i", path] + (["-t", "%.4f" % t] if t else []) + ["-an", "-vf", vf + (",format=rgb24" if vf else "format=rgb24"), "-fps_mode", "passthrough", "-f", "rawvideo", "-"]
    p = subprocess.Popen(c, stdout=subprocess.PIPE, bufsize=1 << 24)
    while True:
        b = p.stdout.read(w * h * 3)
        if len(b) < w * h * 3: break
        yield np.frombuffer(b, np.uint8).reshape(h, w, 3)
_dim = {}
def dims(p):
    if p not in _dim: _dim[p] = tuple(int(x) for x in subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", p], text=True).strip().split(",")[:2])
    return _dim[p]
_clip = {}
def clipframes(r):
    k = REFS.index(r)
    if r[3] in ('code', 'wall'): return
    if k not in _clip and r[3].endswith('.png'): _clip[k] = [cv2.imread(r[3])[..., ::-1].copy()]
    if k not in _clip:
        w, h = dims(r[3]); d = (r[1] - r[0]) * r[5] + .4; _clip[k] = list(reader(r[3], w, h, "fps=30000/1001" if r[5] < 3 else "fps=30000/1001/%g" % r[5], r[4], d))
    return _clip[k]
_flow = {}
def refsrc(r, t):                                                     # slowed footage gets real in-between frames (optical flow), never doubled ones
    F = clipframes(r)
    if len(F) == 1: return F[0]
    x = (t - r[0] - r[7].get('wait', 0)) * (r[5] if r[5] < 3 else 1) / FR; x = clamp(x, 0, len(F) - 1.001); i = int(x); f = x - i
    if r[5] >= 1 or f < .02 or r[5] == 1.0: return F[int(round(x))]
    a, b = F[i], F[i + 1]; k = (REFS.index(r), i)
    if cv2.absdiff(a[::8, ::8], b[::8, ::8]).mean() > 34: return a        # never blend across a cut in the reference
    if k not in _flow:
        g = [cv2.resize(cv2.cvtColor(z, cv2.COLOR_RGB2GRAY), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA) for z in (a, b)]; D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
        _flow[k] = [cv2.resize(D.calc(g[p], g[1 - p], None), (a.shape[1], a.shape[0])) * 2 for p in (0, 1)]
    ab, ba = _flow[k]; h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    A = cv2.remap(a, xx - ab[..., 0] * f, yy - ab[..., 1] * f, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); B = cv2.remap(b, xx - ba[..., 0] * (1 - f), yy - ba[..., 1] * (1 - f), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(A, 1 - f, B, f, 0)
BD = dict(k=cv2.BORDER_CONSTANT, r=cv2.BORDER_REFLECT_101, e=cv2.BORDER_REPLICATE)
def place(src, c, th, o):                                              # source point c[:2] lands at (540, Y), c[2] source px span the frame
    cx, cy, w = c; s = W / w; a = src
    if o.get("cut"): q = cv2.GaussianBlur(a[o["cut"] - 8:o["cut"]].mean(0, keepdims=True).astype(np.float32), (0, 0), 9); a = np.vstack([a[:o["cut"]], np.repeat(q, 400, 0).astype(np.uint8)])      # the table top simply carries on
    if o.get("black"): a = a.copy(); a[o["black"]:] = 0
    if o.get("fade"): y0, y1 = o["fade"]; a = (a * (1 - np.clip((np.arange(a.shape[0]) - y0) / (y1 - y0), 0, 1) ** 1.3)[:, None, None]).astype(np.uint8)      # falls to black towards the bottom
    if s < .75: a = cv2.GaussianBlur(a, (0, 0), .40 / s)
    z = cv2.warpAffine(a, np.float32([[s, 0, W / 2 - cx * s], [0, s, o.get("Y", th / 2) - cy * s]]), (W, th), flags=cv2.INTER_LANCZOS4 if s > 1 else cv2.INTER_AREA, borderMode=BD[o.get("bd", "e")]).astype(np.float32)
    if s > 1.15: z = z + o.get('sharp', .5) * (z - cv2.GaussianBlur(z, (0, 0), s * .8))
    z = np.clip(z, 0, 255) / 255
    if o.get("floor"): z = np.clip((z - o["floor"]) / (1 - o["floor"]), 0, 1)      # near-black to black, so the edge of the clip cannot show
    z = z * o.get("gain", 1)
    return z ** o["lift"] if o.get("lift") else z
def openpic(r, t, q):                                                  # B: the clip fills the frame (q = 2) and makes room for the speaker as the seam rises (q = 1); one continuous move of the same picture
    (fx, fy, fw), (sx, sy, sw) = r[7]["open"]; e = clamp(2 - q); w = float(np.exp(np.log(fw) * (1 - e) + np.log(sw) * e)); s_ = W / w; src = refsrc(r, t)
    if (id(src), "g") not in _og:
        _og.clear(); a = r[7].get('fix', lambda z: z)(src).astype(np.float32); _og[(id(src), "g")] = np.clip(a + .45 * (a - cv2.GaussianBlur(a, (0, 0), 1.6)), 0, 255)
    cx, cy, Y = fx * (1 - e) + sx * e, fy * (1 - e) + sy * e, 960 * (1 - e) + 480 * e
    z = cv2.warpAffine(_og[(id(src), "g")], np.float32([[s_, 0, W / 2 - cx * s_], [0, s_, Y - cy * s_]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    SD = r[7].get('shade', (.16, 1265, 130)); k = 1 - (.42 * np.exp(-(((yy_ - 455 + 60 * e) / 290) ** 2) ** 1.4 - ((xx_ - 520) / 640) ** 4) + SD[0] * (1 - e) * np.exp(-((yy_ - SD[1]) / SD[2]) ** 2 - ((xx_ - 540) / 400) ** 2))[..., None]
    return np.clip(z, 0, 255) / 255 * k                                 # a soft shade under the headline, and one where the caption sits
_og = {}
def refpic(r, t):
    if r[3] == 'code': return codewall.at(t - r[0]) * (1 - .80 * CODEPOOL)
    if r[3] == 'wall': return wall.at(int(round(t / FR))) * POOL ** (.9 + 1.3 * ease((t - r[0] - .7) / .8))
    src = refsrc(r, t); c = r[6]
    if len(c) == 4:                                                    # the wrapped prompt: centred, one slow even push
        u = clamp((t - r[0]) / (r[1] - r[0])); h, w = src.shape[:2]; c = (w / 2, h / 2 - 45, float(np.exp(np.log(c[2]) * (1 - u) + np.log(c[3]) * u)))
    z = place(src, c, H if r[2] == "F" else SEAM, r[7]); return z * POOL if r[7].get("pool") else z
# ---------------------------------------------------------------- the brand montage
_mc = {}
yy_, xx_ = np.mgrid[0:H, 0:W].astype(np.float32); CODEPOOL = np.exp(-(((yy_ - 1265) / 88) ** 2) ** 1.6 - (((xx_ - 540) / 400) ** 2) ** 1.6)[..., None]; POOL = 1 - .40 * np.exp(-((yy_ - 1265) / 150) ** 2 - ((xx_ - 540) / 430) ** 2)[..., None]      # a soft shade where the caption sits, the same on every shot
def mshot(k, n):
    n0, f, t0, c, o = MONT[k]
    if k not in _mc: L = (MONT[k + 1][0] if k + 1 < len(MONT) else MEND) - n0 + 3; g = P + '/assets/ref/' + f[1:] + '.mp4' if f[0] == '@' else K + f + '.mp4'; w, h = dims(g); _mc[k] = list(reader(g, w, h, "fps=30000/1001", t0, L * FR + .1))
    return place(_mc[k][int(clamp(round((n - n0) * o.get('rate', 1)), 0, min(o.get('max', 999), len(_mc[k]) - 1)))], c, H, o)
def mont(n):
    k = max(i for i in range(len(MONT)) if n >= MONT[i][0]); out = None
    for c in PUSH3:                                                    # three frames, blurred along its own travel
        if c - 1 <= n <= c + 1:
            j = next(i for i in range(len(MONT)) if MONT[i][0] == c); A, B = mshot(j - 1, min(n, c)), mshot(j, max(n, c)); acc = 0; m = 160
            for q in range(m):
                u = ramp((n - c + 1 + (q + .5) / m) / 3, 1.8); d = int(round(u * H)); acc = acc + np.vstack([A[d:], B[:d]])
            out = acc / m
    if out is None: out = mshot(k, n)
    if MONT[k][4].get('pool', 1): out = out * POOL
    for c in FLASH:
        if 0 <= n - c < 4: a = (.62, .36, .16, .05)[n - c]; out = 1 - (1 - out) * (1 - a * np.array([1.0, .58, .24], np.float32))
    return out
def ref_at(t):
    for r in REFS:
        if r[0] - 1e-4 <= t < r[1] - 1e-4: return r
# ---------------------------------------------------------------- the light touch: a gentle lift, true skin, slats a little calmer
_x = np.arange(256) / 255.; _g = _x ** .86; _g = _g + .03 * np.sin(np.pi * np.clip(_g, 0, 1)) ** 2
LUT = np.stack([_g * 1.0, _g * .985, _g * .972], 1).clip(0, 1).astype(np.float32); LW = np.array([.2126, .7152, .0722], np.float32)
def grade(a):
    o = np.empty(a.shape, np.float32)
    for c in range(3): o[..., c] = cv2.LUT(a[..., c], LUT[:, c])
    r, g, b = o[..., 0], o[..., 1], o[..., 2]; mx = np.maximum(r, np.maximum(g, b)); sat = (mx - np.minimum(r, np.minimum(g, b))) / (mx + 1e-3)
    m = np.clip((r - g - .02) / .05, 0, 1) * np.clip((.56 - sat) / .14, 0, 1) * np.clip((b - g * .86) / (g * .10 + 1e-3), 0, 1); m = cv2.GaussianBlur(m, (0, 0), 4)[..., None]
    o *= 1 + m * (np.array([.988, 1.026, .942], np.float32) - 1); r, g, b = o[..., 0], o[..., 1], o[..., 2]
    k = np.clip((sat - .52) / .22, 0, 1) * (r > b) * .20; y = (o @ LW); return o + (y[..., None] - o) * k[..., None]
# ---------------------------------------------------------------- a jump that sits inside a move: the two shots flow into each other over a few frames, in the locked frame
_mf = {}; RAW = {}
def morph_prep(c):
    a, b = RAW[c - 1], RAW[c]; d = np.zeros(2); h, w = a.shape[:2]; T = np.float32([[1, 0, d[0]], [0, 1, d[1]]])
    b2 = cv2.warpAffine(b, T, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    g = [cv2.resize(cv2.cvtColor(z, cv2.COLOR_RGB2GRAY), (w // 4, h // 4), interpolation=cv2.INTER_AREA) for z in (a, b2)]; g = [cv2.LUT(z, (255 * (np.arange(256) / 255.) ** .6).astype(np.uint8)) for z in g]
    D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); D.setFinestScale(1); D.setVariationalRefinementAlpha(40)
    f = [cv2.resize(cv2.GaussianBlur(D.calc(g[i], g[1 - i], None), (0, 0), 5), (w, h)) * 4 for i in (0, 1)]
    df = np.abs(cv2.GaussianBlur(g[0], (0, 0), 3).astype(np.float32) - cv2.GaussianBlur(g[1], (0, 0), 3)); mk = cv2.resize(np.clip(cv2.GaussianBlur((df > 7).astype(np.float32), (0, 0), 6) * 2.2, 0, 1), (w, h))[..., None]
    _mf[c] = (d, [z * mk for z in f])                                 # where the two shots already agree nothing is bent
def morph(n, src):
    for c, (k, how) in MORPH.items():
        if c - k <= n < c + k:
            d, (ab, ba) = _mf[c]; al = ease((n - c + k + .5) / (2 * k)); mix = float(n >= c) if how == 'cut' else ease((n - c + 1.5) / 3) if how == 'fast' else al; A = src if n < c else RAW[c - 1]; B = src if n >= c else RAW[c]; h, w = src.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
            # both shots are drawn in the frame of whichever shot this moment belongs to
            oa = d if n >= c else 0 * d; ob = 0 * d if n >= c else d
            X, Y = (xx - oa[0], yy - oa[1]); FA = cv2.remap(ab, X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); FB = cv2.remap(ba, X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            P1 = cv2.remap(A, X - FA[..., 0] * al, Y - FA[..., 1] * al, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            P2 = cv2.remap(B, xx + ob[0] - FB[..., 0] * (1 - al), yy + ob[1] - FB[..., 1] * (1 - al), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            return cv2.addWeighted(P1, 1 - mix, P2, mix, 0)
    return src
# ---------------------------------------------------------------- one frame
def warp_cam(img, v, A, out_h=H):
    s, X, Y, q = v; return cv2.warpAffine(img, np.float32([[s, 0, X - (A[0] - CX0) * s], [0, s, Y - A[1] * s]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
import light, codewall, wall
_lv = np.arange(256, dtype=np.float32)
def match(a): return cv2.LUT(a, np.clip(np.interp(_lv, TOE[1], TOE[2]), 0, 255).astype(np.uint8))
def speed(t, i=None):                                                  # px per frame at the frame's corner
    a, b = cam(t - FR / 2, i), cam(t + FR / 2, i); return max(abs(b[0] / a[0] - 1) * 1000 + np.hypot(b[1] - a[1], b[2] - a[2]), abs(b[3] - a[3]) * SEAM)
def cam_side(n, src, i, r, nsrc, burnt=False):
    """the speaker (and the split above) at frame n, with camera state i and source frame nsrc"""
    t = n * FR; me = grade(match(src) if TOE and nsrc < TOE[0] else src); sp = speed(t, i); L = CAM_AT(t)[2]; sh = (1.35 if L in BIG or burnt else .85) if sp > 6 else .5; m = 1 if sp < 1.2 else int(clamp(np.ceil(sp * sh / 1.5), 3, 56))
    op = r is not None and "open" in r[7]; P_ = refpic(r, min(t, r[1] - .002)) if r and not op else None; OP = {}; acc = np.zeros((H, W, 3), np.float32); vs = [cam(t + (-sh / 2 + sh * (j + .5) / m) * FR, i) for j in range(m)] if m > 1 else [cam(t, i)]
    for v in vs:
        if op:
            e = SEAM * v[3]; Z = openpic(r, min(t, r[1] - .002), v[3]); im = warp_cam(me, v, anchor(t, nsrc)) if e < H else Z; k = min(H, int(np.floor(e))); im[:k] = Z[:k]
            if k < H: im[k] = im[k] * (1 - (e - k)) + Z[k] * (e - k)
            acc += im; continue
        im = warp_cam(me, v, anchor(t, nsrc))
        if v[3] > .001 and P_ is not None:
            e = SEAM * v[3]; k = int(np.floor(e)); f = e - k; im[:k] = P_[SEAM - k:]
            if f > 0 and k < H and k < SEAM: im[k] = im[k] * (1 - f) + P_[-1] * f
        acc += im
    return acc / len(vs), vs[len(vs) // 2]
def frame(n, src, matte=None):
    t = n * FR; r = ref_at(t + 1e-3)
    if MONT and MONT[0][0] <= n < MEND: return (np.clip(mont(n), 0, 1) * 255 + .5).astype(np.uint8)
    if r and r[2] == "F": out = refpic(r, t).copy()
    else:
        out, v = cam_side(n, morph(n, src), None, r, n)
        if LIGHT and light.T0 <= t <= light.T1: out = light.apply(out, t, n, v, anchor(t, n), matte, warp_cam)
    for bn, name in BURNS + ([(0, LOOP), (NF - 1, LOOP)] if LOOP else []):                  # the end of the reel and its first frame are the same frame of the same clip
        a = burn(bn, name, n)
        if a is not None: out = 1 - (1 - np.clip(out, 0, 1)) * (1 - a)
    return (np.clip(out, 0, 1) * 255 + .5).astype(np.uint8)
_b = {}; BI = json.load(open(BURN + "burns.json"))
def burn(bn, name, n):
    if name not in _b: _b[name] = list(reader(BURN + name + ".mp4", W, H, ""))
    m = BI[name + ".mp4"]; pk = m["peak_frame"]; j = n - bn + pk
    if not 0 <= j < len(_b[name]): return None
    t, t1 = (n - bn) * FR, (m["frames"] - pk) * FR; s = max(t1 - .25, .1); return _b[name][j].astype(np.float32) / 255 * (1 if t <= s else clamp(1 - (t - s) / (t1 - s)))
# ---------------------------------------------------------------- drive
def sources(want=None):
    """(frame, picture) in order: the cut, with PATCH frames laid over it or after its end; past everything, the last frame is held"""
    lo, hi = (min(want), max(want)) if want else (0, NF - 1); q = f"crop={CWD}:2160:{CX0}:0"; it = reader(CUT, CWD, 2160, q, max(0, lo * FR - .010)); pt = {}; last = None; held = 0
    for n in range(lo, hi + 1):
        g = next(it, None); p = next((x for x in PATCH if x[0] <= n < x[1]), None)
        if p:
            if p not in pt: pt[p] = reader(p[2], CWD, 2160, q, p[3] + (n - p[0]) * FR, (p[1] - n + 2) * FR)
            g = next(pt[p], None)
        if g is None: held += 1; g = last
        last = g
        if want is None or n in want: yield n, g
    if held: print("held the last picture for %d frames: the cut ends before NF" % held)
def mattes():
    if not LIGHT or not os.path.exists(MATTE): return []
    c = cv2.VideoCapture(MATTE); M = []
    while True:
        o, f = c.read()
        if not o: return M
        M.append(f[..., 0])
def pmap(fn, it, k=12):
    with ThreadPoolExecutor(k) as ex:
        q = collections.deque()
        for x in it:
            q.append(ex.submit(fn, x))
            if len(q) >= 2 * k: yield q.popleft().result()
        while q: yield q.popleft().result()
def writer(o, w=W, h=H, crf="13"): return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", "30000/1001", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-crf", crf, "-g", "15", "-preset", "fast", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", o], stdin=subprocess.PIPE)
if __name__ == "__main__":
    cv2.setNumThreads(1); M = mattes(); do = lambda x: (x[0], frame(x[0], x[1], M[x[0]] if x[0] < len(M) else None))
    def preload(ns):
        for c, (k, _) in MORPH.items():
            if any(c - k <= n < c + k for n in ns):
                for n, g in sources({c - 1, c}): RAW[n] = g
                morph_prep(c)
        for r in REFS:
            if any(r[0] <= n * FR + .1 and n * FR - .1 <= r[1] for n in ns): clipframes(r)
        for b in [x[1] for x in BURNS] + ([LOOP] if LOOP else []): burn(0, b, 0)
        if any(q[3] == 'wall' and q[0] - .05 <= n * FR <= q[1] + .05 for n in ns for q in REFS): wall.load(reader, dims, next(q[1] for q in REFS if q[3] == 'wall'))
        if any(q[3] == 'code' and q[0] - .05 <= n * FR <= q[1] + .05 for n in ns for q in REFS): codewall.panes()
        for k in range(len(MONT)):
            if any(MONT[k][0] - 3 <= n <= (MONT[k + 1][0] if k + 1 < len(MONT) else MEND) + 3 for n in ns): mshot(k, MONT[k][0])
    if len(sys.argv) > 2 and sys.argv[1] == "--at":
        ns = sorted({round(float(x) / FR) for x in sys.argv[2].split(",")}) if "." in sys.argv[2] else sorted({int(x) for x in sys.argv[2].split(",")}); preload(ns); I = []; cols = int(sys.argv[4]) if len(sys.argv) > 4 else 8; w = int(sys.argv[5]) if len(sys.argv) > 5 else 300
        for n, a in pmap(do, sources(set(ns))):
            a = cv2.resize(a, (w, w * 16 // 9), interpolation=cv2.INTER_AREA)[..., ::-1].copy(); s = "%d  %.2f%s" % (n, n * FR, " *" if n in [j[0] for j in JUMPS] else "")
            if w < 900: cv2.putText(a, s, (6, 20), 0, .5, (0, 0, 0), 4); cv2.putText(a, s, (6, 20), 0, .5, (80, 240, 255), 1)
            I.append(a)
        while len(I) % cols: I.append(I[0] * 0)
        cv2.imwrite(sys.argv[3], np.vstack([np.hstack(I[i:i + cols]) for i in range(0, len(I), cols)]), [1, 92])
    else:
        want = None; o = P + "/assets/v/pic.mp4"
        if len(sys.argv) > 2: a, b = (float(x) for x in sys.argv[2].split(",")); want = set(range(round(a / FR), round(b / FR))); o = sys.argv[3]
        preload(want or range(NF)); w = writer(o)
        for n, a in pmap(do, sources(want)): w.stdin.write(a.tobytes())
        w.stdin.close(); w.wait(); print(o, len(want or range(NF)))
