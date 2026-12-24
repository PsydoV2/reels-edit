"""What the skills use Apple Vision for, on Linux and WSL.

person matte (matte, pmatte)  VNGeneratePersonSegmentationRequest      -> Robust Video Matting
subject lift (fgmatte, lift)  VNGenerateForegroundInstanceMaskRequest  -> IS-Net, joined with the person matte
face boxes (face)             VNDetectFaceRectanglesRequest            -> MediaPipe

Runs on the CPU, or on an NVIDIA card when onnxruntime-gpu is installed. REELS_FG_MODEL=person makes the subject lift
use only the person matte: several times faster, but a mic in the hand can be lost.
"""
import os, sys

os.environ.setdefault("GLOG_minloglevel", "3"); os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
import cv2, numpy as np

import models
from ff import BT709, FF, Encoder, frames, probe, read_exact


def session(name):
    import onnxruntime as ort
    have = ort.get_available_providers()
    so = ort.SessionOptions(); so.log_severity_level = 3
    if os.environ.get("REELS_THREADS"): so.intra_op_num_threads = int(os.environ["REELS_THREADS"])
    return ort.InferenceSession(models.get(name), so, providers=[p for p in ("CUDAExecutionProvider", "CPUExecutionProvider") if p in have])


class Person:
    """Robust Video Matting: remembers the frames before, so the edge holds still. Give it frames in order."""
    def __init__(self): self.s = session("rvm"); self.last, self.moves, self.cut = None, [], False; self.reset()
    def reset(self): self.r = [np.zeros((1, 1, 1, 1), np.float32)] * 4
    def __call__(self, rgb):
        h, w = rgb.shape[:2]; k = min(1, 1920 / max(h, w))
        im = cv2.resize(rgb, (round(w * k / 2) * 2, round(h * k / 2) * 2), interpolation=cv2.INTER_AREA) if k < 1 else rgb
        small = cv2.resize(im, (64, 64), interpolation=cv2.INTER_AREA).astype(np.float32)
        move = float(np.abs(small - self.last).mean()) if self.last is not None else 0.
        self.cut = move > 5 and move > 4 * float(np.median(self.moves or [0])); self.moves = [] if self.cut else (self.moves + [move])[-9:]
        if move > 25: self.reset()                                                             # another shot: forget the old one
        self.last = small
        first = self.r[0].shape[1] == 1
        x = im.astype(np.float32).transpose(2, 0, 1)[None] / 255
        ratio = np.array([min(1, 512 / max(im.shape[:2]))], np.float32)
        for _ in range(3 if first else 1):                         # the first frame of a shot has no memory yet: warm it up
            _, a, *self.r = self.s.run(None, {"src": x, "downsample_ratio": ratio, **{f"r{i + 1}i": q for i, q in enumerate(self.r)}})
        return a[0, 0]


class Subject:
    """IS-Net on every frame, joined with the person matte."""
    def __init__(self):
        self.person = Person(); self.s = None if os.environ.get("REELS_FG_MODEL") == "person" else session("isnet")
    cut = property(lambda self: self.person.cut)
    def __call__(self, rgb):
        p = self.person(rgb)
        if self.s is None: return p
        x = (cv2.resize(rgb, (1024, 1024), interpolation=cv2.INTER_AREA).astype(np.float32) / 255 - .5).transpose(2, 0, 1)[None]
        m = self.s.run(None, {self.s.get_inputs()[0].name: x})[0][0, 0]
        m = np.clip((m - m.min()) / max(1e-6, float(m.max() - m.min())), 0, 1) if m.max() > .5 else np.zeros_like(m)
        return np.maximum(p, cv2.resize(m, (p.shape[1], p.shape[0]), interpolation=cv2.INTER_CUBIC).clip(0, 1))


def biggest(g):
    """keep the largest shape and what is within a cell of it, on a 1/8 grid, as the Swift version does"""
    H, W = g.shape
    n, lab, st, _ = cv2.connectedComponentsWithStats((g[4::8, 4::8] > 90).astype(np.uint8), connectivity=4)
    if n <= 2: return g
    keep = cv2.dilate((lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8), np.ones((3, 3), np.uint8))
    return g * cv2.resize(keep, (W, H), interpolation=cv2.INTER_NEAREST)


