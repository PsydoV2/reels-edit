"""Cut the speaker out of a stretch of the clip: a transparent WebM the page can lay over any ground.

    matte.py <video> <out.webm> --from S --to E [--width 1280] [--mono] [--outline 10] [--outline-color #ffffff]
             [--shadow #000000] [--grade sat,contrast]

MediaPipe selfie segmentation (bundled model). The raw mask flickers at hair, hands and chair edges, which reads as a
glitch, so every frame is cleaned: soft threshold, keep the biggest shape only, close small holes, then a temporal
blend with the previous frame (a matte that changes shape every frame looks broken). --mono makes a black-and-white
sticker, --outline adds a solid sticker border. Check the contact sheet it writes next to the output before using it.
"""
import argparse, subprocess, json, os
import cv2, numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("out")
ap.add_argument("--from", dest="t0", type=float, required=True); ap.add_argument("--to", dest="t1", type=float, required=True)
ap.add_argument("--width", type=int, default=1280)
ap.add_argument("--mono", action="store_true")
ap.add_argument("--outline", type=int, default=0); ap.add_argument("--outline-color", default="#ffffff")
ap.add_argument("--shadow", default=""); ap.add_argument("--grade", default="")
ap.add_argument("--fps", type=float, default=30)
ap.add_argument("--crop", default="", help="x0,y0,x1,y1 as fractions of the frame: cut just the speaker, so the matte gets all the pixels")
ap.add_argument("--feather-bottom", type=float, default=0.16, help="fade the bottom edge out, so a cropped body is not chopped flat")
ap.add_argument("--ffmpeg", default="ffmpeg")
a = ap.parse_args()

import mediapipe as mp
seg = mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=1)
hexrgb = lambda h: tuple(int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
cap = cv2.VideoCapture(a.video)
sfps = cap.get(cv2.CAP_PROP_FPS) or 30
W0, H0 = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
cx0, cy0, cx1, cy1 = 0, 0, W0, H0
if a.crop:
    f = [float(v) for v in a.crop.split(",")]; cx0, cy0, cx1, cy1 = int(f[0] * W0), int(f[1] * H0), int(f[2] * W0), int(f[3] * H0)
W = min(a.width, (cx1 - cx0) // 2 * 2); H = int(round((cy1 - cy0) * W / (cx1 - cx0) / 2) * 2)
fade = np.ones((H, 1), np.float32)
if a.feather_bottom > 0 and cy1 < H0 - 4 or (a.crop and a.feather_bottom > 0):
    n = int(H * a.feather_bottom); fade[H - n:, 0] = np.linspace(1, 0, n) ** 1.3
pad = a.outline + 4
cmd = [a.ffmpeg, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(a.fps), "-i", "-",
       "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "24", "-row-mt", "1", "-deadline", "good", "-cpu-used", "4",
       "-auto-alt-ref", "0", a.out]
enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
prev = None; nfr = int(round((a.t1 - a.t0) * a.fps)); sheet = []
ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
for k in range(nfr):
    t = a.t0 + k / a.fps
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
    ok, fr = cap.read()
    if not ok: break
    fr = cv2.resize(fr[cy0:cy1, cx0:cx1], (W, H), interpolation=cv2.INTER_AREA)
    rgb = cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)
    m = seg.process(rgb).segmentation_mask.astype(np.float32)
    m = cv2.GaussianBlur(m, (0, 0), 1.2)
    hard = (m > 0.5).astype(np.uint8)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(hard, 8)
    if n > 1:   # keep the biggest shape: bits of chair and hands floating free look broken
        big = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA])); keep = (lab == big).astype(np.uint8)
        keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, ker)
        m = m * cv2.dilate(keep, ker).astype(np.float32)
    m = np.clip((m - 0.35) / 0.3, 0, 1)
    if prev is not None: m = 0.6 * m + 0.4 * prev        # temporal steadiness at the edges
    prev = m
    img = rgb.astype(np.float32)
    if a.mono:
        g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32)
        g = np.clip((g - 128) * 1.25 + 128 + 6, 0, 255); img = np.repeat(g[..., None], 3, 2)
    if a.grade:
        s, c = [float(x) for x in a.grade.split(",")]; gray = img.mean(2, keepdims=True)
        img = np.clip((gray + (img - gray) * s - 128) * c + 128, 0, 255)
    alpha = m
    if a.outline:
        ring = cv2.dilate((m > 0.5).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * a.outline + 1,) * 2)).astype(np.float32)
        ring = cv2.GaussianBlur(ring, (0, 0), 0.8)
        col = np.array(hexrgb(a.outline_color), np.float32)
        img = img * m[..., None] + col * (1 - m[..., None]); alpha = np.maximum(m, ring)
    alpha = alpha * fade
    out = np.dstack([np.clip(img, 0, 255), alpha * 255]).astype(np.uint8)
    enc.stdin.write(out.tobytes())
    if k % max(1, nfr // 8) == 0 and len(sheet) < 8:
        chk = np.full((H, W, 3), (40, 200, 60), np.float32)  # green behind, so holes and islands show
        chk = chk * (1 - alpha[..., None]) + out[..., :3] * alpha[..., None]
        sheet.append(cv2.resize(chk.astype(np.uint8), (W // 3, H // 3)))
enc.stdin.close(); enc.wait(); cap.release()
if sheet:
    while len(sheet) % 4: sheet.append(np.zeros_like(sheet[0]))
    rows = [np.hstack(sheet[i:i + 4]) for i in range(0, len(sheet), 4)]
    cv2.imwrite(os.path.splitext(a.out)[0] + "_check.jpg", cv2.cvtColor(np.vstack(rows), cv2.COLOR_RGB2BGR))
print(f"matte {a.t0:.2f}-{a.t1:.2f} s, {nfr} frames {W}x{H} -> {a.out}")
