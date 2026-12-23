"""light.py: the hook's one light. A fine comet comes from behind the speaker, runs under the word as it is said, circles it once and goes;
then it rides the edge of the first reference down into place. Light falls on the real wall and on the speaker's edge. Nothing else in the reel glows."""
import numpy as np, cv2
from scipy.interpolate import PchipInterpolator
from plan import *
C1 = next((m[0] for q, m in zip(CAM, CAM[1:]) if LAY[q[2]][3] != 1 and LAY[m[2]][3] == 1 and m[1]), None)      # the centre of the first split sliding in: the light rides its edge
W, H = 1080, 1920; T0, T1 = 0.0, max((C1 or 0) + .70, LIGHT["run"][-1][0] + .30) if LIGHT else 0; TAIL = .46
# path 1 (screen px): behind the shoulder and head, out to the left, under the word, round its right end, over the top
G_ = dict(dict(amp=.55, fine=1., wall=1., left_k=.62, first=0.), **(LIGHT or dict(path=[(0, 0), (1, 1), (2, 2)], left=(0, 0), k=(0, 0), w=(0, 0), top=(0, 0), behind=(0, 0), run=[(0, 0), (1, 1)], vis=(0, 1, 2, 3), arc=(0, 1, 2, 3), word=(0, 1, 2, 3), embers=(0, 1)))); PTS = np.array(G_["path"], float)
def spline(P, n=60):
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]; u = np.linspace(0, 1, n, endpoint=False)[:, None]; o.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3))
    o = np.vstack(o + [P[-1:]]); L = np.r_[0, np.cumsum(np.hypot(*np.diff(o, axis=0).T))]; return o, L