def _video(net, args, raw=False):
    size, args = args[0], args[1:]
    if len(args) < 2: raise SystemExit("usage: <in.mp4> <out> [--size WxH] [--smooth 0.35] [--from S --dur D]")
    opt = lambda k, d=None: args[args.index(k) + 1] if k in args else d
    src, dst, smooth = args[0], args[1], float(opt("--smooth", .35)); W, H = map(int, opt("--size", size).split("x"))
    i = probe(src); k = min(1, 1920 / max(i["w"], i["h"])); w, h = round(i["w"] * k / 2) * 2, round(i["h"] * k / 2) * 2
    pre, vf, total = [], "", i["dur"]
    if "--from" in args and "--dur" in args:
        t0, total = float(opt("--from")), float(opt("--dur"))
        pre = ["-ss", f"{max(0, t0 - 1.5):.5f}", "-copyts", "-start_at_zero"]; vf = f"select='gte(t\\,{t0:.5f})*lt(t\\,{t0 + total:.5f})',"
    dec = frames([FF, "-v", "error", *pre, "-i", src, "-an", "-vf", f"{vf}scale={w}:{h}:flags=area:in_color_matrix={i['matrix']}", "-fps_mode", "passthrough",
                  "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], w, h, 3)
    out = open(dst, "wb") if raw else Encoder([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", str(i["fps"]), "-i", "-", "-c:v", "libx264",
                                               "-preset", "fast", "-crf", "10", "-pix_fmt", "yuv420p", *BT709, "-movflags", "+faststart", dst])
    prev, n, total = None, 0, int(total * float(i["fps"]) + .5)
    for f in dec:
        g = biggest((cv2.resize(net(f), (W, H), interpolation=cv2.INTER_LINEAR) * 255 + .5).clip(0, 255).astype(np.uint8)).astype(np.float32)
        if prev is not None and smooth > 0 and not net.cut: g = g * (1 - smooth) + prev * smooth       # not across a jump cut: it would leave a ghost
        prev = g; out.write(g.astype(np.uint8)); n += 1
        if n % 30 == 0: print(f"matte {n}/{total} frames", flush=True)
    out.close()
    if not n: raise SystemExit(f"no frames read from {src}")
    print(f"matte written: {n} frames, {dst}")


def matte(a): _video(Person(), a)
def fgmatte(a): _video(Subject(), a)
def pmatte_raw(a): _video(Person(), a, raw=True)


def pmatte_pipe(a):
    """W H < bgra frames > grey frames"""
    W, H = int(a[0]), int(a[1]); net = Person(); i, o = sys.stdin.buffer, sys.stdout.buffer
    while len(b := read_exact(i, W * H * 4)) == W * H * 4:
        m = net(cv2.cvtColor(np.frombuffer(b, np.uint8).reshape(H, W, 4), cv2.COLOR_BGRA2RGB))
        o.write((cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR) * 255 + .5).clip(0, 255).astype(np.uint8).tobytes())
    o.flush()


def lift(a):
    """W H [px py] < rgb24 frames > grey frames; px, py (0-1) picks the shape under that point"""
    W, H = int(a[0]), int(a[1]); pick = (float(a[2]), float(a[3])) if len(a) >= 4 else None
    net = Subject(); i, o, n = sys.stdin.buffer, sys.stdout.buffer, 0
    while len(b := read_exact(i, W * H * 3)) == W * H * 3:
        m = cv2.resize(net(np.frombuffer(b, np.uint8).reshape(H, W, 3)), (W, H), interpolation=cv2.INTER_LINEAR)
        if pick:
            _, lab = cv2.connectedComponents((m > .35).astype(np.uint8)); v = lab[min(H - 1, int(pick[1] * H)), min(W - 1, int(pick[0] * W))]
            if v: m = m * cv2.dilate((lab == v).astype(np.uint8), np.ones((7, 7), np.uint8))
        o.write((m * 255 + .5).clip(0, 255).astype(np.uint8).tobytes()); n += 1
    o.flush(); print(f"lift: {n} frames", file=sys.stderr)


def face(a):
    """largest face in each image. unit: cx cy w h in 0-1; 2560: the same in 2560x1440 px; named: name x= y= ... in 1920x1080 px"""
    import mediapipe as mp
    style, files = a[0], a[1:]
    near, far = (mp.solutions.face_detection.FaceDetection(model_selection=k, min_detection_confidence=.5) for k in (0, 1))
    for p in files:
        im = cv2.imread(p)
        if im is None:
            if style == "named": print(p, "noimg")
            continue
        h, w = im.shape[:2]; rgb = cv2.cvtColor(im, cv2.COLOR_BGR2RGB); found = []
        # the whole frame, then (a small face in a wide shot) overlapping square crops
        side = min(w, h); step = lambda n: sorted({0, (n - side) // 2, n - side})
        for crops in ([(0, 0, w, h)], [(x, y, side, side) for y in step(h) for x in step(w)]):
            for x, y, cw, ch in crops:
                for det in (far, near):
                    for d in det.process(rgb[y:y + ch, x:x + cw].copy()).detections or []:
                        b = d.location_data.relative_bounding_box; k = d.location_data.relative_keypoints
                        found.append((b.width * cw, b.height * ch, x + (b.xmin + b.width / 2) * cw, y + (k[0].y + k[1].y) / 2 * ch))
            if found: break
        out = os.path.basename(p)
        if found:
            fw, fh, cx, eye = max(found); cy = eye + .22 * fh                  # Vision's box has the eyes 22% of its height above its middle
            if style == "named":
                s, t = 1920 / w, 1080 / h
                out += f" x={(cx - fw / 2) * s:.0f} y={(cy - fh / 2) * t:.0f} w={fw * s:.0f} h={fh * t:.0f} cx={cx * s:.0f} cy={cy * t:.0f}"
            elif style == "2560": out = f"{cx / w * 2560:.1f} {cy / h * 1440:.1f} {fw / w * 2560:.1f} {fh / h * 1440:.1f}"
            else: out = f"{cx / w:.5f} {cy / h:.5f} {fw / w:.5f} {fh / h:.5f}"
        if found or style == "named": print(out)
