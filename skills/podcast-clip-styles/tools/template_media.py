"""The footage a finished film needs, made from your clip: the plate, the speaker's cutout, the stills, the voice.

    template_media.py <project dir> [--src <video> --from S]        (clip.py template runs this)

project.json "media" says what the film expects:
  face    [[t, u, v, h], ...]   where the speaker's face sits in the plate from time t on (0..1 of the plate, h = its height).
                                The film's framing and type are placed round that point, so your clip is cropped to match.
                                A new entry at t is a second camera angle: a visible cut, which the film hides.
  slide   [[t, px], ...]        the camera slides baked into the plate (px of the film, eased between entries)
  files   [{"kind": "cutout", "file": ..., "from": s, "to": s}, {"kind": "clip" (a stretch of the plate), "mono": true}, {"kind": "still", "at": s},
           {"kind": "noslide" (a stretch without the baked slides)}]
  track   true                  also write work/face.json, the face over time

A clip shorter than the film plays forwards and back until it is long enough. With no --src the speaker is a drawn grey
stand-in and the voice is silent: enough to see every scene run.
"""
import argparse, json, pathlib, subprocess, sys, tempfile
import cv2, numpy as np

ap = argparse.ArgumentParser(); ap.add_argument("run"); ap.add_argument("--src"); ap.add_argument("--from", dest="t0", type=float, default=0)
a = ap.parse_args(); d = pathlib.Path(a.run); p = json.loads((d / "project.json").read_text()); m = p["media"]; TOOLS = pathlib.Path(__file__).resolve().parent
W, H = p["size"]; fps = p["fps"]; end = p["end"]; N = int(round(end * fps)) + 2; faces = m["face"]; slides = m.get("slide", [[0, 0]])
sh = lambda *c: subprocess.run([str(x) for x in c], check=True)


def writer(path, w=W, h=H, alpha=False):
    enc = ["-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "24", "-row-mt", "1", "-cpu-used", "4", "-auto-alt-ref", "0"] if alpha else ["-c:v", "libx264", "-crf", "15", "-preset", "fast", "-g", "12", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra" if alpha else "bgr24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", *enc, str(path)], stdin=subprocess.PIPE)


FLAT = False


def seg(t): return max(i for i, f in enumerate(faces) if f[0] <= t + 1e-6)


def slide(t):
    if FLAT: return 0
    i = max([k for k, s in enumerate(slides) if s[0] <= t + 1e-6] or [0])
    if i == len(slides) - 1: return slides[i][1]
    (ta, xa), (tb, xb) = slides[i], slides[i + 1]; q = min(1, max(0, (t - ta) / max(1e-6, tb - ta))); return xa + (xb - xa) * q ** 3 * (q * (6 * q - 15) + 10)


def stand_in(t):
    """a drawn grey person in a plain room, the face where the film expects it: returns the picture and the person's mask"""
    _, u, v, h = faces[seg(t)]; s = h * H; cx = u * W + slide(t) + 0.012 * W * np.sin(t * 0.9); cy = v * H + 0.004 * H * np.sin(t * 1.7)
    room = np.linspace(0, 1, W, dtype=np.float32)[None, :, None] * np.array([34, 30, 30], np.float32) + np.array([92, 88, 84], np.float32); im = np.repeat(room, H, 0); mask = np.zeros((H, W), np.uint8)
    E = lambda c, ax, col: (cv2.ellipse(im, (int(c[0]), int(c[1])), (int(ax[0]), int(ax[1])), 0, 0, 360, col, -1, cv2.LINE_AA), cv2.ellipse(mask, (int(c[0]), int(c[1])), (int(ax[0]), int(ax[1])), 0, 0, 360, 255, -1, cv2.LINE_AA))
    E((cx, cy + 2.05 * s), (1.25 * s, 1.25 * s), (70, 66, 64)); cv2.rectangle(im, (int(cx - 1.25 * s), int(cy + 2.05 * s)), (int(cx + 1.25 * s), H), (70, 66, 64), -1); cv2.rectangle(mask, (int(cx - 1.25 * s), int(cy + 2.05 * s)), (int(cx + 1.25 * s), H), 255, -1)
    E((cx, cy + 0.6 * s), (0.2 * s, 0.45 * s), (132, 136, 146)); E((cx, cy - 0.06 * s), (0.42 * s, 0.6 * s), (60, 58, 60)); E((cx, cy + 0.04 * s), (0.37 * s, 0.5 * s), (150, 154, 164))
    for k in (-1, 1): cv2.circle(im, (int(cx + k * 0.14 * s), int(cy - 0.03 * s)), int(0.035 * s), (60, 58, 60), -1, cv2.LINE_AA)
    cv2.ellipse(im, (int(cx), int(cy + 0.25 * s)), (int(0.11 * s), int(max(2, 0.035 * s * (1 + np.sin(t * 13))))), 0, 0, 360, (70, 66, 90), -1, cv2.LINE_AA)
    return np.clip(im, 0, 255).astype(np.uint8), mask


