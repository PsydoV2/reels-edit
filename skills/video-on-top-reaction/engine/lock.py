#!/usr/bin/env python3
"""lock.py [render]: is the camera locked? In every still frame the room beside and above the speaker is compared with the first still frame of the same framing. It may only move inside a planned move.
Works in any room. The number is how far the room slid, in canvas px; over 1 px means a nudge between recordings that SHIFT should cancel, or a move that isn't in the plan."""
import sys, cv2, numpy as np
from plan import *
c = cv2.VideoCapture(P + "/renders/" + (sys.argv[1] if len(sys.argv) > 1 else "final.mp4")); LO = [(r[0], r[1]) for r in REFS if r[2] == "F"] + ([(MONT[0][0] * FR, MEND * FR)] if MONT else []) + [((b[0] - 14) * FR, (b[0] + 20) * FR) for b in BURNS] + [(-1, 26 * FR), (END - 16 * FR, END + 1)]
if LIGHT: LO.append((LIGHT["run"][0][0], max(LIGHT["arc"][3], LIGHT["word"][3] if LIGHT.get("amp", 1) else 0, LIGHT["embers"][1]) + .1))
def edges(f, q):                                                        # the room only: the speaker, the words and the reference are masked out, and so is the brightness
    a = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32); y0, y1 = (SEAM + 110, SEAM + 420) if q else (40, 640); b = cv2.GaussianBlur(a, (0, 0), 1) - cv2.GaussianBlur(a, (0, 0), 7); b /= np.sqrt(cv2.GaussianBlur(b * b, (0, 0), 14)) + 1.5
    m = np.zeros_like(b); m[y0:y1, 12:-12] = 1; m[(SEAM + 110 if q else 330):, 250:850] = 0; return b, m > 0
def slid(a, b, m):
    K_ = lambda x, y: float(np.abs(cv2.warpAffine(b, np.float32([[1, 0, -x], [0, 1, -y]]), (1080, 1920)) - a)[m].mean()); x0 = K_(0, 0); g = min((K_(x, y), x, y) for x in np.arange(-6, 6.1, 1.) for y in (-4., -2., 0., 2., 4.)); g = min((K_(g[1] + x, g[2] + y), g[1] + x, g[2] + y) for x in np.arange(-.75, .76, .25) for y in (-1., -.5, 0., .5, 1.))
    return (g[1], g[2]) if g[0] < x0 * .93 else (0., 0.)
R = {}; bad = 0
for i, m in enumerate(CAM):                                             # one frame every half second of each still stretch
    if LAY[m[2]][3] > 1: continue
    a = m[0] + m[1] / 2 + 2 * FR; b = (CAM[i + 1][0] - CAM[i + 1][1] / 2 if i + 1 < len(CAM) else END) - 2 * FR
    for t in np.arange(a, b, .5):
        if any(x - FR <= t <= y + FR for x, y in LO): continue
        c.set(1, round(t / FR)); o, f = c.read()
        if not o: continue
        e, k = edges(f, LAY[m[2]][3]); v = R.setdefault(m[2], [])
        v.append((t, slid(v[0][2], e, k), None) if v else (t, (0., 0.), e))
for L, v in R.items():
    w = max(v, key=lambda x: np.hypot(*x[1])); d = np.hypot(*w[1]); bad += d > 1; print("lock %-2s %3d frames, the room slid %.2f px at most (at %.2f s)%s" % (L, len(v), d, w[0], "  LOOK" if d > 1 else ""))
print("lock:", "%d framing(s) to look at" % bad if bad else "ok")
