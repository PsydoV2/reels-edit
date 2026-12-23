#!/usr/bin/env python3
"""chairkill.py <project> [--zone x0,y0,x1,y1] [--wall lo,hi]

Removes a black chair headrest beside the speaker's neck from the cutout matte (the subject lift keeps it because it
touches them). The chair does not move, so a pixel that is dark in most frames of the zone is chair; it is only removed
on the frames where it is still dark (not covered by the face). Writes <project>/src/_keep.mp4 (2560x1440 gray,
white = keep), which bake.py multiplies into the matte, and qa/chairkill.jpg (magenta = removed) to check by eye.

--zone  in 2560x1440 px: the box left or right of the neck where the headrest shows.
--wall  the hue range of a coloured wall behind the chair (OpenCV hue, 0 to 180: wood is about 4,24). It tells chair from
        dark hair, because hair passes over the wall and the chair never does. Without it only pixels that are dark in
        more than a third of the frames count as chair, so a chair that is often covered may be missed.
If the result eats into hair or clothes, delete src/_keep.mp4 and use "mode": "person" in bake.json instead."""
import subprocess, numpy as np, cv2, os, sys
import argparse
ap = argparse.ArgumentParser(); ap.add_argument("project"); ap.add_argument("--zone", default="1040,680,1264,824"); ap.add_argument("--wall")
A = ap.parse_args(); P = os.path.abspath(A.project); os.makedirs(P + "/qa", exist_ok=True)
SRC = P + "/src/base.mp4"
W, H = 2560, 1440
WALL = [int(v) for v in A.wall.split(",")] if A.wall else None
ZX0, ZY0, ZX1, ZY1 = [int(v) // 2 * 2 for v in A.zone.split(",")]
r = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-vf", f"scale={W}:{H},crop={ZX1-ZX0}:{ZY1-ZY0}:{ZX0}:{ZY0}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
zw, zh = ZX1 - ZX0, ZY1 - ZY0
frames = []
while True:
    b = r.stdout.read(zw * zh * 3)
    if len(b) < zw * zh * 3: break
    frames.append(np.frombuffer(b, np.uint8).reshape(zh, zw, 3))
F = np.stack(frames); n = len(F)
V = F.max(axis=3)                                   # HSV value
dark = V < 30
frac = dark.mean(axis=0)
ko = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
wood = np.zeros(frac.shape, np.float32)             # the wall shows through at some point = not chair (that is where hair passes)
for f in (F if WALL else []):
    h = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    wm = ((h[..., 1] > 110) & (h[..., 2] > 70) & (h[..., 0] > WALL[0]) & (h[..., 0] < WALL[1])).astype(np.uint8) * 255
    wood += cv2.morphologyEx(wm, cv2.MORPH_OPEN, ko) > 0
wood /= n
C = ((frac > (0.04 if WALL else 0.35)) & (wood < 0.01)).astype(np.uint8) * 255   # static chair area
C = cv2.morphologyEx(C, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17)))
C = cv2.morphologyEx(C, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
CORE = cv2.erode((frac > 0.6).astype(np.uint8) * 255, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
w = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", "30000/1001", "-i", "-",
                      "-c:v", "libx264", "-crf", "8", "-preset", "fast", "-pix_fmt", "yuv420p", P + "/src/_keep.mp4"], stdin=subprocess.PIPE)
k9 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)); k5 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
vis = []
for i in range(n):
    hsv = cv2.cvtColor(F[i], cv2.COLOR_BGR2HSV)
    mesh = (hsv[..., 1] > 120) & (hsv[..., 2] > 50) & (hsv[..., 0] > WALL[0]) & (hsv[..., 0] < WALL[1]) if WALL else np.zeros(dark[i].shape, bool)   # wall seen through a mesh back
    now = ((dark[i] | mesh) & (C > 0)).astype(np.uint8) * 255
    now = cv2.morphologyEx(now, cv2.MORPH_CLOSE, k9)
    now = cv2.morphologyEx(now, cv2.MORPH_OPEN, k5)
    nl, lab = cv2.connectedComponents(now)                    # keep only the blob that holds the chair's core (drops hair, eyes)
    keep = np.unique(lab[(CORE > 0) & (now > 0)]); keep = keep[keep > 0]
    now = np.where(np.isin(lab, keep), 255, 0).astype(np.uint8)
    now = cv2.dilate(now, k5)
    now = cv2.GaussianBlur(now, (0, 0), 1.5)
    full = np.full((H, W), 255, np.uint8)
    full[ZY0:ZY1, ZX0:ZX1] = 255 - now
    w.stdin.write(full.tobytes())
    if i % 15 == 3:
        z = F[i].copy(); m = now > 128; z[m] = (0.4 * z[m] + 0.6 * np.array([255, 0, 255])).astype(np.uint8); vis.append(z)
w.stdin.close(); w.wait()
rows = [np.hstack(vis[j:j + 12]) for j in range(0, len(vis) - len(vis) % 12, 12)]
cv2.imwrite(P + "/qa/chairkill.jpg", np.vstack(rows) if rows else np.hstack(vis))
print("frames", n)