C, CL = spline(PTS); TOT = CL[-1]
def near(p): return CL[np.argmin(np.hypot(*(C - p).T))]
S_LEFT, S_K, S_W, S_TOP, S_M = (near(G_.get(k, G_["w"])) for k in ("left", "k", "w", "top", "m")); WH = {"L": G_["left_k"] * S_LEFT, "K": S_K, "M": S_M, "M+": S_M + 90, "W": S_W, "T": S_TOP, "E": TOT}; RT = [t for t, _ in G_["run"]]; TE = RT[-1]; V_ = G_["vis"]
prog = PchipInterpolator(RT, [WH.get(q, q) for _, q in G_["run"]])                      # the head of the light passes under each letter as it forms
BEHIND = near(G_["behind"])                                               # up to here the speaker is in front of it
def pos(s): return np.array([np.interp(s, CL, C[:, 0]), np.interp(s, CL, C[:, 1])])
R = np.random.default_rng(5); EMB = [(t, R.normal(0, 1, 2), R.uniform(.35, .8), R.uniform(1.0, 1.9)) for t in np.sort(R.uniform(*G_["embers"], 22))]
def blur(a, s, k):
    b = cv2.resize(a, (W // k, H // k), interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(b, (0, 0), s / k), (W, H), interpolation=cv2.INTER_LINEAR)
def streak(buf, P, I, w0):                                              # a tapered line: thin tail, fine bright head
    for i in range(len(P) - 1):
        k = I[i + 1]
        if k < .004: continue
        cv2.line(buf, tuple(int(x * 16) for x in P[i]), tuple(int(x * 16) for x in P[i + 1]), float(k), max(1, int(round(w0 * (.35 + .65 * k)))), cv2.LINE_AA, 4)
def apply(out, t, n, v, A, matte, warp):
    core = np.zeros((H, W), np.float32); m = None
    if matte is not None: m = warp(cv2.resize(matte, (3840, 2160), interpolation=cv2.INTER_LINEAR)[:, CROP[0]:CROP[0] + CROP[1]], v, A).astype(np.float32) / 255
    # ---- the comet
    if V_[0] <= t < V_[3] + .1:
        ages = np.linspace(TAIL, 0, 72); ts = t - ages; s = prog(np.clip(ts, RT[0], TE)); P = np.array([pos(x) for x in s]); I = (1 - ages / TAIL) ** 1.55
        I *= np.interp(t, V_, [G_['first'], 1, 1, 0]); b = s < BEHIND
        for part, back in ((b, 1), (~b, 0)):
            if part.sum() > 1:
                q = np.zeros((H, W), np.float32); idx = np.where(part)[0]; idx = np.r_[idx, idx[-1] + 1] if back and idx[-1] + 1 < len(P) else idx; streak(q, P[idx], np.clip(I[idx] * 1.25, 0, 1), 7.6 * G_["fine"])
                core = np.maximum(core, q * (1 - m) if back and m is not None else q)
    # ---- what it leaves: one hair-fine arc under the word, cooling
    g = np.interp(t, G_["arc"], [0, .40, .30, 0])
    if g > .003:
        ss = np.linspace(S_K, min(S_W + 60, float(prog(min(max(t, RT[0]), TE)))), 70)
        if ss[-1] > ss[0]:
            u = (ss - S_K) / (S_W + 60 - S_K); q = np.zeros((H, W), np.float32); streak(q, np.array([pos(x) for x in ss]), np.sin(np.pi * np.clip(u, 0, 1)) ** .8 * g, 2.6); core = np.maximum(core, q)
    # ---- embers it sheds
    for t0, d, life, z in EMB:
        a = (t - t0) / life
        if 0 < a < 1: p = pos(float(prog(np.clip(t0, RT[0], TE)))) + d * np.array([26, 18]) * a + np.array([14 * np.sin(5 * t + z), 46 * a * a]); cv2.circle(core, tuple(int(x * 16) for x in p), int(z * 16), float(.75 * (1 - a) ** 1.6), -1, cv2.LINE_AA, 4)
    # ---- the light on the seam: it rides the first reference down
    from __main__ import cam
    e = SEAM * float(cam(t)[3]); k = np.interp(t, [C1 - .24, C1 - .06, C1 + .16, C1 + .55], [0, 1, .8, 0]) if C1 else 0
    if k > .003 and e > 4:
        x = np.arange(W, dtype=np.float32); hx = np.interp(t, [C1 - .22, C1 + .26], [1240, -260]); f = np.exp(-(np.clip(x - hx, 0, None) / 520) ** 1.2) * (x > hx - 40) * np.clip((x - hx + 40) / 60, 0, 1); f = f * k
        y = np.arange(H, dtype=np.float32); core = np.maximum(core, np.exp(-((y - e) / 2.0) ** 2)[:, None] * f[None])
    if core.max() > .003:
        g1, g2, g3 = blur(core, 5, 1), blur(core, 20, 4), blur(core, 110, 8); body = m if m is not None else np.zeros((H, W), np.float32)
        light = g1[..., None] * np.array([1.0, .86, .66]) * 2.1 + g2[..., None] * np.array([1.0, .62, .32]) * 1.9
        if m is not None: rim = m * np.clip(1 - blur(m, 16, 4), 0, 1); light = light * (1 - .55 * body[..., None] * (prog(min(max(t, RT[0]), TE)) < BEHIND)); out = out + (rim * blur(core, 70, 8))[..., None] * np.array([1.0, .72, .46], np.float32) * 9
        out = out * (1 + np.minimum(g3 * 24 * G_["wall"], 1.6)[..., None] * np.array([1.0, .82, .62], np.float32) * (1 - .5 * body[..., None]))      # the wall itself lights up
        out = 1 - (1 - np.clip(out, 0, 1)) * (1 - np.clip(light, 0, 1)); out = out + core[..., None] * (np.array([1.0, .985, .95]) - out)
    # ---- the word lights the wall behind it
    w = G_["amp"] and np.interp(t, G_["word"], [0, 1, .55, 0])
    if w > .003:
        yy, xx = np.mgrid[0:H:8, 0:W:8].astype(np.float32); f = cv2.resize(np.exp(-(((xx - 545) / 470) ** 2 + ((yy - 575) / 230) ** 2)), (W, H)); b_ = 1 - m if m is not None else 1
        out = out * (1 + (G_["amp"] * w * f * b_)[..., None] * np.array([1.0, .86, .70], np.float32))
    return out.astype(np.float32)
