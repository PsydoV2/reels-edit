#!/usr/bin/env python3
"""onepiece.py <project> [--open A-B[,C-D]] [--chair]

Keeps the speaker's cutout in one piece. On some clips the matte holds small islands that float beside the head (a corner of
the chair headrest, a bit of the mic arm) and flicker on and off. This reads the same matte cutout.py builds, keeps
only the biggest connected shape on every frame (the speaker, with the mic if it touches them), and writes
<project>/src/_keep.mp4 (2560x1440 gray, white = keep), which cutout.py multiplies into the matte.

Run it after cutout.json is right (keep boxes, limit) and before the full bake. If chairkill.py already wrote a
_keep.mp4 it is respected (the two are multiplied). Run cutout.py --at again afterwards to check.
It cannot remove something that touches the speaker (a headrest right against the neck): that is chairkill.py's job, or pick
scene changes so those frames fall in a graphic-only scene.

--open 684-712 also removes bits that hang on to the speaker by a thin bridge (a fleck of headrest by the ear), but only in
the frames you name, because the same step would trim loose hair and thin fingers. The run prints the frame ranges
where such bits were found (THIN ...): look at those frames in the contact sheet and name the ones that sit in a
studio scene.

--chair also removes dark bits left of the ear and jaw that are not the speaker: the mesh headrest of an office
chair, which the person matte sometimes takes for part of the head when the speaker leans. It finds the face by skin
colour, and drops dark matte pixels just left of it, between eye level and the top of the keep box (or
limit_above_y). Use it when the contact sheet shows a dark fleck or a mesh patch by the ear; check the sheet
again afterwards, since it can nibble a tuft of hair at the temple.

Safe to run more than once: each run multiplies into the _keep.mp4 that is already there."""
import json, os, subprocess, sys
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cutout  # noqa: E402

P = os.path.abspath(sys.argv[1])
OPEN = []
if "--open" in sys.argv:
    for part in sys.argv[sys.argv.index("--open") + 1].split(","):
        a, b = part.split("-"); OPEN.append((int(a), int(b)))
KE, KD = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))
thin = []
CHAIR = "--chair" in sys.argv


