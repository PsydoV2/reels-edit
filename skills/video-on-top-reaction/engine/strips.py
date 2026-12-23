#!/usr/bin/env python3
"""strips.py [render]: the sheets to look at -> qa/: first7s (10 fps), slide, jumps (6 frames either side of each), burns, loop, sheet_1fps, phone (safe area drawn), cover.jpg (plan.COVER, second)."""
import sys, cv2, numpy as np
from plan import *
Q = P + "/qa/"; NAME = sys.argv[1] if len(sys.argv) > 1 else "final.mp4"; c = cv2.VideoCapture(P + "/renders/" + NAME); F = {}; n = 0
WHY = [j[1] for j in JUMPS]; JF = [j[0] for j in JUMPS]; SL = [m[0] for q, m in zip(CAM, CAM[1:]) if LAY[q[2]][3] != 1 and LAY[m[2]][3] == 1 and m[1]]; C1 = SL[0] if SL else 1.
fr = lambda t: int(round(t / FR))
def cell(a, w, s_, hot=False):
    a = cv2.resize(a, (w, w * 16 // 9), interpolation=cv2.INTER_AREA); cv2.putText(a, s_, (6, 19), 0, .47, (0, 0, 0), 4, 16); cv2.putText(a, s_, (6, 19), 0, .47, (60, 140, 255) if hot else (120, 240, 255), 1, 16)
    if hot: cv2.rectangle(a, (0, 0), (w - 1, a.shape[0] - 1), (40, 110, 255), 3)
    return a
def grid(I, cols, o, labels=None):
    R = []
    while len(I) % cols: I.append(I[0] * 0 + 20)
    for i in range(0, len(I), cols):
        if labels: b = np.full((30, (I[0].shape[1] + 4) * cols, 3), 28, np.uint8); cv2.putText(b, labels[i // cols], (8, 21), 0, .58, (235, 235, 235), 1, 16); R.append(b)
        R.append(np.hstack([cv2.copyMakeBorder(a, 0, 4, 0, 4, cv2.BORDER_CONSTANT, value=(28, 28, 28)) for a in I[i:i + cols]]))
    cv2.imwrite(o, np.vstack(R), [1, 90]); print(o)
f7 = [fr(t / 10) for t in range(0, 71)]; J = {j: range(j - 6, j + 7) for j in JF}; B = {b[0]: range(b[0] - 7, b[0] + 19) for b in BURNS}; lp = [k % NF for k in range(NF - 12, NF + 12)]; sec = [fr(t) for t in range(int(END) + 1)]
ph = [fr(END * q) for q in (.012, .03, .07, .2, .4, .65, .97)]; cov = fr(globals().get('COVER', 1.2)); slide = range(fr(C1) - 9, fr(C1) + 12); want = set(f7) | set(lp) | set(sec) | set(ph) | set(slide) | {k for d in (J, B) for r in d.values() for k in r} | {cov}
while True:
    o, a = c.read()
    if not o: break
    if n in want: F[n] = cv2.resize(a, (540, 960), interpolation=cv2.INTER_AREA)
    if n == cov: cv2.imwrite(Q + "cover.jpg", a, [1, 95])
    n += 1
g = lambda k: F[min(max(k, 0), n - 1)]
grid([cell(g(k), 230, "%.2f" % (k * FR), any(abs(k - j) < 2 for j in JF)) for k in f7], 12, Q + "first7s.jpg"); grid([cell(g(k), 220, "%.2f" % (k * FR), k == fr(C1)) for k in slide], 11, Q + "slide.jpg")
if J: grid([cell(g(k), 200, "%.2f" % (k * FR), k == j) for j in J for k in J[j]], 13, Q + "jumps.jpg", ["%.2f s   %s" % (j * FR, w) for j, w in zip(JF, WHY)])
if B: grid([cell(g(k), 200, "%.2f" % (k * FR), k == b) for b in B for k in B[b]], 13, Q + "burns.jpg", ["%.2f s   %s" % (b[0] * FR, x) for b in BURNS for x in (b[1], "")])
grid([cell(g(k), 220, ("last  " if i < 12 else "first  ") + "%.2f" % (k * FR), i in (11, 12)) for i, k in enumerate(lp)], 12, Q + "loop.jpg"); grid([cell(g(k), 220, "%.0f s" % (k * FR)) for k in sec], 11, Q + "sheet_1fps.jpg")
def safe(a):
    a = a.copy(); z = a.shape[1] / 1080; pt = lambda *p: [(int(x * z), int(y * z)) for x, y in p]; cv2.polylines(a, [np.array(pt((100, 270), (980, 270), (980, 1150), (890, 1150), (890, 1590), (100, 1590)))], True, (120, 220, 90), 1, 16)
    for y in (1230, 1360, 1490, 1620): cv2.circle(a, (int(1005 * z), int((y + 35) * z)), int(33 * z), (255, 255, 255), 2, 16)
    return a
grid([cell(safe(g(k)), 390, "%.2f" % (k * FR)) for k in ph], 7, Q + "phone.jpg")
