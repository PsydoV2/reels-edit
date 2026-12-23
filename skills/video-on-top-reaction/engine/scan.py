#!/usr/bin/env python3
"""scan.py: every one-frame change in the finished preview that stands out from its neighbours, against the list of intended cuts."""
import sys, cv2, numpy as np
from plan import *
c = cv2.VideoCapture(P + "/renders/" + (sys.argv[1] if len(sys.argv) > 1 else "final.mp4")); p = None; D = [0]
while True:
    o, f = c.read()
    if not o: break
    g = cv2.GaussianBlur(cv2.resize(f, (270, 480), interpolation=cv2.INTER_AREA), (0, 0), 1).astype(np.float32)
    if p is not None: D.append(np.abs(g - p).mean())
    p = g
want = {round(r[0] / FR): "reference cut" for r in REFS} | {round(r[1] / FR): "reference cut" for r in REFS} | {b[0] + k: "burn" for b in BURNS for k in range(-12, 16)}
want |= {(0 if k > 0 else NF - 1) + k: "loop burn" for k in range(-14, 24)} if LOOP else {}
want |= {m[0] + k: 'montage cut' for m in MONT for k in (-1, 0, 1)} | {MEND: 'montage out'}
D = np.array(D); print("frames", len(D))
for i in range(2, len(D) - 2):
    r = D[i] / (np.median(np.r_[D[max(1, i - 5):i], D[i + 1:i + 6]]) + .4)
    if r > 2.2 and D[i] > 1.5: print("%5d %.2fs  d=%.1f x%.1f  %s" % (i, i * FR, D[i], r, next((v for k, v in want.items() if abs(k - i) <= 1), "?? " + str([m[2] for m in CAM if m[1] and abs(m[0] - i * FR) < m[1] / 2]))))
