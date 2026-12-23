"""Where the speaker's face is, over time (MediaPipe face detection, bundled model, Linux or macOS).

    face.py <video> <out.json> [--every 0.25]

Writes {"w": src_w, "h": src_h, "track": [[t, cx, cy, fw, fh], ...]} with the face box in 0..1 of the source
frame (cx, cy = centre). Gaps (no face) are filled from neighbours; the track is smoothed so framing never jitters.
When several faces are found, the biggest one wins (the speaker nearest the camera).
"""
import json, sys, argparse
import cv2, numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("out")
ap.add_argument("--every", type=float, default=0.25)
a = ap.parse_args()

import mediapipe as mp
det = mp.solutions.face_detection.FaceDetection(model_selection=1, min_detection_confidence=0.45)
cap = cv2.VideoCapture(a.video)
fps = cap.get(cv2.CAP_PROP_FPS) or 30
W, H = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
step = max(1, round(a.every * fps))
rows = []
for i in range(0, n, step):
    cap.set(cv2.CAP_PROP_POS_FRAMES, i)
    ok, fr = cap.read()
    if not ok: break
    sc = 960 / max(W, H)
    small = cv2.resize(fr, (int(W * sc), int(H * sc)))
    r = det.process(cv2.cvtColor(small, cv2.COLOR_BGR2RGB))
    best = None
    for d in r.detections or []:
        b = d.location_data.relative_bounding_box
        area = b.width * b.height
        if not best or area > best[0]: best = (area, b.xmin + b.width / 2, b.ymin + b.height / 2, b.width, b.height)
    rows.append([i / fps] + (list(best[1:]) if best else [None] * 4))
cap.release()
arr = np.array([[np.nan if v is None else v for v in r] for r in rows], dtype=float)
if np.all(np.isnan(arr[:, 1])):
    print("!! no face found: framing falls back to the centre"); arr[:, 1:] = [0.5, 0.4, 0.18, 0.3]
for c in range(1, 5):   # fill gaps, then a gentle moving median + mean
    col = arr[:, c]; ok = ~np.isnan(col)
    col[~ok] = np.interp(np.flatnonzero(~ok), np.flatnonzero(ok), col[ok]); k = 7
    pad = np.pad(col, k // 2, mode="edge")
    med = np.array([np.median(pad[j:j + k]) for j in range(len(col))])
    arr[:, c] = np.convolve(np.pad(med, 2, mode="edge"), np.ones(5) / 5, mode="valid")
json.dump({"w": W, "h": H, "fps": fps, "track": [[round(float(x), 4) for x in r] for r in arr]}, open(a.out, "w"))
print(f"face track: {len(arr)} samples, median centre ({np.median(arr[:,1]):.2f}, {np.median(arr[:,2]):.2f}) -> {a.out}")