def chair_bits(rgb, m, y_bot, x0=540, x1=900):
    """rgb HxWx3 and matte m at 1280x720. 255 = dark bit left of the ear or jaw that is not the speaker."""
    r, g, b = [rgb[..., i].astype(np.int16) for i in range(3)]
    luma = 0.299 * r + 0.587 * g + 0.114 * b
    skin = ((r > 80) & (r > g + 8) & (g > b - 8) & (r - np.minimum(g, b) > 16) & (m > 100)).astype(np.uint8)
    skin[:, :x0] = 0; skin[:, x1:] = 0
    skin = cv2.morphologyEx(skin, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    out = np.zeros(m.shape, np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(skin, connectivity=8)
    if n < 2:
        return out
    k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    if st[k, cv2.CC_STAT_AREA] < 2500:
        return out
    hull = np.zeros(m.shape, np.uint8)
    cv2.fillConvexPoly(hull, cv2.convexHull(cv2.findNonZero((lab == k).astype(np.uint8))), 255)
    dark = ((luma < 62) & (m > 50) & (hull == 0)).astype(np.uint8) * 255
    for y in range(st[k, cv2.CC_STAT_TOP] + 75, y_bot):
        xs = np.where(hull[y])[0]
        if len(xs) >= 8:
            L = int(xs[0]); a = max(0, L - 120)
            out[y, a:L] = dark[y, a:L]
    out = cv2.morphologyEx(out, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    return cv2.dilate(out, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
cfg = dict(cutout.DEFAULTS)
cfg.update({k: v for k, v in json.load(open(P + "/cutout.json")).items() if k in cutout.DEFAULTS})
base, fgm, pm, kp = (P + "/src/" + n for n in ("base.mp4", "_fg.mp4", "_person.mp4", "_keep.mp4"))
has_keep = os.path.exists(kp)
W, H, w, h = 2560, 1440, 1280, 720
g = cutout.matte_graph(cfg, has_keep) + "[mm]scale=%d:%d:flags=area,format=gray[o]" % (w, h)
ins = [x for p in [base, fgm, pm] + ([kp] if has_keep else []) for x in ("-i", p)]
r = subprocess.Popen(["ffmpeg", "-v", "error", *ins, "-filter_complex", g, "-map", "[o]", "-f", "rawvideo", "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
old = subprocess.Popen(["ffmpeg", "-v", "error", "-i", kp, "-vf", "scale=%d:%d:flags=area,format=gray" % (w, h), "-f", "rawvideo", "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE) if has_keep else None
col = subprocess.Popen(["ffmpeg", "-v", "error", "-i", base, "-vf", "scale=%d:%d" % (w, h), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE) if CHAIR else None
ys = [b[1] for b in cfg["keep_boxes"]] + ([cfg["limit_above_y"]] if cfg["limit_above_y"] else [])
Y_BOT = int(min(ys) / 2) if ys else h
chair_n = 0
tmp = P + "/src/_keep.tmp.mp4"
out = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", "%dx%d" % (w, h), "-r", "30000/1001", "-i", "-",
                        "-vf", "scale=%d:%d:flags=bicubic" % (W, H), "-c:v", "libx264", "-crf", "8", "-preset", "fast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))
n = dropped = 0
while True:
    b = r.stdout.read(w * h)
    if len(b) < w * h:
        break
    m = (np.frombuffer(b, np.uint8).reshape(h, w) > 100).astype(np.uint8)
    nl, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    if nl > 2:
        big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
        dropped += 1
    else:
        big = 1
    keep = cv2.dilate((lab == big).astype(np.uint8) * 255, k) if nl > 1 else np.full((h, w), 255, np.uint8)
    # never let the keep area cut into the piece it keeps: only islands go
    other = ((m > 0) & (lab != big)).astype(np.uint8) * 255
    # bits that hang on by a thin bridge: what is left of the big piece after it is opened (above the chest only)
    me = cv2.erode((lab == big).astype(np.uint8), KE)
    n2, lab2, st2, _ = cv2.connectedComponentsWithStats(me, connectivity=8)
    if n2 > 1:
        core = cv2.dilate((lab2 == 1 + int(np.argmax(st2[1:, cv2.CC_STAT_AREA]))).astype(np.uint8), KD)
        hang = ((lab == big) & (core == 0)).astype(np.uint8); hang[int(h * 0.62):] = 0
        nh, labh, sth, _ = cv2.connectedComponentsWithStats(hang, connectivity=8)
        area = max([0] + [int(a) for a in sth[1:, cv2.CC_STAT_AREA]])
        if area > 60:
            thin.append((n, area))
            if any(a <= n <= b for a, b in OPEN):
                for j in range(1, nh):
                    if sth[j, cv2.CC_STAT_AREA] > 12:
                        piece = (labh == j).astype(np.uint8) * 255
                        other = np.maximum(other, piece); keep[cv2.dilate(piece, KD) > 0] = 0
    keep[cv2.dilate(other, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))) > 0] = 0
    if col is not None:
        cb = col.stdout.read(w * h * 3)
        if len(cb) == w * h * 3:
            bits = chair_bits(np.frombuffer(cb, np.uint8).reshape(h, w, 3), np.frombuffer(b, np.uint8).reshape(h, w), Y_BOT)
            if bits.any():
                keep[bits > 0] = 0; chair_n += 1
                # what the removal leaves hanging in the air (a sliver of the headrest's far edge) goes too
                left = ((np.frombuffer(b, np.uint8).reshape(h, w) > 40) & (bits == 0)).astype(np.uint8)
                n3, lab3, st3, _ = cv2.connectedComponentsWithStats(left, connectivity=8)
                if n3 > 2:
                    b3 = 1 + int(np.argmax(st3[1:, cv2.CC_STAT_AREA]))
                    cut = ((left > 0) & (lab3 != b3)).astype(np.uint8) * 255
                    keep[cv2.dilate(cut, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))) > 0] = 0
    if old is not None:
        ob = old.stdout.read(w * h)
        if len(ob) == w * h:
            keep = np.minimum(keep, np.frombuffer(ob, np.uint8).reshape(h, w))
    out.stdin.write(cv2.GaussianBlur(keep, (0, 0), 1.2).tobytes())
    n += 1
out.stdin.close(); out.wait(); r.wait()
for p_ in (old, col):
    if p_ is not None:
        p_.stdout.close(); p_.wait()
if CHAIR:
    print("frames with chair bits removed beside the face: %d" % chair_n)
os.replace(tmp, kp)
print("frames %d, frames with islands removed %d -> %s" % (n, dropped, kp))
if thin:
    runs, a, last = [], thin[0][0], thin[0][0]
    for f, _ in thin[1:] + [(10 ** 9, 0)]:
        if f > last + 3:
            runs.append((a, last)); a = f
        last = f
    print("THIN bits hanging on to the speaker (frames, biggest px): " + ", ".join("%d-%d (%d)" % (x, y, max(ar for f, ar in thin if x <= f <= y)) for x, y in runs))