def source_frames():
    """the plate, frame by frame: the source cropped so its face lands where the film expects it"""
    with tempfile.TemporaryDirectory() as tmp:
        cut = pathlib.Path(tmp) / "cut.mp4"; sh("ffmpeg", "-v", "error", "-y", "-ss", a.t0, "-t", end + 0.2, "-i", a.src, "-an", "-vf", f"fps={fps},format=yuv420p", "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-g", "12", cut)
        sh(sys.executable, TOOLS / "face.py", cut, pathlib.Path(tmp) / "f.json"); tr = json.loads((pathlib.Path(tmp) / "f.json").read_text())["track"]
        cap = cv2.VideoCapture(str(cut)); n = int(cap.get(7)); w, h = int(cap.get(3)), int(cap.get(4)); T = n / fps; reach = max(abs(x) for _, x in slides); boxes = []
        if T < end: print(f"note: the clip has {T:.1f} s and the film is {end:.1f} s, so it plays back and forth")
        for i, (t, u, v, _) in enumerate(faces):
            t1 = faces[i + 1][0] if i + 1 < len(faces) else end; rows = [r for r in tr if t <= r[0] < t1] or tr
            fu, fv = np.median([r[1] for r in rows]) * w, np.median([r[2] for r in rows]) * h; ub = min(u, 1 - u) - reach / W
            ww = min(w, h * W / H, min(fu, w - fu) / max(0.05, ub) if reach else min(fu / u, (w - fu) / (1 - u)), min(fv / v, (h - fv) / (1 - v)) * W / H); ww = max(ww, 0.45 * min(w, h * W / H)); hh = ww * H / W
            boxes.append((min(max(fu - u * ww, 0), w - ww), min(max(fv - v * hh, 0), h - hh), ww, hh))
        cur = -1; fr = None
        for k in range(N):
            j = k % max(1, 2 * n - 2); j = j if j < n else 2 * n - 2 - j
            if j != cur + 1: cap.set(cv2.CAP_PROP_POS_FRAMES, j)
            ok, f2 = cap.read(); fr = f2 if ok else fr; cur = j; x, y, ww, hh = boxes[seg(k / fps)]; s = W / ww; x = min(max(x - slide(k / fps) / s, 0), w - ww)
            yield cv2.warpAffine(fr, np.float32([[s, 0, -x * s], [0, s, -y * s]]), (W, H), flags=cv2.INTER_AREA if s < 0.95 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), None


plate = d / "assets/v/plate.mp4"; cuts = [f for f in m.get("files", []) if f["kind"] == "cutout"]; stills = {int(round(f["at"] * fps)): f["file"] for f in m.get("files", []) if f["kind"] == "still"}
out = writer(plate); enc = {} if a.src else {c["file"]: writer(d / c["file"], alpha=True) for c in cuts}
for k, (im, mask) in enumerate(source_frames() if a.src else (stand_in(k / fps) for k in range(N))):
    out.stdin.write(im.tobytes())
    if k in stills: cv2.imwrite(str(d / stills[k]), cv2.resize(im, (W * 2 // 3, H * 2 // 3), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 90])
    for c in cuts if enc else []:
        if round(c["from"] * fps) <= k < round(c["to"] * fps): enc[c["file"]].stdin.write(np.dstack([im, mask]).tobytes())
for e in [out, *enc.values()]: e.stdin.close(); e.wait()
for c in m.get("files", []):
    if c["kind"] != "noslide": continue
    FLAT = True; w = writer(d / c["file"])
    for k, (im, _) in enumerate(source_frames() if a.src else (stand_in(k / fps) for k in range(int(c["to"] * fps) + 1))):
        if round(c["from"] * fps) <= k < round(c["to"] * fps): w.stdin.write(im.tobytes())
        if k >= c["to"] * fps: break
    w.stdin.close(); w.wait(); FLAT = False
if a.src:
    for c in cuts: sh(sys.executable, TOOLS / "matte.py", plate, d / c["file"], "--from", round(c["from"] * fps) / fps + 0.2 / fps, "--to", round(c["to"] * fps) / fps + 0.2 / fps, "--width", W, "--fps", fps, "--feather-bottom", 0); (d / c["file"]).with_name(pathlib.Path(c["file"]).stem + "_check.jpg").replace(d / "qa" / (pathlib.Path(c["file"]).stem + "_check.jpg"))
for c in m.get("files", []):
    if c["kind"] == "clip": sh("ffmpeg", "-v", "error", "-y", "-ss", c["from"], "-t", c["to"] - c["from"], "-i", plate, "-an", *(["-vf", "hue=s=0"] if c.get("mono") else []), "-c:v", "libx264", "-crf", 16, "-g", 12, "-pix_fmt", "yuv420p", d / c["file"])
if m.get("track"):
    if a.src: sh(sys.executable, TOOLS / "face.py", plate, d / "work/face.json", "--every", 0.12)
    else: json.dump({"w": W, "h": H, "fps": fps, "track": [[round(t, 2), faces[seg(t)][1] + slide(t) / W + 0.012 * float(np.sin(t * 0.9)), faces[seg(t)][2], 0.6 * faces[seg(t)][3] * H / W, faces[seg(t)][3]] for t in np.arange(0, end, 0.12)]}, open(d / "work/face.json", "w"))
sh("ffmpeg", "-v", "error", "-y", "-i", plate, "-c", "copy", d / "work/src.mp4")
has_sound = a.src and subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", a.src], capture_output=True, text=True).stdout.strip()
sh("ffmpeg", "-v", "error", "-y", *(["-ss", a.t0, "-i", a.src] if has_sound else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]), "-vn", "-af", "apad", "-t", end, "-ar", 48000, "-ac", 2, d / "assets/audio/voice.wav")
print(f"footage made from {a.src}" if a.src else "drawn stand-in footage and a silent voice")
